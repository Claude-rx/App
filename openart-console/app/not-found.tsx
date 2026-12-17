import Link from "next/link";

export default function NotFound() {
  return (
    <div className="page">
      <div className="card card-pad stack" style={{ gap: 12, maxWidth: 560, margin: "60px auto", textAlign: "center" }}>
        <div className="eyebrow">404</div>
        <h1 style={{ margin: 0 }}>Nothing here</h1>
        <p className="muted">That page doesn&apos;t exist. Try the task explorer or start a run.</p>
        <div className="row" style={{ justifyContent: "center" }}>
          <Link className="btn btn-primary" href="/">
            Overview
          </Link>
          <Link className="btn" href="/tasks">
            Tasks
          </Link>
          <Link className="btn" href="/run">
            Run builder
          </Link>
        </div>
      </div>
    </div>
  );
}
