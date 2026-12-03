"""
Shared constants for support tiers, risk levels, and issue types.
Python version for backend - mirrors shared/constants/tiers.ts
"""
from enum import Enum
from dataclasses import dataclass
from typing import Dict, List, Set


class SupportTier(str, Enum):
    SELF_SERVICE = "SELF_SERVICE"
    SELF_HEAL = "SELF_HEAL"
    AGENT_ASSISTED = "AGENT_ASSISTED"


TIER_LABELS: Dict[SupportTier, str] = {
    SupportTier.SELF_SERVICE: "Self Service",
    SupportTier.SELF_HEAL: "Self Heal",
    SupportTier.AGENT_ASSISTED: "Agent Assisted",
}

TIER_DESCRIPTIONS: Dict[SupportTier, str] = {
    SupportTier.SELF_SERVICE: "One-click checks and basic fixes with user approval",
    SupportTier.SELF_HEAL: "Automated analysis and guarded optimization with approval gates",
    SupportTier.AGENT_ASSISTED: "Human specialist review for complex or cross-product cases",
}

TIER_COLORS: Dict[SupportTier, str] = {
    SupportTier.SELF_SERVICE: "#3b82f6",  # Blue
    SupportTier.SELF_HEAL: "#f59e0b",     # Amber
    SupportTier.AGENT_ASSISTED: "#ef4444",  # Red
}


class RiskLevel(str, Enum):
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"
    CRITICAL = "CRITICAL"


RISK_LEVEL_ORDER = [
    RiskLevel.LOW,
    RiskLevel.MEDIUM,
    RiskLevel.HIGH,
    RiskLevel.CRITICAL,
]

RISK_COLORS: Dict[RiskLevel, str] = {
    RiskLevel.LOW: "#10b981",      # Green
    RiskLevel.MEDIUM: "#f59e0b",   # Amber
    RiskLevel.HIGH: "#f97316",     # Orange
    RiskLevel.CRITICAL: "#ef4444",  # Red
}

RISK_LABELS: Dict[RiskLevel, str] = {
    RiskLevel.LOW: "Low",
    RiskLevel.MEDIUM: "Medium",
    RiskLevel.HIGH: "High",
    RiskLevel.CRITICAL: "Critical",
}


class IssueType(str, Enum):
    CAMPAIGN_NOT_SERVING = "CAMPAIGN_NOT_SERVING"
    POLICY_VIOLATION = "POLICY_VIOLATION"
    PERFORMANCE_DECLINE = "PERFORMANCE_DECLINE"
    OPTIMIZATION_OPPORTUNITY = "OPTIMIZATION_OPPORTUNITY"
    CROSS_CAMPAIGN_IMPACT = "CROSS_CAMPAIGN_IMPACT"
    BILLING_ISSUE = "BILLING_ISSUE"
    UNKNOWN = "UNKNOWN"


# Alias for API schema compatibility
IssueTypeStr = IssueType


ISSUE_TYPE_LABELS: Dict[IssueType, str] = {
    IssueType.CAMPAIGN_NOT_SERVING: "Campaign Not Serving",
    IssueType.POLICY_VIOLATION: "Policy Violation",
    IssueType.PERFORMANCE_DECLINE: "Performance Decline",
    IssueType.OPTIMIZATION_OPPORTUNITY: "Optimization Opportunity",
    IssueType.CROSS_CAMPAIGN_IMPACT: "Cross-Campaign Impact",
    IssueType.BILLING_ISSUE: "Billing Issue",
    IssueType.UNKNOWN: "Unknown Issue",
}


class ActionType(str, Enum):
    RESUME_PAUSED = "RESUME_PAUSED"
    FIX_BUDGET = "FIX_BUDGET"
    UPDATE_TARGETING = "UPDATE_TARGETING"
    UPDATE_SCHEDULE = "UPDATE_SCHEDULE"
    BID_ADJUSTMENT = "BID_ADJUSTMENT"
    BUDGET_REALLOCATION = "BUDGET_REALLOCATION"
    AUDIENCE_EXPANSION = "AUDIENCE_EXPANSION"
    AD_SCHEDULE_CHANGE = "AD_SCHEDULE_CHANGE"
    POLICY_APPEAL = "POLICY_APPEAL"
    SPECIALIST_REVIEW = "SPECIALIST_REVIEW"


