#!/usr/bin/env python3
"""
Mock Data Generator
Generates synthetic campaign data for testing and demo scenarios.
"""
import json
import random
from pathlib import Path
from datetime import datetime, timedelta

DATA_DIR = Path(__file__).parent.parent


def generate_campaigns() -> list[dict]:
    """Generate mock campaign data."""
    return [
        {
            "customer_id": "1234567890",
            "campaign_id": "CAMPAIGN_001",
            "campaign_name": "Brand Campaign - US",
            "status": "ENABLED",
            "serving_status": "ELIGIBLE",
            "budget_amount_micros": 50000000,
            "budget_status": "ACTIVE",
            "campaign_type": "SEARCH",
            "advertising_channel_type": "SEARCH",
        },
        {
            "customer_id": "1234567890",
            "campaign_id": "CAMPAIGN_002",
            "campaign_name": "Shopping Campaign - Holiday",
            "status": "PAUSED",
            "serving_status": "PAUSED",
            "budget_amount_micros": 100000000,
            "budget_status": "ACTIVE",
            "campaign_type": "SHOPPING",
            "advertising_channel_type": "SHOPPING",
        },
        {
            "customer_id": "1234567890",
            "campaign_id": "CAMPAIGN_003",
            "campaign_name": "Display Remarketing",
            "status": "ENABLED",
            "serving_status": "LIMITED_BY_POLICY",
            "budget_amount_micros": 25000000,
            "budget_status": "ACTIVE",
            "campaign_type": "DISPLAY",
            "advertising_channel_type": "DISPLAY",
        },
        {
            "customer_id": "1234567890",
            "campaign_id": "CAMPAIGN_004",
            "campaign_name": "Video Awareness",
            "status": "ENABLED",
            "serving_status": "ELIGIBLE",
            "budget_amount_micros": 75000000,
            "budget_status": "ACTIVE",
            "campaign_type": "VIDEO",
            "advertising_channel_type": "VIDEO",
        },
        {
            "customer_id": "1234567890",
            "campaign_id": "CAMPAIGN_005",
            "campaign_name": "Performance Max - Retail",
            "status": "ENABLED",
            "serving_status": "LIMITED_BY_BUDGET",
            "budget_amount_micros": 20000000,
            "budget_status": "EXHAUSTED",
            "campaign_type": "PERFORMANCE_MAX",
            "advertising_channel_type": "MULTI_CHANNEL",
        },
    ]


def generate_policies() -> list[dict]:
    """Generate mock policy findings."""
    return [
        {
            "campaign_id": "CAMPAIGN_001",
            "findings": [
                {
                    "resource_id": "AD_001",
                    "resource_type": "RESPONSIVE_SEARCH_AD",
                    "policy_topic": "TRADEMARK",
                    "status": "DISAPPROVED",
                    "evidence": "Trademark term 'Google' in headline 1",
                    "appealable": True,
                    "external_policy_name": "Trademark Policy",
                }
            ],
        },
        {
            "campaign_id": "CAMPAIGN_002",
            "findings": [],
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
                    "external_policy_name": "Adult Content Policy",
                },
                {
                    "resource_id": "ASSET_002",
                    "resource_type": "IMAGE_ASSET",
                    "policy_topic": "ADULT_CONTENT",
                    "status": "DISAPPROVED",
                    "evidence": "Image flagged for suggestive content",
                    "appealable": False,
                    "external_policy_name": "Adult Content Policy",
                },
            ],
        },
        {
            "campaign_id": "CAMPAIGN_004",
            "findings": [
                {
                    "resource_id": "VIDEO_001",
                    "resource_type": "VIDEO_ASSET",
                    "policy_topic": "COPYRIGHT",
                    "status": "APPROVED_LIMITED",
                    "evidence": "Background music may have copyright restrictions in some regions",
                    "appealable": True,
                    "external_policy_name": "Copyright Policy",
                },
            ],
        },
        {
            "campaign_id": "CAMPAIGN_005",
            "findings": [],
        },
    ]


