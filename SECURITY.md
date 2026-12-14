# Sicherheitsrichtlinie (Security Policy)

Save Your Documents speichert persönliche Dokumente lokal und verschlüsselt auf deinem Windows-Computer. Sicherheit und Vertraulichkeit haben höchste Priorität.

## Unterstützte Versionen

| Version | Sicherheitsupdates |
|---|---|
| `1.0.x` / aktueller Stand auf `main` (`0.2.4-beta`) | Ja |
| `< 0.2.4-beta` (`0.2.3` und älter) | Nein – bitte auf die aktuelle Version aktualisieren |

## Sicherheitslücke melden (Responsible Disclosure)

Bitte melde ausnutzbare Sicherheitslücken **nicht** über öffentliche GitHub-Issues.

Nutze stattdessen einen der folgenden vertraulichen Wege:

1. **E-Mail:** `dev@service-runner.org` (Betreff z. B. `SECURITY: Save Your Documents`)
2. **GitHub Private Vulnerability Reporting:** im Repository [moonyxk/SaveYourDocuments](https://github.com/moonyxk/SaveYourDocuments/security/advisories/new) (sofern aktiviert)

Bitte füge nach Möglichkeit folgende Angaben bei:

- betroffene Version (bzw. Commit-Hash) und Windows-Build,
- betroffene Komponente (Python-Sidecar, Tauri-Hülle, Frontend, NSIS-Installer, LocalSend-Empfänger),
- nachvollziehbare Schritte zur Reproduktion (ohne echte vertrauliche Dokumente),
- Einschätzung der Auswirkung (z. B. Umgehung des lokalen API-Tokens, Entschlüsselung ohne Schlüssel, Pfad-Traversal beim Import/Export).

Wir bestätigen den Eingang in der Regel innerhalb von **7 Tagen**, halten dich über die Behebung auf dem Laufenden und veröffentlichen nach Bereitstellung eines Updates einen abgestimmten Sicherheitshinweis.

## Sicherheitsarchitektur im Überblick

- **Verschlüsseltes Einzeldatei-Archiv (`archiv.syd`):** SQLCipher 4 mit 8192-Byte-Seitengröße. Originale, Vorschaubilder, Volltextindex (FTS5), Metadaten und Prüfprotokoll liegen ausschließlich in dieser verschlüsselten Datenbank.
- **Schlüsselverwaltung:** Wahlweise zufälliger 256-Bit-Schlüssel (unter Windows per DPAPI an das eigene Benutzerkonto gebunden, gesichert über einen 32-Byte-Wiederherstellungsschlüssel) oder eigenes Passwort; optionale 4–8-stellige Schnell-PIN mit Fehlversuchsbegrenzung.
- **Verschlüsselte Eingangs-Quarantäne (`eingang/`):** Noch nicht bestätigte Uploads und LocalSend-Übertragungen werden stückweise mit AES-256-GCM und dateibezogenen HKDF-SHA256-Unterschlüsseln (`SYDQ01`) verschlüsselt, die aus einem im geöffneten Archiv gespeicherten Geheimnis abgeleitet sind. Bei gesperrtem Archiv sind Quarantänedateien unlesbar.
- **Lokale API-Grenze:** Der Python-Sidecar bindet ausschließlich an `127.0.0.1`, prüft `Host`, `Origin` und ein pro Laufzeit zufällig erzeugtes Sitzungs-Token (`X-SYD-Token`) und hält das Token in der Oberfläche ausschließlich im flüchtigen `sessionStorage`. Das Tauri-WebView besitzt keine privilegierten Tauri-IPC-Rechte.
- **Abgesicherter WLAN-Empfang (LocalSend v2.2):** Standardmäßig HTTPS mit eigenem Zertifikat, Dateityp-Prüfung per Header **und** Magic-Bytes (nur unterstützte Bilder und PDF), Größenlimits, SHA-256-Prüfung, bereinigte Dateinamen, Rate-Limit, optionaler PIN-Schutz (Sperre nach 5 Fehlversuchen) und Windows-Firewall-Regel auf Profil `Privat` + `localsubnet`.
- **Integritätsprüfung des Installers:** Da für Version `1.0.0` bewusst kein kommerzielles Code-Signing-Zertifikat eingesetzt wird, veröffentlicht jedes GitHub-Release eine `SHA256SUMS.txt`, mit der der heruntergeladene Installer per `Get-FileHash -Algorithm SHA256` geprüft werden kann.
