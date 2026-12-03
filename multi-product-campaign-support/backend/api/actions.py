"""Action execution API endpoints."""
from fastapi import APIRouter, HTTPException

from backend.models.schemas import (
    ActionExecutionRequest,
    ActionExecutionResult,
    ActionProposal,
)
from backend.services.action_executor import action_executor

router = APIRouter()


@router.post("/actions/execute", response_model=ActionExecutionResult)
async def execute_action(request: ActionExecutionRequest):
    """
    Execute an approved action.
    """
    try:
        result = await action_executor.execute(request)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Action execution failed: {str(e)}")


@router.post("/actions/propose", response_model=list[ActionProposal])
async def propose_actions(
    tier: str,
    case_id: str,
):
    """
    Propose actions for a tier and case.
    """
    # In production, fetch diagnosis from database
    from backend.models.schemas import DiagnosisResult, SupportTierStr

    try:
        tier_enum = SupportTierStr(tier.upper())
    except ValueError:
        raise HTTPException(status_code=400, detail=f"Invalid tier: {tier}")

    # Mock diagnosis for demo
    mock_diagnosis = DiagnosisResult(
        case_id=case_id,
        root_cause=None,
        confidence=85.0,
        evidence_chain=[],
        alternative_explanations=[],
        uncertainties=[],
        impact_radius=None,
        recommended_tier=tier_enum,
        tier_rationale="Mock rationale",
    )

    actions = await action_executor.propose_actions(tier_enum, mock_diagnosis)
    return actions


@router.get("/actions/{action_id}")
async def get_action(action_id: str):
    """Get action execution details."""
    # In production, fetch from database
    raise HTTPException(status_code=404, detail="Action storage not implemented")