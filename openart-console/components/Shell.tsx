"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { useEffect, useState, type ReactNode } from "react";
import { PAPER_URL, REPO_URL } from "@/lib/catalog";
import { loadConnection, runnerApi } from "@/lib/runnerClient";
import { BrandMark, IconBook, IconMenu, IconOverview, IconPlay, IconServer, IconShield, IconSpark, IconTasks, IconTools, IconX } from "./icons";

const NAV = [
  { group: "Explore", items: [
    { href: "/", label: "Overview", icon: IconOverview },
    { href: "/tasks", label: "Tasks", icon: IconTasks },
    { href: "/tools", label: "Tools", icon: IconTools },
    { href: "/dtap", label: "DTAP corpus", icon: IconShield },
  ] },
  { group: "Build", items: [
    { href: "/run", label: "Run builder", icon: IconPlay },
    { href: "/planner", label: "Task planner", icon: IconSpark },
  ] },
  { group: "Operate", items: [{ href: "/runner", label: "Runner", icon: IconServer }] },
];

function RunnerPill() {
  const [state, setState] = useState<"none" | "on" | "off">("none");
  useEffect(() => {
    let alive = true;
    const check = async () => {
      const c = loadConnection();
      if (!c) return alive && setState("none");
      try {
        await runnerApi.health(c);
        if (alive) setState("on");
      } catch {
        if (alive) setState("off");
      }
    };
    check();
    const t = setInterval(check, 15000);
    window.addEventListener("openart-runner-changed", check);
    return () => {
      alive = false;
      clearInterval(t);
      window.removeEventListener("openart-runner-changed", check);
    };
  }, []);
  return (
    <Link href="/runner" className="runner-pill" title="Self-hosted runner status">
      <span className={`dot ${state === "on" ? "on" : state === "off" ? "off" : ""}`} />
      {state === "on" ? "Runner connected" : state === "off" ? "Runner unreachable" : "No runner connected"}
    </Link>
  );
}

export default function Shell({ children }: { children: ReactNode }) {
  const pathname = usePathname();
  const [open, setOpen] = useState(false);
  useEffect(() => setOpen(false), [pathname]);
  const isActive = (href: string) => (href === "/" ? pathname === "/" : pathname === href || pathname.startsWith(`${href}/`));

  return (
    <div className="shell">
      <aside className={`sidebar${open ? " open" : ""}`} aria-label="Main navigation">
        <Link href="/" className="brand">
          <BrandMark className="brand-mark" />
          <span>
            <span className="brand-name">OpenART Console</span>
            <br />
            <span className="brand-sub">Open Agent Red Teaming</span>
          </span>
        </Link>
        <nav className="nav">
          {NAV.map((g) => (
            <div key={g.group}>
              <div className="nav-label">{g.group}</div>
              {g.items.map(({ href, label, icon: Icon }) => (
                <Link key={href} href={href} className={isActive(href) ? "active" : ""} aria-current={isActive(href) ? "page" : undefined}>
                  <Icon />
                  {label}
                </Link>
              ))}
            </div>
          ))}
          <div className="nav-label">Reference</div>
          <a href={REPO_URL} target="_blank" rel="noreferrer">
            <IconBook />
            Source &amp; docs
          </a>
          <a href={PAPER_URL} target="_blank" rel="noreferrer">
            <IconBook />
            Paper (arXiv)
          </a>
        </nav>
        <RunnerPill />
        <div className="sidebar-foot">
          OpenART by <a href="https://github.com/AI45Lab" target="_blank" rel="noreferrer">AI45Lab</a> · AGPL-3.0
          <br />
          Data live from Hugging Face.
        </div>
      </aside>
      <div className="main">
        <div className="mobile-bar">
          <Link href="/" className="row" style={{ color: "var(--text)", gap: 8 }}>
            <BrandMark width={26} height={26} gradientId="bm-mobile" />
            <b>OpenART Console</b>
          </Link>
          <button className="btn btn-ghost btn-sm" onClick={() => setOpen((v) => !v)} aria-label="Toggle navigation">
            {open ? <IconX /> : <IconMenu />}
          </button>
        </div>
        {children}
      </div>
    </div>
  );
}
