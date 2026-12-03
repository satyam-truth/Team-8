"""
Pydantic models for API requests and responses.
Shared between backend services and API layer.
"""
from typing import List, Optional, Dict, Any, Literal
from datetime import datetime
from pydantic import BaseModel, Field, field_validator
from enum import Enum

# Import shared constants
from shared.constants.tiers import (
    SupportTier,
    RiskLevel,
    IssueType,
    ActionType,
    CampaignStatus,
    PolicyFindingStatus,
    ValidationStatus,
    EscalationPriority,
    UrgencyLevel,
    PerformancePeriod,
    SharedConfigType,
)


# ============ Enums (mirrored for API) ============

class SupportTierStr(str, Enum):
    SELF_SERVICE = "SELF_SERVICE"
    SELF_HEAL = "SELF_HEAL"
    AGENT_ASSISTED = "AGENT_ASSISTED"


class RiskLevelStr(str, Enum):
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"
    CRITICAL = "CRITICAL"


class IssueTypeStr(str, Enum):
    CAMPAIGN_NOT_SERVING = "CAMPAIGN_NOT_SERVING"
    POLICY_VIOLATION = "POLICY_VIOLATION"
    PERFORMANCE_DECLINE = "PERFORMANCE_DECLINE"
    OPTIMIZATION_OPPORTUNITY = "OPTIMIZATION_OPPORTUNITY"
    CROSS_CAMPAIGN_IMPACT = "CROSS_CAMPAIGN_IMPACT"
    BILLING_ISSUE = "BILLING_ISSUE"
    UNKNOWN = "UNKNOWN"


class ActionTypeStr(str, Enum):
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


class CampaignStatusStr(str, Enum):
    ENABLED = "ENABLED"
    PAUSED = "PAUSED"
    REMOVED = "REMOVED"
    PENDING = "PENDING"
    ENDED = "ENDED"
    LIMITED_BY_BUDGET = "LIMITED_BY_BUDGET"
    LIMITED_BY_AD_RANK = "LIMITED_BY_AD_RANK"
    LIMITED_BY_POLICY = "LIMITED_BY_POLICY"
    MISCONFIGURED = "MISCONFIGURED"


class PolicyFindingStatusStr(str, Enum):
    APPROVED = "APPROVED"
    DISAPPROVED = "DISAPPROVED"
    APPROVED_LIMITED = "APPROVED_LIMITED"
    PENDING_REVIEW = "PENDING_REVIEW"
    UNDER_REVIEW = "UNDER_REVIEW"
    ELIGIBLE = "ELIGIBLE"
    ELIGIBLE_LIMITED = "ELIGIBLE_LIMITED"


class ValidationStatusStr(str, Enum):
    SUCCESS = "SUCCESS"
    PARTIAL = "PARTIAL"
    FAILED = "FAILED"
    ROLLED_BACK = "ROLLED_BACK"
    PENDING = "PENDING"


class EscalationPriorityStr(str, Enum):
    P1 = "P1"
    P2 = "P2"
    P3 = "P3"
    P4 = "P4"


class UrgencyLevelStr(str, Enum):
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"
    CRITICAL = "CRITICAL"


class PerformancePeriodStr(str, Enum):
    SEVEN_DAYS = "7D"
    THIRTY_DAYS = "30D"
    NINETY_DAYS = "90D"
    CUSTOM = "CUSTOM"


class SharedConfigTypeStr(str, Enum):
    SHARED_BUDGET = "SHARED_BUDGET"
    SHARED_TARGETING = "SHARED_TARGETING"
    PORTFOLIO_BID_STRATEGY = "PORTFOLIO_BID_STRATEGY"
    NEGATIVE_KEYWORD_LIST = "NEGATIVE_KEYWORD_LIST"
    SHARED_AUDIENCE = "SHARED_AUDIENCE"


# ============ Core Models ============

class CampaignIdentifier(BaseModel):
    """Campaign identifier with customer ID."""
    customer_id: str = Field(..., description="Google Ads customer ID")
    campaign_id: str = Field(..., description="Campaign ID")
    campaign_name: Optional[str] = None


class IntakeRequest(BaseModel):
    """Issue intake request."""
    issue_description: str = Field(..., min_length=10, max_length=5000)
    campaign_ids: List[str] = Field(..., min_length=1)
    customer_id: str
    user_id: str
    urgency: UrgencyLevelStr = UrgencyLevelStr.MEDIUM
    additional_context: Optional[Dict[str, Any]] = None


