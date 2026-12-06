# Produktionsrelease: offene Punkte

Stand: 2026-12-06. Repository: `main` bei `731e81d`. `version.txt` steht auf `0.2.3`; das letzte GitHub-Release ist `v0.2.3` vom 10.11.2026. Auf der Win11-VM (Build 26300) wurden der Tauri-/NSIS-Installer gebaut und eine isolierte stille Installation/Deinstallation bestanden. Die interaktive Windows-11-Abnahme bleibt offen.

Diese Datei ist die zentrale Liste der noch offenen Release-Arbeiten. Abgeschlossene Tests und technische Ergebnisse stehen in `docs/SPIKES.md`. Eine Änderung von `version.txt` auf `main` startet automatisch den Release-Workflow; die Version daher erst nach den Abnahmen erhöhen.

## Release-Gates

### Windows-11-Installer und Bedienung

- [x] Tauri-/NSIS-Installer auf Windows 11 mit MSVC/`link.exe` gebaut: aktuelles Releasebundle `Save Your Documents_0.2.3_x64-setup.exe` (60,51 MiB). Stille Current-User-Installation und Deinstallation des neu gebauten Bundles in einem isolierten Verzeichnis bestanden.
- [x] Programm aus dem Installer gestartet: WebView2-Einrichtungsansicht und Sidecar-Listener bestanden; Token nur in `sessionStorage`, URL-Fragment entfernt, `localStorage` leer. Der erste Start legt den Autostart-Run-Eintrag an, den der Uninstaller entfernt; nach einem Zweitstart blieben eine App- und eine Backend-Instanz.
- [ ] Tray-Menü/Beenden, tatsächlichen Autostart nach Windows-Login und Benachrichtigungen prüfen. Upgrade/Neuinstallation mit erhaltenen App-Daten und den Autostart-Fix ebenfalls abnehmen.
- [ ] Firewall-Regel mit den erforderlichen UAC-/Administratorrechten einrichten und testen.
- [x] ZIP-Export bis zur gespeicherten Datei im eigenständigen Chromium-Browser geprüft: `dokumente-2026-12-06.zip` lag unter `%USERPROFILE%\Downloads`; ZIP-CRC, Mitgliedspfad und Nutzdaten stimmten mit der Archivdatei überein (synthetischer Beleg).

### LocalSend und Sicherheitsprüfung

- [ ] Empfang mit der offiziellen LocalSend-App auf einem Handy sowie Peer-Discovery/Multicast im Heimnetz testen; Loopback-Tests ersetzen diese Abnahme nicht.
- [x] PIN-Wiederholungsschutz implementiert und getestet: nach fünf Fehlversuchen pro IP gibt es 15 Minuten lang HTTP 429; ein erfolgreicher Versuch oder eine PIN-Änderung setzt den Zähler zurück. Er liegt im Arbeitsspeicher und wird bei einem Prozessneustart verworfen.
- [ ] Entscheiden, ob die bis zur Importbestätigung unverschlüsselte Quarantäne unter `staging/localsend` akzeptabel ist; andernfalls die Staging-Dateien schützen.
- [ ] Sicherheitsreview abschließen und dokumentieren: Sidecar nur auf Loopback, Token-Schutz, minimale Tauri-Rechte und LocalSend-Port nur im lokalen Netz.

### OCR und Erkennungsqualität