def generate_performance() -> dict:
    """Generate mock performance data with realistic trends."""
    return {
        "CAMPAIGN_001": {
            "current": {
                "period": "7D",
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
                "top_impression_share": 45.0,
                "absolute_top_impression_share": 20.0,
            },
            "previous": {
                "period": "7D",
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
                "top_impression_share": 52.0,
                "absolute_top_impression_share": 25.0,
            },
        },
        "CAMPAIGN_002": {
            "current": {
                "period": "7D",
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
                "top_impression_share": 0.0,
                "absolute_top_impression_share": 0.0,
            },
            "previous": {
                "period": "7D",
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
                "top_impression_share": 28.0,
                "absolute_top_impression_share": 12.0,
            },
        },
        "CAMPAIGN_003": {
            "current": {
                "period": "7D",
                "impressions": 15000,
                "clicks": 150,
                "cost_micros": 300000000,
                "conversions": 2.0,
                "conversion_value": 8000.0,
                "ctr": 1.0,
                "cpc": 2.0,
                "cpa": 150.0,
                "roas": 2.67,
                "impression_share": 25.0,
                "top_impression_share": 10.0,
                "absolute_top_impression_share": 3.0,
            },
            "previous": {
                "period": "7D",
                "impressions": 18000,
                "clicks": 216,
                "cost_micros": 400000000,
                "conversions": 4.0,
                "conversion_value": 16000.0,
                "ctr": 1.2,
                "cpc": 1.85,
                "cpa": 100.0,
                "roas": 4.0,
                "impression_share": 30.0,
                "top_impression_share": 15.0,
                "absolute_top_impression_share": 5.0,
            },
        },
        "CAMPAIGN_004": {
            "current": {
                "period": "7D",
                "impressions": 80000,
                "clicks": 2400,
                "cost_micros": 6000000000,
                "conversions": 80.0,
                "conversion_value": 320000.0,
                "ctr": 3.0,
                "cpc": 2.5,
                "cpa": 75.0,
                "roas": 4.33,
                "impression_share": 55.0,
                "top_impression_share": 35.0,
                "absolute_top_impression_share": 15.0,
            },
            "previous": {
                "period": "7D",
                "impressions": 85000,
                "clicks": 2800,
                "cost_micros": 7000000000,
                "conversions": 85.0,
                "conversion_value": 340000.0,
                "ctr": 3.29,
                "cpc": 2.5,
                "cpa": 82.35,
                "roas": 4.05,
                "impression_share": 58.0,
                "top_impression_share": 38.0,
                "absolute_top_impression_share": 18.0,
            },
        },
        "CAMPAIGN_005": {
            "current": {
                "period": "7D",
                "impressions": 25000,
                "clicks": 500,
                "cost_micros": 2000000000,
                "conversions": 20.0,
                "conversion_value": 100000.0,
                "ctr": 2.0,
                "cpc": 4.0,
                "cpa": 100.0,
                "roas": 5.0,
                "impression_share": 30.0,
                "top_impression_share": 18.0,
                "absolute_top_impression_share": 8.0,
            },
            "previous": {
                "period": "7D",
                "impressions": 50000,
                "clicks": 1200,
                "cost_micros": 4000000000,
                "conversions": 40.0,
                "conversion_value": 200000.0,
                "ctr": 2.4,
                "cpc": 3.33,
                "cpa": 100.0,
                "roas": 5.0,
                "impression_share": 55.0,
                "top_impression_share": 35.0,
                "absolute_top_impression_share": 18.0,
            },
        },
    }


def generate_billing() -> dict:
    """Generate mock billing data."""
    return {
        "customer_id": "1234567890",
        "account_status": "ACTIVE",
        "payment_method_status": "VALID",
        "current_balance_micros": -1500000000,
        "credit_limit_micros": 50000000000,
        "has_payment_failure": False,
        "last_payment_date": "2024-11-28T10:00:00Z",
        "budget_utilization_pct": 65.0,
        "payment_methods": [
            {
                "id": "PAYMENT_001",
                "type": "CREDIT_CARD",
                "status": "VALID",
                "is_primary": True,
            },
            {
                "id": "PAYMENT_002",
                "type": "BANK_ACCOUNT",
                "status": "VALID",
                "is_primary": False,
            },
        ],
        "recent_transactions": [
            {
                "date": "2024-11-28",
                "amount_micros": 15000000000,
                "type": "PAYMENT",
                "status": "COMPLETED",
            },
            {
                "date": "2024-11-21",
                "amount_micros": 12000000000,
                "type": "PAYMENT",
                "status": "COMPLETED",
            },
            {
                "date": "2024-11-14",
                "amount_micros": 10000000000,
                "type": "PAYMENT",
                "status": "COMPLETED",
            },
        ],
    }


def generate_shared_configs() -> list[dict]:
    """Generate mock shared configurations."""
    return [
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
    ]


def main():
    """Generate all mock data files."""
    print("Generating mock data...")

    # Ensure data directory exists
    DATA_DIR.mkdir(parents=True, exist_ok=True)

    # Generate and write files
    files = {
        "mock-campaigns.json": generate_campaigns(),
        "mock-policies.json": generate_policies(),
        "mock-performance.json": generate_performance(),
        "mock-billing.json": generate_billing(),
        "mock-shared-configs.json": generate_shared_configs(),
    }

    for filename, data in files.items():
        filepath = DATA_DIR / filename
        with open(filepath, "w") as f:
            json.dump(data, f, indent=2)
        print(f"  [OK] Generated {filename}")

    print(f"\n[OK] All mock data generated in {DATA_DIR}")


if __name__ == "__main__":
    main()