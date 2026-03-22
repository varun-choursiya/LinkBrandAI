"use client";

import { useState, useTransition } from "react";
import { FileUp, ScanText } from "lucide-react";

import { Button } from "@/components/ui/button";
import { Card, CardDescription, CardTitle } from "@/components/ui/card";
import { Progress } from "@/components/ui/progress";
import { Spinner } from "@/components/ui/spinner";
import { api } from "@/lib/api";
import type { ResumeAnalysis } from "@/lib/types";

export function ResumeAnalyzer() {
  const [file, setFile] = useState<File | null>(null);
  const [result, setResult] = useState<ResumeAnalysis | null>(null);
  const [error, setError] = useState("");
  const [isPending, startTransition] = useTransition();

  function handleAnalyze() {
    if (!file) return;
    setError("");
    startTransition(async () => {
      try {
        const analysis = await api.analyzeResume(file);
        setResult(analysis);
      } catch (err) {
        setError(err instanceof Error ? err.message : "Unable to analyze resume");
      }
    });
  }

  return (
    <div className="grid gap-6 xl:grid-cols-[0.9fr_1.1fr]">
      <Card className="bg-gradient-to-br from-card via-card to-cyan-500/10">
        <CardDescription>Secure upload</CardDescription>
        <CardTitle className="mt-1">Resume Analyzer</CardTitle>
        <label className="mt-6 flex min-h-[260px] cursor-pointer flex-col items-center justify-center rounded-3xl border border-dashed border-border bg-background/50 p-8 text-center transition hover:border-primary/50 hover:bg-primary/5">
          <FileUp className="mb-4 h-10 w-10 text-primary" />
          <p className="text-base font-medium text-foreground">Drag and drop your resume</p>
          <p className="mt-2 text-sm text-mutedForeground">Supports .txt, .md, and .pdf up to 5MB</p>
          <input type="file" className="hidden" accept=".txt,.md,.pdf" onChange={(e) => setFile(e.target.files?.[0] || null)} />
          {file ? <p className="mt-4 rounded-full bg-accent px-3 py-1 text-xs font-medium text-accentForeground">{file.name}</p> : null}
        </label>
        <Button className="mt-6 w-full sm:w-auto" onClick={handleAnalyze} disabled={!file || isPending}>
          {isPending ? <span className="flex items-center gap-2"><Spinner />Analyzing...</span> : <span className="flex items-center gap-2"><ScanText className="h-4 w-4" />Analyze Resume</span>}
        </Button>
        {error ? <p className="mt-4 text-sm text-danger">{error}</p> : null}
      </Card>

      <Card>
        <CardDescription>ATS readiness</CardDescription>
        <CardTitle className="mt-1">Resume Results</CardTitle>
        <div className="mt-6 space-y-6">
          <div>
            <div className="mb-3 flex items-center justify-between text-sm">
              <span className="text-mutedForeground">ATS Score</span>
              <span className="font-semibold text-foreground">{result?.ats_score ?? 0}%</span>
            </div>
            <Progress value={result?.ats_score ?? 0} />
          </div>
          <div>
            <p className="text-sm font-medium text-foreground">Keyword Improvements</p>
            <div className="mt-3 flex flex-wrap gap-2">
              {(result?.keyword_gaps || ["leadership", "analytics", "stakeholder management"]).map((item) => (
                <span key={item} className="rounded-full bg-orange-500/15 px-3 py-1 text-xs font-medium text-orange-700 dark:text-orange-200">{item}</span>
              ))}
            </div>
          </div>
          <div>
            <p className="text-sm font-medium text-foreground">Suggestions</p>
            <div className="mt-3 space-y-3">
              {(result?.suggestions || ["Upload a resume to unlock AI-backed ATS suggestions."]).map((item) => (
                <div key={item} className="rounded-2xl border border-border bg-background/70 p-4 text-sm text-foreground/85">{item}</div>
              ))}
            </div>
          </div>
          <div>
            <p className="text-sm font-medium text-foreground">Rewritten Bullet Ideas</p>
            <div className="mt-3 space-y-3">
              {(result?.rewritten_bullets || []).map((item) => (
                <div key={item} className="rounded-2xl bg-teal-500/10 p-4 text-sm text-foreground/85">{item}</div>
              ))}
            </div>
          </div>
        </div>
      </Card>
    </div>
  );
}
