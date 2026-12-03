"""
Action Executor Service
Executes approved actions against Google Ads API (or mock).
"""
from typing import List, Dict, Any, Optional
from datetime import datetime
from dataclasses import dataclass
import logging
import uuid

from backend.models.schemas import (
    ActionProposal,
    ActionExecutionRequest,
    ActionExecutionResult,
    ValidationStatusStr,
    SupportTierStr,
    ActionTypeStr,
)
from shared.constants.tiers import (
    ActionType,
    SupportTier,
    GUARDRAILS,
    is_action_allowed_for_tier,
)
from backend.config.settings import settings

logger = logging.getLogger(__name__)


@dataclass
class ExecutionContext:
    """Context for action execution."""
    action_id: str
    action_type: ActionTypeStr
    target_campaigns: List[str]
    parameters: Dict[str, Any]
    user_id: str
    tier: SupportTierStr
    approval_token: Optional[str] = None


class ActionExecutor:
    """
    Executes actions with guardrails and audit logging.
    """

    def __init__(self):
        self.execution_log = []  # In-memory for hackathon; use DB in production

    async def execute(self, request: ActionExecutionRequest) -> ActionExecutionResult:
        """
        Execute an approved action.
        """
        # In production, look up action proposal by ID
        # For hackathon, create from request
        action_id = request.action_id

        logger.info(f"Executing action {action_id} for user {request.user_id}")

        # Mock execution - in production, call Google Ads API
        if settings.USE_MOCK_DATA:
            return await self._execute_mock(request)
        else:
            return await self._execute_live(request)

    async def _execute_mock(self, request: ActionExecutionRequest) -> ActionExecutionResult:
        """Mock execution for hackathon."""
        action_id = request.action_id

        # Simulate API call delay
        import asyncio
        await asyncio.sleep(0.5)

        # Generate mock API response
        api_response = {
            "success": True,
            "operations": [
                {
                    "campaign_id": camp,
                    "status": "SUCCESS",
                    "message": f"Mock {action_id} applied to {camp}",
                }
                for camp in ["CAMPAIGN_001", "CAMPAIGN_002"]  # Would come from proposal
            ],
            "execution_time_ms": 450,
        }

        # Check for mock failures (e.g., policy violations)
        if "policy" in action_id.lower():
            api_response = {
                "success": False,
                "error": "POLITY_VIOLATION",
                "message": "Action would violate policy",
            }

        status = ValidationStatusStr.SUCCESS if api_response.get("success") else ValidationStatusStr.FAILED
        error_message = None if status == ValidationStatusStr.SUCCESS else api_response.get("message")

        result = ActionExecutionResult(
            action_id=action_id,
            status=status,
            executed_at=datetime.utcnow(),
            api_response=api_response,
            error_message=error_message,
            rollback_available=status == ValidationStatusStr.SUCCESS,
        )

        # Log execution
        self._log_execution(request, result)

        return result

    async def _execute_live(self, request: ActionExecutionRequest) -> ActionExecutionResult:
        """Live execution via Google Ads API."""
        # TODO: Implement actual Google Ads API calls
        # Would use google-ads-python client library
        raise NotImplementedError("Live API execution not implemented")

    async def propose_actions(
        self,
        tier: SupportTierStr,
        diagnosis: "DiagnosisResult",  # Forward reference
    ) -> List[ActionProposal]:
        """
        Generate action proposals for a given tier and diagnosis.
        """
        from backend.models.schemas import DiagnosisResult
        from shared.constants.tiers import get_guardrails_for_tier

        guardrails = get_guardrails_for_tier(SupportTier(tier.value))
        proposals = []

        # Map issue types to relevant actions
        action_mapping = self._get_action_mapping(diagnosis.root_cause.issue_type.value)

        for action_type in action_mapping:
            if not is_action_allowed_for_tier(action_type, SupportTier(tier.value)):
                continue

            proposal = self._create_proposal(
                action_type=action_type,
                tier=tier,
                diagnosis=diagnosis,
                guardrails=guardrails,
            )
            if proposal:
                proposals.append(proposal)

        return proposals

    def _get_action_mapping(self, issue_type: str) -> List[ActionType]:
        """Map issue types to relevant action types."""
        mapping = {
            "CAMPAIGN_NOT_SERVING": [
                ActionType.RESUME_PAUSED,
                ActionType.FIX_BUDGET,
                ActionType.UPDATE_TARGETING,
                ActionType.UPDATE_SCHEDULE,
            ],
            "POLICY_VIOLATION": [
                ActionType.UPDATE_TARGETING,
            ],
            "PERFORMANCE_DECLINE": [
                ActionType.BID_ADJUSTMENT,
                ActionType.BUDGET_REALLOCATION,
                ActionType.AUDIENCE_EXPANSION,
                ActionType.AD_SCHEDULE_CHANGE,
            ],
            "OPTIMIZATION_OPPORTUNITY": [
                ActionType.BID_ADJUSTMENT,
                ActionType.BUDGET_REALLOCATION,
                ActionType.AUDIENCE_EXPANSION,
                ActionType.AD_SCHEDULE_CHANGE,
            ],
            "BILLING_ISSUE": [],
            "CROSS_CAMPAIGN_IMPACT": [],
        }
        return mapping.get(issue_type, [])

    def _create_proposal(
        self,
        action_type: ActionType,
        tier: SupportTierStr,
        diagnosis: "DiagnosisResult",
        guardrails,
    ) -> Optional[ActionProposal]:
        """Create an action proposal."""
        from backend.models.schemas import ActionTypeStr, RiskLevelStr
        from shared.constants.tiers import ACTION_TYPE_LABELS, RISK_LEVEL_ORDER

        # Determine target campaigns
        target_campaigns = diagnosis.impact_radius.directly_affected[:guardrails.max_campaigns_per_action]

        if not target_campaigns:
            return None

        # Build parameters based on action type
        parameters = self._build_parameters(action_type, diagnosis, guardrails)

        # Determine risk level
        risk_level = self._assess_action_risk(action_type, tier, guardrails)

        # Expected impact
        expected_impact = self._estimate_impact(action_type, diagnosis, parameters)

        return ActionProposal(
            id=f"ACT_{uuid.uuid4().hex[:8].upper()}",
            tier=tier,
            action_type=ActionTypeStr(action_type.value),
            description=ACTION_TYPE_LABELS[action_type],
            target_campaigns=target_campaigns,
            parameters=parameters,
            risk_level=risk_level,
            expected_impact=expected_impact,
            requires_approval=guardrails.requires_approval,
            guardrails={
                "max_bid_change_pct": guardrails.max_bid_change_pct,
                "max_budget_change_pct": guardrails.max_budget_change_pct,
                "requires_statistical_significance": guardrails.requires_statistical_significance,
                "min_confidence": guardrails.min_confidence,
                "rollback_on_degradation": guardrails.rollback_on_degradation,
            },
            estimated_execution_time_seconds=30,
        )

    def _build_parameters(
        self,
        action_type: ActionType,
        diagnosis: "DiagnosisResult",
        guardrails,
    ) -> Dict[str, Any]:
        """Build action parameters based on type and diagnosis."""
        params = {}

        if action_type == ActionType.RESUME_PAUSED:
            params = {"operation": "RESUME"}

        elif action_type == ActionType.FIX_BUDGET:
            params = {
                "operation": "UPDATE_BUDGET",
                "budget_amount_micros": 50000000,  # Would be calculated
                "delivery_method": "STANDARD",
            }

        elif action_type == ActionType.UPDATE_TARGETING:
            params = {
                "operation": "UPDATE_TARGETING",
                "changes": ["Remove overly restrictive location targeting"],
            }

        elif action_type == ActionType.UPDATE_SCHEDULE:
            params = {
                "operation": "UPDATE_AD_SCHEDULE",
                "schedule": "09:00-18:00 MON-FRI",
            }

        elif action_type == ActionType.BID_ADJUSTMENT:
            # Conservative adjustment within guardrails
            max_change = guardrails.max_bid_change_pct
            direction = -1 if diagnosis.root_cause.issue_type == "PERFORMANCE_DECLINE" else 1
            params = {
                "operation": "ADJUST_BIDS",
                "adjustment_pct": direction * min(10, max_change),
                "bid_strategy_type": "MANUAL_CPC",
            }

        elif action_type == ActionType.BUDGET_REALLOCATION:
            params = {
                "operation": "REALLOCATE_BUDGET",
                "from_campaigns": [],
                "to_campaigns": diagnosis.impact_radius.directly_affected,
                "max_change_pct": guardrails.max_budget_change_pct,
            }

        elif action_type == ActionType.AUDIENCE_EXPANSION:
            params = {
                "operation": "EXPAND_AUDIENCES",
                "audience_types": ["SIMILAR_AUDIENCES", "IN_MARKET"],
            }

        elif action_type == ActionType.AD_SCHEDULE_CHANGE:
            params = {
                "operation": "UPDATE_AD_SCHEDULE",
                "schedule": "06:00-22:00 DAILY",
                "bid_modifiers": {"peak_hours": 1.2},
            }

        return params

    def _assess_action_risk(
        self,
        action_type: ActionType,
        tier: SupportTierStr,
        guardrails,
    ) -> "RiskLevelStr":
        """Assess risk level for an action."""
        from backend.models.schemas import RiskLevelStr

        # Tier 1 actions are low risk
        if tier == SupportTierStr.SELF_SERVICE:
            return RiskLevelStr.LOW

        # Tier 2 actions have medium risk
        if tier == SupportTierStr.SELF_HEAL:
            if guardrails.max_bid_change_pct > 10 or guardrails.max_budget_change_pct > 10:
                return RiskLevelStr.MEDIUM
            return RiskLevelStr.LOW

        # Tier 3 - varies
        return RiskLevelStr.MEDIUM

    def _estimate_impact(
        self,
        action_type: ActionType,
        diagnosis: "DiagnosisResult",
        parameters: Dict[str, Any],
    ) -> Dict[str, Any]:
        """Estimate expected impact of action."""
        impact = {
            "expected_change_pct": 0,
            "affected_metrics": [],
            "confidence": "LOW",
            "time_to_impact_hours": 24,
        }

        if action_type in [ActionType.BID_ADJUSTMENT, ActionType.BUDGET_REALLOCATION]:
            impact["expected_change_pct"] = 10  # Conservative estimate
            impact["affected_metrics"] = ["impressions", "clicks", "cost", "conversions"]
            impact["confidence"] = "MEDIUM"
            impact["time_to_impact_hours"] = 6

        elif action_type == ActionType.RESUME_PAUSED:
            impact["expected_change_pct"] = 100  # From 0 to serving
            impact["affected_metrics"] = ["impressions", "clicks", "conversions"]
            impact["confidence"] = "HIGH"
            impact["time_to_impact_hours"] = 1

        elif action_type == ActionType.AUDIENCE_EXPANSION:
            impact["expected_change_pct"] = 15
            impact["affected_metrics"] = ["impressions", "reach", "conversions"]
            impact["confidence"] = "LOW"
            impact["time_to_impact_hours"] = 48

        return impact

    def _log_execution(self, request: ActionExecutionRequest, result: ActionExecutionResult):
        """Log action execution for audit trail."""
        log_entry = {
            "timestamp": datetime.utcnow().isoformat(),
            "action_id": request.action_id,
            "user_id": request.user_id,
            "status": result.status.value,
            "api_response": result.api_response,
            "error_message": result.error_message,
        }
        self.execution_log.append(log_entry)

        # In production, write to audit log database
        logger.info(f"Action execution logged: {log_entry}")


# Singleton instance
action_executor = ActionExecutor()