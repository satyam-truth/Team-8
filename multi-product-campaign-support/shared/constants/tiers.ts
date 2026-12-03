/**
 * Shared constants for support tiers, risk levels, and issue types.
 * Used by both backend (Python) and frontend (TypeScript).
 */

// Support Tiers
export enum SupportTier {
  SELF_SERVICE = 'SELF_SERVICE',
  SELF_HEAL = 'SELF_HEAL',
  AGENT_ASSISTED = 'AGENT_ASSISTED',
}

export const TIER_LABELS: Record<SupportTier, string> = {
  [SupportTier.SELF_SERVICE]: 'Self Service',
  [SupportTier.SELF_HEAL]: 'Self Heal',
  [SupportTier.AGENT_ASSISTED]: 'Agent Assisted',
};

export const TIER_DESCRIPTIONS: Record<SupportTier, string> = {
  [SupportTier.SELF_SERVICE]: 'One-click checks and basic fixes with user approval',
  [SupportTier.SELF_HEAL]: 'Automated analysis and guarded optimization with approval gates',
  [SupportTier.AGENT_ASSISTED]: 'Human specialist review for complex or cross-product cases',
};

export const TIER_COLORS: Record<SupportTier, string> = {
  [SupportTier.SELF_SERVICE]: '#3b82f6', // Blue
  [SupportTier.SELF_HEAL]: '#f59e0b',    // Amber
  [SupportTier.AGENT_ASSISTED]: '#ef4444', // Red
};

export const TIER_ICONS: Record<SupportTier, string> = {
  [SupportTier.SELF_SERVICE]: 'mouse-pointer-click',
  [SupportTier.SELF_HEAL]: 'cpu',
  [SupportTier.AGENT_ASSISTED]: 'user-cog',
};

// Risk Levels
export enum RiskLevel {
  LOW = 'LOW',
  MEDIUM = 'MEDIUM',
  HIGH = 'HIGH',
  CRITICAL = 'CRITICAL',
}

export const RISK_LEVEL_ORDER = [
  RiskLevel.LOW,
  RiskLevel.MEDIUM,
  RiskLevel.HIGH,
  RiskLevel.CRITICAL,
];

export const RISK_COLORS: Record<RiskLevel, string> = {
  [RiskLevel.LOW]: '#10b981',     // Green
  [RiskLevel.MEDIUM]: '#f59e0b',  // Amber
  [RiskLevel.HIGH]: '#f97316',    // Orange
  [RiskLevel.CRITICAL]: '#ef4444', // Red
};

export const RISK_LABELS: Record<RiskLevel, string> = {
  [RiskLevel.LOW]: 'Low',
  [RiskLevel.MEDIUM]: 'Medium',
  [RiskLevel.HIGH]: 'High',
  [RiskLevel.CRITICAL]: 'Critical',
};

// Issue Types
export enum IssueType {
  CAMPAIGN_NOT_SERVING = 'CAMPAIGN_NOT_SERVING',
  POLICY_VIOLATION = 'POLICY_VIOLATION',
  PERFORMANCE_DECLINE = 'PERFORMANCE_DECLINE',
  OPTIMIZATION_OPPORTUNITY = 'OPTIMIZATION_OPPORTUNITY',
  CROSS_CAMPAIGN_IMPACT = 'CROSS_CAMPAIGN_IMPACT',
  BILLING_ISSUE = 'BILLING_ISSUE',
  UNKNOWN = 'UNKNOWN',
}

export const ISSUE_TYPE_LABELS: Record<IssueType, string> = {
  [IssueType.CAMPAIGN_NOT_SERVING]: 'Campaign Not Serving',
  [IssueType.POLICY_VIOLATION]: 'Policy Violation',
  [IssueType.PERFORMANCE_DECLINE]: 'Performance Decline',
  [IssueType.OPTIMIZATION_OPPORTUNITY]: 'Optimization Opportunity',
  [IssueType.CROSS_CAMPAIGN_IMPACT]: 'Cross-Campaign Impact',
  [IssueType.BILLING_ISSUE]: 'Billing Issue',
  [IssueType.UNKNOWN]: 'Unknown Issue',
};

// Action Types
export enum ActionType {
  RESUME_PAUSED = 'RESUME_PAUSED',
  FIX_BUDGET = 'FIX_BUDGET',
  UPDATE_TARGETING = 'UPDATE_TARGETING',
  UPDATE_SCHEDULE = 'UPDATE_SCHEDULE',
  BID_ADJUSTMENT = 'BID_ADJUSTMENT',
  BUDGET_REALLOCATION = 'BUDGET_REALLOCATION',
  AUDIENCE_EXPANSION = 'AUDIENCE_EXPANSION',
  AD_SCHEDULE_CHANGE = 'AD_SCHEDULE_CHANGE',
  POLICY_APPEAL = 'POLICY_APPEAL',
  SPECIALIST_REVIEW = 'SPECIALIST_REVIEW',
}

