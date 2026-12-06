# Offene Punkte

Stand: 2026-12-06. Auf einer Windows-11-Home-VM (Build 26200) wurde eine Teilabnahme durchgeführt. Eine vollständige Windows-11-Abnahme fehlt weiterhin; priorisierte Restpunkte stehen in `rein-todo.md`, technische Details in `docs/SPIKES.md` und `PLAN.md` Abschnitt 10.

## 1. Windows-11-VM (2026-12-06)

Umgebung: Windows 11 Home Build 26200, Standardkonto ohne Administratorrechte, CPython 3.12.10, Node 26.14.0, Tesseract 5.5.3 (`deu`, `eng`, `osd`) und Rust 1.100.1. MSVC/`link.exe`, Wechselmedien und ein Zweit-PC waren nicht verfügbar.

### Bestanden

- [x] Backend: `ruff check .`, `ruff format --check .` und `pytest -q`: 144 bestanden, 1 übersprungen (Visual-Studio-Installer nicht verfügbar).
- [x] Frontend: `npm run typecheck`, `npm test` (7 Tests) und `npm run build`.
- [x] DPAPI-Rundlauf; PyInstaller-Sidecar-Smoke-Test mit Start/Handshake, UI-Auslieferung, Token-Schutz und sauberem Beenden.
- [x] LocalSend-UDP-Port 53317 ließ sich binden; der Transport startete und stoppte erfolgreich. Zusätzlich wurde eine synthetische PNG mit einem LocalSend-v2.2-Client über HTTPS/Loopback übertragen: Zertifikatsfingerabdruck geprüft, unbekanntes Gerät in der UI ohne Vertrauensspeicherung angenommen und SHA-256 der gestagten Datei verglichen. Ein echter Peer-/Heimnetztest steht aus.
- [x] Synthetisches OCR-Gold-Set: Standard 126/133 (95 %), `--noise` 125/133 (94 %), `--photo` 124/133 (93 %), `--hard` 62/133 (47 %). Echte Dokumente wurden nicht getestet.
- [x] BLOB-Benchmarks: 500 × 4 MiB: 2.097 MB Nutzdaten, 2.120 MB Datei (+1,07 %), Schreiben 60 MB/s, Lesen 363 MB/s, Backup 20,9 s, Integritätsprüfung 11,5 s. 10.000 synthetische Dokumente à 0,01 MiB: 105 MB Nutzdaten, 114 MB Datei (+8,32 %), Schreiben 2 MB/s, Lesen 118 MB/s, Backup 1,9 s, Integritätsprüfung 1,3 s.
- [x] UI-Abnahme mit synthetischem Beleg im isolierten Archiv: Erststart (8 Tour-Schritte), Import/OCR/Prüfen, manuelle Korrektur, Suche/Filter, Frist, Auswertung, Ordnerexport, Sicherung/Integritätsprüfung, manuelle Updateprüfung sowie Archivieren/Wiederherstellen/Papierkorb/endgültiges Löschen. Die Korrektur blieb nach Abbruch der Neuerkennung erhalten; der Ordnerexport war bytegenau identisch zum Original; der Testbeleg wurde am Ende endgültig gelöscht.
- [x] Sicherung/Wiederherstellung: Über „Jetzt sichern“ wurde eine 573.440-Byte-Sicherung im isolierten Archiv erstellt. Eine Kopie in einem frischen Datenverzeichnis ließ sich über `/api/setup/open-existing` mit dem Wiederherstellungsschlüssel öffnen; das eine synthetische Dokument stimmte bei Firma, Datum und Betrag überein. Kein Wechselmedium oder Zweit-PC beteiligt.
- [x] ZIP-Antwort: Die UI löste den Export aus und der Loopback-Endpunkt antwortete mit HTTP 200 (`application/zip`). Die Browser-Automation brach den Dateidownload ab; dieselbe Anfrage wurde lokal gespeichert und geprüft: gültiges ZIP mit 105.176 Byte, genau einem Eintrag und passender PNG-Signatur; SHA-256 stimmt mit der synthetischen Quelldatei überein.
- [x] Manuelle Updateprüfung gegen öffentliche GitHub-Releases: Version 0.2.3 wurde als aktuell gemeldet. Automatische Updates blieben deaktiviert.

### UI-Befunde und nicht verifizierte Ergebnisse

