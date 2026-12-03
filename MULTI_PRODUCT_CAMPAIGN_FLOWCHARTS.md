# Multi-Product Campaign Support Assistant - Flowcharts

## 1. System Architecture & Decision Flow Chart

```mermaid
flowchart TD
    %% Styles
    classDef intake fill:#e3f2fd,stroke:#1976d2,stroke-width:2px
    classDef check fill:#fff3e0,stroke:#f57c00,stroke-width:2px
    classDef diagnose fill:#e8f5e9,stroke:#388e3c,stroke-width:2px
    classDef tier1 fill:#bbdefb,stroke:#1976d2,stroke-width:2px
    classDef tier2 fill:#ffe0b2,stroke:#f57c00,stroke-width:2px
    classDef tier3 fill:#ffcdd2,stroke:#d32f2f,stroke-width:2px
    classDef action fill:#f3e5f5,stroke:#7b1fa2,stroke-width:2px
    classDef validate fill:#e0f2f1,stroke:#00796b,stroke-width:2px
    classDef escalate fill:#fbe9e7,stroke:#bf360c,stroke-width:2px
    classDef decision fill:#fff9c4,stroke:#fbc02d,stroke-width:2px

    %% Entry Point
    Start([User Reports Issue\n"Campaigns not delivering\nConversions dropped"]):::intake
    
    %% Intake & Signal Gathering
    Intake[/Intake: Parse Issue\nExtract Keywords\nIdentify Campaign IDs/]:::intake
    GatherSignals[Gather Signals\n├─ Campaign Status API\n├─ Policy Check API\n├─ Performance Insights API\n├─ Billing API\n└─ Shared Config Check]:::check
    
    %% Signal Categories
    StatusCheck[Campaign Status\n• Serving/Paused/Limited\n• Disapproved/Misconfigured\n• Budget exhausted]:::check
    PolicyCheck[Policy Findings\n• Disapproved ads/assets\n• Restricted categories\n• Regional restrictions]:::check
    PerfCheck[Performance Trends\n• Impressions/CTR/CPA\n• Conversion rate drop\n• Time-period comparison]:::check
    BillingCheck[Billing Indicators\n• Payment failures\n• Budget limits reached\n• Account suspension]:::check
    CrossCheck[Cross-Campaign Impact\n• Shared budgets\n• Shared targeting\n• Portfolio bid strategies]:::check
    
    %% Diagnosis Engine
    DiagnosisEngine{Diagnosis Engine\nEvidence Correlation\nConfidence Scoring}:::diagnose
    
    %% Root Cause Categories
    RC1[Localized Issue\nSingle campaign\nClear cause]:::diagnose
    RC2[Policy Violation\nClear finding\nRemediation known]:::diagnose
    RC3[Performance Decline\nPlausible drivers\nCorrelation ≠ causation]:::diagnose
    RC4[Optimization Opportunity\nPrioritized changes\nRisk/benefit analysis]:::diagnose
    RC5[Cross-Campaign/Impact\nShared dependencies\nBlast radius uncertain]:::diagnose
    RC6[Complex/Ambiguous\nMultiple factors\nInsufficient evidence]:::diagnose
    
    %% Tier Decision
    TierDecision{Tier Selection\nRisk • Complexity\nPermissions}:::decision
    
    %% SELF SERVICE TIER
    T1_SelfService[SELF SERVICE\nOne-Click Checks]:::tier1
    T1_Actions[Basic Fixes\n• Resume paused campaigns\n• Fix budget settings\n• Update targeting\n• User-approved only]:::action
    T1_Validation[Post-Fix Check\nConfirm serving status\nVerify delivery]:::validate
    
    %% SELF HEAL TIER
    T2_SelfHeal[SELF HEAL\nAutomated Analysis]:::tier2
    T2_Analysis[Guarded Analysis\n• Performance diagnosis\n• Optimization suggestions\n• Risk assessment]:::action
    T2_Approval[Approval Gate\n• Human review required\n• Guardrails enforced\n• Audit trail]:::decision
    T2_Apply[Apply Low-Risk Fix\n• Bid adjustments\n• Budget reallocation\n• Ad schedule updates]:::action
    T2_Verify[Before/After Validation\n• Metric comparison\n• Statistical significance\n• Rollback if worse]:::validate
    
    %% AGENT ASSISTED TIER
    T3_AgentAssist[AGENT ASSISTED\nHuman Specialist]:::tier3
    T3_Handoff[Structured Handoff\n• Symptoms & evidence\n• Actions attempted\n• Outstanding questions\n• Cross-product impact]:::escalate
    T3_Specialist[Specialist Review\n• Deep investigation\n• Policy exceptions\n• Complex optimization]:::action
    T3_Resolution[Resolution & Closure\n• Document learnings\n• Update knowledge base\n• Feedback loop]:::validate
    
    %% Flow Connections
    Start --> Intake
    Intake --> GatherSignals
    GatherSignals --> StatusCheck
    GatherSignals --> PolicyCheck
    GatherSignals --> PerfCheck
    GatherSignals --> BillingCheck
    GatherSignals --> CrossCheck
    
    StatusCheck --> DiagnosisEngine
    PolicyCheck --> DiagnosisEngine
    PerfCheck --> DiagnosisEngine
    BillingCheck --> DiagnosisEngine
    CrossCheck --> DiagnosisEngine
    
    DiagnosisEngine --> RC1
    DiagnosisEngine --> RC2
    DiagnosisEngine --> RC3
    DiagnosisEngine --> RC4
    DiagnosisEngine --> RC5
    DiagnosisEngine --> RC6
    
    RC1 --> TierDecision
    RC2 --> TierDecision
    RC3 --> TierDecision
    RC4 --> TierDecision
    RC5 --> TierDecision
    RC6 --> TierDecision
    
    %% Tier Routing Logic
    TierDecision -->|Low Risk\nSimple Fix\nUser Permission| T1_SelfService
    TierDecision -->|Med Risk\nOptimization\nGuardrails OK| T2_SelfHeal
    TierDecision -->|High Risk\nCross-Product\nPolicy Uncertain| T3_AgentAssist
    
    %% Self Service Flow
    T1_SelfService --> T1_Actions
    T1_Actions --> T1_Validation
    T1_Validation -->|Fixed| EndSuccess([Issue Resolved ✓])
    T1_Validation -->|Not Fixed| TierDecision
    
    %% Self Heal Flow
    T2_SelfHeal --> T2_Analysis
    T2_Analysis --> T2_Approval
    T2_Approval -->|Approved| T2_Apply
    T2_Approval -->|Rejected| T3_AgentAssist
    T2_Apply --> T2_Verify
    T2_Verify -->|Improved| EndSuccess
    T2_Verify -->|No Change/Worse| T2_Apply -->|Rollback| T3_AgentAssist
    
    %% Agent Assisted Flow
    T3_AgentAssist --> T3_Handoff
    T3_Handoff --> T3_Specialist
    T3_Specialist --> T3_Resolution
    T3_Resolution --> EndSuccess
    
    %% Feedback Loop
    EndSuccess --> KnowledgeBase[(Knowledge Base\n• Case patterns\n• Fix effectiveness\n• False positive rate)]
    KnowledgeBase -.-> DiagnosisEngine
    
    %% Error/Edge Cases
    DiagnosisEngine -->|Insufficient Data| RequestMore[Request More Data\n• Additional permissions\n• Extended time range\n• Cross-account access]:::action
    RequestMore --> GatherSignals
```

