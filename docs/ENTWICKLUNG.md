# Entwickeln und bauen

## Voraussetzungen

- Python 3.11+ (getestet mit 3.14; Windows-Installer benötigt 3.11 oder 3.12), Node 20+ (getestet mit 24 und 26.14), Rust stable
- Tesseract 5 mit `deu`, `eng`, `osd` (nur für Entwicklung und Tests; der Installer bringt eigenes mit)
- Windows-Installer: Visual Studio C++ Build Tools (x64/x86), Windows SDK und Rust-Toolchain `x86_64-pc-windows-msvc`. Die Tauri-CLI lädt bei Bedarf eine passende NSIS-Version herunter; auf der geprüften VM war NSIS 3.13 zusätzlich installiert.

## Backend

```bash
cd backend
python -m venv .venv && .venv/bin/pip install -e ".[dev]"
.venv/bin/ruff check . && .venv/bin/ruff format --check .
.venv/bin/pytest -q
```

- Die Tests nutzen echte Verschlüsselung und echte OCR auf synthetisch erzeugten deutschen Dokumenten (`tests/synth.py`). Ohne Tesseract werden die OCR-Tests übersprungen.
- Gold-Set der Erkennung: `.venv/bin/python scripts/goldset.py`
- Start im Browser ohne Hülle: `.venv/bin/python -m syd.main` (gibt `http://127.0.0.1:<port>/#token=…` aus). Hilfreiche Schalter: `--data-dir`, `--port`, `--localsend-port`, `--no-multicast`, `--no-browser`, `--ui-dir`. `--ui-dir` darf relativ aufgelöst werden (z. B. `../frontend/dist`); für die Datenpfade bleibt `..` gesperrt.
- Umgebungsvariablen: `SYD_DATA_DIR` (Datenordner), `SYD_TOKEN` (Token von der Hülle), `SYD_TESSERACT`/`SYD_TESSDATA` (eigenes Tesseract).

Unter Windows startet `start.cmd` das Programm aus dem Quellcode und wiederholt bei Bedarf
eine fehlgeschlagene Installation. Dabei wird der pip-Cache nicht verwendet; ein benötigter
Conan-Cache liegt standardmäßig in `backend\.venv\conan` und kann über `CONAN_HOME`
vorgegeben werden. Falls für die Python-Version kein SQLCipher-Wheel verfügbar ist, wird
SQLCipher aus Quelltext gebaut; dafür sind Visual Studio C++ Build Tools erforderlich.

### API-Sicherheit

Jede Anfrage braucht den Token (Header `X-SYD-Token`, für Bilder/WebSocket `?token=`), einen `Host` aus `127.0.0.1`/`localhost` und einen erlaubten `Origin`. Solange das Archiv gesperrt oder noch nicht eingerichtet ist, antwortet die API mit `423`. Erlaubt bleiben dann nur Status, Einrichtung, Entsperren und Beenden.

### Fehlerdiagnostik (Sentry)

Produktivversionen senden – sofern `telemetry_enabled` aktiv ist und erst **nach Abschluss der Ersteinrichtung (`setup_done`)** – bereinigte Fehlerereignisse, feste Start-Logs und Release-Health-Sitzungen an getrennte Sentry-Projekte für Backend, Oberfläche und Tauri-Hülle (`de.sentry.io`). Vor Abschluss des Einrichtungsdialogs wird keinerlei Netzwerkverbindung zu Sentry aufgebaut. Im Einrichtungsdialog sowie jederzeit unter „Einstellungen → Über das Programm“ lässt sich die Übertragung per Schalter ohne Neustart ein- und ausschalten; die Einstellung greift live in Oberfläche, Python-Sidecar und Rust-Hülle. Die Release-ID ist in allen Komponenten `save-your-documents@<version>` und stammt aus `version.txt`. Sitzungen sind anonym: das Backend erfasst API-Anfragen, die Oberfläche Browser-Sitzungen und die Tauri-Hülle App-Laufzeiten; es werden keine Benutzerkennungen oder Dokumentinhalte gesetzt.

