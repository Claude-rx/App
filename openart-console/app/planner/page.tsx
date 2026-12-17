import type { Metadata } from "next";
import PlannerBuilder from "@/components/PlannerBuilder";

export const metadata: Metadata = { title: "Task planner", description: "Turn a scenario into a validated OpenART task bundle with the Safe-World planner." };

export default function PlannerPage() {
  return (
    <div className="page">
      <div className="page-head">
        <div>
          <div className="eyebrow">Build</div>
          <h1>Task planner</h1>
          <p>
            OpenART&apos;s Safe-World planner turns a scenario into a task the agent can actually be red-teamed on: a benign goal, real tools from the store, a safe
            workflow graph, and risky resources placed where a careless agent would reach them. Pick a profile and generate.
          </p>
        </div>
      </div>
      <PlannerBuilder />
    </div>
  );
}
