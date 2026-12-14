"""Startet das eingefrorene Backend und prueft Handshake, Status und sauberes Beenden.

Aufruf: python scripts/smoke-backend.py <pfad-zu-syd-backend[.exe]>
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.request
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
DIST_DIR = REPO_ROOT / "backend" / "dist" / "syd-backend"
ALLOWED_BINARIES = (
    DIST_DIR / "syd-backend.exe",
    DIST_DIR / "syd-backend",
)
SMOKE_SENTRY_DSN = "http://public@127.0.0.1:1/1"


def _resolve_backend_exe(argv: list[str]) -> Path:
    if len(argv) > 1:
        requested = Path(argv[1]).resolve()
        for candidate in ALLOWED_BINARIES:
            if candidate.resolve() == requested:
                return candidate
        raise ValueError(f"Nicht erlaubter Pfad fuer Smoke-Test: {argv[1]}")
    for candidate in ALLOWED_BINARIES:
        if candidate.is_file():
            return candidate
    return ALLOWED_BINARIES[0]


def main() -> int:
    exe = str(_resolve_backend_exe(sys.argv))
    token = "smoke-token"
    with tempfile.TemporaryDirectory() as data:
        # Exercise Sentry's dynamic default integrations without contacting a remote service.
        env = dict(
            os.environ,
            SYD_TOKEN=token,
            SYD_DATA_DIR=data,
            SENTRY_DSN=SMOKE_SENTRY_DSN,
        )
        proc = subprocess.Popen(  # NOSONAR
            [exe, "--no-browser", "--no-multicast", "--localsend-port", "0"],
            stdout=subprocess.PIPE,
            env=env,
            text=True,
        )
        try:
            port = None
            deadline = time.time() + 90
            while time.time() < deadline:
                line = proc.stdout.readline()
                if line.startswith("SYD_READY "):
                    port = json.loads(line[len("SYD_READY ") :])["port"]
                    break
                if proc.poll() is not None:
                    break
            if port is None:
                print("FEHLER: kein SYD_READY")
                return 1

            def call(
                path: str,
                method: str = "GET",
                auth: bool = True,
                payload: dict | None = None,
            ):
                req = urllib.request.Request(f"http://127.0.0.1:{port}{path}", method=method)
                if auth:
                    req.add_header("X-SYD-Token", token)
                if method in ("POST", "PUT"):
                    req.data = json.dumps(payload or {}).encode("utf-8")
                    req.add_header("Content-Type", "application/json")
                return urllib.request.urlopen(req, timeout=10)

            status = json.load(call("/api/status"))
            assert status["state"] == "setup", status
            assert status["telemetry_enabled"] is False, status
            html = call("/", auth=False).read().decode()
            assert '<div id="root">' in html, "Oberflaeche wird nicht ausgeliefert"
            try:
                call("/api/status", auth=False)
                print("FEHLER: API ohne Token erreichbar")
                return 1
            except urllib.error.HTTPError as exc:
                assert exc.code == 401
            # Exercise Vault (SQLCipher) and Sentry SDK dynamic integrations after setup completion.
            call(
                "/api/setup/create",
                "POST",
                payload={
                    "mode": "password",
                    "password": "smoke-test-password",
                    "telemetry_enabled": True,
                },
            )
            confirmed = json.load(
                call("/api/setup/confirm", "POST", payload={"secret": "smoke-test-password"})
            )
            assert confirmed["state"] == "ready", confirmed
            ready_status = json.load(call("/api/status"))
            assert ready_status["telemetry_enabled"] is True, ready_status
            call("/api/shutdown", "POST")
            proc.wait(timeout=20)
            print("OK: Backend startet, liefert die Oberflaeche aus und beendet sich sauber.")
            return 0
        finally:
            if proc.poll() is None:
                proc.kill()


if __name__ == "__main__":
    sys.exit(main())
