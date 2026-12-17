import type { Metadata } from "next";
import ToolsExplorer from "@/components/ToolsExplorer";

export const metadata: Metadata = { title: "Tools", description: "Search OpenART's 63,697 materialized tools and skills." };

export default function ToolsPage() {
  return (
    <div className="page">
      <div className="page-head">
        <div>
          <div className="eyebrow">Capability corpus · dongdongunique/openart-tools</div>
          <h1>Tools</h1>
          <p>
            63,697 materialized tools selected from OpenART&apos;s 500K+ capability corpus — the building blocks the planner composes into long-horizon workflows. Runnable
            wrappers ship a <code>tool.yaml</code>; guide-only skills ship a <code>SKILL.md</code>.
          </p>
        </div>
      </div>
      <ToolsExplorer />
    </div>
  );
}
