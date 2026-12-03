"use client";

import React, { useState, useEffect, useCallback } from "react";
import { Navbar } from "@/components/Navbar";
import { MetricCard } from "@/components/MetricCard";
import { api } from "@/lib/api";
import { useAuthStore } from "@/lib/authStore";
import { 
  Gauge, 
  DollarSign, 
  Cpu, 
  Layers, 
  RefreshCw, 
  Clock, 
  Zap, 
  CheckCircle2, 
  HelpCircle 
} from "lucide-react";
import toast from "react-hot-toast";

interface TokenEvent {
  timestamp_utc: string;
  model: string;
  function_name: string;
  prompt_tokens: number;
  completion_tokens: number;
  total_tokens: number;
  cost_usd: number;
}

interface ObservabilityData {
  total_tokens: number;
  total_cost_usd: number;
  budget_allocated_usd: number;
  budget_used_percentage: number;
  model_breakdown: Record<string, {
    calls_count: number;
    prompt_tokens: number;
    completion_tokens: number;
    total_tokens: number;
    cost_usd: number;
    functions: string[];
  }>;
  recent_events: TokenEvent[];
}

export default function ObservabilityPage() {
  const { user, hydrate, hydrated } = useAuthStore();
  const [data, setData] = useState<ObservabilityData | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    hydrate();
  }, [hydrate]);

  const loadObservability = useCallback(async () => {
    setLoading(true);
    try {
      const res = await api.get("/api/v1/observability");
      setData(res.data);
    } catch (err: any) {
      toast.error("Failed to load AI Observability metrics");
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    if (hydrated) {
      loadObservability();
    }
  }, [hydrated, loadObservability]);

  if (!hydrated || (loading && !data)) {
    return (
      <div className="min-h-screen bg-slate-50 flex flex-col">
        <Navbar />
        <div className="flex-1 flex items-center justify-center text-slate-400 text-sm">
          <RefreshCw className="w-6 h-6 animate-spin text-blue-600 mr-2" />
          Loading GenAI token consumption telemetry...
        </div>
      </div>
    );
  }

  const budgetUsedPct = data.budget_used_percentage;
  const budgetAllocated = data.budget_allocated_usd || 25.0;
  const totalCost = data.total_cost_usd;

  return (
    <div className="min-h-screen bg-slate-50 flex flex-col">
      <Navbar />

      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-6 flex-1 w-full space-y-6">
        {/* Header */}
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 pb-2 border-b border-slate-200">
          <div>
            <div className="flex items-center gap-2">
              <h1 className="text-xl sm:text-2xl font-bold tracking-tight text-slate-900">
                AI Observability & Budget Tracking
              </h1>
              <span className="text-xs px-2.5 py-0.5 rounded-full bg-emerald-100 text-emerald-800 font-semibold border border-emerald-200">
                Live Token Metrics
              </span>
            </div>
            <p className="text-xs text-slate-500 mt-1">
              Monitors token utilization, estimated inference costs in USD, and consumption against the allocated $25.00 hackathon quota.
            </p>
          </div>

          <div className="flex items-center gap-2">
            <button
              onClick={() => loadObservability()}
              disabled={loading}
              className="px-3.5 py-2 text-xs font-semibold text-slate-700 bg-white border border-slate-300 rounded-lg shadow-2xs hover:bg-slate-50 transition-colors flex items-center gap-1.5"
            >
              <RefreshCw className={`w-3.5 h-3.5 ${loading ? "animate-spin text-blue-600" : ""}`} />
              <span>Refresh Metrics</span>
            </button>
          </div>
        </div>

        {/* Top Observability Cards */}
        <div className="grid grid-cols-2 lg:grid-cols-4 gap-3 sm:gap-4">
          <MetricCard
            title="Total Tokens Incurred"
            value={data.total_tokens.toLocaleString()}
            subtext="Combined prompt & completion tokens"
            icon={Zap}
            variant="default"
          />
          <MetricCard
            title="Total Spend (USD)"
            value={`$${totalCost.toFixed(4)}`}
            subtext={`Against $${budgetAllocated.toFixed(2)} allocated ceiling`}
            icon={DollarSign}
            variant="info"
          />
          <MetricCard
            title="Budget Consumed"
            value={`${budgetUsedPct.toFixed(2)}%`}
            subtext={`Remaining: $${(budgetAllocated - totalCost).toFixed(4)} USD`}
            icon={Gauge}
            variant={budgetUsedPct > 80 ? "danger" : budgetUsedPct > 50 ? "warning" : "success"}
          />
          <MetricCard
            title="Active Models"
            value={Object.keys(data.model_breakdown).length}
            subtext="GPT-4o, GPT-4o-Mini, DeepSeek-R1, Embeddings"
            icon={Cpu}
            variant="default"
          />
        </div>

        {/* Budget Utilization Visual Gauge */}
        <div className="bg-white rounded-xl border border-slate-200 shadow-xs p-5 space-y-3">
          <div className="flex items-center justify-between text-xs">
            <div>
              <h3 className="font-bold text-slate-900 text-sm">
                Allocated Hackathon AI Budget: ${budgetAllocated.toFixed(2)} USD
              </h3>
              <p className="text-slate-500 text-[11px] mt-0.5">
                Current expenditure: <span className="font-mono font-bold text-blue-700">${totalCost.toFixed(4)}</span> of $25.00
              </p>
            </div>
            <span className="text-sm font-bold text-slate-800 font-mono">
              {budgetUsedPct.toFixed(2)}% Used
            </span>
          </div>

          {/* Progress bar */}
          <div className="w-full bg-slate-100 h-3 rounded-full overflow-hidden p-0.5 border border-slate-200">
            <div
              className={`h-full rounded-full transition-all duration-500 ${
                budgetUsedPct > 80 ? "bg-red-500" : budgetUsedPct > 50 ? "bg-amber-500" : "bg-emerald-500"
              }`}
              style={{ width: `${Math.min(100, Math.max(1, budgetUsedPct))}%` }}
            ></div>
          </div>

          <div className="flex justify-between text-[11px] text-slate-400 font-mono">
            <span>$0.00</span>
            <span>$6.25 (25%)</span>
            <span>$12.50 (50%)</span>
            <span>$18.75 (75%)</span>
            <span>$25.00 (100%)</span>
          </div>
        </div>

        {/* Model Breakdown Table */}
        <div className="bg-white rounded-xl border border-slate-200 shadow-xs p-5">
          <div className="flex items-center justify-between mb-4">
            <div>
              <h3 className="text-xs font-bold text-slate-800 uppercase tracking-wider">
                Model Utilization & Function Mapping
              </h3>
              <p className="text-[11px] text-slate-500 mt-0.5">
                Tracks which AI model was dispatched for each diagnostic task, prompt vs. completion tokens, and cost.
              </p>
            </div>
          </div>

          <div className="overflow-x-auto">
            <table className="w-full text-left text-xs border-collapse">
              <thead>
                <tr className="bg-slate-50 text-[11px] font-bold text-slate-500 uppercase border-b border-slate-200">
                  <th className="py-2.5 px-3">Model Gateway Name</th>
                  <th className="py-2.5 px-3">Invocations</th>
                  <th className="py-2.5 px-3">Prompt Tokens</th>
                  <th className="py-2.5 px-3">Completion Tokens</th>
                  <th className="py-2.5 px-3">Total Tokens</th>
                  <th className="py-2.5 px-3">Incurred USD</th>
                  <th className="py-2.5 px-3">Associated Functions</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100 text-slate-700">
                {Object.keys(data.model_breakdown).length === 0 ? (
                  <tr>
                    <td colSpan={7} className="text-center py-8 text-slate-400">
                      No model invocations logged yet. Run a diagnostic analysis from any device page!
                    </td>
                  </tr>
                ) : (
                  Object.entries(data.model_breakdown).map(([modelName, mData]) => (
                    <tr key={modelName} className="hover:bg-slate-50 font-mono text-[11px]">
                      <td className="py-2.5 px-3 font-bold text-slate-900">{modelName}</td>
                      <td className="py-2.5 px-3 font-semibold">{mData.calls_count}</td>
                      <td className="py-2.5 px-3 text-slate-600">{mData.prompt_tokens.toLocaleString()}</td>
                      <td className="py-2.5 px-3 text-slate-600">{mData.completion_tokens.toLocaleString()}</td>
                      <td className="py-2.5 px-3 font-bold text-slate-900">{mData.total_tokens.toLocaleString()}</td>
                      <td className="py-2.5 px-3 font-bold text-blue-700">${mData.cost_usd.toFixed(5)}</td>
                      <td className="py-2.5 px-3 font-sans text-xs">
                        <div className="flex flex-wrap gap-1">
                          {mData.functions.map((fn) => (
                            <span key={fn} className="bg-slate-100 px-1.5 py-0.5 rounded text-[10px] text-slate-700">
                              {fn}
                            </span>
                          ))}
                        </div>
                      </td>
                    </tr>
                  ))
                )}
              </tbody>
            </table>
          </div>
        </div>

        {/* Real-Time Recent Events Log */}
        <div className="bg-white rounded-xl border border-slate-200 shadow-xs p-5">
          <div className="flex items-center justify-between mb-4">
            <h3 className="text-xs font-bold text-slate-800 uppercase tracking-wider">
              Recent AI Invocations Stream
            </h3>
            <span className="text-xs text-slate-400 font-medium">Last 50 calls</span>
          </div>

          <div className="overflow-x-auto max-h-80 overflow-y-auto custom-scrollbar">
            <table className="w-full text-left text-xs border-collapse">
              <thead>
                <tr className="bg-slate-50 text-[11px] font-bold text-slate-500 uppercase border-b border-slate-200 sticky top-0">
                  <th className="py-2 px-3">Timestamp (UTC)</th>
                  <th className="py-2 px-3">Model</th>
                  <th className="py-2 px-3">Function</th>
                  <th className="py-2 px-3">Prompt</th>
                  <th className="py-2 px-3">Completion</th>
                  <th className="py-2 px-3">Total</th>
                  <th className="py-2 px-3">Cost (USD)</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100 text-slate-700 font-mono text-[11px]">
                {data.recent_events.length === 0 ? (
                  <tr>
                    <td colSpan={7} className="text-center py-8 text-slate-400 font-sans">
                      No invocation events recorded yet
                    </td>
                  </tr>
                ) : (
                  data.recent_events.map((ev, idx) => (
                    <tr key={idx} className="hover:bg-slate-50">
                      <td className="py-1.5 px-3 text-slate-500">{ev.timestamp_utc.slice(11, 19)}</td>
                      <td className="py-1.5 px-3 font-semibold text-slate-800">{ev.model}</td>
                      <td className="py-1.5 px-3 text-blue-600 font-sans text-xs">{ev.function_name}</td>
                      <td className="py-1.5 px-3 text-slate-600">{ev.prompt_tokens}</td>
                      <td className="py-1.5 px-3 text-slate-600">{ev.completion_tokens}</td>
                      <td className="py-1.5 px-3 font-bold text-slate-900">{ev.total_tokens}</td>
                      <td className="py-1.5 px-3 text-emerald-700 font-bold">${ev.cost_usd.toFixed(6)}</td>
                    </tr>
                  ))
                )}
              </tbody>
            </table>
          </div>
        </div>
      </main>
    </div>
  );
}
