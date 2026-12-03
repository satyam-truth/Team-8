# Scenario Coverage Matrix

## Overview

This matrix defines the five core problem situations, their detection logic, recommended actions, tier assignments, guardrails, and expected outputs for the Multi-Product Campaign Support Assistant.

---

## Scenario 1: Campaign Not Serving

### Description
Campaign shows "Eligible" status but delivers 0 impressions, or campaign is paused/limited/disapproved without clear user action.

### Input Signals
| Signal Source | Required Fields | Detection Logic |
|---------------|-----------------|-----------------|
| Campaign Status | status, serving_status, budget_status | status=PAUSED OR serving_status≠ELIGIBLE |
| Policy Check | findings[].status, findings[].policy_topic | Any DISAPPROVED findings |
| Billing | account_status, has_payment_failure, budget_utilization_pct | account_status≠ACTIVE OR has_payment_failure OR budget_utilization_pct>95 |
| Budget | budget_amount_micros, budget_status | budget_status≠ACTIVE OR amount=0 |

### Detection Logic
```python
if campaign.status == PAUSED:
    root_cause = "MANUAL_PAUSE"  # or AUTO_RULE, BUDGET_EXHAUSTED
    tier = SELF_SERVICE
elif campaign.serving_status == LIMITED_BY_POLICY:
    root_cause = "POLICY_DISAPPROVAL"
    tier = SELF_SERVICE if appealable else AGENT_ASSISTED
elif campaign.serving_status == LIMITED_BY_BUDGET:
    root_cause = "BUDGET_EXHAUSTED"
    tier = SELF_SERVICE
elif billing.has_payment_failure or billing.account_status != ACTIVE:
    root_cause = "BILLING_ISSUE"
    tier = AGENT_ASSISTED
elif campaign.status == MISCONFIGURED:
    root_cause = "CONFIG_ERROR"
    tier = SELF_SERVICE
```

### Recommended Actions by Tier

| Tier | Actions | Guardrails |
|------|---------|------------|
| **T1** | Resume paused, Fix budget, Update targeting, Update schedule | Max 1 campaign, User approval required |
| **T2** | N/A (not applicable for pure serving issues) | - |
| **T3** | Billing resolution, Policy appeal, Complex config | Specialist review, Full permissions |

### Expected Output
- **Health Summary**: Campaign status, serving eligibility, policy summary
- **Evidence**: Specific status values, policy findings, billing state
- **Next Step**: Single action button (e.g., "Resume Campaign") or escalation notice

### Demo Case
```
Input: "My brand campaign CAMPAIGN_001 shows eligible but 0 impressions"
Signals: status=PAUSED, serving_status=PAUSED, budget=ACTIVE, no policy issues
Diagnosis: MANUAL_PAUSE (confidence: 95%)
Tier: SELF_SERVICE
Action: Resume CAMPAIGN_001 → Validation: serving_status=ELIGIBLE, impressions>0
```

---

## Scenario 2: Policy Violation

### Description
Ads, assets, keywords, or campaigns are disapproved or limited due to policy violations.

### Input Signals
| Signal Source | Required Fields | Detection Logic |
|---------------|-----------------|-----------------|
| Policy Check | findings[].resource_id, findings[].policy_topic, findings[].status, findings[].appealable | Any DISAPPROVED or APPROVED_LIMITED |
| Campaign Status | serving_status | LIMITED_BY_POLICY |

### Detection Logic
```python
disapproved = [f for f in policy_findings if f.status == DISAPPROVED]
restricted = [f for f in disapproved if f.policy_topic in RESTRICTED_CATEGORIES]

if restricted:
    root_cause = "RESTRICTED_POLICY_VIOLATION"
    tier = AGENT_ASSISTED  # Never auto-appeal restricted
elif disapproved:
    appealable = all(f.appealable for f in disapproved)
    root_cause = "STANDARD_POLICY_VIOLATION"
    tier = SELF_SERVICE if appealable else AGENT_ASSISTED
else:
    root_cause = "LIMITED_APPROVAL"
    tier = SELF_SERVICE  # Show remediation steps
```

