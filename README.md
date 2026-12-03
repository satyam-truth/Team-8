# IoT Device Fault Diagnosis & Predictive Maintenance Recommendation System

An industrial decision-support platform designed for manufacturing reliability and maintenance teams. The system continuously evaluates IoT telemetry streams across plant machinery, detects early-stage mechanical and electrical faults via explainable anomaly detection, correlates findings against historical incident archives using ChromaDB RAG, produces grounded root-cause diagnoses via Multi-Shot LLM reasoning, and enforces strict Human-in-the-Loop maintenance task workflows.

---

## Key Features

1. **Fleet Overview Dashboard:** Real-time visibility into production machinery health, active alarms, ISO 10816-3 vibration bands, UTC timestamp synchronization, and multi-attribute line filtering.
2. **Interactive Time-Series Telemetry:** 5-minute telemetry visualization (Temperature, Vibration, Pressure, Motor Current, Rotational Speed) with normal envelopes, warning dashed lines, critical limits, and data quality flags (`MISSING_VALUE`, `MALFORMED_SENSOR_GLITCH`, `DUPLICATE_TIMESTAMP`, `STALE_SOURCE_LAG`).
3. **Multi-Shot GenAI Diagnostic Engine:** Generates structured diagnostic assessments with root causes, confidence ratings, evidence chains, alternative explanations, actionable inspection steps, and OSHA Lockout/Tagout (LOTO) safety protocols.
4. **Advisory Human-in-the-Loop Review:** AI outputs are advisory. Maintenance engineers can **Approve**, **Edit**, **Reject**, or **Request More Data** before recommendations can be converted into maintenance tasks.
5. **Audited Maintenance Task Tracking:** Kanban board and work order tracking with strict idempotency protection against duplicate submissions.
6. **Executive Operations Analytics:** Mean time to diagnostic review (18.4m), resolution time (3.8h), task backlog distribution, and empirical downtime baselines (1,670 total recorded minutes).
7. **OT / IT Integration Health:** Live status of fieldbus gateways (OPC-UA, Modbus TCP, MQTT Edge brokers) with bounded retry behaviors and zero secret leakage.
8. **AI Observability & Budget Tracking:** Real-time token counter, USD expenditure calculations across models, and a visual utilization gauge tracking consumption against the allocated **$25.00** hackathon budget.
9. **Interactive AI Assistant:** Guardrailed conversational maintenance expert with topic boundary checks and full conversation history.

---

## Tech Stack

- **Backend:** Python 3.12, FastAPI, Uvicorn, Pydantic v2, AsyncOpenAI (GenAILab TCS Internal Gateway with SSL verification disabled), PyJWT, WebSockets, ChromaDB (Vector Store).
- **Frontend:** Next.js 14.2.29 (App Router), React 18.3.1, Tailwind CSS, Lucide Icons, Axios, Zustand (SSR hydrate pattern), React Hot Toast.
- **Theme:** Enterprise Blue, Emerald Green, and Crisp White.
- **Data Persistence:** In-memory session state dicts (per hackathon constraints) pre-seeded from realistic CSV files.

---

## Demo Credentials & Role Permissions

| Role | Username / Email | Password | Allowed Capabilities |
| :--- | :--- | :--- | :--- |
| **Maintenance Engineer** | `maintenance@example.ai` | `test123` | View telemetry, trigger AI diagnoses, approve/edit/reject diagnoses, create/update/close maintenance tasks. |
| **Operations Manager** | `operations@example.ai` | `test123` | View fleet, active alerts, manager KPI analytics, downtime baselines, and audit trails. (Task modification restricted). |
| **IT Support** | `support@example.ai` | `test123` | Monitor OT connector health, trigger health probes, configure polling intervals, register new platform adapters. |
| **Administrator** | `admin@example.ai` | `test123` | Full access across all diagnostic, operational, and system configuration modules. |

*Note: Demo authentication is pre-configured for hackathon evaluation and must be replaced with corporate SSO / OAuth2 (e.g. Azure AD / Okta) in production.*

---

## Setup & Run Instructions (Windows PowerShell)

### Prerequisites
- Python 3.12+ installed
- Node.js v18+ or v20+ and npm installed

### 1. Backend Setup & Run
Open a PowerShell terminal:
```powershell
# Navigate to backend directory
cd backend

# Create virtual environment (optional if running in system Python)
python -m venv venv
.\venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Start FastAPI server on port 8000
python -m uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```
The backend API and Swagger UI will be accessible at:
- API Base: `http://localhost:8000`
- Interactive OpenAPI Docs: `http://localhost:8000/docs`
- Health Endpoint: `http://localhost:8000/api/v1/health`

### 2. Frontend Setup & Run
Open a second PowerShell terminal:
```powershell
# Navigate to frontend directory
cd frontend

# Install node dependencies
npm install

# Start Next.js development server on port 3000
npm run dev
```
Open your browser and navigate to:
**`http://localhost:3000`**