- [ ] Gold-Set aus mindestens 30 echten, anonymisierten Dokumenten mit Soll-Werten erstellen (verschiedene Dokumenttypen, schlechte Handyfotos, mehrseitige Briefe und Fristen).
- [ ] Erkennungsqualität pro Feld und Dokumenttyp an echten Dokumenten bewerten, Zielwerte festlegen und erkannte Schwächen nachbessern. Das synthetische Goldset erreichte 95 % (sauber), 94 % (Rauschen), 93 % (Foto) und 47 % (`--hard`); das belegt keine Qualität mit echten Dokumenten.
- [ ] Tesseract unter Windows mit Alternativen vergleichen und Laufzeit auf Zielhardware bewerten.
- [x] Lokale Fehlerpfade gezielt getestet: beschädigter Bildscan, leere OCR bei erneuter Verarbeitung, fehlendes Tesseract, nicht erreichbares Ollama mit Regel-Fallback, Wiederaufnahme eines unvollständigen Importstapels nach Neuerstellung des Importdienstes sowie Wiederanlauf eines unterbrochenen Jobs.
- [ ] Verbleibende Spike- und M8-Abnahmekriterien aus `PLAN.md` vollständig abgleichen; echte Dokumente und Zielhardware bleiben fuer die Qualitaets- und Laufzeitbewertung erforderlich.

### Datensicherung und Wiederherstellung

- [ ] Sicherung auf physischem Wechselmedium und Wiederherstellung auf einem zweiten PC testen; exFAT/NTFS, FAT32-Dateigrößenlimit sowie Wiederherstellungsschlüssel/Passwort abdecken. Der bisherige Software-Rundlauf mit synthetischen Daten ersetzt diese Prüfung nicht.

### Signierung, Datenschutz und Updates

- [ ] Installer signieren und Signatur sowie SmartScreen-Verhalten auf Windows prüfen.
- [x] Nutzertexte in README, Anleitung, Testanleitung, Setup, Einstellungen und Plan an das tatsächliche Verhalten angleichen: Release-Versionen senden bereinigte Fehlerdiagnosen, festgelegte Startmeldungen und anonyme Sitzungsdaten an Sentry; optionale Update-Prüfungen fragen GitHub ohne Archivdaten ab.
- [ ] Datenschutzrichtlinie und Telemetrieentscheidung durch den Produktverantwortlichen bestätigen; diese VM-Abnahme ändert die bestehende Telemetrie nicht.
- [ ] Nach Abschluss der Abnahmen `version.txt` erhöhen, synchronisierte Manifeste prüfen und ein neues Release veröffentlichen. Danach „Update verfügbar“ und den tatsächlichen manuellen Updateablauf mit neuer Version testen; das Programm installiert Updates nicht automatisch.

## Weitere Abnahmen vor Freigabe

- [x] Mittleren UI-Befund behoben: Änderungen der LocalSend-Einstellungen invalidieren den globalen Empfangsstatus.
- [x] Niedrige UI-/Accessibility-Befunde behoben: Einzahl/Mehrzahl in Import- und Diagramm-Beschriftungen sowie Hilfetexte für Anzeigename und LocalSend korrigiert.
- [ ] Oberfläche durch den vorgesehenen Nutzer abnehmen.
- [ ] Produktentscheidungen bestätigen: Originalformat bzw. optionale Komprimierung, Kontrastkorrekturen, Standardschriftgröße und ob ein Hellmodus zum Releaseumfang gehört.
- [x] Inter und JetBrains Mono über Fontsource lokal mitliefern; die Paketlizenzen sind SIL Open Font License 1.1.
- [ ] Prüfen, ob die OFL-Lizenzhinweise zusätzlich im Installer bzw. in einer Drittanbieter-Lizenzübersicht ausgeliefert werden müssen.

## Wartung, nicht unmittelbar release-blockierend

- [ ] Dependabot-Update-Lauf `47651797966` untersuchen und erneut ausführen: Der Cargo-Update-Lauf für `glib` schlug mit einem Fehler beim Parsen von `GITHUB_REGISTRIES_PROXY` fehl. CI und CodeQL auf demselben Commit waren erfolgreich.

## Optional, nur falls im Releaseumfang

- [ ] Weihnachtsmodus umsetzen: Einstellung zum Ein-/Ausschalten, lokale Dekoration, ausreichender Kontrast und Beachtung von `prefers-reduced-motion`.
