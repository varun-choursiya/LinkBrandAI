"use client";

import Link from "next/link";
import { useState, useTransition } from "react";
import { ArrowRight, Sparkles } from "lucide-react";

import { Button } from "@/components/ui/button";
import { Card } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Spinner } from "@/components/ui/spinner";
import { api } from "@/lib/api";
import { useAuth } from "@/hooks/use-auth";

export default function LoginPage() {
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [isPending, startTransition] = useTransition();
  const { completeAuth } = useAuth();

  function handleSubmit() {
    setError("");
    startTransition(async () => {
      try {
        const response = await api.login({ email, password });
        completeAuth(response);
      } catch (err) {
        setError(err instanceof Error ? err.message : "Login failed");
      }
    });
  }

  return (
    <div className="min-h-screen bg-hero px-4 py-8">
      <div className="mx-auto grid min-h-[calc(100vh-4rem)] max-w-6xl gap-6 lg:grid-cols-[1.1fr_0.9fr]">
        <div className="flex flex-col justify-between rounded-[32px] bg-slate-950 p-8 text-white shadow-panel lg:p-12">
          <div className="inline-flex w-fit items-center gap-2 rounded-full bg-white/10 px-4 py-2 text-sm text-white/80"><Sparkles className="h-4 w-4 text-teal-300" />AI-powered LinkedIn growth engine</div>
          <div className="space-y-6">
            <h1 className="max-w-xl text-4xl font-semibold leading-tight lg:text-6xl">Build a personal brand that compounds across every post, profile update, and opportunity.</h1>
            <p className="max-w-lg text-base text-white/72 lg:text-lg">LinkBrand AI gives every user their own dashboard, AI writer, resume scanner, job match layer, and profile optimization workspace.</p>
          </div>
          <div className="grid gap-4 sm:grid-cols-3">
            {['AI posts','ATS resume','Role gap analysis'].map((item) => <div key={item} className="rounded-3xl border border-white/10 bg-white/5 p-4 text-sm">{item}</div>)}
          </div>
        </div>

        <Card className="flex items-center justify-center p-8 lg:p-12">
          <div className="w-full max-w-md space-y-6">
            <div>
              <p className="text-sm uppercase tracking-[0.24em] text-mutedForeground">Welcome back</p>
              <h2 className="mt-2 text-3xl font-semibold text-foreground">Sign in to LinkBrand AI</h2>
            </div>
            <div className="space-y-4">
              <Input type="email" placeholder="Email" value={email} onChange={(e) => setEmail(e.target.value)} />
              <Input type="password" placeholder="Password" value={password} onChange={(e) => setPassword(e.target.value)} />
              {error ? <p className="text-sm text-danger">{error}</p> : null}
              <Button className="w-full" onClick={handleSubmit} disabled={isPending || !email || !password}>
                {isPending ? <span className="flex items-center gap-2"><Spinner />Signing in...</span> : <span className="flex items-center gap-2">Sign In <ArrowRight className="h-4 w-4" /></span>}
              </Button>
            </div>
            <p className="text-sm text-mutedForeground">No account yet? <Link className="font-semibold text-primary" href="/signup">Create one</Link></p>
          </div>
        </Card>
      </div>
    </div>
  );
}
