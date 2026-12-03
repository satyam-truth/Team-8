"""
Escalation Builder Service
Builds structured handoff packages for specialist review.
"""
from typing import List, Dict, Any, Optional
from datetime import datetime
import uuid

from backend.models.schemas import (
    EscalationPackage,
    EscalationPriorityStr,
    DiagnosisResult,
    ActionAttempt,
    Evidence,
    ImpactAssessment,
    ActionTypeStr,
)
from shared.constants.tiers import IssueTypeStr


class EscalationBuilder:
    """
    Builds comprehensive escalation packages for specialist handoff.
    """

    def __init__(self):
        self.specialist_skills = {
            IssueTypeStr.POLICY_VIOLATION: "policy_specialist",
            IssueTypeStr.BILLING_ISSUE: "billing_specialist",
            IssueTypeStr.CROSS_CAMPAIGN_IMPACT: "cross_product_specialist",
            IssueTypeStr.PERFORMANCE_DECLINE: "performance_specialist",
        }

    async def build_package(
        self,
        case_id: str,
        diagnosis: DiagnosisResult,
        actions_attempted: List[ActionAttempt],
        reason: str,
        priority: EscalationPriorityStr = EscalationPriorityStr.P3,
    ) -> EscalationPackage:
        """
        Build a complete escalation handoff package.
        """
        # Extract symptoms from diagnosis
        symptoms = self._extract_symptoms(diagnosis)

        # Build evidence summary
        evidence = diagnosis.evidence_chain

        # Identify outstanding questions
        questions = self._generate_questions(diagnosis, actions_attempted)

        # Get cross-product impact
        cross_product_impact = diagnosis.impact_radius

        # Recommend specialist
        specialist = self.specialist_skills.get(
            diagnosis.root_cause.issue_type,
            "general_specialist"
        )

        # Estimate effort
        effort_hours = self._estimate_effort(diagnosis, actions_attempted)

        return EscalationPackage(
            case_id=case_id,
            created_at=datetime.utcnow(),
            symptoms=symptoms,
            evidence=evidence,
            diagnosis=diagnosis,
            actions_attempted=actions_attempted,
            outstanding_questions=questions,
            cross_product_impact=cross_product_impact,
            recommended_specialist=specialist,
            priority=priority,
            estimated_effort_hours=effort_hours,
        )

    def _extract_symptoms(self, diagnosis: DiagnosisResult) -> List[str]:
        """Extract human-readable symptoms from diagnosis."""
        symptoms = []

        # Root cause symptom
        symptoms.append(diagnosis.root_cause.description)

        # Add evidence-based symptoms
        for evidence in diagnosis.evidence_chain:
            if evidence.weight > 0.2:  # Only significant evidence
                symptoms.append(evidence.description)

        # Add uncertainty symptoms
        for uncertainty in diagnosis.uncertainties:
            symptoms.append(f"UNCERTAINTY: {uncertainty.description}")

        return symptoms

    def _generate_questions(
        self,
        diagnosis: DiagnosisResult,
        actions_attempted: List[ActionAttempt],
    ) -> List[str]:
        """Generate outstanding questions for specialist."""
        questions = []

        # Questions based on root cause
        issue_type = diagnosis.root_cause.issue_type

        if issue_type == IssueTypeStr.CAMPAIGN_NOT_SERVING:
            questions.extend([
                "Was the pause manual or automated?",
                "Are there any automated rules that could have paused the campaign?",
                "Has the budget been exhausted recently?",
            ])

        elif issue_type == IssueTypeStr.POLICY_VIOLATION:
            questions.extend([
                "Can the disapproved content be modified to comply?",
                "Is an appeal appropriate for this violation type?",
                "Are there alternative creatives/assets available?",
            ])

        elif issue_type == IssueTypeStr.PERFORMANCE_DECLINE:
            questions.extend([
                "What is the year-over-year trend for this period?",
                "Have there been any changes to landing pages or offers?",
                "Are competitors bidding more aggressively?",
                "Is the conversion tracking working correctly?",
            ])

        elif issue_type == IssueTypeStr.CROSS_CAMPAIGN_IMPACT:
            questions.extend([
                "Which shared configuration is causing the issue?",
                "Can the shared config be modified without affecting other campaigns?",
                "Is a new shared config needed instead?",
            ])

        elif issue_type == IssueTypeStr.BILLING_ISSUE:
            questions.extend([
                "What is the payment failure reason?",
                "Is there a backup payment method?",
                "Has the account been suspended?",
            ])

        # Questions based on actions attempted
        if actions_attempted:
            questions.append(
                f"Why did {len(actions_attempted)} previous action(s) not resolve the issue?"
            )

        # Questions based on uncertainties
        for uncertainty in diagnosis.uncertainties:
            questions.append(f"CLARIFICATION NEEDED: {uncertainty.recommended_action}")

        # Confidence-based questions
        if diagnosis.confidence < 70:
            questions.append(
                f"Diagnosis confidence is only {diagnosis.confidence:.0f}%. "
                f"What additional data would increase confidence?"
            )

        return questions

    def _estimate_effort(
        self,
        diagnosis: DiagnosisResult,
        actions_attempted: List[ActionAttempt],
    ) -> float:
        """Estimate specialist effort in hours."""
        base_effort = {
            IssueTypeStr.CAMPAIGN_NOT_SERVING: 1.0,
            IssueTypeStr.POLICY_VIOLATION: 2.0,
            IssueTypeStr.PERFORMANCE_DECLINE: 3.0,
            IssueTypeStr.OPTIMIZATION_OPPORTUNITY: 2.0,
            IssueTypeStr.CROSS_CAMPAIGN_IMPACT: 4.0,
            IssueTypeStr.BILLING_ISSUE: 2.0,
        }

        effort = base_effort.get(diagnosis.root_cause.issue_type, 2.0)

        # Add complexity multipliers
        if diagnosis.impact_radius.blast_radius_score > 50:
            effort *= 1.5

        if len(diagnosis.uncertainties) > 2:
            effort *= 1.3

        if len(actions_attempted) > 2:
            effort *= 1.2

        if diagnosis.confidence < 60:
            effort *= 1.5

        return round(effort, 1)


# Singleton instance
escalation_builder = EscalationBuilder()