---

## 2. Detailed Decision Framework Flow (One-Page)

```mermaid
flowchart LR
    %% Styles
    classDef phase1 fill:#e3f2fd,stroke:#1565c0,stroke-width:2px
    classDef phase2 fill:#fff3e0,stroke:#ef6c00,stroke-width:2px
    classDef phase3 fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px
    classDef phase4 fill:#f3e5f5,stroke:#6a1b9a,stroke-width:2px
    classDef phase5 fill:#e0f2f1,stroke:#00695c,stroke-width:2px
    classDef phase6 fill:#fbe9e7,stroke:#bf360c,stroke-width:2px
    
    subgraph P1["PHASE 1: ISSUE INTAKE"]
        I1[User Input\nNatural Language\nCampaign IDs]:::phase1
        I2[Parse & Structure\n• Issue type\n• Urgency\n• Affected entities]:::phase1
        I3[Context Enrichment\n• Account hierarchy\n• User permissions\n• Recent changes]:::phase1
    end
    
    subgraph P2["PHASE 2: DATA CHECKS"]
        D1[Campaign Status API]:::phase2
        D2[Policy Check API]:::phase2
        D3[Performance API\n(7d, 30d, 90d)]:::phase2
        D4[Billing API]:::phase2
        D5[Shared Config Check\nBudgets/Targeting/Bidding]:::phase2
    end
    
    subgraph P3["PHASE 3: DIAGNOSIS"]
        G1[Evidence Aggregation\nWeighted scoring]:::phase3
        G2[Root Cause Hypothesis\nConfidence %]:::phase3
        G3[Impact Assessment\nBlast radius]:::phase3
        G4[Uncertainty Flags\nMissing data]:::phase3
    end
    
    subgraph P4["PHASE 4: RISK ASSESSMENT"]
        R1[Risk Matrix\nImpact × Reversibility]:::phase4
        R2[Permission Check\nUser role\nAPI scopes]:::phase4
        R3[Policy Sensitivity\nRestricted categories]:::phase4
        R4[Tier Selector\nDecision tree]:::phase4
    end
    
    subgraph P5["PHASE 5: EXECUTION TIERS"]
        direction TB
        T1[SELF SERVICE\n• Status fixes\n• Config corrections\n• User confirms]:::phase5
        T2[SELF HEAL\n• Bid/budget optimization\n• Guardrailed changes\n• Approval required]:::phase5
        T3[AGENT ASSISTED\n• Complex cases\n• Cross-product\n• Specialist handoff]:::phase5
    end
    
    subgraph P6["PHASE 6: VALIDATION / HANDOFF"]
        V1[Post-Action Check\nMetric validation]:::phase6
        V2[Rollback Trigger\nIf metrics degrade]:::phase6
        V3[Specialist Package\nStructured case]:::phase6
        V4[Learning Capture\nPattern update]:::phase6
    end
    
    %% Phase Connections
    I1 --> I2 --> I3
    I3 --> D1 & D2 & D3 & D4 & D5
    D1 & D2 & D3 & D4 & D5 --> G1
    G1 --> G2 --> G3 --> G4
    G4 --> R1 & R2 & R3 --> R4
    R4 --> T1 & T2 & T3
    T1 --> V1
    T2 --> V1
    T3 --> V3
    V1 --> V2
    V2 -.->|If needed| T3
    V1 & V3 --> V4
    V4 -.-> G1
```

