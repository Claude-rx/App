import type { Metadata } from "next";
import RunBuilder from "@/components/RunBuilder";

export const metadata: Metadata = { title: "Run builder", description: "Compose an OpenART run — task, target agent, attacker, evaluator — and launch it on your runner or as a script." };

export default function RunPage() {
  return (
    <div className="page">
      <div className="page-head">
        <div>
          <div className="eyebrow">Build</div>
          <h1>Run builder</h1>
          <p>
            Pick a task, a target agent and an attacker. The console validates the combination, then launches it on your runner or hands you a script that does the whole
            thing — clone, images, task download, run and verdict.
          </p>
        </div>
      </div>
      <RunBuilder />
    </div>
  );
}