export const ACTION_TYPE_LABELS: Record<ActionType, string> = {
  [ActionType.RESUME_PAUSED]: 'Resume Paused Campaign',
  [ActionType.FIX_BUDGET]: 'Fix Budget Configuration',
  [ActionType.UPDATE_TARGETING]: 'Update Targeting Settings',
  [ActionType.UPDATE_SCHEDULE]: 'Update Ad Schedule',
  [ActionType.BID_ADJUSTMENT]: 'Adjust Bids',
  [ActionType.BUDGET_REALLOCATION]: 'Reallocate Budget',
  [ActionType.AUDIENCE_EXPANSION]: 'Expand Audiences',
  [ActionType.AD_SCHEDULE_CHANGE]: 'Change Ad Schedule',
  [ActionType.POLICY_APPEAL]: 'Policy Appeal',
  [ActionType.SPECIALIST_REVIEW]: 'Specialist Review',
};

// Action tiers mapping
export const ACTION_TIER_MAP: Record<ActionType, SupportTier> = {
  [ActionType.RESUME_PAUSED]: SupportTier.SELF_SERVICE,
  [ActionType.FIX_BUDGET]: SupportTier.SELF_SERVICE,
  [ActionType.UPDATE_TARGETING]: SupportTier.SELF_SERVICE,
  [ActionType.UPDATE_SCHEDULE]: SupportTier.SELF_SERVICE,
  [ActionType.BID_ADJUSTMENT]: SupportTier.SELF_HEAL,
  [ActionType.BUDGET_REALLOCATION]: SupportTier.SELF_HEAL,
  [ActionType.AUDIENCE_EXPANSION]: SupportTier.SELF_HEAL,
  [ActionType.AD_SCHEDULE_CHANGE]: SupportTier.SELF_HEAL,
  [ActionType.POLICY_APPEAL]: SupportTier.AGENT_ASSISTED,
  [ActionType.SPECIALIST_REVIEW]: SupportTier.AGENT_ASSISTED,
};

// Campaign Status
export enum CampaignStatus {
  ENABLED = 'ENABLED',
  PAUSED = 'PAUSED',
  REMOVED = 'REMOVED',
  PENDING = 'PENDING',
  ENDED = 'ENDED',
  LIMITED_BY_BUDGET = 'LIMITED_BY_BUDGET',
  LIMITED_BY_AD_RANK = 'LIMITED_BY_AD_RANK',
  LIMITED_BY_POLICY = 'LIMITED_BY_POLICY',
  MISCONFIGURED = 'MISCONFIGURED',
}

export const CAMPAIGN_STATUS_LABELS: Record<CampaignStatus, string> = {
  [CampaignStatus.ENABLED]: 'Enabled',
  [CampaignStatus.PAUSED]: 'Paused',
  [CampaignStatus.REMOVED]: 'Removed',
  [CampaignStatus.PENDING]: 'Pending',
  [CampaignStatus.ENDED]: 'Ended',
  [CampaignStatus.LIMITED_BY_BUDGET]: 'Limited by Budget',
  [CampaignStatus.LIMITED_BY_AD_RANK]: 'Limited by Ad Rank',
  [CampaignStatus.LIMITED_BY_POLICY]: 'Limited by Policy',
  [CampaignStatus.MISCONFIGURED]: 'Misconfigured',
};

// Policy Finding Status
export enum PolicyFindingStatus {
  APPROVED = 'APPROVED',
  DISAPPROVED = 'DISAPPROVED',
  APPROVED_LIMITED = 'APPROVED_LIMITED',
  PENDING_REVIEW = 'PENDING_REVIEW',
  UNDER_REVIEW = 'UNDER_REVIEW',
  ELIGIBLE = 'ELIGIBLE',
  ELIGIBLE_LIMITED = 'ELIGIBLE_LIMITED',
}

// Validation Result
export enum ValidationStatus {
  SUCCESS = 'SUCCESS',
  PARTIAL = 'PARTIAL',
  FAILED = 'FAILED',
  ROLLED_BACK = 'ROLLED_BACK',
  PENDING = 'PENDING',
}

// Escalation Priority
export enum EscalationPriority {
  P1 = 'P1', // Critical - immediate attention
  P2 = 'P2', // High - within 4 hours
  P3 = 'P3', // Medium - within 24 hours
  P4 = 'P4', // Low - within 72 hours
}

