import { motion } from "framer-motion";
import { Badge, levelToTone } from "../ui/Badge";

export function ReadinessGauge({
  score,
  level,
}: {
  score: number;
  level: string;
}) {
  const clamped = Math.max(0, Math.min(100, score));
  const radius = 64;
  const circumference = 2 * Math.PI * radius;
  const arcLength = circumference * 0.75; // 270 degree gauge
  const strokeDashoffset = arcLength - (clamped / 100) * arcLength;

  return (
    <div className="flex flex-col items-center justify-center py-2">
      <div className="relative w-44 h-40 flex items-center justify-center">
        <svg className="w-44 h-44 -rotate-[225deg]" viewBox="0 0 160 160">
          <defs>
            <linearGradient id="readinessGrad" x1="0%" y1="0%" x2="100%" y2="0%">
              <stop offset="0%" stopColor="#2563EB" />
              <stop offset="100%" stopColor="#7C3AED" />
            </linearGradient>
          </defs>
          <circle
            cx="80"
            cy="80"
            r={radius}
            fill="none"
            stroke="#E2E8F0"
            strokeWidth="12"
            strokeDasharray={`${arcLength} ${circumference}`}
            strokeLinecap="round"
          />
          <motion.circle
            cx="80"
            cy="80"
            r={radius}
            fill="none"
            stroke="url(#readinessGrad)"
            strokeWidth="12"
            strokeDasharray={`${arcLength} ${circumference}`}
            initial={{ strokeDashoffset: arcLength }}
            animate={{ strokeDashoffset }}
            transition={{ duration: 0.9, ease: "easeOut" }}
            strokeLinecap="round"
          />
        </svg>
        <div className="absolute inset-0 flex flex-col items-center justify-center pt-2">
          <span className="text-3xl font-extrabold text-slate-900 font-mono-num tracking-tight">
            {clamped.toFixed(1)}
          </span>
          <span className="text-[11px] font-medium uppercase tracking-wider text-slate-400">
            out of 100
          </span>
        </div>
      </div>
      <div className="-mt-2">
        <Badge tone={levelToTone(level)} className="px-3 py-1 text-xs font-semibold">
          {level}
        </Badge>
      </div>
    </div>
  );
}
