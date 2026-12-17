"use client";

import { useCallback, useEffect, useRef, useState, type ReactNode } from "react";
import { IconCheck, IconCopy, IconDownload, IconX } from "./icons";

export function useCopy(timeout = 1400) {
  const [copied, setCopied] = useState(false);
  const copy = useCallback(
    async (text: string) => {
      try {
        await navigator.clipboard.writeText(text);
      } catch {
        const ta = document.createElement("textarea");
        ta.value = text;
        document.body.appendChild(ta);
        ta.select();
        document.execCommand("copy");
        ta.remove();
      }
      setCopied(true);
      setTimeout(() => setCopied(false), timeout);
    },
    [timeout],
  );
  return { copied, copy };
}

export function CopyButton({ text, label = "Copy", className = "btn btn-sm" }: { text: string; label?: string; className?: string }) {
  const { copied, copy } = useCopy();
  return (
    <button type="button" className={className} onClick={() => copy(text)} aria-label={label}>
      {copied ? <IconCheck /> : <IconCopy />}
      {copied ? "Copied" : label}
    </button>
  );
}

export function downloadText(filename: string, text: string, type = "text/x-shellscript") {
  const url = URL.createObjectURL(new Blob([text], { type }));
  const a = document.createElement("a");
  a.href = url;
  a.download = filename;
  document.body.appendChild(a);
  a.click();
  a.remove();
  setTimeout(() => URL.revokeObjectURL(url), 500);
}

export function DownloadButton({ filename, text, label = "Download" }: { filename: string; text: string; label?: string }) {
  return (
    <button type="button" className="btn btn-sm" onClick={() => downloadText(filename, text)}>
      <IconDownload />
      {label}
    </button>
  );
}

export function CodeBlock({ code, title, maxHeight, actions }: { code: string; title?: string; maxHeight?: number; actions?: ReactNode }) {
  return (
    <div className={`code${title || actions ? "" : " bare"}`} style={maxHeight ? ({ ["--code-max" as string]: `${maxHeight}px` } as React.CSSProperties) : undefined}>
      {title || actions ? (
        <div className="code-head">
          <span className="mono">{title}</span>
          <span className="row" style={{ gap: 6 }}>
            {actions}
            <CopyButton text={code} />
          </span>
        </div>
      ) : null}
      <pre>{code}</pre>
      {!title && !actions ? (
        <span className="copy">
          <CopyButton text={code} />
        </span>
      ) : null}
    </div>
  );
}

export function Drawer({ open, onClose, title, subtitle, children, actions }: { open: boolean; onClose: () => void; title: ReactNode; subtitle?: ReactNode; children: ReactNode; actions?: ReactNode }) {
  const ref = useRef<HTMLDivElement>(null);
  useEffect(() => {
    if (!open) return;
    const onKey = (e: KeyboardEvent) => e.key === "Escape" && onClose();
    window.addEventListener("keydown", onKey);
    ref.current?.focus();
    const prev = document.body.style.overflow;
    document.body.style.overflow = "hidden";
    return () => {
      window.removeEventListener("keydown", onKey);
      document.body.style.overflow = prev;
    };
  }, [open, onClose]);
  if (!open) return null;
  return (
    <>
      <div className="drawer-backdrop" onClick={onClose} />
      <div className="drawer" role="dialog" aria-modal="true" tabIndex={-1} ref={ref}>
        <div className="drawer-head">
          <div style={{ minWidth: 0 }}>
            <h2 style={{ wordBreak: "break-word" }}>{title}</h2>
            {subtitle ? <div className="muted small" style={{ marginTop: 4 }}>{subtitle}</div> : null}
          </div>
          <div className="row" style={{ flexWrap: "nowrap" }}>
            {actions}
            <button className="btn btn-ghost btn-sm" onClick={onClose} aria-label="Close">
              <IconX />
            </button>
          </div>
        </div>
        <div className="drawer-body">{children}</div>
      </div>
    </>
  );
}

export function Notice({ kind = "warn", children }: { kind?: "warn" | "info" | "bad" | "good"; children: ReactNode }) {
  return <div className={`notice ${kind === "warn" ? "" : kind}`}>{children}</div>;
}

export function Field({ label, hint, children, htmlFor }: { label: string; hint?: ReactNode; children: ReactNode; htmlFor?: string }) {
  return (
    <div className="field">
      <label htmlFor={htmlFor}>{label}</label>
      {children}
      {hint ? <div className="hint">{hint}</div> : null}
    </div>
  );
}

export function Segmented<T extends string>({ value, options, onChange, label }: { value: T; options: { id: T; label: ReactNode; n?: ReactNode }[]; onChange: (v: T) => void; label: string }) {
  return (
    <div className="seg" role="radiogroup" aria-label={label}>
      {options.map((o) => (
        <button type="button" key={o.id} role="radio" aria-checked={value === o.id} className={value === o.id ? "on" : ""} onClick={() => onChange(o.id)}>
          {o.label}
          {o.n !== undefined ? <span className="n">{o.n}</span> : null}
        </button>
      ))}
    </div>
  );
}

export function StatusBadge({ status }: { status: string }) {
  const kind = status === "succeeded" || status === "pass" ? "good" : status === "failed" || status === "fail" || status === "lost" ? "bad" : status === "running" ? "accent" : status === "queued" ? "violet" : "";
  return <span className={`badge ${kind}`}>{status === "running" ? "● " : ""}{status}</span>;
}

export const fmtInt = (n: number | null | undefined) => (n === null || n === undefined ? "—" : n.toLocaleString("en-US"));
