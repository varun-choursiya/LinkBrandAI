"use client";

import { useMemo, useState, useTransition } from "react";
import { CheckCircle2, FileText, UploadCloud } from "lucide-react";

import { Button } from "@/components/ui/button";
import { Card, CardDescription, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Spinner } from "@/components/ui/spinner";
import { Textarea } from "@/components/ui/textarea";
import { api } from "@/lib/api";
import type { LinkedInProfileDraft, LinkedInProfileImportResponse } from "@/lib/types";

export function LinkedInProfileUploader({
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
  const [draft, setDraft] = useState<LinkedInProfileDraft | null>(null);
  const [primaryRole, setPrimaryRole] = useState("");
  const [currentEducation, setCurrentEducation] = useState("");
  const [about, setAbout] = useState("");
  const [skillsText, setSkillsText] = useState("");
  const [isPending, startTransition] = useTransition();
  const [isSaving, startSaving] = useTransition();

  const parsedSkills = useMemo(
    () => skillsText.split(/\n|,/).map((item) => item.trim()).filter(Boolean),
    [skillsText]
  );

  function handleUpload() {
    if (!file) return;
    setMessage("");
    startTransition(async () => {
      try {
        const result = await api.importLinkedinProfileDocument(file);
        setDraft(result);
        setPrimaryRole(result.primary_role || "");
        setCurrentEducation(result.current_education || "");
        setAbout(result.about || "");
        setSkillsText((result.skills || []).join(", "));
        setMessage("Preview ready. Review the extracted fields and save them.");
      } catch (error) {
        setMessage(error instanceof Error ? error.message : "Could not import LinkedIn profile PDF.");
      }
    });
  }

  function handleSave() {
    if (!draft) return;
    setMessage("");
    startSaving(async () => {
      try {
        const result: LinkedInProfileImportResponse = await api.saveLinkedinProfileImport({
          draft_id: draft.draft_id,
          primary_role: primaryRole,
          current_education: currentEducation,
          about,
          skills: parsedSkills,
        });
        setDraft(null);
        setFile(null);
        setMessage(result.message);
        onImported();
      } catch (error) {
        setMessage(error instanceof Error ? error.message : "Could not save imported profile.");
      }
    });
  }

  return (
    <Card className="bg-gradient-to-br from-card via-card to-accent/30">
      <CardDescription>Step 2 of 2</CardDescription>
      <CardTitle className="mt-1">Upload LinkedIn Profile PDF</CardTitle>
      <p className="mt-3 text-sm text-mutedForeground">
        {connected
          ? "Connect ho gaya. Ab apna LinkedIn profile PDF upload karo, extracted data review karo, aur phir save karo."
          : "Pehle LinkedIn connect karo, phir LinkedIn profile PDF upload karo."}
      </p>
      <label className="mt-6 flex min-h-[180px] cursor-pointer flex-col items-center justify-center rounded-3xl border border-dashed border-border bg-background/50 p-6 text-center transition hover:border-primary/50 hover:bg-primary/5">
        <FileText className="mb-4 h-10 w-10 text-primary" />
        <p className="text-base font-medium text-foreground">Select LinkedIn profile PDF</p>
        <p className="mt-2 text-sm text-mutedForeground">Supports `.pdf` only</p>
        <input type="file" className="hidden" accept=".pdf,application/pdf" onChange={(e) => setFile(e.target.files?.[0] || null)} disabled={!connected} />
        {file ? <p className="mt-4 rounded-full bg-accent px-3 py-1 text-xs font-medium text-accentForeground">{file.name}</p> : null}
      </label>
      <div className="mt-6 flex flex-wrap items-center gap-3">
        <Button onClick={handleUpload} disabled={!connected || !file || isPending}>
          {isPending ? <span className="flex items-center gap-2"><Spinner />Generating preview...</span> : <span className="flex items-center gap-2"><UploadCloud className="h-4 w-4" />Preview Import</span>}
        </Button>
        {uploaded ? <span className="rounded-full bg-teal-500/15 px-3 py-1 text-xs font-medium text-teal-700 dark:text-teal-200">Profile PDF imported</span> : null}
      </div>

      {draft ? (
        <div className="mt-8 rounded-3xl border border-border bg-background/50 p-5">
          <div className="flex items-center gap-2 text-sm font-medium text-foreground">
            <CheckCircle2 className="h-4 w-4 text-teal-500" />
            Review Imported Fields
          </div>
          <div className="mt-5 grid gap-4 lg:grid-cols-2">
            <div>
              <label className="mb-2 block text-sm font-medium text-foreground">Primary Role</label>
              <Input value={primaryRole} onChange={(e) => setPrimaryRole(e.target.value)} placeholder="Ex: Data Science & Analytics Enthusiast" />
            </div>
            <div>
              <label className="mb-2 block text-sm font-medium text-foreground">College / Institution</label>
              <Input value={currentEducation} onChange={(e) => setCurrentEducation(e.target.value)} placeholder="Ex: Sushila Devi Bansal College of Engineering" />
            </div>
          </div>
          <div className="mt-4">
            <label className="mb-2 block text-sm font-medium text-foreground">About Section</label>
            <Textarea value={about} onChange={(e) => setAbout(e.target.value)} placeholder="Imported about section will appear here" className="min-h-[180px]" />
          </div>
          <div className="mt-4">
            <label className="mb-2 block text-sm font-medium text-foreground">Skills</label>
            <Textarea value={skillsText} onChange={(e) => setSkillsText(e.target.value)} placeholder="Add skills separated by commas or new lines" className="min-h-[120px]" />
          </div>
          <div className="mt-5 flex flex-wrap items-center gap-3">
            <Button onClick={handleSave} disabled={isSaving}>
              {isSaving ? <span className="flex items-center gap-2"><Spinner />Saving...</span> : "Save Imported Profile"}
            </Button>
            <Button variant="outline" onClick={() => setDraft(null)} disabled={isSaving}>Discard Preview</Button>
          </div>
        </div>
      ) : null}

      {message ? <p className="mt-4 text-sm text-foreground">{message}</p> : null}
    </Card>
  );
}
