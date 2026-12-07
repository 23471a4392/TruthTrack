import { Clock } from "lucide-react";
import { computeReadingMinutes } from "../utils/formatters";

export function ReadingTimePill({ wordCount }: { wordCount: number }) {
  const mins = computeReadingMinutes(wordCount);
  if (mins <= 0) return null;
  return (
    <span className="inline-flex items-center gap-1 text-xs text-[var(--tt-muted)] font-mono-code">
      <Clock aria-hidden="true" className="w-3 h-3" /> {mins} min read ({wordCount} words)
    </span>
  );
}
