# Spike-Ergebnisse (Stand 2026-12-06)

Entwicklungsumgebung: Linux (Codespace), Python 3.14, SQLCipher 4.12 (`sqlcipher3-wheels`). Am 2026-12-06 fand zusaetzlich eine Teilabnahme auf einer Windows-11-Home-VM (Build 26200) statt. **Eine vollstaendige Abnahme auf Windows 11 fehlt weiterhin.** Windows-Ergebnisse und offene Punkte sind in `TODO.md` dokumentiert; die Abnahmekriterien aus PLAN.md Abschnitt 5 sind nur teilweise erfuellt.

## S2: SQLCipher + FTS5 + Einzeldatei (`backend/syd/vault.py`)

| Kriterium | Ergebnis |
|---|---|
| Verschluesselte DB mit FTS5, durchsuchbar | bestanden (Linux). `ENABLE_FTS5` aktiv, Umlaute/Diakritika per `unicode61 remove_diacritics 2`, Suchtext wird als Woerter behandelt (kein FTS-Syntax, getestet mit Injection-Eingabe) |
| Datei ohne Schluessel unlesbar, falscher Schluessel abgelehnt | bestanden, kein Klartext in der Datei |
| Missing-File-Verhalten | `VaultMissingError`, es wird **kein** leeres Archiv angelegt |
| Inkrementeller BLOB-I/O | bestanden (`open_blob`, 256-KiB-Stuecke) |
| Rekey Schluessel <-> Passwort | bestanden. Es gilt immer nur ein Schluessel (der alte wird nach dem Rekey abgelehnt) |
| Wiederherstellungsschluessel | 32 Byte, Base32 in 4er-Gruppen, Rundlauf getestet. Gilt nur im Schluesselmodus, nach Wechsel auf Passwort ist er ungueltig. Die UI muss nach jedem Wechsel zu Schluesselmodus einen neuen anzeigen |
| Sicherung per Backup-Funktion | bestanden, Kopie oeffnet mit demselben Schluessel, Ueberschreiben wird abgelehnt |
| Papierkorb und endgültiges Löschen | Trigger erlauben das endgültige Entfernen nur für zuvor in den Papierkorb verschobene Dokumente; `audit_log` bleibt append-only und speichert nur IDs und Ereignisse |
| Audit-Log nur IDs | `audit()` akzeptiert nur Ganzzahl-IDs und Feldnamen `[a-z0-9_]`, getestet |
| Seitengroesse | 8192 funktioniert, muss aber bei **jedem** Oeffnen gesetzt werden (SQLCipher speichert sie nicht) |

**Messung** (`python scripts/bench_blobs.py 500 4`, Zufallsdaten, SSD im Codespace): 500 Fotos a 4 MB = 2097 MB Nutzdaten, Datei 2119 MB (Overhead +1,06 %), Schreiben 128 MB/s, Lesen 437 MB/s, Backup 16,5 s, Integritaetspruefung 12,7 s. Die Win11-VM-Messung mit synthetischen Daten steht in `TODO.md`; Ergebnisse mit echten Scans bleiben offen.

**Windows-Teilergebnisse (siehe `TODO.md`):** In der Win11-VM bestanden Ruff/Format und 144 Backend-Tests (1 uebersprungen); Frontend-Typecheck, 7 Tests und Build liefen erfolgreich. DPAPI-Rundlauf und PyInstaller-Sidecar-Smoke-Test (Handshake, UI, Token-Schutz, sauberes Beenden) bestanden. Die BLOB- und 10.000-Dokumente-Benchmarks wurden mit synthetischen Daten ausgefuehrt. Zusaetzlich wurde eine UI-Sicherung in ein frisches Datenverzeichnis kopiert und ueber `/api/setup/open-existing` mit dem Wiederherstellungsschluessel geoeffnet; das synthetische Dokument war vollstaendig vorhanden. Kein USB- oder Zweit-PC-Test. Die fruehere Windows-10-Pro-Abnahme mit Python 3.11 und Windows-Wheel ist davon getrennt dokumentiert.

**Noch offen:** vollstaendige Abnahme auf Windows 11, USB-Test (exFAT/NTFS, FAT32-Limit), Oeffnen an einem zweiten PC und Messungen mit echten Scans. Der vollstaendige Tauri-/NSIS-Build war in der Win11-VM wegen fehlendem `link.exe`/Visual-Studio-Build-Tools nicht moeglich.

## S5: LocalSend-Empfaenger (`backend/syd/localsend.py`)