Nutzer- und Anfragekontexte, URLs, Cookies, Header, Dokumentinhalte, lokale Dateipfade, Variablenwerte, Breadcrumbs und freie Logmeldungen werden nicht übertragen. Fehlertexte werden ersetzt; Stacktraces behalten nur Code-Modul, Funktion und Zeilennummer. Performance-Tracing, Session-Replays und Anhänge sind deaktiviert. Sentry erstellt neue Release-Einträge beim ersten Ereignis mit der jeweiligen Release-ID.

In Entwicklungsbuilds ist Sentry standardmäßig deaktiviert. Für lokale Prüfung können `SENTRY_SPOTLIGHT` (Backend) und `VITE_SENTRY_SPOTLIGHT` (Frontend-Build) verwendet werden; die Tauri-Hülle benötigt dafür eine lokale `SENTRY_DSN`. `SENTRY_DSN` und `VITE_SENTRY_DSN` können die Projekt-DSNs überschreiben. Das Backend erhält seine DSN in der Produktivversion von der Tauri-Hülle.

## Oberfläche

```bash
cd frontend
npm ci
npm run dev        # Vite auf :5173; Backend-URL: SYD_API=http://127.0.0.1:<port>, Token im Fragment: #token=…
npm run typecheck
npm run build      # nach frontend/dist (das Backend liefert diesen Ordner aus)
```

Alle Texte sind Deutsch. Daten holt die Oberfläche mit `@tanstack/react-query`; bei jedem Backend-Ereignis (WebSocket `/api/events`) werden aktive Abfragen neu geladen.

## Hülle (Tauri)

```bash
cd src-tauri
cargo check        # Linux braucht libwebkit2gtk-4.1-dev, libgtk-3-dev, libayatana-appindicator3-dev
```

Entwicklung mit dem Python-Quelltext statt des eingefrorenen Dienstes:

```bash
SYD_BACKEND_CMD="/pfad/zum/.venv/bin/python -m syd.main" cargo run
```

Die Hülle lädt keine eigene Oberfläche, sondern öffnet ein Fenster auf den lokalen Dienst. Sie braucht deshalb keine Tauri-Rechte für die Webansicht (`capabilities/default.json` ist leer). Tray, Autostart (`--minimized`), Einzelinstanz und Benachrichtigungen steuert allein der Rust-Teil. Alle Minute fragt er `/api/reminders/notifications` ab.

## Windows-Installer

Auf einem Windows-Rechner (oder per Workflow `CI`, Job `windows-installer`, bei Tags `v*`):

```powershell
./scripts/build-windows.ps1
```

