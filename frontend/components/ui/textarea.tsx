import * as React from "react";

import { cn } from "@/lib/utils";

export const Textarea = React.forwardRef<HTMLTextAreaElement, React.TextareaHTMLAttributes<HTMLTextAreaElement>>(({ className, ...props }, ref) => (
  <textarea
    ref={ref}
    className={cn("min-h-[140px] w-full rounded-2xl border border-border bg-card/80 px-4 py-3 text-sm text-foreground outline-none transition placeholder:text-mutedForeground focus:border-primary/60 focus:ring-4 focus:ring-primary/10", className)}
    {...props}
  />
));
Textarea.displayName = "Textarea";