Grundlage: Protokoll v2.2 (https://github.com/localsend/protocol), implementiert wurde die Empfaengerseite: `info`, `register`, `prepare-upload` (PIN, Teil-Annahme), `upload`, `cancel`, Multicast-Ankuendigung und HTTP-`register` als Antwort, selbstsigniertes Zertifikat mit SHA-256-Fingerabdruck. Eigener Code, keine Uebernahme aus der LocalSend-App (Lizenzfrage damit nicht beruehrt).

| Kriterium | Ergebnis |
|---|---|
| Mehrere Fotos als ein Stapel in der Quarantaene | bestanden (Test mit 3 Dateien, ein `on_batch`-Aufruf) |
| Unbekannte Geraete nicht stillschweigend akzeptiert | bestanden: Standard-Entscheider lehnt ab, Timeout = Ablehnung, Vertrauensliste ueberspringt die Rueckfrage |
| Annahme/Ablehnung, Teil-Annahme | bestanden |
| Absicherung | nur Bild/PDF (Absenderangabe **und** Dateikopf), Groessenlimit, bereinigte Dateinamen (Pfad, Windows-Sonderzeichen, reservierte Namen), SHA-256-Pruefung (422), nur eine Sitzung gleichzeitig (409, veraltete Sitzungen laufen ab), Token pro Datei plus Absender-IP, Rate-Limit (429), Abbruch raeumt die Quarantaene auf |
| HTTPS mit selbstsigniertem Zertifikat | bestanden (echter uvicorn-Server in einem Test) |

**Bekannte Grenze:** LocalSend v2.2 unterstuetzt Client-Zertifikate fuer HTTPS-Registrierungen; SaveYourDocuments verwendet dafuer seine gespeicherte Geraeteidentitaet. Der HTTPS-Empfaenger fordert fuer eingehende Uploads jedoch aktuell kein Client-Zertifikat an. Die Vertrauensliste beruht deshalb weiterhin auf der **behaupteten** Kennung aus der Anfrage und ist faelschbar. Empfehlung: Auto-Annahme erst nach bewusster Aktivierung, im Zweifel immer Rueckfrage. `Receiver(trusted_fingerprints=...)` ist standardmaessig leer.

**Windows-Teilergebnis:** UDP-Port 53317 liess sich in der Win11-VM binden; der Transport startete und stoppte. Ein synthetischer LocalSend-v2.2-Client uebertrug eine PNG per HTTPS an `127.0.0.1:53317`; der Zertifikatsfingerabdruck stimmte, die unbekannte Anfrage wurde in der UI ohne Vertrauen angenommen und die gestagte Datei per SHA-256 verglichen. Ein echter LocalSend-Peer, Discovery/Multicast im Heimnetz und die Windows-Firewall wurden nicht getestet.

**Offen:** Test mit der echten LocalSend-App auf dem Handy, Multicast/Discovery im Heimnetz, Windows-Firewall und PIN-Wiederholungsschutz.

## M0b: Klickprototyp (`prototype/index.html`)

Eine HTML-Datei ohne Abhaengigkeiten, Doppelklick zum Oeffnen. Enthaelt Startansicht, Fotos sortieren (Mehrseiter bilden), Pruefansicht mit Konfidenz, "Neue Firma"-Dialog, Verknuepfungsvorschlag, Dokumentliste mit Suche/Filtern, Fristen-Zeitleiste, Auswertung (Tabelle und Diagramme), Einstellungen (Schriftgroesse, Metadaten im Namen). Durchgehend per Playwright-Klicktest geprueft (kein Konsolenfehler), Mobilbreite (420 px) ohne Seitenmenue.

Umgesetzte Korrekturen an DESIGN.md (4.8.1), Kontrast nach WCAG nachgerechnet:

| Stelle | DESIGN.md | Prototyp |
|---|---|---|
| Platzhalter, Zeitstempel | `text-faint` 3.04 bis 3.96 | `text-muted` 5.78 |
| Primary-Button | `accent-primary` 3.68 | `#2563eb` 5.17 |
| Danger-Button | `error` 3.76 | `#b91c1c` 6.47 |
| Aktiver Menuepunkt | Blau auf Blau 2.37 | weiss auf `accent-muted` 8.72 |
| `info` | 4.19 | `#a78bfa` 6.52 |
| Akzent als Text | 3.99 auf Hover | `#60a5fa` 5.77 bis 6.98 |
| Fehlertext | `error` 4.71 | `#f87171` 6.41 |
| Grundschrift | 14 px | 16 px, einstellbar 14/16/18 |

Status wird nie nur ueber Farbe gezeigt (Symbol + Text: ✓ sicher, ▲ bitte pruefen, ● offen). Schriften: im Prototyp Systemschrift-Fallback, Inter/JetBrains Mono muessen in der App lokal mitgeliefert werden (Lizenz pruefen).
Nicht umgesetzt im Prototyp: Hell-Variante, Tastaturkuerzel der Pruefansicht, Erststart-Assistent.

## Gesamtstand nach Umsetzung von M1 bis M8 (Linux)

Verifiziert unter Linux (Codespace):

- Backend: 75 Tests (Verschluesselung, Dienste, API, LocalSend-Dienst, OCR auf synthetischen Dokumenten), `ruff` sauber.
- Oberflaeche: Ende-zu-Ende mit Playwright/Chromium gegen das echte Backend durchgespielt (Einrichtung mit Wiederherstellungsschluessel, Upload, Sortieren, Erkennung, Pruefen inkl. neue Firma und Fristbestaetigung, Dokumente, Fristen, Auswertung, Export, Einstellungen). Keine Konsolen- oder HTTP-Fehler.
- Huelle (Tauri 2): `cargo build` und Start unter Xvfb: Fenster erscheint, Backend wird gestartet (`SYD_READY`, Token) und nach Beenden der Huelle ueber `--parent-pid` wieder beendet.
- Gefundene und behobene Fehler beim Gesamttest: `/api/shutdown` war vor Einrichtung gesperrt (423); Backend beendete sich nach dem Beenden nicht, solange eine Oberflaeche per WebSocket verbunden war (jetzt Trennung erkannt und `timeout_graceful_shutdown=5`); Abfrage-Schluessel kollidierten zwischen Ansichten (Absturz in Dokumente); die CSP blockierte inline eingebettete Schriften.

**Windows-11-Teilabnahme (siehe `TODO.md`):** Windows 11 Home Build 26200, Standardkonto ohne Administratorrechte, Wechselmedien oder MSVC. Neben den Backend-/Frontend-Checks bestanden DPAPI, der PyInstaller-Sidecar-Smoke-Test, lokaler UDP-Bind sowie Start/Stop, synthetische OCR- und BLOB-Benchmarks und UI-Workflows mit einem synthetischen Beleg. Die UI-Pruefung fand einen mittleren Fehler (globaler LocalSend-Banner bleibt nach dem Umschalten zunaechst veraltet) und vier niedrige Text-/Accessibility-Befunde. Archivieren, Wiederherstellen, Papierkorb und endgueltiges Loeschen wurden geprueft. Der Ordnerexport war bytegenau; UI-Sicherung und Restore einer Kopie in einem frischen Datenverzeichnis bestanden. Der LocalSend-Loopback-Client uebertrug eine synthetische PNG bis ins Import-Staging. Die manuelle Updatepruefung meldete Version 0.2.3 als aktuell. Die ZIP-API-Antwort (HTTP 200) und ihr Inhalt wurden geprueft; das Speichern durch den Browser blieb wegen eines abgebrochenen Automationsdownloads unbestaetigt.

**Noch offen:** Tauri-/NSIS-Installer und damit Win11-Tray, Autostart, Einzelinstanz und Windows-Benachrichtigungen; ZIP-Dateiablage im normalen Browser, Firewall-Regel, USB/zweiter PC, echter LocalSend-Peer und Netz-Discovery; echte Dokumente (synthetischer OCR-`--hard`-Score: 47 %), Code-Signing/SmartScreen und der Updateablauf mit neuerem Release. Fruehere Windows-10-Ergebnisse sind keine Win11-Abnahme. Die LocalSend-Quarantaene liegt bis zur Bestaetigung unverschluesselt unter `staging/localsend`.

## Arbeitsannahmen fuer die offenen Fragen (PLAN.md Abschnitt 8)

Ohne Rueckmeldung von Nils wurde jeweils die Empfehlung aus dem Plan angenommen: Original unveraendert (Option B), Kontrastkorrekturen uebernommen, 16 px Grundschrift mit Einstellung, keine Hell-Variante. Aenderbar ohne grossen Aufwand.

## Entwickeln

```
cd backend
python -m venv .venv && .venv/bin/pip install -e . pytest ruff   # Windows: .venv\Scripts\
.venv/bin/python -m pytest
.venv/bin/ruff check . && .venv/bin/ruff format --check .
```
