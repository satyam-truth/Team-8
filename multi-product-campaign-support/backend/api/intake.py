"""Issue intake API endpoints."""
from fastapi import APIRouter, HTTPException, Depends
from typing import List
import uuid
from datetime import datetime

from backend.models.schemas import (
    IntakeRequest,
    IntakeResponse,
)
from backend.services.signal_aggregator import signal_aggregator

router = APIRouter()


@router.post("/intake", response_model=IntakeResponse)
async def create_intake(request: IntakeRequest):
    """
    Create a new issue intake case.
    Parses the issue, identifies campaigns, and initiates signal gathering.
    """
    case_id = f"CASE_{datetime.utcnow().strftime('%Y%m%d_%H%M%S')}_{uuid.uuid4().hex[:6].upper()}"

    # Validate campaigns exist (mock validation)
    valid_campaigns = [cid for cid in request.campaign_ids if cid.startswith("CAMPAIGN_")]

    if not valid_campaigns:
        raise HTTPException(
            status_code=400,
            detail="No valid campaigns found for the provided IDs"
        )

    # Gather signals asynchronously
    signal_package = await signal_aggregator.gather_signals(
        campaign_ids=valid_campaigns,
        customer_id=request.customer_id,
        issue_context={
            "issue_description": request.issue_description,
            "urgency": request.urgency.value,
            "user_id": request.user_id,
        }
    )

    return IntakeResponse(
        case_id=case_id,
        status="INTAKE_COMPLETE",
        message=f"Issue intake complete. Gathered signals for {len(valid_campaigns)} campaigns.",
        campaigns_found=len(valid_campaigns),
        signals_requested=[
            "campaign_status",
            "policy_findings",
            "performance_metrics",
            "billing_status",
            "shared_configs",
        ],
    )


@router.get("/intake/{case_id}")
async def get_intake(case_id: str):
    """Get intake details for a case."""
    # In production, fetch from database
    return {
        "case_id": case_id,
        "status": "INTAKE_COMPLETE",
        "message": "Intake details would be fetched from database",
    }