// Urgency Levels
export enum UrgencyLevel {
  LOW = 'LOW',
  MEDIUM = 'MEDIUM',
  HIGH = 'HIGH',
  CRITICAL = 'CRITICAL',
}

// Time Periods for Performance Analysis
export enum PerformancePeriod {
  SEVEN_DAYS = '7D',
  THIRTY_DAYS = '30D',
  NINETY_DAYS = '90D',
  CUSTOM = 'CUSTOM',
}

// Shared Config Types
export enum SharedConfigType {
  SHARED_BUDGET = 'SHARED_BUDGET',
  SHARED_TARGETING = 'SHARED_TARGETING',
  PORTFOLIO_BID_STRATEGY = 'PORTFOLIO_BID_STRATEGY',
  NEGATIVE_KEYWORD_LIST = 'NEGATIVE_KEYWORD_LIST',
  SHARED_AUDIENCE = 'SHARED_AUDIENCE',
}

// Guardrail Configuration
export interface GuardrailConfig {
  maxBidChangePct: number;
  maxBudgetChangePct: number;
  maxCampaignsPerAction: number;
  requiresApproval: boolean;
  requiresStatisticalSignificance: boolean;
  minConfidence: number;
  allowedActions: ActionType[];
  rollbackOnDegradation: boolean;
}

export const GUARDRAILS: Record<SupportTier, GuardrailConfig> = {
  [SupportTier.SELF_SERVICE]: {
    maxBidChangePct: 0,
    maxBudgetChangePct: 0,
    maxCampaignsPerAction: 1,
    requiresApproval: true,
    requiresStatisticalSignificance: false,
    minConfidence: 85,
    allowedActions: [
      ActionType.RESUME_PAUSED,
      ActionType.FIX_BUDGET,
      ActionType.UPDATE_TARGETING,
      ActionType.UPDATE_SCHEDULE,
    ],
    rollbackOnDegradation: false,
  },
  [SupportTier.SELF_HEAL]: {
    maxBidChangePct: 15,
    maxBudgetChangePct: 20,
    maxCampaignsPerAction: 3,
    requiresApproval: true,
    requiresStatisticalSignificance: true,
    minConfidence: 70,
    allowedActions: [
      ActionType.BID_ADJUSTMENT,
      ActionType.BUDGET_REALLOCATION,
      ActionType.AUDIENCE_EXPANSION,
      ActionType.AD_SCHEDULE_CHANGE,
    ],
    rollbackOnDegradation: true,
  },
  [SupportTier.AGENT_ASSISTED]: {
    maxBidChangePct: 100, // No limit
    maxBudgetChangePct: 100,
    maxCampaignsPerAction: 100,
    requiresApproval: true,
    requiresStatisticalSignificance: false,
    minConfidence: 0,
    allowedActions: Object.values(ActionType),
    rollbackOnDegradation: false,
  },
};

// Risk Matrix: (Impact, Reversibility) -> RiskLevel
export type ImpactLevel = 'CRITICAL' | 'HIGH' | 'MEDIUM' | 'LOW';
export type Reversibility = 'IRREVERSIBLE' | 'REVERSIBLE';

export const RISK_MATRIX: Record<ImpactLevel, Record<Reversibility, RiskLevel>> = {
  CRITICAL: {
    IRREVERSIBLE: RiskLevel.CRITICAL,
    REVERSIBLE: RiskLevel.HIGH,
  },
  HIGH: {
    IRREVERSIBLE: RiskLevel.HIGH,
    REVERSIBLE: RiskLevel.MEDIUM,
  },
  MEDIUM: {
    IRREVERSIBLE: RiskLevel.MEDIUM,
    REVERSIBLE: RiskLevel.LOW,
  },
  LOW: {
    IRREVERSIBLE: RiskLevel.LOW,
    REVERSIBLE: RiskLevel.LOW,
  },
};

// Helper functions
export function getTierFromAction(action: ActionType): SupportTier {
  return ACTION_TIER_MAP[action] || SupportTier.AGENT_ASSISTED;
}

export function getGuardrailsForTier(tier: SupportTier): GuardrailConfig {
  return GUARDRAILS[tier];
}

export function calculateRiskLevel(impact: ImpactLevel, reversibility: Reversibility): RiskLevel {
  return RISK_MATRIX[impact][reversibility];
}

export function isActionAllowedForTier(action: ActionType, tier: SupportTier): boolean {
  return GUARDRAILS[tier].allowedActions.includes(action);
}