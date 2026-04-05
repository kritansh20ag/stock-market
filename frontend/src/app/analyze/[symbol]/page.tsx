"use client";

import { useParams } from "next/navigation";
import { useEffect } from "react";
import { useAnalysis } from "@/hooks/useAnalysis";
import { AnalystReport } from "@/components/analysis/AnalystReport";
import { DebateTranscript } from "@/components/analysis/DebateTranscript";
import { DecisionCard } from "@/components/analysis/DecisionCard";
import { AnalysisLoader } from "@/components/analysis/AnalysisLoader";
import Link from "next/link";

export default function AnalyzePage() {
  const params = useParams();
  const symbol = params.symbol as string;
  const displaySymbol = symbol.replace(".NS", "").replace(".BO", "");

  const { result, loading, error, analyze } = useAnalysis(symbol);

  useEffect(() => {
    analyze();
  }, [analyze]);

  return (
    <div className="max-w-7xl mx-auto px-6 py-8">
      {/* Breadcrumb + header */}
      <div className="mb-8 animate-fade-in">
        <div className="flex items-center gap-2 text-sm text-tc-text-dim mb-4">
          <Link href="/" className="hover:text-tc-text transition-colors">
            Home
          </Link>
          <span>/</span>
          <span className="text-tc-text">{displaySymbol}</span>
        </div>

        <div className="flex items-center justify-between">
          <div>
            <h1 className="font-display text-3xl font-semibold text-tc-text">
              {displaySymbol}
            </h1>
            <p className="text-sm text-tc-text-muted mt-1">
              AI Multi-Agent Analysis
            </p>
          </div>

          {result?.status === "complete" && (
            <a
              href={`/api/report/${symbol}/pdf`}
              target="_blank"
              className="flex items-center gap-2 px-4 py-2 rounded-lg bg-tc-card border border-tc-border text-sm text-tc-text-muted hover:text-tc-text hover:border-tc-border-light transition-colors"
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
              PDF Report
            </a>
          )}
        </div>
      </div>

      {/* Loading state */}
      {loading && !result && <AnalysisLoader progress={result?.progress} />}

      {/* Error state */}
      {error && (
        <div className="tc-card p-8 text-center border-tc-bear/30">
          <p className="text-tc-bear font-semibold mb-2">Analysis Failed</p>
          <p className="text-sm text-tc-text-muted mb-4">{error}</p>
          <button
            onClick={analyze}
            className="px-4 py-2 rounded-lg bg-tc-card border border-tc-border text-sm text-tc-text hover:border-tc-border-light transition-colors"
          >
            Try Again
          </button>
        </div>
      )}

      {/* Results */}
      {result?.status === "complete" && (
        <div className="space-y-10 animate-fade-in">
          {/* Decision Card — top of page, most important */}
          <section>
            <DecisionCard decision={result.decision} symbol={symbol} />
          </section>

          {/* Analyst Reports — 2x2 grid */}
          <section>
            <div className="flex items-center gap-2 mb-4">
              <h2 className="font-display text-xl font-semibold text-tc-text">
                Analyst Reports
              </h2>
              <span className="text-xs text-tc-text-dim px-2 py-0.5 rounded-full bg-tc-surface">
                4 analysts
              </span>
            </div>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              <AnalystReport
                type="technical"
                content={result.analyst_reports.market}
              />
              <AnalystReport
                type="fundamental"
                content={result.analyst_reports.fundamentals}
              />
              <AnalystReport
                type="news"
                content={result.analyst_reports.news}
              />
              <AnalystReport
                type="sentiment"
                content={result.analyst_reports.sentiment}
              />
            </div>
          </section>

          {/* Debate Transcript — the hero section */}
          <section>
            <DebateTranscript
              bullHistory={result.debate.bull_history}
              bearHistory={result.debate.bear_history}
              historianHistory={result.debate.historian_history}
              fullHistory={result.debate.full_history}
              judgeDecision={result.debate.judge_decision}
            />
          </section>

          {/* Trader's Plan */}
          {result.trader_plan && (
            <section>
              <h2 className="font-display text-xl font-semibold text-tc-text mb-4">
                Trader&apos;s Execution Plan
              </h2>
              <div className="tc-card p-5">
                <p className="text-sm text-tc-text-muted leading-relaxed whitespace-pre-wrap">
                  {result.trader_plan}
                </p>
              </div>
            </section>
          )}

          {/* Risk Debate Summary */}
          {result.risk_debate && (
            <section>
              <h2 className="font-display text-xl font-semibold text-tc-text mb-4">
                Risk Assessment
              </h2>
              <div className="tc-card p-5">
                <p className="text-sm text-tc-text-muted leading-relaxed whitespace-pre-wrap">
                  {result.risk_debate}
                </p>
              </div>
            </section>
          )}
        </div>
      )}
    </div>
  );
}