---

## 3. Directory Structure & File Organization

```mermaid
flowchart TD
    %% Styles
    classDef root fill:#263238,stroke:#455a64,stroke-width:3px,color:#fff
    classDef backend fill:#1a237e,stroke:#3949ab,stroke-width:2px,color:#fff
    classDef frontend fill:#0d47a1,stroke:#1e88e5,stroke-width:2px,color:#fff
    classDef shared fill:#006064,stroke:#00acc1,stroke-width:2px,color:#fff
    classDef config fill:#3e2723,stroke:#6d4c41,stroke-width:2px,color:#fff
    classDef docs fill:#1b5e20,stroke:#388e3c,stroke-width:2px,color:#fff
    classDef tests fill:#4a148c,stroke:#7b1fa2,stroke-width:2px,color:#fff
    classDef data fill:#bf360c,stroke:#d84315,stroke-width:2px,color:#fff
    classDef scripts fill:#311b92,stroke:#5c6bc0,stroke-width:2px,color:#fff

    ROOT[multi-product-campaign-support/]:::root
    
    %% Root Level Files
    ROOT --> README[README.md]:::config
    ROOT --> ARCH[ARCHITECTURE.md]:::docs
    ROOT --> DECISION[DECISION_FRAMEWORK.md]:::docs
    ROOT --> SCENARIOS[SCENARIO_COVERAGE.md]:::docs
    ROOT --> PITCH[PITCH_DECK.md]:::docs
    ROOT --> ENVS[.env.example]:::config
    ROOT --> GITIGNORE[.gitignore]:::config
    ROOT --> DOCKER[docker-compose.yml]:::config
    ROOT --> MAKE[Makefile]:::config
    
    %% Backend Structure
    ROOT --> BACKEND[backend/]:::backend
    BACKEND --> B_MAIN[main.py\nFastAPI App Entry]:::backend
    BACKEND --> B_CONFIG[config/\n├─ settings.py\n├─ constants.py\n└─ feature_flags.py]:::backend
    
    BACKEND --> B_API[api/\n├─ __init__.py\n├─ intake.py          # Issue intake endpoint\n├─ signals.py         # Signal gathering\n├─ diagnosis.py       # Diagnosis engine\n├─ tiers.py           # Tier routing\n├─ actions.py         # Fix execution\n├─ validation.py      # Post-fix validation\n├─ escalation.py      # Specialist handoff\n└─ health.py]:::backend
    
    BACKEND --> B_SERVICES[services/\n├─ __init__.py\n├─ ads_client.py      # Google Ads API wrapper\n├─ policy_client.py   # Policy Check API\n├─ performance_client.py\n├─ billing_client.py\n├─ signal_aggregator.py\n├─ diagnosis_engine.py\n├─ tier_router.py\n├─ action_executor.py\n├─ validator.py\n├─ escalation_builder.py\n└─ audit_logger.py]:::backend
    
    BACKEND --> B_MODELS[models/\n├─ __init__.py\n├─ schemas.py         # Pydantic models\n├─ enums.py           # Tier, IssueType, RiskLevel\n├─ campaign.py\n├─ diagnosis.py\n├─ action.py\n├─ escalation.py\n└─ signals.py]:::backend
    
    BACKEND --> B_AGENTS[agents/\n├─ __init__.py\n├─ intake_agent.py\n├─ diagnosis_agent.py\n├─ tier1_agent.py     # Self Service\n├─ tier2_agent.py     # Self Heal\n├─ tier3_agent.py     # Agent Assisted\n└─ orchestrator.py]:::backend
    
    BACKEND --> B_UTILS[utils/\n├─ __init__.py\n├─ mock_data.py       # Synthetic test data\n├─ seed_generator.py\n├─ helpers.py\n└─ decorators.py]:::backend
    
    BACKEND --> B_TESTS[tests/\n├─ __init__.py\n├─ test_intake.py\n├─ test_signals.py\n├─ test_diagnosis.py\n├─ test_tiers.py\n├─ test_actions.py\n├─ test_validation.py\n├─ test_escalation.py\n└─ integration/]:::tests
    
    BACKEND --> B_REQ[requirements.txt]:::config
    BACKEND --> B_DOCKER[Dockerfile]:::config
    BACKEND --> B_ENV[.env]:::config
    
    %% Frontend Structure
    ROOT --> FRONTEND[frontend/]:::frontend
    FRONTEND --> F_PACKAGE[package.json]:::config
    FRONTEND --> F_NEXT[next.config.js]:::config
    FRONTEND --> F_TS[tsconfig.json]:::config
    FRONTEND --> F_TAIL[tailwind.config.js]:::config
    FRONTEND --> F_ESLINT[.eslintrc.json]:::config
    
    FRONTEND --> F_SRC[src/]:::frontend
    F_SRC --> F_APP[app/\n├─ layout.tsx\n├─ page.tsx              # Dashboard\n├─ globals.css\n├─ intake/\n│  └─ page.tsx         # Issue reporting\n├─ diagnosis/\n│  ├─ page.tsx         # Diagnosis view\n│  └─ [id]/page.tsx    # Detail view\n├─ tiers/\n│  ├─ self-service/page.tsx\n│  ├─ self-heal/page.tsx\n│  └─ agent-assisted/page.tsx\n├─ escalation/\n│  └─ page.tsx         # Handoff view\n├─ history/\n│  └─ page.tsx         # Case history\n└─ settings/\n   └─ page.tsx]:::frontend
    
    F_SRC --> F_COMP[components/\n├─ ui/\n│  ├─ Button.tsx\n│  ├─ Card.tsx\n│  ├─ Badge.tsx\n│  ├─ Progress.tsx\n│  ├─ Modal.tsx\n│  ├─ Table.tsx\n│  └─ Tooltip.tsx\n├─ intake/\n│  ├─ IssueForm.tsx\n│  ├─ CampaignSelector.tsx\n│  └─ UrgencySelector.tsx\n├─ diagnosis/\n│  ├─ EvidencePanel.tsx\n│  ├─ ConfidenceMeter.tsx\n│  ├─ RootCauseCard.tsx\n│  ├─ ImpactRadius.tsx\n│  └─ UncertaintyFlags.tsx\n├─ tiers/\n│  ├─ TierBadge.tsx\n│  ├─ SelfServiceActions.tsx\n│  ├─ SelfHealApproval.tsx\n│  ├─ AgentAssistedHandoff.tsx\n│  └─ ActionConfirmation.tsx\n├─ validation/\n│  ├─ BeforeAfterChart.tsx\n│  ├─ MetricComparison.tsx\n│  └─ RollbackTrigger.tsx\n├─ escalation/\n│  ├─ HandoffSummary.tsx\n│  ├─ SpecialistQueue.tsx\n│  └─ CaseTimeline.tsx\n├─ shared/\n│  ├─ CampaignStatus.tsx\n│  ├─ PolicyBadge.tsx\n│  ├─ MetricCard.tsx\n│  └─ LoadingSkeleton.tsx\n└─ layout/\n   ├─ Header.tsx\n   ├─ Sidebar.tsx\n   └─ Breadcrumbs.tsx]:::frontend
    
    F_SRC --> F_LIB[lib/\n├─ api.ts              # API client\n├─ auth.ts             # Auth helpers\n├─ store/\n│  ├─ useCaseStore.ts  # Zustand store\n│  ├─ useAuthStore.ts\n│  └─ useUIStore.ts\n├─ hooks/\n│  ├─ useSignals.ts\n│  ├─ useDiagnosis.ts\n│  ├─ useTierActions.ts\n│  └─ useValidation.ts\n├─ utils/\n│  ├─ formatters.ts\n│  ├─ validators.ts\n│  ├─ constants.ts\n│  └─ helpers.ts\n└─ types/\n   ├─ campaign.ts\n   ├─ diagnosis.ts\n   ├─ action.ts\n   └─ escalation.ts]:::frontend
    
    FRONTEND --> F_PUBLIC[public/\n├─ favicon.ico\n├─ manifest.json\n└─ mock-data/]:::data
    
    %% Shared/Common
    ROOT --> SHARED[shared/]:::shared
    SHARED --> S_TYPES[types/\n├─ api.ts\n├─ campaign.ts\n├─ diagnosis.ts\n└─ enums.ts]:::shared
    SHARED --> S_CONST[constants/\n├─ tiers.ts\n├─ risk-levels.ts\n├─ issue-types.ts\n└─ api-endpoints.ts]:::shared
    SHARED --> S_UTILS[utils/\n├─ date-helpers.ts\n├─ formatters.ts\n└─ validators.ts]:::shared
    
    %% Documentation
    ROOT --> DOCS[docs/\n├─ architecture.md\n├─ api-spec.md\n├─ decision-framework.md\n├─ scenario-matrix.md\n├─ user-guide.md\n├─ deployment.md\n└─ diagrams/\n   ├─ system-architecture.mmd\n   ├─ decision-flow.mmd\n   ├─ data-flow.mmd\n   └─ sequence-diagrams.mmd]:::docs
    
    %% Data & Mocks
    ROOT --> DATA[data/\n├─ mock-campaigns.json\n├─ mock-policies.json\n├─ mock-performance.json\n├─ mock-billing.json\n├─ scenarios/\n│  ├─ campaign-not-serving.json\n│  ├─ policy-violation.json\n│  ├─ performance-decline.json\n│  ├─ optimization-opportunity.json\n│  └─ cross-campaign-impact.json\n└─ seeds/\n   └─ generate.py]:::data
    
    %% Scripts
    ROOT --> SCRIPTS[scripts/\n├─ dev-setup.sh\n├─ run-backend.sh\n├─ run-frontend.sh\n├─ run-all.sh\n├─ test.sh\n├─ lint.sh\n├─ build.sh\n├─ seed-data.py\n└─ validate-env.py]:::scripts
    
    %% GitHub Actions / CI
    ROOT --> GITHUB[.github/\n└─ workflows/\n   ├─ ci.yml\n   ├─ cd.yml\n   ├─ lint.yml\n   └─ test.yml]:::config
```