Click any of the **One-Click Demo Logins** on the login page to enter the dashboard!

---

## Environment Variables

A `.env.example` file is included in the project root. For convenience, `backend/.env` is pre-configured with the required GenAILab credentials:

```env
PORT=8000
HOST=0.0.0.0
JWT_SECRET=super-secret-iot-jwt-key-2026-hackathon
JWT_ALGORITHM=HS256
JWT_EXPIRATION_HOURS=8

# LLM Gateway Config (GenAILab TCS Internal Gateway)
OPENAI_BASE_URL=https://genailab.tcs.in/v1
OPENAI_API_KEY=sk-Nae1UqI4XTO0HQqBKutnnw
PRIMARY_MODEL=azure/genailab-maas-gpt-4o
FALLBACK_MODEL=azure/genailab-maas-gpt-4o-mini
REASONING_MODEL=azure_ai/genailab-maas-DeepSeek-R1
EMBEDDING_MODEL=azure/genailab-maas-text-embedding-3-large

# Data & Budget Observability
DATA_DIR=../data
DEMO_BUDGET_USD=25.00
```

---

## Synthetic Data Scenarios

The system seeds 5 core industrial assets with 100 timestamped readings each (500 total records) in `data/sensor_readings.csv`:

1. **`CNC-MILL-01` (5-Axis High-Speed Milling Center):**
   - Early cycles: Normal operation (20-70°C, vibration < 4.5 mm/s).
   - Cycles 61-85: **Gradual vibration drift** exceeding warning threshold (+2.8 mm/s trend).
   - Cycles 86-99: Spindle roller bearing cage damage: vibration spikes to **7.3 mm/s** (Critical > 7.1) and temperature reaches **74.2°C**.
2. **`HYDRAULIC-PRESS-02` (Heavy Stamping Press):**
   - Normal operation at 18,500 kPa.
   - Proportional relief valve seal erosion causes main hydraulic pressure to collapse to **3,850 kPa** (Critical < 4,000 kPa) while motor current surges to **31.5 A**.
3. **`AIR-COMPRESSOR-03` (Rotary Screw Utility Compressor):**
   - Heat exchanger fouling and oil separator restriction cause thermal runaway: discharge temperature escalates to **106.2°C** (Critical > 105°C).
4. **`COOLANT-PUMP-04` (Centrifugal High-Pressure Pump):**
   - Cavitation incident: discharge pressure drops to **72.0 kPa** (Critical < 75 kPa).
   - Injected edge cases: cycle #45 has a `MISSING_VALUE`, cycle #50 has a `MALFORMED_SENSOR_GLITCH` (999.99 mm/s), cycle #55 simulates a `DUPLICATE_TIMESTAMP`.
5. **`CONVEYOR-MOTOR-05` (Assembly Main Conveyor Drive):**
   - Drive belt slip and pillow block bearing binding: speed drops to **280 RPM** (Critical < 300) while current spikes to **28.5 A**.
   - Edge broker packet drops simulate a `STALE_SOURCE_LAG` condition.

To re-generate the CSV files:
```powershell
python backend/utils/seed_generator.py
```

---

## Automated & Manual Testing

The project includes an automated test verification suite covering all 13 evaluation requirements:
```powershell
cd tests
python -u run_tests.py
```
**Results:** `13 PASSED, 0 FAILED in 1.20 seconds`.

Refer to [`tests/manual_test_checklist.md`](tests/manual_test_checklist.md) for detailed human-executable test steps.

---

## Security, Privacy & Plant Deployment Guidance

1. **Air-Gapped Operation & Deterministic Fallbacks:** If the cloud LLM gateway is offline, unconfigured, or firewalled, the system automatically transitions into an instantaneous deterministic industrial rule engine without crashing or blocking.
2. **Zero Direct Equipment Control:** The platform is strictly an advisory decision-support tool. It has no physical actuation outputs and cannot bypass plant interlocks or execute unreviewed commands.
3. **Zero Secret Leakage:** All API keys, certificates, and JWT secrets are evaluated server-side. No client-side code has access to backend credentials.
4. **Edge Deployment:** In a real manufacturing environment, the backend container can be deployed on an edge gateway (e.g. Siemens IPC, Advantech, or AWS Greengrass / Azure IoT Edge) co-located on the plant OT network to minimize latency and satisfy data sovereignty policies.

---

## Limitations & Next Steps for Production Hardening

- **Data Retention & Timescale DB:** For high-frequency sensor streams (e.g. 1 kHz accelerometer vibration raw waveforms), replace the in-memory store with an enterprise time-series database such as TimescaleDB or InfluxDB.
- **Enterprise SSO:** Integrate SAML 2.0 / OpenID Connect with Azure Active Directory (Microsoft Entra ID) to enforce corporate MFA and hardware token authentication.
- **Automated Sensor Calibration Loops:** Connect bidirectional feedback to fieldbus calibrators to automatically flag sensors requiring recalibration based on repeated drift patterns.
