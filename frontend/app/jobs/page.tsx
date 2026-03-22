import { AppShell } from "@/components/layout/app-shell";
import { JobsBoard } from "@/components/jobs/jobs-board";

export default function JobsPage() {
  return (
    <AppShell>
      <JobsBoard />
    </AppShell>
  );
}
