import { StockSearch } from "@/components/stock/StockSearch";
import { IndexBrowser } from "@/components/stock/IndexBrowser";

export default function Home() {
  return (
    <div className="max-w-7xl mx-auto px-6 py-12">
      {/* Hero section */}
      <div className="text-center mb-16 animate-fade-in">
        <h1 className="font-display text-4xl sm:text-5xl lg:text-6xl font-semibold text-tc-text tracking-tight">
          Your AI
          <span className="italic text-tc-accent"> Research Desk</span>
        </h1>
        <p className="mt-4 text-lg text-tc-text-muted max-w-xl mx-auto leading-relaxed">
          4 AI analysts debate every trade. Bull argues for, Bear argues
          against, Historian provides precedent. You get the verdict.
        </p>
      </div>

      {/* Search */}
      <div className="mb-16 animate-slide-up" style={{ animationDelay: "0.1s" }}>
        <StockSearch />
      </div>

      {/* How it works — subtle */}
      <div className="mb-12 animate-slide-up" style={{ animationDelay: "0.2s" }}>
        <div className="flex items-center gap-2 mb-6">
          <div className="h-px flex-1 bg-gradient-to-r from-transparent to-tc-border" />
          <span className="text-xs text-tc-text-dim uppercase tracking-[0.2em]">
            Browse by Index
          </span>
          <div className="h-px flex-1 bg-gradient-to-l from-transparent to-tc-border" />
        </div>
      </div>

      {/* Index browser */}
      <div className="animate-slide-up" style={{ animationDelay: "0.3s" }}>
        <IndexBrowser />
      </div>

      {/* Pipeline visualization */}
      <div className="mt-20 mb-8 animate-slide-up" style={{ animationDelay: "0.4s" }}>
        <div className="flex items-center gap-2 mb-8">
          <div className="h-px flex-1 bg-gradient-to-r from-transparent to-tc-border" />
          <span className="text-xs text-tc-text-dim uppercase tracking-[0.2em]">
            How Analysis Works
          </span>
          <div className="h-px flex-1 bg-gradient-to-l from-transparent to-tc-border" />
        </div>

        <div className="grid grid-cols-2 sm:grid-cols-4 gap-3">
          {[
            {
              step: "01",
              label: "4 AI Analysts",
              desc: "Technical, Fundamental, News, Sentiment",
              color: "tc-accent",
            },
            {
              step: "02",
              label: "Bull vs Bear",
              desc: "Adversarial debate with evidence",
              color: "tc-bull",
            },
            {
              step: "03",
              label: "Historian",
              desc: "What happened in similar past cycles",
              color: "tc-historian",
            },
            {
              step: "04",
              label: "Verdict",
              desc: "Entry, SL, Target with confidence",
              color: "tc-bear",
            },
          ].map((item) => (
            <div key={item.step} className="tc-card p-4 group">
              <span
                className={`tc-number text-xs font-semibold text-${item.color}`}
              >
                {item.step}
              </span>
              <h3 className="mt-2 text-sm font-semibold text-tc-text">
                {item.label}
              </h3>
              <p className="mt-1 text-xs text-tc-text-muted leading-relaxed">
                {item.desc}
              </p>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}
