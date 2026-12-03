"""Validation API endpoints."""
from fastapi import APIRouter, HTTPException

from backend.models.schemas import (
    ValidationResult,
    ActionExecutionResult,
)
from backend.services.validator import validator

router = APIRouter()


@router.post("/validation/validate", response_model=ValidationResult)
async def validate_action(
    action_result: ActionExecutionResult,
    target_campaigns: list[str],
    customer_id: str,
    diagnosis_id: str,
):
    """
    Validate an executed action by comparing before/after metrics.
    """
    try:
        result = await validator.validate_action(
            action_result=action_result,
            target_campaigns=target_campaigns,
            customer_id=customer_id,
            diagnosis_id=diagnosis_id,
        )
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Validation failed: {str(e)}")


@router.get("/validation/{action_id}")
async def get_validation(action_id: str):
    """Get validation result for an action."""
    # In production, fetch from database
    raise HTTPException(status_code=404, detail="Validation storage not implemented")