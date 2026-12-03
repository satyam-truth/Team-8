"use client";

import React, { useState, useEffect } from "react";
import { useRouter } from "next/navigation";
import { useAuthStore } from "@/lib/authStore";
import { api } from "@/lib/api";
import { Cpu, ShieldCheck, ArrowRight, Lock, Mail, AlertCircle, Wrench, BarChart2, Server } from "lucide-react";
import toast from "react-hot-toast";

export default function LoginPage() {
  const router = useRouter();
  const { login, token, hydrated, hydrate } = useAuthStore();
  const [identifier, setIdentifier] = useState("");
  const [password, setPassword] = useState("");
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    hydrate();
  }, [hydrate]);

  useEffect(() => {
    if (hydrated && token) {
      router.push("/fleet");
    }
  }, [hydrated, token, router]);

  const handleLogin = async (e?: React.FormEvent) => {
    if (e) e.preventDefault();
    if (!identifier || !password) {
      toast.error("Please enter credentials");
      return;
    }

    setLoading(true);
    try {
      const res = await api.post("/api/v1/auth/login", {
        username_or_email: identifier.trim(),
        password: password.trim(),
      });
      const data = res.data;
      login(data.access_token, {
        user_id: data.user_id,
        email: data.email,
        role: data.role,
        full_name: data.full_name,
      });
      toast.success(`Welcome back, ${data.full_name}!`);
      router.push("/fleet");
    } catch (err: any) {
      const msg = err.response?.data?.detail || "Invalid credentials";
      toast.error(msg);
    } finally {
      setLoading(false);
    }
  };

  const fillDemoAccount = (email: string, pass: string = "test123") => {
    setIdentifier(email);
    setPassword(pass);
  };

  if (!hydrated) {
    return (
      <div className="min-h-screen flex items-center justify-center bg-slate-900 text-slate-400 text-sm">
        Initializing Antigravity IoT Portal...
      </div>
    );
  }

  return (
    <main className="min-h-screen bg-gradient-to-br from-slate-950 via-slate-900 to-slate-950 flex flex-col items-center justify-center p-4 sm:p-6">
      {/* Container */}
      <div className="w-full max-w-md bg-white rounded-2xl shadow-2xl border border-slate-200 overflow-hidden">
        {/* Header */}
        <div className="p-8 text-center bg-slate-900 text-white relative">
          <div className="inline-flex p-3 rounded-2xl bg-blue-600/30 border border-blue-500/40 text-blue-400 shadow-md mb-3">
            <Cpu className="w-8 h-8" />
          </div>
          <h1 className="text-xl font-bold tracking-tight text-white">Antigravity IoT Diagnostics</h1>
          <p className="text-xs text-slate-400 mt-1">
            Predictive Maintenance & Fault Decision-Support System
          </p>
          <div className="mt-3 inline-flex items-center gap-1.5 px-2.5 py-0.5 rounded-full bg-emerald-950/90 text-emerald-400 border border-emerald-800/80 text-[11px] font-medium">
            <span className="w-1.5 h-1.5 rounded-full bg-emerald-400 animate-pulse"></span>
            Telemetry & Multi-Shot AI Engine
          </div>
        </div>

        {/* Form Body */}
        <div className="p-6 sm:p-8 space-y-5">
          <form onSubmit={handleLogin} className="space-y-4">
            <div>
              <label className="block text-xs font-semibold text-slate-700 uppercase tracking-wider mb-1">
                Username or Email
              </label>
              <div className="relative">
                <Mail className="w-4 h-4 text-slate-400 absolute left-3 top-3 pointer-events-none" />
                <input
                  type="text"
                  value={identifier}
                  onChange={(e) => setIdentifier(e.target.value)}
                  placeholder="maintenance@example.ai"
                  className="w-full pl-9 pr-3 py-2.5 text-sm bg-slate-50 border border-slate-300 rounded-lg focus:outline-hidden focus:ring-2 focus:ring-blue-600 focus:bg-white text-slate-900"
                  required
                />
              </div>
            </div>

            <div>
              <label className="block text-xs font-semibold text-slate-700 uppercase tracking-wider mb-1">
                Password
              </label>
              <div className="relative">
                <Lock className="w-4 h-4 text-slate-400 absolute left-3 top-3 pointer-events-none" />
                <input
                  type="password"
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                  placeholder="••••••••"
                  className="w-full pl-9 pr-3 py-2.5 text-sm bg-slate-50 border border-slate-300 rounded-lg focus:outline-hidden focus:ring-2 focus:ring-blue-600 focus:bg-white text-slate-900"
                  required
                />
              </div>
            </div>

            <button
              type="submit"
              disabled={loading}
              className="w-full py-2.5 px-4 bg-blue-600 hover:bg-blue-700 text-white font-semibold text-sm rounded-lg shadow-sm hover:shadow-md transition-all flex items-center justify-center gap-2 disabled:opacity-50"
            >
              {loading ? (
                "Authenticating..."
              ) : (
                <>
                  <span>Sign In to Dashboard</span>
                  <ArrowRight className="w-4 h-4" />
                </>
              )}
            </button>
          </form>

          {/* Quick Demo Credentials Autofill */}
          <div className="pt-4 border-t border-slate-200">
            <span className="text-[11px] font-bold text-slate-500 uppercase tracking-wider block mb-2 text-center">
              One-Click Demo Logins
            </span>
            <div className="grid grid-cols-2 gap-2 text-xs">
              <button
                type="button"
                onClick={() => fillDemoAccount("maintenance@example.ai")}
                className="p-2 rounded-lg border border-slate-200 hover:border-blue-400 hover:bg-blue-50/60 text-left transition-colors flex items-center gap-2 group"
              >
                <div className="w-6 h-6 rounded-md bg-blue-100 text-blue-700 flex items-center justify-center shrink-0">
                  <Wrench className="w-3.5 h-3.5" />
                </div>
                <div className="overflow-hidden">
                  <div className="font-semibold text-slate-800 text-[11px] truncate">Maintenance</div>
                  <div className="text-[10px] text-slate-500 truncate">Engineer</div>
                </div>
              </button>

              <button
                type="button"
                onClick={() => fillDemoAccount("operations@example.ai")}
                className="p-2 rounded-lg border border-slate-200 hover:border-emerald-400 hover:bg-emerald-50/60 text-left transition-colors flex items-center gap-2 group"
              >
                <div className="w-6 h-6 rounded-md bg-emerald-100 text-emerald-700 flex items-center justify-center shrink-0">
                  <BarChart2 className="w-3.5 h-3.5" />
                </div>
                <div className="overflow-hidden">
                  <div className="font-semibold text-slate-800 text-[11px] truncate">Operations</div>
                  <div className="text-[10px] text-slate-500 truncate">Manager</div>
                </div>
              </button>

              <button
                type="button"
                onClick={() => fillDemoAccount("support@example.ai")}
                className="p-2 rounded-lg border border-slate-200 hover:border-purple-400 hover:bg-purple-50/60 text-left transition-colors flex items-center gap-2 group"
              >
                <div className="w-6 h-6 rounded-md bg-purple-100 text-purple-700 flex items-center justify-center shrink-0">
                  <Server className="w-3.5 h-3.5" />
                </div>
                <div className="overflow-hidden">
                  <div className="font-semibold text-slate-800 text-[11px] truncate">IT Support</div>
                  <div className="text-[10px] text-slate-500 truncate">Integrations</div>
                </div>
              </button>

              <button
                type="button"
                onClick={() => fillDemoAccount("admin@example.ai")}
                className="p-2 rounded-lg border border-slate-200 hover:border-slate-400 hover:bg-slate-100 text-left transition-colors flex items-center gap-2 group"
              >
                <div className="w-6 h-6 rounded-md bg-slate-200 text-slate-700 flex items-center justify-center shrink-0">
                  <ShieldCheck className="w-3.5 h-3.5" />
                </div>
                <div className="overflow-hidden">
                  <div className="font-semibold text-slate-800 text-[11px] truncate">Admin</div>
                  <div className="text-[10px] text-slate-500 truncate">Full Access</div>
                </div>
              </button>
            </div>
            <p className="text-[10px] text-slate-400 text-center mt-2">
              Default password for all demo accounts: <code className="font-mono bg-slate-100 px-1 py-0.5 rounded text-slate-600 font-bold">test123</code>
            </p>
          </div>
        </div>

        {/* Footer Note */}
        <div className="bg-slate-50 px-6 py-3 border-t border-slate-100 text-center text-[11px] text-slate-400">
          Hackathon Prototype • Decision-Support Tool Only • Non-Production Auth
        </div>
      </div>
    </main>
  );
}
