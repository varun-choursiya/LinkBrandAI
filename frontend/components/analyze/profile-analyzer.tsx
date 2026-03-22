"use client";

import { useState, useTransition } from "react";
import { Radar, WandSparkles } from "lucide-react";

import { Button } from "@/components/ui/button";
import { Card, CardDescription, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Spinner } from "@/components/ui/spinner";
import { api } from "@/lib/api";
import type { ProfileAnalysis } from "@/lib/types";

export function ProfileAnalyzer() {
  const [targetRole, setTargetRole] = useState("AI Product Manager");
  const [result, setResult] = useState<ProfileAnalysis | null>(null);
  const [error, setError] = useState("");
  const [isPending, startTransition] = useTransition();

  function handleAnalyze() {
    setError("");
    startTransition(async () => {
      try {
        const analysis = await api.analyzeProfile({ target_role: targetRole });
        setResult(analysis);
      } catch (err) {
        setError(err instanceof Error ? err.message : "Unable to analyze profile");
      }
    });
  }

  return (
    <div className="grid gap-6 xl:grid-cols-[0.8fr_1.2fr]">
      <Card className="bg-gradient-to-br from-card via-card to-orange-500/10">
        <CardDescription>Map your next role</CardDescription>
        <CardTitle className="mt-1">Profile Gap Analyzer</CardTitle>
        <div className="mt-6 space-y-4">
          <label className="block text-sm font-medium text-foreground">Target role</label>
          <Input value={targetRole} onChange={(e) => setTargetRole(e.target.value)} placeholder="Ex: Product Marketing Manager" />
          <Button onClick={handleAnalyze} disabled={isPending || targetRole.length < 2}>
            {isPending ? <span className="flex items-center gap-2"><Spinner />Analyzing...</span> : <span className="flex items-center gap-2"><Radar className="h-4 w-4" />Analyze Gaps</span>}
          </Button>
          {error ? <p className="text-sm text-danger">{error}</p> : null}
        </div>
      </Card>

      <Card>
        <div className="flex items-center gap-3">
          <div className="rounded-2xl bg-teal-500/15 p-3 text-teal-700 dark:text-teal-200"><WandSparkles className="h-5 w-5" /></div>
          <div>
            <CardDescription>AI recommendations</CardDescription>
            <CardTitle>Role Alignment Report</CardTitle>
          </div>
        </div>
        <div className="mt-6 grid gap-6 lg:grid-cols-3">
          <div>
            <p className="text-sm font-medium text-foreground">Missing Skills</p>
            <div className="mt-3 space-y-2">
              {(result?.missing_skills || ["Run an analysis to see skill gaps."]).map((item) => (
                <div key={item} className="rounded-2xl bg-background/70 p-3 text-sm text-foreground/85">{item}</div>
              ))}
            </div>
          </div>
          <div>
            <p className="text-sm font-medium text-foreground">Recommendations</p>
            <div className="mt-3 space-y-2">
              {(result?.improvement_tips || []).map((item) => (
                <div key={item} className="rounded-2xl bg-orange-500/10 p-3 text-sm text-foreground/85">{item}</div>
              ))}
            </div>
          </div>
          <div>
            <p className="text-sm font-medium text-foreground">Content Ideas</p>
            <div className="mt-3 space-y-2">
              {(result?.content_strategy || []).map((item) => (
                <div key={item} className="rounded-2xl bg-teal-500/10 p-3 text-sm text-foreground/85">{item}</div>
              ))}
            </div>
          </div>
        </div>
      </Card>
    </div>
  );
}
