# Decision Framework: Multi-Product Campaign Support Assistant

## Overview

This document describes the complete decision flow from issue intake through tier selection, action execution, and validation. The framework implements a three-tier support model:

1. **SELF SERVICE** (Tier 1) - One-click checks and basic fixes
2. **SELF HEAL** (Tier 2) - Automated analysis and guarded optimization
3. **AGENT ASSISTED** (Tier 3) - Human specialist for complex cases

---

## Phase 1: Issue Intake

```
User Input → Parse & Structure → Context Enrichment → Signal Gathering
```

### Input Processing
- **Natural Language Parsing**: Extract issue type, urgency, affected entities
- **Campaign Identification**: Validate campaign IDs, resolve customer hierarchy
- **Context Enrichment**: User permissions, recent changes, account history

### Signal Gathering (Parallel)
| Signal Source | API Endpoint | Key Data Points |
|---------------|--------------|-----------------|
| Campaign Status | Google Ads CampaignService | Status, serving eligibility, budget |
| Policy Check | PolicyTopicService | Disapprovals, restrictions, appealability |
| Performance | Reporting API (7d/30d/90d) | Impressions, clicks, conversions, CPA, ROAS |
| Billing | BillingService | Account status, payments, budget utilization |
| Shared Configs | SharedSetService | Budgets, targeting, bid strategies, audiences |

---

## Phase 2: Diagnosis Engine

### Evidence Collection & Weighting
```
Evidence Sources          Weights
├── Campaign Status       30%
├── Policy Findings       25%
├── Performance Trends    25%
├── Billing Indicators    10%
└── Shared Configs        10%
```

### Root Cause Hypothesis Generation
| Issue Type | Primary Signals | Confidence Threshold |
|------------|-----------------|---------------------|
| Campaign Not Serving | Status=PAUSED/LIMITED | High (≥85%) |
| Policy Violation | Disapproved findings | High (≥80%) |
| Performance Decline | Significant metric drops | Medium (≥70%) |
| Optimization Opportunity | Benchmarks, impression share | Low-Medium |
| Cross-Campaign Impact | Shared configs + blast radius | Variable |
| Billing Issue | Payment failure, suspension | High |

### Uncertainty Handling
- **Missing Data**: Flag gaps, recommend extended date ranges
- **Conflicting Signals**: Note ambiguity (e.g., paused + policy disapproval)
- **Low Confidence**: Escalate to higher tier
- **Correlation ≠ Causation**: Explicitly label performance drivers as hypotheses

---

## Phase 3: Risk Assessment

### Risk Matrix
| Impact \ Reversibility | Reversible | Irreversible |
|------------------------|------------|--------------|
| **Critical** | HIGH | CRITICAL |
| **High** | MEDIUM | HIGH |
| **Medium** | LOW | MEDIUM |
| **Low** | LOW | LOW |

### Impact Assessment
- **Blast Radius Score** (0-100): Based on shared configs, campaign count
- **Directly Affected**: Campaigns in intake request
- **Potentially Affected**: Campaigns sharing budgets/targeting/bidding

### Policy Sensitivity Check
Restricted categories requiring Tier 3:
- Adult Content, Gambling, Alcohol, Healthcare
- Political, Financial Services, Pharmaceuticals

---

## Phase 4: Tier Selection Decision Tree

```
┌─────────────────────────────────────────────────────────────┐
│                    TIER SELECTION LOGIC                      │
└─────────────────────────────────────────────────────────────┘
                              │
                              ▼
                    ┌─────────────────┐
                    │ Risk = CRITICAL?│
                    └────────┬────────┘
                         │Yes
                         ▼
                  ┌───────────────┐
                  │ TIER 3: Agent │
                  │    Assisted   │
                  └───────────────┘
                         │
                    No  │
                         ▼
                    ┌─────────────────┐
                    │ Policy          │
                    │ Sensitive?      │
                    └────────┬────────┘
                         │Yes
                         ▼
                  ┌───────────────┐
                  │ TIER 3: Agent │
                  │    Assisted   │
                  └───────────────┘
                         │
                    No  │
                         ▼
                    ┌─────────────────┐
                    │ Cross-Campaign  │
                    │ Impact > 30?    │
                    └────────┬────────┘
                         │Yes
                         ▼
                    ┌─────────────────┐
                    │ Confidence ≥70? │
                    └────────┬────────┘
                      Yes│  │No
                         ▼  ▼
                ┌─────────┐ ┌───────────┐
                │ TIER 2: │ │ TIER 3:   │
                │Self Heal│ │  Agent    │
                └─────────┘ └───────────┘
                         │
                    No  │
                         ▼
                    ┌─────────────────┐
                    │ Confidence ≥85% │
                    │ AND Blast≤20?   │
                    └────────┬────────┘
                      Yes│  │No
                         ▼  ▼
                ┌─────────┐ ┌───────────┐
                │ TIER 1: │ │ TIER 2:   │
                │Self Svc │ │Self Heal  │
                └─────────┘ └───────────┘
```

