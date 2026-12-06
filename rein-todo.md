# Priorisierte nächste Schritte

Stand: 2026-12-06. Diese Punkte bleiben offen und werden hier nur festgehalten.

## 2. Windows- und LocalSend-Abnahme

- [ ] Vollständige Abnahme auf Windows 11, einschließlich Installer, Tray, Autostart, Einzelinstanz und Benachrichtigungen
- [ ] Windows-Firewall-Regel sowie USB-/Backup-Test (exFAT/NTFS, FAT32-Grenze, Öffnen auf einem zweiten PC)
- [ ] Empfang und Multicast/Discovery mit der echten LocalSend-App im Heimnetz testen
- [ ] PIN-Wiederholungsschutz ergänzen und testen
- [ ] Entscheiden, ob die bis zur Bestätigung unverschlüsselte LocalSend-Quarantäne akzeptabel ist oder geändert werden muss

## 3. Erkennung und Leistung

- [ ] Gold-Set aus mindestens 30 echten, anonymisierten Dokumenten erstellen und OCR/Extraktion pro Dokumenttyp bewerten
- [ ] Tesseract unter Windows mit Alternativen vergleichen und erkannte Schwächen nachbessern
- [ ] Performance mit mindestens 10.000 Dokumenten messen

## 4. Nächstes Release

- [ ] Version in `version.txt` erhöhen und synchronisierte Manifeste prüfen
- [ ] Installer signieren und SmartScreen-Verhalten mit dem signierten Installer prüfen
- [ ] Release veröffentlichen und Update-Hinweis in der App mit dem echten Release-Pfad testen
