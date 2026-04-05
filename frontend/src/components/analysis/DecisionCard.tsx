"use client";

import type { TradeDecision } from "@/lib/types";

interface DecisionCardProps {
  decision: TradeDecision;
  symbol: string;
}

export function DecisionCard({ decision, symbol }: DecisionCardProps) {
  const isBuy = decision.action === "BUY";
  const isSell = decision.action === "SELL";
  const isHold = decision.action === "HOLD";

  const actionColor = isBuy
    ? "tc-bull"
    : isSell
      ? "tc-bear"
      : "tc-historian";
  const actionBg = isBuy
    ? "bg-tc-bull-dim"
    : isSell
      ? "bg-tc-bear-dim"
      : "bg-tc-historian-dim";
  const glowClass = isBuy
    ? "tc-glow-green"
    : isSell
      ? "tc-glow-red"
      : "tc-glow-gold";

  return (
    <div className={`tc-card overflow-hidden ${glowClass}`}>
      {/* Action header */}
      <div className={`${actionBg} px-6 py-5 border-b border-tc-border/50`}>
        <div className="flex items-center justify-between">
          <div>
            <p className="text-xs text-tc-text-muted uppercase tracking-wider mb-1">
              Final Verdict
            </p>
            <div className="flex items-center gap-3">
              <span
                className={`text-3xl font-display font-bold text-${actionColor}`}
              >
                {decision.action}
              </span>
              {decision.rating && (
                <span className="text-sm text-tc-text-muted">
                  ({decision.rating})
                </span>
              )}
            </div>
          </div>

          {/* Confidence meter */}
          {decision.confidence && (
            <div className="text-right">
              <p className="text-xs text-tc-text-muted mb-1">Confidence</p>
              <div className="flex items-center gap-2">
                <span className={`tc-number text-2xl font-bold text-${actionColor}`}>
                  {decision.confidence}
                </span>
                <span className="text-sm text-tc-text-dim">/10</span>
              </div>
              {/* Visual bar */}
              <div className="w-24 h-1.5 bg-tc-surface rounded-full mt-2 overflow-hidden">
                <div
                  className={`h-full rounded-full bg-${actionColor} transition-all duration-1000`}
                  style={{ width: `${(decision.confidence / 10) * 100}%` }}
                />
              </div>
            </div>
          )}
        </div>
      </div>

      {/* Trade parameters */}
      <div className="p-6">
        <div className="grid grid-cols-2 sm:grid-cols-4 gap-4">
          <TradeParam label="Entry" value={decision.entry} prefix="₹" />
          <TradeParam
            label="Stop Loss"
            value={decision.stop_loss}
            prefix="₹"
            negative
          />
          <TradeParam label="Target 1" value={decision.target_1} prefix="₹" />
          <TradeParam label="Target 2" value={decision.target_2} prefix="₹" />
        </div>

        <div className="grid grid-cols-2 gap-4 mt-4">
          {decision.risk_reward && (
            <div className="tc-card p-3 bg-tc-surface">
              <p className="text-xs text-tc-text-dim">Risk : Reward</p>
              <p className="tc-number text-sm font-semibold text-tc-text mt-1">
                {decision.risk_reward}
              </p>
            </div>
          )}
          {decision.hold_period && (
            <div className="tc-card p-3 bg-tc-surface">
              <p className="text-xs text-tc-text-dim">Hold Period</p>
              <p className="text-sm font-semibold text-tc-text mt-1">
                {decision.hold_period}
              </p>
            </div>
          )}
        </div>

        {/* Download PDF button */}
        <div className="mt-6 pt-4 border-t border-tc-border/50">
          <a
            href={`/api/report/${symbol}/pdf`}
            target="_blank"
            className={`inline-flex items-center gap-2 px-5 py-2.5 rounded-lg ${actionBg} border border-${actionColor}/30 text-${actionColor} text-sm font-medium hover:border-${actionColor}/60 transition-colors`}
          >
            <svg
              className="w-4 h-4"
              fill="none"
              viewBox="0 0 24 24"
              stroke="currentColor"
              strokeWidth={1.5}
            >
              <path
                strokeLinecap="round"
                strokeLinejoin="round"
                d="M3 16.5v2.25A2.25 2.25 0 0 0 5.25 21h13.5A2.25 2.25 0 0 0 21 18.75V16.5M16.5 12 12 16.5m0 0L7.5 12m4.5 4.5V3"
              />
            </svg>
            Download PDF Report
          </a>
        </div>
      </div>
    </div>
  );
}

function TradeParam({
  label,
  value,
  prefix = "",
  negative = false,
}: {
  label: string;
  value?: number | null;
  prefix?: string;
  negative?: boolean;
}) {
  return (
    <div className="tc-card p-3 bg-tc-surface">
      <p className="text-xs text-tc-text-dim">{label}</p>
      <p
        className={`tc-number text-sm font-semibold mt-1 ${
          negative ? "text-tc-bear" : "text-tc-text"
        }`}
      >
        {value != null ? `${prefix}${value.toLocaleString("en-IN")}` : "—"}
      </p>
    </div>
  );
}
