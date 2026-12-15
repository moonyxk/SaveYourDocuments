# 2-Minuten-Checkliste: Sentry-Konto für Save Your Documents (`sentry.io`)

Vor dem produktiven Release müssen im Sentry-Konto einmalig **zwei Kontoeinstellungen** aktiv sein, damit Sentry serverseitig weder IP-Adressen speichert noch ohne Auftragsverarbeitungsvertrag (AVV/DPA) läuft.

---

## 1. Auftragsverarbeitungsvertrag (DPA) per Klick bestätigen (~30 Sek.)

1. Öffne <https://sentry.io/auth/login/> und melde dich mit deinem Organisationskonto an.
2. Klicke links unten auf **Settings** (Zahnrad).
3. Öffne unter *Organization* den Punkt **Legal & Compliance**.
4. Klicke bei **Data Processing Addendum (DPA)** auf **Review & Accept** (bzw. prüfe, dass dort bereits *Accepted* mit Datum steht) und bestätige.

---

## 2. Speicherung von IP-Adressen serverseitig unterbinden (~60 Sek.)

### A. Organisationsweit setzen (gilt als Standard für alle Projekte)

1. Bleibe in **Settings → Security & Privacy** (unter *Organization*).
2. Stelle sicher, dass folgende Schalter **aktiviert** sind:
   - **Data Scrubbing** → `Ein`
   - **Scrub IP Addresses** → `Ein`
   - **Prevent Storing of IP Addresses** → `Ein` *(wichtigster Schalter: verwirft Client-IPs bereits beim Ingest, bevor ein Event gespeichert wird)*
3. Änderungen speichern (Sentry speichert Umschalter sofort).

### B. In allen drei Save-Your-Documents-Projekten kurz gegenprüfen

Unsere drei DSNs zeigen auf drei Projekte in derselben EU-Organisation (`o4512549862637568.ingest.de.sentry.io`):
- Backend-Projekt (`4512551500513360`)
- Desktop-/Tauri-Projekt (`4512551500578896`)
- Frontend-Projekt (`4512551500578897`)

Für jedes der drei Projekte:
1. Gehe zu **Settings → Projects → \<Projektname\> → Security & Privacy**.
2. Prüfe, dass **Prevent Storing of IP Addresses** nicht auf Projekt-Ebene übersteuert/ausgeschaltet ist (`Ein` bzw. von der Organisation geerbt).

---

## 3. Optionale Gegenprüfung per `sentry-cli` / API (~30 Sek.)

Falls `sentry-cli` angemeldet ist (`sentry-cli login --url https://sentry.io`), lassen sich die Flags für Organisation und Projekte direkt im Terminal prüfen.
Die Domain `de.sentry.io` ist weiterhin die EU-Ingest-Domain der DSNs, nicht die Weboberfläche:

```powershell
# Aktiven Login und Organisation prüfen
sentry-cli info

# Projekt-Flags (storeCrashReports, scrubIPAddresses, scrapeJavaScript etc.) je Projekt abfragen
$org = "<dein-sentry-org-slug>"
sentry-cli api "/organizations/$org/" | ConvertFrom-Json | Select-Object slug, scrubIPAddresses, dataScrubber
sentry-cli api "/organizations/$org/projects/" | ConvertFrom-Json | ForEach-Object {
    $detail = sentry-cli api "/projects/$org/$($_.slug)/" | ConvertFrom-Json
    [PSCustomObject]@{
        project                  = $detail.slug
        dataScrubber             = $detail.dataScrubber
        scrubIPAddresses         = $detail.scrubIPAddresses
        SafeFields               = ($detail.safeFields -join ",")
    }
}
```

Erwartetes Ergebnis: `dataScrubber = True` und `scrubIPAddresses = True` auf Organisation und allen drei Projekten.
