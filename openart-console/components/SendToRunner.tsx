"use client";

import Link from "next/link";
import { useEffect, useRef, useState } from "react";
import { loadConnection, runnerApi, waitForJob, type RunnerConnection } from "@/lib/runnerClient";
import type { Mapped, RunnerRunPlan } from "@/lib/runnerJobs";
import { IconPlay } from "./icons";

type Phase =
  | { k: "idle" }
  | { k: "busy"; msg: string; jobId?: string }
  | { k: "done"; jobId: string; runId?: string }
  | { k: "err"; msg: string; jobId?: string };

export function useRunnerConnection(): RunnerConnection | null {
  const [conn, setConn] = useState<RunnerConnection | null>(null);
  useEffect(() => {
    const read = () => setConn(loadConnection());
    read();
    window.addEventListener("openart-runner-changed", read);
    window.addEventListener("storage", read);
    return () => {
      window.removeEventListener("openart-runner-changed", read);
      window.removeEventListener("storage", read);
    };
  }, []);
  return conn;
}

/**
 * Submits a run plan to the user's runner: provisions the smoke task if
 * needed, runs the prerequisite fetch job and waits for it, then queues the
 * main job. Each step is visible; the result links to the job on /runner.
 */
export default function SendToRunner({ plan, label = "Run on my runner" }: { plan: Mapped<RunnerRunPlan>; label?: string }) {
  const conn = useRunnerConnection();
  const [phase, setPhase] = useState<Phase>({ k: "idle" });
  const abort = useRef<AbortController | null>(null);
  useEffect(() => () => abort.current?.abort(), []);

  if (!conn) {
    return (
      <div className="notice info">
        <span>
          <Link href="/runner">Connect your runner</Link> to launch this from the browser — it runs on your machine, with your Docker and your keys.
        </span>
      </div>
    );
  }

  const busy = phase.k === "busy";

  async function go() {
    if (!conn || !plan.ok) return;
    const ctl = new AbortController();
    abort.current = ctl;
    const p = plan.value;
    try {
      if (p.provisionSmoke) {
        setPhase({ k: "busy", msg: "Provisioning the local smoke task…" });
        await runnerApi.provisionSmoke(conn);
      }
      if (p.pre) {
        setPhase({ k: "busy", msg: "Queuing the download…" });
        const { job: pre } = await runnerApi.submit(conn, p.pre);
        setPhase({ k: "busy", msg: "Downloading the task and its tools…", jobId: pre.id });
        const done = await waitForJob(conn, pre.id, (j) => setPhase({ k: "busy", msg: `Downloading the task and its tools… (${j.status})`, jobId: pre.id }), 2000, ctl.signal);
        if (done.job.status !== "succeeded") {
          setPhase({ k: "err", msg: `The download job ${done.job.status}.`, jobId: pre.id });
          return;
        }
      }
      setPhase({ k: "busy", msg: "Queuing the run…" });
      const { job } = await runnerApi.submit(conn, p.job);
      setPhase({ k: "done", jobId: job.id, runId: typeof job.params.run_id === "string" ? job.params.run_id : undefined });
    } catch (e) {
      if ((e as Error).name === "AbortError") return;
      setPhase({ k: "err", msg: (e as Error).message });
    }
  }

  return (
    <div className="stack" style={{ gap: 8 }}>
      <div className="row">
        <button className="btn btn-primary" disabled={!plan.ok || busy} onClick={go} title={plan.ok ? undefined : plan.error}>
          <IconPlay /> {busy ? "Working…" : label}
        </button>
        <span className="small muted mono">{conn.url}</span>
      </div>
      {!plan.ok ? <div className="small muted">{plan.error}</div> : null}
      {phase.k === "busy" ? (
        <div className="small muted">
          {phase.msg}
          {phase.jobId ? (
            <>
              {" "}
              · <Link href={`/runner?job=${encodeURIComponent(phase.jobId)}`}>follow the log</Link>
            </>
          ) : null}
          <div className="small faint">Keep this tab open until the run is queued.</div>
        </div>
      ) : null}
      {phase.k === "done" ? (
        <div className="notice good">
          <span>
            Queued{phase.runId ? <> as <span className="mono">{phase.runId}</span></> : null}. <Link href={`/runner?job=${encodeURIComponent(phase.jobId)}`}>Open the live log →</Link>
          </span>
        </div>
      ) : null}
      {phase.k === "err" ? (
        <div className="notice bad">
          <span>
            {phase.msg}
            {phase.jobId ? (
              <>
                {" "}
                <Link href={`/runner?job=${encodeURIComponent(phase.jobId)}`}>See the log</Link>
              </>
            ) : null}
          </span>
        </div>
      ) : null}
    </div>
  );
}
