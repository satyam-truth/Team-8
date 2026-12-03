"use client";

import React, { useState, useEffect, useRef } from "react";
import { Navbar } from "@/components/Navbar";
import { api } from "@/lib/api";
import { useAuthStore } from "@/lib/authStore";
import { 
  Bot, 
  Send, 
  Sparkles, 
  User, 
  AlertTriangle, 
  Cpu, 
  RefreshCw, 
  ShieldCheck, 
  HelpCircle 
} from "lucide-react";
import toast from "react-hot-toast";

interface Message {
  role: "user" | "assistant" | "system";
  content: string;
  timestamp_utc?: string;
}

export default function AssistantPage() {
  const { user, hydrate, hydrated } = useAuthStore();
  const [messages, setMessages] = useState<Message[]>([
    {
      role: "assistant",
      content: "Hello! I am your Antigravity IoT Reliability & Diagnostic Assistant. You can ask me about vibration ISO thresholds, bearing failure modes, hydraulic relief valve pressure anomalies, or maintenance troubleshooting procedures.",
      timestamp_utc: new Date().toISOString(),
    },
  ]);
  const [input, setInput] = useState("");
  const [selectedDevice, setSelectedDevice] = useState<string>("CNC-MILL-01");
  const [loading, setLoading] = useState(false);
  const messagesEndRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    hydrate();
  }, [hydrate]);

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages]);

  const handleSendMessage = async (e?: React.FormEvent) => {
    if (e) e.preventDefault();
    if (!input.trim() || loading) return;

    const userMsgText = input.trim();
    const userMsg: Message = {
      role: "user",
      content: userMsgText,
      timestamp_utc: new Date().toISOString(),
    };

    const newHistory = [...messages, userMsg];
    setMessages(newHistory);
    setInput("");
    setLoading(true);

    try {
      // Send full conversation history as required
      const res = await api.post("/api/v1/assistant/chat", {
        messages: newHistory.map((m) => ({ role: m.role, content: m.content })),
        device_id: selectedDevice || undefined,
        context_type: selectedDevice ? "DEVICE" : "GENERAL",
      });

      const assistantReply: Message = res.data;
      setMessages((prev) => [...prev, assistantReply]);
    } catch (err: any) {
      const msg = err.response?.data?.detail || "Assistant temporarily unavailable";
      toast.error(msg);
      setMessages((prev) => [
        ...prev,
        {
          role: "assistant",
          content: "My responses are limited, please ask something else or try again in a moment.",
          timestamp_utc: new Date().toISOString(),
        },
      ]);
    } finally {
      setLoading(false);
    }
  };

  const samplePrompts = [
    "What does a gradual vibration drift above 4.5 mm/s on CNC-MILL-01 indicate?",
    "Why would HYDRAULIC-PRESS-02 pressure collapse while motor current rises?",
    "What are the mandatory OSHA LOTO protocols before opening a 480V spindle motor enclosure?",
    "What is the capital of France?", // Out of scope test query
  ];

  return (
    <div className="min-h-screen bg-slate-50 flex flex-col">
      <Navbar />

      <main className="max-w-4xl mx-auto px-4 sm:px-6 py-6 flex-1 w-full flex flex-col space-y-4">
        {/* Header & Device Context Selector */}
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 pb-3 border-b border-slate-200">
          <div>
            <div className="flex items-center gap-2">
              <h1 className="text-xl font-bold tracking-tight text-slate-900 flex items-center gap-2">
                <Bot className="w-5 h-5 text-blue-600" />
                AI Maintenance & Diagnostic Assistant
              </h1>
              <span className="text-[11px] px-2 py-0.5 rounded-full bg-blue-100 text-blue-800 font-semibold border border-blue-200">
                Guardrailed
              </span>
            </div>
            <p className="text-xs text-slate-500 mt-0.5">
              Conversational domain assistant with ISO 10816-3 machinery knowledge and scope enforcement.
            </p>
          </div>

          <div className="flex items-center gap-2">
            <span className="text-xs font-semibold text-slate-500">Context:</span>
            <select
              value={selectedDevice}
              onChange={(e) => setSelectedDevice(e.target.value)}
              className="text-xs bg-white border border-slate-300 rounded-lg px-2.5 py-1.5 text-slate-800 font-semibold focus:outline-hidden focus:ring-2 focus:ring-blue-500"
            >
              <option value="">General Machinery</option>
              <option value="CNC-MILL-01">CNC-MILL-01 (Milling Center)</option>
              <option value="HYDRAULIC-PRESS-02">HYDRAULIC-PRESS-02 (Hydraulic Press)</option>
              <option value="AIR-COMPRESSOR-03">AIR-COMPRESSOR-03 (Air Compressor)</option>
              <option value="COOLANT-PUMP-04">COOLANT-PUMP-04 (Coolant Pump)</option>
              <option value="CONVEYOR-MOTOR-05">CONVEYOR-MOTOR-05 (Conveyor Motor)</option>
            </select>
          </div>
        </div>

        {/* Chat History Container */}
        <div className="flex-1 bg-white rounded-2xl border border-slate-200 shadow-xs p-4 sm:p-6 overflow-y-auto min-h-[420px] max-h-[560px] space-y-4 custom-scrollbar">
          {messages.map((msg, index) => {
            const isUser = msg.role === "user";
            return (
              <div
                key={index}
                className={`flex items-start gap-3 ${isUser ? "flex-row-reverse" : "flex-row"}`}
              >
                <div
                  className={`w-8 h-8 rounded-full flex items-center justify-center shrink-0 ${
                    isUser
                      ? "bg-blue-600 text-white"
                      : "bg-slate-900 text-blue-400 border border-slate-800 shadow-xs"
                  }`}
                >
                  {isUser ? <User className="w-4 h-4" /> : <Bot className="w-4 h-4" />}
                </div>

                <div
                  className={`rounded-2xl px-4 py-3 text-xs leading-relaxed max-w-[85%] sm:max-w-[75%] ${
                    isUser
                      ? "bg-blue-600 text-white rounded-tr-xs"
                      : "bg-slate-100 text-slate-800 rounded-tl-xs border border-slate-200/80"
                  }`}
                >
                  <p className="whitespace-pre-wrap">{msg.content}</p>
                  {msg.timestamp_utc && (
                    <span
                      className={`text-[10px] mt-1.5 block ${
                        isUser ? "text-blue-200 text-right" : "text-slate-400"
                      }`}
                    >
                      {msg.timestamp_utc.slice(11, 16)} UTC
                    </span>
                  )}
                </div>
              </div>
            );
          })}
          {loading && (
            <div className="flex items-start gap-3">
              <div className="w-8 h-8 rounded-full bg-slate-900 text-blue-400 flex items-center justify-center shrink-0">
                <Bot className="w-4 h-4" />
              </div>
              <div className="bg-slate-100 text-slate-500 rounded-2xl rounded-tl-xs px-4 py-3 text-xs flex items-center gap-2">
                <RefreshCw className="w-3.5 h-3.5 animate-spin text-blue-600" />
                <span>Consulting reliability knowledge base & sensor context...</span>
              </div>
            </div>
          )}
          <div ref={messagesEndRef} />
        </div>

        {/* Suggested Prompts */}
        <div className="flex flex-wrap items-center gap-1.5">
          <span className="text-[11px] font-semibold text-slate-400 mr-1">Suggested:</span>
          {samplePrompts.map((p, idx) => (
            <button
              key={idx}
              onClick={() => {
                setInput(p);
              }}
              className="text-[11px] bg-white border border-slate-200 hover:border-blue-400 hover:bg-blue-50/50 text-slate-600 px-2.5 py-1 rounded-full transition-colors truncate max-w-[320px]"
            >
              {p}
            </button>
          ))}
        </div>

        {/* Chat Input Bar */}
        <form onSubmit={handleSendMessage} className="flex items-center gap-2">
          <input
            type="text"
            value={input}
            onChange={(e) => setInput(e.target.value)}
            placeholder={`Ask about ${selectedDevice || "industrial equipment diagnostics"} or ISO standards...`}
            className="flex-1 bg-white border border-slate-300 rounded-xl px-4 py-3 text-xs focus:outline-hidden focus:ring-2 focus:ring-blue-600 shadow-2xs text-slate-900"
            disabled={loading}
          />
          <button
            type="submit"
            disabled={loading || !input.trim()}
            className="px-5 py-3 bg-blue-600 hover:bg-blue-700 disabled:opacity-50 text-white font-semibold text-xs rounded-xl shadow-sm transition-all flex items-center gap-1.5 shrink-0"
          >
            <span>Send</span>
            <Send className="w-3.5 h-3.5" />
          </button>
        </form>
      </main>
    </div>
  );
}
