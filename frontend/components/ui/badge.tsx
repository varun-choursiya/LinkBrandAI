import type { ReactNode } from "react";

import { cn } from "@/lib/utils";

export function Badge({ className, children }: { className?: string; children: ReactNode }) {
  return <span className={cn("inline-flex items-center rounded-full bg-accent px-3 py-1 text-xs font-medium text-accentForeground", className)}>{children}</span>;
}