---

## 4. Data Flow Sequence Diagram

```mermaid
sequenceDiagram
    participant User
    participant Frontend
    participant IntakeAPI
    participant SignalAgg
    participant AdsAPI
    participant PolicyAPI
    participant PerfAPI
    participant BillingAPI
    participant DiagnosisEngine
    participant TierRouter
    participant Tier1Agent
    participant Tier2Agent
    participant Tier3Agent
    participant ActionExecutor
    participant Validator
    participant EscalationBuilder
    participant AuditLog
    participant KnowledgeBase

    User->>Frontend: Reports issue ("Campaigns not delivering")
    Frontend->>IntakeAPI: POST /api/v1/intake {issue, campaign_ids}
    IntakeAPI->>SignalAgg: gather_signals(campaign_ids, issue_context)
    
    par Parallel Signal Gathering
        SignalAgg->>AdsAPI: GET campaign_status
        SignalAgg->>PolicyAPI: GET policy_findings
        SignalAgg->>PerfAPI: GET performance_metrics (7d,30d,90d)
        SignalAgg->>BillingAPI: GET billing_status
    end
    
    AdsAPI-->>SignalAgg: Campaign statuses
    PolicyAPI-->>SignalAgg: Policy findings
    PerfAPI-->>SignalAgg: Performance trends
    BillingAPI-->>SignalAgg: Billing indicators
    
    SignalAgg->>SignalAgg: Check shared configs (budgets, targeting)
    SignalAgg-->>IntakeAPI: Aggregated signals
    IntakeAPI-->>Frontend: Intake confirmed + signal summary
    
    Frontend->>DiagnosisAPI: POST /api/v1/diagnosis {signals}
    DiagnosisAPI->>DiagnosisEngine: analyze(signals)
    DiagnosisEngine->>DiagnosisEngine: Score evidence, generate hypotheses
    DiagnosisEngine->>DiagnosisEngine: Assess cross-campaign impact
    DiagnosisEngine-->>DiagnosisAPI: Diagnosis {root_cause, confidence, impact, uncertainties}
    DiagnosisAPI-->>Frontend: Diagnosis result
    
    Frontend->>TierAPI: POST /api/v1/tier {diagnosis, user_permissions}
    TierAPI->>TierRouter: select_tier(diagnosis, permissions)
    TierRouter->>TierRouter: Risk matrix evaluation
    TierRouter-->>TierAPI: Selected tier + rationale
    TierAPI-->>Frontend: Tier assignment
    
    alt Tier 1: Self Service
        Frontend->>Tier1API: GET /api/v1/tier1/actions {diagnosis}
        Tier1API->>Tier1Agent: propose_fixes(diagnosis)
        Tier1Agent-->>Tier1API: Safe fixes list
        Tier1API-->>Frontend: Present fixes to user
        User->>Frontend: Approves fix
        Frontend->>ActionAPI: POST /api/v1/actions/execute {fix_id}
        ActionAPI->>ActionExecutor: execute(fix)
        ActionExecutor->>AdsAPI: Apply change
        ActionExecutor-->>ActionAPI: Execution result
        ActionAPI->>Validator: validate(fix, campaign_id)
        Validator->>PerfAPI: GET post-fix metrics
        Validator-->>ActionAPI: Validation result
        ActionAPI-->>Frontend: Success/failure + metrics
        
    else Tier 2: Self Heal
        Frontend->>Tier2API: GET /api/v1/tier2/analysis {diagnosis}
        Tier2API->>Tier2Agent: analyze_optimization(diagnosis)
        Tier2Agent-->>Tier2API: Optimization proposal + risk
        Tier2API-->>Frontend: Present proposal + approval gate
        User->>Frontend: Approves/Rejects
        alt Approved
            Frontend->>ActionAPI: POST /api/v1/actions/execute {proposal_id}
            ActionAPI->>ActionExecutor: execute_guarded(proposal)
            ActionExecutor->>AdsAPI: Apply optimization
            ActionExecutor-->>ActionAPI: Result
            ActionAPI->>Validator: validate_before_after(proposal)
            Validator->>PerfAPI: GET before/after metrics
            Validator-->>ActionAPI: Statistical validation
            ActionAPI-->>Frontend: Outcome + rollback option
        else Rejected
            Frontend->>Tier3API: Escalate to Agent Assisted
        end
        
    else Tier 3: Agent Assisted
        Frontend->>EscalationAPI: POST /api/v1/escalation {diagnosis, actions_tried}
        EscalationAPI->>EscalationBuilder: build_handoff_package()
        EscalationBuilder->>EscalationBuilder: Compile evidence, timeline, questions
        EscalationBuilder-->>EscalationAPI: Structured case
        EscalationAPI-->>Frontend: Handoff created + specialist queue position
        Specialist->>SpecialistUI: Reviews case
        Specialist->>ResolutionAPI: POST /api/v1/resolution {actions, notes}
        ResolutionAPI->>KnowledgeBase: capture_learning(case, resolution)
        KnowledgeBase-->>DiagnosisEngine: Update patterns
    end
    
    ActionAPI->>AuditLog: log(action, user, result, timestamp)
    EscalationAPI->>AuditLog: log(escalation, user, case_id, timestamp)
```

