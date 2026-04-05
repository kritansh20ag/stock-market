"use client";

import { useState, useEffect } from "react";
import { useRouter } from "next/navigation";
import type { Stock } from "@/lib/types";
import { fetchStocks } from "@/lib/api";

const INDEX_CATEGORIES = [
  {
    id: "nifty200",
    name: "Nifty 200",
    description: "Large caps, high liquidity",
    icon: "N",
    color: "tc-accent",
    count: 200,
  },
  {
    id: "midcap200",
    name: "Midcap 200",
    description: "Growth stocks, bigger moves",
    icon: "M",
    color: "tc-bull",
    count: 200,
  },
  {
    id: "smallcap250",
    name: "Smallcap 250",
    description: "High risk, high reward",
    icon: "S",
    color: "tc-historian",
    count: 250,
  },
];

export function IndexBrowser() {
  const [activeIndex, setActiveIndex] = useState<string | null>(null);
  const [stocks, setStocks] = useState<Stock[]>([]);
  const [loading, setLoading] = useState(false);
  const router = useRouter();

  useEffect(() => {
    if (!activeIndex) return;
    setLoading(true);
    fetchStocks(activeIndex)
      .then(setStocks)
      .catch(() => setStocks([]))
      .finally(() => setLoading(false));
  }, [activeIndex]);

  return (
    <div className="space-y-6">
      {/* Index category cards */}
      <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
        {INDEX_CATEGORIES.map((cat) => (
          <button
            key={cat.id}
            onClick={() =>
              setActiveIndex(activeIndex === cat.id ? null : cat.id)
            }
            className={`tc-card-hover p-5 text-left transition-all duration-300 ${
              activeIndex === cat.id
                ? `border-${cat.color}/50 tc-glow-blue`
                : ""
            }`}
          >
            <div className="flex items-start justify-between">
              <div
                className={`w-10 h-10 rounded-lg flex items-center justify-center text-sm font-bold ${
                  cat.id === "nifty200"
                    ? "bg-tc-accent-dim text-tc-accent"
                    : cat.id === "midcap200"
                      ? "bg-tc-bull-dim text-tc-bull"
                      : "bg-tc-historian-dim text-tc-historian"
                }`}
              >
                {cat.icon}
              </div>
              <span className="tc-number text-xs text-tc-text-dim">
                {cat.count}
              </span>
            </div>
            <h3 className="mt-3 font-semibold text-tc-text">{cat.name}</h3>
            <p className="mt-1 text-xs text-tc-text-muted">{cat.description}</p>
          </button>
        ))}
      </div>

      {/* Stock list */}
      {activeIndex && (
        <div className="tc-card overflow-hidden animate-slide-up">
          <div className="px-5 py-3 border-b border-tc-border flex items-center justify-between">
            <h3 className="text-sm font-semibold text-tc-text">
              {INDEX_CATEGORIES.find((c) => c.id === activeIndex)?.name}
            </h3>
            <span className="text-xs text-tc-text-dim">
              {loading ? "Loading..." : `${stocks.length} stocks`}
            </span>
          </div>

          {loading ? (
            <div className="p-8 flex justify-center">
              <div className="w-6 h-6 border-2 border-tc-accent/30 border-t-tc-accent rounded-full animate-spin" />
            </div>
          ) : (
            <div className="max-h-[400px] overflow-y-auto divide-y divide-tc-border/50">
              {stocks.map((stock) => (
                <button
                  key={stock.symbol}
                  onClick={() => router.push(`/analyze/${stock.symbol}`)}
                  className="w-full flex items-center justify-between px-5 py-3 hover:bg-tc-card-hover transition-colors text-left"
                >
                  <div className="flex items-center gap-3">
                    <span className="tc-number text-sm font-semibold text-tc-text w-28 truncate">
                      {stock.symbol.replace(".NS", "")}
                    </span>
                    <span className="text-sm text-tc-text-muted truncate">
                      {stock.name}
                    </span>
                  </div>
                  <div className="flex items-center gap-3">
                    <span className="text-xs text-tc-text-dim px-2 py-0.5 rounded-full bg-tc-surface">
                      {stock.sector}
                    </span>
                    <svg
                      className="w-4 h-4 text-tc-text-dim"
                      fill="none"
                      viewBox="0 0 24 24"
                      stroke="currentColor"
                      strokeWidth={1.5}
                    >
                      <path
                        strokeLinecap="round"
                        strokeLinejoin="round"
                        d="m8.25 4.5 7.5 7.5-7.5 7.5"
                      />
                    </svg>
                  </div>
                </button>
              ))}
            </div>
          )}
        </div>
      )}
    </div>
  );
}
