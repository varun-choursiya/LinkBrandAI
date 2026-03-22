"use client";

import { useState, useTransition } from "react";
import { Copy, Linkedin, Sparkles } from "lucide-react";

import { Button } from "@/components/ui/button";
import { Card, CardDescription, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Select } from "@/components/ui/select";
import { Spinner } from "@/components/ui/spinner";
import { Textarea } from "@/components/ui/textarea";
import { api } from "@/lib/api";
import type { GeneratedPost } from "@/lib/types";

export function PostGeneratorForm() {
  const [topic, setTopic] = useState("");
  const [tone, setTone] = useState("professional");
  const [result, setResult] = useState<GeneratedPost | null>(null);
  const [error, setError] = useState("");
  const [copied, setCopied] = useState(false);
  const [publishMessage, setPublishMessage] = useState("");
  const [isPending, startTransition] = useTransition();
  const [isPublishing, startPublishing] = useTransition();

  function handleGenerate() {
    setError("");
    setPublishMessage("");
    startTransition(async () => {
      try {
        const generated = await api.generatePost({ topic, tone });
        setResult(generated);
      } catch (err) {
        setError(err instanceof Error ? err.message : "Could not generate post");
      }
    });
  }

  async function handleCopy() {
    if (!result) return;
    await navigator.clipboard.writeText(result.full_post);
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  }

  function handlePublishToLinkedIn() {
    if (!result?.full_post?.trim()) return;
    setPublishMessage("");
    setError("");
    startPublishing(async () => {
      try {
        const response = await api.publishPostToLinkedin({ content: result.full_post.trim() });
        setPublishMessage(response.message);
      } catch (err) {
        setError(err instanceof Error ? err.message : "Could not publish post to LinkedIn");
      }
    });
  }

  return (
    <div className="grid gap-6 xl:grid-cols-[1.1fr_0.9fr]">
      <Card className="bg-gradient-to-br from-card via-card to-teal-500/10">
        <CardDescription>Prompt your AI writer</CardDescription>
        <CardTitle className="mt-1">LinkedIn Post Generator</CardTitle>
        <div className="mt-6 space-y-4">
          <div>
            <label className="mb-2 block text-sm font-medium text-foreground">Topic</label>
            <Input value={topic} onChange={(e) => setTopic(e.target.value)} placeholder="Ex: Lessons from building an AI content workflow" />
          </div>
          <div>
            <label className="mb-2 block text-sm font-medium text-foreground">Tone</label>
            <Select value={tone} onChange={(e) => setTone(e.target.value)}>
              <option value="professional">Professional</option>
              <option value="storytelling">Storytelling</option>
              <option value="viral">Viral</option>
            </Select>
          </div>
          <Button onClick={handleGenerate} disabled={isPending || topic.trim().length < 4} className="w-full sm:w-auto">
            {isPending ? <span className="flex items-center gap-2"><Spinner /> Generating...</span> : <span className="flex items-center gap-2"><Sparkles className="h-4 w-4" />Generate Post</span>}
          </Button>
          {error ? <p className="text-sm text-danger">{error}</p> : null}
        </div>
      </Card>

      <Card className="transition-all duration-300">
        <div className="flex items-start justify-between gap-4">
          <div>
            <CardDescription>Editable output</CardDescription>
            <CardTitle className="mt-1">Your AI Draft</CardTitle>
          </div>
          <Button variant="outline" size="sm" onClick={handleCopy} disabled={!result}>
            <Copy className="mr-2 h-4 w-4" />
            {copied ? "Copied" : "Copy"}
          </Button>
        </div>
        <div className="mt-6 space-y-4">
          <Textarea value={result?.full_post || "Your generated post will appear here with a strong hook, body, CTA, and hashtag block."} onChange={(e) => result && setResult({ ...result, full_post: e.target.value })} />
          <div className="flex flex-wrap gap-3">
            <Button onClick={handlePublishToLinkedIn} disabled={!result?.full_post?.trim() || isPublishing}>
              {isPublishing ? <span className="flex items-center gap-2"><Spinner />Publishing...</span> : <span className="flex items-center gap-2"><Linkedin className="h-4 w-4" />Post to LinkedIn</span>}
            </Button>
            {publishMessage ? <span className="rounded-full bg-teal-500/15 px-3 py-2 text-xs font-medium text-teal-700 dark:text-teal-200">{publishMessage}</span> : null}
          </div>
          <div>
            <p className="mb-2 text-sm font-medium text-foreground">Hashtags</p>
            <div className="flex flex-wrap gap-2">
              {(result?.hashtags || ["#LinkedIn", "#BrandStrategy", "#CreatorEconomy"]).map((tag) => (
                <span key={tag} className="rounded-full bg-accent px-3 py-1 text-xs font-medium text-accentForeground">{tag}</span>
              ))}
            </div>
          </div>
        </div>
      </Card>
    </div>
  );
}
