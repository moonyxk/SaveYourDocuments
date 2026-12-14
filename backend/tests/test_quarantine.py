from __future__ import annotations

import hashlib
import io
import json
import sys
from datetime import date
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import goldset  # noqa: E402

from syd import quarantine
from syd.api import create_app
from syd.config import Paths
from syd.extract.ocr import PageText
from syd.localsend import API as LS_API
from syd.localsend import Receiver
from syd.localsend import create_app as create_ls_app
from syd.state import AppState
from syd.vault import Vault, VaultError, generate_key

TOKEN = "quarantine-test-token"
H = {"X-SYD-Token": TOKEN}


def _png_bytes(seed: int = 1, extra: int = 0) -> bytes:
    img = Image.new("RGB", (24, 24), (seed % 255, (seed * 7) % 255, 120))
    buf = io.BytesIO()
    img.save(buf, "PNG")
    return buf.getvalue() + (b"\x00" * extra)


def _pdf_bytes(marker: bytes = b"GEHEIMER RECHNUNGSTEXT 987654", pad: int = 0) -> bytes:
    return b"%PDF-1.7\n" + marker + b"\n" + (b"A" * pad)


def test_quarantine_multi_chunk_and_tamper_detection(tmp_path):
    key = quarantine.derive_key(generate_key())
    other_key = quarantine.derive_key(generate_key())
    payload = _pdf_bytes(pad=quarantine.CHUNK_SIZE * 2 + 12345)
    target = tmp_path / "gross.pdf"

    quarantine.write_bytes(target, payload, key)
    on_disk = target.read_bytes()
    assert on_disk.startswith(quarantine.MAGIC)
    assert b"%PDF-" not in on_disk
    assert b"GEHEIMER RECHNUNGSTEXT" not in on_disk
    assert quarantine.read_bytes(target, key) == payload

    with pytest.raises(quarantine.QuarantineError):
        quarantine.read_bytes(target, other_key)

    tampered = bytearray(on_disk)
    tampered[-10] ^= 0xFF
    bad_file = tmp_path / "manipuliert.pdf"
    bad_file.write_bytes(bytes(tampered))
    with pytest.raises(quarantine.QuarantineError):
        quarantine.read_bytes(bad_file, key)

    truncated = tmp_path / "abgeschnitten.pdf"
    truncated.write_bytes(on_disk[:-32])
    with pytest.raises(quarantine.QuarantineError):
        quarantine.read_bytes(truncated, key)


