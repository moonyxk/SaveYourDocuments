# Produktionsrelease: offene Punkte

Stand: 2026-12-06. Repository: `main` bei `046c035`. `version.txt` steht auf `0.2.3`; das letzte GitHub-Release ist `v0.2.3` vom 10.11.2026. CI und CodeQL sind für diesen Commit erfolgreich. Der vollständige Windows-11-Installer-Abnahmelauf fehlt.

Diese Datei ist die zentrale Liste der noch offenen Release-Arbeiten. Abgeschlossene Tests und technische Ergebnisse stehen in `docs/SPIKES.md`. Eine Änderung von `version.txt` auf `main` startet automatisch den Release-Workflow; die Version daher erst nach den Abnahmen erhöhen.

## Release-Gates

### Windows-11-Installer und Bedienung

- [ ] Tauri-/NSIS-Installer auf Windows 11 mit MSVC/`link.exe` bauen und den Installer auf Windows 11 abnehmen. Der letzte Win11-Build war wegen fehlendem `link.exe` nicht möglich; die frühere Windows-10-Abnahme ersetzt diese Prüfung nicht.
- [ ] Installieren, aktualisieren, erneut installieren und deinstallieren; dabei Tray, Autostart, Einzelinstanz und Windows-Benachrichtigungen prüfen. Den Autostart-Fix mit einem neu gebauten Installer testen: deinstallieren, App-Daten behalten, neu installieren und den Run-Eintrag kontrollieren.
- [ ] Firewall-Regel mit den erforderlichen UAC-/Administratorrechten einrichten und testen.
- [ ] ZIP-Export im normalen Windows-Browser bis zur gespeicherten Datei prüfen. Die API-Antwort und der ZIP-Inhalt sind geprüft; der Browserdownload blieb unbestätigt.

### LocalSend und Sicherheitsprüfung

- [ ] Empfang mit der offiziellen LocalSend-App auf einem Handy sowie Peer-Discovery/Multicast im Heimnetz testen; Loopback-Tests ersetzen diese Abnahme nicht.
- [ ] PIN-Wiederholungsschutz implementieren und testen.
- [ ] Entscheiden, ob die bis zur Importbestätigung unverschlüsselte Quarantäne unter `staging/localsend` akzeptabel ist; andernfalls die Staging-Dateien schützen.
- [ ] Sicherheitsreview abschließen und dokumentieren: Sidecar nur auf Loopback, Token-Schutz, minimale Tauri-Rechte und LocalSend-Port nur im lokalen Netz.

### OCR und Erkennungsqualität

- [ ] Gold-Set aus mindestens 30 echten, anonymisierten Dokumenten mit Soll-Werten erstellen (verschiedene Dokumenttypen, schlechte Handyfotos, mehrseitige Briefe und Fristen).
- [ ] Erkennungsqualität pro Feld und Dokumenttyp bewerten, Zielwerte festlegen und erkannte Schwächen nachbessern. Der synthetische `--hard`-Lauf erreichte 47 % und belegt keine Qualität mit echten Dokumenten.
- [ ] Tesseract unter Windows mit Alternativen vergleichen und Laufzeit auf Zielhardware bewerten.
- [ ] Verbleibende Spike- und M8-Abnahmekriterien aus `PLAN.md` vollständig abgleichen; offene Fehlerfälle gezielt testen (beschädigte Scans, leere OCR, nicht erreichbares Ollama sowie Importabbruch/Wiederaufnahme).

### Datensicherung und Wiederherstellung

- [ ] Sicherung auf physischem Wechselmedium und Wiederherstellung auf einem zweiten PC testen; exFAT/NTFS, FAT32-Dateigrößenlimit sowie Wiederherstellungsschlüssel/Passwort abdecken. Der bisherige Software-Rundlauf mit synthetischen Daten ersetzt diese Prüfung nicht.

### Signierung, Datenschutz und Updates

- [ ] Installer signieren und Signatur sowie SmartScreen-Verhalten auf Windows prüfen.
- [ ] Datenschutzrichtlinie für Telemetrie festlegen und Nutzertexte angleichen: Produktivversionen senden bereinigte Sentry-Diagnosen und anonyme Sitzungsdaten; README/Entwicklungsdoku beschreiben das, während `docs/ANLEITUNG.md` „Nichts verlässt deinen Computer“ und `PLAN.md` „Keine Telemetrie“ behaupten. Telemetrie deaktivieren oder die Hinweise korrekt und verständlich formulieren.
- [ ] Nach Abschluss der Abnahmen `version.txt` erhöhen, synchronisierte Manifeste prüfen und ein neues Release veröffentlichen. Danach „Update verfügbar“ und den tatsächlichen manuellen Updateablauf mit neuer Version testen; das Programm installiert Updates nicht automatisch.

## Weitere Abnahmen vor Freigabe

- [ ] Mittleren UI-Befund beheben: Der globale Empfangs-Banner übernimmt LocalSend-Schalteränderungen nicht sofort.
- [ ] Vier niedrige UI-/Accessibility-Befunde beheben: falsche Einzahl im Import-Accessibility-Namen, falscher Plural im Analytics-Diagrammknopf sowie widersprüchliche Hilfetexte für Anzeigename und LocalSend.
- [ ] Oberfläche durch den vorgesehenen Nutzer abnehmen.
- [ ] Produktentscheidungen bestätigen: Originalformat bzw. optionale Komprimierung, Kontrastkorrekturen, Standardschriftgröße und ob ein Hellmodus zum Releaseumfang gehört.
- [ ] Inter/JetBrains Mono lokal mitliefern und Lizenzen prüfen oder den Systemschrift-Fallback ausdrücklich als Releaseentscheidung bestätigen.

## Wartung, nicht unmittelbar release-blockierend

- [ ] Dependabot-Update-Lauf `47651797966` untersuchen und erneut ausführen: Der Cargo-Update-Lauf für `glib` schlug mit einem Fehler beim Parsen von `GITHUB_REGISTRIES_PROXY` fehl. CI und CodeQL auf demselben Commit waren erfolgreich.

## Optional, nur falls im Releaseumfang

- [ ] Weihnachtsmodus umsetzen: Einstellung zum Ein-/Ausschalten, lokale Dekoration, ausreichender Kontrast und Beachtung von `prefers-reduced-motion`.
