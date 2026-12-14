import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { api, errorText, type Json } from "../../lib/api";
import { useNav } from "../../lib/nav";
import { Spinner, useUi } from "../ui";

/** Erklaerung fuer ein leeres Archiv: die drei Schritte und die LocalSend-Anleitung. */
export function Onboarding({ status }: { status: Json | undefined }) {
  const { go } = useNav();
  const qc = useQueryClient();
  const { toast, confirm } = useUi();
  const alias: string = status?.alias ?? "Save Your Documents";
  const running = Boolean(status?.running);
  const fw = useQuery({ queryKey: ["firewall"], queryFn: () => api.get<Json>("/api/firewall") });
  const allowFw = useMutation({
    mutationFn: () => api.post<Json>("/api/firewall/allow"),
    onSuccess: (r) => {
      void qc.invalidateQueries({ queryKey: ["firewall"] });
      if (r.ok) toast("Firewall-Regel angelegt");
      else
        toast(
          "Die Firewall-Regel wurde nicht angelegt. Bestätige die Windows-Abfrage mit „Ja“ und versuche es erneut.",
          "bad",
        );
    },
    onError: (e) => toast(errorText(e), "bad"),
  });

  const askFirewall = async () => {
    const ok = await confirm({
      title: "Firewall-Regel für das Heimnetz anlegen?",
      text: "Windows zeigt gleich ein Fenster „Benutzerkontensteuerung“ und fragt, ob Änderungen erlaubt sind. Wähle „Ja“. Die Freigabe gilt nur für private lokale Netzwerke (Heimnetz/WLAN), nicht für öffentliche WLANs oder das Internet.",
      confirmLabel: "Freigabe einrichten",
    });
    if (ok) allowFw.mutate();
  };
  const firewallMissing = fw.data?.supported === true && fw.data?.rule === false;

  return (
    <section className="card" aria-labelledby="start-title">
      <h2 id="start-title">So fängst du an</h2>
      <p className="muted" style={{ marginTop: 0, marginBottom: "1.25rem" }}>
        Dein Archiv ist noch leer. In drei Schritten kommen deine ersten Dokumente hinein.
      </p>
      <ol className="steps">
        <li>
          <span className="num" aria-hidden="true">
            1
          </span>
          <div>
            <h3>Foto vom Handy senden</h3>
            <p>Mache mit dem Handy ein Foto vom Dokument und sende es mit der App LocalSend an diesen Computer.</p>
          </div>
        </li>
        <li>
          <span className="num" aria-hidden="true">
            2
          </span>
          <div>
            <h3>Fotos sortieren</h3>
            <p>Lege zusammengehörige Seiten zu einem Dokument zusammen. Danach erkennt das Programm Firma, Datum, Betrag und Fristen.</p>
          </div>
        </li>
        <li>
          <span className="num" aria-hidden="true">
            3
          </span>
          <div>
            <h3>Prüfen</h3>
            <p>Kontrolliere, was erkannt wurde, und bestätige es. Erst geprüfte Dokumente zählen für Fristen und Auswertungen.</p>
          </div>
        </li>
      </ol>

      <div className="suggest" style={{ marginBottom: 0 }}>
        <h3>So sendest du Fotos mit LocalSend</h3>
        {running ? (
          <ol className="numbered">
            <li>Beide Geräte müssen im selben WLAN sein.</li>
            <li>Öffne LocalSend auf dem Handy und wähle das Foto aus.</li>
            <li>
              Tippe auf das Gerät <strong className="mono">„{alias}“</strong>.
            </li>
            <li>Bestätige die Anfrage hier im Programm.</li>
          </ol>
        ) : (
          <p>
            Der Empfang vom Handy ist gerade nicht bereit. Schalte ihn in den Einstellungen ein oder prüfe, ob der Port von einem anderen
            Programm belegt wird.
          </p>
        )}
        <div className="row wrap">
          {!running ? (
            <button className="btn primary small" onClick={() => go("settings", { tab: "empfang" })}>
              Empfang einstellen
            </button>
          ) : null}
          {firewallMissing ? (
            <button className="btn secondary small" disabled={allowFw.isPending} onClick={() => void askFirewall()}>
              Windows-Firewall freigeben
            </button>
          ) : null}
          <button className="btn primary small" onClick={() => go("import")}>
            Fotos vom Computer auswählen
          </button>
          {allowFw.isPending ? <Spinner label="Warte auf Bestätigung in Windows …" /> : null}
        </div>
        {firewallMissing ? (
          <p className="hint" style={{ marginTop: ".75rem", marginBottom: 0 }}>
            <strong>Hinweis:</strong> Für diesen Computer fehlt noch die Windows-Firewall-Regel. Wenn dein Handy{" "}
            <span className="mono">„{alias}“</span> im WLAN nicht findet, klicke oben auf „Windows-Firewall freigeben“.
          </p>
        ) : null}
      </div>
    </section>
  );
}
