# Produktionsrelease: Offene Aufgaben für den kompletten Produktionslauf

Stand: 2026-12-14. Lokal & `origin/main` synchron (`notapng/SaveYourDocuments`), `version.txt` = `0.2.4-beta`. Auf GitHub veröffentlicht: `v0.2.3` (letztes stabiles Release) und `v0.2.4-beta` (Pre-Release vom 2026-12-06). Verifizierter Prüfstand nach Abschluss von Gruppe 3: Backend 159/159 Tests (inkl. gebündeltem deutschen Tesseract-OCR und HEIC via `pi-heif`) + Ruff grün, Frontend Typecheck + 8/8 Tests + Build grün, Rust `cargo test --locked` 4/4 grün, vollständiger Windows-Installer-Build (`.\scripts\build-windows.ps1` -> `Save Your Documents_0.2.4-beta_x64-setup.exe`, 71,50 MiB, `syd-backend` um ~180 MB bereinigt) + PyInstaller-Sidecar-Smoke-Test grün, Windows-Defender-Scan (`MpCmdRun.exe -Scan`) ohne Befund (`0 threats`).

Bereits erledigte und verifizierte frühere Punkte stehen in `docs/SPIKES.md` und `CHANGELOG.md`. Eine Änderung von `version.txt` mit Push auf `main` startet automatisch `.github/workflows/release.yml` – erst ganz am Ende nach Abschluss aller Freigaben ändern.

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

- [x] **2-Minuten-Check im Sentry-Konto (mit Klick-für-Klick-Anleitung):** Im Sentry-Account (`sentry.io`; `de.sentry.io` ist nur die EU-Ingest-Domain) den Schalter „IP-Adressen nicht speichern“ (*Prevent Storing of IP Addresses*) aktiviert und den Standard-Datenschutzvertrag (DPA) per Klick bestätigt; die technische CLI-Gegenprüfung bleibt mangels `sentry-cli`-Sitzung offen.
- [x] **Windows-Firewall-Regel mit UAC-Bestätigung einrichten und Netzwerkgrenze validieren:** Über den App-Code neu angelegt und per UAC bestätigt; TCP und UDP `53317` sind aktiv nur im Profil `Privat` und aus `LocalSubnet`, der Receiver lauscht auf `0.0.0.0`. Die Statusprüfung lehnt seither zu breite Altregeln ab.
- [ ] **Echten LocalSend-Empfang vom Smartphone im Heimnetz testen:** Discovery, falsche/korrekte PIN, Geräte-Vertrauen, PNG/JPEG und PDF vom echten Smartphone sowie der Weg bis `erkannt` sind bestanden. Ein HEIC-Original war auf dem Telefon nicht auswählbar; HEIC plus echtes Zwei-Seiten-PDF wurden daher zusätzlich über LocalSend v2/TLS übertragen und bis zur Prüfansicht mit zwei OCR-Seiten geprüft.
- [ ] **Sicherung auf physischem Wechselmedium & Wiederherstellung auf Zweit-PC testen:** Mit eingestecktem USB-Stick / externer Festplatte Sicherungen auf exFAT/NTFS sowie das FAT32-4-GiB-Limit prüfen und das Archiv auf einem zweiten Windows-PC (bzw. zweitem Windows-Benutzerkonto ohne gültige DPAPI-`schluessel.json`) sowohl per Wiederherstellungsschlüssel als auch per Passwort öffnen.
- [ ] **Tatsächlichen Autostart nach echtem Windows-Login prüfen:** Nach Installation einmal von Windows ab- und wieder anmelden (bzw. neu starten) und bestätigen, dass Save Your Documents über den `HKCU\...\Run`-Eintrag fehlerfrei startet und genau eine Backend-Instanz läuft.
- [ ] **OCR-Laufzeit und alternative OCR-Engines auf der Zielhardware bewerten:** Gebündeltes Tesseract (`deu`, `eng`, `osd`) misst im harten synthetischen Set 53/133 Felder (40 %) bei durchschnittlich 14,7 s je Seite; das echte 30er-Gold-Set fehlt noch, Ollama ist nicht gestartet.
- [ ] **Externe Qualitäts- und Live-Systeme verifizieren (SonarQube, Travis CI, Live-Website):** Travis und GitHub Actions sind grün; die Live-Website liefert `200`, lädt `v0.2.3` und `v0.2.4-beta` sowie die korrekten Release-/Installer-Links. SonarQube bleibt offen, weil Docker-Daemon, lokaler Server, Scanner und Token fehlen.
- [ ] **Produktions-Release veröffentlichen & Live-Update-Ablauf abnehmen:** Nach deiner Freigabe `version.txt` auf die stabile Zielversion (z. B. `1.0.0`) setzen, auf `main` pushen, das erzeugte GitHub-Release prüfen und anschließend aus einer installierten Vorversion „Update verfügbar“ sowie das manuelle Drüberinstallieren der neuen Version testen.