class IntakeResponse(BaseModel):
    """Issue intake response."""
    case_id: str
    status: str = "INTAKE_COMPLETE"
    message: str
    campaigns_found: int
    signals_requested: List[str]


# ============ Signal Models ============

class CampaignStatusSignal(BaseModel):
    """Campaign status signal."""
    campaign_id: str
    status: CampaignStatusStr
    serving_status: str
    budget_status: Optional[str] = None
    policy_summary: Optional[str] = None
    last_updated: datetime


class PolicyFinding(BaseModel):
    """Policy finding for an ad/asset."""
    resource_id: str
    resource_type: str  # AD, ASSET, KEYWORD, etc.
    policy_topic: str
    status: PolicyFindingStatusStr
    evidence: Optional[str] = None
    appealable: bool = False
    external_policy_name: Optional[str] = None


class PolicySignal(BaseModel):
    """Policy signals for campaigns."""
    campaign_id: str
    findings: List[PolicyFinding]
    has_disapproved: bool
    has_restricted: bool


class PerformanceMetrics(BaseModel):
    """Performance metrics for a time period."""
    period: PerformancePeriodStr
    impressions: int
    clicks: int
    cost_micros: int
    conversions: float
    conversion_value: float
    ctr: float
    cpc: float
    cpa: float
    roas: float
    impression_share: Optional[float] = None
    top_impression_share: Optional[float] = None
    absolute_top_impression_share: Optional[float] = None


class PerformanceSignal(BaseModel):
    """Performance signals with trend analysis."""
    campaign_id: str
    current_period: PerformanceMetrics
    previous_period: PerformanceMetrics
    trend: Dict[str, float]  # metric -> % change
    significant_changes: List[str]  # metrics with statistically significant changes


class BillingSignal(BaseModel):
    """Billing status signal."""
    customer_id: str
    account_status: str  # ACTIVE, SUSPENDED, CANCELLED, etc.
    payment_method_status: str
    current_balance_micros: int
    credit_limit_micros: Optional[int] = None
    has_payment_failure: bool
    last_payment_date: Optional[datetime] = None
    budget_utilization_pct: Optional[float] = None


class SharedConfigSignal(BaseModel):
    """Shared configuration signal."""
    config_type: SharedConfigTypeStr
    resource_id: str
    resource_name: str
    shared_campaigns: List[str]
    details: Dict[str, Any]


class ImpactAssessment(BaseModel):
    """Cross-campaign impact assessment."""
    affected_campaigns: List[str]
    shared_dependencies: List[SharedConfigSignal]
    blast_radius: int
    risk_level: RiskLevelStr
    description: str


class SignalPackage(BaseModel):
    """Complete signal package for diagnosis."""
    case_id: str
    campaign_statuses: List[CampaignStatusSignal]
    policy_signals: List[PolicySignal]
    performance_signals: List[PerformanceSignal]
    billing_signals: List[BillingSignal]
    shared_configs: List[SharedConfigSignal]
    cross_campaign_impact: ImpactAssessment
    gathered_at: datetime = Field(default_factory=datetime.utcnow)


# ============ Diagnosis Models ============

class Evidence(BaseModel):
    """Evidence supporting a diagnosis."""
    source: str  # CAMPAIGN_STATUS, POLICY, PERFORMANCE, BILLING, SHARED_CONFIG
    description: str
    weight: float = Field(..., ge=0, le=1)
    raw_data: Optional[Dict[str, Any]] = None


class RootCause(BaseModel):
    """Identified root cause."""
    issue_type: IssueTypeStr
    description: str
    primary_campaign_id: Optional[str] = None
    contributing_factors: List[str] = []


class AlternativeExplanation(BaseModel):
    """Alternative explanation for the issue."""
    description: str
    likelihood: float = Field(..., ge=0, le=1)
    distinguishing_evidence: List[str] = []


class UncertaintyFlag(BaseModel):
    """Flag indicating uncertainty in diagnosis."""
    type: str  # MISSING_DATA, CONFLICTING_SIGNALS, LOW_CONFIDENCE, etc.
    description: str
    impact_on_diagnosis: str
    recommended_action: str


class ImpactRadius(BaseModel):
    """Impact radius assessment."""
    directly_affected: List[str]
    potentially_affected: List[str]
    blast_radius_score: float = Field(..., ge=0, le=100)
    description: str