- [ ] **Medium:** Der globale Empfangs-Banner aktualisiert den LocalSend-Status nach dem Umschalten nicht sofort; Navigation weg und zurück aktualisiert ihn.
- [ ] **Niedrig (4):** Falsche Einzahl im Import-Accessibility-Namen, falscher Plural im Analytics-Diagrammknopf, widersprüchlicher Hilfetext für den Anzeigenamen-Schalter und widersprüchlicher Hilfetext für den LocalSend-Schalter.
- [ ] ZIP-Download bis zur Windows-Dateiablage: Die Browser-Automation meldete einen abgebrochenen Download. API-Antwort und ZIP-Inhalt sind geprüft; ob der normale Browser den Download auf Datenträger speichert, bleibt offen. Kein belegter Produktfehler.

### Noch offen bzw. in dieser VM blockiert

- [ ] Vollständiger Tauri-/NSIS-Installer: `cargo check --locked` scheiterte an fehlendem `link.exe`/Visual-Studio-Build-Tools. Daher wurden Installer, Tray-Symbol, Autostart, Einzelinstanz und Windows-Benachrichtigungen auf dieser Win11-VM nicht abgenommen. Frühere Windows-10-Ergebnisse ersetzen diese Abnahme nicht.
- [ ] Windows-Firewall-Regel (UAC/Adminrechte fehlen); USB/exFAT/NTFS, FAT32-Grenze und Öffnen auf einem zweiten PC (keine Wechselmedien/kein Zweit-PC). Der Software-Sicherungsrundlauf ist oben mit synthetischen Daten geprüft.
- [ ] LocalSend mit echter App und Peer sowie Discovery/Multicast im Heimnetz; die Loopback-Clientsimulation ersetzt diese Abnahme nicht.
- [ ] Code-Signing/SmartScreen sowie „Update verfügbar“ und tatsächlicher Updateablauf mit neuerem Release.
- [ ] OCR mit echten, anonymisierten Dokumenten; insbesondere ist der synthetische `--hard`-Score von 47 % nicht ausreichend für eine reale Qualitätsaussage.

## 2. Frühere Windows-Installer-Abnahme (als Windows 10 Pro dokumentiert)

Diese Ergebnisse stammen aus einem früheren Lauf und sind keine Windows-11-Abnahme.

- [x] Gebauten NSIS-Installer installieren, starten, deinstallieren
- [x] Neuinstallation über eine laufende Version
- [x] PyInstaller-Dienst: baut und startet er (Windows-Wheel für `sqlcipher3`, gewählte Python-Version)
- [x] Tray-Symbol, Autostart, Einzelinstanz (Tray nur indirekt: Start bricht bei Fehler ab, Fenster-Schließen lässt Prozess und Backend laufen; Symbol selbst bitte einmal per Auge prüfen)
- [ ] Windows-Benachrichtigungen
- [x] Schlüssel an das Windows-Konto binden (DPAPI)
- [ ] Windows-Firewall-Regel für LocalSend
- [x] Signaturstatus des Installers geprüft (`NotSigned`); SmartScreen-Akzeptanz bleibt offen
- [x] „Release-Seite öffnen“ öffnet den Standardbrowser (`webbrowser.open`)
- [ ] USB-Test: Archiv auf exFAT/NTFS, FAT32-Limit, Öffnen an einem zweiten PC
- [x] Blob-Benchmark auf Windows (`python scripts/bench_blobs.py 500 4`)

Windows-Lauf (01.11.2026, Python 3.11): Backend 84 bestanden, 3 übersprungen; Ruff und Frontend-Build erfolgreich. DPAPI-Rundlauf erfolgreich. Der Blob-Benchmark mit 500 Fotos à 4 MB ergab 123 MB/s Schreiben, 406 MB/s Lesen und einen erfolgreichen Integritätstest.

Installer-Lauf (Windows 10 Pro 26200, ohne Administratorrechte, Python 3.11.15; Rust, NSIS, Tesseract, MSVC Build Tools per winget nachinstalliert): `scripts/build-windows.ps1` baut Installer (71,5 MiB, unsigniert). `smoke-backend.py` gegen die gebaute Exe: OK. Stiller Install, Start (Fenster, ein Backend, nur 127.0.0.1), zweiter Start (beendet sich, Einzelinstanz), Neuinstallation über die laufende App und Deinstallation bei laufender App (Prozesse beendet, Ordner und Registry-Eintrag weg) liefen fehlerfrei. Autostart-Run-Eintrag beim ersten Start gesetzt. Gefundener und behobener Fehler: Das eingefrorene Backend startete nicht (`DLL load failed while importing _ssl`), weil PyInstaller die OpenSSL-DLL von Tesseract aus dem PATH statt der von Python einsammelte (Fix in `backend/packaging/syd-backend.spec`).