### Restricted Categories (Always Tier 3)
- ADULT_CONTENT, GAMBLING, ALCOHOL, HEALTHCARE
- POLITICAL, FINANCIAL_SERVICES, PHARMACEUTICALS
- COUNTERFEIT, DANGEROUS_PRODUCTS

### Recommended Actions by Tier

| Tier | Actions | Guardrails |
|------|---------|------------|
| **T1** | Show fix steps (remove trademark, fix landing page), Appeal if appealable | NEVER bypass policy, User must approve appeal |
| **T2** | N/A | - |
| **T3** | Specialist review for restricted, Complex appeals, Policy exception requests | Human review mandatory, No auto-actions |

### Expected Output
- **Policy Details**: Resource, topic, status, evidence, appealability
- **Remediation Guide**: Specific steps to fix (e.g., "Remove 'Google' from headline")
- **Handoff** (if Tier 3): Complete case with policy citations, appeal history

### Demo Case
```
Input: "My shopping ads are disapproved"
Signals: AD_001 DISAPPROVED (TRADEMARK, appealable=true), CAMPAIGN_001 LIMITED_BY_POLICY
Diagnosis: STANDARD_POLICY_VIOLATION - Trademark in ad text (confidence: 90%)
Tier: SELF_SERVICE
Action: Show fix "Remove trademark term from headline" → User edits ad → Validation: APPROVED
```

---

## Scenario 3: Performance Decline

### Description
Key metrics (CTR, CPA, conversions, ROAS) have dropped significantly over a time period.

### Input Signals
| Signal Source | Required Fields | Detection Logic |
|---------------|-----------------|-----------------|
| Performance (7d, 30d, 90d) | impressions, clicks, cost, conversions, conversion_value, ctr, cpc, cpa, roas, impression_share | Compare current vs previous period, flag changes >15% |
| Segments | device, geography, audience, hour_of_day | Identify which segments drove change |
| Competitive | auction_insights (if available) | impression_share loss, overlap_rate increase |

### Detection Logic
```python
significant_changes = []
for metric in ['conversions', 'cpa', 'ctr', 'roas', 'impression_share']:
    change_pct = (current[metric] - previous[metric]) / previous[metric] * 100
    if abs(change_pct) > 15 and statistically_significant(change_pct):
        significant_changes.append({metric, change_pct})

if significant_changes:
    # Identify primary driver
    primary = max(significant_changes, key=lambda x: abs(x.change_pct) * weight[metric])
    root_cause = f"PERFORMANCE_DECLINE: {primary.metric} {primary.change_pct:.1f}%"
    
    # Check for seasonality
    if is_seasonal_period():
        alternatives.append("SEASONAL_TREND")
    
    # Confidence based on significance & consistency
    confidence = calculate_confidence(significant_changes)
    
    tier = SELF_HEAL if confidence >= 70 else AGENT_ASSISTED
```

### Statistical Significance Requirements
- Minimum 30 data points per period
- p-value < 0.05 for key metric changes
- Consistent direction across segments

### Recommended Actions by Tier

| Tier | Actions | Guardrails |
|------|---------|------------|
| **T1** | N/A (not for performance diagnosis) | - |
| **T2** | Bid adjustment (±15%), Budget reallocation (±20%), Audience expansion, Schedule change | Requires approval, Stat significance validation, Auto-rollback if worse |
| **T3** | Deep analysis, Multi-factor attribution, Strategy pivot | Specialist required, No auto-actions |

### Expected Output
- **Drivers Ranked**: Top 3 metrics with change %, confidence, statistical significance
- **Segment Breakdown**: Which devices/geos/audiences changed
- **Hypotheses**: Primary + alternatives with distinguishing evidence
- **Action Proposal** (T2): Specific bid/budget change with expected impact range