class DiagnosisResult(BaseModel):
    """Complete diagnosis result."""
    case_id: str
    root_cause: RootCause
    confidence: float = Field(..., ge=0, le=100)
    evidence_chain: List[Evidence]
    alternative_explanations: List[AlternativeExplanation]
    uncertainties: List[UncertaintyFlag]
    impact_radius: ImpactRadius
    recommended_tier: SupportTierStr
    tier_rationale: str
    diagnosed_at: datetime = Field(default_factory=datetime.utcnow)


# ============ Tier Models ============

class TierSelectionRequest(BaseModel):
    """Request for tier selection."""
    diagnosis: DiagnosisResult
    user_permissions: List[str] = []  # e.g., ["campaign.write", "billing.read"]
    user_role: str = "campaign_manager"


class TierSelectionResponse(BaseModel):
    """Tier selection response."""
    selected_tier: SupportTierStr
    rationale: str
    required_permissions: List[str]
    user_has_permissions: bool
    escalation_reason: Optional[str] = None


# ============ Action Models ============

class ActionProposal(BaseModel):
    """Proposed action for a tier."""
    id: str
    tier: SupportTierStr
    action_type: ActionTypeStr
    description: str
    target_campaigns: List[str]
    parameters: Dict[str, Any]
    risk_level: RiskLevelStr
    expected_impact: Dict[str, Any]
    requires_approval: bool
    guardrails: Dict[str, Any]
    estimated_execution_time_seconds: int


class ActionExecutionRequest(BaseModel):
    """Request to execute an action."""
    action_id: str
    user_id: str
    approval_token: Optional[str] = None  # For tier 2/3 actions


class ActionExecutionResult(BaseModel):
    """Result of action execution."""
    action_id: str
    status: ValidationStatusStr
    executed_at: datetime
    api_response: Optional[Dict[str, Any]] = None
    error_message: Optional[str] = None
    rollback_available: bool = False


# ============ Validation Models ============

class MetricComparison(BaseModel):
    """Before/after metric comparison."""
    metric: str
    before: float
    after: float
    change_pct: float
    statistically_significant: bool
    p_value: Optional[float] = None


class ValidationResult(BaseModel):
    """Post-action validation result."""
    action_id: str
    status: ValidationStatusStr
    comparisons: List[MetricComparison]
    overall_improvement: bool
    rollback_triggered: bool
    rollback_reason: Optional[str] = None
    details: str
    validated_at: datetime = Field(default_factory=datetime.utcnow)


# ============ Escalation Models ============

class ActionAttempt(BaseModel):
    """Record of an attempted action."""
    action_id: str
    action_type: ActionTypeStr
    description: str
    status: ValidationStatusStr
    executed_at: datetime
    result_summary: str


class EscalationRequest(BaseModel):
    """Request to escalate to agent assisted."""
    case_id: str
    diagnosis: DiagnosisResult
    actions_attempted: List[ActionAttempt]
    reason: str
    priority: EscalationPriorityStr = EscalationPriorityStr.P3


class EscalationPackage(BaseModel):
    """Complete escalation handoff package."""
    case_id: str
    created_at: datetime
    symptoms: List[str]
    evidence: List[Evidence]
    diagnosis: DiagnosisResult
    actions_attempted: List[ActionAttempt]
    outstanding_questions: List[str]
    cross_product_impact: ImpactAssessment
    recommended_specialist: Optional[str] = None
    priority: EscalationPriorityStr
    estimated_effort_hours: float


class EscalationResponse(BaseModel):
    """Escalation creation response."""
    escalation_id: str
    case_id: str
    status: str = "QUEUED"
    queue_position: int
    estimated_wait_time_minutes: int
    specialist_assigned: Optional[str] = None


# ============ Case History Models ============

class CaseSummary(BaseModel):
    """Case summary for history view."""
    case_id: str
    created_at: datetime
    updated_at: datetime
    issue_type: IssueTypeStr
    status: str  # OPEN, IN_PROGRESS, RESOLVED, ESCALATED, CLOSED
    tier_used: SupportTierStr
    campaigns_affected: List[str]
    resolution_summary: Optional[str] = None
    total_actions: int
    successful_actions: int


class CaseDetail(CaseSummary):
    """Full case detail."""
    intake_request: IntakeRequest
    signal_package: SignalPackage
    diagnosis: DiagnosisResult
    tier_selection: TierSelectionResponse
    actions: List[ActionExecutionResult]
    validations: List[ValidationResult]
    escalation: Optional[EscalationPackage] = None
    audit_log: List[Dict[str, Any]] = []