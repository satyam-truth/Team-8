import asyncio
import uuid
import logging
from datetime import datetime, timezone
from typing import Dict, Any, List, Optional

from models.schemas import Device, SensorReading, DiagnosisResult, RecommendedAction
from services.websocket_manager import ws_manager
from services.token_tracker import token_tracker
from services.data_store import data_store
from agents.diagnosis_agent import diagnosis_agent
from agents.recommendation_agent import recommendation_agent
from agents.verification_agent import verification_agent

logger = logging.getLogger("diagnostic_pipeline")

async def execute_diagnostic_pipeline(
    device: Device,
    readings: List[SensorReading],
    anomaly_evidences: List[Dict[str, Any]],
    historical_incidents: List[Dict[str, Any]],
    client_ws_id: Optional[str] = None
) -> DiagnosisResult:
    """
    Executes multi-agent diagnostic pipeline:
    1. Stream starting notification via WebSocket
    2. Parallel execution of Diagnosis Agent & Knowledge Verification
    3. Feed diagnosis into Recommendation Agent
    4. Run Verification & Guardrail compliance check
    5. Stream stage-by-stage events
    6. Construct and return final structured DiagnosisResult
    """
    diag_id = f"DIAG-{uuid.uuid4().hex[:8].upper()}"
    ts_now = datetime.now(timezone.utc).isoformat()

    # Step 1: WebSocket event - Pipeline Started
    if client_ws_id:
        await ws_manager.send_to_client(client_ws_id, {
            "type": "PIPELINE_STAGE",
            "stage": "INITIATION",
            "diagnosis_id": diag_id,
            "device_id": device.device_id,
            "message": f"Initiating multi-agent diagnostic pipeline for {device.name}..."
        })

    device_dict = {
        "device_id": device.device_id,
        "name": device.name,
        "equipment_type": device.equipment_type,
        "criticality": device.criticality,
        "operating_state": device.operating_state
    }

    # Step 2: Stream event - Running Multi-Shot Diagnostic Analysis
    if client_ws_id:
        await ws_manager.send_to_client(client_ws_id, {
            "type": "PIPELINE_STAGE",
            "stage": "DIAGNOSIS_REASONING",
            "diagnosis_id": diag_id,
            "message": "DiagnosisAgent reasoning over sensor evidence & historical RAG incidents..."
        })

    # Step 3: Execute Diagnosis Agent
    diagnosis_output = await diagnosis_agent.run(
        device_data=device_dict,
        anomaly_evidences=anomaly_evidences,
        historical_incidents=historical_incidents
    )

    if client_ws_id:
        await ws_manager.send_to_client(client_ws_id, {
            "type": "PIPELINE_STAGE",
            "stage": "RECOMMENDATION_GENERATION",
            "diagnosis_id": diag_id,
            "message": f"Fault identified: '{diagnosis_output.get('likely_fault')}'. RecommendationAgent synthesizing actionable procedures..."
        })

    # Step 4: Run Recommendation Agent
    quality_flags = [r.quality_flag for r in readings[-10:] if r.quality_flag != "GOOD"]
    recommendation_output = await recommendation_agent.run(
        device_data=device_dict,
        diagnosis_data=diagnosis_output
    )

    # Step 5: Run Verification & Guardrails Agent
    if client_ws_id:
        await ws_manager.send_to_client(client_ws_id, {
            "type": "PIPELINE_STAGE",
            "stage": "VERIFICATION_GUARDRAILS",
            "diagnosis_id": diag_id,
            "message": "VerificationAgent applying plant safety guardrails & advisory constraints..."
        })

    await verification_agent.run(
        diagnosis_data=diagnosis_output,
        recommendation_data=recommendation_output,
        quality_flags=quality_flags
    )

    # Step 6: Construct RecommendedAction objects
    recommended_actions_objs: List[RecommendedAction] = []
    raw_actions = recommendation_output.get("recommended_actions", [])
    for act in raw_actions:
        recommended_actions_objs.append(RecommendedAction(
            action=act.get("action", "Inspect machine sub-assembly"),
            priority=act.get("priority", "HIGH"),
            rationale=act.get("rationale", "Prevent equipment failure"),
            safety_note=act.get("safety_note")
        ))

    # Calculate token & cost snapshot
    model_name = diagnosis_output.get("model_used", "azure/genailab-maas-gpt-4o")
    is_mock = diagnosis_output.get("is_mock", False)

    result = DiagnosisResult(
        diagnosis_id=diag_id,
        device_id=device.device_id,
        device_name=device.name,
        timestamp_utc=ts_now,
        likely_fault=diagnosis_output.get("likely_fault", "Undetermined Telemetry Anomaly"),
        severity=diagnosis_output.get("severity", "WARNING"),
        confidence=float(diagnosis_output.get("confidence", 0.85)),
        evidence=diagnosis_output.get("evidence", [ev.get("rule_applied", "") for ev in anomaly_evidences]),
        affected_time_window=diagnosis_output.get("affected_time_window", "Past 60 minutes"),
        alternative_explanations=diagnosis_output.get("alternative_explanations", []),
        recommended_actions=recommended_actions_objs,
        safety_notes=recommendation_output.get("safety_notes", ["Ensure equipment is isolated and de-energized."]),
        needs_human_review=True,
        status="PENDING_REVIEW",
        model_used=model_name,
        is_mock_fallback=is_mock
    )

    # Persist in data store
    data_store.diagnoses[diag_id] = result

    # Final stream event
    if client_ws_id:
        await ws_manager.send_to_client(client_ws_id, {
            "type": "PIPELINE_COMPLETED",
            "stage": "COMPLETED",
            "diagnosis_id": diag_id,
            "result": result.model_dump()
        })

    return result