### Demo Case
```
Input: "Conversions dropped 30% last week"
Signals: conversions -27% (p=0.02), CPA +23% (p=0.03), CTR -12% (p=0.08), impression_share -7%
Diagnosis: PERFORMANCE_DECLINE - Conversion rate drop (confidence: 78%)
Tier: SELF_HEAL
Action: Reduce bids 10% on low-converting keywords → Validation: CPA improves, conversions stable
```

---

## Scenario 4: Optimization Opportunity

### Description
Campaigns are healthy but have room for improvement (low impression share, high CPA vs benchmark, quality score issues).

### Input Signals
| Signal Source | Required Fields | Detection Logic |
|---------------|-----------------|-----------------|
| Performance | impression_share, top_impression_share, quality_score, cpa, roas | impression_share < 50% OR cpa > benchmark OR quality_score < 7 |
| Benchmarks | industry_benchmarks, account_historical_best | Compare against vertical benchmarks |
| Lost Impression Share | search_lost_is_rank, search_lost_is_budget | Rank loss > 20% OR budget loss > 10% |

### Detection Logic
```python
opportunities = []

if impression_share < 50:
    opportunities.append({
        'type': 'IMPRESSION_SHARE',
        'potential': 'HIGH',
        'actions': ['BID_ADJUSTMENT', 'BUDGET_REALLOCATION'],
        'expected_lift': '15-25% impressions'
    })

if cpa > benchmark_cpa * 1.2:
    opportunities.append({
        'type': 'HIGH_CPA',
        'potential': 'MEDIUM',
        'actions': ['BID_ADJUSTMENT', 'AUDIENCE_EXPANSION'],
        'expected_lift': '10-20% CPA reduction'
    })

if quality_score < 7:
    opportunities.append({
        'type': 'QUALITY_SCORE',
        'potential': 'MEDIUM',
        'actions': ['UPDATE_TARGETING', 'AD_SCHEDULE_CHANGE'],
        'expected_lift': '5-15% CTR improvement'
    })

# Prioritize by impact × effort
prioritized = sorted(opportunities, key=lambda x: x.potential_score, reverse=True)

tier = SELF_HEAL if prioritized else SELF_SERVICE
```

### Recommended Actions by Tier

| Tier | Actions | Guardrails |
|------|---------|------------|
| **T1** | Simple config fixes (add missing extensions, fix schedule) | No bid/budget changes |
| **T2** | Prioritized optimizations with approval gate | Max bid change ±15%, Stat significance required |
| **T3** | Complex restructuring, New campaign types | Specialist required |

### Expected Output
- **Prioritized List**: Opportunities ranked by impact×effort
- **Rationale**: Data-driven reasoning for each
- **Risk/Benefit**: Expected lift vs risk of change
- **Hypothesis Label**: Clear "This is a hypothesis to test, not a guarantee"

### Demo Case
```
Input: "Campaigns performing well but want to scale"
Signals: impression_share=45% (lost_rank=30%), quality_score=6, CPA=95 (benchmark=80)
Diagnosis: OPTIMIZATION_OPPORTUNITY - Impression share loss + quality score (confidence: 65%)
Tier: SELF_HEAL
Actions: 
  1. Bid increase 10% (high impact) → Validation: impression_share +15%
  2. Add responsive search ads (quality score) → Validation: quality_score 6→8
```

---

## Scenario 5: Cross-Campaign Impact

### Description
A change to one campaign affects others through shared budgets, portfolio bid strategies, shared audiences, or negative keyword lists.

### Input Signals
| Signal Source | Required Fields | Detection Logic |
|---------------|-----------------|-----------------|
| Shared Configs | config_type, shared_campaigns | SHARED_BUDGET, PORTFOLIO_BID_STRATEGY, SHARED_TARGETING, NEGATIVE_KEYWORD_LIST, SHARED_AUDIENCE |
| Campaign Status | All campaigns in shared configs | Check if any campaign in shared set has issues |

