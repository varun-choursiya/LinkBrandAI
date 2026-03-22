"use client";

import { useState, useTransition } from "react";
import { FileJson, UploadCloud } from "lucide-react";

import { Button } from "@/components/ui/button";
import { Card, CardDescription, CardTitle } from "@/components/ui/card";
import { Spinner } from "@/components/ui/spinner";
import { api } from "@/lib/api";
import type { LinkedInJsonImportResponse } from "@/lib/types";

export function LinkedInJsonUploader({
  connected,
  uploaded,
  onImported,
}: {
  connected: boolean;
  uploaded: boolean;
  onImported: () => void;
}) {
  const [file, setFile] = useState<File | null>(null);
  const [message, setMessage] = useState("");
  const [headlines, setHeadlines] = useState<string[]>([]);
  const [isPending, startTransition] = useTransition();

  function handleUpload() {
    if (!file) return;
    setMessage("");
    startTransition(async () => {
      try {
        const result: LinkedInJsonImportResponse = await api.importLinkedinJson(file);
        setMessage(result.message);
        setHeadlines(result.headlines);
        onImported();
      } catch (error) {
        setMessage(error instanceof Error ? error.message : "Could not import LinkedIn JSON.");
      }
    });
  }

  return (
    <Card className="bg-gradient-to-br from-white to-cyan-50">
      <CardDescription>Step 2 of 2</CardDescription>
      <CardTitle className="mt-1">Upload LinkedIn JSON Export</CardTitle>
      <p className="mt-3 text-sm text-mutedForeground">
        {connected
          ? "After connecting LinkedIn, upload your exported JSON file so we can extract real profile details, posts, headlines, and network values."
          : "Connect LinkedIn first, then upload the LinkedIn JSON export file to import real data."}
      </p>
      <label className="mt-6 flex min-h-[180px] cursor-pointer flex-col items-center justify-center rounded-3xl border border-dashed border-border bg-white/70 p-6 text-center transition hover:border-primary/50 hover:bg-primary/5">
        <FileJson className="mb-4 h-10 w-10 text-primary" />
        <p className="text-base font-medium text-foreground">Select your LinkedIn JSON file</p>
        <p className="mt-2 text-sm text-mutedForeground">Upload a `.json` export from LinkedIn</p>
        <input type="file" className="hidden" accept=".json,application/json" onChange={(e) => setFile(e.target.files?.[0] || null)} disabled={!connected} />
        {file ? <p className="mt-4 rounded-full bg-accent px-3 py-1 text-xs font-medium text-accentForeground">{file.name}</p> : null}
      </label>
      <div className="mt-6 flex flex-wrap items-center gap-3">
        <Button onClick={handleUpload} disabled={!connected || !file || isPending}>
          {isPending ? <span className="flex items-center gap-2"><Spinner />Importing...</span> : <span className="flex items-center gap-2"><UploadCloud className="h-4 w-4" />Import JSON</span>}
        </Button>
        {uploaded ? <span className="rounded-full bg-teal-100 px-3 py-1 text-xs font-medium text-teal-700">JSON imported</span> : null}
      </div>
      {message ? <p className="mt-4 text-sm text-foreground">{message}</p> : null}
      {headlines.length > 0 ? (
        <div className="mt-5 space-y-2">
          <p className="text-sm font-medium text-foreground">Extracted post headlines</p>
          {headlines.map((headline) => (
            <div key={headline} className="rounded-2xl bg-white/90 p-3 text-sm text-slate-700">{headline}</div>
          ))}
        </div>
      ) : null}
    </Card>
  );
}