---

## 5. Tier Decision Logic (Detailed)

```mermaid
flowchart TD
    %% Styles
    classDef start fill:#263238,stroke:#455a64,stroke-width:2px,color:#fff
    classDef check fill:#fff3e0,stroke:#f57c00,stroke-width:2px
    classDef decision fill:#fff9c4,stroke:#fbc02d,stroke-width:2px
    classDef tier1 fill:#bbdefb,stroke:#1976d2,stroke-width:2px
    classDef tier2 fill:#ffe0b2,stroke:#f57c00,stroke-width:2px
    classDef tier3 fill:#ffcdd2,stroke:#d32f2f,stroke-width:2px
    classDef action fill:#f3e5f5,stroke:#7b1fa2,stroke-width:2px

    Start([Diagnosis Complete\nRoot Cause Identified]):::start
    
    %% Risk Assessment
    R1{Risk Level?}:::decision
    R2{Reversibility?}:::decision
    R3{Policy Sensitivity?}:::decision
    R4{Cross-Campaign\nImpact?}:::decision
    R5{User Permission\nfor Action?}:::decision
    R6{Complexity\nScore > 7?}:::decision
    R7{Confidence\n> 85%?}:::decision
    
    %% Risk Evaluation
    Start --> R1
    R1 -->|Critical| R3
    R1 -->|High| R2
    R1 -->|Medium| R4
    R1 -->|Low| R5
    
    R2 -->|Irreversible| R3
    R2 -->|Reversible| R4
    
    R3 -->|Restricted Category| T3_Agent[TIER 3: Agent Assisted]:::tier3
    R3 -->|Standard Policy| R4
    
    R4 -->|Yes - Blast Radius > 3| T3_Agent
    R4 -->|No / Contained| R5
    
    R5 -->|No| T3_Agent
    R5 -->|Yes| R6
    
    R6 -->|Yes| T3_Agent
    R6 -->|No| R7
    
    R7 -->|Yes| T1_Self[TIER 1: Self Service]:::tier1
    R7 -->|No| T2_Self[TIER 2: Self Heal]:::tier2
    
    %% Tier 1 Actions
    T1_Self --> A1[Present:\n• Resume paused\n• Fix budget\n• Update targeting\n• User clicks approve]:::action
    A1 --> V1[Validate: Post-fix\nserving check]:::action
    
    %% Tier 2 Actions
    T2_Self --> A2[Present:\n• Bid adjustment ±10%\n• Budget reallocation\n• Ad schedule change\n• Requires approval]:::action
    A2 --> V2[Validate: Before/after\nstatistical significance]:::action
    V2 -->|Degraded| RB[Rollback + Escalate]:::action
    
    %% Tier 3 Actions
    T3_Agent --> A3[Build handoff:\n• Evidence package\n• Actions attempted\n• Open questions\n• Specialist queue]:::action
    A3 --> V3[Specialist resolves\nUpdates knowledge base]:::action
    
    V1 & V2 & V3 --> End([Complete\nLog to audit trail]):::start
```

