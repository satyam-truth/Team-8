"use client";

import React, { useState, useEffect, useCallback } from "react";
import { Navbar } from "@/components/Navbar";
import { MetricCard } from "@/components/MetricCard";
import { api } from "@/lib/api";
import { useAuthStore } from "@/lib/authStore";
import { 
  BarChart3, 
  Clock, 
  AlertTriangle, 
  CheckCircle2, 
  ShieldCheck, 
  RefreshCw, 
  Info, 
  TrendingUp, 
  FileText, 
  Layers, 
  Calendar 
} from "lucide-react";
import toast from "react-hot-toast";

export default function OperationsManagerPage() {
  const { user, hydrate, hydrated } = useAuthStore();
  const [metricsData, setMetricsData] = useState<any>(null);
  const [auditLogs, setAuditLogs] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    hydrate();
  }, [hydrate]);

  const loadData = useCallback(async () => {
    setLoading(true);
    try {
      const [mRes, aRes] = await Promise.all([
        api.get("/api/v1/metrics/overview"),
        api.get("/api/v1/metrics/audit-logs"),
      ]);
      setMetricsData(mRes.data);
      setAuditLogs(aRes.data);
    } catch (err: any) {
      toast.error("Failed to load operations metrics");
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    if (hydrated) {
      loadData();
    }
  }, [hydrated, loadData]);

  if (!hydrated || (loading && !metricsData)) {
    return (
      <div className="min-h-screen bg-slate-50 flex flex-col">
        <Navbar />
        <div className="flex-1 flex items-center justify-center text-slate-400 text-sm">
          <RefreshCw className="w-6 h-6 animate-spin text-blue-600 mr-2" />
          Loading operations dashboard & plant analytics...
        </div>
      </div>
    );
  }

  const kpis = metricsData.kpis;
  const context = metricsData.context;
  const breakdowns = metricsData.breakdowns;

  return (
    <div className="min-h-screen bg-slate-50 flex flex-col">
      <Navbar />

      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-6 flex-1 w-full space-y-6">
        {/* Title Header */}
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 pb-2 border-b border-slate-200">
          <div>
            <div className="flex items-center gap-2">
              <h1 className="text-xl sm:text-2xl font-bold tracking-tight text-slate-900">
                Operations & Maintenance KPI Overview
              </h1>
              <span className="text-xs px-2.5 py-0.5 rounded-full bg-emerald-100 text-emerald-800 font-semibold border border-emerald-200">
                Executive Reporting
              </span>
            </div>
            <p className="text-xs text-slate-500 mt-1 flex items-center gap-2">
              <Calendar className="w-3.5 h-3.5 text-slate-400" />
              <span>Telemetry Interval: {context.date_range}</span>
            </p>
          </div>

          <div className="flex items-center gap-2">
            <button
              onClick={() => loadData()}
              disabled={loading}
              className="px-3.5 py-2 text-xs font-semibold text-slate-700 bg-white border border-slate-300 rounded-lg shadow-2xs hover:bg-slate-50 transition-colors flex items-center gap-1.5"
            >
              <RefreshCw className={`w-3.5 h-3.5 ${loading ? "animate-spin text-blue-600" : ""}`} />
              <span>Refresh Metrics</span>
            </button>
          </div>
        </div>

        {/* Manager KPIs */}
        <div className="grid grid-cols-2 lg:grid-cols-4 gap-3 sm:gap-4">
          <MetricCard
            title="Total Monitored Assets"
            value={kpis.total_assets}
            subtext={`${kpis.critical_assets} Critical, ${kpis.warning_assets} Warning, ${kpis.healthy_assets} Healthy`}
            icon={Layers}
            variant="default"
          />
          <MetricCard
            title="Active Task Backlog"
            value={kpis.open_task_backlog}
            subtext={`${kpis.resolved_tasks} Closed / Completed tasks`}
            icon={Clock}
            variant={kpis.open_task_backlog > 0 ? "warning" : "default"}
          />
          <MetricCard
            title="Mean Diagnostic Response"
            value={`${kpis.mean_response_time_minutes} min`}
            subtext="Time from threshold breach to AI diagnostic review"
            icon={TrendingUp}
            variant="info"
          />
          <MetricCard
            title="Total Baseline Downtime"
            value={`${kpis.total_recorded_downtime_minutes} min`}
            subtext="Recorded across 6 historical machine failure incidents"
            icon={AlertTriangle}
            variant="danger"
          />
        </div>

        {/* Context & Documented Definitions Banner */}
        <div className="bg-slate-100/90 border border-slate-200 rounded-xl p-4 text-xs text-slate-700 space-y-2">
          <div className="flex items-center gap-2 font-bold text-slate-900 uppercase tracking-wider text-[11px]">
            <Info className="w-4 h-4 text-blue-600" />
            <span>Documented KPI Definitions & Baseline Methodologies</span>
          </div>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-3 text-[11px] text-slate-600">
            <div>
              <span className="font-bold text-slate-800">ISO 10816 Vibration Alert Thresholds:</span> Machine health classes evaluate RMS velocity in mm/s against rigid foundation limits (Warning {">"} 4.5 mm/s, Critical {">"} 7.1 mm/s).
            </div>
            <div>
              <span className="font-bold text-slate-800">MTTR Resolution Time:</span> Measured as elapsed interval from task creation to verified closure sign-off (Baseline: 3.8 hours).
            </div>
            <div>
              <span className="font-bold text-slate-800">Downtime Measurement Policy:</span> POC maintains measured baseline of 1,670 total recorded downtime minutes; no speculative reduction is claimed without empirical plant runtime logging.
            </div>
            <div>
              <span className="font-bold text-slate-800">Data Source Integrity:</span> Aggregated from OPC-UA, Modbus TCP, and MQTT edge gateways with UTC timestamp normalization.
            </div>
          </div>
        </div>

        {/* Equipment Breakdowns & Historical Downtime */}
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          {/* Equipment Asset Health Breakdown */}
          <div className="bg-white rounded-xl border border-slate-200 shadow-xs p-5">
            <h3 className="text-xs font-bold text-slate-800 uppercase tracking-wider mb-4 flex items-center justify-between">
              <span>Asset Health & Task Backlog by Machine Type</span>
              <span className="text-[11px] text-slate-400 font-normal">Active Shift</span>
            </h3>
            <div className="space-y-3 text-xs">
              {Object.entries(breakdowns.by_equipment_type).map(([eqType, data]: [string, any]) => (
                <div key={eqType} className="p-3 bg-slate-50 rounded-lg border border-slate-200/80 flex items-center justify-between">
                  <div>
                    <div className="font-bold text-slate-900">{eqType}</div>
                    <div className="text-[11px] text-slate-500">
                      {data.total_devices} Unit(s) • {data.open_tasks} Open Work Order(s)
                    </div>
                  </div>
                  <div className="flex items-center gap-2">
                    {data.critical > 0 && (
                      <span className="bg-red-100 text-red-800 font-bold px-2 py-0.5 rounded text-[11px]">
                        {data.critical} Critical
                      </span>
                    )}
                    {data.warning > 0 && (
                      <span className="bg-amber-100 text-amber-800 font-bold px-2 py-0.5 rounded text-[11px]">
                        {data.warning} Warning
                      </span>
                    )}
                    {data.critical === 0 && data.warning === 0 && (
                      <span className="bg-emerald-100 text-emerald-800 font-semibold px-2 py-0.5 rounded text-[11px]">
                        Healthy
                      </span>
                    )}
                  </div>
                </div>
              ))}
            </div>
          </div>

          {/* Recorded Historical Downtime Breakdown */}
          <div className="bg-white rounded-xl border border-slate-200 shadow-xs p-5">
            <h3 className="text-xs font-bold text-slate-800 uppercase tracking-wider mb-4 flex items-center justify-between">
              <span>Historical Failure Downtime by Subsystem</span>
              <span className="text-[11px] text-slate-400 font-normal">Historical Incidents</span>
            </h3>
            <div className="space-y-3 text-xs">
              {Object.entries(breakdowns.downtime_by_equipment).map(([eqType, mins]: [string, any]) => {
                const total = kpis.total_recorded_downtime_minutes || 1;
                const pct = Math.round((mins / total) * 100);
                return (
                  <div key={eqType} className="space-y-1">
                    <div className="flex justify-between text-xs">
                      <span className="font-bold text-slate-800">{eqType}</span>
                      <span className="font-mono text-slate-600">{mins} mins ({pct}%)</span>
                    </div>
                    <div className="w-full bg-slate-100 h-2.5 rounded-full overflow-hidden">
                      <div
                        className="bg-blue-600 h-full rounded-full transition-all"
                        style={{ width: `${pct}%` }}
                      ></div>
                    </div>
                  </div>
                );
              })}
            </div>
          </div>
        </div>

        {/* Audit Log Trail */}
        <div className="bg-white rounded-xl border border-slate-200 shadow-xs p-5">
          <div className="flex items-center justify-between mb-4">
            <div>
              <h3 className="text-xs font-bold text-slate-800 uppercase tracking-wider flex items-center gap-1.5">
                <ShieldCheck className="w-4 h-4 text-emerald-600" />
                Operational Governance & Audit Trail
              </h3>
              <p className="text-[11px] text-slate-500 mt-0.5">
                Immutable records of engineer diagnosis reviews, task status updates, and connector configuration changes.
              </p>
            </div>
            <span className="text-xs text-slate-400 font-medium">Recent {auditLogs.length} Events</span>
          </div>

          <div className="overflow-x-auto">
            <table className="w-full text-left text-xs border-collapse">
              <thead>
                <tr className="bg-slate-50 text-[11px] font-bold text-slate-500 uppercase border-b border-slate-200">
                  <th className="py-2.5 px-3">Event ID</th>
                  <th className="py-2.5 px-3">Timestamp (UTC)</th>
                  <th className="py-2.5 px-3">Action Type</th>
                  <th className="py-2.5 px-3">User & Role</th>
                  <th className="py-2.5 px-3">Entity ID</th>
                  <th className="py-2.5 px-3">Audit Details</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100 text-slate-700">
                {auditLogs.length === 0 ? (
                  <tr>
                    <td colSpan={6} className="text-center py-8 text-slate-400">
                      No audit events logged yet
                    </td>
                  </tr>
                ) : (
                  auditLogs.slice(0, 10).map((log) => (
                    <tr key={log.event_id} className="hover:bg-slate-50 font-mono text-[11px]">
                      <td className="py-2 px-3 text-blue-600 font-bold">{log.event_id}</td>
                      <td className="py-2 px-3 text-slate-500">{log.timestamp_utc?.slice(11, 19)}</td>
                      <td className="py-2 px-3">
                        <span className="font-sans text-[10px] bg-slate-100 px-2 py-0.5 rounded font-bold text-slate-800">
                          {log.action_type}
                        </span>
                      </td>
                      <td className="py-2 px-3 font-sans text-slate-700">
                        {log.role}
                      </td>
                      <td className="py-2 px-3 text-slate-800 font-bold">{log.entity_id}</td>
                      <td className="py-2 px-3 text-slate-500 truncate max-w-xs font-sans">
                        {JSON.stringify(log.details)}
                      </td>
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