Autostart-Marker: Der Uninstaller entfernt bei einer vollständigen Deinstallation jetzt zusätzlich `autostart-eingerichtet`, ohne die übrigen App-Daten zu löschen. Damit kann eine spätere Installation Autostart erneut einrichten. Ein erneuter Test mit dem gebauten Installer steht noch aus.

Nicht ausgeführt: Firewall-Regel (braucht UAC-Bestätigung, es wurde keine Regel angelegt), Benachrichtigungen (brauchen echte Frist bei entsperrtem Archiv), USB/exFAT/FAT32 (kein Laufwerk, kein zweiter PC), SmartScreen (Installer ist unsigniert, nur Signaturstatus `NotSigned` geprüft).

## 3. LocalSend im echten Netz

- [ ] Empfang mit der echten LocalSend-App auf dem Handy und Peer-Discovery/Multicast im Heimnetz. Die lokale UDP-Bindung und Transport-Start/Stop wurden in der Win11-VM getestet, ein echter Netz-Peer nicht.
- [ ] PIN-Wiederholungsschutz ergänzen und prüfen
- [ ] Quarantäne unter `staging/localsend` liegt bis zur Bestätigung unverschlüsselt: verschlüsseln oder bewusst akzeptieren

## 4. Erkennung mit echten Dokumenten (S3/S4)

- [x] Synthetisches Gold-Set unter Windows gemessen (Ergebnisse in Abschnitt 1); ein synthetischer Test ersetzt keine echten Dokumente.
- [ ] Gold-Set aus mindestens 30 echten, anonymisierten Dokumenten mit Soll-Werten erstellen und OCR/Extraktion pro Dokumenttyp bewerten
- [ ] Erkennungsqualität pro Dokumenttyp prüfen, Schwächen nachbessern
- [ ] Abnahmekriterien aus `PLAN.md` Abschnitt 5 komplett durchgehen

## 5. Update-Funktion

- [x] Erstes GitHub-Release angelegt: `v0.2.3` (2026-11-10)
- [x] Manuelle Updateprüfung: `v0.2.3` wird als aktuell erkannt; automatische Updates blieben deaktiviert.
- [ ] Version erhöhen, Release veröffentlichen und „Update verfügbar“ sowie den tatsächlichen Updateablauf mit neuerem Release prüfen
- [x] Update-Funktion in `PLAN.md` und `docs/SPIKES.md` dokumentiert

## 6. Weitere Punkte aus PLAN.md

- [x] `scripts/smoke-backend.py` gegen die gebaute Windows-Exe laufen lassen (S1)
- [ ] Autostart-Fix mit neu gebautem Installer prüfen: deinstallieren (App-Daten behalten), neu installieren und Run-Eintrag kontrollieren
- [ ] Code-Signing des Installers, SmartScreen prüfen
- [x] Performance-Test mit 10.000 synthetischen Dokumenten (Messwerte in Abschnitt 1; echte Dokumentverteilungen bleiben unbewertet)
- [ ] OCR-Vergleich Tesseract gegen Alternativen unter Windows (S4)
- [ ] Sicherheitsreview formal abhaken (Sidecar nur 127.0.0.1, Token, minimale Tauri-Rechte, LocalSend-Port nur im LAN)
- [ ] Abnahme der Oberfläche durch Nils

## 7. Entscheidungen von Nils (PLAN.md Abschnitt 8, bis dahin Arbeitsannahmen)

- [ ] Originalformat: unverändert mit optionalem „Platz sparen“ oder verkleinern?
- [ ] DESIGN.md-Kontraste auf 4,5:1 anpassen oder unverändert lassen?
- [ ] Schriftgröße: 14 px oder 16 px mit einstellbarer Größe?
- [ ] Hell-Variante später ergänzen?
- [ ] Gold-Set (S3): 30 echte Dokumente sammeln und anonymisieren, auch schlechte Handyfotos und mehrseitige Briefe

## 8. Neue Funktion: Weihnachtsmodus

- [ ] Button (an/aus) in den Einstellungen, Zustand als Einstellung speichern
- [ ] Bei „an“: Weihnachtsmützen (z. B. auf Logo/Symbolen) und Lichterketten (z. B. am oberen Rand und an Karten) passend zum Design anzeigen
- [ ] Rein dekorativ, lokal (keine externen Bilder), Kontrast und Lesbarkeit bleiben erhalten
- [ ] Bewegung abschaltbar (`prefers-reduced-motion`)

## 9. Sonstiges

- [ ] Schriften Inter/JetBrains Mono lokal mitliefern (Lizenz prüfen), bisher Systemschrift-Fallback
- [ ] Offene Fragen aus `PLAN.md` Abschnitt 8 (aktuell Arbeitsannahmen) mit dem Nutzer bestätigen
