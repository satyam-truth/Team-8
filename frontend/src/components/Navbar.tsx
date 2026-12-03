"use client";

import React, { useEffect, useState } from "react";
import Link from "next/link";
import { usePathname, useRouter } from "next/navigation";
import { useAuthStore } from "@/lib/authStore";
import { 
  Activity, 
  Cpu, 
  Wrench, 
  ClipboardList, 
  BarChart3, 
  Network, 
  Gauge, 
  Bot, 
  LogOut, 
  ShieldAlert, 
  User 
} from "lucide-react";
import toast from "react-hot-toast";

export const Navbar = () => {
  const pathname = usePathname();
  const router = useRouter();
  const { user, token, hydrated, hydrate, logout, login } = useAuthStore();
  const [mounted, setMounted] = useState(false);

  useEffect(() => {
    hydrate();
    setMounted(true);
  }, [hydrate]);

  const navLinks = [
    { href: "/fleet", label: "Fleet Overview", icon: Activity },
    { href: "/diagnoses", label: "Diagnosis Review", icon: ShieldAlert },
    { href: "/tasks", label: "Maintenance Tasks", icon: ClipboardList },
    { href: "/manager", label: "Manager View", icon: BarChart3 },
    { href: "/integration", label: "IT / Connectors", icon: Network },
    { href: "/observability", label: "AI Observability", icon: Gauge },
    { href: "/assistant", label: "AI Assistant", icon: Bot },
  ];

  const handleRoleSwitch = (roleName: string, email: string, name: string) => {
    login("mock-token-" + roleName, {
      user_id: "USR-" + roleName,
      email: email,
      role: roleName,
      full_name: name,
    });
    toast.success(`Switched role to ${name} (${roleName})`);
  };

  const handleLogout = () => {
    logout();
    toast.success("Logged out successfully");
    router.push("/");
  };

  if (!mounted || !hydrated) {
    return (
      <header className="h-16 bg-slate-900 text-white flex items-center px-6 justify-between border-b border-slate-800">
        <div className="flex items-center gap-2 font-bold text-lg text-blue-400">
          <Cpu className="w-5 h-5 text-blue-400 animate-pulse" />
          <span>Antigravity IoT Diagnostics</span>
        </div>
      </header>
    );
  }

  // Hide nav on login page
  if (pathname === "/") return null;

  return (
    <header className="bg-slate-900 border-b border-slate-800 text-slate-100 sticky top-0 z-40">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex items-center justify-between h-16">
          {/* Logo & Brand */}
          <div className="flex items-center gap-3">
            <Link href="/fleet" className="flex items-center gap-2 font-semibold text-lg hover:opacity-90">
              <div className="w-8 h-8 rounded-lg bg-blue-600 flex items-center justify-center text-white shadow-md">
                <Cpu className="w-5 h-5" />
              </div>
              <div className="leading-tight">
                <span className="font-bold text-white tracking-tight">Antigravity</span>{" "}
                <span className="text-emerald-400 font-medium text-xs bg-emerald-950/80 px-2 py-0.5 rounded border border-emerald-800/60 ml-1">
                  IoT Reliability
                </span>
              </div>
            </Link>
          </div>

          {/* Navigation Links */}
          <nav className="hidden lg:flex items-center space-x-1">
            {navLinks.map((link) => {
              const Icon = link.icon;
              const isActive = pathname === link.href || (link.href !== "/fleet" && pathname.startsWith(link.href));
              return (
                <Link
                  key={link.href}
                  href={link.href}
                  className={`flex items-center gap-1.5 px-3 py-2 rounded-md text-xs font-medium transition-colors ${
                    isActive
                      ? "bg-blue-600/20 text-blue-400 border border-blue-500/30"
                      : "text-slate-300 hover:text-white hover:bg-slate-800"
                  }`}
                >
                  <Icon className="w-3.5 h-3.5" />
                  <span>{link.label}</span>
                </Link>
              );
            })}
          </nav>

          {/* User & Role Controls */}
          <div className="flex items-center gap-3">
            {/* Quick Demo Role Switcher */}
            <div className="hidden md:flex items-center gap-1 bg-slate-800/80 p-1 rounded-lg border border-slate-700 text-xs">
              <span className="text-slate-400 px-1 text-[11px]">Role:</span>
              <button
                onClick={() => handleRoleSwitch("MAINTENANCE_ENGINEER", "maintenance@example.ai", "Dave Miller (Engineer)")}
                className={`px-2 py-0.5 rounded text-[11px] font-medium transition-colors ${
                  user?.role === "MAINTENANCE_ENGINEER"
                    ? "bg-blue-600 text-white"
                    : "text-slate-300 hover:bg-slate-700"
                }`}
                title="Switch to Maintenance Engineer"
              >
                Engineer
              </button>
              <button
                onClick={() => handleRoleSwitch("OPERATIONS_MANAGER", "operations@example.ai", "Sarah Connor (Manager)")}
                className={`px-2 py-0.5 rounded text-[11px] font-medium transition-colors ${
                  user?.role === "OPERATIONS_MANAGER"
                    ? "bg-emerald-600 text-white"
                    : "text-slate-300 hover:bg-slate-700"
                }`}
                title="Switch to Operations Manager"
              >
                Manager
              </button>
              <button
                onClick={() => handleRoleSwitch("IT_SUPPORT", "support@example.ai", "Kenji Sato (IT Support)")}
                className={`px-2 py-0.5 rounded text-[11px] font-medium transition-colors ${
                  user?.role === "IT_SUPPORT"
                    ? "bg-purple-600 text-white"
                    : "text-slate-300 hover:bg-slate-700"
                }`}
                title="Switch to IT Support"
              >
                IT
              </button>
            </div>

            {/* User Info */}
            <div className="flex items-center gap-2 pl-2 border-l border-slate-800 text-xs">
              <div className="w-7 h-7 rounded-full bg-slate-800 flex items-center justify-center text-slate-300 border border-slate-700">
                <User className="w-3.5 h-3.5" />
              </div>
              <div className="hidden sm:block text-left">
                <div className="text-slate-200 font-medium truncate max-w-[130px]">{user?.full_name || "Guest"}</div>
                <div className="text-[10px] text-slate-400 uppercase tracking-wider">{user?.role?.replace("_", " ") || "Viewer"}</div>
              </div>
            </div>

            {/* Logout button */}
            <button
              onClick={handleLogout}
              className="p-1.5 text-slate-400 hover:text-red-400 hover:bg-slate-800 rounded-md transition-colors"
              title="Sign Out"
            >
              <LogOut className="w-4 h-4" />
            </button>
          </div>
        </div>
      </div>
    </header>
  );
};
