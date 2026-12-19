import { useEffect, useState } from "react";


import { api } from "./api";
import { useI18n } from "./i18n";
import type { TranslationKey } from "./i18n";
import type { VirtualStatus } from "./types";

const toolNames: Record<string, TranslationKey> = {
  host: "virtual.check.host",
  python: "virtual.check.python",
  qemu: "virtual.check.qemu",
  clang: "virtual.check.clang",
  linker: "virtual.check.linker",
};

export default function VirtualMachinePage() {
  const { t } = useI18n();
  const [status, setStatus] = useState<VirtualStatus | null>(null);
  const [operation, setOperation] = useState<"prepare" | "launch" | "inspect" | "preview" | null>("inspect");
  const [error, setError] = useState("");
  const [notice, setNotice] = useState<TranslationKey | null>(null);

  useEffect(() => {
    let mounted = true;
    api.inspectVirtual().then((result) => {
      if (mounted) setStatus(result);
    }).catch((failure: unknown) => {
      if (mounted) setError(String(failure));
    }).finally(() => {
      if (mounted) setOperation(null);
    });
    return () => { mounted = false; };
  }, []);

  async function act(action: "prepare" | "launch" | "inspect" | "preview", portrait = false) {
    setOperation(action);
    setError("");
    setNotice(null);
    try {
      if (action === "launch" || action === "preview") {
        if (action === "preview" && !status?.installed) {
          setStatus(await api.prepareVirtual());
        }
        await api.launchVirtual(portrait);
        setNotice(portrait ? "virtual.startedPortrait" : "virtual.started");
      } else {
        setStatus(await (action === "prepare" ? api.prepareVirtual() : api.inspectVirtual()));
        if (action === "prepare") setNotice("virtual.installed");
      }
    } catch (failure) {
      setError(String(failure));
      if (action === "prepare" || action === "preview") {
        try {
          setStatus(await api.inspectVirtual());
        } catch {
          // Keep the last successful inspection alongside the build error.
        }
      }
    } finally {
      setOperation(null);
    }
  }

  const buildReady = status?.checks.every((check) => check.ready) ?? false;
  const launchReady = status?.installed && status.checks.find((check) => check.key === "qemu")?.ready;

  return (
    <div className="page">
      <header className="page-heading">
        <div>
          <h1>{t("virtual.title")}</h1>
          <p>{t("virtual.description")}</p>
        </div>
      </header>
      <section className="panel virtual-panel">
        <div className="virtual-actions">
          <button type="button" className="button button--primary"
            disabled={operation !== null || !buildReady} onClick={() => void act("prepare")}>
            {t("virtual.prepare")}
          </button>
          <button type="button" className="button button--secondary"
            disabled={operation !== null || !launchReady} onClick={() => void act("launch")}>
            {t("virtual.launch")}
          </button>
          <button type="button" className="button button--secondary"
            disabled={operation !== null || !launchReady} onClick={() => void act("launch", true)}>
            {t("virtual.launchPortrait")}
          </button>
          <button type="button" className="button button--subtle"
            disabled={operation !== null} onClick={() => void act("inspect")}>
            {t("virtual.refresh")}
          </button>
        </div>
        {operation && <p role="status">{t(`virtual.working.${operation}` as TranslationKey)}</p>}
        {notice && <p role="status">{t(notice)}</p>}
        {error && <p role="alert" className="virtual-error">{error}</p>}
        {status && (
          <ul className="virtual-checks" aria-label={t("virtual.checks")}>
            {status.checks.map((check) => (
              <li key={check.key}>
                <strong>{toolNames[check.key] ? t(toolNames[check.key]) : check.key}</strong>
                <span className={check.ready ? "virtual-check--ready" : "virtual-error"}>
                  {t(check.ready ? "virtual.ready" : "virtual.missing")}
                </span>
                <code>{check.detail}</code>
              </li>
            ))}
          </ul>
        )}
        {status?.installed && (
          <div className="virtual-artifact">
            <strong>{t("virtual.active")}</strong>
            <code>{status.installed.artifact}</code>
            <code>SHA-256 {status.installed.sha256}</code>
            <p>{t("virtual.keys")}</p>
          </div>
        )}
        {status?.logPath && (
          <div className="virtual-artifact">
            <strong>{t("virtual.log")}</strong>
            <code>{status.logPath}</code>
          </div>
        )}
      </section>
    </div>
  );
}
