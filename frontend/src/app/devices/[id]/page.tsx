"use client";

import React, { useState, useEffect, useCallback } from "react";
import { useParams, useRouter } from "next/navigation";
import Link from "next/link";
import { Navbar } from "@/components/Navbar";
import { TimeSeriesChart, ReadingPoint } from "@/components/TimeSeriesChart";
import { DiagnosisModal, DiagnosisData } from "@/components/DiagnosisModal";
import { WebSocketListener } from "@/components/WebSocketListener";
import { api } from "@/lib/api";
import { useAuthStore } from "@/lib/authStore";
import { 
  Cpu, 
  Activity, 
  AlertTriangle, 
  ShieldAlert, 
  ClipboardList, 
  History, 
  ArrowLeft, 
  RefreshCw, 
  Sparkles, 
  CheckCircle2, 
  Clock, 
  Server, 
  Wrench,
  AlertCircle 
} from "lucide-react";
import toast from "react-hot-toast";

export default function DeviceDetailPage() {
  const params = useParams();
  const router = useRouter();
  const deviceId = params.id as string;
  const { user, hydrate, hydrated } = useAuthStore();

  const [deviceDetail, setDeviceDetail] = useState<any>(null);
  const [readings, setReadings] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);
  const [generatingDiagnosis, setGeneratingDiagnosis] = useState(false);
  const [selectedDiagnosis, setSelectedDiagnosis] = useState<DiagnosisData | null>(null);
  const [wsClientId, setWsClientId] = useState("");

  useEffect(() => {
    hydrate();
    setWsClientId(`client-${deviceId}-${Date.now()}`);
  }, [hydrate, deviceId]);

  const loadData = useCallback(async () => {
    if (!deviceId) return;
    setLoading(true);
    try {
      const [detailRes, readingsRes] = await Promise.all([
        api.get(`/api/v1/devices/${deviceId}`),
        api.get(`/api/v1/devices/${deviceId}/readings?limit=100`),
      ]);
      setDeviceDetail(detailRes.data);
      setReadings(readingsRes.data.readings);
    } catch (err: any) {
      toast.error(`Failed to load device ${deviceId}`);
    } finally {
      setLoading(false);
    }
  }, [deviceId]);

  useEffect(() => {
    if (hydrated) {
      loadData();
    }
  }, [hydrated, loadData]);

  const handleTriggerDiagnosis = async () => {
    setGeneratingDiagnosis(true);
    try {
      toast.loading("Initiating Multi-Shot LLM Diagnostic Pipeline...", { id: "diag-run" });
      const res = await api.post(`/api/v1/diagnoses/generate?device_id=${deviceId}&client_ws_id=${wsClientId}`);
      toast.success("Diagnostic analysis completed!", { id: "diag-run" });
      setSelectedDiagnosis(res.data);
      loadData();
    } catch (err: any) {
      const msg = err.response?.data?.detail || "Diagnosis generation failed";
      toast.error(msg, { id: "diag-run" });
    } finally {
      setGeneratingDiagnosis(false);
    }
  };

  if (!hydrated || (loading && !deviceDetail)) {
    return (
      <div className="min-h-screen bg-slate-50 flex flex-col">
        <Navbar />
        <div className="flex-1 flex items-center justify-center text-slate-400 text-sm">
          <RefreshCw className="w-6 h-6 animate-spin text-blue-600 mr-2" />
          Loading machine telemetry and historical incidents...
        </div>
      </div>
    );
  }

  const dev = deviceDetail.device;
  const thresholds = dev?.thresholds || {};

  // Map time-series points
  const tempPoints: ReadingPoint[] = readings.map((r) => ({
    timestamp_utc: r.timestamp_utc,
    value: r.temperature_c,
    quality_flag: r.quality_flag,
  }));

  const vibPoints: ReadingPoint[] = readings.map((r) => ({
    timestamp_utc: r.timestamp_utc,
    value: r.vibration_mm_s,
    quality_flag: r.quality_flag,
  }));

  const pressPoints: ReadingPoint[] = readings.map((r) => ({
    timestamp_utc: r.timestamp_utc,
    value: r.pressure_kpa,
    quality_flag: r.quality_flag,
  }));

  const currPoints: ReadingPoint[] = readings.map((r) => ({
    timestamp_utc: r.timestamp_utc,
    value: r.current_a,
    quality_flag: r.quality_flag,
  }));

  const speedPoints: ReadingPoint[] = readings.map((r) => ({
    timestamp_utc: r.timestamp_utc,
    value: r.rotational_speed_rpm,
    quality_flag: r.quality_flag,
  }));

  const isEngineerOrAdmin = user?.role === "MAINTENANCE_ENGINEER" || user?.role === "ADMINISTRATOR";

  return (
    <div className="min-h-screen bg-slate-50 flex flex-col">
      <Navbar />
      <WebSocketListener clientId={wsClientId} onEvent={() => loadData()} />

      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-6 flex-1 w-full space-y-6">
        {/* Back navigation & Header */}
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 pb-2 border-b border-slate-200">
          <div>
            <Link
              href="/fleet"
              className="text-xs text-slate-500 hover:text-blue-600 flex items-center gap-1 mb-1 font-medium transition-colors"
            >
              <ArrowLeft className="w-3.5 h-3.5" />
              <span>Back to Fleet Overview</span>
            </Link>
            <div className="flex items-center gap-3">
              <h1 className="text-xl sm:text-2xl font-bold tracking-tight text-slate-900">
                {dev.name}
              </h1>
              <span className={`text-xs px-2.5 py-0.5 rounded-full font-bold uppercase border ${
                deviceDetail.current_alert_severity === "CRITICAL"
                  ? "bg-red-100 text-red-800 border-red-200"
                  : deviceDetail.current_alert_severity === "WARNING"
                  ? "bg-amber-100 text-amber-800 border-amber-200"
                  : "bg-emerald-100 text-emerald-800 border-emerald-200"
              }`}>
                {deviceDetail.current_alert_severity}
              </span>
            </div>
            <p className="text-xs text-slate-500 mt-1">
              Asset ID: <span className="font-mono font-bold text-slate-700">{dev.device_id}</span> • {dev.site} ({dev.line})
            </p>
          </div>

          <div className="flex items-center gap-2">
            <button
              onClick={() => loadData()}
              className="px-3.5 py-2 text-xs font-semibold text-slate-700 bg-white border border-slate-300 rounded-lg shadow-2xs hover:bg-slate-50 transition-colors flex items-center gap-1.5"
            >
              <RefreshCw className="w-3.5 h-3.5" />
              <span>Refresh Telemetry</span>
            </button>

            {isEngineerOrAdmin && (
              <button
                onClick={handleTriggerDiagnosis}
                disabled={generatingDiagnosis}
                className="px-4 py-2 text-xs font-semibold text-white bg-blue-600 hover:bg-blue-700 rounded-lg shadow-sm transition-colors flex items-center gap-2 disabled:opacity-50"
              >
                <Sparkles className={`w-4 h-4 ${generatingDiagnosis ? "animate-spin" : ""}`} />
                <span>{generatingDiagnosis ? "Running Diagnosis..." : "Run AI Diagnosis"}</span>
              </button>
            )}
          </div>
        </div>

        {/* Active Alert Banner if deviations exist */}
        {deviceDetail.active_evidences && deviceDetail.active_evidences.length > 0 && (
          <div className="bg-red-50 border border-red-200 rounded-xl p-4 flex flex-col md:flex-row items-start md:items-center justify-between gap-4">
            <div className="flex items-start gap-3">
              <div className="p-2 rounded-lg bg-red-100 text-red-700 shrink-0">
                <AlertTriangle className="w-5 h-5" />
              </div>
              <div>
                <h4 className="text-sm font-bold text-red-900">
                  Active Anomaly Detected: {deviceDetail.active_evidences.length} Threshold Violations
                </h4>
                <div className="mt-1 flex flex-wrap gap-2 text-xs text-red-800">
                  {deviceDetail.active_evidences.map((ev: any, i: number) => (
                    <span key={i} className="bg-red-100/80 px-2 py-0.5 rounded border border-red-200/80 font-mono">
                      {ev.sensor}: {ev.observed_value} ({ev.rule_applied})
                    </span>
                  ))}
                </div>
              </div>
            </div>

            {isEngineerOrAdmin && (
              <button
                onClick={handleTriggerDiagnosis}
                className="px-3.5 py-1.5 text-xs font-semibold text-white bg-red-600 hover:bg-red-700 rounded-lg shrink-0 shadow-2xs transition-colors"
              >
                Diagnose Cause
              </button>
            )}
          </div>
        )}

        {/* Machine Metadata Grid */}
        <div className="grid grid-cols-2 md:grid-cols-4 gap-4 bg-white p-4 sm:p-5 rounded-xl border border-slate-200 shadow-xs text-xs">
          <div>
            <span className="text-slate-400 font-medium uppercase tracking-wider text-[10px] block">Manufacturer & Model</span>
            <span className="font-bold text-slate-800 text-sm mt-0.5 block">{dev.manufacturer} {dev.model}</span>
          </div>
          <div>
            <span className="text-slate-400 font-medium uppercase tracking-wider text-[10px] block">Criticality Tier</span>
            <span className={`font-bold mt-0.5 inline-block px-2 py-0.5 rounded text-[11px] ${
              dev.criticality === "CRITICAL" ? "bg-red-100 text-red-800" : "bg-blue-100 text-blue-800"
            }`}>
              {dev.criticality}
            </span>
          </div>
          <div>
            <span className="text-slate-400 font-medium uppercase tracking-wider text-[10px] block">OT Data Connector</span>
            <span className="font-bold text-slate-800 text-xs mt-0.5 flex items-center gap-1.5">
              <Server className="w-3.5 h-3.5 text-slate-400" />
              {dev.data_source}
            </span>
            <span className="text-[10px] text-emerald-600 font-medium block">
              ● Connector Status: {deviceDetail.connector_health?.status || "ONLINE"}
            </span>
          </div>
          <div>
            <span className="text-slate-400 font-medium uppercase tracking-wider text-[10px] block">Latest Sensor Reading (UTC)</span>
            <span className="font-mono text-slate-800 font-bold text-xs mt-0.5 block">
              {dev.latest_timestamp_utc ? dev.latest_timestamp_utc.slice(11, 19) + " UTC" : "N/A"}
            </span>
            <span className="text-[10px] text-slate-400 block">{dev.latest_timestamp_utc?.slice(0, 10)}</span>
          </div>
        </div>

        {/* Time-Series Charts Grid (Temperature, Vibration, Pressure, Current, Speed) */}
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
          <TimeSeriesChart
            title="Spindle / Housing Temperature"
            data={tempPoints}
            thresholds={thresholds.temperature}
            color="#2563EB"
          />

          <TimeSeriesChart
            title="ISO 10816-3 Vibration RMS"
            data={vibPoints}
            thresholds={thresholds.vibration}
            color="#DC2626"
          />

          <TimeSeriesChart
            title="Hydraulic / Operating Pressure"
            data={pressPoints}
            thresholds={thresholds.pressure}
            color="#059669"
          />

          <TimeSeriesChart
            title="Drive Motor Current & Rotational Speed"
            data={currPoints}
            thresholds={thresholds.current}
            color="#7C3AED"
          />
        </div>

        {/* Incidents, Tasks & AI Diagnoses Triple Tab/Card Grid */}
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          {/* Recent AI Diagnoses */}
          <div className="bg-white rounded-xl border border-slate-200 shadow-xs p-4 flex flex-col">
            <div className="flex items-center justify-between pb-3 border-b border-slate-100">
              <h3 className="text-xs font-bold text-slate-800 uppercase tracking-wider flex items-center gap-1.5">
                <Sparkles className="w-4 h-4 text-blue-600" />
                AI Diagnostic History
              </h3>
              <span className="text-[11px] text-slate-400 font-medium">{deviceDetail.recent_diagnoses?.length || 0} Records</span>
            </div>
            <div className="mt-3 space-y-2 flex-1 overflow-y-auto max-h-64 custom-scrollbar text-xs">
              {(!deviceDetail.recent_diagnoses || deviceDetail.recent_diagnoses.length === 0) ? (
                <div className="text-center py-8 text-slate-400">No diagnoses generated yet</div>
              ) : (
                deviceDetail.recent_diagnoses.map((diag: any) => (
                  <div
                    key={diag.diagnosis_id}
                    onClick={() => setSelectedDiagnosis(diag)}
                    className="p-3 rounded-lg border border-slate-200 hover:border-blue-400 hover:bg-blue-50/40 cursor-pointer transition-all"
                  >
                    <div className="flex items-center justify-between">
                      <span className="font-bold text-slate-900 truncate max-w-[170px]">{diag.likely_fault}</span>
                      <span className={`text-[10px] font-bold px-1.5 py-0.5 rounded ${
                        diag.status === "APPROVED" ? "bg-emerald-100 text-emerald-800" : "bg-amber-100 text-amber-800"
                      }`}>
                        {diag.status}
                      </span>
                    </div>
                    <div className="mt-1 text-[11px] text-slate-500 flex items-center justify-between">
                      <span>Conf: {(diag.confidence * 100).toFixed(0)}%</span>
                      <span className="font-mono text-slate-400">{diag.timestamp_utc?.slice(11, 19)} UTC</span>
                    </div>
                  </div>
                ))
              )}
            </div>
          </div>

          {/* Linked Maintenance Tasks */}
          <div className="bg-white rounded-xl border border-slate-200 shadow-xs p-4 flex flex-col">
            <div className="flex items-center justify-between pb-3 border-b border-slate-100">
              <h3 className="text-xs font-bold text-slate-800 uppercase tracking-wider flex items-center gap-1.5">
                <ClipboardList className="w-4 h-4 text-emerald-600" />
                Maintenance Work Orders
              </h3>
              <span className="text-[11px] text-slate-400 font-medium">{deviceDetail.tasks?.length || 0} Tasks</span>
            </div>
            <div className="mt-3 space-y-2 flex-1 overflow-y-auto max-h-64 custom-scrollbar text-xs">
              {(!deviceDetail.tasks || deviceDetail.tasks.length === 0) ? (
                <div className="text-center py-8 text-slate-400">No open tasks for this machine</div>
              ) : (
                deviceDetail.tasks.map((tsk: any) => (
                  <div key={tsk.task_id} className="p-3 rounded-lg border border-slate-200 bg-slate-50/50">
                    <div className="flex items-center justify-between">
                      <span className="font-bold text-slate-900">{tsk.task_id}</span>
                      <span className={`text-[10px] font-bold px-1.5 py-0.5 rounded ${
                        tsk.status === "CLOSED" || tsk.status === "RESOLVED"
                          ? "bg-slate-200 text-slate-700"
                          : "bg-blue-100 text-blue-800"
                      }`}>
                        {tsk.status}
                      </span>
                    </div>
                    <div className="text-xs font-semibold text-slate-800 mt-1">{tsk.title}</div>
                    <div className="text-[11px] text-slate-500 mt-0.5">Assignee: {tsk.assignee}</div>
                  </div>
                ))
              )}
            </div>
          </div>

          {/* Historical Incidents (ChromaDB RAG context) */}
          <div className="bg-white rounded-xl border border-slate-200 shadow-xs p-4 flex flex-col">
            <div className="flex items-center justify-between pb-3 border-b border-slate-100">
              <h3 className="text-xs font-bold text-slate-800 uppercase tracking-wider flex items-center gap-1.5">
                <History className="w-4 h-4 text-purple-600" />
                Historical Incident Log (RAG)
              </h3>
              <span className="text-[11px] text-slate-400 font-medium">ChromaDB Indexed</span>
            </div>
            <div className="mt-3 space-y-2 flex-1 overflow-y-auto max-h-64 custom-scrollbar text-xs">
              {(!deviceDetail.recent_incidents || deviceDetail.recent_incidents.length === 0) ? (
                <div className="text-center py-8 text-slate-400">No historical failures recorded</div>
              ) : (
                deviceDetail.recent_incidents.map((inc: any) => (
                  <div key={inc.incident_id} className="p-3 rounded-lg border border-slate-200 bg-slate-50/50">
                    <div className="flex items-center justify-between">
                      <span className="font-bold text-purple-900">{inc.fault_code}</span>
                      <span className="text-[10px] text-red-700 bg-red-100 px-1.5 py-0.5 rounded font-medium">
                        {inc.downtime_minutes}m Downtime
                      </span>
                    </div>
                    <div className="text-[11px] text-slate-600 mt-1 line-clamp-2">
                      <span className="font-semibold text-slate-700">Root Cause:</span> {inc.root_cause}
                    </div>
                    <div className="text-[10px] text-slate-400 mt-1">ID: {inc.incident_id}</div>
                  </div>
                ))
              )}
            </div>
          </div>
        </div>
      </main>

      {/* Review Modal */}
      <DiagnosisModal
        diagnosis={selectedDiagnosis}
        onClose={() => setSelectedDiagnosis(null)}
        onRefresh={() => {
          setSelectedDiagnosis(null);
          loadData();
        }}
        userRole={user?.role}
      />
    </div>
  );
}
