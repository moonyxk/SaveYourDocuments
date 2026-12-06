# Priorisierte nächste Schritte

Stand: 2026-12-06. Die Teilabnahme der Windows-11-Home-VM und ihre Ergebnisse stehen in `TODO.md`. Der synthetische 10.000-Dokumente-Benchmark ist erfolgt; reale Dokumente und Zielhardware bleiben unbewertet.

## 1. UI-Befunde aus der Windows-11-Abnahme

- [ ] **Medium:** Globaler Empfangs-Banner übernimmt LocalSend-Schalteränderungen nicht sofort.
- [ ] **Niedrig (4):** Zwei fehlerhafte Singular-/Pluralformen sowie widersprüchliche Hilfetexte für Anzeigename und LocalSend korrigieren.

## 2. Windows- und LocalSend-Abnahme

- [ ] Tauri-/NSIS-Installer auf Windows 11 mit MSVC/`link.exe` bauen und Installer, Tray, Autostart, Einzelinstanz sowie Benachrichtigungen abnehmen. Die frühere Windows-10-Abnahme genügt dafür nicht.
- [ ] Windows-Firewall-Regel sowie physischer Wechselmedien-/Zweit-PC-Test (exFAT/NTFS, FAT32-Grenze, Sicherung auf einem anderen Datenträger und Wiederherstellung auf einem zweiten PC). Der Software-Rundlauf aus UI-Sicherung und Öffnen einer Kopie in einem frischen Datenverzeichnis wurde mit synthetischen Daten bestanden (siehe `TODO.md`).
- [ ] ZIP-Download bis zur normalen Windows-Dateiablage verifizieren. UI-Anfrage, HTTP-200-ZIP-Antwort, ZIP-Eintrag und SHA-256 sind geprüft; die Browser-Automation brach das Speichern ab.
- [ ] Empfang und Multicast/Discovery mit der echten LocalSend-App im Heimnetz testen. Ein v2.2-Loopback-Client übertrug eine synthetische PNG; UI-Annahme ohne Gerätevertrauen, Staging und SHA-256-Prüfung bestanden (siehe `TODO.md`).
- [ ] PIN-Wiederholungsschutz ergänzen und testen
- [ ] Entscheiden, ob die bis zur Bestätigung unverschlüsselte LocalSend-Quarantäne akzeptabel ist oder geändert werden muss

## 3. Erkennung mit echten Dokumenten

- [ ] Gold-Set aus mindestens 30 echten, anonymisierten Dokumenten erstellen und OCR/Extraktion pro Dokumenttyp bewerten
- [ ] Tesseract unter Windows mit Alternativen vergleichen und erkannte Schwächen nachbessern; synthetisches `--hard`-Gold-Set erreichte nur 47 %.

## 4. Nächstes Release

- [ ] Version in `version.txt` erhöhen und synchronisierte Manifeste prüfen
- [ ] Installer signieren und SmartScreen-Verhalten mit dem signierten Installer prüfen
- [ ] Release veröffentlichen und „Update verfügbar“ sowie den tatsächlichen Updateablauf mit neuerem Release testen
