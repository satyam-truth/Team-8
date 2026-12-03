"""
Tier Router Service
Routes issues to appropriate support tier based on diagnosis, risk, and permissions.
"""
from typing import List, Dict, Any, Optional
from dataclasses import dataclass

from backend.models.schemas import (
    DiagnosisResult,
    TierSelectionRequest,
    TierSelectionResponse,
    SupportTierStr,
    RiskLevelStr,
    IssueTypeStr,
    ActionTypeStr,
)
from shared.constants.tiers import (
    SupportTier,
    RiskLevel,
    IssueType,
    ActionType,
    calculate_risk_level,
    RISK_MATRIX,
    GUARDRAILS,
    get_tier_from_action,
    is_action_allowed_for_tier,
)
from backend.config.settings import settings


@dataclass
class TierDecision:
    """Internal tier decision with details."""
    tier: SupportTierStr
    rationale: str
    risk_level: RiskLevelStr
    required_permissions: List[str]
    user_has_permissions: bool
    escalation_reason: Optional[str] = None
    guardrails_applied: Optional[Dict[str, Any]] = None


class TierRouter:
    """
    Routes cases to appropriate support tier based on:
    - Diagnosis confidence and issue type
    - Risk assessment (impact × reversibility)
    - User permissions
    - Policy sensitivity
    - Cross-campaign impact
    """

    def __init__(self):
        self.permission_map = {
            "campaign.read": ["campaign.read"],
            "campaign.write": ["campaign.read", "campaign.write"],
            "billing.read": ["billing.read"],
            "billing.write": ["billing.read", "billing.write"],
            "policy.review": ["policy.read", "policy.review"],
            "admin": ["*"],
        }

    def select_tier(self, request: TierSelectionRequest) -> TierSelectionResponse:
        """
        Main entry point for tier selection.
        """
        decision = self._make_decision(request)

        return TierSelectionResponse(
            selected_tier=decision.tier,
            rationale=decision.rationale,
            required_permissions=decision.required_permissions,
            user_has_permissions=decision.user_has_permissions,
            escalation_reason=decision.escalation_reason,
        )

    def _make_decision(self, request: TierSelectionRequest) -> TierDecision:
        """Core tier decision logic."""
        diagnosis = request.diagnosis
        user_permissions = set(request.user_permissions)
        user_role = request.user_role

        # Start with diagnosis recommendation
        recommended_tier = diagnosis.recommended_tier

        # Assess risk level
        risk_level = self._assess_risk(diagnosis)

        # Check cross-campaign impact
        cross_campaign = diagnosis.impact_radius.blast_radius_score > 30

        # Check policy sensitivity
        policy_sensitive = self._check_policy_sensitivity(diagnosis)

        # Check user permissions for recommended tier
        required_perms = self._get_required_permissions(recommended_tier, diagnosis)
        user_has_perms = self._check_permissions(user_permissions, required_perms, user_role)

        # Build rationale
        rationale_parts = [diagnosis.tier_rationale]

        # Override logic based on constraints
        final_tier = recommended_tier
        escalation_reason = None

        # If user lacks permissions, escalate
        if not user_has_perms:
            final_tier = SupportTierStr.AGENT_ASSISTED
            escalation_reason = f"Insufficient permissions for {recommended_tier.value}. Required: {required_perms}"
            rationale_parts.append(escalation_reason)

        # If policy sensitive, must be Tier 3
        if policy_sensitive and final_tier != SupportTierStr.AGENT_ASSISTED:
            final_tier = SupportTierStr.AGENT_ASSISTED
            escalation_reason = "Restricted policy category requires specialist review"
            rationale_parts.append(escalation_reason)

        # If cross-campaign impact is high, escalate
        if cross_campaign and final_tier == SupportTierStr.SELF_SERVICE:
            final_tier = SupportTierStr.SELF_HEAL
            rationale_parts.append("Cross-campaign impact detected; guarded approach required")

        if cross_campaign and diagnosis.confidence < 70:
            final_tier = SupportTierStr.AGENT_ASSISTED
            escalation_reason = "High cross-campaign impact with low confidence"
            rationale_parts.append(escalation_reason)

        # If risk is critical, must be Tier 3
        if risk_level == RiskLevelStr.CRITICAL:
            final_tier = SupportTierStr.AGENT_ASSISTED
            escalation_reason = "Critical risk level requires specialist handling"
            rationale_parts.append(escalation_reason)

        # Feature flag checks
        if final_tier == SupportTierStr.SELF_HEAL and not settings.ENABLE_SELF_HEAL:
            final_tier = SupportTierStr.AGENT_ASSISTED
            rationale_parts.append("Self Heal tier disabled; escalating to Agent Assisted")

        if final_tier == SupportTierStr.SELF_SERVICE and not settings.ENABLE_SELF_SERVICE:
            final_tier = SupportTierStr.SELF_HEAL if settings.ENABLE_SELF_HEAL else SupportTierStr.AGENT_ASSISTED
            rationale_parts.append("Self Service tier disabled")

        if final_tier == SupportTierStr.AGENT_ASSISTED and not settings.ENABLE_AGENT_ASSISTED:
            # This shouldn't happen but fallback
            final_tier = SupportTierStr.SELF_HEAL
            rationale_parts.append("Agent Assisted disabled; falling back to Self Heal")

        return TierDecision(
            tier=final_tier,
            rationale="; ".join(rationale_parts),
            risk_level=risk_level,
            required_permissions=required_perms,
            user_has_permissions=user_has_perms,
            escalation_reason=escalation_reason,
            guardrails_applied=GUARDRAILS.get(SupportTier(final_tier.value), {}).__dict__ if hasattr(GUARDRAILS.get(SupportTier(final_tier.value), {}), '__dict__') else None,
        )

    def _assess_risk(self, diagnosis: DiagnosisResult) -> RiskLevelStr:
        """Assess risk level from diagnosis."""
        # Determine impact level
        blast_radius = diagnosis.impact_radius.blast_radius_score

        if blast_radius >= 80:
            impact = "CRITICAL"
        elif blast_radius >= 50:
            impact = "HIGH"
        elif blast_radius >= 20:
            impact = "MEDIUM"
        else:
            impact = "LOW"

        # Determine reversibility
        reversible_actions = [
            IssueTypeStr.CAMPAIGN_NOT_SERVING,  # Can resume
            IssueTypeStr.PERFORMANCE_DECLINE,   # Can rollback bids
            IssueTypeStr.OPTIMIZATION_OPPORTUNITY,  # Can revert
        ]

        irreversible_actions = [
            IssueTypeStr.BILLING_ISSUE,         # Payment issues complex
            IssueTypeStr.CROSS_CAMPAIGN_IMPACT, # Wide blast radius
            IssueTypeStr.POLICY_VIOLATION,      # Policy changes permanent
        ]

        if diagnosis.root_cause.issue_type in irreversible_actions:
            reversibility = "IRREVERSIBLE"
        elif diagnosis.root_cause.issue_type in reversible_actions:
            reversibility = "REVERSIBLE"
        else:
            reversibility = "REVERSIBLE"  # Default

        return calculate_risk_level(impact, reversibility)

    def _check_policy_sensitivity(self, diagnosis: DiagnosisResult) -> bool:
        """Check if issue involves restricted policy categories."""
        restricted_categories = {
            "ADULT_CONTENT", "GAMBLING", "ALCOHOL", "HEALTHCARE",
            "POLITICAL", "FINANCIAL_SERVICES", "PHARMACEUTICALS",
        }

        for evidence in diagnosis.evidence_chain:
            if evidence.source == "POLICY":
                policy_topic = evidence.raw_data.get("policy_topic", "").upper()
                if any(cat in policy_topic for cat in restricted_categories):
                    return True

        return False

    def _get_required_permissions(
        self,
        tier: SupportTierStr,
        diagnosis: DiagnosisResult,
    ) -> List[str]:
        """Get required permissions for a tier."""
        base_perms = ["campaign.read"]

        if tier == SupportTierStr.SELF_SERVICE:
            # Need write for basic fixes
            return base_perms + ["campaign.write"]

        elif tier == SupportTierStr.SELF_HEAL:
            # Need write for optimizations
            perms = base_perms + ["campaign.write", "bidding.write"]
            if diagnosis.root_cause.issue_type == IssueTypeStr.BUDGET_ISSUE:
                perms.append("billing.write")
            return perms

        elif tier == SupportTierStr.AGENT_ASSISTED:
            # Specialist handles permissions
            return base_perms + ["escalation.create"]

        return base_perms

    def _check_permissions(
        self,
        user_permissions: set,
        required_permissions: List[str],
        user_role: str,
    ) -> bool:
        """Check if user has required permissions."""
        if user_role == "admin":
            return True

        user_perms = set(user_permissions)

        # Check direct permissions
        for req in required_permissions:
            if req in user_perms:
                continue
            # Check if any user permission implies this one
            implied = False
            for up in user_perms:
                if up in self.permission_map and req in self.permission_map[up]:
                    implied = True
                    break
            if not implied:
                return False

        return True

    def get_actions_for_tier(
        self,
        tier: SupportTierStr,
        diagnosis: DiagnosisResult,
    ) -> List[ActionTypeStr]:
        """Get allowed action types for a tier given the diagnosis."""
        guardrails = GUARDRAILS.get(SupportTier(tier.value))
        if not guardrails:
            return []

        allowed = guardrails.allowed_actions

        # Filter by diagnosis relevance
        relevant_actions = []
        for action in allowed:
            if self._is_action_relevant(action, diagnosis):
                relevant_actions.append(ActionTypeStr(action.value))

        return relevant_actions

    def _is_action_relevant(
        self,
        action: ActionType,
        diagnosis: DiagnosisResult,
    ) -> bool:
        """Check if action is relevant to the diagnosis."""
        issue_type = diagnosis.root_cause.issue_type

        relevance_map = {
            IssueTypeStr.CAMPAIGN_NOT_SERVING: [
                ActionType.RESUME_PAUSED,
                ActionType.FIX_BUDGET,
                ActionType.UPDATE_TARGETING,
                ActionType.UPDATE_SCHEDULE,
            ],
            IssueTypeStr.POLICY_VIOLATION: [
                ActionType.UPDATE_TARGETING,  # Fix targeting causing policy issue
            ],
            IssueTypeStr.PERFORMANCE_DECLINE: [
                ActionType.BID_ADJUSTMENT,
                ActionType.BUDGET_REALLOCATION,
                ActionType.AUDIENCE_EXPANSION,
                ActionType.AD_SCHEDULE_CHANGE,
            ],
            IssueTypeStr.OPTIMIZATION_OPPORTUNITY: [
                ActionType.BID_ADJUSTMENT,
                ActionType.BUDGET_REALLOCATION,
                ActionType.AUDIENCE_EXPANSION,
                ActionType.AD_SCHEDULE_CHANGE,
            ],
            IssueTypeStr.BILLING_ISSUE: [],
            IssueTypeStr.CROSS_CAMPAIGN_IMPACT: [],
        }

        return action in relevance_map.get(issue_type, [])


# Singleton instance
tier_router = TierRouter()