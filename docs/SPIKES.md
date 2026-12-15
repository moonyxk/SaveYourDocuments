# Spike-Ergebnisse (Stand 2026-12-06)

Entwicklungsumgebung: Linux (Codespace), Python 3.14, SQLCipher 4.12 (`sqlcipher3-wheels`). Zusaetzlich wurde die native Windows-11-Home-VM (Build 26300) erneut geprueft; die frueheren UI-/LocalSend-Workflow-Ergebnisse stammen von Build 26200. Auf Build 26300 wurden der Tauri-/NSIS-Installer gebaut und isoliert still installiert/deinstalliert. Die interaktive Windows-Abnahme bleibt offen. Windows-Ergebnisse und offene Punkte stehen in `TODO.md`; die Abnahmekriterien aus PLAN.md Abschnitt 5 sind weiterhin nur teilweise erfuellt.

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

**Windows-Teilergebnisse (siehe `TODO.md`):** In der Win11-VM bestanden Ruff/Format und 144 Backend-Tests (1 uebersprungen); Frontend-Typecheck, 7 Tests und Build liefen erfolgreich. DPAPI-Rundlauf und PyInstaller-Sidecar-Smoke-Test (Handshake, UI, Token-Schutz, sauberes Beenden) bestanden. Die BLOB- und 10.000-Dokumente-Benchmarks wurden mit synthetischen Daten ausgefuehrt. Zusaetzlich wurde eine UI-Sicherung in ein frisches Datenverzeichnis kopiert und ueber `/api/setup/open-existing` mit dem Wiederherstellungsschluessel geoeffnet; das synthetische Dokument war vollstaendig vorhanden. Kein USB- oder Zweit-PC-Test. Der Tauri-/NSIS-Build war in diesem frueheren Lauf wegen fehlendem `link.exe` nicht moeglich; der erfolgreiche Build auf Build 26300 steht im Abschnitt „Windows-11-VM: aktueller Lauf“. Die fruehere Windows-10-Pro-Abnahme mit Python 3.11 und Windows-Wheel ist davon getrennt dokumentiert.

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

**PIN-Schutz lokal getestet:** Nach fuenf Fehlversuchen pro IP wird fuer 15 Minuten HTTP 429 geliefert; erfolgreiche Authentifizierung und PIN-Wechsel setzen den Zaehler zurueck. Der Zaehler liegt im Arbeitsspeicher und wird bei einem Prozessneustart verworfen. Tests decken Sperre, Ablauf, PIN-Wechsel und Aktualisierung ueber den Dienst ab.

**Offen:** Test mit der echten LocalSend-App auf dem Handy, Multicast/Discovery im Heimnetz und Windows-Firewall.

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

**Frühere Windows-11-Teilabnahme (Build 26200; siehe `TODO.md`):** Standardkonto ohne Administratorrechte, Wechselmedien oder MSVC. Neben den Backend-/Frontend-Checks bestanden DPAPI, der PyInstaller-Sidecar-Smoke-Test, lokaler UDP-Bind sowie Start/Stop, synthetische OCR- und BLOB-Benchmarks und UI-Workflows mit einem synthetischen Beleg. Die UI-Pruefung fand einen mittleren Fehler (globaler LocalSend-Banner bleibt nach dem Umschalten zunaechst veraltet) und vier niedrige Text-/Accessibility-Befunde. Archivieren, Wiederherstellen, Papierkorb und endgueltiges Loeschen wurden geprueft. Der Ordnerexport war bytegenau; UI-Sicherung und Restore einer Kopie in einem frischen Datenverzeichnis bestanden. Der LocalSend-Loopback-Client uebertrug eine synthetische PNG bis ins Import-Staging. Die manuelle Updatepruefung meldete Version 0.2.3 als aktuell. Die ZIP-API-Antwort (HTTP 200) und ihr Inhalt wurden geprueft; das Speichern durch den Browser blieb damals unbestaetigt.

**Bei dieser früheren Teilabnahme noch offen:** Tray-Menü/Beenden, Autostart nach echtem Windows-Login, Benachrichtigungen und Upgrade/Neuinstallation; ZIP-Dateiablage im Browser (im aktuellen Lauf auf Build 26300 nachgeholt), Firewall-Regel, USB/zweiter PC, echter LocalSend-Peer und Netz-Discovery; echte Dokumente (synthetischer OCR-`--hard`-Score: 47 %), SmartScreen-Prüfung und der Updateablauf mit neuerem Release. Frühere Windows-10-Ergebnisse sind keine Win11-Abnahme. Damals lag die Quarantäne noch unverschlüsselt im Eingangsordner; inzwischen werden Upload- und LocalSend-Dateien unter `eingang/` (`eingang/batches`, `eingang/localsend`) mit einem aus dem geöffneten Archiv abgeleiteten AES-256-GCM-Schlüssel verschlüsselt.

