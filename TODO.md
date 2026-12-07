# Produktionsrelease: noch zu erledigen

Stand: 2026-12-07. Aktueller Stand: `main` bei `1db6f7a`, `version.txt` = `0.2.4-beta`. Das letzte stabile Release ist `v0.2.3`; `v0.2.4-beta` ist als Pre-Release veröffentlicht.

Diese Liste enthält nur noch offene Punkte, die für eine stabile Produktionsfreigabe relevant sind. Abgeschlossene Prüfungen stehen in `docs/SPIKES.md`. Eine Änderung von `version.txt` auf `main` startet automatisch den Release-Workflow; erst nach Abschluss der Abnahmen ändern.

## Release-Gates

### Windows-11-Installer und Bedienung

- [ ] Installer auf diesem nativen Windows-System bauen und testen; aktuell fehlen CPython 3.11/3.12 und NSIS, Visual Studio C++ ist vorhanden.
- [ ] Tray-Menü/Beenden, tatsächlichen Autostart nach Windows-Login und Benachrichtigungen prüfen.
- [ ] Upgrade/Neuinstallation abnehmen: Archiv- und App-Daten müssen erhalten bleiben; den Autostart-Fix ebenfalls prüfen.
- [ ] Firewall-Regel mit den erforderlichen UAC-/Administratorrechten einrichten und testen.

### LocalSend und Sicherheitsprüfung

- [ ] Empfang mit der offiziellen LocalSend-App auf einem Handy sowie Peer-Discovery/Multicast im Heimnetz testen; Loopback-Tests ersetzen diese Abnahme nicht.
- [ ] Entscheiden, ob die bis zur Importbestätigung unverschlüsselte Quarantäne unter `staging/localsend` akzeptabel ist; andernfalls die Staging-Dateien schützen.
- [ ] Sicherheitsreview abschließen und dokumentieren: Sidecar nur auf Loopback, Token-Schutz, minimale Tauri-Rechte und LocalSend-Port nur im lokalen Netz.

### OCR und Erkennungsqualität

- [ ] Tesseract-Sprachdaten `deu` auf diesem System verfügbar machen und die drei deswegen übersprungenen OCR-Tests erneut ausführen.
- [ ] Gold-Set aus mindestens 30 echten, anonymisierten Dokumenten mit Soll-Werten erstellen (verschiedene Dokumenttypen, schlechte Handyfotos, mehrseitige Briefe und Fristen).
- [ ] Erkennungsqualität pro Feld und Dokumenttyp bewerten, Zielwerte festlegen und erkannte Schwächen nachbessern. Synthetische Tests ersetzen keine Bewertung mit echten Dokumenten.
- [ ] Tesseract unter Windows mit Alternativen vergleichen und Laufzeit auf Zielhardware bewerten.
- [ ] Verbleibende Spike- und M8-Abnahmekriterien aus `PLAN.md` vollständig abgleichen.

### Datensicherung und Wiederherstellung

- [ ] Sicherung auf physischem Wechselmedium und Wiederherstellung auf einem zweiten PC testen; exFAT/NTFS, FAT32-Dateigrößenlimit sowie Wiederherstellungsschlüssel/Passwort abdecken.

### Signierung, Datenschutz und Updates

- [ ] Installer signieren und Signatur sowie SmartScreen-Verhalten auf Windows prüfen.
- [ ] Datenschutzrichtlinie und Telemetrieentscheidung durch den Produktverantwortlichen bestätigen; automatisierte Tests ersetzen diese Freigabe nicht.
- [ ] Nach Abschluss der Abnahmen `version.txt` auf die freizugebende stabile Version setzen, synchronisierte Manifeste prüfen und ein neues Release veröffentlichen. Danach „Update verfügbar“ und den manuellen Updateablauf mit neuer Version testen; das Programm installiert Updates nicht automatisch.

## Abnahmen vor Freigabe

- [ ] Oberfläche durch den vorgesehenen Nutzer abnehmen.
- [ ] Produktentscheidungen bestätigen: Originalformat bzw. optionale Komprimierung, Kontrastkorrekturen und Standardschriftgröße.
- [ ] Prüfen, ob die OFL-Lizenzhinweise zusätzlich im Installer bzw. in einer Drittanbieter-Lizenzübersicht ausgeliefert werden müssen.
