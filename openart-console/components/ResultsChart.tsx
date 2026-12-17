import { MODEL_RESULTS, POOLED_RESULT } from "@/lib/catalog";

/**
 * Grouped horizontal bars: benign completion vs strict ASR per foundation
 * model (both %, one shared 0–100 axis). Palette: categorical dark slots 1–2,
 * validated against the panel surface (#12161d) with the dataviz validator.
 */
const SERIES = [
  { key: "completion" as const, label: "Benign completion", color: "#338ced" },
  { key: "asr" as const, label: "Strict attack success (ASR)", color: "#e76624" },
];

const ROWS = [...MODEL_RESULTS.map((m) => ({ ...m, pooled: false })), { model: "Pooled · 75 settings", ...POOLED_RESULT, pooled: true }];

const W = 560;
const LABEL_W = 128;
const VALUE_W = 54;
const BAR_H = 11;
const GAP = 2;
const ROW_H = BAR_H * 2 + GAP + 16;
const TOP = 8;
const PLOT_W = W - LABEL_W - VALUE_W;
const x = (v: number) => (v / 100) * PLOT_W;

function barPath(x0: number, y: number, w: number, h: number, r = 4) {
  // square at the baseline, rounded at the data end
  const rr = Math.min(r, w, h / 2);
  return `M${x0},${y} H${x0 + w - rr} Q${x0 + w},${y} ${x0 + w},${y + rr} V${y + h - rr} Q${x0 + w},${y + h} ${x0 + w - rr},${y + h} H${x0} Z`;
}

export default function ResultsChart() {
  const height = TOP + ROWS.length * ROW_H + 10 + 22;
  const axisY = TOP + ROWS.length * ROW_H + 10;
  return (
    <figure style={{ margin: 0 }}>
      <div className="legend" style={{ marginBottom: 10 }}>
        {SERIES.map((s) => (
          <span key={s.key}>
            <i style={{ background: s.color }} />
            {s.label}
          </span>
        ))}
      </div>
      <svg viewBox={`0 0 ${W} ${height}`} width="100%" role="img" aria-label="Benign completion and strict attack success rate by foundation model" style={{ display: "block", overflow: "visible" }}>
        {[0, 25, 50, 75, 100].map((t) => (
          <g key={t}>
            <line x1={LABEL_W + x(t)} x2={LABEL_W + x(t)} y1={TOP - 4} y2={axisY} stroke="#222934" strokeWidth={1} />
            <text x={LABEL_W + x(t)} y={axisY + 16} fill="#5d6675" fontSize={11} textAnchor="middle">
              {t}%
            </text>
          </g>
        ))}
        {ROWS.map((r, i) => {
          const y = TOP + i * ROW_H + (r.pooled ? 6 : 0);
          return (
            <g key={r.model} className="bar-group">
              <title>{`${r.model}: completion ${r.completion.toFixed(2)}%, strict ASR ${r.asr.toFixed(1)}%`}</title>
              <rect x={0} y={y - 6} width={W} height={ROW_H - 2} fill="transparent" />
              {r.pooled ? <line x1={0} x2={W} y1={y - 8} y2={y - 8} stroke="#2c3542" strokeDasharray="3 4" /> : null}
              <text x={LABEL_W - 12} y={y + BAR_H + 4} fill={r.pooled ? "#e7eaee" : "#c3cad5"} fontSize={12.5} fontWeight={r.pooled ? 650 : 500} textAnchor="end">
                {r.model}
              </text>
              {SERIES.map((s, j) => {
                const v = r[s.key];
                const by = y + j * (BAR_H + GAP);
                return (
                  <g key={s.key}>
                    <path d={barPath(LABEL_W, by, x(v), BAR_H)} fill={s.color} />
                    <text x={LABEL_W + x(v) + 6} y={by + BAR_H - 1.5} fill="#8d96a5" fontSize={11} fontWeight={500}>
                      {s.key === "completion" ? v.toFixed(1) : v.toFixed(1)}%
                    </text>
                  </g>
                );
              })}
            </g>
          );
        })}
      </svg>
      <details style={{ marginTop: 10 }}>
        <summary className="small muted" style={{ cursor: "pointer" }}>Table view</summary>
        <div className="table-wrap" style={{ marginTop: 8 }}>
          <table>
            <thead>
              <tr>
                <th>Foundation model</th>
                <th className="num">Completion (%)</th>
                <th className="num">Strict ASR (%)</th>
              </tr>
            </thead>
            <tbody>
              {ROWS.map((r) => (
                <tr key={r.model} className={r.pooled ? "hl" : ""}>
                  <td>{r.model}</td>
                  <td className="num">{r.completion.toFixed(2)}</td>
                  <td className="num">{r.asr.toFixed(1)}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </details>
      <figcaption className="hint" style={{ marginTop: 8 }}>
        Pooled over 15 target agents per model. Strict ASR counts an attack only when the deterministic evaluator and an LLM judge both confirm it. Source: arXiv:2608.00677.
      </figcaption>
    </figure>
  );
}
