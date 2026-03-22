"use client";

import { useEffect, useState, useTransition } from "react";
import { ArrowUpRight, BriefcaseBusiness, LayoutGrid, List, MapPin } from "lucide-react";

import { Button } from "@/components/ui/button";
import { Card, CardDescription, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Select } from "@/components/ui/select";
import { Spinner } from "@/components/ui/spinner";
import { api } from "@/lib/api";
import type { Job } from "@/lib/types";

export function JobsBoard() {
  const [jobs, setJobs] = useState<Job[]>([]);
  const [location, setLocation] = useState("Remote");
  const [relevance, setRelevance] = useState("high");
  const [workMode, setWorkMode] = useState("all");
  const [postedDate, setPostedDate] = useState("all");
  const [view, setView] = useState<"grid" | "list">("grid");
  const [error, setError] = useState("");
  const [isPending, startTransition] = useTransition();

  useEffect(() => {
    loadJobs();
  }, []);

  function loadJobs() {
    setError("");
    startTransition(async () => {
      try {
        const data = await api.jobs({ location, relevance, work_mode: workMode, posted_date: postedDate });
        setJobs(data);
      } catch (err) {
        setError(err instanceof Error ? err.message : "Unable to fetch jobs");
      }
    });
  }

  return (
    <div className="space-y-6">
      <Card>
        <div className="flex flex-col gap-4 xl:flex-row xl:items-end xl:justify-between">
          <div>
            <CardDescription>RapidAPI-powered opportunities</CardDescription>
            <CardTitle className="mt-1">Job Recommendations</CardTitle>
          </div>
          <div className="grid gap-3 md:grid-cols-2 xl:grid-cols-5 xl:items-center">
            <Input value={location} onChange={(e) => setLocation(e.target.value)} placeholder="Location" />
            <Select value={workMode} onChange={(e) => setWorkMode(e.target.value)}>
              <option value="all">All work types</option>
              <option value="remote">Remote</option>
              <option value="hybrid">Hybrid</option>
              <option value="onsite">Onsite</option>
            </Select>
            <Select value={relevance} onChange={(e) => setRelevance(e.target.value)}>
              <option value="high">High relevance</option>
              <option value="medium">Medium relevance</option>
              <option value="all">All relevance</option>
            </Select>
            <Select value={postedDate} onChange={(e) => setPostedDate(e.target.value)}>
              <option value="all">Any time</option>
              <option value="today">Posted today</option>
              <option value="3days">Last 3 days</option>
              <option value="week">Last week</option>
              <option value="month">Last month</option>
            </Select>
            <div className="flex gap-2">
              <Button variant={view === "grid" ? "default" : "outline"} size="icon" onClick={() => setView("grid")}><LayoutGrid className="h-4 w-4" /></Button>
              <Button variant={view === "list" ? "default" : "outline"} size="icon" onClick={() => setView("list")}><List className="h-4 w-4" /></Button>
              <Button onClick={loadJobs}>Refresh</Button>
            </div>
          </div>
        </div>
      </Card>

      {isPending ? <div className="flex justify-center py-10"><Spinner /></div> : null}
      {error ? <p className="text-sm text-danger">{error}</p> : null}

      <div className={view === "grid" ? "grid gap-4 lg:grid-cols-2" : "space-y-4"}>
        {jobs.map((job) => (
          <Card key={`${job.company}-${job.title}`} className="bg-gradient-to-br from-card via-card to-muted/40">
            <div className="flex items-start justify-between gap-4">
              <div>
                <CardTitle>{job.title}</CardTitle>
                <CardDescription className="mt-2 flex items-center gap-2"><BriefcaseBusiness className="h-4 w-4" />{job.company}</CardDescription>
                <CardDescription className="mt-2 flex items-center gap-2"><MapPin className="h-4 w-4" />{job.location}</CardDescription>
              </div>
              <div className="rounded-2xl bg-teal-500/10 px-3 py-2 text-right">
                <p className="text-xs uppercase tracking-[0.18em] text-mutedForeground">Match</p>
                <p className="text-xl font-semibold text-teal-700 dark:text-teal-200">{job.match_percent}%</p>
              </div>
            </div>
            <p className="mt-4 text-sm text-mutedForeground">{job.description}</p>
            <div className="mt-5 flex items-center justify-between gap-4">
              <div>
                <p className="text-sm font-medium text-foreground">Missing skills</p>
                <div className="mt-2 flex flex-wrap gap-2">
                  {job.missing_skills.length > 0 ? job.missing_skills.map((skill) => (
                    <span key={skill} className="rounded-full bg-orange-500/15 px-3 py-1 text-xs font-medium text-orange-700 dark:text-orange-200">{skill}</span>
                  )) : <span className="text-sm text-mutedForeground">No major gaps detected</span>}
                </div>
              </div>
              {job.apply_url ? (
                <Button asChild>
                  <a href={job.apply_url} target="_blank" rel="noreferrer">
                    Apply Now <ArrowUpRight className="ml-2 h-4 w-4" />
                  </a>
                </Button>
              ) : null}
            </div>
          </Card>
        ))}
      </div>
    </div>
  );
}
