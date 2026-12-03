from fastapi import APIRouter, Depends
from models.schemas import ObservabilitySummary, UserProfile
from services.token_tracker import token_tracker
from api.auth import get_current_user

router = APIRouter(prefix="/api/v1/observability", tags=["AI Observability & Budget"])

@router.get("", response_model=ObservabilitySummary)
def get_ai_observability_summary(current_user: UserProfile = Depends(get_current_user)):
    """
    Returns granular AI token analytics:
    - Model breakdown (tokens, cost in USD, associated function calls)
    - Cumulative cost in USD
    - Percentage of allocated $25.00 hackathon budget used
    - Real-time audit stream of recent LLM invocations
    """
    return token_tracker.get_summary()
