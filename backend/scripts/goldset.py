"""Gold-Set-Auswertung: Erkennungsrate der Extraktion an synthetischen oder lokalen Dokumenten.

Nutzung:
  Synthetisch (Standard):
    python scripts/goldset.py [--noise | --photo | --hard] [--only NAME] [--show-text]
  Echte Dokumente (lokal, git-ignoriert unter backend/goldset-lokal/):
    python scripts/goldset.py --real --init     # Ordner & sollwerte.json aus Dateien vorbelegen
    python scripts/goldset.py --real            # Soll-Ist-Vergleich ueber sollwerte.json
    python scripts/goldset.py --dir PFAD        # beliebiger lokaler Goldset-Ordner

Misst Firma, Datum, Betrag, Art, Bereich, Fristen und Referenznummern je Feld und je Dokumentart.
Echte Dokumente des Nutzers gehoeren bewusst nicht ins Repository (Datenschutz).
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import time
from dataclasses import dataclass
from datetime import date
from pathlib import Path

ROOT_BACKEND = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT_BACKEND))
sys.path.insert(0, str(ROOT_BACKEND / "tests"))

from synth import DOCS, Doc, degrade, render  # noqa: E402
from synth_extra import EXTRA_DOCS  # noqa: E402

from syd.extract import ocr, rules  # noqa: E402
from syd.localsend import ALLOWED_MIME, sniff_mime  # noqa: E402
from syd.util import format_eur, parse_eur, valid_iso_date  # noqa: E402

TODAY = date(2024, 6, 1)
DEFAULT_REAL_DIR = ROOT_BACKEND / "goldset-lokal"
TEMPLATE_PATH = Path(__file__).resolve().with_name("goldset-vorlage.json")
SUPPORTED_EXTS = {".pdf", ".jpg", ".jpeg", ".png", ".webp", ".heic", ".heif", ".tif", ".tiff"}


@dataclass
class RealCase:
    name: str
    files: list[Path]
    expect: dict[str, object]
    deadlines: dict[str, str]
    references: dict[str, str]
    today: date | None = None


def _rate(vals: list[int]) -> str:
    if not vals:
        return "0/0  (–)"
    return f"{sum(vals)}/{len(vals)}  ({sum(vals) / len(vals):.0%})"


def _norm_date_value(val: object) -> object:
    if not isinstance(val, str):
        return val
    raw = val.strip()
    if valid_iso_date(raw):
        return raw
    m = re.fullmatch(r"(\d{1,2})\.(\d{1,2})\.(\d{4})", raw)
    if m:
        day, month, year = int(m.group(1)), int(m.group(2)), int(m.group(3))
        try:
            return date(year, month, day).isoformat()
        except ValueError:
            return raw
    return raw


def _norm_expect(raw_expect: dict) -> dict[str, object]:
    out: dict[str, object] = {}
    for k, v in raw_expect.items():
        if v is None or v == "":
            continue
        if k == "betrag" and isinstance(v, str):
            parsed = parse_eur(v)
            out[k] = parsed if parsed is not None else v
        elif k == "datum":
            out[k] = _norm_date_value(v)
        else:
            out[k] = v
    return out


def _recognise_files(files: list[Path]) -> tuple[str, float, int]:
    all_pages: list[ocr.PageText] = []
    for fpath in files:
        data = fpath.read_bytes()
        mime = sniff_mime(data[:16])
        if mime is None or mime not in ALLOWED_MIME:
            raise ValueError(f"Nicht unterstuetztes Dateiformat: {fpath.name}")
        all_pages.extend(ocr.recognise(data, mime))
    text = "\n\n".join(p.text for p in all_pages if p.text)
    conf = (sum(p.confidence for p in all_pages) / len(all_pages)) if all_pages else 0.0
    return text, conf, max(len(all_pages), 1)


def _discover_real_files(base_dir: Path) -> list[Path]:
    docs_dir = base_dir / "dokumente"
    search_root = docs_dir if docs_dir.is_dir() else base_dir
    found = [
        p
        for p in sorted(search_root.iterdir())
        if p.is_file() and p.suffix.lower() in SUPPORTED_EXTS
    ]
    return found


def init_real_dir(base_dir: Path) -> int:
    docs_dir = base_dir / "dokumente"
    docs_dir.mkdir(parents=True, exist_ok=True)
    manifest_path = base_dir / "sollwerte.json"
    readme_path = base_dir / "ANLEITUNG.txt"
    if not readme_path.exists():
        readme_path.write_text(
            "Lokales Gold-Set fuer echte Dokumente (wird von Git ignoriert)\n"
            "==============================================================\n\n"
            "1. Lege deine ca. 30 echten Dokumente (PDF, JPG, PNG, HEIC, WebP, TIFF)\n"
            "   in den Unterordner 'dokumente/' ab.\n"
            "   Mehrseitige Fotos eines Dokuments kannst du in 'sollwerte.json' unter\n"
            '   "dateien": ["brief_s1.jpg", "brief_s2.jpg"] zusammenfassen.\n\n'
            "2. Fuehre aus 'backend/' aus:\n"
            "     .venv\\Scripts\\python.exe scripts\\goldset.py --real --init\n"
            "   Dadurch werden neue Dateien in 'sollwerte.json' automatisch mit den\n"
            "   aktuellen Erkennungsvorschlaegen vorbelegt.\n\n"
            "3. Pruefe und korrigiere die erwarteten Sollwerte in 'sollwerte.json'\n"
            '   (Betrag z. B. "49,94 €" oder 4994 in Cent, Datum "12.03.2024" oder\n'
            '   "2024-03-12") und setze "aktiv": true.\n\n'
            "4. Starte die Auswertung:\n"
            "     .venv\\Scripts\\python.exe scripts\\goldset.py --real\n",
            encoding="utf-8",
        )
    if manifest_path.exists():
        data = json.loads(manifest_path.read_text("utf-8"))
    elif TEMPLATE_PATH.exists():
        data = json.loads(TEMPLATE_PATH.read_text("utf-8"))
        data["dokumente"] = []
    else:
        data = {"heute": date.today().isoformat(), "dokumente": []}

    existing_files = {
        fname for entry in data.get("dokumente", []) for fname in entry.get("dateien", [])
    }
    discovered = _discover_real_files(base_dir)
    added = 0
    ref_today = (
        date.fromisoformat(data["heute"])
        if valid_iso_date(str(data.get("heute", "")))
        else date.today()
    )
    for fpath in discovered:
        rel_name = fpath.name
        if rel_name in existing_files:
            continue
        expect_stub: dict[str, object] = {
            "firma": None,
            "datum": None,
            "betrag": None,
            "art": None,
            "bereich": None,
        }
        deadlines_stub: dict[str, str] = {}
        refs_stub: dict[str, str] = {}
        try:
            text, _conf, _pages = _recognise_files([fpath])
            ex = rules.extract(text, today=ref_today)
            for k in expect_stub:
                if k in ex.fields and ex.fields[k].value is not None:
                    val = ex.fields[k].value
                    expect_stub[k] = format_eur(int(val)) if k == "betrag" else val
            deadlines_stub = {d["type"]: d["due_date"] for d in ex.deadlines}
            refs_stub = {r["type"]: r["value"] for r in ex.references}
        except Exception as exc:
            print(f"Hinweis: Vorbelegung fuer {rel_name} uebersprungen ({exc})")
        data.setdefault("dokumente", []).append(
            {
                "name": fpath.stem,
                "aktiv": True,
                "dateien": [rel_name],
                "erwartet": expect_stub,
                "fristen": deadlines_stub,
                "referenzen": refs_stub,
            }
        )
        added += 1

    manifest_path.write_text(
        json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(f"Goldset-Ordner bereit: {base_dir}")
    print(f"Manifest: {manifest_path} ({added} neue Datei(en) aufgenommen)")
    if not discovered:
        print(f"Lege jetzt deine Dokumente in '{docs_dir}' ab und starte --real --init erneut.")
    return 0


def load_real_cases(base_dir: Path, only: str | None = None) -> tuple[list[RealCase], date]:
    manifest_path = base_dir / "sollwerte.json"
    if not manifest_path.is_file():
        return [], date.today()
    data = json.loads(manifest_path.read_text("utf-8"))
    default_today = (
        date.fromisoformat(data["heute"])
        if valid_iso_date(str(data.get("heute", "")))
        else date.today()
    )
    docs_dir = base_dir / "dokumente"
    cases: list[RealCase] = []
    for raw in data.get("dokumente", []):
        if not raw.get("aktiv", True):
            continue
        name = str(raw.get("name") or "").strip()
        if not name or (only and only not in name):
            continue
        files: list[Path] = []
        for rel in raw.get("dateien", []):
            cand = docs_dir / rel
            if not cand.is_file():
                cand = base_dir / rel
            if not cand.is_file():
                raise FileNotFoundError(f"Goldset-Datei fehlt fuer '{name}': {rel}")
            files.append(cand)
        if not files:
            continue
        case_today = (
            date.fromisoformat(raw["heute"])
            if valid_iso_date(str(raw.get("heute", "")))
            else default_today
        )
        expect = _norm_expect(dict(raw.get("erwartet") or raw.get("expect") or {}))
        deadlines = {
            str(k): str(_norm_date_value(v))
            for k, v in (raw.get("fristen") or raw.get("deadlines") or {}).items()
            if v is not None and v != ""
        }
        references = {
            str(k): str(v)
            for k, v in (raw.get("referenzen") or raw.get("references") or {}).items()
            if v is not None and v != ""
        }
        cases.append(
            RealCase(
                name=name,
                files=files,
                expect=expect,
                deadlines=deadlines,
                references=references,
                today=case_today,
            )
        )
    return cases, default_today


def _evaluate_result(
    name: str,
    text: str,
    confidence: float,
    expect: dict[str, object],
    want_deadlines: dict[str, str],
    want_refs: dict[str, str],
    *,
    eval_today: date,
    by_field: dict[str, list[int]],
    by_type: dict[str, list[int]],
    everything: list[int],
    show_text: bool,
) -> None:
    ex = rules.extract(text, today=eval_today)
    got = {k: v.value for k, v in ex.fields.items()}
    dl = {d["type"]: d["due_date"] for d in ex.deadlines}
    refs = {r["type"]: r["value"] for r in ex.references}
    checks: list[tuple[str, str, object, object]] = []
    checks += [(f, f, want, got.get(f)) for f, want in expect.items()]
    checks += [("frist", t, want, dl.get(t)) for t, want in want_deadlines.items()]
    checks += [("referenz", t, want, refs.get(t)) for t, want in want_refs.items()]
    res = []
    for group, field_name, want, have in checks:
        ok = have == want
        by_field.setdefault(group, []).append(int(ok))
        by_type.setdefault(str(expect.get("art", "?")), []).append(int(ok))
        everything.append(int(ok))
        res.append(f"{field_name}={'ok' if ok else 'FALSCH ' + repr(have)}")
    print(f"{name:32} OCR {confidence:.0%}  " + "  ".join(res))
    if show_text and any("FALSCH" in r for r in res):
        print("    " + text.replace("\n", "\n    "))


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--noise", action="store_true", help="Rauschen, Unschaerfe und leichte Drehung")
    ap.add_argument("--photo", action="store_true", help="Handy-Foto-Degradation")
    ap.add_argument(
        "--hard", action="store_true", help="Haerter, inkl. 90/180 Grad gedrehter Seiten"
    )
    ap.add_argument("--only", help="Nur Dokumente, deren Name diesen Text enthaelt")
    ap.add_argument("--show-text", action="store_true", help="OCR-Text bei Fehlern ausgeben")
    ap.add_argument(
        "--real",
        action="store_true",
        help="Lokalen Echtdokument-Ordner (backend/goldset-lokal) auswerten",
    )
    ap.add_argument("--dir", type=Path, help="Pfad zu einem lokalen Goldset-Ordner")
    ap.add_argument(
        "--init",
        action="store_true",
        help="Lokalen Goldset-Ordner und sollwerte.json anlegen/ergaenzen",
    )
    args = ap.parse_args(argv)
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    real_dir = args.dir or (DEFAULT_REAL_DIR if (args.real or args.init) else None)
    if args.init:
        return init_real_dir(real_dir or DEFAULT_REAL_DIR)

    by_field: dict[str, list[int]] = {}
    by_type: dict[str, list[int]] = {}
    everything: list[int] = []
    seconds = 0.0
    total_pages = 0

    if real_dir is not None:
        cases, default_today = load_real_cases(real_dir, args.only)
        if not cases:
            print(
                f"Keine aktiven Dokumente in '{real_dir / 'sollwerte.json'}' gefunden. "
                "Mit '--real --init' Vorlage anlegen."
            )
            return 0
        for case in cases:
            t0 = time.perf_counter()
            text, conf, pages = _recognise_files(case.files)
            seconds += time.perf_counter() - t0
            total_pages += pages
            _evaluate_result(
                case.name,
                text,
                conf,
                case.expect,
                case.deadlines,
                case.references,
                eval_today=case.today or default_today,
                by_field=by_field,
                by_type=by_type,
                everything=everything,
                show_text=args.show_text,
            )
    else:
        level = "hard" if args.hard else "photo" if args.photo else None
        docs: list[Doc] = [d for d in DOCS + EXTRA_DOCS if not args.only or args.only in d.name]
        if not docs:
            print("Keine passenden Dokumente gefunden.")
            return 0
        for i, doc in enumerate(docs):
            img = render(doc, noise=args.noise, rotate=1.0 if args.noise else 0.0)
            if level:
                img = degrade(img, i, level)
            t0 = time.perf_counter()
            page = ocr.ocr_image(img)
            seconds += time.perf_counter() - t0
            total_pages += 1
            _evaluate_result(
                doc.name,
                page.text,
                page.confidence,
                doc.expect,
                doc.deadlines,
                doc.references,
                eval_today=TODAY,
                by_field=by_field,
                by_type=by_type,
                everything=everything,
                show_text=args.show_text,
            )

    print("\nJe Feld:")
    for field_name, vals in by_field.items():
        print(f"  {field_name:10} {_rate(vals)}")
    print("Je Dokumentart:")
    for typ, vals in sorted(by_type.items()):
        print(f"  {typ:22} {_rate(vals)}")
    per_page = seconds / max(total_pages, 1)
    print(f"GESAMT {_rate(everything)}   OCR-Zeit {per_page:.1f} s je Seite")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
