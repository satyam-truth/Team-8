"""Tier routing API endpoints."""
from fastapi import APIRouter, HTTPException

from backend.models.schemas import (
    TierSelectionRequest,
    TierSelectionResponse,
    DiagnosisResult,
)
from backend.services.tier_router import tier_router

router = APIRouter()


@router.post("/tier/select", response_model=TierSelectionResponse)
async def select_tier(request: TierSelectionRequest):
    """
    Select the appropriate support tier for a diagnosis.
    """
    try:
        response = tier_router.select_tier(request)
        return response
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Tier selection failed: {str(e)}")


@router.get("/tier/{tier_name}/actions")
async def get_tier_actions(
    tier_name: str,
    case_id: str,
):
    """
    Get allowed actions for a tier given a case.
    """
    # In production, fetch diagnosis from database
    # For now, return mock actions based on tier
    from backend.models.schemas import ActionProposal, ActionTypeStr, SupportTierStr, RiskLevelStr

    try:
        tier = SupportTierStr(tier_name.upper())
    except ValueError:
        raise HTTPException(status_code=400, detail=f"Invalid tier: {tier_name}")

    # Mock diagnosis for demo
    mock_diagnosis = DiagnosisResult(
        case_id=case_id,
        root_cause=None,  # Would be fetched
        confidence=85.0,
        evidence_chain=[],
        alternative_explanations=[],
        uncertainties=[],
        impact_radius=None,
        recommended_tier=tier,
        tier_rationale="Mock rationale",
    )

    from backend.services.action_executor import action_executor
    actions = await action_executor.propose_actions(tier, mock_diagnosis)

    return {"tier": tier.value, "actions": actions}