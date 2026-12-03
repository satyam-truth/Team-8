"use client";

import React, { useState, useEffect, useCallback } from "react";
import { Navbar } from "@/components/Navbar";
import { api } from "@/lib/api";
import { useAuthStore } from "@/lib/authStore";
import { 
  Network, 
  Server, 
  CheckCircle2, 
  AlertTriangle, 
  RefreshCw, 
  PlusCircle, 
  ShieldCheck, 
  Radio, 
  Activity, 
  Clock, 
  Cpu 
} from "lucide-react";
import toast from "react-hot-toast";

interface ConnectorItem {
  connector_id: string;
  protocol: string;
  name: string;
  target_endpoint: string;
  status: string; // ONLINE, DEGRADED, OFFLINE
  last_poll_utc: string;
  last_success_utc: string;
  last_error?: string | null;
  retry_count: number;
  poll_interval_seconds: number;
  devices_bound: string[];
}

export default function IntegrationHealthPage() {
  const { user, hydrate, hydrated } = useAuthStore();
  const [connectors, setConnectors] = useState<ConnectorItem[]>([]);
  const [loading, setLoading] = useState(true);
  const [pollingId, setPollingId] = useState<string | null>(null);
  const [showAddModal, setShowAddModal] = useState(false);
  const [newAdapter, setNewAdapter] = useState({
    name: "",
    protocol: "OPC-UA",
    endpoint: "",
    interval: 30,
    devices: "CNC-MILL-01",
  });

  useEffect(() => {
    hydrate();
  }, [hydrate]);

  const loadConnectors = useCallback(async () => {
    setLoading(true);
    try {
      const res = await api.get("/api/v1/integration/connectors");
      setConnectors(res.data);
    } catch (err: any) {
      toast.error("Failed to load OT/IoT connectors");
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    if (hydrated) {
      loadConnectors();
    }
  }, [hydrated, loadConnectors]);

  const handleTestPoll = async (id: string) => {
    setPollingId(id);
    try {
      const res = await api.post(`/api/v1/integration/connectors/${id}/test-poll`);
      toast.success(res.data.message);
      loadConnectors();
    } catch (err: any) {
      const msg = err.response?.data?.detail || "Health check failed";
      toast.error(msg);
    } finally {
      setPollingId(null);
    }
  };

  const handleCreateAdapter = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      await api.post("/api/v1/integration/adapters", {
        adapter_name: newAdapter.name,
        platform_type: newAdapter.protocol,
        endpoint_url: newAdapter.endpoint,
        poll_interval_seconds: Number(newAdapter.interval),
        assigned_devices: newAdapter.devices.split(",").map((s) => s.trim()),
      });
      toast.success("New IoT Platform Adapter registered successfully!");
      setShowAddModal(false);
      loadConnectors();
    } catch (err: any) {
      toast.error("Failed to register adapter");
    }
  };

  const isITorAdmin = user?.role === "IT_SUPPORT" || user?.role === "ADMINISTRATOR";

  return (
    <div className="min-h-screen bg-slate-50 flex flex-col">
      <Navbar />

      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-6 flex-1 w-full space-y-6">
        {/* Header */}
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 pb-2 border-b border-slate-200">
          <div>
            <div className="flex items-center gap-2">
              <h1 className="text-xl sm:text-2xl font-bold tracking-tight text-slate-900">
                IT & OT Integration Health
              </h1>
              <span className="text-xs px-2.5 py-0.5 rounded-full bg-purple-100 text-purple-800 font-semibold border border-purple-200">
                Data Connectors
              </span>
            </div>
            <p className="text-xs text-slate-500 mt-1">
              Live status of industrial fieldbus gateways, OPC-UA servers, Modbus TCP bridges, and MQTT edge brokers.
            </p>
          </div>

          <div className="flex items-center gap-2">
            <button
              onClick={() => loadConnectors()}
              disabled={loading}
              className="px-3.5 py-2 text-xs font-semibold text-slate-700 bg-white border border-slate-300 rounded-lg shadow-2xs hover:bg-slate-50 transition-colors flex items-center gap-1.5"
            >
              <RefreshCw className={`w-3.5 h-3.5 ${loading ? "animate-spin text-blue-600" : ""}`} />
              <span>Refresh Health</span>
            </button>

            {isITorAdmin && (
              <button
                onClick={() => setShowAddModal(true)}
                className="px-4 py-2 text-xs font-semibold text-white bg-purple-600 hover:bg-purple-700 rounded-lg shadow-sm transition-colors flex items-center gap-1.5"
              >
                <PlusCircle className="w-4 h-4" />
                <span>Add Platform Adapter</span>
              </button>
            )}
          </div>
        </div>

        {/* Security & Secret Protection Callout */}
        <div className="bg-slate-900 text-white rounded-xl p-4 flex flex-col md:flex-row items-start md:items-center justify-between gap-4">
          <div className="flex items-center gap-3">
            <div className="p-2.5 rounded-lg bg-emerald-500/20 text-emerald-400 border border-emerald-500/30">
              <ShieldCheck className="w-6 h-6" />
            </div>
            <div>
              <h4 className="text-sm font-bold text-white">Zero Secret Exposure in Client Browser</h4>
              <p className="text-xs text-slate-400 mt-0.5">
                Authentication certificates, symmetric keys, and token credentials reside exclusively in the backend runtime and encrypted environment variables.
              </p>
            </div>
          </div>
          <div className="text-xs text-slate-400 shrink-0 font-mono">
            Active Connectors: <span className="text-emerald-400 font-bold">{connectors.length}</span>
          </div>
        </div>

        {/* Connectors Grid */}
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          {connectors.map((c) => {
            const isOnline = c.status === "ONLINE";
            const isDegraded = c.status === "DEGRADED";

            return (
              <div
                key={c.connector_id}
                className={`bg-white rounded-xl border p-5 shadow-xs transition-all flex flex-col justify-between ${
                  isDegraded ? "border-amber-300 bg-amber-50/20" : "border-slate-200"
                }`}
              >
                <div className="space-y-3">
                  {/* Top Bar */}
                  <div className="flex items-center justify-between">
                    <div className="flex items-center gap-2">
                      <span className="font-mono text-xs font-bold text-slate-700 bg-slate-100 px-2 py-0.5 rounded">
                        {c.protocol}
                      </span>
                      <span className="text-xs text-slate-400">•</span>
                      <span className="font-mono text-xs text-slate-500">{c.connector_id}</span>
                    </div>

                    <span
                      className={`inline-flex items-center gap-1.5 px-2.5 py-0.5 rounded-full text-[11px] font-bold uppercase ${
                        isOnline
                          ? "bg-emerald-100 text-emerald-800 border border-emerald-200"
                          : isDegraded
                          ? "bg-amber-100 text-amber-800 border border-amber-200"
                          : "bg-red-100 text-red-800 border border-red-200"
                      }`}
                    >
                      <span className={`w-1.5 h-1.5 rounded-full ${
                        isOnline ? "bg-emerald-500 animate-pulse" : "bg-amber-500"
                      }`}></span>
                      {c.status}
                    </span>
                  </div>

                  {/* Title & Endpoint */}
                  <div>
                    <h3 className="text-sm font-bold text-slate-900">{c.name}</h3>
                    <div className="mt-1 font-mono text-[11px] text-slate-500 bg-slate-50 p-2 rounded border border-slate-200/80 truncate">
                      {c.target_endpoint}
                    </div>
                  </div>

                  {/* Bound Devices */}
                  <div>
                    <span className="text-[10px] uppercase font-bold text-slate-400 tracking-wider">
                      Assigned Telemetry Assets
                    </span>
                    <div className="mt-1 flex flex-wrap gap-1.5">
                      {c.devices_bound.map((dev) => (
                        <span key={dev} className="text-xs bg-blue-50 text-blue-700 px-2 py-0.5 rounded font-mono font-medium border border-blue-200/60">
                          {dev}
                        </span>
                      ))}
                    </div>
                  </div>

                  {/* Error & Retry Alert if Degraded */}
                  {c.last_error && (
                    <div className="bg-amber-50 text-amber-900 p-2.5 rounded-lg border border-amber-200 text-xs space-y-1">
                      <div className="font-bold flex items-center gap-1 text-[11px]">
                        <AlertTriangle className="w-3.5 h-3.5 text-amber-600 shrink-0" />
                        <span>Last Integration Warning (Retry #{c.retry_count}):</span>
                      </div>
                      <p className="text-[11px] text-amber-800 font-mono">{c.last_error}</p>
                    </div>
                  )}

                  {/* Metadata Times */}
                  <div className="grid grid-cols-2 gap-2 text-[11px] text-slate-500 pt-2 border-t border-slate-100">
                    <div>
                      <span className="text-slate-400 block text-[10px]">Last Heartbeat:</span>
                      <span className="font-mono text-slate-700">{c.last_poll_utc?.slice(11, 19)} UTC</span>
                    </div>
                    <div>
                      <span className="text-slate-400 block text-[10px]">Polling Interval:</span>
                      <span className="font-semibold text-slate-700">{c.poll_interval_seconds} seconds</span>
                    </div>
                  </div>
                </div>

                {/* Test Poll Action */}
                {isITorAdmin && (
                  <div className="pt-4 mt-3 border-t border-slate-100 flex justify-end">
                    <button
                      onClick={() => handleTestPoll(c.connector_id)}
                      disabled={pollingId === c.connector_id}
                      className="px-3 py-1.5 text-xs font-semibold text-purple-700 bg-purple-50 hover:bg-purple-100 border border-purple-200 rounded-lg transition-colors flex items-center gap-1.5 disabled:opacity-50"
                    >
                      <RefreshCw className={`w-3 h-3 ${pollingId === c.connector_id ? "animate-spin" : ""}`} />
                      <span>{pollingId === c.connector_id ? "Probing..." : "Test Health Probe"}</span>
                    </button>
                  </div>
                )}
              </div>
            );
          })}
        </div>
      </main>

      {/* Add Adapter Modal */}
      {showAddModal && (
        <div className="fixed inset-0 z-50 overflow-y-auto bg-slate-900/60 backdrop-blur-xs flex items-center justify-center p-4">
          <div className="bg-white rounded-2xl shadow-xl max-w-md w-full overflow-hidden border border-slate-200 flex flex-col">
            <div className="px-6 py-4 bg-slate-900 text-white flex items-center justify-between">
              <h3 className="text-base font-bold">Register IoT Platform Adapter</h3>
              <button onClick={() => setShowAddModal(false)} className="text-slate-400 hover:text-white">✕</button>
            </div>

            <form onSubmit={handleCreateAdapter} className="p-6 space-y-4 text-xs">
              <div>
                <label className="block font-semibold text-slate-700 mb-1">Adapter Name</label>
                <input
                  type="text"
                  required
                  value={newAdapter.name}
                  onChange={(e) => setNewAdapter({ ...newAdapter, name: e.target.value })}
                  placeholder="e.g. AWS IoT SiteWise Gateway - Section 4"
                  className="w-full text-xs p-2.5 bg-slate-50 border border-slate-300 rounded-lg"
                />
              </div>

              <div>
                <label className="block font-semibold text-slate-700 mb-1">Platform Protocol</label>
                <select
                  value={newAdapter.protocol}
                  onChange={(e) => setNewAdapter({ ...newAdapter, protocol: e.target.value })}
                  className="w-full text-xs p-2.5 bg-slate-50 border border-slate-300 rounded-lg"
                >
                  <option value="OPC-UA">OPC-UA (IEC 62541)</option>
                  <option value="MQTT">MQTT Edge Broker (v3.1.1 / v5.0)</option>
                  <option value="Modbus TCP">Modbus TCP</option>
                  <option value="AWS IoT SiteWise">AWS IoT SiteWise</option>
                  <option value="Azure IoT Hub">Azure IoT Hub</option>
                  <option value="PTC ThingWorx">PTC ThingWorx</option>
                </select>
              </div>

              <div>
                <label className="block font-semibold text-slate-700 mb-1">Endpoint URI / Gateway Host</label>
                <input
                  type="text"
                  required
                  value={newAdapter.endpoint}
                  onChange={(e) => setNewAdapter({ ...newAdapter, endpoint: e.target.value })}
                  placeholder="opc.tcp://10.240.10.50:4840 or tls://broker.internal:8883"
                  className="w-full text-xs p-2.5 bg-slate-50 border border-slate-300 rounded-lg font-mono"
                />
              </div>

              <div className="grid grid-cols-2 gap-3">
                <div>
                  <label className="block font-semibold text-slate-700 mb-1">Poll Interval (sec)</label>
                  <input
                    type="number"
                    min="5"
                    max="300"
                    value={newAdapter.interval}
                    onChange={(e) => setNewAdapter({ ...newAdapter, interval: Number(e.target.value) })}
                    className="w-full text-xs p-2.5 bg-slate-50 border border-slate-300 rounded-lg"
                  />
                </div>
                <div>
                  <label className="block font-semibold text-slate-700 mb-1">Target Device IDs</label>
                  <input
                    type="text"
                    value={newAdapter.devices}
                    onChange={(e) => setNewAdapter({ ...newAdapter, devices: e.target.value })}
                    placeholder="CNC-MILL-01, PUMP-04"
                    className="w-full text-xs p-2.5 bg-slate-50 border border-slate-300 rounded-lg font-mono"
                  />
                </div>
              </div>

              <div className="pt-2 flex justify-end gap-2">
                <button
                  type="button"
                  onClick={() => setShowAddModal(false)}
                  className="px-4 py-2 text-xs font-semibold text-slate-700 bg-white border border-slate-300 rounded-lg hover:bg-slate-50"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  className="px-4 py-2 text-xs font-semibold text-white bg-purple-600 hover:bg-purple-700 rounded-lg shadow-sm"
                >
                  Register Adapter
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
}
