# Produktionsrelease: Offene Aufgaben für den kompletten Produktionslauf

Stand: 2026-12-14. Lokal: `main` bei `68918fd` (2 Commits vor `origin/main` bei `f97a127`), `version.txt` = `0.2.4-beta`. Auf GitHub veröffentlicht: `v0.2.3` (letztes stabiles Release) und `v0.2.4-beta` (Pre-Release vom 2026-12-06). Verifizierter Prüfstand: Backend 150/150 Tests + Ruff grün, Frontend Typecheck + 7/7 Tests grün, Rust 4/4 Tests grün, gebauter PyInstaller-Sidecar-Smoke-Test grün.

Bereits erledigte und verifizierte Punkte wurden entfernt (Nachweise in `docs/SPIKES.md`). Eine Änderung von `version.txt` mit Push auf `main` startet automatisch `.github/workflows/release.yml` – erst ganz am Ende nach Abschluss aller Freigaben ändern.

---

## 1. Muss per User gemacht werden

Alle offenen Produkt-, Telemetrie-, Lizenz- und Signing-Entscheidungen aus Gruppe 1 sind getroffen (siehe festgelegte Vorgaben in Gruppe 3). Für dich persönlich bleiben nur noch diese **4 praktischen Aufgaben**:

- [ ] **Mindestens 30 echte, anonymisierte Dokumente lokal zusammenstellen:** Echte Alltagsbelege außerhalb von Git in einen lokalen Testordner legen (Rechnungen, Verträge, Behördenbriefe, Versicherungen, Kassenbons, schlechte Handyfotos, mehrseitige Schreiben, Fristen) und die Soll-Werte eintragen (Copilot bereitet dafür Ordnerstruktur + Vorlage vor).
- [ ] **Zielwerte für die Erkennungsqualität nach der ersten Messung abnicken:** Nach dem ersten Durchlauf über deine 30 echten Dokumente kurz festlegen, welche Mindestquote je Feld (Firma, Datum, Betrag, Art, Frist, Referenznummer) erreicht werden soll.
- [ ] **Fertigen Datenschutztext vor Release kurz durchlesen und freigeben:** Den von Copilot fertig formulierten Text (`DATENSCHUTZ.md` in der App + Ergänzung auf `service-runner.org/datenschutz`, Stil `Betreiber von service-runner.org` / `dev@service-runner.org`) vor Veröffentlichung einmal gegenlesen und abnicken.
- [ ] **Endabnahme der Oberfläche durch die vorgesehene Zielperson:** Die fertige App einmal der nicht-technischen Zielperson geben und Erststart-Assistent (Wiederherstellungsschlüssel, Firewall-Hinweis, Autostart, Telemetrie-Schalter), Handy-/Datei-Import, Sortieren, Prüfen, Suche, Fristen und Sicherung ohne Hilfe ausprobieren lassen.

---

## 2. Kann MIT User (Genehmigung oder Ressourcenbereitschaft etc.) gemacht werden

Aufgaben, bei denen KI-Agenten Ausführung, Anleitung und Auswertung übernehmen, aber deine Mitwirkung für einen 2-Minuten-Account-Klick, Windows-UAC-Bestätigung (Secure Desktop), physische Geräte oder den finalen Release-Push nötig ist.

