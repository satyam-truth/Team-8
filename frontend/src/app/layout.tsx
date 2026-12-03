import type { Metadata } from "next";
import "./globals.css";
import { Toaster } from "react-hot-toast";

export const metadata: Metadata = {
  title: "Antigravity IoT | Fault Diagnosis & Predictive Maintenance",
  description: "Enterprise IoT Telemetry Anomaly Detection, Multi-Shot AI Diagnosis, and Maintenance Decision-Support System",
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en">
      <body className="bg-slate-50 text-slate-900 min-h-screen flex flex-col font-sans antialiased">
        <Toaster position="top-right" />
        {children}
      </body>
    </html>
  );
}
