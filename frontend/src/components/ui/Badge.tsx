import React from "react";

type BadgeTone = "blue" | "violet" | "emerald" | "amber" | "rose" | "slate";

const TONE_CLASSES: Record<BadgeTone, string> = {
  blue: "bg-blue-50 text-blue-700 border-blue-200/70",
  violet: "bg-violet-50 text-violet-700 border-violet-200/70",
  emerald: "bg-emerald-50 text-emerald-700 border-emerald-200/70",
  amber: "bg-amber-50 text-amber-700 border-amber-200/70",
  rose: "bg-rose-50 text-rose-700 border-rose-200/70",
  slate: "bg-slate-100 text-slate-700 border-slate-200",
};

export function Badge({
  children,
  tone = "slate",
  className = "",
}: {
  children: React.ReactNode;
  tone?: BadgeTone;
  className?: string;
}) {
  return (
    <span
      className={`inline-flex items-center gap-1 px-2.5 py-0.5 rounded-full text-xs font-medium border ${TONE_CLASSES[tone]} ${className}`}
    >
      {children}
    </span>
  );
}

export function priorityToTone(priority: string): BadgeTone {
  const lower = priority.toLowerCase();
  if (lower.includes("high")) return "rose";
  if (lower.includes("medium")) return "amber";
  return "emerald";
}

export function levelToTone(level: string): BadgeTone {
  switch (level) {
    case "Highly Prepared":
      return "emerald";
    case "Career Ready":
      return "blue";
    case "Intermediate":
      return "violet";
    case "Developing":
      return "amber";
    default:
      return "rose";
  }
}
