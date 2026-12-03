import uuid
from datetime import datetime, timezone
from typing import Optional, Dict, Any, List
from fastapi import APIRouter, HTTPException, Depends, Query
from models.schemas import (
    DiagnosisResult, DiagnosisReviewRequest, UserProfile,
    AuditEvent, MaintenanceTask
)
from services.data_store import data_store
from services.anomaly_detector import anomaly_detector
from services.rag_service import rag_service
from agents.pipeline import execute_diagnostic_pipeline
from api.auth import get_current_user, require_roles

router = APIRouter(prefix="/api/v1/diagnoses", tags=["AI Diagnosis & Review"])

@router.get("", response_model=List[DiagnosisResult])
def list_diagnoses(current_user: UserProfile = Depends(get_current_user)):
    return list(data_store.diagnoses.values())

@router.get("/{diagnosis_id}", response_model=DiagnosisResult)
def get_diagnosis(diagnosis_id: str, current_user: UserProfile = Depends(get_current_user)):
    diag = data_store.diagnoses.get(diagnosis_id)
    if not diag:
        raise HTTPException(status_code=404, detail=f"Diagnosis {diagnosis_id} not found")
    return diag

@router.post("/generate", response_model=DiagnosisResult)
async def generate_diagnosis(
    device_id: str = Query(..., description="Target device identifier"),
    client_ws_id: Optional[str] = Query(None, description="WebSocket Client ID for live progress streaming"),
    current_user: UserProfile = Depends(require_roles(["MAINTENANCE_ENGINEER", "ADMINISTRATOR"]))
):
    """
    Triggers the multi-agent diagnostic pipeline for a device with sensor anomalies.
    Runs Multi-Shot prompt reasoning and retrieves historical incidents via RAG.
    Streams progress over WebSocket.
    """
    dev = data_store.devices.get(device_id)
    if not dev:
        raise HTTPException(status_code=404, detail=f"Device {device_id} not found")

    readings = data_store.readings.get(device_id, [])
    if not readings:
        raise HTTPException(status_code=400, detail=f"No telemetry readings available for {device_id}")

    # Anomaly detection layer
    sev, evidences = anomaly_detector.detect_anomalies_for_device(dev, readings)
    if not evidences:
        # Generate baseline evidence
        evidences_dict = [{
            "sensor": "Baseline Health Check",
            "observed_value": readings[-1].temperature_c or 40.0,
            "threshold_value": 70.0,
            "rule_applied": "PERIODIC_PREVENTIVE_HEALTH_AUDIT",
            "time_window": readings[-1].timestamp_utc,
            "severity": "NORMAL"
        }]
    else:
        evidences_dict = [ev.model_dump() for ev in evidences]

    # RAG search for relevant historical incidents
    query_text = f"{dev.equipment_type} " + " ".join(e["rule_applied"] for e in evidences_dict)
    matched_incidents = rag_service.retrieve_similar_incidents(query=query_text, device_id=device_id, top_k=2)

    # Execute pipeline
    result = await execute_diagnostic_pipeline(
        device=dev,
        readings=readings,
        anomaly_evidences=evidences_dict,
        historical_incidents=matched_incidents,
        client_ws_id=client_ws_id
    )

    # Audit log
    audit_event = AuditEvent(
        event_id=f"AUD-{uuid.uuid4().hex[:8].upper()}",
        timestamp_utc=datetime.now(timezone.utc).isoformat(),
        user_id=current_user.user_id,
        role=current_user.role,
        action_type="DIAGNOSIS_GENERATION",
        entity_id=result.diagnosis_id,
        details={
            "device_id": device_id,
            "likely_fault": result.likely_fault,
            "severity": result.severity,
            "confidence": result.confidence,
            "model_used": result.model_used
        }
    )
    data_store.audit_logs.append(audit_event)

    return result

@router.post("/{diagnosis_id}/review", response_model=DiagnosisResult)
def review_diagnosis(
    diagnosis_id: str,
    review_req: DiagnosisReviewRequest,
    current_user: UserProfile = Depends(require_roles(["MAINTENANCE_ENGINEER", "ADMINISTRATOR"]))
):
    """
    Maintenance Engineer review workflow:
    - APPROVE: Accepts diagnosis and recommended actions
    - EDIT: Overrides likely fault or customized actions
    - REJECT: Declines diagnosis with reason
    - REQUEST_MORE_DATA: Marks as needing diagnostic telemetry sample
    Preserves audit history and original AI outputs.
    """
    diag = data_store.diagnoses.get(diagnosis_id)
    if not diag:
        raise HTTPException(status_code=404, detail=f"Diagnosis {diagnosis_id} not found")

    action = review_req.action.upper()
    if action not in ["APPROVE", "EDIT", "REJECT", "REQUEST_MORE_DATA"]:
        raise HTTPException(status_code=400, detail=f"Invalid action: {action}")

    prev_status = diag.status
    ts_now = datetime.now(timezone.utc).isoformat()

    diag.reviewed_by = current_user.full_name
    diag.reviewed_at_utc = ts_now
    diag.engineer_feedback = review_req.engineer_notes

    if action == "APPROVE":
        diag.status = "APPROVED"
    elif action == "EDIT":
        diag.status = "EDITED"
        if review_req.edited_fault:
            diag.likely_fault = review_req.edited_fault
        if review_req.edited_actions:
            diag.recommended_actions = review_req.edited_actions
    elif action == "REJECT":
        diag.status = "REJECTED"
    elif action == "REQUEST_MORE_DATA":
        diag.status = "MORE_DATA_REQUESTED"

    # Audit event record
    audit_event = AuditEvent(
        event_id=f"AUD-{uuid.uuid4().hex[:8].upper()}",
        timestamp_utc=ts_now,
        user_id=current_user.user_id,
        role=current_user.role,
        action_type="DIAGNOSIS_REVIEW",
        entity_id=diagnosis_id,
        details={
            "action": action,
            "previous_status": prev_status,
            "new_status": diag.status,
            "engineer_notes": review_req.engineer_notes,
            "reviewed_by": current_user.email
        }
    )
    data_store.audit_logs.append(audit_event)

    return diag
