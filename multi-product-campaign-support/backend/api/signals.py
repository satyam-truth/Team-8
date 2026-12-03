"""Signals API endpoints."""
from fastapi import APIRouter, HTTPException
from typing import List

from backend.models.schemas import SignalPackage
from backend.services.signal_aggregator import signal_aggregator

router = APIRouter()


@router.post("/signals/gather", response_model=SignalPackage)
async def gather_signals(
    campaign_ids: List[str],
    customer_id: str,
    issue_context: dict = None,
):
    """
    Gather all signals for the given campaigns.
    """
    if not campaign_ids:
        raise HTTPException(status_code=400, detail="No campaign IDs provided")

    signal_package = await signal_aggregator.gather_signals(
        campaign_ids=campaign_ids,
        customer_id=customer_id,
        issue_context=issue_context or {},
    )

    return signal_package


@router.get("/signals/{case_id}")
async def get_signals(case_id: str):
    """Get signals for a case."""
    # In production, fetch from database
    raise HTTPException(status_code=404, detail="Signal storage not implemented")