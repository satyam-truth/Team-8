"""
Signal Aggregator Service
Gathers signals from multiple Google Ads APIs and mock data sources.
"""
from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta
import random
import json
from pathlib import Path
import os

from backend.config.settings import settings
from backend.models.schemas import (
    SignalPackage,
    CampaignStatusSignal,
    PolicySignal,
    PolicyFinding,
    PerformanceSignal,
    PerformanceMetrics,
    BillingSignal,
    SharedConfigSignal,
    ImpactAssessment,
    CampaignStatusStr,
    PolicyFindingStatusStr,
    PerformancePeriodStr,
    SharedConfigTypeStr,
    RiskLevelStr,
)


class SignalAggregator:
    """Aggregates signals from multiple data sources."""

    def __init__(self):
        self.mock_data_dir = Path(settings.MOCK_DATA_DIR)
        self._mock_data = {}
        self._load_mock_data()

    def _load_mock_data(self):
        """Load mock data from JSON files."""
        # Resolve path relative to project root (parent of backend/)
        mock_dir = Path(settings.MOCK_DATA_DIR)
        if not mock_dir.is_absolute():
            project_root = Path(__file__).resolve().parent.parent.parent
            mock_dir = project_root / mock_dir
        self.mock_data_dir = mock_dir
        self._mock_data = {}
        try:
            for file in self.mock_data_dir.glob("mock-*.json"):
                key = file.stem.replace("mock-", "")
                with open(file) as f:
                    self._mock_data[key] = json.load(f)
        except Exception:
            # Generate default mock data if files don't exist
            self._mock_data = self._generate_default_mock_data()

    def _generate_default_mock_data(self) -> Dict[str, Any]:
        """Generate default mock data for testing."""
        return {
            "campaigns": [
                {
                    "customer_id": "1234567890",
                    "campaign_id": "CAMPAIGN_001",
                    "campaign_name": "Brand Campaign - US",
                    "status": "ENABLED",
                    "serving_status": "ELIGIBLE",
                    "budget_amount_micros": 50000000,
                    "budget_status": "ACTIVE",
                },
                {
                    "customer_id": "1234567890",
                    "campaign_id": "CAMPAIGN_002",
                    "campaign_name": "Shopping Campaign - Holiday",
                    "status": "PAUSED",
                    "serving_status": "PAUSED",
                    "budget_amount_micros": 100000000,
                    "budget_status": "ACTIVE",
                },
                {
                    "customer_id": "1234567890",
                    "campaign_id": "CAMPAIGN_003",
                    "campaign_name": "Display Remarketing",
                    "status": "ENABLED",
                    "serving_status": "LIMITED_BY_POLICY",
                    "budget_amount_micros": 25000000,
                    "budget_status": "ACTIVE",
                },
            ],
            "policies": [
                {
                    "campaign_id": "CAMPAIGN_001",
                    "findings": [
                        {
                            "resource_id": "AD_001",
                            "resource_type": "AD",
                            "policy_topic": "TRADEMARK",
                            "status": "DISAPPROVED",
                            "evidence": "Trademark term 'Google' in headline",
                            "appealable": True,
                        }
                    ],
                },
                {
                    "campaign_id": "CAMPAIGN_003",
                    "findings": [
                        {
                            "resource_id": "ASSET_001",
                            "resource_type": "IMAGE_ASSET",
                            "policy_topic": "ADULT_CONTENT",
                            "status": "DISAPPROVED",
                            "evidence": "Image flagged for suggestive content",
                            "appealable": False,
                        }
                    ],
                },
            ],
            "performance": {
                "CAMPAIGN_001": {
                    "current": {
                        "impressions": 45000,
                        "clicks": 1800,
                        "cost_micros": 4500000000,
                        "conversions": 45.0,
                        "conversion_value": 180000.0,
                        "ctr": 4.0,
                        "cpc": 2.5,
                        "cpa": 100.0,
                        "roas": 4.0,
                        "impression_share": 65.0,
                    },
                    "previous": {
                        "impressions": 52000,
                        "clicks": 2340,
                        "cost_micros": 5200000000,
                        "conversions": 62.0,
                        "conversion_value": 248000.0,
                        "ctr": 4.5,
                        "cpc": 2.22,
                        "cpa": 83.87,
                        "roas": 4.77,
                        "impression_share": 72.0,
                    },
                },
                "CAMPAIGN_002": {
                    "current": {
                        "impressions": 0,
                        "clicks": 0,
                        "cost_micros": 0,
                        "conversions": 0.0,
                        "conversion_value": 0.0,
                        "ctr": 0.0,
                        "cpc": 0.0,
                        "cpa": 0.0,
                        "roas": 0.0,
                        "impression_share": 0.0,
                    },
                    "previous": {
                        "impressions": 120000,
                        "clicks": 3600,
                        "cost_micros": 8000000000,
                        "conversions": 120.0,
                        "conversion_value": 480000.0,
                        "ctr": 3.0,
                        "cpc": 2.22,
                        "cpa": 66.67,
                        "roas": 6.0,
                        "impression_share": 45.0,
                    },
                },
            },
            "billing": {
                "customer_id": "1234567890",
                "account_status": "ACTIVE",
                "payment_method_status": "VALID",
                "current_balance_micros": -1500000000,  # Negative = credit
                "credit_limit_micros": 50000000000,
                "has_payment_failure": False,
                "budget_utilization_pct": 65.0,
            },
            "shared_configs": [
                {
                    "config_type": "SHARED_BUDGET",
                    "resource_id": "SHARED_BUDGET_001",
                    "resource_name": "Holiday Season Budget",
                    "shared_campaigns": ["CAMPAIGN_001", "CAMPAIGN_002"],
                    "details": {"amount_micros": 150000000, "delivery_method": "STANDARD"},
                },
                {
                    "config_type": "PORTFOLIO_BID_STRATEGY",
                    "resource_id": "BID_STRATEGY_001",
                    "resource_name": "Maximize Conversions",
                    "shared_campaigns": ["CAMPAIGN_001", "CAMPAIGN_003"],
                    "details": {"target_cpa_micros": 100000000},
                },
            ],
        }

    async def gather_signals(
        self,
        campaign_ids: List[str],
        customer_id: str,
        issue_context: Optional[Dict[str, Any]] = None,
    ) -> SignalPackage:
        """
        Gather all signals for the given campaigns.

        In production, this would call actual Google Ads APIs.
        For hackathon, uses mock data.
        """
        if settings.USE_MOCK_DATA:
            return await self._gather_mock_signals(campaign_ids, customer_id)
        else:
            return await self._gather_live_signals(campaign_ids, customer_id)

    async def _gather_mock_signals(
        self,
        campaign_ids: List[str],
        customer_id: str,
    ) -> SignalPackage:
        """Gather signals from mock data."""
        case_id = f"CASE_{datetime.utcnow().strftime('%Y%m%d_%H%M%S')}"

        # Campaign statuses
        campaign_statuses = []
        for camp in self._mock_data.get("campaigns", []):
            if camp["campaign_id"] in campaign_ids:
                campaign_statuses.append(CampaignStatusSignal(
                    campaign_id=camp["campaign_id"],
                    status=CampaignStatusStr(camp["status"]),
                    serving_status=camp["serving_status"],
                    budget_status=camp.get("budget_status"),
                    policy_summary=self._get_policy_summary(camp["campaign_id"]),
                    last_updated=datetime.utcnow(),
                ))

        # Policy signals
        policy_signals = []
        for pol in self._mock_data.get("policies", []):
            if pol["campaign_id"] in campaign_ids:
                findings = [
                    PolicyFinding(
                        resource_id=f["resource_id"],
                        resource_type=f["resource_type"],
                        policy_topic=f["policy_topic"],
                        status=PolicyFindingStatusStr(f["status"]),
                        evidence=f.get("evidence"),
                        appealable=f.get("appealable", False),
                    )
                    for f in pol.get("findings", [])
                ]
                policy_signals.append(PolicySignal(
                    campaign_id=pol["campaign_id"],
                    findings=findings,
                    has_disapproved=any(f["status"] == "DISAPPROVED" for f in pol.get("findings", [])),
                    has_restricted=any(f["policy_topic"] in ["ADULT_CONTENT", "GAMBLING", "ALCOHOL"] for f in pol.get("findings", [])),
                ))

        # Performance signals
        performance_signals = []
        for camp_id in campaign_ids:
            perf_data = self._mock_data.get("performance", {}).get(camp_id, {})
            if perf_data:
                current = perf_data.get("current", {})
                previous = perf_data.get("previous", {})

                current_metrics = PerformanceMetrics(
                    period=PerformancePeriodStr.SEVEN_DAYS,
                    **current
                )
                previous_metrics = PerformanceMetrics(
                    period=PerformancePeriodStr.SEVEN_DAYS,
                    **previous
                )

                # Calculate trends
                trend = {}
                for key in ["impressions", "clicks", "cost_micros", "conversions", "conversion_value", "ctr", "cpc", "cpa", "roas"]:
                    curr = current.get(key, 0)
                    prev = previous.get(key, 0)
                    if prev > 0:
                        trend[key] = round(((curr - prev) / prev) * 100, 2)
                    else:
                        trend[key] = 0.0 if curr == 0 else 100.0

                significant_changes = [
                    k for k, v in trend.items()
                    if abs(v) > 15  # Threshold for significance
                ]

                performance_signals.append(PerformanceSignal(
                    campaign_id=camp_id,
                    current_period=current_metrics,
                    previous_period=previous_metrics,
                    trend=trend,
                    significant_changes=significant_changes,
                ))

        # Billing signals
        billing_data = self._mock_data.get("billing", {})
        billing_signals = [BillingSignal(
            customer_id=customer_id,
            **billing_data
        )]

        # Shared configs
        shared_configs = []
        for sc in self._mock_data.get("shared_configs", []):
            # Only include if any campaign matches
            if any(c in campaign_ids for c in sc["shared_campaigns"]):
                shared_configs.append(SharedConfigSignal(
                    config_type=SharedConfigTypeStr(sc["config_type"]),
                    resource_id=sc["resource_id"],
                    resource_name=sc["resource_name"],
                    shared_campaigns=sc["shared_campaigns"],
                    details=sc["details"],
                ))

        # Cross-campaign impact
        cross_campaign_impact = self._assess_cross_campaign_impact(
            campaign_ids, shared_configs
        )

        return SignalPackage(
            case_id=case_id,
            campaign_statuses=campaign_statuses,
            policy_signals=policy_signals,
            performance_signals=performance_signals,
            billing_signals=billing_signals,
            shared_configs=shared_configs,
            cross_campaign_impact=cross_campaign_impact,
            gathered_at=datetime.utcnow(),
        )

    def _get_policy_summary(self, campaign_id: str) -> Optional[str]:
        """Get policy summary for a campaign."""
        for pol in self._mock_data.get("policies", []):
            if pol["campaign_id"] == campaign_id:
                findings = pol.get("findings", [])
                if not findings:
                    return "No policy issues"
                disapproved = [f for f in findings if f["status"] == "DISAPPROVED"]
                if disapproved:
                    return f"{len(disapproved)} disapproved items"
                return "Policy review pending"
        return None

    def _assess_cross_campaign_impact(
        self,
        campaign_ids: List[str],
        shared_configs: List[SharedConfigSignal],
    ) -> ImpactAssessment:
        """Assess cross-campaign impact."""
        # Find all campaigns sharing configs with the target campaigns
        all_shared_campaigns = set()
        for sc in shared_configs:
            all_shared_campaigns.update(sc.shared_campaigns)

        directly_affected = list(set(campaign_ids))
        potentially_affected = list(all_shared_campaigns - set(campaign_ids))

        blast_radius = len(all_shared_campaigns)

        # Calculate risk based on shared config types
        risk_factors = 0
        for sc in shared_configs:
            if sc.config_type in [SharedConfigTypeStr.SHARED_BUDGET, SharedConfigTypeStr.PORTFOLIO_BID_STRATEGY]:
                risk_factors += 2
            else:
                risk_factors += 1

        if risk_factors >= 4:
            risk_level = RiskLevelStr.HIGH
        elif risk_factors >= 2:
            risk_level = RiskLevelStr.MEDIUM
        else:
            risk_level = RiskLevelStr.LOW

        return ImpactAssessment(
            affected_campaigns=directly_affected,
            shared_dependencies=shared_configs,
            blast_radius=blast_radius,
            risk_level=risk_level,
            description=f"Found {len(shared_configs)} shared configurations affecting {blast_radius} total campaigns",
        )

    async def _gather_live_signals(
        self,
        campaign_ids: List[str],
        customer_id: str,
    ) -> SignalPackage:
        """Gather signals from live Google Ads APIs."""
        # TODO: Implement actual API calls when credentials are available
        # This would use google-ads-python client library
        raise NotImplementedError("Live API integration not yet implemented")


# Singleton instance
signal_aggregator = SignalAggregator()