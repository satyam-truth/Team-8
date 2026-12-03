"use client";

import React, { useState, useEffect, useCallback } from "react";
import Link from "next/link";
import { Navbar } from "@/components/Navbar";
import { MetricCard } from "@/components/MetricCard";
import { WebSocketListener } from "@/components/WebSocketListener";
import { api } from "@/lib/api";
import { useAuthStore } from "@/lib/authStore";
import { 
  Activity, 
  Cpu, 
  AlertTriangle, 
  AlertCircle, 
  ClipboardList, 
  Search, 
  Filter, 
  RefreshCw, 
  ArrowRight, 
  CheckCircle2, 
  Clock, 
  ShieldAlert 
} from "lucide-react";
import toast from "react-hot-toast";

interface DeviceSummary {
  device_id: string;
  name: string;
  site: string;
  line: string;
  equipment_type: string;
  criticality: string;
  operating_state: string;
  latest_timestamp_utc: string | null;
  latest_readings: {
    temperature?: number | null;
    vibration?: number | null;
    pressure?: number | null;
    current?: number | null;
    rotational_speed?: number | null;
    quality_flag?: string;
  };
  active_alert_severity: string;
}

export default function FleetOverviewPage() {
  const { user, hydrate, hydrated } = useAuthStore();
  const [devices, setDevices] = useState<DeviceSummary[]>([]);
  const [summary, setSummary] = useState({
    total_devices: 0,
    online_devices: 0,
    active_alerts: 0,
    critical_alerts: 0,
    open_tasks: 0,
  });
  const [loading, setLoading] = useState(true);
  const [search, setSearch] = useState("");
  const [siteFilter, setSiteFilter] = useState("");
  const [typeFilter, setTypeFilter] = useState("");
  const [severityFilter, setSeverityFilter] = useState("");

  useEffect(() => {
    hydrate();
  }, [hydrate]);

  const fetchDevices = useCallback(async () => {
    setLoading(true);
    try {
      const params: any = {};
      if (search) params.search = search;
      if (siteFilter) params.site = siteFilter;
      if (typeFilter) params.equipment_type = typeFilter;
      if (severityFilter) params.alert_severity = severityFilter;

      const res = await api.get("/api/v1/devices", { params });
      setDevices(res.data.devices);
      setSummary(res.data.summary);
    } catch (err: any) {
      toast.error("Failed to load fleet telemetry");
    } finally {
      setLoading(false);
    }
  }, [search, siteFilter, typeFilter, severityFilter]);

  useEffect(() => {
    if (hydrated) {
      fetchDevices();
    }
  }, [hydrated, fetchDevices]);

  const uniqueSites = ["Detroit Plant Alpha", "Munich Facility Bravo"];
  const uniqueTypes = ["CNC Mill", "Hydraulic Press", "Air Compressor", "Centrifugal Pump", "Conveyor Motor"];

  return (
    <div className="min-h-screen bg-slate-50 flex flex-col">
      <Navbar />
      <WebSocketListener clientId={`fleet-${user?.user_id || "guest"}`} onEvent={() => fetchDevices()} />

      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-6 flex-1 w-full space-y-6">
        {/* Title Header */}
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 pb-2 border-b border-slate-200">
          <div>
            <div className="flex items-center gap-2">
              <h1 className="text-xl sm:text-2xl font-bold tracking-tight text-slate-900">
                Fleet Telemetry & Asset Health
              </h1>
              <span className="text-xs px-2.5 py-0.5 rounded-full bg-blue-100 text-blue-800 font-semibold border border-blue-200">
                5 Monitored Core Machines
              </span>
            </div>
            <p className="text-xs text-slate-500 mt-1 flex items-center gap-2">
              <Clock className="w-3.5 h-3.5 text-slate-400" />
              <span>Timestamps recorded in UTC • Continuous 5-minute sampling interval</span>
            </p>
          </div>

          <div className="flex items-center gap-2">
            <button
              onClick={() => fetchDevices()}
              disabled={loading}
              className="px-3.5 py-2 text-xs font-semibold text-slate-700 bg-white border border-slate-300 rounded-lg shadow-2xs hover:bg-slate-50 transition-colors flex items-center gap-1.5"
            >
              <RefreshCw className={`w-3.5 h-3.5 ${loading ? "animate-spin text-blue-600" : ""}`} />
              <span>Refresh Fleet</span>
            </button>
            <Link
              href="/diagnoses"
              className="px-4 py-2 text-xs font-semibold text-white bg-blue-600 hover:bg-blue-700 rounded-lg shadow-sm transition-colors flex items-center gap-1.5"
            >
              <ShieldAlert className="w-4 h-4" />
              <span>Review Diagnoses</span>
            </Link>
          </div>
        </div>

        {/* 1. Summary Cards */}
        <div className="grid grid-cols-2 lg:grid-cols-5 gap-3 sm:gap-4">
          <MetricCard
            title="Total Fleet"
            value={summary.total_devices}
            subtext="Production lines monitored"
            icon={Cpu}
            variant="default"
          />
          <MetricCard
            title="Online Assets"
            value={summary.online_devices}
            subtext="Transmitting telemetry"
            icon={Activity}
            variant="success"
          />
          <MetricCard
            title="Active Alerts"
            value={summary.active_alerts}
            subtext="Threshold deviations"
            icon={AlertTriangle}
            variant={summary.active_alerts > 0 ? "warning" : "default"}
          />
          <MetricCard
            title="Critical Alerts"
            value={summary.critical_alerts}
            subtext="ISO limit breaches"
            icon={AlertCircle}
            variant={summary.critical_alerts > 0 ? "danger" : "default"}
          />
          <MetricCard
            title="Open Tasks"
            value={summary.open_tasks}
            subtext="Pending maintenance action"
            icon={ClipboardList}
            variant="info"
          />
        </div>

        {/* 2. Filter Bar */}
        <div className="bg-white p-4 rounded-xl border border-slate-200 shadow-xs flex flex-col md:flex-row gap-3 items-stretch md:items-center justify-between">
          <div className="relative flex-1">
            <Search className="w-4 h-4 text-slate-400 absolute left-3 top-3 pointer-events-none" />
            <input
              type="text"
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              placeholder="Search by Device ID, Name, Model..."
              className="w-full pl-9 pr-3 py-2 text-xs bg-slate-50 border border-slate-200 rounded-lg focus:outline-hidden focus:ring-2 focus:ring-blue-500 focus:bg-white text-slate-800"
            />
          </div>

          <div className="flex flex-wrap items-center gap-2">
            <select
              value={siteFilter}
              onChange={(e) => setSiteFilter(e.target.value)}
              className="text-xs bg-slate-50 border border-slate-200 rounded-lg px-2.5 py-2 text-slate-700 focus:outline-hidden focus:ring-2 focus:ring-blue-500"
            >
              <option value="">All Sites</option>
              {uniqueSites.map((s) => (
                <option key={s} value={s}>{s}</option>
              ))}
            </select>

            <select
              value={typeFilter}
              onChange={(e) => setTypeFilter(e.target.value)}
              className="text-xs bg-slate-50 border border-slate-200 rounded-lg px-2.5 py-2 text-slate-700 focus:outline-hidden focus:ring-2 focus:ring-blue-500"
            >
              <option value="">All Equipment Types</option>
              {uniqueTypes.map((t) => (
                <option key={t} value={t}>{t}</option>
              ))}
            </select>

            <select
              value={severityFilter}
              onChange={(e) => setSeverityFilter(e.target.value)}
              className="text-xs bg-slate-50 border border-slate-200 rounded-lg px-2.5 py-2 text-slate-700 focus:outline-hidden focus:ring-2 focus:ring-blue-500"
            >
              <option value="">All Alert Severities</option>
              <option value="NORMAL">Normal</option>
              <option value="WARNING">Warning</option>
              <option value="CRITICAL">Critical</option>
            </select>

            {(search || siteFilter || typeFilter || severityFilter) && (
              <button
                onClick={() => {
                  setSearch("");
                  setSiteFilter("");
                  setTypeFilter("");
                  setSeverityFilter("");
                }}
                className="text-xs text-blue-600 hover:text-blue-800 px-2 py-1 font-semibold"
              >
                Clear Filters
              </button>
            )}
          </div>
        </div>

        {/* 3. Device Table */}
        <div className="bg-white rounded-xl border border-slate-200 shadow-xs overflow-hidden">
          <div className="overflow-x-auto">
            <table className="w-full text-left border-collapse">
              <thead>
                <tr className="bg-slate-50/80 border-b border-slate-200 text-[11px] font-bold text-slate-500 uppercase tracking-wider">
                  <th className="px-5 py-3">Device & Model</th>
                  <th className="px-4 py-3">Site / Line</th>
                  <th className="px-4 py-3">State</th>
                  <th className="px-4 py-3">Latest Readings</th>
                  <th className="px-4 py-3">Alert Severity</th>
                  <th className="px-4 py-3">Last Update (UTC)</th>
                  <th className="px-4 py-3 text-right">Actions</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100 text-xs text-slate-700">
                {loading ? (
                  <tr>
                    <td colSpan={7} className="text-center py-12 text-slate-400">
                      <div className="flex flex-col items-center justify-center gap-2">
                        <RefreshCw className="w-6 h-6 animate-spin text-blue-600" />
                        <span>Loading fleet telemetry streams...</span>
                      </div>
                    </td>
                  </tr>
                ) : devices.length === 0 ? (
                  <tr>
                    <td colSpan={7} className="text-center py-12 text-slate-400">
                      <div className="flex flex-col items-center justify-center gap-2">
                        <AlertCircle className="w-8 h-8 stroke-1 text-slate-300" />
                        <span className="font-semibold text-slate-600">No assets matching current filter criteria</span>
                        <span className="text-[11px] text-slate-400">Try adjusting your search query or reset filter dropdowns</span>
                      </div>
                    </td>
                  </tr>
                ) : (
                  devices.map((dev) => {
                    const sev = dev.active_alert_severity;
                    const sevBadge = {
                      CRITICAL: "bg-red-100 text-red-800 border-red-200 font-bold",
                      WARNING: "bg-amber-100 text-amber-800 border-amber-200 font-semibold",
                      NORMAL: "bg-emerald-100 text-emerald-800 border-emerald-200",
                    }[sev] || "bg-slate-100 text-slate-800 border-slate-200";

                    const r = dev.latest_readings;
                    const isStale = r?.quality_flag === "STALE_SOURCE_LAG";
                    const isMissing = r?.temperature === null && r?.vibration === null;

                    return (
                      <tr key={dev.device_id} className="hover:bg-slate-50/80 transition-colors">
                        {/* Device Info */}
                        <td className="px-5 py-4">
                          <Link href={`/devices/${dev.device_id}`} className="group block">
                            <div className="font-bold text-slate-900 group-hover:text-blue-600 flex items-center gap-2">
                              <span>{dev.device_id}</span>
                              <span className="text-[10px] font-normal px-1.5 py-0.5 rounded bg-slate-100 text-slate-600 border border-slate-200">
                                {dev.equipment_type}
                              </span>
                            </div>
                            <div className="text-[11px] text-slate-500 truncate max-w-[220px]">
                              {dev.name}
                            </div>
                          </Link>
                        </td>

                        {/* Location */}
                        <td className="px-4 py-4">
                          <div className="text-slate-800 font-medium text-xs">{dev.line}</div>
                          <div className="text-[11px] text-slate-400">{dev.site}</div>
                        </td>

                        {/* State */}
                        <td className="px-4 py-4">
                          <span className={`inline-flex items-center gap-1.5 px-2 py-0.5 rounded-full text-[11px] font-medium ${
                            dev.operating_state === "RUNNING"
                              ? "bg-emerald-50 text-emerald-700 border border-emerald-200"
                              : "bg-slate-100 text-slate-700 border border-slate-200"
                          }`}>
                            <span className={`w-1.5 h-1.5 rounded-full ${
                              dev.operating_state === "RUNNING" ? "bg-emerald-500 animate-pulse" : "bg-slate-400"
                            }`}></span>
                            {dev.operating_state}
                          </span>
                        </td>

                        {/* Latest Readings Mini Display */}
                        <td className="px-4 py-4">
                          {isMissing ? (
                            <span className="text-amber-600 font-semibold text-xs flex items-center gap-1">
                              <AlertCircle className="w-3.5 h-3.5" /> Missing Telemetry
                            </span>
                          ) : (
                            <div className="space-y-0.5 font-mono text-[11px]">
                              {r?.temperature !== undefined && (
                                <div className="text-slate-600">
                                  Temp: <span className="font-bold text-slate-900">{r.temperature !== null ? `${r.temperature.toFixed(1)}°C` : "N/A"}</span>
                                </div>
                              )}
                              {r?.vibration !== undefined && (
                                <div className="text-slate-600">
                                  Vib: <span className={`font-bold ${r.vibration && r.vibration > 4.5 ? "text-amber-700" : "text-slate-900"}`}>
                                    {r.vibration !== null ? `${r.vibration.toFixed(2)} mm/s` : "N/A"}
                                  </span>
                                </div>
                              )}
                              {r?.pressure !== undefined && (
                                <div className="text-slate-500 text-[10px]">
                                  Press: {r.pressure !== null ? `${r.pressure.toFixed(0)} kPa` : "N/A"}
                                </div>
                              )}
                            </div>
                          )}
                        </td>

                        {/* Alert Severity */}
                        <td className="px-4 py-4">
                          <span className={`inline-flex items-center gap-1 px-2.5 py-1 rounded-full text-[11px] border ${sevBadge}`}>
                            {sev === "CRITICAL" ? (
                              <AlertCircle className="w-3.5 h-3.5 text-red-600" />
                            ) : sev === "WARNING" ? (
                              <AlertTriangle className="w-3.5 h-3.5 text-amber-600" />
                            ) : (
                              <CheckCircle2 className="w-3.5 h-3.5 text-emerald-600" />
                            )}
                            <span>{sev}</span>
                          </span>
                          {isStale && (
                            <div className="text-[10px] text-purple-700 font-medium mt-1">
                              ⚠ Stale Gateway Lag
                            </div>
                          )}
                        </td>

                        {/* Last Update */}
                        <td className="px-4 py-4 text-slate-500 text-[11px] font-mono">
                          {dev.latest_timestamp_utc ? (
                            <div>
                              <div>{dev.latest_timestamp_utc.slice(11, 19)} UTC</div>
                              <div className="text-[10px] text-slate-400">{dev.latest_timestamp_utc.slice(0, 10)}</div>
                            </div>
                          ) : (
                            <span className="text-slate-400">No data</span>
                          )}
                        </td>

                        {/* Actions */}
                        <td className="px-4 py-4 text-right">
                          <Link
                            href={`/devices/${dev.device_id}`}
                            className="inline-flex items-center gap-1 px-3 py-1.5 rounded-lg text-xs font-semibold text-blue-600 hover:text-white hover:bg-blue-600 transition-colors border border-blue-200"
                          >
                            <span>Inspect</span>
                            <ArrowRight className="w-3.5 h-3.5" />
                          </Link>
                        </td>
                      </tr>
                    );
                  })
                )}
              </tbody>
            </table>
          </div>
        </div>
      </main>
    </div>
  );
}
