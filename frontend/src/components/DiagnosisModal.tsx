"use client";

import React, { useState } from "react";
import { 
  X, 
  ShieldAlert, 
  CheckCircle2, 
  Edit3, 
  XCircle, 
  HelpCircle, 
  AlertTriangle, 
  Shield, 
  Check, 
  PlusCircle, 
  Clock 
} from "lucide-react";
import { api } from "@/lib/api";
import toast from "react-hot-toast";

export interface RecommendedActionItem {
  action: string;
  priority: string;
  rationale: string;
  safety_note?: string;
}

export interface DiagnosisData {
  diagnosis_id: string;
  device_id: string;
  device_name: string;
  timestamp_utc: string;
  likely_fault: string;
  severity: string;
  confidence: number;
  evidence: string[];
  affected_time_window: string;
  alternative_explanations: string[];
  recommended_actions: RecommendedActionItem[];
  safety_notes: string[];
  needs_human_review: boolean;
  status: string;
  engineer_feedback?: string;
  reviewed_by?: string;
  reviewed_at_utc?: string;
  created_task_id?: string;
  model_used?: string;
}

interface DiagnosisModalProps {
  diagnosis: DiagnosisData | null;
  onClose: () => void;
  onRefresh: () => void;
  userRole?: string;
}

export const DiagnosisModal: React.FC<DiagnosisModalProps> = ({
  diagnosis,
  onClose,
  onRefresh,
  userRole = "MAINTENANCE_ENGINEER",
}) => {
  const [isEditing, setIsEditing] = useState(false);
  const [editedFault, setEditedFault] = useState("");
  const [engineerNotes, setEngineerNotes] = useState("");
  const [submitting, setSubmitting] = useState(false);
  const [creatingTask, setCreatingTask] = useState(false);

  // Initialize edit fields when diagnosis loads
  React.useEffect(() => {
    if (diagnosis) {
      setEditedFault(diagnosis.likely_fault);
      setEngineerNotes(diagnosis.engineer_feedback || "");
      setIsEditing(false);
    }
  }, [diagnosis]);

  if (!diagnosis) return null;

  const isEngineerOrAdmin = userRole === "MAINTENANCE_ENGINEER" || userRole === "ADMINISTRATOR";
  const isApproved = diagnosis.status === "APPROVED" || diagnosis.status === "EDITED";
  const hasTask = Boolean(diagnosis.created_task_id);

  const handleReviewAction = async (action: "APPROVE" | "EDIT" | "REJECT" | "REQUEST_MORE_DATA") => {
    setSubmitting(true);
    try {
      await api.post(`/api/v1/diagnoses/${diagnosis.diagnosis_id}/review`, {
        action: action,
        edited_fault: isEditing ? editedFault : undefined,
        engineer_notes: engineerNotes,
      });
      toast.success(`Diagnosis marked as ${action}`);
      setIsEditing(false);
      onRefresh();
    } catch (err: any) {
      const msg = err.response?.data?.detail || "Failed to submit review";
      toast.error(msg);
    } finally {
      setSubmitting(false);
    }
  };

  const handleCreateTask = async () => {
    setCreatingTask(true);
    try {
      const primaryAction = diagnosis.recommended_actions[0]?.action || "Perform diagnostic inspection";
      const priority = diagnosis.severity === "CRITICAL" ? "CRITICAL" : "HIGH";
      
      const res = await api.post("/api/v1/tasks", {
        device_id: diagnosis.device_id,
        diagnosis_id: diagnosis.diagnosis_id,
        title: `Work Order: ${diagnosis.likely_fault}`,
        priority: priority,
        action: primaryAction,
        assignee: "Dave Miller (Senior Tech)",
        due_date: new Date(Date.now() + 86400000 * 2).toISOString(),
        idempotency_key: `IDEM-${diagnosis.diagnosis_id}`,
      });
      toast.success(`Maintenance Task created: ${res.data.task_id}`);
      onRefresh();
    } catch (err: any) {
      const msg = err.response?.data?.detail || "Failed to create task";
      toast.error(msg);
    } finally {
      setCreatingTask(false);
    }
  };

  const sevColor = {
    CRITICAL: "bg-red-100 text-red-800 border-red-200",
    WARNING: "bg-amber-100 text-amber-800 border-amber-200",
    LOW: "bg-slate-100 text-slate-800 border-slate-200",
    MEDIUM: "bg-blue-100 text-blue-800 border-blue-200",
  }[diagnosis.severity] || "bg-slate-100 text-slate-800 border-slate-200";

  return (
    <div className="fixed inset-0 z-50 overflow-y-auto bg-slate-900/60 backdrop-blur-xs flex items-center justify-center p-4">
      <div className="bg-white rounded-2xl shadow-2xl max-w-3xl w-full overflow-hidden border border-slate-200 flex flex-col max-h-[90vh]">
        {/* Header */}
        <div className="px-6 py-4 bg-slate-900 text-white flex items-center justify-between border-b border-slate-800">
          <div className="flex items-center gap-3">
            <div className="w-9 h-9 rounded-xl bg-blue-600/30 border border-blue-500/40 flex items-center justify-center text-blue-400">
              <ShieldAlert className="w-5 h-5" />
            </div>
            <div>
              <div className="flex items-center gap-2">
                <h3 className="text-base font-bold text-white">Diagnostic Decision-Support Review</h3>
                <span className={`text-[10px] px-2 py-0.5 rounded-full font-bold uppercase border ${sevColor}`}>
                  {diagnosis.severity}
                </span>
              </div>
              <p className="text-xs text-slate-400">
                {diagnosis.device_name} ({diagnosis.device_id}) • ID: {diagnosis.diagnosis_id}
              </p>
            </div>
          </div>
          <button
            onClick={onClose}
            className="text-slate-400 hover:text-white p-1 rounded-lg hover:bg-slate-800 transition-colors"
          >
            <X className="w-5 h-5" />
          </button>
        </div>

        {/* Advisory Banner (MANDATORY REQUIREMENT) */}
        <div className="bg-amber-50 border-b border-amber-200 px-6 py-2.5 flex items-center gap-3 text-xs text-amber-900">
          <AlertTriangle className="w-4 h-4 text-amber-600 shrink-0" />
          <div>
            <span className="font-semibold">ADVISORY DECISION-SUPPORT NOTICE:</span> Generative AI outputs are advisory suggestions grounded on sensor telemetry. Human engineer authorization is required before generating maintenance tasks. This system must not execute direct equipment commands.
          </div>
        </div>

        {/* Modal Scrollable Body */}
        <div className="p-6 overflow-y-auto space-y-5 text-sm custom-scrollbar">
          {/* Likely Fault Box */}
          <div className="bg-slate-50 border border-slate-200 rounded-xl p-4">
            <div className="flex items-center justify-between mb-2">
              <span className="text-xs font-semibold text-slate-500 uppercase tracking-wider">
                Likely Equipment Fault & Root Cause
              </span>
              <div className="flex items-center gap-2">
                <span className="text-xs font-bold text-emerald-700 bg-emerald-100 px-2 py-0.5 rounded-md">
                  Confidence: {(diagnosis.confidence * 100).toFixed(0)}%
                </span>
                {isEngineerOrAdmin && !isApproved && (
                  <button
                    onClick={() => setIsEditing(!isEditing)}
                    className="text-xs text-blue-600 hover:text-blue-800 flex items-center gap-1 font-medium"
                  >
                    <Edit3 className="w-3.5 h-3.5" />
                    {isEditing ? "Cancel Edit" : "Edit Diagnosis"}
                  </button>
                )}
              </div>
            </div>

            {isEditing ? (
              <textarea
                value={editedFault}
                onChange={(e) => setEditedFault(e.target.value)}
                className="w-full text-sm font-semibold text-slate-900 bg-white border border-blue-400 rounded-lg p-2.5 focus:outline-hidden focus:ring-2 focus:ring-blue-500"
                rows={2}
              />
            ) : (
              <h4 className="text-base font-bold text-slate-900 leading-snug">
                {diagnosis.likely_fault}
              </h4>
            )}

            <div className="mt-2 flex items-center gap-4 text-xs text-slate-500">
              <span className="flex items-center gap-1">
                <Clock className="w-3.5 h-3.5 text-slate-400" />
                Time Window: {diagnosis.affected_time_window}
              </span>
              <span>Model: <span className="font-mono text-slate-700">{diagnosis.model_used || "azure/gpt-4o"}</span></span>
            </div>
          </div>

          {/* Sensor Evidence List */}
          <div>
            <h5 className="text-xs font-bold text-slate-700 uppercase tracking-wider mb-2">
              Sensor Evidence Chain & Threshold Deviations
            </h5>
            <ul className="space-y-1.5">
              {diagnosis.evidence.map((ev, i) => (
                <li key={i} className="flex items-start gap-2 text-xs bg-slate-50 p-2.5 rounded-lg border border-slate-200/80">
                  <Check className="w-4 h-4 text-emerald-600 shrink-0 mt-0.5" />
                  <span className="text-slate-800">{ev}</span>
                </li>
              ))}
            </ul>
          </div>

          {/* Alternative Explanations */}
          {diagnosis.alternative_explanations.length > 0 && (
            <div>
              <h5 className="text-xs font-bold text-slate-700 uppercase tracking-wider mb-2">
                Alternative Hypotheses & Telemetry Caveats
              </h5>
              <div className="bg-slate-50 rounded-lg p-3 border border-slate-200/80 space-y-1">
                {diagnosis.alternative_explanations.map((alt, i) => (
                  <div key={i} className="text-xs text-slate-600 flex items-start gap-2">
                    <span className="text-slate-400 font-bold">•</span>
                    <span>{alt}</span>
                  </div>
                ))}
              </div>
            </div>
          )}

          {/* Actionable Recommendations */}
          <div>
            <h5 className="text-xs font-bold text-slate-700 uppercase tracking-wider mb-2">
              Actionable Maintenance Recommendations
            </h5>
            <div className="space-y-2">
              {diagnosis.recommended_actions.map((act, i) => (
                <div key={i} className="border border-slate-200 rounded-xl p-3.5 bg-white shadow-2xs">
                  <div className="flex items-center justify-between gap-2">
                    <span className="text-xs font-bold text-slate-900">{act.action}</span>
                    <span className={`text-[10px] font-bold px-2 py-0.5 rounded uppercase ${
                      act.priority === "CRITICAL" ? "bg-red-100 text-red-700" : "bg-blue-100 text-blue-700"
                    }`}>
                      {act.priority}
                    </span>
                  </div>
                  <p className="text-xs text-slate-600 mt-1"><span className="font-semibold text-slate-700">Rationale:</span> {act.rationale}</p>
                  {act.safety_note && (
                    <div className="mt-2 text-[11px] bg-red-50 text-red-800 p-2 rounded-md border border-red-200/60 flex items-center gap-1.5">
                      <Shield className="w-3.5 h-3.5 text-red-600 shrink-0" />
                      <span>{act.safety_note}</span>
                    </div>
                  )}
                </div>
              ))}
            </div>
          </div>

          {/* Plant Safety Lockout Notes */}
          {diagnosis.safety_notes.length > 0 && (
            <div className="bg-red-50/70 border border-red-200 rounded-xl p-3.5">
              <h5 className="text-xs font-bold text-red-900 uppercase tracking-wider flex items-center gap-1.5 mb-2">
                <Shield className="w-4 h-4 text-red-600" />
                OSHA LOTO Lockout / Tagout Safety Protocols
              </h5>
              <ul className="text-xs text-red-800 space-y-1 list-disc list-inside">
                {diagnosis.safety_notes.map((sn, i) => (
                  <li key={i}>{sn}</li>
                ))}
              </ul>
            </div>
          )}

          {/* Engineer Review Feedback Section */}
          <div className="bg-slate-50 border border-slate-200 rounded-xl p-4">
            <h5 className="text-xs font-bold text-slate-700 uppercase tracking-wider mb-2">
              Maintenance Engineer Review Decision
            </h5>
            <div className="flex items-center gap-2 mb-2">
              <span className="text-xs text-slate-500">Current Status:</span>
              <span className={`text-xs font-bold px-2.5 py-0.5 rounded-full ${
                diagnosis.status === "APPROVED" || diagnosis.status === "EDITED"
                  ? "bg-emerald-100 text-emerald-800"
                  : diagnosis.status === "REJECTED"
                  ? "bg-red-100 text-red-800"
                  : "bg-amber-100 text-amber-800"
              }`}>
                {diagnosis.status.replace("_", " ")}
              </span>
              {diagnosis.reviewed_by && (
                <span className="text-xs text-slate-400">
                  by {diagnosis.reviewed_by} @ {diagnosis.reviewed_at_utc?.slice(0, 16)} UTC
                </span>
              )}
            </div>

            {isEngineerOrAdmin ? (
              <div>
                <label className="block text-xs font-medium text-slate-600 mb-1">
                  Engineer Technical Notes / Feedback:
                </label>
                <textarea
                  value={engineerNotes}
                  onChange={(e) => setEngineerNotes(e.target.value)}
                  placeholder="Record verification measurements (e.g. vibration spectrogram frequency, acoustic ultrasound test, thermal camera inspection)..."
                  className="w-full text-xs bg-white border border-slate-300 rounded-lg p-2.5 focus:outline-hidden focus:ring-2 focus:ring-blue-500"
                  rows={2}
                />
              </div>
            ) : (
              <p className="text-xs text-slate-600 italic">
                {diagnosis.engineer_feedback || "No notes recorded yet. Only maintenance engineers may approve diagnoses."}
              </p>
            )}
          </div>
        </div>

        {/* Modal Footer / Actions */}
        <div className="px-6 py-4 bg-slate-50 border-t border-slate-200 flex flex-wrap items-center justify-between gap-3">
          <div className="text-xs text-slate-500">
            {hasTask ? (
              <span className="font-semibold text-emerald-700 flex items-center gap-1">
                <CheckCircle2 className="w-4 h-4" /> Linked to Task: {diagnosis.created_task_id}
              </span>
            ) : isApproved ? (
              <span className="text-blue-700 font-medium">Ready to create maintenance task</span>
            ) : (
              <span>Pending engineer sign-off</span>
            )}
          </div>

          <div className="flex items-center gap-2">
            {isEngineerOrAdmin && (
              <>
                {!isApproved ? (
                  <>
                    <button
                      onClick={() => handleReviewAction("REJECT")}
                      disabled={submitting}
                      className="px-3 py-2 text-xs font-semibold text-red-700 bg-red-100 hover:bg-red-200 rounded-lg transition-colors"
                    >
                      Reject
                    </button>
                    <button
                      onClick={() => handleReviewAction("REQUEST_MORE_DATA")}
                      disabled={submitting}
                      className="px-3 py-2 text-xs font-semibold text-slate-700 bg-slate-200 hover:bg-slate-300 rounded-lg transition-colors"
                    >
                      Request More Data
                    </button>
                    <button
                      onClick={() => handleReviewAction(isEditing ? "EDIT" : "APPROVE")}
                      disabled={submitting}
                      className="px-4 py-2 text-xs font-semibold text-white bg-emerald-600 hover:bg-emerald-700 rounded-lg shadow-sm transition-colors flex items-center gap-1.5"
                    >
                      <CheckCircle2 className="w-4 h-4" />
                      {isEditing ? "Approve Edited Diagnosis" : "Approve Diagnosis"}
                    </button>
                  </>
                ) : !hasTask ? (
                  <button
                    onClick={handleCreateTask}
                    disabled={creatingTask}
                    className="px-4 py-2 text-xs font-semibold text-white bg-blue-600 hover:bg-blue-700 rounded-lg shadow-sm transition-colors flex items-center gap-1.5"
                  >
                    <PlusCircle className="w-4 h-4" />
                    {creatingTask ? "Creating Task..." : "Create Maintenance Task"}
                  </button>
                ) : (
                  <button
                    onClick={onClose}
                    className="px-4 py-2 text-xs font-semibold text-slate-700 bg-slate-200 hover:bg-slate-300 rounded-lg transition-colors"
                  >
                    Close
                  </button>
                )}
              </>
            )}

            {!isEngineerOrAdmin && (
              <button
                onClick={onClose}
                className="px-4 py-2 text-xs font-semibold text-slate-700 bg-slate-200 hover:bg-slate-300 rounded-lg transition-colors"
              >
                Close View
              </button>
            )}
          </div>
        </div>
      </div>
    </div>
  );
};
