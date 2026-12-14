# Save Your Documents

Ein lokales Programm für Windows 11, das wichtige Dokumente (Versicherung, Kauf, Behörden, Verträge) vom Handy oder per Upload entgegennimmt, **selbst erkennt**, was es ist, und alles durchsuchbar in **einer verschlüsselten Datei** speichert. Es erinnert an Zahlungs- und Kündigungsfristen und wertet Ausgaben aus.

- **Lokale Verarbeitung:** Archiv, Texterkennung und Speicherung bleiben auf deinem Computer; kein Konto, Cloud-Speicher oder KI-Dienst im Internet. Release-Versionen senden optional (abwählbar beim ersten Start und jederzeit in den Einstellungen, vor Abschluss der Einrichtung komplett inaktiv) bereinigte Fehlerdiagnosen, feste Start-Logs und anonyme Release-Health-Sitzungsdaten an Sentry (`de.sentry.io`), ohne Nutzerkennungen oder Dokumentinhalte. Die optionale Update-Prüfung fragt GitHub-Releases ohne Archivdaten ab. Details: [DATENSCHUTZ.md](DATENSCHUTZ.md).
- **Eine Datei:** das ganze Archiv (Originale, Texte, Vorschaubilder, Daten) liegt verschlüsselt in `archiv.syd`. Für eine Sicherung bei laufendem Programm **Einstellungen → Sicherung und Speicher → Jetzt sichern** verwenden. Die geöffnete Archivdatei nicht direkt kopieren: Dabei können aktuelle Änderungen fehlen. Alternativ das Programm vollständig beenden und erst dann die Archivdatei kopieren.
- **Papierkorb:** Löschen verschiebt Dokumente zunächst in den Papierkorb. Wiederherstellen und endgültiges Löschen sind dort getrennte Schritte; frühere Sicherungen können weiterhin Kopien enthalten.
- **Deutsch**, dunkle Oberfläche, für Laien gemacht.

## Für Anwender

Installation, erster Start und Alltag: [docs/ANLEITUNG.md](docs/ANLEITUNG.md).

## Aufbau

| Teil | Ordner | Technik |
|---|---|---|
| Hülle (Tray, Autostart, Einzelinstanz, Benachrichtigungen) | `src-tauri/` | Tauri 2 (Rust) |
| Hintergrunddienst (API, Verschlüsselung, Erkennung, LocalSend) | `backend/` | Python, FastAPI, SQLCipher, Tesseract |
| Oberfläche | `frontend/` | React, TypeScript, Vite, Tailwind |
| Klickprototyp (historisch) | `prototype/` | HTML |

Die Hülle startet den Hintergrunddienst als Prozess, bekommt über `SYD_READY {"port": …}` den Port und öffnet ein Fenster auf `http://127.0.0.1:<port>`. Ein zufälliges Token, das nur die Hülle kennt, schützt jede Anfrage. Der Dienst hört ausschließlich auf `127.0.0.1`.

Planung und Entscheidungen: [PLAN.md](PLAN.md), Designsystem: [DESIGN.md](DESIGN.md), Messergebnisse und Stand der Spikes: [docs/SPIKES.md](docs/SPIKES.md).

## Entwickeln

Du möchtest den Code verstehen und selbst daran arbeiten? Die [Einsteiger-Doku zum Projektaufbau](docs/CODE_VERSTEHEN.md) erklärt Frontend, Backend und Tauri mit Codebeispielen und kleinen Übungen.

Alles dazu: [docs/ENTWICKLUNG.md](docs/ENTWICKLUNG.md). Kurzfassung:

```bash
cd backend && python -m venv .venv && .venv/bin/pip install -e ".[dev]"
.venv/bin/pytest -q                              # Tests (OCR-Tests brauchen Tesseract mit deu)
cd ../frontend && npm ci && npm run build        # Oberfläche nach frontend/dist
cd ../backend && .venv/bin/python -m syd.main    # öffnet http://127.0.0.1:<port>/#token=…
```

## Stand

Auf der Windows-11-Home-VM (Build 26300) bestanden Ruff/Format, 149 Backend-Tests, Frontend-Typecheck/7 Tests/Build, `cargo check --locked` und vier Rust-Tests. Der PyInstaller-Sidecar-Smoke-Test sowie der Tauri-/NSIS-Releasebuild bestanden; der Installer ließ sich isoliert installieren, starten und deinstallieren. Am 2026-12-09 wurde der aktuelle `0.2.4-beta`-Installer auf dem nativen Windows-System gebaut; mit dem gebündelten Tesseract samt `deu` bestanden alle 150 Backend-Tests einschließlich der OCR-Tests. Die Produktionsabnahme ist noch nicht abgeschlossen; alle aktuell offenen Freigabepunkte stehen in [TODO.md](TODO.md). Details: [docs/SPIKES.md](docs/SPIKES.md).

## Lizenz, Datenschutz & Sicherheit

- Lizenz: [LICENSE](LICENSE) (MIT) · Drittanbieter-Lizenzen: [`frontend/public/THIRD-PARTY-NOTICES.txt`](frontend/public/THIRD-PARTY-NOTICES.txt)
- Datenschutz: [DATENSCHUTZ.md](DATENSCHUTZ.md)
- Sicherheitsrichtlinie: [SECURITY.md](SECURITY.md) · Änderungen: [CHANGELOG.md](CHANGELOG.md)