---

## 3. Kann per Copilot (CLI) gemacht werden

Aufgaben in Code, Build-Skripten, Lizenzen, Dokumentation, Tests und CI/CD, die Copilot CLI vollständig autonom im Repository und Terminal umsetzen und verifizieren kann.

### Beschlossene Produkt-, Sicherheits- & Rechts-Umsetzungen (aus deinen Entscheidungen)

- [x] **Eingangs-Quarantäne verschlüsseln ([notapng/SaveYourDocuments#26](https://github.com/notapng/SaveYourDocuments/issues/26)):** Noch nicht bestätigte Dateien unter `%APPDATA%\SaveYourDocuments\eingang\` (Upload und LocalSend) mit einem vom geöffneten Archiv abgeleiteten Schlüssel verschlüsseln, sodass sie bei gesperrtem Archiv unlesbar sind; inkl. Tests für Import, Verwerfen, Sperren und Neustart.
- [x] **Sentry-Telemetrie auf „Opt-out ab Erststart“ umbauen:** Vor Abschluss des Erststart-Assistenten (`Gate.tsx`) keinerlei Events/Sessions an `de.sentry.io` senden; im Erststart-Assistenten standardmäßig aktivierten, klar erklärten Schalter einbauen und dieselbe Einstellung (`telemetry_enabled`) in den Einstellungen über Frontend, Python-Sidecar und Rust-Hülle hinweg umschaltbar machen; dazu kurze Klick-für-Klick-Anleitung für die zwei Sentry-Konto-Haken anlegen (`docs/SENTRY_CHECKLISTE.md`).
- [x] **Autostart-Option direkt in den Erststart-Assistenten aufnehmen ([notapng/SaveYourDocuments#25](https://github.com/notapng/SaveYourDocuments/issues/25)) & [#42](https://github.com/notapng/SaveYourDocuments/issues/42) auf Post-1.0 setzen:** In `Gate.tsx` Schalter „Mit Windows starten“ ergänzen; Issue `#42` (Basis- vs. Erweiterte Ansicht) offiziell als Post-1.0 dokumentieren.
- [x] **Drittanbieter-Lizenzen für alle mitgelieferten Binärkomponenten vervollständigen:** `frontend/public/THIRD-PARTY-NOTICES.txt` enthält nun Urheberrechtsvermerke, Lizenztexte und Quellcode-Hinweise für alle im Installer gebündelten Pakete (CPython/PSF, Tesseract + Leptonica + UB-Mannheim-DLLs inkl. LGPL-2.1/`libjbig`-GPLv2/GCC-Runtime, SQLCipher + OpenSSL, PDFium, Pillow/`libwebp`, `pi-heif`/`libheif`/`libde265`, Rust-/Tauri-Crates, npm-Pakete), Lizenzdateien werden in `scripts/fetch-tesseract.ps1` mitkopiert und sind in `AboutTab.tsx` direkt offline aufrufbar verlinkt.
- [x] **GPLv2-Konflikt durch `pillow-heif`-Binärwheel (`libx265.dll`) auflösen:** Auf das reine Decoder-Paket `pi-heif` (LGPLv3, ohne `x265`) umgestellt und mit HEIC-Tests abgesichert (`0` `x265`-Dateien im gebauten Sidecar).
- [x] **`DATENSCHUTZ.md`, Website-Rechtslinks & kostenlosen SmartScreen-Hinweis umsetzen:** `DATENSCHUTZ.md` im Stil von `service-runner.org` (`Betreiber der Domain service-runner.org`, `dev@service-runner.org`) für die App erstellt und in `Gate.tsx`/`AboutTab.tsx` eingebunden; `service-runner.org/datenschutz` um den Save-Your-Documents-Abschnitt ergänzt; auf `/SaveYourDocuments/` Footer-Links (`/impressum`, `/datenschutz#save-your-documents`) sowie eine kurze 2-Satz-Erklärung zur blauen Windows-SmartScreen-Meldung (*„Weitere Informationen → Trotzdem ausführen“*) plus `SHA256SUMS.txt`-Hinweis ergänzt (spätere Anbindung an zentralen Hub in `zentraler-installer-hub.md` festgehalten).

### Gefundene Bugs, Installer-Hygiene & Oberflächen-Korrekturen

- [x] **~150 MB doppelte Tesseract-DLLs im PyInstaller-Sidecar beseitigen (`backend/packaging/syd-backend.spec`):** Spec bereinigt (`Tree(..., prefix="tesseract")` in `COLLECT`, CPython-eigene DLLs isoliert), Sidecar von ~432 MB auf 252,04 MB reduziert (~180 MB gespart), Installer neu gebaut (`71,50 MiB`) und mit `scripts/smoke-backend.py` + kompletter OCR-Suite (159/159 Tests) geprüft.
- [x] **NSIS-Uninstaller-Bug bei „App-Daten löschen“ beheben (`src-tauri/installer.nsi`):** Bei aktivierter Checkbox entfernt der Uninstaller nun auch `%APPDATA%\SaveYourDocuments` und `%LOCALAPPDATA%\SaveYourDocuments`; außerdem werden vorhandene LocalSend-Firewall-Regeln bei Deinstallation bereinigt.
- [x] **Fehlende Hersteller- und Lizenz-Metadaten in `src-tauri/tauri.conf.json` setzen:** `publisher`, `copyright`, `homepage` und `licenseFile` (`src-tauri/installer-license.txt`) ergänzt.
- [x] **Windows-Firewall-Verwaltung härten (`backend/syd/firewall.py`):** Vor dem Anlegen vorhandene gleichnamige Regeln entfernen, konkurrierende programmbezogene Blockregeln auf `syd-backend.exe` bereinigen (inkl. sprachunabhängiger Registry-Prüfung) und Netzwerkprofil auf `private` (`localsubnet`) geschärft.
- [x] **Fehlenden Firewall-Hinweis im Erststart-Assistenten ergänzen (`frontend/src/views/Gate.tsx`):** Im Einrichtungsdialog (`Gate.tsx`) sowie mit direkter Freigabe-Aktion in `Onboarding.tsx` ergänzt.
- [x] **Veraltete Hinweistexte in `BackupTab.tsx` und `DisplayTab.tsx` korrigieren:** Hinweise auf Papierkorb/endgültiges Löschen und standardmäßig aktives „Platz sparen“ aktualisiert.
- [x] **Doppelte Audit-Log-Einträge bei Backup und Export beheben:** Doppelte `backup.created`- und `export.done`-Protokollierung entfernt und per Regressionstests abgesichert.
- [x] **Gold-Set-Werkzeug für deine 30 echten Dokumente vorbereiten & Pillow-14-Warnung beheben:** `backend/scripts/goldset.py` um `--real`, `--dir`, `--init` und `backend/scripts/goldset-vorlage.json` erweitert (`backend/goldset-lokal/` git-ignoriert), leeren `--only`-Treffer abgefangen und `Image.Image.getdata()` durch `get_flattened_data()` ersetzt.

### CI/CD, Abhängigkeiten, Dokumentation & Sicherheits-Checks

- [x] **Release-Workflow (`release.yml`) mit Test-Gate und `SHA256SUMS.txt` härten:** `.github/workflows/release.yml` führt vor dem Installer-Bau Frontend-, Tesseract-, Backend- und Rust-Tests aus und veröffentlicht `SHA256SUMS.txt` zusammen mit dem Installer.
- [x] **Git-Stand, Repository-Referenzen, SonarQube-Konfiguration & Alt-Artefakte bereinigen:** Lokale Commits mit `origin/main` abgeglichen, `git remote origin`, `.vscode/settings.json` und `sonar-project.properties` einheitlich auf `notapng/SaveYourDocuments` (`notapng_SaveYourDocuments`) umgestellt und alte Installer-Artefakte entfernt.
- [x] **14 offene Dependabot-PRs (`#28`–`#41`) & Backend-Lockfiles aktualisieren:** Alle 14 Dependabot-PRs gemerged, reine Dev-Pakete in `backend/requirements-dev.txt` ausgelagert und `backend/requirements.lock` neu generiert.
- [x] **Dokumentation aktualisieren, `SECURITY.md` / `CHANGELOG.md` anlegen & Defender-Scan fahren:** Veraltete Angaben in `PLAN.md`, `docs/SPIKES.md`, `docs/ENTWICKLUNG.md` und `docs/CODE_VERSTEHEN.md` aktualisiert, `SECURITY.md` sowie `CHANGELOG.md` erstellt und den gebauten Installer samt Sidecar per Windows Defender (`MpCmdRun.exe -Scan -ScanType 3`) ohne Befund geprüft.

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