## Windows-11-VM: aktueller Lauf (2026-12-06, Build 26300)

**Umgebung und Zusatzinstallationen:** Windows 11 Home in VirtualBox, 8 GiB RAM; Python 3.12.10, Node.js 26.14.0/npm 12.2.3, Tesseract 5.5.3 mit `deu`/`eng`/`osd`, Visual Studio 18 Community mit MSVC-Toolset 14.52 (Compiler 19.52) und Windows SDK, Rust stable 1.100.1 (`x86_64-pc-windows-msvc`), NSIS 3.13, agent-browser/Chromium sowie WebView2 Runtime (Edge 151.0.4129.59). Vor dem Test fehlten Rust/NSIS; Rust wurde ueber rustup aktiviert und NSIS benutzerbezogen installiert. Tauri lud beim Bundlebau zusaetzlich sein NSIS-Archiv und das Hilfs-DLL herunter und validierte die Hashes.

| Pruefung | Ergebnis |
|---|---|
| Ruff, Format und Backend-Tests | bestanden; 149 Tests, 89 Warnungen |
| Frontend | Typecheck, 7 Tests und Build bestanden |
| Rust | `cargo check --locked` bestanden; `cargo test --locked`: 4 Tests bestanden |
| Eingefrorenes Backend | aktueller PyInstaller-Build und `scripts/smoke-backend.py` bestanden |
| Tauri-/NSIS-Releasebundle | bestanden; aktuelles `Save Your Documents_0.2.3_x64-setup.exe`, 60,51 MiB |
| Installer | stille Current-User-Installation und Deinstallation des aktuellen Bundles in isoliertem Verzeichnis bestanden |
| Chromium-UI-Smoke-Test | lokale Einrichtungsansicht geladen, Token-Fragment aus URL entfernt, keine Konsolenfehler |
| Installierte Tauri-App | WebView2-Fenster und Sidecar-Listener gestartet; Token nur in `sessionStorage`, `localStorage` leer; Autostart-Run-Eintrag angelegt und nach Deinstallation entfernt |
| Einzelinstanz | Zweitstart nach 10 Sekunden beendet; eine App- und eine Backend-Instanz blieben aktiv |
| Synthetisches OCR-Goldset | 95 % (sauber), 94 % (Rauschen), 93 % (Foto), 47 % (`--hard`); je 133 Sollwertprüfungen |
| Browser-ZIP-Export | über die Export-UI im eigenständigen Chromium-Browser gespeichert; ZIP-CRC, Mitgliedspfad und Nutzdaten stimmten mit der Archivdatei überein (synthetischer Beleg) |

Nach dem UI-/PIN-Hardening wurden die Fehlerpfade fuer beschaedigte Bilddateien, leere OCR bei erneuter Verarbeitung, fehlendes Tesseract, nicht erreichbares Ollama (Regel-Fallback), Wiederaufnahme eines unvollstaendigen Importstapels nach Neuerstellung des Importdienstes sowie Wiederanlauf eines unterbrochenen Jobs geprueft. Der veraltete LocalSend-Banner, die Import-/Diagramm-Beschriftungen und die widerspruechlichen Hilfetexte wurden behoben; Typecheck, 7 Frontend-Tests und Build bestanden. Im isolierten Browser wechselte der globale Empfangsstatus nach dem Ausschalten von LocalSend sofort zu „aus“; der WLAN- und Quarantänehinweis war sichtbar.

Der vollständige Installerablauf wurde nicht als ein Aufruf von `scripts/build-windows.ps1` ausgefuehrt; das Skript startet mit UAC-Erhoehung und aktualisiert Tesseract. Stattdessen wurden das vorhandene Tesseract-Bundle genutzt und Frontend-, PyInstaller-, Sidecar-Smoke-, Tauri-/NSIS-Build sowie stille Installation/Deinstallation einzeln bestanden. Der Tauri-NPM-Aufruf wurde so angepasst, dass `npm run tauri:build` aus `frontend` den Projektordner findet. Tray-Menü, Autostart nach echtem Windows-Login, Benachrichtigungen und Upgrade/Neuinstallation wurden nicht geprüft.

Nicht blockierende Build-Hinweise: PyInstaller meldete den fehlenden optionalen Hidden Import `tzdata`; der Sidecar-Smoke-Test bestand. Tauri meldete einen macOS-Hinweis zur Bundle-ID mit `.app`-Endung; der NSIS-Build bestand.

