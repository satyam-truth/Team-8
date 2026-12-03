"use client";

import React, { useEffect, useRef } from "react";
import toast from "react-hot-toast";

interface WebSocketListenerProps {
  clientId: string;
  onEvent?: (event: any) => void;
}

export const WebSocketListener: React.FC<WebSocketListenerProps> = ({
  clientId,
  onEvent,
}) => {
  const wsRef = useRef<WebSocket | null>(null);

  useEffect(() => {
    if (!clientId) return;

    const wsUrl = `ws://localhost:8000/ws/diagnosis/${clientId}`;
    const ws = new WebSocket(wsUrl);
    wsRef.current = ws;

    ws.onopen = () => {
      // Keepalive ping interval
      console.log(`Connected to IoT diagnostic streaming WS: ${clientId}`);
    };

    ws.onmessage = (event) => {
      try {
        const payload = JSON.parse(event.data);
        if (payload.type === "PIPELINE_STAGE") {
          toast(payload.message, {
            icon: "⚙️",
            style: {
              borderRadius: "10px",
              background: "#1E293B",
              color: "#F8FAFC",
              fontSize: "12px",
            },
            duration: 2500,
          });
        } else if (payload.type === "PIPELINE_COMPLETED") {
          toast.success("AI Diagnostic Pipeline Completed!", {
            style: {
              fontSize: "12px",
            },
          });
        }
        if (onEvent) {
          onEvent(payload);
        }
      } catch (err) {
        console.error("WS Parse error", err);
      }
    };

    ws.onerror = (err) => {
      console.warn("WebSocket stream notice:", err);
    };

    ws.onclose = () => {
      console.log("WebSocket stream closed");
    };

    return () => {
      if (ws.readyState === WebSocket.OPEN) {
        ws.close();
      }
    };
  }, [clientId, onEvent]);

  return null;
};
