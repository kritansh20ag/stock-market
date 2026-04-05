"use client";

import Link from "next/link";

export function Header() {
  return (
    <header className="sticky top-0 z-50 border-b border-tc-border bg-tc-bg/80 backdrop-blur-xl">
      <div className="max-w-7xl mx-auto px-6 h-16 flex items-center justify-between">
        {/* Logo */}
        <Link href="/" className="flex items-center gap-3 group">
          <div className="w-8 h-8 rounded-lg bg-gradient-to-br from-tc-accent to-tc-bull flex items-center justify-center">
            <span className="text-white font-bold text-sm">TC</span>
          </div>
          <div>
            <h1 className="font-display text-lg font-semibold text-tc-text leading-none tracking-tight">
              Trading Companion
            </h1>
            <p className="text-[10px] text-tc-text-dim uppercase tracking-[0.2em] mt-0.5">
              AI Research Desk
            </p>
          </div>
        </Link>

        {/* Status indicator */}
        <div className="flex items-center gap-4">
          <div className="flex items-center gap-2 text-xs text-tc-text-muted">
            <div className="w-1.5 h-1.5 rounded-full bg-tc-bull animate-pulse-slow" />
            <span className="hidden sm:inline">Market Open</span>
          </div>
          <div className="h-6 w-px bg-tc-border" />
          <span className="tc-number text-xs text-tc-text-dim">
            650 Stocks
          </span>
        </div>
      </div>
    </header>
  );
}
