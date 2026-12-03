/**
 * Risk level definitions and utilities.
 * Shared between frontend and backend.
 */

export enum RiskLevel {
  LOW = 'LOW',
  MEDIUM = 'MEDIUM',
  HIGH = 'HIGH',
  CRITICAL = 'CRITICAL',
}

export const RISK_LEVEL_ORDER: RiskLevel[] = [
  RiskLevel.LOW,
  RiskLevel.MEDIUM,
  RiskLevel.HIGH,
  RiskLevel.CRITICAL,
];

export const RISK_COLORS: Record<RiskLevel, string> = {
  [RiskLevel.LOW]: '#22c55e',
  [RiskLevel.MEDIUM]: '#f59e0b',
  [RiskLevel.HIGH]: '#f97316',
  [RiskLevel.CRITICAL]: '#ef4444',
};

export const RISK_BG_COLORS: Record<RiskLevel, string> = {
  [RiskLevel.LOW]: '#dcfce7',
  [RiskLevel.MEDIUM]: '#fef3c7',
  [RiskLevel.HIGH]: '#ffedd5',
  [RiskLevel.CRITICAL]: '#fef2f2',
};

export const RISK_LABELS: Record<RiskLevel, string> = {
  [RiskLevel.LOW]: 'Low',
  [RiskLevel.MEDIUM]: 'Medium',
  [RiskLevel.HIGH]: 'High',
  [RiskLevel.CRITICAL]: 'Critical',
};

export const RISK_DESCRIPTIONS: Record<RiskLevel, string> = {
  [RiskLevel.LOW]: 'Minimal impact, easily reversible',
  [RiskLevel.MEDIUM]: 'Moderate impact, reversible with effort',
  [RiskLevel.HIGH]: 'Significant impact, difficult to reverse',
  [RiskLevel.CRITICAL]: 'Severe impact, potentially irreversible',
};

// Impact levels for risk matrix
export type ImpactLevel = 'CRITICAL' | 'HIGH' | 'MEDIUM' | 'LOW';
export type Reversibility = 'IRREVERSIBLE' | 'REVERSIBLE';

// Risk Matrix: (Impact, Reversibility) -> RiskLevel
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

export function calculateRiskLevel(impact: ImpactLevel, reversibility: Reversibility): RiskLevel {
  return RISK_MATRIX[impact][reversibility];
}

export function getImpactLevel(blastRadiusScore: number): ImpactLevel {
  if (blastRadiusScore >= 80) return 'CRITICAL';
  if (blastRadiusScore >= 50) return 'HIGH';
  if (blastRadiusScore >= 20) return 'MEDIUM';
  return 'LOW';
}

export function getReversibility(issueType: string): Reversibility {
  const irreversibleTypes = [
    'BILLING_ISSUE',
    'CROSS_CAMPAIGN_IMPACT',
    'POLICY_VIOLATION',
  ];
  return irreversibleTypes.includes(issueType) ? 'IRREVERSIBLE' : 'REVERSIBLE';
}

export function riskLevelToNumber(level: RiskLevel): number {
  return RISK_LEVEL_ORDER.indexOf(level);
}

export function compareRiskLevels(a: RiskLevel, b: RiskLevel): number {
  return riskLevelToNumber(a) - riskLevelToNumber(b);
}

export function maxRiskLevel(levels: RiskLevel[]): RiskLevel {
  if (levels.length === 0) return RiskLevel.LOW;
  return levels.reduce((max, current) =>
    compareRiskLevels(current, max) > 0 ? current : max
  );
}