### Tier Override Rules
1. **Permission Check**: User must have required API scopes for tier
2. **Feature Flags**: Tiers can be disabled via configuration
3. **Confidence Gates**: Minimum confidence thresholds per tier
4. **Complexity Score**: Issues scoring >7/10 complexity → Tier 3

---

## Phase 5: Tier Execution

### Tier 1: Self Service
**Allowed Actions** (max 1 campaign, requires approval):
- Resume paused campaigns
- Fix budget configuration errors
- Update targeting typos
- Update ad schedules

**Validation**: Post-fix serving status check

### Tier 2: Self Heal
**Allowed Actions** (max 3 campaigns, requires approval + stat significance):
- Bid adjustments (±15%)
- Budget reallocation (±20%)
- Audience expansion
- Ad schedule changes

**Validation**: Before/after comparison with statistical significance (p<0.05)
**Rollback**: Automatic if metrics degrade significantly

### Tier 3: Agent Assisted
**Process**:
1. Build structured handoff package
2. Queue for specialist review
3. Specialist investigates and resolves
4. Capture learnings to knowledge base

**Handoff Package Includes**:
- Symptoms & evidence summary
- Root cause diagnosis with confidence
- Actions attempted & results
- Outstanding questions
- Cross-product impact assessment
- Recommended specialist type
- Priority (P1-P4) & effort estimate

---

## Phase 6: Validation & Learning

### Post-Action Validation
```
Action Executed → Wait Period → Fetch Metrics → Statistical Test → Result
                                                    │
                                         ┌──────────┴──────────┐
                                         ▼                     ▼
                                Improved/Stable           Degraded
                                         │                     │
                                         ▼                     ▼
                                Mark SUCCESS           Trigger Rollback
                                Update KB              Escalate to Tier 3
```

### Knowledge Base Updates
- Case patterns → hypothesis priors
- Fix effectiveness rates → action scoring
- False positive rates → confidence calibration
- Specialist resolutions → auto-suggestions

---

## Guardrails Summary

| Guardrail | Tier 1 | Tier 2 | Tier 3 |
|-----------|--------|--------|--------|
| Max campaigns/action | 1 | 3 | 100 |
| Max bid change | 0% | 15% | Unlimited |
| Max budget change | 0% | 20% | Unlimited |
| Approval required | Yes | Yes | Yes |
| Statistical significance | No | Yes (p<0.05) | No |
| Min confidence | 85% | 70% | 0% |
| Auto rollback | No | Yes | Manual |
| Policy bypass | Never | Never | Never |

---

## Escalation Triggers

### Automatic (System-Driven)
- Risk level = CRITICAL
- Restricted policy category detected
- Cross-campaign blast radius > 30 with confidence < 70%
- Validation rollback triggered
- Tier 1/2 action fails validation 2x

### Manual (User-Driven)
- User requests specialist review
- User lacks permissions for recommended tier
- Complexity exceeds tier capability

---

## Decision Framework Visualization

```mermaid
flowchart TD
    A[Issue Reported] --> B[Parse & Enrich]
    B --> C[Gather Signals]
    C --> D[Campaign Status]
    C --> E[Policy Check]
    C --> F[Performance]
    C --> G[Billing]
    C --> H[Shared Configs]
    D & E & F & G & H --> I[Diagnosis Engine]
    I --> J{Root Cause Identified?}
    J -->|Yes| K[Score Hypotheses]
    J -->|No| L[Request More Data]
    L --> C
    K --> M[Assess Risk & Impact]
    M --> N[Check Policy Sensitivity]
    N --> O[Check Permissions]
    O --> P[Tier Decision Tree]
    P --> Q{Tier 1?}
    Q -->|Yes| R[Self Service Actions]
    Q -->|No| S{Tier 2?}
    S -->|Yes| T[Self Heal Actions]
    S -->|No| U[Agent Assisted Handoff]
    R --> V[Validate Fix]
    T --> W[Validate w/ Stats]
    V & W --> X{Validation Pass?}
    X -->|Yes| Y[Mark Resolved]
    X -->|No| Z[Rollback + Escalate]
    U --> AA[Specialist Review]
    AA --> Y
    Y --> BB[Update Knowledge Base]
    BB -.-> I
```