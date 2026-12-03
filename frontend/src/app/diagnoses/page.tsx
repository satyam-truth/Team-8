"use client";

import React, { useState, useEffect, useCallback } from "react";
import Link from "next/link";
import { Navbar } from "@/components/Navbar";
import { DiagnosisModal, DiagnosisData } from "@/components/DiagnosisModal";
import { api } from "@/lib/api";
import { useAuthStore } from "@/lib/authStore";
import { 
  ShieldAlert, 
  AlertTriangle, 
  CheckCircle2, 
  Clock, 
  Sparkles, 
  Filter, 
  ArrowRight, 
  RefreshCw, 
  FileText, 
  Check, 
  PlusCircle 
} from "lucide-react";
import toast from "react-hot-toast";

export default function DiagnosesReviewPage() {
  const { user, hydrate, hydrated } = useAuthStore();
  const [diagnoses, setDiagnoses] = useState<DiagnosisData[]>([]);
  const [loading, setLoading] = useState(true);
  const [selectedDiagnosis, setSelectedDiagnosis] = useState<DiagnosisData | null>(null);
  const [statusFilter, setStatusFilter] = useState("");

  useEffect(() => {
    hydrate();
  }, [hydrate]);

  const loadDiagnoses = useCallback(async () => {
    setLoading(true);
    try {
      const res = await api.get("/api/v1/diagnoses");
      setDiagnoses(res.data);
    } catch (err: any) {
      toast.error("Failed to load diagnoses");
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    if (hydrated) {
      loadDiagnoses();
    }
  }, [hydrated, loadDiagnoses]);

  const filteredDiagnoses = statusFilter
    ? diagnoses.filter((d) => d.status === statusFilter)
    : diagnoses;

  return (
    <div className="min-h-screen bg-slate-50 flex flex-col">
      <Navbar />

      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-6 flex-1 w-full space-y-6">
        {/* Header */}
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 pb-2 border-b border-slate-200">
          <div>
            <div className="flex items-center gap-2">
              <h1 className="text-xl sm:text-2xl font-bold tracking-tight text-slate-900">
                AI Diagnostic Reviews & Root Cause Analysis
              </h1>
              <span className="text-xs px-2.5 py-0.5 rounded-full bg-blue-100 text-blue-800 font-semibold border border-blue-200">
                Decision Support
              </span>
            </div>
            <p className="text-xs text-slate-500 mt-1">
              Multi-Shot LLM diagnostic reasoning grounded on sensor evidence & ChromaDB historical incidents.
            </p>
          </div>

          <div className="flex items-center gap-2">
            <button
              onClick={() => loadDiagnoses()}
              disabled={loading}
              className="px-3.5 py-2 text-xs font-semibold text-slate-700 bg-white border border-slate-300 rounded-lg shadow-2xs hover:bg-slate-50 transition-colors flex items-center gap-1.5"
            >
              <RefreshCw className={`w-3.5 h-3.5 ${loading ? "animate-spin text-blue-600" : ""}`} />
              <span>Refresh</span>
            </button>
          </div>
        </div>

        {/* Mandatory Advisory Notice */}
        <div className="bg-amber-50/80 border border-amber-200 rounded-xl p-4 flex items-start gap-3 text-xs text-amber-900">
          <AlertTriangle className="w-5 h-5 text-amber-600 shrink-0 mt-0.5" />
          <div className="space-y-1">
            <h4 className="font-bold">ADVISORY DECISION-SUPPORT WORKFLOW</h4>
            <p className="text-amber-800 text-[11px] leading-relaxed">
              Every diagnosis produced by the GenAI diagnostic agent is strictly advisory and grounded on IoT anomaly evidence. Maintenance engineers must review, edit, approve, or reject recommendations before any physical work order task can be scheduled or dispatched.
            </p>
          </div>
        </div>

        {/* Filter Toolbar */}
        <div className="flex items-center justify-between bg-white p-3.5 rounded-xl border border-slate-200 shadow-2xs">
          <div className="flex items-center gap-2">
            <span className="text-xs font-semibold text-slate-500">Filter Status:</span>
            <select
              value={statusFilter}
              onChange={(e) => setStatusFilter(e.target.value)}
              className="text-xs bg-slate-50 border border-slate-200 rounded-lg px-2.5 py-1.5 text-slate-700"
            >
              <option value="">All Statuses ({diagnoses.length})</option>
              <option value="PENDING_REVIEW">Pending Review</option>
              <option value="APPROVED">Approved</option>
              <option value="EDITED">Edited</option>
              <option value="REJECTED">Rejected</option>
              <option value="MORE_DATA_REQUESTED">More Data Requested</option>
            </select>
          </div>
          <span className="text-xs text-slate-400">
            Showing {filteredDiagnoses.length} diagnostic assessments
          </span>
        </div>

        {/* Diagnoses Card List */}
        <div className="space-y-4">
          {loading ? (
            <div className="text-center py-16 text-slate-400 text-sm">
              <RefreshCw className="w-6 h-6 animate-spin text-blue-600 mx-auto mb-2" />
              Loading diagnoses...
            </div>
          ) : filteredDiagnoses.length === 0 ? (
            <div className="text-center py-16 bg-white rounded-xl border border-slate-200 p-8 text-slate-400">
              <FileText className="w-10 h-10 stroke-1 mx-auto mb-2 text-slate-300" />
              <h4 className="font-semibold text-slate-700 text-sm">No diagnostic records match current filter</h4>
              <p className="text-xs text-slate-400 mt-1">
                Trigger a diagnosis from any device detail view or adjust your filter dropdown.
              </p>
            </div>
          ) : (
            filteredDiagnoses.map((diag) => {
              const isApproved = diag.status === "APPROVED" || diag.status === "EDITED";
              const sevBadge = {
                CRITICAL: "bg-red-100 text-red-800 border-red-200",
                WARNING: "bg-amber-100 text-amber-800 border-amber-200",
                MEDIUM: "bg-blue-100 text-blue-800 border-blue-200",
                LOW: "bg-slate-100 text-slate-800 border-slate-200",
              }[diag.severity] || "bg-slate-100 text-slate-800";

              return (
                <div
                  key={diag.diagnosis_id}
                  className="bg-white rounded-xl border border-slate-200 shadow-xs hover:shadow-md transition-all p-5 flex flex-col md:flex-row items-start md:items-center justify-between gap-4"
                >
                  <div className="space-y-2 flex-1">
                    <div className="flex flex-wrap items-center gap-2">
                      <span className={`text-[10px] font-bold px-2 py-0.5 rounded-full uppercase border ${sevBadge}`}>
                        {diag.severity}
                      </span>
                      <span className="font-mono text-xs font-bold text-slate-900">
                        {diag.device_id}
                      </span>
                      <span className="text-slate-400 text-xs">•</span>
                      <span className="text-xs text-slate-600 font-medium">
                        {diag.device_name}
                      </span>
                      <span className="text-slate-400 text-xs">•</span>
                      <span className="text-xs font-bold text-emerald-700 bg-emerald-50 px-2 py-0.5 rounded border border-emerald-200/60">
                        Confidence: {(diag.confidence * 100).toFixed(0)}%
                      </span>
                    </div>

                    <h3 className="text-base font-bold text-slate-900">
                      {diag.likely_fault}
                    </h3>

                    {/* Sensor Evidence Snippets */}
                    <div className="flex flex-wrap gap-1.5 pt-1">
                      {diag.evidence.slice(0, 3).map((ev, i) => (
                        <span key={i} className="text-[11px] bg-slate-100 text-slate-700 px-2 py-0.5 rounded font-mono">
                          {ev}
                        </span>
                      ))}
                      {diag.evidence.length > 3 && (
                        <span className="text-[11px] text-slate-400 px-1 py-0.5">
                          +{diag.evidence.length - 3} more indicators
                        </span>
                      )}
                    </div>

                    <div className="text-[11px] text-slate-400 flex items-center gap-3 pt-1">
                      <span>ID: <code className="font-mono">{diag.diagnosis_id}</code></span>
                      <span>Recorded: {diag.timestamp_utc?.slice(0, 16)} UTC</span>
                      {diag.reviewed_by && (
                        <span className="text-emerald-700 font-medium">
                          Reviewed by {diag.reviewed_by}
                        </span>
                      )}
                    </div>
                  </div>

                  {/* Actions column */}
                  <div className="flex flex-col sm:flex-row md:flex-col items-end gap-2 shrink-0 w-full sm:w-auto">
                    <span className={`text-xs font-bold px-3 py-1 rounded-full uppercase self-start sm:self-auto ${
                      isApproved
                        ? "bg-emerald-100 text-emerald-800"
                        : diag.status === "REJECTED"
                        ? "bg-red-100 text-red-800"
                        : "bg-amber-100 text-amber-800"
                    }`}>
                      {diag.status.replace("_", " ")}
                    </span>

                    <button
                      onClick={() => setSelectedDiagnosis(diag)}
                      className="w-full sm:w-auto px-4 py-2 text-xs font-semibold text-blue-600 hover:text-white hover:bg-blue-600 border border-blue-200 rounded-lg shadow-2xs transition-colors flex items-center justify-center gap-1.5"
                    >
                      <span>Review Details</span>
                      <ArrowRight className="w-3.5 h-3.5" />
                    </button>
                  </div>
                </div>
              );
            })
          )}
        </div>
      </main>

      {/* Review Modal */}
      <DiagnosisModal
        diagnosis={selectedDiagnosis}
        onClose={() => setSelectedDiagnosis(null)}
        onRefresh={() => {
          setSelectedDiagnosis(null);
          loadDiagnoses();
        }}
        userRole={user?.role}
      />
    </div>
  );
}
