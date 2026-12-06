# Priorisierte nächste Schritte

Stand: 2026-12-06. Die Teilabnahme der Windows-11-Home-VM und ihre Ergebnisse stehen in `TODO.md`. Der synthetische 10.000-Dokumente-Benchmark ist erfolgt; reale Dokumente und Zielhardware bleiben unbewertet.

## 1. UI-Befunde aus der Windows-11-Abnahme

- [ ] **Medium:** Globaler Empfangs-Banner übernimmt LocalSend-Schalteränderungen nicht sofort.
- [ ] **Niedrig (4):** Zwei fehlerhafte Singular-/Pluralformen sowie widersprüchliche Hilfetexte für Anzeigename und LocalSend korrigieren.

## 2. Windows- und LocalSend-Abnahme

- [ ] Tauri-/NSIS-Installer auf Windows 11 mit MSVC/`link.exe` bauen und Installer, Tray, Autostart, Einzelinstanz sowie Benachrichtigungen abnehmen. Die frühere Windows-10-Abnahme genügt dafür nicht.
- [ ] Windows-Firewall-Regel sowie USB-/Backup-Test (exFAT/NTFS, FAT32-Grenze, Öffnen auf einem zweiten PC)
- [ ] Empfang und Multicast/Discovery mit der echten LocalSend-App im Heimnetz testen; lokaler UDP-Bindungs- und Start/Stop-Test ist bereits erfolgt.
- [ ] PIN-Wiederholungsschutz ergänzen und testen
- [ ] Entscheiden, ob die bis zur Bestätigung unverschlüsselte LocalSend-Quarantäne akzeptabel ist oder geändert werden muss

## 3. Erkennung mit echten Dokumenten

- [ ] Gold-Set aus mindestens 30 echten, anonymisierten Dokumenten erstellen und OCR/Extraktion pro Dokumenttyp bewerten
- [ ] Tesseract unter Windows mit Alternativen vergleichen und erkannte Schwächen nachbessern; synthetisches `--hard`-Gold-Set erreichte nur 47 %.

## 4. Nächstes Release

- [ ] Version in `version.txt` erhöhen und synchronisierte Manifeste prüfen
- [ ] Installer signieren und SmartScreen-Verhalten mit dem signierten Installer prüfen
- [ ] Release veröffentlichen und „Update verfügbar“ sowie den tatsächlichen Updateablauf mit neuerem Release testen