- [ ] **2-Minuten-Check im Sentry-Konto (mit Klick-für-Klick-Anleitung):** Gemeinsam im Sentry-Account (`de.sentry.io`) den Schalter „IP-Adressen nicht speichern“ (*Prevent Storing of IP Addresses*) aktivieren und den Standard-Datenschutzvertrag (DPA) per Klick bestätigen; technische Projekt-Flags zusätzlich per CLI gegenprüfen.
- [ ] **Windows-Firewall-Regel mit UAC-Bestätigung einrichten und Netzwerkgrenze validieren:** Firewall-Freigabe über die App anstoßen, UAC-Abfrage durch dich bestätigen; danach prüfen, dass TCP/UDP Port 53317 nur im lokalen Subnetz erreichbar ist (`0.0.0.0`-Listener + Firewall-Schutzwirkung, auch nach vorheriger Windows-Defender-Abfrage).
- [ ] **Echten LocalSend-Empfang vom Smartphone im Heimnetz testen:** Mit deinem Smartphone (offizielle LocalSend-App) im selben WLAN UDP-Multicast-Discovery, PIN-Schutz, Geräte-Vertrauen sowie Übertragung von Einzelbild, Mehrseiter, PDF und HEIC-Foto bis in die Prüfansicht abnehmen.
- [ ] **Sicherung auf physischem Wechselmedium & Wiederherstellung auf Zweit-PC testen:** Mit eingestecktem USB-Stick / externer Festplatte Sicherungen auf exFAT/NTFS sowie das FAT32-4-GiB-Limit prüfen und das Archiv auf einem zweiten Windows-PC (bzw. zweitem Windows-Benutzerkonto ohne gültige DPAPI-`schluessel.json`) sowohl per Wiederherstellungsschlüssel als auch per Passwort öffnen.
- [ ] **Tatsächlichen Autostart nach echtem Windows-Login prüfen:** Nach Installation einmal von Windows ab- und wieder anmelden (bzw. neu starten) und bestätigen, dass Save Your Documents über den `HKCU\...\Run`-Eintrag fehlerfrei startet und genau eine Backend-Instanz läuft.
- [ ] **OCR-Laufzeit und alternative OCR-Engines auf der Zielhardware bewerten:** Falls die reale Zielhardware schwächer als dieses System ist, dein echtes 30er-Gold-Set dort messen (Tesseract-Baseline vs. alternative OCR-Engine / lokales Ollama ohne dedizierte GPU).
- [ ] **Externe Qualitäts- und Live-Systeme verifizieren (SonarQube, Travis CI, Live-Website):** Mit laufendem Docker/Token einen vollständigen SonarQube-Scan (`Quality Gate`) auf `main` fahren, Travis-CI-Durchlauf prüfen und nach Website-Update `https://service-runner.org/SaveYourDocuments/` inkl. Release-API live abnehmen.
- [ ] **Produktions-Release veröffentlichen & Live-Update-Ablauf abnehmen:** Nach deiner Freigabe `version.txt` auf die stabile Zielversion (z. B. `1.0.0`) setzen, auf `main` pushen, das erzeugte GitHub-Release prüfen und anschließend aus einer installierten Vorversion „Update verfügbar“ sowie das manuelle Drüberinstallieren der neuen Version testen.

---

## 3. Kann per Copilot (CLI) gemacht werden

Aufgaben in Code, Build-Skripten, Lizenzen, Dokumentation, Tests und CI/CD, die Copilot CLI vollständig autonom im Repository und Terminal umsetzen und verifizieren kann.

### Beschlossene Produkt-, Sicherheits- & Rechts-Umsetzungen (aus deinen Entscheidungen)

