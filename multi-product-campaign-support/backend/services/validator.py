"""
Validation Service
Validates action outcomes with before/after metric comparison and statistical significance.
"""
from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta
from dataclasses import dataclass
import logging
import random
import statistics

from backend.models.schemas import (
    ValidationResult,
    MetricComparison,
    ValidationStatusStr,
    ActionExecutionResult,
    PerformanceMetrics,
    PerformancePeriodStr,
)
from backend.services.signal_aggregator import signal_aggregator
from backend.config.settings import settings

logger = logging.getLogger(__name__)


@dataclass
class ValidationConfig:
    """Configuration for validation."""
    significance_level: float = 0.05  # 95% confidence
    min_sample_size: int = 30
    min_improvement_pct: float = 0.0  # Any improvement
    metrics_to_check: List[str] = None

    def __post_init__(self):
        if self.metrics_to_check is None:
            self.metrics_to_check = [
                "impressions", "clicks", "cost_micros", "conversions",
                "conversion_value", "ctr", "cpc", "cpa", "roas"
            ]


class Validator:
    """
    Validates action outcomes by comparing before/after metrics.
    """

    def __init__(self):
        self.config = ValidationConfig()

    async def validate_action(
        self,
        action_result: ActionExecutionResult,
        target_campaigns: List[str],
        customer_id: str,
        diagnosis_id: str,
    ) -> ValidationResult:
        """
        Validate an executed action by comparing before/after metrics.
        """
        logger.info(f"Validating action {action_result.action_id} for campaigns {target_campaigns}")

        if settings.USE_MOCK_DATA:
            return await self._validate_mock(action_result, target_campaigns, customer_id)
        else:
            return await self._validate_live(action_result, target_campaigns, customer_id)

    async def _validate_mock(
        self,
        action_result: ActionExecutionResult,
        target_campaigns: List[str],
        customer_id: str,
    ) -> ValidationResult:
        """Mock validation using synthetic data."""
        # Get "before" metrics from signal aggregator (simulated)
        before_signals = await signal_aggregator.gather_signals(
            target_campaigns, customer_id
        )

        # Simulate "after" metrics with improvement
        # In production, this would wait and fetch real post-action data
        import asyncio
        await asyncio.sleep(0.3)

        comparisons = []
        overall_improvement = True

        for perf_signal in before_signals.performance_signals:
            if perf_signal.campaign_id not in target_campaigns:
                continue

            before = perf_signal.current_period
            # Simulate after with some improvement
            after_metrics = self._simulate_after_metrics(before, action_result)

            for metric in self.config.metrics_to_check:
                before_val = getattr(before, metric, 0)
                after_val = getattr(after_metrics, metric, 0)

                if before_val == 0 and after_val == 0:
                    continue

                change_pct = 0.0
                if before_val != 0:
                    change_pct = ((after_val - before_val) / before_val) * 100

                # Mock statistical significance
                stat_sig = abs(change_pct) > 5 and random.random() > 0.3
                p_val = random.uniform(0.01, 0.05) if stat_sig else random.uniform(0.1, 0.5)

                if change_pct < -5:  # Degradation
                    overall_improvement = False

                comparisons.append(MetricComparison(
                    metric=metric,
                    before=before_val,
                    after=after_val,
                    change_pct=round(change_pct, 2),
                    statistically_significant=stat_sig,
                    p_value=round(p_val, 4),
                ))

        # Determine status
        if overall_improvement and len(comparisons) > 0:
            status = ValidationStatusStr.SUCCESS
            rollback_triggered = False
            rollback_reason = None
        elif not overall_improvement and settings.ENABLE_SELF_HEAL:
            status = ValidationStatusStr.ROLLED_BACK
            rollback_triggered = True
            rollback_reason = "Metrics degraded post-action; automatic rollback triggered"
        else:
            status = ValidationStatusStr.PARTIAL
            rollback_triggered = False
            rollback_reason = None

        details = self._generate_validation_details(comparisons, overall_improvement)

        return ValidationResult(
            action_id=action_result.action_id,
            status=status,
            comparisons=comparisons,
            overall_improvement=overall_improvement,
            rollback_triggered=rollback_triggered,
            rollback_reason=rollback_reason,
            details=details,
            validated_at=datetime.utcnow(),
        )

    def _simulate_after_metrics(
        self,
        before: PerformanceMetrics,
        action_result: ActionExecutionResult,
    ) -> PerformanceMetrics:
        """Simulate post-action metrics."""
        # Different improvement patterns based on action type
        action_id = action_result.action_id.lower()

        if "resume" in action_id:
            # Resume paused campaign - big jump from zero
            return PerformanceMetrics(
                period=PerformancePeriodStr.SEVEN_DAYS,
                impressions=max(before.impressions, 10000),
                clicks=max(before.clicks, 400),
                cost_micros=max(before.cost_micros, 1000000000),
                conversions=max(before.conversions, 10.0),
                conversion_value=max(before.conversion_value, 40000.0),
                ctr=max(before.ctr, 3.5),
                cpc=before.cpc if before.cpc > 0 else 2.5,
                cpa=before.cpa if before.cpa > 0 else 100.0,
                roas=before.roas if before.roas > 0 else 4.0,
                impression_share=before.impression_share or 50.0,
            )

        elif "bid" in action_id:
            # Bid adjustment - moderate changes
            factor = 1.1 if "increase" in action_id else 0.9
            return PerformanceMetrics(
                period=PerformancePeriodStr.SEVEN_DAYS,
                impressions=int(before.impressions * factor),
                clicks=int(before.clicks * factor),
                cost_micros=int(before.cost_micros * factor),
                conversions=round(before.conversions * factor, 1),
                conversion_value=round(before.conversion_value * factor, 1),
                ctr=before.ctr,
                cpc=round(before.cpc * (factor ** 0.5), 2),
                cpa=round(before.cpa / (factor ** 0.5), 2),
                roas=round(before.roas * (factor ** 0.5), 2),
                impression_share=min(100, (before.impression_share or 50) * factor),
            )

        elif "budget" in action_id:
            # Budget reallocation
            factor = 1.15
            return PerformanceMetrics(
                period=PerformancePeriodStr.SEVEN_DAYS,
                impressions=int(before.impressions * factor),
                clicks=int(before.clicks * factor),
                cost_micros=int(before.cost_micros * factor),
                conversions=round(before.conversions * factor, 1),
                conversion_value=round(before.conversion_value * factor, 1),
                ctr=before.ctr,
                cpc=before.cpc,
                cpa=before.cpa,
                roas=before.roas,
                impression_share=min(100, (before.impression_share or 50) * factor),
            )

        # Default: slight improvement
        factor = 1.05
        return PerformanceMetrics(
            period=PerformancePeriodStr.SEVEN_DAYS,
            impressions=int(before.impressions * factor),
            clicks=int(before.clicks * factor),
            cost_micros=int(before.cost_micros * factor),
            conversions=round(before.conversions * factor, 1),
            conversion_value=round(before.conversion_value * factor, 1),
            ctr=before.ctr,
            cpc=before.cpc,
            cpa=before.cpa,
            roas=before.roas,
            impression_share=before.impression_share,
        )

    def _generate_validation_details(
        self,
        comparisons: List[MetricComparison],
        overall_improvement: bool,
    ) -> str:
        """Generate human-readable validation summary."""
        if not comparisons:
            return "No metrics available for comparison"

        sig_improvements = [c for c in comparisons if c.statistically_significant and c.change_pct > 0]
        sig_degradations = [c for c in comparisons if c.statistically_significant and c.change_pct < 0]

        parts = []
        if sig_improvements:
            metrics = ", ".join([f"{c.metric} (+{c.change_pct:.1f}%)" for c in sig_improvements])
            parts.append(f"Significant improvements: {metrics}")

        if sig_degradations:
            metrics = ", ".join([f"{c.metric} ({c.change_pct:.1f}%)" for c in sig_degradations])
            parts.append(f"Significant degradations: {metrics}")

        non_sig = [c for c in comparisons if not c.statistically_significant]
        if non_sig:
            parts.append(f"{len(non_sig)} metrics changed but not statistically significant")

        if overall_improvement:
            parts.insert(0, "✅ Validation PASSED: Overall improvement confirmed")
        else:
            parts.insert(0, "❌ Validation FAILED: Metrics degraded")

        return "; ".join(parts)

    async def _validate_live(
        self,
        action_result: ActionExecutionResult,
        target_campaigns: List[str],
        customer_id: str,
    ) -> ValidationResult:
        """Live validation via Google Ads Reporting API."""
        # TODO: Implement actual reporting API calls
        # Would wait for data freshness, then fetch post-action metrics
        raise NotImplementedError("Live validation not implemented")

    def check_statistical_significance(
        self,
        before_values: List[float],
        after_values: List[float],
        alpha: float = 0.05,
    ) -> tuple[bool, float]:
        """
        Perform t-test for statistical significance.
        Returns (is_significant, p_value).
        """
        if len(before_values) < self.config.min_sample_size:
            return False, 1.0

        if len(after_values) < self.config.min_sample_size:
            return False, 1.0

        try:
            from scipy import stats
            t_stat, p_value = stats.ttest_ind(before_values, after_values)
            return p_value < alpha, p_value
        except ImportError:
            # Fallback without scipy
            before_mean = statistics.mean(before_values)
            after_mean = statistics.mean(after_values)
            before_stdev = statistics.stdev(before_values) if len(before_values) > 1 else 0
            after_stdev = statistics.stdev(after_values) if len(after_values) > 1 else 0

            # Simple heuristic
            pooled_se = ((before_stdev ** 2) / len(before_values) + (after_stdev ** 2) / len(after_values)) ** 0.5
            if pooled_se == 0:
                return False, 1.0

            t_stat = abs(after_mean - before_mean) / pooled_se
            # Approximate p-value for large samples
            p_value = 2 * (1 - 0.5 * (1 + (t_stat / (t_stat ** 2 + 1)) ** 0.5))
            return p_value < alpha, p_value


# Singleton instance
validator = Validator()