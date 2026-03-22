"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { BarChart3, BriefcaseBusiness, FileScan, LayoutDashboard, PenSquare, Sparkles, UserRoundSearch } from "lucide-react";

import { cn } from "@/lib/utils";

const navItems = [
  { href: "/dashboard", label: "Dashboard", icon: LayoutDashboard },
  { href: "/post-generator", label: "Post Generator", icon: PenSquare },
  { href: "/jobs", label: "Jobs", icon: BriefcaseBusiness },
  { href: "/resume", label: "Resume Analyzer", icon: FileScan },
  { href: "/analyze", label: "Profile Analyzer", icon: UserRoundSearch }
];

export function Sidebar() {
  const pathname = usePathname();

  return (
    <aside className="flex w-full flex-col rounded-[28px] border border-white/40 bg-slate-950 px-5 py-6 text-white shadow-panel lg:h-[calc(100vh-3rem)] lg:w-[280px] lg:sticky lg:top-6">
      <div className="mb-10 flex items-center gap-3">
        <div className="flex h-12 w-12 items-center justify-center rounded-2xl bg-gradient-to-br from-teal-400 via-cyan-300 to-orange-300 text-slate-950">
          <Sparkles className="h-6 w-6" />
        </div>
        <div>
          <p className="text-sm text-white/60">AI Branding OS</p>
          <h1 className="font-semibold tracking-wide">LinkBrand AI</h1>
        </div>
      </div>

      <nav className="space-y-2">
        {navItems.map((item) => {
          const Icon = item.icon;
          const active = pathname === item.href;
          return (
            <Link
              key={item.href}
              href={item.href}
              className={cn(
                "flex items-center gap-3 rounded-2xl px-4 py-3 text-sm transition",
                active ? "bg-white text-slate-950" : "text-white/72 hover:bg-white/10 hover:text-white"
              )}
            >
              <Icon className="h-4 w-4" />
              <span>{item.label}</span>
            </Link>
          );
        })}
      </nav>

      <div className="mt-auto rounded-3xl border border-white/10 bg-white/5 p-4">
        <div className="mb-3 flex items-center gap-2 text-sm font-medium">
          <BarChart3 className="h-4 w-4 text-teal-300" />
          Growth Pulse
        </div>
        <p className="text-sm text-white/70">Publishing consistently drives profile views, trust, and inbound opportunities.</p>
      </div>
    </aside>
  );
}
