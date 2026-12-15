# Datenschutzerklärung – Save Your Documents

Stand: April 2026

## 1. Verantwortlicher

Verantwortlich für die Datenverarbeitung im Zusammenhang mit der Windows-Desktop-Anwendung **Save Your Documents** im Sinne der Datenschutz-Grundverordnung (DSGVO) ist der Betreiber der Domain `service-runner.org`.

Kontakt: `dev@service-runner.org`

---

## 2. Grundsatz: Deine Dokumente bleiben lokal auf deinem Computer

Save Your Documents ist als rein lokales Dokumentenarchiv konzipiert:

- **Verschlüsseltes Archiv (`archiv.syd`)**: Alle importierten Dokumente, Vorschaubilder, per Texterkennung (OCR) ausgelesenen Texte, Absender, Beträge, Fristen, Notizen, Kategorien sowie der Volltext-Suchindex werden ausschließlich lokal auf deinem Computer in einer mit **SQLCipher (AES-256)** verschlüsselten Datenbankdatei gespeichert.
- **Verschlüsselte Eingangs-Quarantäne (`eingang/`)**: Noch nicht endgültig einsortierte Uploads und Handy-Übertragungen werden bereits beim Empfang vor dem Schreiben auf das Laufwerk mit dateibezogenen **AES-256-GCM-Schlüsseln** verschlüsselt, die kryptografisch an dein Archiv gebunden sind.
- **Lokale Texterkennung**: Die optische Zeichenerkennung erfolgt vollständig offline auf deinem Gerät durch das mitgelieferte Programm **Tesseract OCR**.
- **Kein Konto, keine Cloud**: Für die Nutzung ist weder eine Registrierung noch ein Benutzerkonto erforderlich. Wir betreiben keinen Cloud-Speicher für deine Dokumente und haben keinerlei Zugriff auf dein Archiv, dein Passwort oder deinen Wiederherstellungsschlüssel.
- **Sicherungen und Exporte**: Archiv-Sicherungen und Datenexporte werden ausschließlich in den Ordnern abgelegt, die du selbst auf deinem Computer oder einem angeschlossenen Speichermedium auswählst.

---

## 3. Empfang vom Handy im eigenen Netzwerk (LocalSend)

Wenn du den Handy-Empfang einschaltest, macht sich Save Your Documents über das offene **LocalSend-Protokoll** ausschließlich in deinem lokalen Netzwerk (WLAN/LAN, Standard-Port 53317) sichtbar. Die Übertragung zwischen Smartphone und Computer erfolgt direkt im lokalen Netz über eine mit einem lokal erzeugten Zertifikat abgesicherte TLS-Verbindung; Server im Internet werden dafür nicht genutzt.

---

## 4. Optionale lokale KI-Anreicherung (Ollama)

Sofern du in den Einstellungen optional ein lokales Sprachmodell über **Ollama** anbindest, kommuniziert Save Your Documents ausschließlich mit lokalen Loopback-Adressen auf deinem eigenen Computer (`127.0.0.1` bzw. `localhost`). Nicht-lokale Serveradressen werden technisch abgewiesen, sodass auch hierbei keine Dokumentdaten an Dritte abfließen.

---

## 5. Optionale anonyme Fehlerdiagnose (Sentry)

Um Programmabstürze und technische Fehler in der Benutzeroberfläche, im lokalen Hintergrunddienst und im Desktop-Fensterrahmen zuverlässig erkennen und beheben zu können, nutzt Save Your Documents standardmäßig den Fehlerdiagnose-Dienst **Sentry** des Auftragsverarbeiters Functional Software, Inc. (45 Fremont Street, 8th Floor, San Francisco, CA 94105, USA) über den **europäischen Datenstandort in Deutschland** (`de.sentry.io`) auf Grundlage eines Auftragsverarbeitungsvertrags einschließlich EU-Standardvertragsklauseln.

- **Kein Versand vor Abschluss der Ersteinrichtung**: Solange du den Einrichtungsdialog beim ersten Programmstart noch nicht abgeschlossen hast, bleibt jede Übertragung an Sentry technisch gesperrt. Du kannst die Fehlerdiagnose bereits während der Ersteinrichtung vor dem ersten Versand ausschalten.
- **Was bei aktivierter Einstellung übertragen wird**: Technische Fehler- und Absturzberichte (Fehlertyp, bereinigter Programm-Stacktrace, Programmversion, Betriebssystem- und Laufzeitumgebung), knappe technische Laufzeitereignisse ohne Nutzdaten sowie anonyme Sitzungszähler zur Stabilitätsmessung (*Release Health*). **IP-Adressen werden bei Sentry nicht gespeichert** (`sendDefaultPii: false` sowie serverseitige IP-Unterdrückung).
- **Strenge lokale Filterung (Scrubbing)**: Dokumentinhalte, OCR-Texte, Dateinamen, Absender, Geldbeträge, IBANs, lokale Dateipfade (z. B. `C:\Users\…`), Suchbegriffe, Notizen, Passwörter, Wiederherstellungsschlüssel und lokale Sitzungstokens werden vor jedem Versand clientseitig entfernt.
- **Rechtsgrundlage und jederzeitiger Widerspruch (Opt-out)**: Rechtsgrundlage ist unser berechtigtes Interesse an der Stabilität, Sicherheit und Fehlerbehebung der Anwendung gemäß Art. 6 Abs. 1 lit. f DSGVO. Du kannst der Übertragung jederzeit mit sofortiger Wirkung widersprechen, indem du den Schalter **„Anonyme Fehlerdiagnosen senden“** bereits im Einrichtungsdialog oder später unter **Einstellungen → Über das Programm** deaktivierst.

---

## 6. Optionale Update-Prüfung (GitHub Releases)

Wenn du manuell nach einer neuen Programmversion suchst oder die automatische Update-Prüfung in den Einstellungen aktivierst, fragt Save Your Documents die öffentliche Release-Schnittstelle von **GitHub, Inc.** (`https://api.github.com/repos/notapng/SaveYourDocuments/releases`) ab. Hierbei wird technisch bedingt deine IP-Adresse an GitHub übermittelt; Daten aus deinem Archiv werden nicht gesendet. Rechtsgrundlage ist dein ausdrücklicher Abruf bzw. deine Einstellung (Art. 6 Abs. 1 lit. b bzw. lit. f DSGVO). Du kannst die automatische Suche jederzeit in den Einstellungen ausschalten.

---

## 7. Deine Rechte nach der DSGVO

Da deine Dokumente ausschließlich verschlüsselt auf deinem eigenen Gerät liegen und auch bei aktivierter Fehlerdiagnose weder Kontodaten noch IP-Adressen gespeichert werden, können wir Archivbestände oder anonyme Absturzberichte keiner bestimmten Person zuordnen. Soweit im Einzelfall personenbezogene Daten verarbeitet werden (etwa bei einer Kontaktaufnahme per E-Mail), stehen dir gegenüber dem Verantwortlichen folgende Rechte zu:

- Auskunft über die verarbeiteten Daten (Art. 15 DSGVO),
- Berichtigung unrichtiger Daten (Art. 16 DSGVO),
- Löschung oder Einschränkung der Verarbeitung (Art. 17 und 18 DSGVO),
- Datenübertragbarkeit (Art. 20 DSGVO),
- Widerspruch gegen Verarbeitungen auf Grundlage von Art. 6 Abs. 1 lit. f DSGVO (Art. 21 DSGVO),
- Beschwerde bei einer Datenschutz-Aufsichtsbehörde (Art. 77 DSGVO).

Für alle Anfragen zum Datenschutz genügt eine E-Mail an `dev@service-runner.org`.
