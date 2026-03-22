"use client";

import { Area, AreaChart, CartesianGrid, ResponsiveContainer, Tooltip, XAxis } from "recharts";

import { Card, CardDescription, CardTitle } from "@/components/ui/card";

const data = [
  { day: "Mon", score: 42 },
  { day: "Tue", score: 56 },
  { day: "Wed", score: 61 },
  { day: "Thu", score: 58 },
  { day: "Fri", score: 72 },
  { day: "Sat", score: 79 },
  { day: "Sun", score: 84 }
];

export function ActivityChart() {
  return (
    <Card className="h-full">
      <CardDescription>Audience activity</CardDescription>
      <CardTitle className="mt-1">Weekly Growth Signal</CardTitle>
      <div className="mt-6 h-[280px] w-full">
        <ResponsiveContainer width="100%" height="100%">
          <AreaChart data={data}>
            <defs>
              <linearGradient id="scoreGradient" x1="0" y1="0" x2="0" y2="1">
                <stop offset="5%" stopColor="#14b8a6" stopOpacity={0.4} />
                <stop offset="95%" stopColor="#14b8a6" stopOpacity={0} />
              </linearGradient>
            </defs>
            <CartesianGrid strokeDasharray="3 3" stroke="#dbe4ea" vertical={false} />
            <XAxis dataKey="day" stroke="#708090" tickLine={false} axisLine={false} />
            <Tooltip />
            <Area type="monotone" dataKey="score" stroke="#0f766e" fill="url(#scoreGradient)" strokeWidth={3} />
          </AreaChart>
        </ResponsiveContainer>
      </div>
    </Card>
  );
}
