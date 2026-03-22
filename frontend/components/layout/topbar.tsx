"use client";

import Image from "next/image";
import { MoonStar, Search, SunMedium } from "lucide-react";
import { useEffect, useState } from "react";

import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import type { UserProfile } from "@/lib/types";

export function Topbar({ user, onLogout }: { user: UserProfile | null; onLogout: () => void }) {
  const [theme, setTheme] = useState("light");

  useEffect(() => {
    const stored = window.localStorage.getItem("linkbrand_theme") || "light";
    setTheme(stored);
    document.documentElement.classList.toggle("dark", stored === "dark");
  }, []);

  function toggleTheme() {
    const nextTheme = theme === "light" ? "dark" : "light";
    setTheme(nextTheme);
    window.localStorage.setItem("linkbrand_theme", nextTheme);
    document.documentElement.classList.toggle("dark", nextTheme === "dark");
  }

  return (
    <header className="flex flex-col gap-4 rounded-[28px] border border-border/70 bg-card/75 p-4 backdrop-blur lg:flex-row lg:items-center lg:justify-between">
      <div className="relative w-full max-w-xl">
        <Search className="pointer-events-none absolute left-4 top-1/2 h-4 w-4 -translate-y-1/2 text-mutedForeground" />
        <Input className="pl-11" placeholder="Search insights, posts, jobs, skills..." />
      </div>
      <div className="flex items-center gap-3 self-end lg:self-auto">
        <Button variant="outline" size="icon" onClick={toggleTheme} aria-label="Toggle theme">
          {theme === "light" ? <MoonStar className="h-4 w-4" /> : <SunMedium className="h-4 w-4" />}
        </Button>
        {user ? (
          <div className="flex items-center gap-3 rounded-2xl border border-border bg-card/80 px-3 py-2">
            <Image src={user.avatar_url} alt={user.full_name} width={40} height={40} className="rounded-xl object-cover" />
            <div className="hidden sm:block">
              <p className="text-sm font-semibold text-foreground">{user.full_name}</p>
              <p className="text-xs text-mutedForeground">{user.primary_role || user.current_education || user.headline}</p>
            </div>
            <Button variant="ghost" size="sm" onClick={onLogout}>Logout</Button>
          </div>
        ) : null}
      </div>
    </header>
  );
}
