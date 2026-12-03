import json
import logging
from typing import Dict, Set, Any
from fastapi import WebSocket

logger = logging.getLogger("websocket_manager")

class WebSocketManager:
    def __init__(self):
        # Maps client_id to active WebSocket
        self.active_connections: Dict[str, WebSocket] = {}
        # Broadcast pool for fleet alert events
        self.fleet_subscribers: Set[WebSocket] = set()

    async def connect(self, websocket: WebSocket, client_id: str):
        await websocket.accept()
        self.active_connections[client_id] = websocket
        self.fleet_subscribers.add(websocket)
        logger.info(f"WebSocket client connected: {client_id}")
        await websocket.send_text(json.dumps({
            "type": "CONNECTION_ESTABLISHED",
            "client_id": client_id,
            "message": "Connected to IoT Diagnostic Stream"
        }))

    def disconnect(self, websocket: WebSocket, client_id: str):
        if client_id in self.active_connections:
            del self.active_connections[client_id]
        if websocket in self.fleet_subscribers:
            self.fleet_subscribers.remove(websocket)
        logger.info(f"WebSocket client disconnected: {client_id}")

    async def send_to_client(self, client_id: str, message: Dict[str, Any]):
        ws = self.active_connections.get(client_id)
        if ws:
            try:
                await ws.send_text(json.dumps(message))
            except Exception as e:
                logger.error(f"Error sending message to {client_id}: {e}")

    async def broadcast(self, message: Dict[str, Any]):
        dead_connections = []
        payload = json.dumps(message)
        for ws in self.fleet_subscribers:
            try:
                await ws.send_text(payload)
            except Exception:
                dead_connections.append(ws)
        for ws in dead_connections:
            if ws in self.fleet_subscribers:
                self.fleet_subscribers.remove(ws)

ws_manager = WebSocketManager()
