"use client";

import { useState, useEffect, useRef } from "react";
import { useRouter } from "next/navigation";
import type { Stock } from "@/lib/types";
import { searchStocks } from "@/lib/api";

export function StockSearch() {
  const [query, setQuery] = useState("");
  const [results, setResults] = useState<Stock[]>([]);
  const [open, setOpen] = useState(false);
  const [selectedIdx, setSelectedIdx] = useState(0);
  const inputRef = useRef<HTMLInputElement>(null);
  const router = useRouter();

  useEffect(() => {
    if (query.length < 2) {
      setResults([]);
      setOpen(false);
      return;
    }

    const timer = setTimeout(async () => {
      try {
        const stocks = await searchStocks(query);
        setResults(stocks);
        setOpen(stocks.length > 0);
        setSelectedIdx(0);
      } catch {
        setResults([]);
      }
    }, 200);

    return () => clearTimeout(timer);
  }, [query]);

  function handleSelect(stock: Stock) {
    setOpen(false);
    setQuery("");
    router.push(`/analyze/${stock.symbol}`);
  }

  function handleKeyDown(e: React.KeyboardEvent) {
    if (!open) return;
    if (e.key === "ArrowDown") {
      e.preventDefault();
      setSelectedIdx((i) => Math.min(i + 1, results.length - 1));
    } else if (e.key === "ArrowUp") {
      e.preventDefault();
      setSelectedIdx((i) => Math.max(i - 1, 0));
    } else if (e.key === "Enter" && results[selectedIdx]) {
      handleSelect(results[selectedIdx]);
    } else if (e.key === "Escape") {
      setOpen(false);
    }
  }

  return (
    <div className="relative w-full max-w-2xl mx-auto">
      {/* Search input */}
      <div className="relative group">
        <div className="absolute inset-0 rounded-2xl bg-gradient-to-r from-tc-accent/20 via-tc-bull/10 to-tc-historian/20 blur-xl opacity-0 group-focus-within:opacity-100 transition-opacity duration-500" />
        <div className="relative flex items-center bg-tc-card border border-tc-border rounded-2xl overflow-hidden focus-within:border-tc-accent/50 transition-colors">
          <svg
            className="w-5 h-5 text-tc-text-dim ml-5 shrink-0"
            fill="none"
            viewBox="0 0 24 24"
            stroke="currentColor"
            strokeWidth={1.5}
          >
            <path
              strokeLinecap="round"
              strokeLinejoin="round"
              d="m21 21-5.197-5.197m0 0A7.5 7.5 0 1 0 5.196 5.196a7.5 7.5 0 0 0 10.607 10.607Z"
            />
          </svg>
          <input
            ref={inputRef}
            type="text"
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            onKeyDown={handleKeyDown}
            onFocus={() => results.length > 0 && setOpen(true)}
            onBlur={() => setTimeout(() => setOpen(false), 200)}
            placeholder="Search stocks... TCS, Reliance, HDFC Bank"
            className="w-full bg-transparent px-4 py-4 text-tc-text placeholder:text-tc-text-dim focus:outline-none text-lg"
          />
          <kbd className="hidden sm:flex items-center gap-1 mr-4 px-2 py-1 rounded-md bg-tc-surface border border-tc-border text-[10px] text-tc-text-dim">
            <span className="text-xs">/</span>
          </kbd>
        </div>
      </div>

      {/* Results dropdown */}
      {open && (
        <div className="absolute top-full left-0 right-0 mt-2 bg-tc-card border border-tc-border rounded-xl shadow-2xl shadow-black/40 overflow-hidden z-50">
          {results.map((stock, i) => (
            <button
              key={stock.symbol}
              onClick={() => handleSelect(stock)}
              className={`w-full flex items-center justify-between px-5 py-3 text-left transition-colors ${
                i === selectedIdx
                  ? "bg-tc-accent/10 border-l-2 border-tc-accent"
                  : "border-l-2 border-transparent hover:bg-tc-card-hover"
              }`}
            >
              <div>
                <span className="tc-number text-sm font-semibold text-tc-text">
                  {stock.symbol.replace(".NS", "")}
                </span>
                <span className="ml-3 text-sm text-tc-text-muted">
                  {stock.name}
                </span>
              </div>
              <span className="text-xs text-tc-text-dim px-2 py-0.5 rounded-full bg-tc-surface">
                {stock.sector}
              </span>
            </button>
          ))}
        </div>
      )}
    </div>
  );
}