---

## 6. Scenario Coverage Matrix Visualization

```mermaid
flowchart LR
    %% Styles
    classDef situation fill:#e3f2fd,stroke:#1565c0,stroke-width:2px
    classDef signals fill:#fff3e0,stroke:#ef6c00,stroke-width:2px
    classDef logic fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px
    classDef action fill:#f3e5f5,stroke:#6a1b9a,stroke-width:2px
    classDef tier fill:#e0f2f1,stroke:#00695c,stroke-width:2px
    classDef guard fill:#fbe9e7,stroke:#bf360c,stroke-width:2px
    classDef output fill:#fce4ec,stroke:#c2185b,stroke-width:2px

    subgraph S1["Campaign Not Serving"]
        SI1[Situation:\nCampaign shows\n"Eligible" but\n0 impressions]:::situation
        SG1[Signals:\n• Status API\n• Policy API\n• Billing API\n• Budget check]:::signals
        SL1[Logic:\nIf paused→T1\nIf disapproved→T2/T3\nIf billing→T3\nIf config→T1]:::logic
        SA1[Action:\nT1: Resume/fix budget\nT2: N/A\nT3: Billing/policy]:::action
        ST1[Tier: T1/T3]:::tier
        SGD1[Guardrails:\n• No auto-resume\nif policy issue\n• Budget limits]:::guard
        SO1[Output:\nHealth summary\nEvidence\nNext step]:::output
    end
    
    subgraph S2["Policy Issue"]
        SI2[Situation:\nAds/assets\ndisapproved]:::situation
        SG2[Signals:\n• Policy findings\n• Violation details\n• Appeal history]:::signals
        SL2[Logic:\nClear violation→T1\nUncertain/restricted→T3\nNever auto-appeal]:::logic
        SA2[Action:\nT1: Show fix steps\nT3: Specialist\nreview required]:::action
        ST2[Tier: T1/T3]:::tier
        SGD2[Guardrails:\n• NEVER bypass\npolicy\n• Human review\nfor restricted]:::guard
        SO2[Output:\nPolicy details\nRemediation guide\nOr handoff]:::output
    end
    
    subgraph S3["Performance Decline"]
        SI3[Situation:\nCTR/CPA/\nConversions\ndropped]:::situation
        SG3[Signals:\n• 7d/30d/90d trends\n• Segment breakdown\n• Competitor data\n• Seasonality]:::signals
        SL3[Logic:\nCorrelate drivers\nConfidence scoring\nAvoid causation\nclaims]:::logic
        SA3[Action:\nT2: Guarded\noptimization\nT3: Complex\nmulti-factor]:::action
        ST3[Tier: T2/T3]:::tier
        SGD3[Guardrails:\n• Max ±15% bid\nchange\n• Statistical\nsignificance req]:::guard
        SO3[Output:\nDrivers ranked\nConfidence %\nExpected impact]:::output
    end
    
    subgraph S4["Optimization Opportunity"]
        SI4[Situation:\nCampaign healthy\nbut improvable]:::situation
        SG4[Signals:\n• Benchmark data\n• Lost impression share\n• Quality score\n• Audience gaps]:::signals
        SL4[Logic:\nPrioritize by\nimpact×effort\nRisk assessment]:::logic
        SA4[Action:\nT2: Propose with\napproval gate\nT1: Simple config]:::action
        ST4[Tier: T1/T2]:::tier
        SGD4[Guardrails:\n• Hypothesis, not\npromise\n• Rollback trigger]:::guard
        SO4[Output:\nPrioritized list\nRationale\nRisk/benefit]:::output
    end
    
    subgraph S5["Cross-Campaign Impact"]
        SI5[Situation:\nChange in one\naffects others]:::situation
        SG5[Signals:\n• Shared budgets\n• Portfolio bidding\n• Shared audiences\n• Negative KW lists]:::signals
        SL5[Logic:\nMap dependencies\nBlast radius\ncalculation\nUncertainty flag]:::logic
        SA5[Action:\nT3: Always\nescalate\nNever auto-fix]:::action
        ST5[Tier: T3]:::tier
        SGD5[Guardrails:\n• Mandatory\nhuman review\n• Impact simulation]:::guard
        SO5[Output:\nDependency map\nRisk assessment\nHandoff package]:::output
    end
```