- [ ] **Eingangs-Quarantäne verschlüsseln ([moonyxk/SaveYourDocuments#26](https://github.com/moonyxk/SaveYourDocuments/issues/26)):** Noch nicht bestätigte Dateien unter `%APPDATA%\SaveYourDocuments\eingang\` (Upload und LocalSend) mit einem vom geöffneten Archiv abgeleiteten Schlüssel verschlüsseln, sodass sie bei gesperrtem Archiv unlesbar sind; inkl. Tests für Import, Verwerfen, Sperren und Neustart.
- [ ] **Sentry-Telemetrie auf „Opt-out ab Erststart“ umbauen:** Vor Abschluss des Erststart-Assistenten (`Gate.tsx`) keinerlei Events/Sessions an `de.sentry.io` senden; im Erststart-Assistenten standardmäßig aktivierten, klar erklärten Schalter einbauen und dieselbe Einstellung (`telemetry_enabled`) in den Einstellungen über Frontend, Python-Sidecar und Rust-Hülle hinweg umschaltbar machen; dazu kurze Klick-für-Klick-Anleitung für die zwei Sentry-Konto-Haken anlegen.
- [ ] **Autostart-Option direkt in den Erststart-Assistenten aufnehmen ([moonyxk/SaveYourDocuments#25](https://github.com/moonyxk/SaveYourDocuments/issues/25)) & [#42](https://github.com/moonyxk/SaveYourDocuments/issues/42) auf Post-1.0 setzen:** In `Gate.tsx` Schalter „Mit Windows starten“ ergänzen; Issue `#42` (Basis- vs. Erweiterte Ansicht) offiziell als Post-1.0 dokumentieren.
- [ ] **Drittanbieter-Lizenzen für alle mitgelieferten Binärkomponenten vervollständigen:** `frontend/public/THIRD-PARTY-NOTICES.txt` enthält derzeit nur die zwei OFL-Schriften. Urheberrechtsvermerke, Lizenztexte und Quellcode-Hinweise für alle im Installer gebündelten Pakete ergänzen (CPython/PSF, Tesseract + Leptonica + UB-Mannheim-DLLs inkl. LGPL-2.1/`libjbig`-GPLv2/GCC-Runtime, SQLCipher + OpenSSL, PDFium, Pillow/`libwebp`, Rust-/Tauri-Crates, npm-Pakete), Lizenzdateien in `scripts/fetch-tesseract.ps1` mitkopieren und in `AboutTab.tsx` direkt aufrufbar verlinken.
- [ ] **GPLv2-Konflikt durch `pillow-heif`-Binärwheel (`libx265.dll`) auflösen:** Das gebündelte Windows-Wheel von `pillow-heif` steht laut `LICENSES_bundled.txt` wegen `libx265` unter GPLv2, während das Projekt unter MIT steht und HEIC nur *liest* (`register_heif_opener()`). Auf das reine Decoder-Paket `pi-heif` (LGPLv3, ohne `x265`) umstellen und mit HEIC-Tests absichern.
- [ ] **`DATENSCHUTZ.md`, Website-Rechtslinks & kostenlosen SmartScreen-Hinweis umsetzen:** `DATENSCHUTZ.md` im Stil von `service-runner.org` (`Betreiber von service-runner.org`, `dev@service-runner.org`) für die App erstellen und in `Gate.tsx`/`AboutTab.tsx` einbinden; `service-runner.org/datenschutz` um den Save-Your-Documents-Abschnitt ergänzen; auf `/SaveYourDocuments/` Footer-Links (`/impressum`, `/datenschutz`) sowie eine kurze 2-Satz-Erklärung zur blauen Windows-SmartScreen-Meldung (*„Weitere Informationen → Trotzdem ausführen“*) plus SHA-256-Hinweis ergänzen (Code-Signing entfällt für `1.0.0`; spätere Anbindung an zentralen Hub in `zentraler-installer-hub.md` festgehalten).

### Gefundene Bugs, Installer-Hygiene & Oberflächen-Korrekturen

- [ ] **~150 MB doppelte Tesseract-DLLs im PyInstaller-Sidecar beseitigen (`backend/packaging/syd-backend.spec`):** Aktuell liegen `libtesseract-5.dll` (101 MB), `libicudt75.dll` (30 MB) und rund 45 weitere DLLs doppelt sowohl unter `_internal\` als auch unter `_internal\tesseract\`. Spec bereinigen, Installer neu bauen und mit `scripts/smoke-backend.py` + OCR-Suite prüfen.
- [ ] **NSIS-Uninstaller-Bug bei „App-Daten löschen“ beheben (`src-tauri/installer.nsi`):** Bei aktivierter Checkbox löscht das Template nur `%APPDATA%\de.saveyourdocuments.app`, nicht aber den echten Backend-Datenordner `%APPDATA%\SaveYourDocuments` (`archiv.syd`, `schluessel.json`, `config.json`, `eingang`, `logs`, `sicherungen`); außerdem bleiben angelegte Firewall-Regeln bei Deinstallation zurück.
- [ ] **Fehlende Hersteller- und Lizenz-Metadaten in `src-tauri/tauri.conf.json` setzen:** `publisher`, `copyright`, `homepage` und `licenseFile` ergänzen, damit Windows („Installierte Apps“, `.exe`-Dateieigenschaften, NSIS-Assistent) vollständige Angaben anzeigt.
- [ ] **Windows-Firewall-Verwaltung härten (`backend/syd/firewall.py`):** Vor dem Anlegen vorhandene gleichnamige Regeln entfernen (verhindert Duplikate), konkurrierende programmbezogene Windows-Defender-Blockregeln auf `syd-backend.exe` berücksichtigen und Netzwerkprofil (`private` statt `any`) schärfen.
- [ ] **Fehlenden Firewall-Hinweis im Erststart-Assistenten ergänzen (`frontend/src/views/Gate.tsx`):** Laut `PLAN.md` 4.2/4.8 und Abnahmekriterien gefordert, im aktuellen Einrichtungsdialog (`Gate.tsx`) und `Onboarding.tsx` jedoch noch nicht enthalten.
- [ ] **Veraltete Hinweistexte in `BackupTab.tsx` und `DisplayTab.tsx` korrigieren:** Beide Komponenten schreiben noch, im Archiv werde „nichts gelöscht“ (überholt seit Einführung von Papierkorb/endgültigem Löschen); `BackupTab.tsx` rät zudem noch zum Einschalten von „Platz sparen“, obwohl dies bei neuen Archiven bereits Standard ist.
- [ ] **Doppelte Audit-Log-Einträge bei Backup und Export beheben:** `backup.created` wird aktuell doppelt protokolliert (`backups.py:24` und `state.py:224`), ebenso `export.done` (`exporter.py:213` und `api.py:846,858`). Inklusive Regressionstest bereinigen.
- [ ] **Gold-Set-Werkzeug für deine 30 echten Dokumente vorbereiten & Pillow-14-Warnung beheben:** `backend/scripts/goldset.py` um das Einlesen eines lokalen (git-ignorierten) Ordners echter Dokumente + einfache Soll-Vorlage erweitern, den `ZeroDivisionError` bei leerem `--only`-Treffer beheben und `Image.Image.getdata()` in `backend/syd/extract/ocr.py:224` (88 DeprecationWarnings) durch `get_flattened_data()` ersetzen; nach deiner Messung Extraktionsregeln nachbessern.

### CI/CD, Abhängigkeiten, Dokumentation & Sicherheits-Checks

- [ ] **Release-Workflow (`release.yml`) mit Test-Gate und `SHA256SUMS.txt` härten:** `.github/workflows/release.yml` führt vor dem Installer-Bau derzeit keine Backend-/Frontend-/Rust-Tests aus und veröffentlicht keine SHA-256-Prüfsummendatei zum Installer.
- [ ] **Git-Stand, Repository-Referenzen, SonarQube-Konfiguration & Alt-Artefakte bereinigen:** Lokale Commits mit `origin/main` abgleichen, `git remote origin` und `.vscode/settings.json` einheitlich auf `moonyxk/SaveYourDocuments` umstellen (statt `vynofc` / `vynofc_SaveYourData`), `sonar-project.properties` anlegen und alte Installer-Artefakte (`Save Your Documents_0.2.3_x64-setup.exe`, `1.0.0_x64-setup.exe`) entfernen.
- [ ] **14 offene Dependabot-PRs (`#28`–`#41`) & Backend-Lockfiles aktualisieren:** Offene Dependency-Updates prüfen/mergen, reine Dev-Pakete (`pytest`, `ruff`, `pluggy`, `iniconfig`, `Pygments`) aus dem Produktions-`backend/requirements.txt` lösen und `backend/requirements.lock` neu generieren.
- [ ] **Dokumentation aktualisieren, `SECURITY.md` / `CHANGELOG.md` anlegen & Defender-Scan fahren:** Veraltete Angaben in `PLAN.md` (`version.txt` = `0.2.3`) und `docs/SPIKES.md` (`staging/localsend` -> `eingang/`) korrigieren, `SECURITY.md` sowie `CHANGELOG.md` für `1.0.0` erstellen und den gebauten Installer per Windows Defender (`MpCmdRun.exe -Scan`) auf False-Positives prüfen.

---

## 4. Kann per ChatGPT/Claude per Desktopzugriff gemacht werden

Interaktive Windows-11-GUI-Tests auf diesem System, die ein Desktop-Agent per Bildschirm-, Maus- und Tastatursteuerung ohne UAC-Secure-Desktop und ohne externe Zusatzhardware eigenständig durchführen kann.

- [ ] **Interaktiver NSIS-Upgrade-, Deinstallations- und Neuinstallations-Test (GUI):** Da `installMode = "currentUser"` keine UAC-Erhöhung verlangt, im grafischen NSIS-Assistenten `0.2.3` installieren, Testarchiv mit Dokumenten/Einstellungen anlegen, auf die aktuelle Version aktualisieren (Archiv, Schlüssel, Einstellungen und Autostart müssen erhalten bleiben) sowie Deinstallation (mit/ohne „App-Daten löschen“) und Neuinstallation inkl. Autostart-Wiederanlage prüfen.
- [ ] **Tray-Menü, Hintergrundbetrieb beim Fensterschließen & Einzelinstanz-Schutz abnehmen:** Hauptfenster schließen (`✕` -> läuft im Infobereich weiter), über das Tray-Symbol „Save Your Documents öffnen“ aufrufen, Zweitstart der `.exe` testen (fokussiert bestehendes Fenster, kein zweiter `syd-backend.exe`-Prozess) und über Tray „Beenden“ prüfen, dass Hülle und Sidecar vollständig beendet werden.
- [ ] **Windows-11-Benachrichtigungen (Toast) für fällige Fristen live prüfen:** Geprüftes Dokument mit bestätigter fälliger Frist anlegen, Hintergrund-Poll abwarten und im Windows-Benachrichtigungscenter kontrollieren, dass die Desktop-Erinnerung korrekt erscheint und nicht mehrfach feuert.
- [ ] **Vollständiger visueller End-to-End-Durchlauf der installierten Desktop-App (Vorabnahme):** In der echten WebView2-/Tauri-App Erststart-Assistent (Wiederherstellungsschlüssel kopieren/drucken, Passwort-Modus, neuer Autostart- & Telemetrie-Schalter, Firewall-Hinweis), Einführungstour und alle Hilfe-Touren (`Tutorial.tsx`), Drag-and-Drop-Import vom Desktop, Mehrseiter-Sortierung, Prüfansicht inkl. Tastaturkürzel, Volltextsuche, Fristen, Auswertung (inkl. CSV-Speichern), Ordner-/ZIP-Export, Papierkorb/Endgültig löschen sowie Sperren/Entsperren durchspielen.
- [ ] **DPI-Skalierung, Schriftgrößen und Sonderzeichen-Pfade unter Windows 11 prüfen:** Layout, Fokusringe und Tutorial-Hervorhebungen bei unterschiedlichen Fenstergrößen, Windows-Skalierungen (100 %, 125 %, 150 %) und allen vier App-Schriftgrößen (14–20 px) kontrollieren; Backup und Export in Ordnerpfade mit Leerzeichen und deutschen Umlauten testen.
- [ ] **Vorab-Test des „Update verfügbar“-Hinweises in der Oberfläche:** Installierte Version `0.2.3` starten, unter Einstellungen „Beta-Updates einschließen“ einschalten, „Jetzt nach Updates suchen“ auslösen und verifizieren, dass `v0.2.4-beta` gemeldet wird, „Release-Seite öffnen“ den Browser auf dem richtigen GitHub-Release öffnet und nichts automatisch installiert wird.
- [ ] **SmartScreen- und Dateieigenschaften-Prüfung im Windows Explorer:** Gebauten Installer über Explorer/Browser starten, den Ablauf der kostenlosen SmartScreen-Bestätigung gegen die Website-Anleitung prüfen sowie die Produktmetadaten unter „Installierte Apps“ visuell abnehmen.

---

## Empfohlene Reihenfolge für den Produktionslauf

1. **Copilot-CLI-Block umsetzen (Gruppe 3):** Alle 18 Code-, Lizenz-, Datenschutz-, Packaging- und CI-Punkte abarbeiten, neuen Installer bauen und automatisiert prüfen.
2. **GUI-Vorabnahme auf Windows 11 (Gruppe 4):** Upgrade, Tray, Toasts, Skalierung und alle Oberflächen-Flows per Desktop-Agent durchtesten.
3. **30 echte Dokumente & Hardware-/Netzwerk-Tests (Gruppe 1 + Gruppe 2):** Gold-Set auswerten, Sentry-2-Minuten-Haken setzen, Firewall/LocalSend mit Handy, USB/Zweit-PC, Windows-Login-Autostart und Zielpersonen-Test durchführen.
4. **Text-Abnicken & Release-Cut (Gruppe 1 + Gruppe 2):** Datenschutztext kurz freigeben, `version.txt` auf `1.0.0` setzen, auf `main` pushen und Live-Update + Website verifizieren.

