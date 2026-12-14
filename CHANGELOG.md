# Changelog

Alle wesentlichen Änderungen an **Save Your Documents** werden in dieser Datei festgehalten.
Das Format orientiert sich an [Keep a Changelog](https://keepachangelog.com/de/1.1.0/), die Versionierung folgt [Semantic Versioning](https://semver.org/lang/de/).

## [1.0.0] – In Vorbereitung (aktueller Stand auf `main`, Paketversion `0.2.4-beta`)

### Sicherheit & Datenschutz
- **Verschlüsselte Eingangs-Quarantäne (`#26`):** Unbestätigte Upload- und LocalSend-Dateien unter `%APPDATA%\SaveYourDocuments\eingang\` werden jetzt mit AES-256-GCM (256-KiB-Blöcke) und dateibezogenen HKDF-SHA256-Schlüsseln aus dem geöffneten Archiv verschlüsselt und sind im gesperrten Zustand unlesbar.
- **Sentry-Fehlerdiagnose strikt Opt-out ab Erststart:** Vor Abschluss des Einrichtungsdialogs (`Gate.tsx`) werden keinerlei Ereignisse, Logs oder Sitzungen an `de.sentry.io` übertragen. Im Einrichtungsdialog sowie unter „Einstellungen → Über das Programm“ lässt sich die Übertragung jederzeit live für Oberfläche, Python-Sidecar und Rust-Hülle umschalten.
- **Gehärtete Windows-Firewall-Verwaltung:** `firewall.py` beschränkt die LocalSend-Freigabe auf das Netzwerkprofil `private` (`localsubnet`), bereinigt doppelte Altregeln vor dem Neuanlegen und entfernt konkurrierende eingehende Blockregeln für `syd-backend.exe`.
- **Datenschutzerklärung & Sicherheitsrichtlinie:** `DATENSCHUTZ.md` (offline in der App einsehbar und verknüpft mit `service-runner.org/datenschutz#save-your-documents`), `SECURITY.md` und die Sentry-Kontocheckliste (`docs/SENTRY_CHECKLISTE.md`) ergänzt.

### Oberfläche & Bedienung
- **Erststart-Assistent erweitert (`#25`):** Schalter „Mit Windows starten“ (Autostart), Schalter für anonyme Fehlerdiagnose samt Vorschau der Datenschutzerklärung sowie klarer Hinweis zur Windows-Firewall direkt bei der Ersteinrichtung und in der Einführung (`Onboarding.tsx`).
- **Einstellungen aktualisiert:** Live-Schalter für Autostart (in der Desktop-App synchron mit Tray-Menü und Windows-Run-Eintrag) und Fehlerdiagnose unter „Über das Programm“, Offline-Dialog für Datenschutzerklärung und Drittanbieter-Lizenzen sowie aktualisierte Hinweise in „Sicherung und Speicher“ und „Darstellung“.
- **Prüfprotokoll bereinigt:** Doppelte `backup.created`- und `export.done`-Einträge im Audit-Log behoben.

### Lizenzen, Abhängigkeiten & Installer
- **GPLv2-Konflikt aufgelöst:** `pillow-heif` (Windows-Wheel mit `libx265`) durch das reine Decoder-Paket `pi-heif` (LGPLv3, ohne `x265`) ersetzt; HEIC-/HEIF-Import bleibt vollständig erhalten.
- **Vollständige Drittanbieter-Lizenzen:** `THIRD-PARTY-NOTICES.txt` (inkl. CPython, Tesseract + Leptonica + allen MinGW-w64-/MSYS2-DLLs, SQLCipher + OpenSSL, PDFium, Pillow, `pi-heif`, npm-Paketen und Rust-Crates samt Lizenztexten und Quellcode-Angebot) automatisch generiert und im Installer sowie in der App verlinkt.
- **~180 MB kleinere Sidecar-Ausgabe:** Doppelte Tesseract-/MinGW-DLLs auf oberster Ebene von `_internal\` in `syd-backend.spec` beseitigt.
- **NSIS-Deinstallation & Metadaten vervollständigt:** „App-Daten löschen“ entfernt nun auch `%APPDATA%\SaveYourDocuments` und `%LOCALAPPDATA%\SaveYourDocuments`; angelegte LocalSend-Firewall-Regeln werden bei der Deinstallation aufgeräumt; Hersteller-, Copyright-, Homepage- und Lizenzangaben in `tauri.conf.json` ergänzt.
- **Abhängigkeiten aktualisiert:** Alle 14 offenen Dependabot-Updates für Backend, Frontend, Rust-Hülle und GitHub Actions übernommen; reine Test-/Lint-Pakete in `backend/requirements-dev.txt` ausgelagert; Pillow-14-Deprecation (`get_flattened_data()`) behoben.
- **Gold-Set-Werkzeug erweitert:** `backend/scripts/goldset.py` unterstützt lokale Ordner echter Dokumente (`--real`, `--dir`, `--init`) samt Vorlage `goldset-vorlage.json`.
- **Release-Workflow gehärtet:** `.github/workflows/release.yml` prüft vor dem Installer-Bau Frontend, Backend (inkl. Tesseract-OCR) und Rust-Tests und veröffentlicht `SHA256SUMS.txt` zusammen mit dem Installer.

## [0.2.4-beta] – 2026-12-06

### Hinzugefügt & Verbessert
- PIN-Sperre, Offline-Fallback für lokales Ollama und robuste Wiederaufnahme unterbrochener Import- und OCR-Aufträge.
- „Platz sparen“ (verlustfreie WebP-Konvertierung bei Größenvorteil) für neue Archive standardmäßig aktiviert.
- Bereinigte Fehlerdiagnose (Sentry EU) sowie manuelle und optionale automatische Update-Prüfung gegen GitHub-Releases (inkl. Beta-Kanal-Schalter).
- Papierkorb mit getrenntem Wiederherstellen und endgültigem Löschen.

## [0.2.3] – 2026-11-10

### Erstveröffentlichung (Vorabversion)
- Lokales, mit SQLCipher verschlüsseltes Dokumentenarchiv (`archiv.syd`) für Windows 11 mit DPAPI-Schlüsselbindung, Wiederherstellungsschlüssel und Passwort-Modus.
- Offline-Texterkennung (Tesseract `deu`/`eng`/`osd`), regelbasierte Extraktion (Firma, Datum, Betrag, Dokumentart, Frist, Referenznummer) und Prüfansicht.
- Direkter Empfang vom Smartphone im eigenen WLAN über das LocalSend-v2.2-Protokoll.
- Volltextsuche (FTS5), Fristen-Übersicht mit Erinnerungen, Ausgaben-Auswertung, Ordner-/ZIP-Export und konsistente Archiv-Sicherungen.
- Tauri-2-Desktophülle mit System-Tray, Einzelinstanz-Schutz, Autostart und NSIS-Installer.
