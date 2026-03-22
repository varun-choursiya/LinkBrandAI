import { WandSparkles } from "lucide-react";

import { Card, CardDescription, CardTitle } from "@/components/ui/card";

const suggestions = [
  "Turn your last client win into a 5-slide breakdown with one hard metric per slide.",
  "Comment on 10 niche-relevant posts this week to increase profile discovery from ideal peers.",
  "Publish a founder-style opinion post on the future of AI-led personal branding.",
  "Refresh your headline with one clearer outcome statement and one niche signal."
];

export function SuggestionsPanel() {
  return (
    <Card className="h-full bg-gradient-to-br from-card via-card to-orange-500/10">
      <div className="flex items-center gap-3">
        <div className="rounded-2xl bg-orange-500/15 p-3 text-orange-600 dark:text-orange-300">
          <WandSparkles className="h-5 w-5" />
        </div>
        <div>
          <CardDescription>AI suggestions</CardDescription>
          <CardTitle>Recommended Next Moves</CardTitle>
        </div>
      </div>
      <div className="mt-6 space-y-3">
        {suggestions.map((item) => (
          <div key={item} className="rounded-2xl border border-orange-500/15 bg-background/60 p-4 text-sm text-foreground/85">
            {item}
          </div>
        ))}
      </div>
    </Card>
  );
}
