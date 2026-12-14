# Produktionsrelease: noch zu erledigen

Stand: 2026-12-09. Aktueller Stand: `main` bei `f97a127`, `version.txt` = `0.2.4-beta`. Das letzte stabile Release ist `v0.2.3`; `v0.2.4-beta` ist als Pre-Release veröffentlicht.

Diese Liste enthält nur noch offene Punkte, die für eine stabile Produktionsfreigabe relevant sind. Abgeschlossene Prüfungen stehen in `docs/SPIKES.md`. Eine Änderung von `version.txt` auf `main` startet automatisch den Release-Workflow; erst nach Abschluss der Abnahmen ändern.

## Release-Gates

### Windows-11-Installer und Bedienung

- [x] Windows-Installer auf diesem nativen Windows-System gebaut (CPython 3.11.15, NSIS 3.13).
- [ ] Tray-Menü/Beenden, tatsächlichen Autostart nach Windows-Login und Benachrichtigungen prüfen.
- [ ] Upgrade/Neuinstallation abnehmen: Archiv- und App-Daten müssen erhalten bleiben; den Autostart-Fix ebenfalls prüfen.
- [ ] Firewall-Regel mit den erforderlichen UAC-/Administratorrechten einrichten und testen.

### LocalSend und Sicherheitsprüfung

- [ ] Empfang mit der offiziellen LocalSend-App auf einem Handy sowie Peer-Discovery/Multicast im Heimnetz testen; Loopback-Tests ersetzen diese Abnahme nicht.
- [ ] Entscheiden, ob die bis zur Importbestätigung unverschlüsselte Quarantäne unter `staging/localsend` akzeptabel ist; andernfalls die Staging-Dateien schützen. (Offen, siehe [moonyxk/SaveYourDocuments#26](https://github.com/moonyxk/SaveYourDocuments/issues/26).)
- [x] Statisches Sicherheitsreview abgeschlossen: Loopback-Sidecar, API-Token-/Host-/Origin-Prüfungen und minimale Tauri-Rechte verifiziert; keine bestätigte ausnutzbare Schwachstelle. Details stehen in `docs/SPIKES.md`.
- [ ] Effektive LocalSend-Netzwerkgrenze mit Windows-Firewall und Heimnetz validieren: Der Empfänger lauscht auf `0.0.0.0`; die Firewallregel beschränkt auf `localsubnet` (`profile=any`), ihre tatsächliche Schutzwirkung wurde hier nicht geprüft.

### OCR und Erkennungsqualität

- [x] Gebündelte Tesseract-Sprachdaten `deu`/`eng`/`osd` aktiviert und alle drei zuvor übersprungenen OCR-Tests ausgeführt; die gesamte Backend-Suite bestand mit 150 Tests.
- [ ] Gold-Set aus mindestens 30 echten, anonymisierten Dokumenten mit Soll-Werten erstellen (verschiedene Dokumenttypen, schlechte Handyfotos, mehrseitige Briefe und Fristen).
- [ ] Erkennungsqualität pro Feld und Dokumenttyp bewerten, Zielwerte nach einer Baseline festlegen und erkannte Schwächen nachbessern. Synthetische Tests ersetzen keine Bewertung mit echten Dokumenten.
- [ ] Alternative OCR-Engines vergleichen und Laufzeit auf der tatsächlichen Zielhardware bewerten; die synthetische Tesseract-Baseline dieses Windows-Hosts steht in `docs/SPIKES.md`.
- [x] Verbleibende Spike- und M8-Abnahmekriterien aus `PLAN.md` vollständig abgeglichen; offene Abnahmen sind in dieser Liste erfasst.

### Datensicherung und Wiederherstellung

- [ ] Sicherung auf physischem Wechselmedium und Wiederherstellung auf einem zweiten PC testen; exFAT/NTFS, FAT32-Dateigrößenlimit sowie Wiederherstellungsschlüssel/Passwort abdecken.

### Signierung, Datenschutz und Updates

- [ ] Installer signieren und Signatur sowie SmartScreen-Verhalten auf Windows prüfen.
- [ ] Datenschutzrichtlinie durch den Produktverantwortlichen vor Release prüfen und freigeben; die Telemetrieentscheidung lautet, die bestehende Einstellung beizubehalten. Automatisierte Tests ersetzen diese Freigabe nicht.
- [ ] Nach Abschluss der Abnahmen `version.txt` auf die freizugebende stabile Version setzen, synchronisierte Manifeste prüfen und ein neues Release veröffentlichen. Danach „Update verfügbar“ und den manuellen Updateablauf mit neuer Version testen; das Programm installiert Updates nicht automatisch.

## Abnahmen vor Freigabe

- [ ] Oberfläche durch den vorgesehenen Nutzer abnehmen.
- [ ] Oberfläche durch den vorgesehenen Nutzer abnehmen, einschließlich Erststart-Assistent (Wiederherstellungsschlüssel und Firewall-Hinweis).
- [x] Produktentscheidungen festgelegt: „Platz sparen“ ist bei neuen Archiven standardmäßig an und speichert unterstützte Fotos nur dann verlustfrei als WebP, wenn das Ergebnis kleiner ist; Pixel und Abmessungen bleiben gleich, gespeicherte Einstellungen bleiben bestehen. Die OCR-Kontrastkorrektur ändert das archivierte Original nicht; die Standardschriftgröße bleibt wie bisher.
- [x] OFL-Lizenz- und Copyright-Hinweise für die lokal eingebundenen Schriften in die Frontend-Ausgabe aufnehmen.
- [x] OFL-1.1-Lizenzübersicht in `frontend/dist/THIRD-PARTY-NOTICES.txt` aufgenommen und den Windows-Installer danach aus dieser Frontend-Ausgabe gebaut.
