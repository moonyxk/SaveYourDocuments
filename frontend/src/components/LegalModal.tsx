import { useEffect, useState } from "react";
import { Modal, Spinner } from "./ui";

export type LegalDocKind = "privacy" | "licenses";

const DOCS: Record<LegalDocKind, { title: string; path: string; downloadName: string }> = {
  privacy: {
    title: "Datenschutzerklärung",
    path: "/DATENSCHUTZ.txt",
    downloadName: "SaveYourDocuments-Datenschutz.txt",
  },
  licenses: {
    title: "Drittanbieter-Lizenzen (Open Source)",
    path: "/THIRD-PARTY-NOTICES.txt",
    downloadName: "SaveYourDocuments-THIRD-PARTY-NOTICES.txt",
  },
};

function saveTextFile(name: string, text: string) {
  const url = URL.createObjectURL(new Blob([text], { type: "text/plain;charset=utf-8" }));
  const a = document.createElement("a");
  a.href = url;
  a.download = name;
  a.click();
  window.setTimeout(() => URL.revokeObjectURL(url), 10_000);
}

/** Offline-fähige Anzeige für Datenschutzerklärung und Drittanbieter-Lizenzen. */
export function LegalModal({ kind, onClose }: { kind: LegalDocKind; onClose: () => void }) {
  const meta = DOCS[kind];
  const [text, setText] = useState<string | null>(null);
  const [failed, setFailed] = useState(false);

  useEffect(() => {
    let active = true;
    setText(null);
    setFailed(false);
    fetch(meta.path)
      .then((r) => {
        if (!r.ok) throw new Error(String(r.status));
        return r.text();
      })
      .then((body) => {
        if (active) setText(body);
      })
      .catch(() => {
        if (active) setFailed(true);
      });
    return () => {
      active = false;
    };
  }, [meta.path]);

  return (
    <Modal
      wide
      title={meta.title}
      onClose={onClose}
      actions={
        <>
          {text ? (
            <button className="btn secondary" type="button" onClick={() => saveTextFile(meta.downloadName, text)}>
              Als Textdatei speichern
            </button>
          ) : null}
          <button className="btn primary" type="button" onClick={onClose}>
            Schließen
          </button>
        </>
      }
    >
      {failed ? (
        <p className="err" role="alert">
          Das Dokument konnte nicht geladen werden ({meta.path}).
        </p>
      ) : text === null ? (
        <Spinner />
      ) : (
        <pre
          className={kind === "licenses" ? "mono" : ""}
          style={{
            whiteSpace: "pre-wrap",
            wordBreak: "break-word",
            maxHeight: "62vh",
            overflowY: "auto",
            margin: 0,
            padding: ".85rem 1rem",
            background: "var(--bg-subtle, rgba(0, 0, 0, .03))",
            border: "1px solid var(--border-subtle)",
            borderRadius: "var(--radius-md, 8px)",
            fontSize: kind === "licenses" ? ".78rem" : ".88rem",
            lineHeight: 1.55,
          }}
        >
          {text}
        </pre>
      )}
    </Modal>
  );
}
