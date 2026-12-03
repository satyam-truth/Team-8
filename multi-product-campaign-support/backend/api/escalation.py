"""Escalation API endpoints."""
from fastapi import APIRouter, HTTPException
from typing import List
import uuid
from datetime import datetime

from backend.models.schemas import (
    EscalationRequest,
    EscalationResponse,
    EscalationPackage,
    ActionAttempt,
    DiagnosisResult,
)
from backend.services.escalation_builder import escalation_builder

router = APIRouter()


@router.post("/escalation", response_model=EscalationResponse)
async def create_escalation(request: EscalationRequest):
    """
    Create an escalation to Agent Assisted tier.
    """
    try:
        package = await escalation_builder.build_package(
            case_id=request.case_id,
            diagnosis=request.diagnosis,
            actions_attempted=request.actions_attempted,
            reason=request.reason,
            priority=request.priority,
        )

        return EscalationResponse(
            escalation_id=package.case_id,
            case_id=request.case_id,
            status="QUEUED",
            queue_position=1,  # Would come from queue system
            estimated_wait_time_minutes=15,
            specialist_assigned=None,
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Escalation failed: {str(e)}")


@router.get("/escalation/{case_id}")
async def get_escalation(case_id: str):
    """Get escalation package for a case."""
    # In production, fetch from database
    raise HTTPException(status_code=404, detail="Escalation storage not implemented")


@router.get("/escalation/queue/status")
async def get_queue_status():
    """Get specialist queue status."""
    return {
        "queue_length": 3,
        "estimated_wait_minutes": 15,
        "specialists_available": 2,
        "specialists_busy": 1,
    }