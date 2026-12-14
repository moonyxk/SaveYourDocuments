import { useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { api, errorText, type Json } from "../../lib/api";
import { syncTelemetry } from "../../lib/sentry";
import { LegalModal, type LegalDocKind } from "../LegalModal";
import { ErrorBox, Spinner, useUi } from "../ui";
import { FormError, Section, Switch, useSaveSettings, useStatus, useSystem } from "./shared";
import { UpdateSection } from "./Updates";

export function AboutTab({ settings }: { settings: Json }) {
  const qc = useQueryClient();
  const { toast } = useUi();
  const status = useStatus();
  const system = useSystem();
  const { save, saving, error } = useSaveSettings();
  const [legal, setLegal] = useState<LegalDocKind | null>(null);
  const autostart = useQuery({
    queryKey: ["autostart"],
    queryFn: () => api.get<{ enabled: boolean | null; shell: string }>("/api/autostart"),
  });
  const setAutostart = useMutation({
    mutationFn: (enabled: boolean) => api.put<{ enabled: boolean | null; shell: string }>("/api/autostart", { enabled }),
    onSuccess: (res) => {
      qc.setQueryData(["autostart"], res);
      void qc.invalidateQueries({ queryKey: ["status"] });
      toast("Gespeichert");
    },
    onError: (e) => toast(errorText(e), "bad"),
  });
  const s = system.data?.storage;
  const folder: string | undefined = s?.vault_path ? s.vault_path.replace(/[\\/][^\\/]*$/, "") : undefined;
  const telemetryOn = settings?.telemetry_enabled ?? status.data?.telemetry_preference ?? true;
  const autostartOn = Boolean(autostart.data?.enabled ?? status.data?.autostart_enabled);
  const isTauri = (autostart.data?.shell ?? status.data?.shell) === "tauri";

  const toggleTelemetry = async (next: boolean) => {
    const ok = await save({ telemetry_enabled: next });
    if (ok) syncTelemetry(next);
  };

  return (
    <>
      <Section id="st-about" title="Über das Programm">
        {status.isPending ? (
          <Spinner />
        ) : status.isError ? (
          <ErrorBox error={status.error} retry={() => void status.refetch()} />
        ) : (
          <dl className="st-kv">
            <dt>Programm</dt>
            <dd>Save Your Documents</dd>
            <dt>Version</dt>
            <dd className="mono" data-testid="app-version">
              {status.data.version}
            </dd>
            <dt>Archivdatei</dt>
            <dd className="mono">{s?.vault_path ?? "–"}</dd>
            <dt>Ordner der Daten</dt>
            <dd className="mono">{folder ?? "–"}</dd>
          </dl>
        )}
      </Section>

      {status.data ? <UpdateSection version={status.data.version} /> : null}

      <Section id="st-local" title="Dokumente bleiben lokal und Datenschutz">
        <p>
          Deine Dokumente, die Texterkennung und alle Einstellungen bleiben verschlüsselt auf diesem Computer – ohne
          Konto und ohne Cloud-Speicher. Dokumente vom Handy kommen ausschließlich über dein eigenes lokales WLAN an;
          Sicherungen legt das Programm nur dort ab, wo du es unter „Sicherung und Speicher“ festlegst. Die manuelle
          oder eingeschaltete automatische Update-Prüfung fragt lediglich die öffentliche Versionsliste bei GitHub ab,
          ohne Archivdaten zu übertragen.
        </p>
        <hr className="st-divider" />
        <Switch
          checked={telemetryOn}
          disabled={saving}
          onChange={(v) => void toggleTelemetry(v)}
          title="Anonyme Fehlerdiagnosen senden"
          text="Sendet bei Programmabstürzen streng bereinigte Fehlerberichte und anonyme Sitzungsdaten an unseren EU-Server bei Sentry (Deutschland, ohne IP-Speicherung). Dokumentinhalte, Dateinamen, Pfade, Suchbegriffe oder Passwörter werden niemals übertragen."
          testId="sw-telemetry"
        />
        <FormError>{error}</FormError>
        <div className="row wrap" style={{ marginTop: ".75rem" }}>
          <button
            className="btn secondary"
            type="button"
            onClick={() => setLegal("privacy")}
            data-testid="btn-privacy"
          >
            Datenschutzerklärung lesen
          </button>
        </div>
      </Section>

      <Section id="st-bg" title="Autostart und Hintergrundbetrieb">
        <p>
          Damit das Handy jederzeit Dokumente senden kann und Erinnerungen pünktlich kommen, läuft das Programm im
          Hintergrund weiter, auch wenn du das Fenster schließt. Du erkennst es am Symbol neben der Uhr. Beenden kannst
          du es über das Menü dieses Symbols. Solange das Programm beendet ist, ist der Empfang vom Handy aus.
        </p>
        <Switch
          checked={autostartOn}
          disabled={setAutostart.isPending || !isTauri}
          onChange={(v) => setAutostart.mutate(v)}
          title="Mit Windows starten"
          text={
            isTauri
              ? "Startet Save Your Documents nach der Anmeldung automatisch im Hintergrund neben der Uhr. Synchron mit dem Häkchen im Tray-Menü."
              : "Der Windows-Autostart steht in der installierten Desktop-App zur Verfügung."
          }
          testId="sw-autostart"
        />
      </Section>

      <Section id="st-licence" title="Lizenz und Open-Source-Bestandteile">
        <p>
          Save Your Documents steht unter der MIT-Lizenz (Copyright © 2026 moonyxk). Die Anwendung bündelt bewährte
          freie Software – darunter Tesseract OCR für die Texterkennung, SQLCipher für die Archivverschlüsselung,
          PDFium, CPython, Pillow, pi-heif/libheif, Tauri, React sowie die Schriften Inter und JetBrains Mono – jeweils
          unter den Lizenzen ihrer Urheber. Die Handy-Übertragung folgt dem offenen LocalSend-Protokoll.
        </p>
        <div className="row wrap" style={{ marginTop: ".75rem" }}>
          <button
            className="btn secondary"
            type="button"
            onClick={() => setLegal("licenses")}
            data-testid="btn-third-party-notices"
          >
            Drittanbieter-Lizenzen anzeigen
          </button>
        </div>
      </Section>

      {legal ? <LegalModal kind={legal} onClose={() => setLegal(null)} /> : null}
    </>
  );
}