Schritte: Oberfläche bauen, Tesseract mit deutschen Sprachdaten holen (`scripts/fetch-tesseract.ps1`), Backend mit PyInstaller einfrieren (`backend/packaging/syd-backend.spec`, onedir), Rauchtest des eingefrorenen Dienstes (`scripts/smoke-backend.py`), Tauri-NSIS-Installer bauen. Die NSIS-Vorlage (`src-tauri/installer.nsi`) überspringt bei einem Upgrade die Tauri-Wartungsseite, die sonst standardmäßig eine Deinstallation vor der Installation anbietet; neue Dateien werden direkt über die bestehende Installation installiert. Bei einer Migration von einem alten MSI/WiX-Installer bleibt Tauri-Ablauf bestehen. Die Installer-Hooks (`src-tauri/installer-hooks.nsh`) beenden vor Installation und Deinstallation laufende Prozesse und entfernen den alten Dienst, damit bei einer Neuinstallation nicht der alte liegen bleibt (tauri-apps/tauri#15134). Die Archivdatei im Datenordner wird dabei nie angefasst. Die Vorlage basiert auf Tauri CLI 2.12.4 und muss bei einem CLI-Upgrade mit der neuen Tauri-Vorlage abgeglichen werden.

Der Installer ist für `1.0.0` bewusst **nicht mit einem kostenpflichtigen EV-/OV-Zertifikat signiert**. Windows SmartScreen zeigt beim ersten Start der heruntergeladenen `.exe` daher den Hinweis „Der Computer wurde durch Windows geschützt“ („Weitere Informationen“ → „Trotzdem ausführen“). Zur Integritätsprüfung veröffentlicht der Release-Workflow zu jedem Installer eine `SHA256SUMS.txt`.

## Version und Update-Prüfung

Die Version steht **nur in `version.txt`** (Projektordner, eine Zeile wie `1.2.3`). Ändere nur diese Datei. Die üblichen Build- und Startbefehle übernehmen sie automatisch nach `backend/syd/__init__.py`, `backend/pyproject.toml`, `src-tauri/Cargo.toml`, `src-tauri/Cargo.lock`, `src-tauri/tauri.conf.json`, `frontend/package.json` und `frontend/package-lock.json`: dazu zählen der Backend-Start `python -m syd.main`, `npm run dev`, `npm run build`, `npm run typecheck`, die Tauri-NPM-Hooks, CI und `scripts/build-windows.ps1`. Das Synchronisierungsskript ist dabei ein interner Schritt und muss nicht manuell gestartet werden. Für den vollständigen Windows-Installer `.\scripts\build-windows.ps1` im Repository-Root ausführen. Falls nur der Tauri-Schritt nach vorbereitetem `frontend/dist` und `backend/dist` läuft, zuerst `python scripts\sync-version.py` und dann im Repository-Root `frontend\node_modules\.bin\tauri.cmd build` verwenden. `npm run tauri:build` aus `frontend/` findet in diesem Repository das benachbarte `src-tauri/` nicht; ein direkter `cargo run`-Aufruf umgeht außerdem den automatischen Versionsschritt. Ein Test prüft, dass alle Versionsangaben übereinstimmen.

Der Installer heißt danach `Save Your Documents_<Version>_x64-setup.exe`. Nach dem Commit auf `main` führt der Release-Workflow zunächst das Test-Gate (Frontend, Tesseract, Backend, Rust) aus, erstellt bei Erfolg automatisch ein GitHub Release mit Tag `v<Version>` und hängt den Windows-Installer sowie `SHA256SUMS.txt` an. Vorabversionen (mit Suffix wie `-beta`) werden als „pre-release“ markiert.

Die Prüfung (`backend/syd/updates.py`, Regeln aus `docs/github-api-version-check.md`) liest `GET /repos/moonyxk/SaveYourDocuments/releases?per_page=100` ohne Token, folgt dem `Link`-Header, vergleicht nach SemVer und meldet `update`, `aktuell`, `kein_release` oder `fehler`. Unter „Über das Programm → Updates“ schließt der Schalter „Beta-Updates einschließen“ zusätzlich Vorabversionen ein (`update_include_prerelease`, standardmäßig aus). Das gilt für manuelle und automatische Prüfungen; Ergebnisse des jeweils anderen Kanals werden nicht wiederverwendet. Sie lädt und installiert nichts. API: `GET /api/updates`, `POST /api/updates/check` (`{"auto": true}` nur bei eingeschalteter Einstellung `update_check_auto`, höchstens alle 12 Stunden pro unverändertem Kanal), `POST /api/updates/open` (öffnet die zuletzt gefundene Release-Seite im Browser).

## Was wo gespeichert wird

| Was | Wo |
|---|---|
| Archiv (verschlüsselt) | `%APPDATA%\SaveYourDocuments\archiv.syd` (frei wählbar beim Einrichten) |
| Schlüssel (Schlüsselmodus) | `%APPDATA%\SaveYourDocuments`, per DPAPI an das Windows-Konto gebunden |
| Konfiguration | `config.json` im Datenordner (keine Geheimnisse) |
| Sicherungen | Unterordner `sicherungen` oder frei gewählter Ordner |
| Logs | Unterordner `logs`, pro Tag eine Datei, ohne Dokumentinhalte |
| Eingangs-Quarantäne (Upload & LocalSend) | Unterordner `eingang` (`eingang/batches`, `eingang/localsend`), mit einem aus dem geöffneten Archiv abgeleiteten AES-256-GCM-Schlüssel verschlüsselt (bei gesperrtem Archiv unlesbar) |