def test_upload_discard_lock_unlock_and_restart_keep_quarantine_encrypted(tmp_path):
    data_dir = tmp_path / "appdata"
    secret_pdf = _pdf_bytes(b"STRENG VERTRAULICHE ARZTRECHNUNG 2026")
    keep_png = _png_bytes(11)
    discard_png = _png_bytes(22)

    def make_app():
        st = AppState(
            Paths(data_dir),
            background=False,
            multicast=False,
            recognise=lambda _b, _m, _l=None: [PageText("Rechnung 12,00 €", 0.99)],
            today=lambda: date(2026, 4, 19),
        )
        return TestClient(create_app(st, TOKEN), base_url="http://127.0.0.1"), st

    client, state = make_app()
    with client as c:
        assert (
            c.post(
                "/api/setup/create",
                json={"mode": "password", "password": "sehr-sicheres-passwort"},
                headers=H,
            ).status_code
            == 200
        )
        assert (
            c.post(
                "/api/setup/confirm",
                json={"secret": "sehr-sicheres-passwort"},
                headers=H,
            ).status_code
            == 200
        )

        resp = c.post(
            "/api/import/upload",
            files=[
                ("files", ("arztrechnung.pdf", secret_pdf, "application/pdf")),
                ("files", ("seite2.png", keep_png, "image/png")),
                ("files", ("werbung.png", discard_png, "image/png")),
            ],
            headers=H,
        )
        assert resp.status_code == 200 and resp.json()["files"] == 3

        staged_files = [p for p in (data_dir / "eingang").rglob("*") if p.is_file()]
        assert len(staged_files) == 3
        for sf in staged_files:
            raw = sf.read_bytes()
            assert raw.startswith(quarantine.MAGIC)
            assert b"ARZTRECHNUNG" not in raw
            assert not raw.startswith(b"%PDF-")
            assert not raw.startswith(b"\x89PNG")

        pending = c.get("/api/import/pending", headers=H).json()["items"]
        assert len(pending) == 1
        batch_id = pending[0]["id"]
        fids = [f["id"] for f in pending[0]["files"]]

        preview = c.get(f"/api/import/files/{fids[0]}", headers=H)
        assert preview.status_code == 200 and preview.content == secret_pdf

        # Sperren: Archiv schliesst, Schluessel verschwindet aus dem Speicher, API liefert 423
        closed_vault = state.vault
        assert closed_vault is not None
        assert c.post("/api/lock", headers=H).status_code == 200
        assert state.vault is None
        with pytest.raises(VaultError):
            _ = closed_vault.quarantine_key
        assert c.get("/api/import/pending", headers=H).status_code == 423
        assert c.get(f"/api/import/files/{fids[0]}", headers=H).status_code == 423

        # Entsperren und Passwort wechseln waehrend Quarantaenedateien warten
        assert (
            c.post("/api/unlock", json={"secret": "sehr-sicheres-passwort"}, headers=H).status_code
            == 200
        )
        assert (
            c.post(
                "/api/security/password",
                json={"current": "sehr-sicheres-passwort", "new": "neues-langes-passwort"},
                headers=H,
            ).status_code
            == 200
        )

    # Vollstaendiger Neustart des Prozesses (gesperrter Start -> Entsperren -> Uebernahme + Verwerfen)
    client2, state2 = make_app()
    with client2 as c2:
        assert c2.get("/api/status", headers=H).json()["state"] == "locked"
        assert c2.get(f"/api/import/files/{fids[0]}", headers=H).status_code == 423
        assert (
            c2.post("/api/unlock", json={"secret": "neues-langes-passwort"}, headers=H).status_code
            == 200
        )
        assert c2.get(f"/api/import/files/{fids[0]}", headers=H).content == secret_pdf

        commit = c2.post(
            f"/api/import/{batch_id}/commit",
            json={"groups": [[fids[0], fids[1]]], "discard": [fids[2]]},
            headers=H,
        )
        assert commit.status_code == 200
        res = commit.json()
        assert len(res["created"]) == 1 and len(res["archived"]) == 1
        assert [p for p in (data_dir / "eingang").rglob("*") if p.is_file()] == []
        state2.jobs.run_pending()
        doc = state2.repo.get_document(res["created"][0])
        assert doc["pages"] == 2


def test_localsend_streams_encrypted_into_quarantine_and_imports_cleanly(tmp_path):
    vault = Vault.open(tmp_path / "archiv.syd", generate_key(), create=True)
    try:
        from syd.imports import ImportService
        from syd.repo import Repo

        repo = Repo(vault, today=lambda: date(2026, 4, 19))
        repo.ensure_defaults()
        staging = tmp_path / "eingang"
        importer = ImportService(repo, staging)
        batches = []

        async def accept(_device, files):
            return {f.id for f in files}

        receiver = Receiver(
            staging / "localsend",
            decider=accept,
            on_batch=lambda b: batches.append(importer.register_localsend(b)),
            quarantine_key=vault.quarantine_key,
        )
        ls_client = TestClient(create_ls_app(receiver))
        pdf = _pdf_bytes(b"LOCALSEND VERTRAULICH", pad=quarantine.CHUNK_SIZE + 500)
        body = {
            "info": {
                "alias": "Handy",
                "version": "2.2",
                "deviceModel": "Pixel",
                "deviceType": "mobile",
                "fingerprint": "fp-1",
                "port": 53317,
                "protocol": "https",
            },
            "files": {
                "f1": {
                    "id": "f1",
                    "fileName": "scan.pdf",
                    "size": len(pdf),
                    "fileType": "application/pdf",
                    "sha256": hashlib.sha256(pdf).hexdigest(),
                }
            },
        }
        prep = ls_client.post(f"{LS_API}/prepare-upload", json=body)
        assert prep.status_code == 200
        sid = prep.json()["sessionId"]
        tok = prep.json()["files"]["f1"]
        up = ls_client.post(
            f"{LS_API}/upload",
            params={"sessionId": sid, "fileId": "f1", "token": tok},
            content=pdf,
        )
        assert up.status_code == 200
        assert len(batches) == 1

        staged_files = [p for p in (staging / "localsend").rglob("*") if p.is_file()]
        assert len(staged_files) == 1
        raw_disk = staged_files[0].read_bytes()
        assert raw_disk.startswith(quarantine.MAGIC)
        assert b"LOCALSEND VERTRAULICH" not in raw_disk

        pending = importer.pending()
        fid = pending[0]["files"][0]["id"]
        decrypted, mime = importer.file_bytes(fid)
        assert decrypted == pdf and mime == "application/pdf"
    finally:
        vault.close()