---

## 7. Key Implementation Notes

### API Contracts (Shared Types)
```typescript
// shared/types/api.ts
interface IntakeRequest {
  issue_description: string;
  campaign_ids: string[];
  user_id: string;
  urgency: 'low' | 'medium' | 'high' | 'critical';
}

interface SignalPackage {
  campaign_status: CampaignStatus[];
  policy_findings: PolicyFinding[];
  performance_metrics: PerformanceMetrics;
  billing_status: BillingStatus;
  shared_configs: SharedConfig[];
  cross_campaign_impact: ImpactAssessment;
}

interface Diagnosis {
  root_cause: RootCause;
  confidence: number; // 0-100
  evidence_chain: Evidence[];
  alternative_explanations: Alternative[];
  impact_radius: ImpactRadius;
  uncertainties: UncertaintyFlag[];
  recommended_tier: SupportTier;
  tier_rationale: string;
}

type SupportTier = 'SELF_SERVICE' | 'SELF_HEAL' | 'AGENT_ASSISTED';

interface ActionProposal {
  id: string;
  tier: SupportTier;
  type: 'resume' | 'budget_fix' | 'bid_adjust' | 'targeting_update' | 'schedule_change';
  description: string;
  risk_level: 'low' | 'medium' | 'high';
  expected_impact: ImpactEstimate;
  requires_approval: boolean;
  guardrails: Guardrail[];
}

interface ValidationResult {
  success: boolean;
  before_metrics: Metrics;
  after_metrics: Metrics;
  statistical_significance: boolean;
  rollback_triggered: boolean;
  details: string;
}

interface EscalationPackage {
  case_id: string;
  symptoms: string[];
  evidence: Evidence[];
  diagnosis: Diagnosis;
  actions_attempted: ActionAttempt[];
  outstanding_questions: string[];
  cross_product_impact: ImpactAssessment;
  recommended_specialist: string;
  priority: 'P1' | 'P2' | 'P3';
}
```

