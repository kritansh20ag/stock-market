"use client";

const STAGES = [
  { label: "Technical Analyst gathering data...", icon: "T", color: "tc-accent" },
  { label: "Fundamental Analyst reviewing financials...", icon: "F", color: "tc-bull" },
  { label: "News Analyst scanning headlines...", icon: "N", color: "tc-historian" },
  { label: "Sentiment Analyst gauging market mood...", icon: "S", color: "tc-bear" },
  { label: "Bull Researcher building case FOR...", icon: "+", color: "tc-bull" },
  { label: "Bear Researcher building case AGAINST...", icon: "-", color: "tc-bear" },
  { label: "Market Historian reviewing past cycles...", icon: "H", color: "tc-historian" },
  { label: "Research Manager delivering verdict...", icon: "J", color: "tc-accent" },
];

interface AnalysisLoaderProps {
  progress?: string;
}

export function AnalysisLoader({ progress }: AnalysisLoaderProps) {
  return (
    <div className="max-w-lg mx-auto py-20">
      <div className="text-center mb-12">
        {/* Animated logo */}
        <div className="relative w-20 h-20 mx-auto mb-6">
          <div className="absolute inset-0 rounded-full border-2 border-tc-accent/20 animate-ping" />
          <div className="absolute inset-2 rounded-full border-2 border-tc-accent/40 animate-pulse" />
          <div className="absolute inset-4 rounded-full bg-tc-accent-dim flex items-center justify-center">
            <span className="text-tc-accent font-bold text-lg">TC</span>
          </div>
        </div>

        <h2 className="font-display text-2xl font-semibold text-tc-text">
          Analysis in Progress
        </h2>
        <p className="mt-2 text-sm text-tc-text-muted">
          Our AI research team is analyzing the stock. This takes about 40
          seconds.
        </p>
      </div>

      {/* Stage indicators */}
      <div className="space-y-2">
        {STAGES.map((stage, i) => (
          <div
            key={i}
            className="flex items-center gap-3 px-4 py-2 rounded-lg animate-fade-in"
            style={{ animationDelay: `${i * 5}s` }}
          >
            <div
              className={`w-7 h-7 rounded-md bg-tc-surface flex items-center justify-center text-xs font-bold text-${stage.color}`}
            >
              {stage.icon}
            </div>
            <span className="text-sm text-tc-text-muted">{stage.label}</span>
            <div className="ml-auto">
              <div className="w-4 h-4 border-2 border-tc-text-dim/30 border-t-tc-text-dim rounded-full animate-spin" />
            </div>
          </div>
        ))}
      </div>

      {progress && (
        <p className="text-center text-xs text-tc-text-dim mt-8">{progress}</p>
      )}
    </div>
  );
}
