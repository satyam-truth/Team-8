"""
Diagnosis Engine Service
Analyzes signals and produces root cause diagnosis with confidence scoring.
"""
from typing import List, Dict, Any, Optional
from datetime import datetime
import logging

from backend.models.schemas import (
    SignalPackage,
    DiagnosisResult,
    RootCause,
    Evidence,
    AlternativeExplanation,
    UncertaintyFlag,
    ImpactRadius,
    IssueTypeStr,
    SupportTierStr,
    RiskLevelStr,
    CampaignStatusStr,
    PolicyFindingStatusStr,
)
from shared.constants.tiers import (
    calculate_risk_level,
    RISK_MATRIX,
    SupportTier,
    RiskLevel,
)

logger = logging.getLogger(__name__)


class DiagnosisEngine:
    """
    Core diagnosis engine that correlates signals and identifies root causes.

    Uses weighted evidence scoring and rule-based logic for hackathon prototype.
    In production, this would use ML/LLM for more sophisticated analysis.
    """

    def __init__(self):
        self.evidence_weights = {
            "CAMPAIGN_STATUS": 0.30,
            "POLICY": 0.25,
            "PERFORMANCE": 0.25,
            "BILLING": 0.10,
            "SHARED_CONFIG": 0.10,
        }

    async def analyze(self, signals: SignalPackage) -> DiagnosisResult:
        """
        Analyze signal package and produce diagnosis.
        """
        logger.info(f"Analyzing case {signals.case_id} with {len(signals.campaign_statuses)} campaigns")

        # Collect all evidence
        evidence_chain = self._collect_evidence(signals)

        # Identify root cause hypotheses
        hypotheses = self._generate_hypotheses(signals, evidence_chain)

        # Score and select best hypothesis
        root_cause, confidence = self._score_hypotheses(hypotheses, evidence_chain)

        # Generate alternative explanations
        alternatives = self._generate_alternatives(signals, root_cause)

        # Identify uncertainties
        uncertainties = self._identify_uncertainties(signals, evidence_chain)

        # Assess impact radius
        impact_radius = self._assess_impact_radius(signals, root_cause)

        # Determine recommended tier
        recommended_tier, tier_rationale = self._determine_tier(
            signals, root_cause, confidence, impact_radius, uncertainties
        )

        return DiagnosisResult(
            case_id=signals.case_id,
            root_cause=root_cause,
            confidence=confidence,
            evidence_chain=evidence_chain,
            alternative_explanations=alternatives,
            uncertainties=uncertainties,
            impact_radius=impact_radius,
            recommended_tier=recommended_tier,
            tier_rationale=tier_rationale,
            diagnosed_at=datetime.utcnow(),
        )

    def _collect_evidence(self, signals: SignalPackage) -> List[Evidence]:
        """Collect and weight evidence from all signal sources."""
        evidence = []

        # Campaign status evidence
        for cs in signals.campaign_statuses:
            weight = self.evidence_weights["CAMPAIGN_STATUS"]
            if cs.status == CampaignStatusStr.PAUSED:
                evidence.append(Evidence(
                    source="CAMPAIGN_STATUS",
                    description=f"Campaign {cs.campaign_id} is PAUSED",
                    weight=weight,
                    raw_data={"campaign_id": cs.campaign_id, "status": cs.status.value},
                ))
            elif cs.status == CampaignStatusStr.LIMITED_BY_POLICY:
                evidence.append(Evidence(
                    source="CAMPAIGN_STATUS",
                    description=f"Campaign {cs.campaign_id} limited by policy",
                    weight=weight * 1.2,
                    raw_data={"campaign_id": cs.campaign_id, "serving_status": cs.serving_status},
                ))
            elif cs.status == CampaignStatusStr.LIMITED_BY_BUDGET:
                evidence.append(Evidence(
                    source="CAMPAIGN_STATUS",
                    description=f"Campaign {cs.campaign_id} limited by budget",
                    weight=weight,
                    raw_data={"campaign_id": cs.campaign_id, "budget_status": cs.budget_status},
                ))
            elif cs.serving_status != "ELIGIBLE":
                evidence.append(Evidence(
                    source="CAMPAIGN_STATUS",
                    description=f"Campaign {cs.campaign_id} not eligible: {cs.serving_status}",
                    weight=weight,
                    raw_data={"campaign_id": cs.campaign_id, "serving_status": cs.serving_status},
                ))

        # Policy evidence
        for ps in signals.policy_signals:
            weight = self.evidence_weights["POLICY"]
            for finding in ps.findings:
                if finding.status == PolicyFindingStatusStr.DISAPPROVED:
                    evidence.append(Evidence(
                        source="POLICY",
                        description=f"Disapproved {finding.resource_type}: {finding.policy_topic}",
                        weight=weight * 1.3,
                        raw_data={
                            "resource_id": finding.resource_id,
                            "resource_type": finding.resource_type,
                            "policy_topic": finding.policy_topic,
                            "appealable": finding.appealable,
                        },
                    ))
                elif finding.status == PolicyFindingStatusStr.APPROVED_LIMITED:
                    evidence.append(Evidence(
                        source="POLICY",
                        description=f"Limited approval for {finding.resource_type}: {finding.policy_topic}",
                        weight=weight,
                        raw_data={"resource_id": finding.resource_id, "policy_topic": finding.policy_topic},
                    ))

        # Performance evidence
        for perf in signals.performance_signals:
            weight = self.evidence_weights["PERFORMANCE"]
            for metric, change in perf.trend.items():
                if abs(change) > 20:  # Significant change threshold
                    direction = "decline" if change < 0 else "improvement"
                    evidence.append(Evidence(
                        source="PERFORMANCE",
                        description=f"{metric} {direction} of {abs(change):.1f}% for campaign {perf.campaign_id}",
                        weight=weight * (abs(change) / 100),
                        raw_data={
                            "campaign_id": perf.campaign_id,
                            "metric": metric,
                            "change_pct": change,
                            "current": getattr(perf.current_period, metric, None),
                            "previous": getattr(perf.previous_period, metric, None),
                        },
                    ))

        # Billing evidence
        for bs in signals.billing_signals:
            weight = self.evidence_weights["BILLING"]
            if bs.has_payment_failure:
                evidence.append(Evidence(
                    source="BILLING",
                    description="Payment failure detected on account",
                    weight=weight * 1.5,
                    raw_data={"customer_id": bs.customer_id},
                ))
            if bs.account_status != "ACTIVE":
                evidence.append(Evidence(
                    source="BILLING",
                    description=f"Account status: {bs.account_status}",
                    weight=weight * 1.3,
                    raw_data={"account_status": bs.account_status},
                ))
            if bs.budget_utilization_pct and bs.budget_utilization_pct > 95:
                evidence.append(Evidence(
                    source="BILLING",
                    description=f"Budget utilization at {bs.budget_utilization_pct:.1f}%",
                    weight=weight,
                    raw_data={"budget_utilization_pct": bs.budget_utilization_pct},
                ))

        # Shared config evidence
        for sc in signals.shared_configs:
            weight = self.evidence_weights["SHARED_CONFIG"]
            evidence.append(Evidence(
                source="SHARED_CONFIG",
                description=f"Shared {sc.config_type.value}: {sc.resource_name} across {len(sc.shared_campaigns)} campaigns",
                weight=weight,
                raw_data={
                    "config_type": sc.config_type.value,
                    "resource_id": sc.resource_id,
                    "shared_campaigns": sc.shared_campaigns,
                },
            ))

        # Cross-campaign impact
        if signals.cross_campaign_impact.blast_radius > len(signals.campaign_statuses):
            evidence.append(Evidence(
                source="SHARED_CONFIG",
                description=f"Cross-campaign impact: {signals.cross_campaign_impact.blast_radius} campaigns affected via shared configs",
                weight=self.evidence_weights["SHARED_CONFIG"] * 1.5,
                raw_data={
                    "blast_radius": signals.cross_campaign_impact.blast_radius,
                    "risk_level": signals.cross_campaign_impact.risk_level.value,
                },
            ))

        return evidence

    def _generate_hypotheses(
        self,
        signals: SignalPackage,
        evidence: List[Evidence],
    ) -> List[Dict[str, Any]]:
        """Generate root cause hypotheses based on evidence."""
        hypotheses = []

        # Hypothesis 1: Campaign paused
        paused_campaigns = [
            e for e in evidence
            if e.source == "CAMPAIGN_STATUS" and "PAUSED" in e.description
        ]
        if paused_campaigns:
            hypotheses.append({
                "issue_type": IssueTypeStr.CAMPAIGN_NOT_SERVING,
                "description": f"{len(paused_campaigns)} campaign(s) are paused",
                "primary_campaign_id": paused_campaigns[0].raw_data.get("campaign_id"),
                "contributing_factors": ["Manual pause", "Automated rule", "Budget exhaustion"],
                "evidence_ids": [id(e) for e in paused_campaigns],
            })

        # Hypothesis 2: Policy violation
        disapproved = [
            e for e in evidence
            if e.source == "POLICY" and "Disapproved" in e.description
        ]
        if disapproved:
            hypotheses.append({
                "issue_type": IssueTypeStr.POLICY_VIOLATION,
                "description": f"{len(disapproved)} disapproved ad(s)/asset(s) found",
                "primary_campaign_id": disapproved[0].raw_data.get("resource_id", "").split("_")[0] if disapproved[0].raw_data.get("resource_id") else None,
                "contributing_factors": ["Trademark violation", "Content policy", "Restricted category"],
                "evidence_ids": [id(e) for e in disapproved],
            })

        # Hypothesis 3: Performance decline
        perf_declines = [
            e for e in evidence
            if e.source == "PERFORMANCE" and "decline" in e.description
        ]
        if perf_declines:
            # Group by campaign
            by_campaign = {}
            for e in perf_declines:
                camp = e.raw_data.get("campaign_id")
                if camp not in by_campaign:
                    by_campaign[camp] = []
                by_campaign[camp].append(e)

            for camp, evs in by_campaign.items():
                hypotheses.append({
                    "issue_type": IssueTypeStr.PERFORMANCE_DECLINE,
                    "description": f"Performance decline detected for campaign {camp}",
                    "primary_campaign_id": camp,
                    "contributing_factors": [e.raw_data.get("metric") for e in evs],
                    "evidence_ids": [id(e) for e in evs],
                })

        # Hypothesis 4: Billing issue
        billing_issues = [
            e for e in evidence
            if e.source == "BILLING" and ("Payment failure" in e.description or "Account status" in e.description)
        ]
        if billing_issues:
            hypotheses.append({
                "issue_type": IssueTypeStr.BILLING_ISSUE,
                "description": "Billing or account issue preventing campaign serving",
                "primary_campaign_id": signals.campaign_statuses[0].campaign_id if signals.campaign_statuses else None,
                "contributing_factors": ["Payment failure", "Account suspension", "Budget limit"],
                "evidence_ids": [id(e) for e in billing_issues],
            })

        # Hypothesis 5: Cross-campaign impact
        if signals.cross_campaign_impact.blast_radius > len(signals.campaign_statuses):
            hypotheses.append({
                "issue_type": IssueTypeStr.CROSS_CAMPAIGN_IMPACT,
                "description": f"Shared configuration affecting {signals.cross_campaign_impact.blast_radius} campaigns",
                "primary_campaign_id": signals.campaign_statuses[0].campaign_id if signals.campaign_statuses else None,
                "contributing_factors": [
                    sc.config_type.value for sc in signals.shared_configs
                ],
                "evidence_ids": [],
            })

        # Hypothesis 6: Optimization opportunity (if no clear issue)
        if not hypotheses:
            hypotheses.append({
                "issue_type": IssueTypeStr.OPTIMIZATION_OPPORTUNITY,
                "description": "No critical issues found; optimization opportunities may exist",
                "primary_campaign_id": signals.campaign_statuses[0].campaign_id if signals.campaign_statuses else None,
                "contributing_factors": ["Low impression share", "High CPA", "Quality score"],
                "evidence_ids": [],
            })

        return hypotheses

    def _score_hypotheses(
        self,
        hypotheses: List[Dict[str, Any]],
        evidence: List[Evidence],
    ) -> tuple[RootCause, float]:
        """Score hypotheses and return best match with confidence."""
        if not hypotheses:
            return RootCause(
                issue_type=IssueTypeStr.UNKNOWN,
                description="Unable to determine root cause",
            ), 0.0

        # Score each hypothesis
        scored = []
        for h in hypotheses:
            score = 0.0
            evidence_weights = []

            for e_id in h.get("evidence_ids", []):
                for e in evidence:
                    if id(e) == e_id:
                        score += e.weight
                        evidence_weights.append(e.weight)

            # Base score from issue type priority
            issue_priority = {
                IssueTypeStr.CAMPAIGN_NOT_SERVING: 10,
                IssueTypeStr.POLICY_VIOLATION: 10,
                IssueTypeStr.BILLING_ISSUE: 15,
                IssueTypeStr.CROSS_CAMPAIGN_IMPACT: 20,
                IssueTypeStr.PERFORMANCE_DECLINE: 5,
                IssueTypeStr.OPTIMIZATION_OPPORTUNITY: 1,
            }
            score += issue_priority.get(h["issue_type"], 0)

            scored.append((h, score, evidence_weights))

        # Sort by score
        scored.sort(key=lambda x: x[1], reverse=True)

        best = scored[0]
        hypothesis = best[0]
        raw_score = best[1]

        # Normalize confidence (0-100)
        max_possible = 50  # Theoretical max
        confidence = min(100, (raw_score / max_possible) * 100)

        return RootCause(
            issue_type=hypothesis["issue_type"],
            description=hypothesis["description"],
            primary_campaign_id=hypothesis.get("primary_campaign_id"),
            contributing_factors=hypothesis.get("contributing_factors", []),
        ), confidence

    def _generate_alternatives(
        self,
        signals: SignalPackage,
        root_cause: RootCause,
    ) -> List[AlternativeExplanation]:
        """Generate alternative explanations."""
        alternatives = []

        # If root cause is campaign paused, alternative could be policy issue
        if root_cause.issue_type == IssueTypeStr.CAMPAIGN_NOT_SERVING:
            policy_evidence = [
                e for e in self._collect_evidence(signals)
                if e.source == "POLICY" and "Disapproved" in e.description
            ]
            if policy_evidence:
                alternatives.append(AlternativeExplanation(
                    description="Campaign may be paused due to policy disapproval cascade",
                    likelihood=0.3,
                    distinguishing_evidence=["Check policy approval status", "Review disapproval timestamps"],
                ))

        # If root cause is performance decline, alternative could be seasonality
        if root_cause.issue_type == IssueTypeStr.PERFORMANCE_DECLINE:
            alternatives.append(AlternativeExplanation(
                description="Performance change may be due to seasonal trends",
                likelihood=0.4,
                distinguishing_evidence=["Compare year-over-year data", "Check industry benchmarks"],
            ))

        # If root cause is billing, alternative could be config issue
        if root_cause.issue_type == IssueTypeStr.BILLING_ISSUE:
            alternatives.append(AlternativeExplanation(
                description="Campaigns may be misconfigured rather than billing-related",
                likelihood=0.2,
                distinguishing_evidence=["Verify campaign settings", "Check budget configuration"],
            ))

        return alternatives

    def _identify_uncertainties(
        self,
        signals: SignalPackage,
        evidence: List[Evidence],
    ) -> List[UncertaintyFlag]:
        """Identify uncertainties in the diagnosis."""
        uncertainties = []

        # Check for missing data sources
        has_performance = len(signals.performance_signals) > 0
        has_policy = len(signals.policy_signals) > 0
        has_billing = len(signals.billing_signals) > 0

        if not has_performance:
            uncertainties.append(UncertaintyFlag(
                type="MISSING_DATA",
                description="No performance data available for comparison",
                impact_on_diagnosis="Cannot confirm performance-related root causes",
                recommended_action="Enable performance reporting or extend date range",
            ))

        if not has_billing:
            uncertainties.append(UncertaintyFlag(
                type="MISSING_DATA",
                description="Billing data not available",
                impact_on_diagnosis="Cannot rule out billing-related issues",
                recommended_action="Verify billing API permissions",
            ))

        # Check for conflicting signals
        status_issues = [e for e in evidence if e.source == "CAMPAIGN_STATUS"]
        policy_issues = [e for e in evidence if e.source == "POLICY"]

        if status_issues and policy_issues:
            # Check if paused campaign also has policy issues
            for si in status_issues:
                if "PAUSED" in si.description:
                    camp_id = si.raw_data.get("campaign_id")
                    for pi in policy_issues:
                        if camp_id in str(pi.raw_data):
                            uncertainties.append(UncertaintyFlag(
                                type="CONFLICTING_SIGNALS",
                                description=f"Campaign {camp_id} is paused AND has policy disapprovals",
                                impact_on_diagnosis="Unclear if pause caused disapproval or vice versa",
                                recommended_action="Check change history for timeline",
                            ))

        # Low confidence check will be done after scoring
        return uncertainties

    def _assess_impact_radius(
        self,
        signals: SignalPackage,
        root_cause: RootCause,
    ) -> ImpactRadius:
        """Assess the impact radius of the issue."""
        directly_affected = [cs.campaign_id for cs in signals.campaign_statuses]

        # Add campaigns from shared configs
        potentially_affected = []
        for sc in signals.shared_configs:
            for camp in sc.shared_campaigns:
                if camp not in directly_affected:
                    potentially_affected.append(camp)

        blast_radius = len(directly_affected) + len(potentially_affected)

        # Calculate blast radius score (0-100)
        blast_radius_score = min(100, blast_radius * 10)

        if root_cause.issue_type == IssueTypeStr.CROSS_CAMPAIGN_IMPACT:
            blast_radius_score = min(100, blast_radius_score * 1.5)

        return ImpactRadius(
            directly_affected=directly_affected,
            potentially_affected=potentially_affected,
            blast_radius_score=blast_radius_score,
            description=f"{len(directly_affected)} directly affected, {len(potentially_affected)} potentially affected via shared configs",
        )

    def _determine_tier(
        self,
        signals: SignalPackage,
        root_cause: RootCause,
        confidence: float,
        impact_radius: ImpactRadius,
        uncertainties: List[UncertaintyFlag],
    ) -> tuple[SupportTierStr, str]:
        """Determine the recommended support tier."""
        rationale_parts = []

        # Check for critical issues requiring Tier 3
        if root_cause.issue_type in [
            IssueTypeStr.CROSS_CAMPAIGN_IMPACT,
            IssueTypeStr.BILLING_ISSUE,
        ]:
            return SupportTierStr.AGENT_ASSISTED, (
                f"{root_cause.issue_type.value} requires specialist review. "
                f"Cross-campaign blast radius: {impact_radius.blast_radius_score:.0f}/100"
            )

        # Check for policy violations with restricted categories
        restricted_policy = any(
            e.raw_data.get("policy_topic") in ["ADULT_CONTENT", "GAMBLING", "ALCOHOL", "HEALTHCARE"]
            for e in self._collect_evidence(signals)
            if e.source == "POLICY"
        )
        if restricted_policy:
            return SupportTierStr.AGENT_ASSISTED, "Restricted policy category requires human review"

        # Check confidence threshold for Tier 1
        if confidence >= 85 and impact_radius.blast_radius_score <= 20:
            # Check if simple fix available
            simple_fixes = [
                IssueTypeStr.CAMPAIGN_NOT_SERVING,  # Often just resume
            ]
            if root_cause.issue_type in simple_fixes:
                return SupportTierStr.SELF_SERVICE, (
                    f"High confidence ({confidence:.0f}%) with localized impact. "
                    f"Simple fix likely available."
                )

        # Check for optimization opportunities
        if root_cause.issue_type == IssueTypeStr.OPTIMIZATION_OPPORTUNITY:
            return SupportTierStr.SELF_HEAL, (
                "Optimization opportunity identified. "
                "Guarded automated improvements with approval gate."
            )

        # Performance decline with medium confidence -> Tier 2
        if root_cause.issue_type == IssueTypeStr.PERFORMANCE_DECLINE:
            if confidence >= 70:
                return SupportTierStr.SELF_HEAL, (
                    f"Performance diagnosis with {confidence:.0f}% confidence. "
                    f"Guarded optimization with statistical validation required."
                )
            else:
                return SupportTierStr.AGENT_ASSISTED, (
                    f"Low confidence ({confidence:.0f}%) in performance diagnosis. "
                    f"Requires specialist analysis."
                )

        # Policy violation (non-restricted) -> Tier 1 for clear fixes, Tier 3 for uncertain
        if root_cause.issue_type == IssueTypeStr.POLICY_VIOLATION:
            # Check if appealable
            appealable = any(
                e.raw_data.get("appealable", False)
                for e in self._collect_evidence(signals)
                if e.source == "POLICY"
            )
            if appealable and confidence >= 80:
                return SupportTierStr.SELF_SERVICE, "Clear policy violation with known remediation path"
            else:
                return SupportTierStr.AGENT_ASSISTED, "Policy violation requires specialist review"

        # Default to Tier 2 for uncertain cases
        return SupportTierStr.SELF_HEAL, (
            f"Moderate confidence ({confidence:.0f}%) with impact radius "
            f"{impact_radius.blast_radius_score:.0f}/100. Guarded analysis recommended."
        )


# Singleton instance
diagnosis_engine = DiagnosisEngine()