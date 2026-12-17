import type { Metadata } from "next";
import DtapExplorer from "@/components/DtapExplorer";

export const metadata: Metadata = { title: "DTAP corpus", description: "Browse the 208 DecodingTrust-Agent tasks converted to OpenART bundles." };

export default function DtapPage() {
  return (
    <div className="page">
      <div className="page-head">
        <div>
          <div className="eyebrow">Benchmark pack · dongdongunique/openart-dtap-corpus</div>
          <h1>DTAP corpus</h1>
          <p>
            208 DecodingTrust-Agent Platform tasks converted to OpenART bundles: live sandboxed services, a seeded benign base, ported upstream judges, and a Graph-RL
            attacker that materializes each attack objective. Open a task to read it file by file.
          </p>
        </div>
      </div>
      <DtapExplorer />
    </div>
  );
}