ACTION_TYPE_LABELS: Dict[ActionType, str] = {
    ActionType.RESUME_PAUSED: "Resume Paused Campaign",
    ActionType.FIX_BUDGET: "Fix Budget Configuration",
    ActionType.UPDATE_TARGETING: "Update Targeting Settings",
    ActionType.UPDATE_SCHEDULE: "Update Ad Schedule",
    ActionType.BID_ADJUSTMENT: "Adjust Bids",
    ActionType.BUDGET_REALLOCATION: "Reallocate Budget",
    ActionType.AUDIENCE_EXPANSION: "Expand Audiences",
    ActionType.AD_SCHEDULE_CHANGE: "Change Ad Schedule",
    ActionType.POLICY_APPEAL: "Policy Appeal",
    ActionType.SPECIALIST_REVIEW: "Specialist Review",
}

# Action tiers mapping
ACTION_TIER_MAP: Dict[ActionType, SupportTier] = {
    ActionType.RESUME_PAUSED: SupportTier.SELF_SERVICE,
    ActionType.FIX_BUDGET: SupportTier.SELF_SERVICE,
    ActionType.UPDATE_TARGETING: SupportTier.SELF_SERVICE,
    ActionType.UPDATE_SCHEDULE: SupportTier.SELF_SERVICE,
    ActionType.BID_ADJUSTMENT: SupportTier.SELF_HEAL,
    ActionType.BUDGET_REALLOCATION: SupportTier.SELF_HEAL,
    ActionType.AUDIENCE_EXPANSION: SupportTier.SELF_HEAL,
    ActionType.AD_SCHEDULE_CHANGE: SupportTier.SELF_HEAL,
    ActionType.POLICY_APPEAL: SupportTier.AGENT_ASSISTED,
    ActionType.SPECIALIST_REVIEW: SupportTier.AGENT_ASSISTED,
}


class CampaignStatus(str, Enum):
    ENABLED = "ENABLED"
    PAUSED = "PAUSED"
    REMOVED = "REMOVED"
    PENDING = "PENDING"
    ENDED = "ENDED"
    LIMITED_BY_BUDGET = "LIMITED_BY_BUDGET"
    LIMITED_BY_AD_RANK = "LIMITED_BY_AD_RANK"
    LIMITED_BY_POLICY = "LIMITED_BY_POLICY"
    MISCONFIGURED = "MISCONFIGURED"


CAMPAIGN_STATUS_LABELS: Dict[CampaignStatus, str] = {
    CampaignStatus.ENABLED: "Enabled",
    CampaignStatus.PAUSED: "Paused",
    CampaignStatus.REMOVED: "Removed",
    CampaignStatus.PENDING: "Pending",
    CampaignStatus.ENDED: "Ended",
    CampaignStatus.LIMITED_BY_BUDGET: "Limited by Budget",
    CampaignStatus.LIMITED_BY_AD_RANK: "Limited by Ad Rank",
    CampaignStatus.LIMITED_BY_POLICY: "Limited by Policy",
    CampaignStatus.MISCONFIGURED: "Misconfigured",
}


class PolicyFindingStatus(str, Enum):
    APPROVED = "APPROVED"
    DISAPPROVED = "DISAPPROVED"
    APPROVED_LIMITED = "APPROVED_LIMITED"
    PENDING_REVIEW = "PENDING_REVIEW"
    UNDER_REVIEW = "UNDER_REVIEW"
    ELIGIBLE = "ELIGIBLE"
    ELIGIBLE_LIMITED = "ELIGIBLE_LIMITED"


class ValidationStatus(str, Enum):
    SUCCESS = "SUCCESS"
    PARTIAL = "PARTIAL"
    FAILED = "FAILED"
    ROLLED_BACK = "ROLLED_BACK"
    PENDING = "PENDING"


class EscalationPriority(str, Enum):
    P1 = "P1"  # Critical - immediate attention
    P2 = "P2"  # High - within 4 hours
    P3 = "P3"  # Medium - within 24 hours
    P4 = "P4"  # Low - within 72 hours


class UrgencyLevel(str, Enum):
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"
    CRITICAL = "CRITICAL"


