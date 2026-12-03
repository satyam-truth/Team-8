# Multi-Product Campaign Support Assistant

> **Google Ads Hackathon Project** | Event: 3-Dec-2027
> 
> An intelligent, tiered campaign-support assistant that checks campaign status, diagnoses issues, recommends safe fixes, and escalates complex cross-product cases.

## 🎯 Overview

This prototype implements a unified support journey across three tiers:

| Tier | Capability | User Experience |
|------|------------|-----------------|
| **SELF SERVICE** | One-click checks, basic fixes, policy checks | Consolidated health summary, evidence, clear next step |
| **SELF HEAL** | Automated analysis, guarded optimization, approval gates | Diagnosis, proposed change, approval, before/after outcome |
| **AGENT ASSISTED** | Complex case recognition, cross-product impact, specialist handoff | Structured case with symptoms, evidence, actions attempted |

## 🏗️ Architecture

```
┌─────────────┐     ┌─────────────┐     ┌─────────────┐
│   Intake    │────▶│  Signals    │────▶│ Diagnosis   │
│  (Parse)    │     │  (APIs)     │     │  Engine     │
└─────────────┘     └─────────────┘     └──────┬──────┘
                                               │
                    ┌─────────────┐     ┌──────▼──────┐
                    │   Tier 3    │◀────│  Tier Route │
                    │  Specialist │     │  Decision   │
                    └─────────────┘     └──────┬──────┘
                                               │
                    ┌─────────────┐     ┌──────▼──────┐
                    │   Tier 2    │◀────│             │
                    │  Self Heal  │     │             │
                    └─────────────┘     └──────┬──────┘
                                               │
                    ┌─────────────┐     ┌──────▼──────┐
                    │   Tier 1    │◀────│             │
                    │ Self Service│     │             │
                    └─────────────┘     └─────────────┘
```

## 🚀 Quick Start

### Prerequisites
- Python 3.12+
- Node.js 18+ / 20+
- Docker (optional)

### Backend Setup
```bash
cd backend
python -m venv venv
source venv/bin/activate  # Windows: .\venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
python -m uvicorn main:app --reload --port 8000
```

### Frontend Setup
```bash
cd frontend
npm install
npm run dev
```

### Run All (Development)
```bash
make dev
# Or use the script:
./scripts/run-all.sh
```

## 📁 Project Structure

```
multi-product-campaign-support/
├── backend/                 # FastAPI backend
│   ├── api/                # API endpoints (intake, signals, diagnosis, tiers, actions, validation, escalation)
│   ├── services/           # Business logic (ads_client, diagnosis_engine, tier_router, etc.)
│   ├── models/             # Pydantic schemas & enums
│   ├── agents/             # Tier-specific agents (tier1, tier2, tier3, orchestrator)
│   ├── utils/              # Helpers, mock data generators
│   ├── config/             # Settings, constants, feature flags
│   └── tests/              # Unit & integration tests
├── frontend/               # Next.js 14 frontend
│   ├── src/app/            # App Router pages (intake, diagnosis, tiers, escalation, history)
│   ├── src/components/     # React components (ui, intake, diagnosis, tiers, validation, escalation)
│   ├── src/lib/            # API client, stores, hooks, types
│   └── public/             # Static assets, mock data
├── shared/                 # Shared types & constants (TypeScript + Python)
│   ├── types/              # API contracts, domain models
│   ├── constants/          # Tier definitions, risk levels, issue types
│   └── utils/              # Shared formatters, validators
├── data/                   # Mock data & scenario definitions
│   ├── mock-campaigns.json
│   ├── mock-policies.json
│   ├── mock-performance.json
│   ├── mock-billing.json
│   └── scenarios/          # Demo scenarios
├── docs/                   # Documentation
│   ├── architecture.md
│   ├── decision-framework.md
│   ├── scenario-matrix.md
│   └── diagrams/
├── scripts/                # Dev & build scripts
└── .github/workflows/      # CI/CD pipelines
```

## 🎬 Demo Scenarios

| Scenario | Tier | Key Signals |
|----------|------|-------------|
| Campaign Not Serving | T1/T3 | Status, Policy, Billing, Budget |
| Policy Violation | T1/T3 | Policy findings, violation details |
| Performance Decline | T2/T3 | 7d/30d/90d trends, segments |
| Optimization Opportunity | T1/T2 | Benchmarks, impression share, quality score |
| Cross-Campaign Impact | T3 | Shared budgets, portfolio bidding, audiences |

## 🔧 Configuration

### Environment Variables (Backend)
```env
# API
PORT=8000
HOST=0.0.0.0

# Google Ads API (mock or real)
GOOGLE_ADS_DEVELOPER_TOKEN=your_token
GOOGLE_ADS_CLIENT_ID=your_client_id
GOOGLE_ADS_CLIENT_SECRET=your_client_secret
GOOGLE_ADS_REFRESH_TOKEN=your_refresh_token

# LLM (for diagnosis engine)
OPENAI_API_KEY=your_key
OPENAI_BASE_URL=https://api.openai.com/v1
PRIMARY_MODEL=gpt-4o
FALLBACK_MODEL=gpt-4o-mini

# Feature Flags
USE_MOCK_DATA=true
ENABLE_SELF_HEAL=true
ENABLE_AGENT_ASSISTED=true
```

### Frontend Config
```env
NEXT_PUBLIC_API_URL=http://localhost:8000
NEXT_PUBLIC_WS_URL=ws://localhost:8000
```

## 🧪 Testing

```bash
# Backend tests
cd backend
pytest tests/ -v

# Frontend tests
cd frontend
npm test

# Integration tests
make test-integration
```

## 📚 Documentation

- [Architecture](docs/architecture.md) - System design & data flow
- [Decision Framework](docs/decision-framework.md) - Tier routing logic
- [Scenario Matrix](docs/scenario-matrix.md) - Coverage & test cases
- [API Spec](docs/api-spec.md) - Endpoint definitions
- [Deployment](docs/deployment.md) - Production deployment guide

## 🏆 Hackathon Deliverables

- [x] Working prototype with all three tiers
- [x] Decision framework (one-page flow)
- [x] Scenario coverage matrix
- [x] Demo & pitch materials

## 📄 License

Hackathon prototype - internal use only.