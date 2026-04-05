"use client";

import { useMemo } from "react";

interface DebateTranscriptProps {
  bullHistory: string;
  bearHistory: string;
  historianHistory: string;
  fullHistory: string;
  judgeDecision: string;
}

interface ParsedMessage {
  speaker: "bull" | "bear" | "historian" | "judge";
  content: string;
}

const SPEAKER_CONFIG = {
  bull: {
    label: "Bull Researcher",
    color: "tc-bull",
    bgColor: "bg-tc-bull-dim",
    borderColor: "border-tc-bull/30",
    glowClass: "tc-glow-green",
    align: "left" as const,
    avatar: (
      <svg viewBox="0 0 24 24" fill="none" className="w-4 h-4">
        <path d="M7 17L17 7M17 7H7M17 7V17" stroke="currentColor" strokeWidth={2.5} strokeLinecap="round" strokeLinejoin="round" />
      </svg>
    ),
  },
  bear: {
    label: "Bear Researcher",
    color: "tc-bear",
    bgColor: "bg-tc-bear-dim",
    borderColor: "border-tc-bear/30",
    glowClass: "tc-glow-red",
    align: "right" as const,
    avatar: (
      <svg viewBox="0 0 24 24" fill="none" className="w-4 h-4">
        <path d="M17 7L7 17M7 17H17M7 17V7" stroke="currentColor" strokeWidth={2.5} strokeLinecap="round" strokeLinejoin="round" />
      </svg>
    ),
  },
  historian: {
    label: "Market Historian",
    color: "tc-historian",
    bgColor: "bg-tc-historian-dim",
    borderColor: "border-tc-historian/30",
    glowClass: "tc-glow-gold",
    align: "center" as const,
    avatar: (
      <svg viewBox="0 0 24 24" fill="none" className="w-4 h-4">
        <path d="M12 6v6l4 2M12 2a10 10 0 100 20 10 10 0 000-20z" stroke="currentColor" strokeWidth={2} strokeLinecap="round" />
      </svg>
    ),
  },
  judge: {
    label: "Research Manager",
    color: "tc-accent",
    bgColor: "bg-tc-accent-dim",
    borderColor: "border-tc-accent/30",
    glowClass: "tc-glow-blue",
    align: "center" as const,
    avatar: (
      <svg viewBox="0 0 24 24" fill="none" className="w-4 h-4">
        <path d="M12 2l3 7h7l-5.5 4.5 2 7L12 16l-6.5 4.5 2-7L2 9h7l3-7z" stroke="currentColor" strokeWidth={2} strokeLinejoin="round" />
      </svg>
    ),
  },
};

function parseMessages(fullHistory: string, judgeDecision: string): ParsedMessage[] {
  const messages: ParsedMessage[] = [];
  const lines = fullHistory.split("\n").filter((l) => l.trim());

  let current: ParsedMessage | null = null;

  for (const line of lines) {
    if (line.startsWith("Bull Analyst:") || line.startsWith("Bull Researcher:")) {
      if (current) messages.push(current);
      current = { speaker: "bull", content: line.replace(/^Bull (Analyst|Researcher):\s*/, "") };
    } else if (line.startsWith("Bear Analyst:") || line.startsWith("Bear Researcher:")) {
      if (current) messages.push(current);
      current = { speaker: "bear", content: line.replace(/^Bear (Analyst|Researcher):\s*/, "") };
    } else if (line.startsWith("Market Historian:")) {
      if (current) messages.push(current);
      current = { speaker: "historian", content: line.replace("Market Historian: ", "") };
    } else if (current) {
      current.content += "\n" + line;
    }
  }

  if (current) messages.push(current);

  if (judgeDecision) {
    messages.push({ speaker: "judge", content: judgeDecision });
  }

  return messages;
}

export function DebateTranscript({
  fullHistory,
  judgeDecision,
}: DebateTranscriptProps) {
  const messages = useMemo(
    () => parseMessages(fullHistory, judgeDecision),
    [fullHistory, judgeDecision]
  );

  if (messages.length === 0) {
    return (
      <div className="tc-card p-8 text-center">
        <p className="text-tc-text-muted">No debate transcript available.</p>
      </div>
    );
  }

  return (
    <div className="space-y-4">
      {/* Header */}
      <div className="flex items-center gap-2 mb-2">
        <h2 className="font-display text-xl font-semibold text-tc-text">
          Investment Debate
        </h2>
        <span className="text-xs text-tc-text-dim px-2 py-0.5 rounded-full bg-tc-surface">
          {messages.length} messages
        </span>
      </div>

      {/* Legend */}
      <div className="flex flex-wrap gap-4 mb-4">
        {(["bull", "bear", "historian", "judge"] as const).map((speaker) => {
          const cfg = SPEAKER_CONFIG[speaker];
          return (
            <div key={speaker} className="flex items-center gap-2">
              <div className={`w-2 h-2 rounded-full bg-${cfg.color}`} />
              <span className="text-xs text-tc-text-muted">{cfg.label}</span>
            </div>
          );
        })}
      </div>

      {/* Messages */}
      <div className="space-y-3">
        {messages.map((msg, i) => {
          const cfg = SPEAKER_CONFIG[msg.speaker];
          const isRight = cfg.align === "right";
          const isCenter = cfg.align === "center";

          return (
            <div
              key={i}
              className={`flex ${isRight ? "justify-end" : isCenter ? "justify-center" : "justify-start"}`}
              style={{ animationDelay: `${i * 0.1}s` }}
            >
              <div
                className={`max-w-[85%] ${isCenter ? "max-w-[90%]" : ""} ${cfg.glowClass}`}
              >
                <div
                  className={`rounded-2xl border ${cfg.borderColor} bg-tc-card overflow-hidden ${
                    isCenter ? "border-dashed" : ""
                  }`}
                >
                  {/* Speaker header */}
                  <div className={`flex items-center gap-2 px-4 py-2 ${cfg.bgColor}`}>
                    <div className={`text-${cfg.color}`}>{cfg.avatar}</div>
                    <span className={`text-xs font-semibold text-${cfg.color}`}>
                      {cfg.label}
                    </span>
                    {msg.speaker === "judge" && (
                      <span className="text-[10px] text-tc-text-dim ml-auto uppercase tracking-wider">
                        Verdict
                      </span>
                    )}
                    {msg.speaker === "historian" && (
                      <span className="text-[10px] text-tc-text-dim ml-auto uppercase tracking-wider">
                        Historical Context
                      </span>
                    )}
                  </div>

                  {/* Message content */}
                  <div className="px-4 py-3">
                    <p className="text-sm text-tc-text-muted leading-relaxed whitespace-pre-wrap">
                      {msg.content}
                    </p>
                  </div>
                </div>
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
}
