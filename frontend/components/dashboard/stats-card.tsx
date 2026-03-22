import { ArrowUpRight } from "lucide-react";

import { Card, CardDescription, CardTitle } from "@/components/ui/card";

export function StatsCard({ label, value, delta }: { label: string; value: string; delta: string }) {
  return (
    <Card>
      <div className="flex items-start justify-between">
        <div>
          <CardDescription>{label}</CardDescription>
          <CardTitle className="mt-3 text-3xl">{value}</CardTitle>
        </div>
        <div className="rounded-2xl bg-accent p-2 text-accentForeground">
          <ArrowUpRight className="h-4 w-4" />
        </div>
      </div>
      <p className="mt-4 text-sm text-success">{delta} vs last 30 days</p>
    </Card>
  );
}
