import os
import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv

load_dotenv()

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s"
)
logger = logging.getLogger("main")

from services.data_store import data_store
from services.rag_service import rag_service
from services.websocket_manager import ws_manager
from api import auth, devices, alerts, diagnoses, tasks, metrics, integration, observability, assistant

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup: Load seed data and initialize vector DB
    logger.info("Initializing IoT Fault Diagnosis System...")
    data_store.load_seed_data()
    rag_service.index_incidents(list(data_store.incidents.values()))
    logger.info("Startup complete. System ready for inference and telemetry monitoring.")
    yield
    logger.info("Shutting down IoT Fault Diagnosis backend.")

app = FastAPI(
    title="IoT Device Fault Diagnosis & Predictive Maintenance Recommendation API",
    description="Hackathon POC for Industrial IoT Telemetry Anomaly Detection, Multi-Shot LLM Root-Cause Diagnosis, and Human-in-the-Loop Maintenance Task Tracking.",
    version="1.0.0",
    lifespan=lifespan
)

# CORS configuration
ALLOWED_ORIGINS = [
    "http://localhost:3000",
    "http://localhost:3001",
    "http://localhost:3002",
    "http://127.0.0.1:3000",
    "http://127.0.0.1:3001",
    "http://127.0.0.1:3002",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register API Routers
app.include_router(auth.router)
app.include_router(devices.router)
app.include_router(alerts.router)
app.include_router(diagnoses.router)
app.include_router(tasks.router)
app.include_router(metrics.router)
app.include_router(integration.router)
app.include_router(observability.router)
app.include_router(assistant.router)

# Health endpoint
@app.get("/api/v1/health", tags=["System Health"])
def health_check():
    return {
        "status": "healthy",
        "service": "iot-fault-diagnosis-backend",
        "devices_loaded": len(data_store.devices),
        "active_connectors": len(data_store.connectors),
        "vector_store": "ChromaDB Ready" if rag_service.initialized else "In-Memory Fallback"
    }

# WebSocket endpoint for real-time progress streaming
@app.websocket("/ws/diagnosis/{client_id}")
async def websocket_diagnosis_endpoint(websocket: WebSocket, client_id: str):
    await ws_manager.connect(websocket, client_id)
    try:
        while True:
            # Keepalive receiver
            data = await websocket.receive_text()
            logger.debug(f"Received from WS {client_id}: {data}")
    except WebSocketDisconnect:
        ws_manager.disconnect(websocket, client_id)
    except Exception as e:
        logger.error(f"WebSocket error on client {client_id}: {e}")
        ws_manager.disconnect(websocket, client_id)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
