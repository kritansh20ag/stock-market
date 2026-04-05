"use client";

import { useState } from "react";

interface AnalystReportProps {
  type: "technical" | "fundamental" | "news" | "sentiment";
  content: string;
}

const CONFIG = {
  technical: {
    label: "Technical Analysis",
    icon: "T",
    color: "tc-accent",
    bgColor: "bg-tc-accent-dim",
    borderColor: "border-tc-accent/30",
  },
  fundamental: {
    label: "Fundamental Analysis",
    icon: "F",
    color: "tc-bull",
    bgColor: "bg-tc-bull-dim",
    borderColor: "border-tc-bull/30",
  },
  news: {
    label: "News Analysis",
    icon: "N",
    color: "tc-historian",
    bgColor: "bg-tc-historian-dim",
    borderColor: "border-tc-historian/30",
  },
  sentiment: {
    label: "Sentiment Analysis",
    icon: "S",
    color: "tc-bear",
    bgColor: "bg-tc-bear-dim",
    borderColor: "border-tc-bear/30",
  },
};

export function AnalystReport({ type, content }: AnalystReportProps) {
  const [expanded, setExpanded] = useState(false);
  const cfg = CONFIG[type];

  const preview = content.slice(0, 300);
  const hasMore = content.length > 300;

  return (
    <div className={`tc-card border ${cfg.borderColor} overflow-hidden`}>
      {/* Header */}
      <div className="px-4 py-3 border-b border-tc-border/50 flex items-center gap-3">
        <div
          className={`w-8 h-8 rounded-lg ${cfg.bgColor} flex items-center justify-center`}
        >
          <span className={`text-xs font-bold text-${cfg.color}`}>
            {cfg.icon}
          </span>
        </div>
        <h3 className="text-sm font-semibold text-tc-text">{cfg.label}</h3>
      </div>

      {/* Content */}
      <div className="p-4">
        <div className="text-sm text-tc-text-muted leading-relaxed whitespace-pre-wrap">
          {expanded ? content : preview}
          {hasMore && !expanded && "..."}
        </div>

        {hasMore && (
          <button
            onClick={() => setExpanded(!expanded)}
            className={`mt-3 text-xs font-medium text-${cfg.color} hover:underline`}
          >
            {expanded ? "Show less" : "Read full report"}
          </button>
        )}
      </div>
    </div>
  );
}