### Guardrails Configuration
```python
# backend/config/guardrails.py
GUARDRAILS = {
    "SELF_SERVICE": {
        "max_budget_change_pct": 0,  # No budget changes
        "allowed_actions": ["resume_paused", "fix_targeting_typo", "update_schedule"],
        "requires_approval": True,
        "max_campaigns_per_action": 1,
    },
    "SELF_HEAL": {
        "max_bid_change_pct": 15,
        "max_budget_reallocation_pct": 20,
        "allowed_actions": ["bid_adjustment", "budget_reallocation", "ad_schedule", "audience_expansion"],
        "requires_approval": True,
        "requires_statistical_significance": True,
        "min_confidence": 70,
        "max_campaigns_per_action": 3,
        "rollback_on_degradation": True,
    },
    "AGENT_ASSISTED": {
        "max_bid_change_pct": None,  # No limit - specialist decides
        "allowed_actions": ["all"],
        "requires_approval": True,
        "requires_specialist": True,
        "mandatory_human_review": True,
    }
}

RISK_MATRIX = {
    # (Impact, Reversibility) -> Risk Level
    ("critical", "irreversible"): "critical",
    ("critical", "reversible"): "high",
    ("high", "irreversible"): "high",
    ("high", "reversible"): "medium",
    ("medium", "irreversible"): "medium",
    ("medium", "reversible"): "low",
    ("low", "irreversible"): "low",
    ("low", "reversible"): "low",
}
```

---

## 8. Quick Start Commands

```bash
# Project setup
make setup          # Creates venv, installs deps, generates mock data
make dev            # Runs backend (8000) + frontend (3000) concurrently
make test           # Runs full test suite
make lint           # Lints both backend & frontend
make build          # Production build
make seed           # Regenerates mock campaign data
make validate-env   # Checks all required env vars

# Individual services
make run-backend    # FastAPI on :8000
make run-frontend   # Next.js on :3000

# Demo scenarios
make demo-scenario1  # Campaign not serving
make demo-scenario2  # Policy violation
make demo-scenario3  # Performance decline
make demo-scenario4  # Optimization opportunity
make demo-scenario5  # Cross-campaign impact
```

---

## 9. Demo Acceptance Checklist

| Demo Requirement | Implementation | Status |
|------------------|----------------|--------|
| (1) Basic campaign check + suggested fix | Tier 1 flow with mock campaign | 🟢 Ready |
| (2) Performance diagnosis + guarded self-heal | Tier 2 flow with approval gate | 🟢 Ready |
| (3) Cross-campaign escalation + handoff | Tier 3 flow with specialist package | 🟢 Ready |
| Evidence shown at each step | EvidencePanel, ConfidenceMeter | 🟢 Ready |
| Final status displayed | ValidationResult, EscalationPackage | 🟢 Ready |
| Decision framework one-pager | DECISION_FRAMEWORK.md | 🟢 Ready |
| Scenario coverage matrix | SCENARIO_COVERAGE.md | 🟢 Ready |
| Pitch deck | PITCH_DECK.md | 🟢 Ready |

---

*Generated for Google Ads Multi-Product Campaign Support Hackathon*
*Event Date: 3-Dec-2027*
*Team: [Your Team Name]*