def test_legacy_plaintext_migration_and_orphan_cleanup(tmp_path):
    vault = Vault.open(tmp_path / "archiv.syd", generate_key(), create=True)
    try:
        from syd.imports import ImportService
        from syd.repo import Repo

        repo = Repo(vault, today=lambda: date(2026, 4, 19))
        repo.ensure_defaults()
        staging = tmp_path / "eingang"
        legacy_dir = staging / "u-alt"
        legacy_dir.mkdir(parents=True)
        legacy_file = legacy_dir / "001-alt.pdf"
        plain = _pdf_bytes(b"ALTE KLARTEXTDATEI")
        legacy_file.write_bytes(plain)

        orphan_dir = staging / "localsend" / "abgebrochen"
        orphan_dir.mkdir(parents=True)
        orphan_file = orphan_dir / "001-rest.pdf"
        orphan_file.write_bytes(b"rest")

        with vault.tx():
            bid = vault.execute(
                "INSERT INTO import_batch (source, received_at, status) VALUES ('upload','2026-04-19T10:00:00+0200','wartet')"
            ).lastrowid
            fid = vault.execute(
                "INSERT INTO import_file (batch_id, name, path, size, sha256, mime, state)"
                " VALUES (?,?,?,?,?,?,'wartet')",
                (
                    bid,
                    "alt.pdf",
                    str(legacy_file),
                    len(plain),
                    hashlib.sha256(plain).hexdigest(),
                    "application/pdf",
                ),
            ).lastrowid

        importer = ImportService(repo, staging)
        assert quarantine.is_encrypted_file(legacy_file)
        assert b"ALTE KLARTEXTDATEI" not in legacy_file.read_bytes()
        assert importer.file_bytes(fid)[0] == plain

        importer.cleanup_orphans()
        assert not orphan_file.exists()
        assert not orphan_dir.exists()
        assert legacy_file.exists()
    finally:
        vault.close()


def test_goldset_empty_filter_and_local_dir_mode(tmp_path, monkeypatch, capsys):
    assert goldset.main(["--only", "gibt-es-garantiert-nicht-xyz"]) == 0
    out = capsys.readouterr().out
    assert "Keine passenden Dokumente gefunden." in out

    local_dir = tmp_path / "goldset-lokal"
    docs_dir = local_dir / "dokumente"
    docs_dir.mkdir(parents=True)
    sample = docs_dir / "01-vodafone.pdf"
    sample.write_bytes(b"%PDF-1.7\nplatzhalter")

    monkeypatch.setattr(
        goldset.ocr,
        "recognise",
        lambda _data, _mime, _lang=None: [
            PageText(
                "Vodafone GmbH\nRechnung\nRechnungsnummer: 2024-118233\n"
                "Rechnungsdatum: 12.03.2024\nGesamtbetrag 49,94 €\n"
                "Mobilfunk Tarif\nBitte überweisen Sie zahlbar bis 26.03.2024.",
                0.98,
            )
        ],
    )
    assert goldset.main(["--dir", str(local_dir), "--init"]) == 0
    manifest = json.loads((local_dir / "sollwerte.json").read_text("utf-8"))
    assert len(manifest["dokumente"]) == 1
    assert manifest["dokumente"][0]["erwartet"]["betrag"] == "49,94 €"

    capsys.readouterr()
    assert goldset.main(["--dir", str(local_dir)]) == 0
    eval_out = capsys.readouterr().out
    assert "01-vodafone" in eval_out
    assert "FALSCH" not in eval_out
