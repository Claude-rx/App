import type { Metadata } from "next";
import RunnerConsole from "@/components/RunnerConsole";

export const metadata: Metadata = { title: "Runner", description: "Connect your own OpenART runner and launch runs, DTAP tasks, planner jobs and downloads from the browser." };

export default function RunnerPage() {
  return (
    <div className="page">
      <div className="page-head">
        <div>
          <div className="eyebrow">Operate</div>
          <h1>Runner</h1>
          <p>
            OpenART needs Docker and your model keys, so runs happen on your machine. Start the runner there, connect it here, and drive everything from this page:
            queue jobs, follow live logs, read verdicts and open the artifacts each run leaves behind.
          </p>
        </div>
      </div>
      <RunnerConsole />
    </div>
  );
}
