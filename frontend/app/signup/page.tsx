"use client";

import Link from "next/link";
import { useState, useTransition } from "react";

import { Button } from "@/components/ui/button";
import { Card } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Spinner } from "@/components/ui/spinner";
import { api } from "@/lib/api";
import { useAuth } from "@/hooks/use-auth";

export default function SignupPage() {
  const [form, setForm] = useState({ full_name: "", email: "", password: "", headline: "" });
  const [error, setError] = useState("");
  const [isPending, startTransition] = useTransition();
  const { completeAuth } = useAuth();

  function updateField(key: keyof typeof form, value: string) {
    setForm((prev) => ({ ...prev, [key]: value }));
  }

  function handleSubmit() {
    setError("");
    startTransition(async () => {
      try {
        const response = await api.signup(form);
        completeAuth(response);
      } catch (err) {
        setError(err instanceof Error ? err.message : "Signup failed");
      }
    });
  }

  return (
    <div className="flex min-h-screen items-center justify-center bg-hero px-4 py-10">
      <Card className="grid w-full max-w-5xl overflow-hidden lg:grid-cols-[0.95fr_1.05fr] lg:p-0">
        <div className="bg-slate-950 p-10 text-white">
          <p className="text-sm uppercase tracking-[0.24em] text-white/60">Multi-user SaaS</p>
          <h1 className="mt-4 text-4xl font-semibold leading-tight">Create your workspace and start building authority on LinkedIn.</h1>
          <p className="mt-4 text-white/70">Each account gets isolated auth, personalized analytics, AI generation history, resume uploads, and tailored recommendations.</p>
        </div>
        <div className="p-8 lg:p-10">
          <div className="mx-auto max-w-md space-y-5">
            <div>
              <h2 className="text-3xl font-semibold text-foreground">Create account</h2>
              <p className="mt-2 text-sm text-mutedForeground">Launch your personal branding OS in minutes.</p>
            </div>
            <Input placeholder="Full name" value={form.full_name} onChange={(e) => updateField("full_name", e.target.value)} />
            <Input type="email" placeholder="Email" value={form.email} onChange={(e) => updateField("email", e.target.value)} />
            <Input placeholder="Headline" value={form.headline} onChange={(e) => updateField("headline", e.target.value)} />
            <Input type="password" placeholder="Password" value={form.password} onChange={(e) => updateField("password", e.target.value)} />
            {error ? <p className="text-sm text-danger">{error}</p> : null}
            <Button className="w-full" onClick={handleSubmit} disabled={isPending || !form.full_name || !form.email || !form.password}>
              {isPending ? <span className="flex items-center gap-2"><Spinner />Creating account...</span> : "Create Workspace"}
            </Button>
            <p className="text-sm text-mutedForeground">Already have an account? <Link className="font-semibold text-primary" href="/login">Sign in</Link></p>
          </div>
        </div>
      </Card>
    </div>
  );
}
