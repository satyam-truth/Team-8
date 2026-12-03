"use client";

import React, { useState, useEffect, useCallback } from "react";
import { Navbar } from "@/components/Navbar";
import { api } from "@/lib/api";
import { useAuthStore } from "@/lib/authStore";
import { 
  ClipboardList, 
  PlusCircle, 
  CheckCircle2, 
  Clock, 
  User, 
  AlertCircle, 
  Filter, 
  RefreshCw, 
  ArrowRight, 
  Calendar, 
  ShieldAlert,
  Edit,
  Check
} from "lucide-react";
import toast from "react-hot-toast";

interface MaintenanceTaskItem {
  task_id: string;
  diagnosis_id?: string | null;
  device_id: string;
  title: string;
  priority: string;
  action: string;
  status: string; // OPEN, IN_PROGRESS, RESOLVED, CLOSED
  assignee: string;
  due_date: string;
  created_at_utc: string;
  closed_at_utc?: string | null;
  resolution_notes?: string | null;
}

export default function MaintenanceTasksPage() {
  const { user, hydrate, hydrated } = useAuthStore();
  const [tasks, setTasks] = useState<MaintenanceTaskItem[]>([]);
  const [loading, setLoading] = useState(true);
  const [statusFilter, setStatusFilter] = useState("");
  const [selectedTask, setSelectedTask] = useState<MaintenanceTaskItem | null>(null);
  const [editStatus, setEditStatus] = useState("");
  const [editAssignee, setEditAssignee] = useState("");
  const [editNotes, setEditNotes] = useState("");
  const [updating, setUpdating] = useState(false);

  useEffect(() => {
    hydrate();
  }, [hydrate]);

  const loadTasks = useCallback(async () => {
    setLoading(true);
    try {
      const res = await api.get("/api/v1/tasks");
      setTasks(res.data.tasks);
    } catch (err: any) {
      toast.error("Failed to load maintenance tasks");
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    if (hydrated) {
      loadTasks();
    }
  }, [hydrated, loadTasks]);

  const handleUpdateTask = async () => {
    if (!selectedTask) return;
    setUpdating(true);
    try {
      await api.patch(`/api/v1/tasks/${selectedTask.task_id}`, {
        status: editStatus,
        assignee: editAssignee,
        resolution_notes: editNotes,
      });
      toast.success(`Task ${selectedTask.task_id} updated!`);
      setSelectedTask(null);
      loadTasks();
    } catch (err: any) {
      const msg = err.response?.data?.detail || "Failed to update task";
      toast.error(msg);
    } finally {
      setUpdating(false);
    }
  };

  const openEditModal = (task: MaintenanceTaskItem) => {
    setSelectedTask(task);
    setEditStatus(task.status);
    setEditAssignee(task.assignee);
    setEditNotes(task.resolution_notes || "");
  };

  const isEngineerOrAdmin = user?.role === "MAINTENANCE_ENGINEER" || user?.role === "ADMINISTRATOR";

  const filteredTasks = statusFilter ? tasks.filter((t) => t.status === statusFilter) : tasks;

  // Board columns
  const columns = [
    { title: "Open Backlog", status: "OPEN", color: "border-blue-500" },
    { title: "In Progress", status: "IN_PROGRESS", color: "border-amber-500" },
    { title: "Resolved / Verifying", status: "RESOLVED", color: "border-emerald-500" },
    { title: "Closed", status: "CLOSED", color: "border-slate-400" },
  ];

  return (
    <div className="min-h-screen bg-slate-50 flex flex-col">
      <Navbar />

      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-6 flex-1 w-full space-y-6">
        {/* Title Header */}
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 pb-2 border-b border-slate-200">
          <div>
            <div className="flex items-center gap-2">
              <h1 className="text-xl sm:text-2xl font-bold tracking-tight text-slate-900">
                Maintenance Task & Work Order Tracking
              </h1>
              <span className="text-xs px-2.5 py-0.5 rounded-full bg-blue-100 text-blue-800 font-semibold border border-blue-200">
                Audited Workflows
              </span>
            </div>
            <p className="text-xs text-slate-500 mt-1">
              Track work orders originating from approved AI diagnoses, assign technician resources, and close out verified repairs.
            </p>
          </div>

          <div className="flex items-center gap-2">
            <button
              onClick={() => loadTasks()}
              disabled={loading}
              className="px-3.5 py-2 text-xs font-semibold text-slate-700 bg-white border border-slate-300 rounded-lg shadow-2xs hover:bg-slate-50 transition-colors flex items-center gap-1.5"
            >
              <RefreshCw className={`w-3.5 h-3.5 ${loading ? "animate-spin text-blue-600" : ""}`} />
              <span>Refresh Tasks</span>
            </button>
          </div>
        </div>

        {/* Kanban Board View */}
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
          {columns.map((col) => {
            const colTasks = tasks.filter((t) => t.status === col.status);
            return (
              <div key={col.status} className="bg-slate-100/70 rounded-xl p-3 border border-slate-200 flex flex-col min-h-[500px]">
                {/* Column Header */}
                <div className={`flex items-center justify-between pb-2 mb-3 border-b-2 ${col.color}`}>
                  <h3 className="text-xs font-bold text-slate-700 uppercase tracking-wider">
                    {col.title}
                  </h3>
                  <span className="text-xs font-bold bg-white text-slate-700 px-2 py-0.5 rounded-full shadow-2xs">
                    {colTasks.length}
                  </span>
                </div>

                {/* Column Tasks */}
                <div className="space-y-3 flex-1 overflow-y-auto custom-scrollbar">
                  {colTasks.length === 0 ? (
                    <div className="text-center py-12 text-slate-400 text-xs italic">
                      No tasks in this lane
                    </div>
                  ) : (
                    colTasks.map((t) => {
                      const prioBadge = {
                        CRITICAL: "bg-red-100 text-red-800 border-red-200",
                        HIGH: "bg-amber-100 text-amber-800 border-amber-200",
                        MEDIUM: "bg-blue-100 text-blue-800 border-blue-200",
                        LOW: "bg-slate-100 text-slate-800 border-slate-200",
                      }[t.priority] || "bg-slate-100 text-slate-800";

                      return (
                        <div
                          key={t.task_id}
                          className="bg-white p-3.5 rounded-xl border border-slate-200/90 shadow-2xs hover:shadow-sm transition-all space-y-2 text-xs"
                        >
                          <div className="flex items-center justify-between">
                            <span className="font-mono font-bold text-blue-700">{t.task_id}</span>
                            <span className={`text-[10px] font-bold px-1.5 py-0.5 rounded uppercase border ${prioBadge}`}>
                              {t.priority}
                            </span>
                          </div>

                          <h4 className="font-bold text-slate-900 leading-snug line-clamp-2">
                            {t.title}
                          </h4>

                          <p className="text-[11px] text-slate-600 line-clamp-2">
                            {t.action}
                          </p>

                          <div className="pt-2 border-t border-slate-100 flex flex-col gap-1 text-[11px] text-slate-500">
                            <div className="flex items-center justify-between">
                              <span className="font-semibold text-slate-700">{t.device_id}</span>
                              <span className="flex items-center gap-1 font-mono text-[10px] text-slate-400">
                                <Calendar className="w-3 h-3" /> Due {t.due_date?.slice(5, 10)}
                              </span>
                            </div>
                            <div className="flex items-center gap-1 text-slate-600">
                              <User className="w-3 h-3 text-slate-400" />
                              <span className="truncate">{t.assignee}</span>
                            </div>
                          </div>

                          {isEngineerOrAdmin && (
                            <button
                              onClick={() => openEditModal(t)}
                              className="w-full mt-2 py-1.5 px-2 bg-slate-50 hover:bg-blue-50 text-slate-700 hover:text-blue-700 rounded-lg border border-slate-200 font-semibold text-[11px] transition-colors flex items-center justify-center gap-1"
                            >
                              <Edit className="w-3 h-3" />
                              <span>Update Task / Status</span>
                            </button>
                          )}
                        </div>
                      );
                    })
                  )}
                </div>
              </div>
            );
          })}
        </div>
      </main>

      {/* Task Edit / Status Transition Modal */}
      {selectedTask && (
        <div className="fixed inset-0 z-50 overflow-y-auto bg-slate-900/60 backdrop-blur-xs flex items-center justify-center p-4">
          <div className="bg-white rounded-2xl shadow-xl max-w-lg w-full overflow-hidden border border-slate-200 flex flex-col">
            <div className="px-6 py-4 bg-slate-900 text-white flex items-center justify-between">
              <div>
                <h3 className="text-base font-bold">Update Maintenance Task</h3>
                <p className="text-xs text-slate-400">{selectedTask.task_id} • {selectedTask.device_id}</p>
              </div>
              <button onClick={() => setSelectedTask(null)} className="text-slate-400 hover:text-white">✕</button>
            </div>

            <div className="p-6 space-y-4 text-xs">
              <div>
                <label className="block font-semibold text-slate-700 mb-1">Task Title</label>
                <div className="font-bold text-slate-900 text-sm">{selectedTask.title}</div>
              </div>

              <div>
                <label className="block font-semibold text-slate-700 mb-1">Status Workflow Stage</label>
                <select
                  value={editStatus}
                  onChange={(e) => setEditStatus(e.target.value)}
                  className="w-full text-xs p-2.5 bg-slate-50 border border-slate-300 rounded-lg text-slate-900 font-semibold"
                >
                  <option value="OPEN">OPEN (Backlog)</option>
                  <option value="IN_PROGRESS">IN_PROGRESS (Technician Dispatched)</option>
                  <option value="RESOLVED">RESOLVED (Repair Finished, Verifying)</option>
                  <option value="CLOSED">CLOSED (Sign-Off Complete)</option>
                </select>
              </div>

              <div>
                <label className="block font-semibold text-slate-700 mb-1">Assigned Maintenance Tech</label>
                <input
                  type="text"
                  value={editAssignee}
                  onChange={(e) => setEditAssignee(e.target.value)}
                  className="w-full text-xs p-2.5 bg-slate-50 border border-slate-300 rounded-lg text-slate-900"
                />
              </div>

              <div>
                <label className="block font-semibold text-slate-700 mb-1">Resolution & Completion Notes</label>
                <textarea
                  value={editNotes}
                  onChange={(e) => setEditNotes(e.target.value)}
                  placeholder="Record parts replaced, torque measurements, post-service baseline vibration levels..."
                  className="w-full text-xs p-2.5 bg-slate-50 border border-slate-300 rounded-lg text-slate-900"
                  rows={3}
                />
              </div>
            </div>

            <div className="px-6 py-3 bg-slate-50 border-t border-slate-200 flex justify-end gap-2">
              <button
                onClick={() => setSelectedTask(null)}
                className="px-4 py-2 text-xs font-semibold text-slate-700 bg-white border border-slate-300 rounded-lg hover:bg-slate-50"
              >
                Cancel
              </button>
              <button
                onClick={handleUpdateTask}
                disabled={updating}
                className="px-4 py-2 text-xs font-semibold text-white bg-blue-600 hover:bg-blue-700 rounded-lg shadow-sm"
              >
                {updating ? "Saving Changes..." : "Save Task Update"}
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