**In dieser VM nicht abschliessend pruefbar:** Ohne echtes Handy/zweiten Netzwerkpeer keine LocalSend-App-, Discovery- oder Heimnetz-Firewall-Abnahme; ohne physisches Wechselmedium/zweiten PC keine USB-/Restore-Abnahme; ohne echte anonymisierte Dokumente keine Qualitätsbewertung am realen Goldset; ohne Signaturzertifikat keine SmartScreen-Abnahme; ohne neueres GitHub-Release kein Updateablauf. Diese Grenzen sind externe Voraussetzungen, keine fehlenden Testtools.

**Optionale Installationen, nicht erforderlich für den Windows-Releasebuild:** `wsl.exe` ist vorhanden, aber WSL selbst bzw. eine Linux-Distribution ist nicht installiert; Linux-Tests laufen bereits im Codespace. Ollama samt lokalem Modell und die LocalSend-Desktop-App sind ebenfalls nicht installiert. Ollama lässt sich für den optionalen lokalen Enrichment-Pfad ergänzen, benötigt aber zusätzlichen Modell-Download und Arbeitsspeicher; echte Handy-/Heimnetztests brauchen weiterhin ein separates Gerät. Als Laufwerk ist nur die virtuelle 80-GiB-VirtualBox-Platte sichtbar, kein physisches USB-Medium.

## Entscheidungen aus PLAN.md Abschnitt 8 (2026-12-09)

„Platz sparen“ ist bei neuen Archiven standardmäßig aktiv und konvertiert unterstützte Einzelbilder nur verlustfrei zu WebP, wenn die Datei dadurch kleiner wird. Pixel und Abmessungen bleiben gleich, nicht aber zwingend Dateibytes, Format oder Name. OCR-Kontrastkorrekturen wirken nur auf die Erkennung; das archivierte Bild bleibt unverändert. Die Standardschriftgröße bleibt bestehen; die Sentry-Fehlerdiagnose startet erst nach Abschluss der Ersteinrichtung und ist als Opt-out im Einrichtungsdialog sowie jederzeit unter „Einstellungen → Über das Programm“ umschaltbar. OCR-Zielwerte werden erst nach einem repräsentativen Gold-Set festgelegt (`backend/scripts/goldset.py --real`). `DATENSCHUTZ.md` liegt vor und erhält vor Release die kurze Freigabe des Produktverantwortlichen. Vollständige Drittanbieter-Lizenzhinweise (`THIRD-PARTY-NOTICES.txt`) samt Wechsel von `pillow-heif` auf `pi-heif` (LGPLv3) sind enthalten. Die Eingangs-Quarantäne unter `eingang/` ([notapng/SaveYourDocuments#26](https://github.com/notapng/SaveYourDocuments/issues/26)) wird nun mit einem vom geöffneten Archiv abgeleiteten AES-256-GCM-Schlüssel verschlüsselt.

## Nachtrag vom 2026-12-09

Auf diesem nativen Windows-System wurden die gebündelten Tesseract-Sprachdaten `deu`, `eng` und `osd` verwendet. Alle 150 Backend-Tests bestanden, einschließlich der drei zuvor übersprungenen OCR-Tests. Der bytegenaue Datei-Export-Test schaltet „Platz sparen“ ausdrücklich aus, damit er das Verhalten bei einem gespeicherten Opt-out prüft.

Die synthetische Windows-Baseline erreichte 95 % (sauber), 94 % (Rauschen) und 93 % (Handyfoto); die OCR-Zeit lag bei 1,3, 1,7 beziehungsweise 2,2 Sekunden je Seite. Das ist keine Bewertung echter Dokumente oder eines anderen OCR-Engines. Ein statisches Sicherheitsreview bestätigte Loopback-Bindung des Sidecars, API-Token-/Host-/Origin-Prüfungen und minimale Tauri-Rechte; eine ausnutzbare Schwachstelle wurde nicht bestätigt. LocalSend selbst bindet an `0.0.0.0` und ist für die Netzgrenze auf die Windows-Firewallregel `localsubnet` angewiesen; Profil- und Heimnetzverhalten bleiben ungetestet.

Der Abgleich von PLAN.md M8 mit TODO.md und den Spike-Ergebnissen ist abgeschlossen. Die synthetische 10.000-Dokumente-Messung, Fehlerpfade, Software-Backup/Wiederherstellung und die Anleitung für Anwender sind dokumentiert. Physisches Wechselmedium, Zweit-PC, echtes Handy/Heimnetz, echte Dokumente, Signierung, Upgrade und interaktive Nutzerabnahme bleiben externe Freigabepunkte in `TODO.md`.

## Entwickeln

```
cd backend
python -m venv .venv && .venv/bin/pip install -e . pytest ruff   # Windows: .venv\Scripts\
.venv/bin/python -m pytest
.venv/bin/ruff check . && .venv/bin/ruff format --check .
```
