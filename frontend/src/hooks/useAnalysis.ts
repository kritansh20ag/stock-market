"use client";

import { useState, useEffect, useCallback } from "react";
import type { AnalysisResult } from "@/lib/types";
import { startAnalysis, getAnalysisResult } from "@/lib/api";

export function useAnalysis(symbol: string) {
  const [result, setResult] = useState<AnalysisResult | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [taskId, setTaskId] = useState<string | null>(null);

  const analyze = useCallback(async () => {
    setLoading(true);
    setError(null);
    setResult(null);

    try {
      const { task_id } = await startAnalysis(symbol);
      setTaskId(task_id);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to start analysis");
      setLoading(false);
    }
  }, [symbol]);

  // Poll for results
  useEffect(() => {
    if (!taskId) return;

    const pollInterval = setInterval(async () => {
      try {
        const data = await getAnalysisResult(taskId);
        setResult(data);

        if (data.status === "complete" || data.status === "error") {
          clearInterval(pollInterval);
          setLoading(false);
          if (data.status === "error") {
            setError("Analysis failed");
          }
        }
      } catch {
        // Silently retry on poll failures
      }
    }, 3000);

    return () => clearInterval(pollInterval);
  }, [taskId]);

  return { result, loading, error, analyze };
}
