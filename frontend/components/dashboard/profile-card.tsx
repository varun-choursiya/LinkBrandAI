import Image from "next/image";
import { GraduationCap, Link2, MapPin, Sparkles } from "lucide-react";

import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card } from "@/components/ui/card";
import type { UserProfile } from "@/lib/types";

export function ProfileCard({ user, onConnectLinkedIn, linking }: { user: UserProfile; onConnectLinkedIn: () => void; linking: boolean }) {
  const profileTitle = user.primary_role || user.current_education || user.headline;

  return (
    <Card className="relative overflow-hidden bg-slate-950 text-white">
      <div className="absolute inset-0 bg-[radial-gradient(circle_at_top_right,rgba(45,212,191,0.25),transparent_30%),radial-gradient(circle_at_bottom_left,rgba(251,146,60,0.2),transparent_30%)]" />
      <div className="relative flex flex-col gap-6 sm:flex-row sm:items-center sm:justify-between">
        <div className="flex flex-col gap-6 sm:flex-row sm:items-center">
          <Image src={user.avatar_url} alt={user.full_name} width={84} height={84} className="rounded-3xl object-cover" />
          <div className="space-y-3">
            <div>
              <h2 className="text-2xl font-semibold">{user.full_name}</h2>
              <p className="text-white/70">{profileTitle}</p>
            </div>
            <div className="flex flex-wrap gap-2">
              <Badge className="bg-white/10 text-white"><MapPin className="mr-1 h-3 w-3" />{user.location}</Badge>
              {user.current_education ? <Badge className="bg-white/10 text-white"><GraduationCap className="mr-1 h-3 w-3" />{user.current_education}</Badge> : null}
              <Badge className="bg-teal-400/15 text-teal-100"><Sparkles className="mr-1 h-3 w-3" />Top personal brand momentum</Badge>
              {user.linkedin_connected ? <Badge className="bg-cyan-400/15 text-cyan-100"><Link2 className="mr-1 h-3 w-3" />LinkedIn Connected</Badge> : null}
              {user.linkedin_profile_document_uploaded ? <Badge className="bg-emerald-400/15 text-emerald-100">Profile PDF Imported</Badge> : null}
            </div>
          </div>
        </div>
        <div className="flex flex-col items-start gap-3 sm:items-end">
          {user.linkedin_url ? (
            <a href={user.linkedin_url} target="_blank" rel="noreferrer" className="text-sm text-cyan-200 underline-offset-4 hover:underline">
              View LinkedIn Profile
            </a>
          ) : null}
          <Button variant={user.linkedin_connected ? "outline" : "default"} onClick={onConnectLinkedIn} disabled={linking}>
            {user.linkedin_connected ? "Reconnect LinkedIn" : linking ? "Redirecting..." : "Connect LinkedIn"}
          </Button>
        </div>
      </div>
    </Card>
  );
}
