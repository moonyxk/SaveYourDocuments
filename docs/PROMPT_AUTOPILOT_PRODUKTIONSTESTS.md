# Copilot-CLI-Prüfauftrag: Produktionsfreigabe

## Verwendung

Starte Copilot CLI im Repository-Root und gib Autopilot diesen Auftrag:

```text
/autopilot Prüfe die lokal automatisierbaren Aufgaben aus @TODO.md nach den Regeln in @docs/PROMPT_AUTOPILOT_PRODUKTIONSTESTS.md.
```

## Auftrag

Prüfe, welche offenen Punkte aus `TODO.md` sich auf diesem Rechner mit vorhandenen Tests oder Prüfwerkzeugen automatisieren lassen. Führe nur sichere, bereits im Repository vorgesehene Prüfungen aus. Ziel ist ein belastbarer Prüfbericht, nicht das Fertigstellen oder Ändern der Anwendung.

1. Lies `TODO.md`, `.github/copilot-instructions.md`, `docs/TESTEN.md`, `docs/SPIKES.md` und die für die jeweiligen Prüfungen nötigen Projektdateien.
2. Erfasse zuerst `git status --short` und die verfügbaren Laufzeiten/Werkzeuge. Prüfe Python, Node.js/npm, Rust/Cargo, Tesseract samt Sprachdaten sowie die Voraussetzungen für einen Windows-Installer. Vergleiche sie mit den Anforderungen des Projekts und der CI; installiere oder aktualisiere nichts.
3. Ordne jeden offenen TODO-Punkt ein:
   - **AUTOMATISCH**: Ein vorhandener Test deckt den Punkt ab und kann hier sicher ausgeführt werden.
   - **TEILWEISE**: Automatisierte Tests prüfen nur einen Teil; die verbleibende Abnahme muss benannt werden.
   - **BLOCKIERT**: Ein nötiges Werkzeug, Sprachpaket oder eine sichere Laufzeitvoraussetzung fehlt.
   - **MANUELL**: Es braucht ein echtes Gerät, echte Dokumente, einen weiteren Rechner oder eine menschliche Entscheidung/Freigabe.
4. Führe bei erfüllten Voraussetzungen die vorhandenen, lokalen Prüfungen aus:
   - Backend aus `backend`: Ruff-Prüfung, Formatprüfung und `pytest -q` mit der vorhandenen virtuellen Umgebung.
   - Frontend aus `frontend`: `npm run typecheck`, `npm test` und `npm run build`, sofern die Abhängigkeitsinstallation vorhanden ist. Prüfe vor dem Build, ob Versionssynchronisierung oder andere Hooks Dateien ändern würden.
   - Rust aus `src-tauri`: `cargo check --locked`, sofern Toolchain, Linker und benötigte Ressourcen vorhanden sind. Umgehe `--locked` nicht.
   - OCR-Goldset aus `backend`: nur starten, wenn die benötigten Tesseract-Sprachdaten installiert sind. Synthetische Ergebnisse dürfen nicht als Bewertung mit echten Dokumenten ausgegeben werden.
   - Nutze vorhandene Backend-Tests für LocalSend-, API- und Sicherungslogik, sofern sie nicht bereits durch den Backend-Testlauf abgedeckt sind.
5. Prüfe für jeden Test, ob er bestehende Dateien verändert. Bei unerwarteten Änderungen, fehlenden Voraussetzungen oder nötiger Erhöhung mit Administratorrechten: stoppen und **BLOCKIERT** melden.

## Sicherheits- und Änderungsgrenzen

- Ändere keine Dateien, einschließlich `TODO.md`, Versionen, Manifeste und Tests. Setze keine Checkbox auf erledigt.
- Installiere keine Pakete, Sprachdaten, Zertifikate oder Systemkomponenten und ändere keine Registry-, Autostart- oder Firewall-Einstellungen.
- Starte nicht `scripts/build-windows.ps1` und führe keinen Installer aus: Der Ablauf kann UAC anfordern, Komponenten herunterladen oder Systemzustand ändern. Prüfe nur die Voraussetzungen und melde das Ergebnis.
- Verwende keine echten Archivdateien, Schlüssel oder privaten Dokumente. Nutze ausschließlich vorhandene isolierte Testfixtures.
- Veröffentliche nichts und erstelle keine Tags, Releases oder externen Dienste.
- Behaupte nicht, eine manuelle Abnahme sei bestanden, nur weil ein Build, Unit-Test oder synthetischer Test erfolgreich war.

## Bericht

Gib für jeden TODO-Punkt den Status (**AUTOMATISCH**, **TEILWEISE**, **BLOCKIERT** oder **MANUELL**), den ausgeführten Befehl und das Ergebnis bzw. den Grund aus. Trenne klar zwischen bestandenen automatisierten Tests und noch nötiger Realwelt-Abnahme. Fasse am Ende zusammen:

- welche Prüfungen bestanden oder fehlgeschlagen sind;
- was wegen fehlender Voraussetzungen blockiert ist;
- welche Punkte weiterhin manuell erledigt werden müssen.

Ändere die TODO-Liste nicht; der Bericht dient als Entscheidungsgrundlage für eine spätere Aktualisierung.