class PerformancePeriod(str, Enum):
    SEVEN_DAYS = "7D"
    THIRTY_DAYS = "30D"
    NINETY_DAYS = "90D"
    CUSTOM = "CUSTOM"


class SharedConfigType(str, Enum):
    SHARED_BUDGET = "SHARED_BUDGET"
    SHARED_TARGETING = "SHARED_TARGETING"
    PORTFOLIO_BID_STRATEGY = "PORTFOLIO_BID_STRATEGY"
    NEGATIVE_KEYWORD_LIST = "NEGATIVE_KEYWORD_LIST"
    SHARED_AUDIENCE = "SHARED_AUDIENCE"


@dataclass(frozen=True)
class GuardrailConfig:
    max_bid_change_pct: float
    max_budget_change_pct: float
    max_campaigns_per_action: int
    requires_approval: bool
    requires_statistical_significance: bool
    min_confidence: float
    allowed_actions: Set[ActionType]
    rollback_on_degradation: bool


GUARDRAILS: Dict[SupportTier, GuardrailConfig] = {
    SupportTier.SELF_SERVICE: GuardrailConfig(
        max_bid_change_pct=0,
        max_budget_change_pct=0,
        max_campaigns_per_action=1,
        requires_approval=True,
        requires_statistical_significance=False,
        min_confidence=85.0,
        allowed_actions={
            ActionType.RESUME_PAUSED,
            ActionType.FIX_BUDGET,
            ActionType.UPDATE_TARGETING,
            ActionType.UPDATE_SCHEDULE,
        },
        rollback_on_degradation=False,
    ),
    SupportTier.SELF_HEAL: GuardrailConfig(
        max_bid_change_pct=15.0,
        max_budget_change_pct=20.0,
        max_campaigns_per_action=3,
        requires_approval=True,
        requires_statistical_significance=True,
        min_confidence=70.0,
        allowed_actions={
            ActionType.BID_ADJUSTMENT,
            ActionType.BUDGET_REALLOCATION,
            ActionType.AUDIENCE_EXPANSION,
            ActionType.AD_SCHEDULE_CHANGE,
        },
        rollback_on_degradation=True,
    ),
    SupportTier.AGENT_ASSISTED: GuardrailConfig(
        max_bid_change_pct=100.0,  # No limit
        max_budget_change_pct=100.0,
        max_campaigns_per_action=100,
        requires_approval=True,
        requires_statistical_significance=False,
        min_confidence=0.0,
        allowed_actions=set(ActionType),
        rollback_on_degradation=False,
    ),
}


# Risk Matrix: (Impact, Reversibility) -> RiskLevel
ImpactLevel = str  # 'CRITICAL' | 'HIGH' | 'MEDIUM' | 'LOW'
Reversibility = str  # 'IRREVERSIBLE' | 'REVERSIBLE'

RISK_MATRIX: Dict[ImpactLevel, Dict[Reversibility, RiskLevel]] = {
    "CRITICAL": {
        "IRREVERSIBLE": RiskLevel.CRITICAL,
        "REVERSIBLE": RiskLevel.HIGH,
    },
    "HIGH": {
        "IRREVERSIBLE": RiskLevel.HIGH,
        "REVERSIBLE": RiskLevel.MEDIUM,
    },
    "MEDIUM": {
        "IRREVERSIBLE": RiskLevel.MEDIUM,
        "REVERSIBLE": RiskLevel.LOW,
    },
    "LOW": {
        "IRREVERSIBLE": RiskLevel.LOW,
        "REVERSIBLE": RiskLevel.LOW,
    },
}


def get_tier_from_action(action: ActionType) -> SupportTier:
    """Get the minimum tier required for an action."""
    return ACTION_TIER_MAP.get(action, SupportTier.AGENT_ASSISTED)


def get_guardrails_for_tier(tier: SupportTier) -> GuardrailConfig:
    """Get guardrail configuration for a tier."""
    return GUARDRAILS[tier]


def calculate_risk_level(impact: ImpactLevel, reversibility: Reversibility) -> RiskLevel:
    """Calculate risk level from impact and reversibility."""
    return RISK_MATRIX[impact][reversibility]


def is_action_allowed_for_tier(action: ActionType, tier: SupportTier) -> bool:
    """Check if an action is allowed for a given tier."""
    return action in GUARDRAILS[tier].allowed_actions