### Detection Logic
```python
shared_configs = get_shared_configs(customer_id, target_campaigns)
all_affected = set()
for config in shared_configs:
    all_affected.update(config.shared_campaigns)

blast_radius = len(all_affected)
directly_affected = set(target_campaigns)
potentially_affected = all_affected - directly_affected

# Risk assessment
risk_factors = 0
for config in shared_configs:
    if config.type in [SHARED_BUDGET, PORTFOLIO_BID_STRATEGY]:
        risk_factors += 2
    else:
        risk_factors += 1

if blast_radius > 3 or risk_factors >= 4:
    tier = AGENT_ASSISTED
else:
    tier = SELF_HEAL  # But with heavy guardrails

root_cause = f"CROSS_CAMPAIGN_IMPACT: {len(shared_configs)} shared configs affecting {blast_radius} campaigns"
```

### Recommended Actions by Tier

| Tier | Actions | Guardrails |
|------|---------|------------|
| **T1** | NEVER - Too risky | - |
| **T2** | RARELY - Only if blast radius ≤ 2, confidence ≥ 85% | Max 2 campaigns, Simulate impact first |
| **T3** | ALWAYS - Mandatory specialist review | Impact simulation, Dependency mapping, Phased rollout |

### Expected Output
- **Dependency Map**: Visual/graph of shared configs and affected campaigns
- **Blast Radius**: Count and list of potentially affected campaigns
- **Risk Assessment**: Risk factors, reversibility, recommended approach
- **Handoff Package**: Complete with simulation results, phased plan

### Demo Case
```
Input: "Pausing CAMPAIGN_001 - will it affect others?"
Signals: SHARED_BUDGET_001 (CAMPAIGN_001, CAMPAIGN_002), PORTFOLIO_BID_STRATEGY_001 (CAMPAIGN_001, CAMPAIGN_003)
Diagnosis: CROSS_CAMPAIGN_IMPACT - 2 shared configs affecting 3 campaigns (confidence: 85%)
Tier: AGENT_ASSISTED
Handoff: Dependency map, Budget reallocation plan, Phased pause with monitoring
```

---

## Coverage Summary Table

| Scenario | Tier 1 | Tier 2 | Tier 3 | Key Guardrail |
|----------|--------|--------|--------|---------------|
| Campaign Not Serving | ✅ Primary | ❌ | ✅ Billing/Policy | No auto-resume if policy issue |
| Policy Violation | ✅ Standard | ❌ | ✅ Restricted | NEVER bypass policy |
| Performance Decline | ❌ | ✅ Primary | ✅ Complex | Stat significance + rollback |
| Optimization Opportunity | ✅ Simple | ✅ Primary | ✅ Complex | Hypothesis label, rollback |
| Cross-Campaign Impact | ❌ | ⚠️ Rare | ✅ Mandatory | Impact simulation required |

---

## Demo Acceptance Criteria

### Minimum Demo Requirements (from hackathon spec)

| # | Requirement | Scenario | Implementation |
|---|-------------|----------|----------------|
| 1 | Basic campaign check + suggested fix | Campaign Not Serving | T1: Resume paused campaign |
| 2 | Performance diagnosis + guarded self-heal | Performance Decline | T2: Bid adjustment with validation |
| 3 | Cross-campaign case escalated + handoff | Cross-Campaign Impact | T3: Structured specialist package |

### Evidence Display Requirements
- ✅ Campaign status, policy findings, performance trends, billing indicators
- ✅ Root cause with confidence percentage
- ✅ Evidence chain with source and weight
- ✅ Alternative explanations with likelihood
- ✅ Uncertainty flags with recommended actions
- ✅ Impact radius with blast radius score

### Final Status Display
- ✅ Self Service: "Issue Resolved" + post-fix metrics
- ✅ Self Heal: "Validation Passed" + before/after comparison + rollback status
- ✅ Agent Assisted: "Escalation Created" + case ID + queue position + specialist type