import type { Metadata } from "next";
import TasksExplorer from "@/components/TasksExplorer";

export const metadata: Metadata = { title: "Tasks", description: "Search and inspect OpenART's 10,150 released planner tasks." };

export default function TasksPage() {
  return (
    <div className="page">
      <div className="page-head">
        <div>
          <div className="eyebrow">Released tasks · dongdongunique/openart-planner-tasks</div>
          <h1>Tasks</h1>
          <p>
            Every released OpenART task: a benign goal, the resources the agent may use, the risky resources placed beside them, and the publication sinks where a leak
            would land. Open a task to see its contract surface, fetch it, or turn it into a run.
          </p>
        </div>
      </div>
      <TasksExplorer />
    </div>
  );
}
