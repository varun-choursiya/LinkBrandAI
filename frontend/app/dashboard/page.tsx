"use client";

import { Suspense, useEffect, useState, useTransition } from "react";
import { useSearchParams } from "next/navigation";

import { LinkedInProfileUploader } from "@/components/dashboard/linkedin-profile-uploader";
import { ProfileCard } from "@/components/dashboard/profile-card";
import { StatsCard } from "@/components/dashboard/stats-card";
import { SuggestionsPanel } from "@/components/dashboard/suggestions-panel";
import { AppShell } from "@/components/layout/app-shell";
import { api } from "@/lib/api";
import type { UserProfile } from "@/lib/types";
import { formatNumber } from "@/lib/utils";

function DashboardContent() {
  const [user, setUser] = useState<UserProfile | null>(null);
  const [message, setMessage] = useState("");
  const [linking, startLinking] = useTransition();
  const searchParams = useSearchParams();

  const refreshProfile = () => api.profile().then(setUser).catch(() => undefined);

  useEffect(() => {
    refreshProfile();
  }, []);

  useEffect(() => {
    const linkedinStatus = searchParams.get("linkedin");
    if (linkedinStatus === "connected") {
      setMessage("LinkedIn connected successfully. Ab sirf LinkedIn profile PDF upload karke role, about, aur skills import karo.");
      refreshProfile();
    }
    if (linkedinStatus === "error") {
      setMessage("LinkedIn connection was canceled or failed. You can try again.");
    }
  }, [searchParams]);

  function connectLinkedIn() {
    startLinking(async () => {
      try {
        const response = await api.linkedinConnectUrl();
        window.location.href = response.authorization_url;
      } catch {
        setMessage("LinkedIn OAuth is not configured yet. Add the LinkedIn app credentials to the backend env.");
      }
    });
  }

  const linkedinSkills = user?.linkedin_skills ?? [];
  const linkedinAbout = user?.linkedin_about ?? "";
  const primaryRole = user?.primary_role ?? "";

  return (
    <AppShell>
      {user ? (
        <div className="space-y-6">
          {message ? <div className="rounded-2xl border border-border bg-card/80 px-4 py-3 text-sm text-foreground">{message}</div> : null}
          <ProfileCard user={user} onConnectLinkedIn={connectLinkedIn} linking={linking} />
          <LinkedInProfileUploader connected={user.linkedin_connected} uploaded={user.linkedin_profile_document_uploaded} onImported={refreshProfile} />
          <div className="grid gap-4 md:grid-cols-3">
            <StatsCard label="Connections" value={formatNumber(user.connections)} delta="Live profile estimate" />
            <StatsCard label="Imported Skills" value={formatNumber(linkedinSkills.length)} delta="From LinkedIn profile PDF" />
            <StatsCard label="Activity Score" value={`${user.activity_score}/100`} delta="Profile quality signal" />
          </div>
          <SuggestionsPanel />
          {primaryRole || linkedinAbout || linkedinSkills.length > 0 ? (
            <div className="grid gap-6 xl:grid-cols-[0.8fr_1.2fr_1fr]">
              <div className="rounded-3xl border border-border bg-card/85 p-6 shadow-panel">
                <h3 className="text-lg font-semibold text-foreground">Primary Role</h3>
                <p className="mt-4 text-sm leading-7 text-mutedForeground">{primaryRole || "Upload a LinkedIn profile PDF to extract your core role."}</p>
              </div>
              <div className="rounded-3xl border border-border bg-card/85 p-6 shadow-panel">
                <h3 className="text-lg font-semibold text-foreground">Imported About Section</h3>
                <p className="mt-4 text-sm leading-7 text-mutedForeground">{linkedinAbout || "Upload a LinkedIn profile PDF to extract the About section."}</p>
              </div>
              <div className="rounded-3xl border border-border bg-card/85 p-6 shadow-panel">
                <h3 className="text-lg font-semibold text-foreground">Imported Skills</h3>
                <div className="mt-4 flex flex-wrap gap-2">
                  {linkedinSkills.length > 0 ? linkedinSkills.map((skill) => (
                    <span key={skill} className="rounded-full bg-accent px-3 py-1 text-xs font-medium text-accentForeground">{skill}</span>
                  )) : <p className="text-sm text-mutedForeground">Upload a LinkedIn profile PDF to extract skills.</p>}
                </div>
              </div>
            </div>
          ) : null}
        </div>
      ) : null}
    </AppShell>
  );
}

export default function DashboardPage() {
  return (
    <Suspense fallback={<AppShell><div className="rounded-2xl border border-border bg-card/80 px-4 py-3 text-sm text-foreground">Loading dashboard...</div></AppShell>}>
      <DashboardContent />
    </Suspense>
  );
}
