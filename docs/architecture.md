# Architecture & Technical Design

## Overview

The **IoT Device Fault Diagnosis and Maintenance Recommendation System** is built on an enterprise-grade multi-tier architecture designed for industrial plant telemetry monitoring, explainable anomaly detection, Retrieval-Augmented Generation (RAG) with historical maintenance records, Multi-Shot LLM diagnostic reasoning, and strict Human-in-the-Loop governance.

---

## High-Level Architecture Diagram

```
+-----------------------------------------------------------------------------------+
|                            ENTERPRISE FRONTEND LAYER                              |
|   Next.js 14 (App Router) + React 18 + Tailwind CSS + Lucide Icons + Zustand SSR  |
|                                                                                   |
|  [Fleet Overview]   [Device Detail]   [Diagnosis Review]  [Maintenance Tasks]     |
|  [Manager View]     [IT Connectors]   [AI Observability]  [AI Assistant]          |
+------------------------------------------+----------------------------------------+
                                           | REST (Axios) + WebSockets (/ws/diagnosis)
                                           v
+-----------------------------------------------------------------------------------+
|                            APPLICATION API LAYER (FastAPI)                        |
|                                                                                   |
|  /api/v1/auth          JWT Authentication (8h expiry, demo logins, role checks)   |
|  /api/v1/devices       Fleet overview, multi-attribute filter, time-series        |
|  /api/v1/alerts        Telemetry anomaly detection, ISO 10816-3 alerts            |
|  /api/v1/diagnoses     Multi-Shot LLM generation, Engineer Review & Audit         |
|  /api/v1/tasks         Work order tracking with strict idempotency keys           |
|  /api/v1/metrics       Manager KPIs, MTTR response, downtime baselines            |
|  /api/v1/integration   OT Connector health, bounded retry, adapter registry       |
|  /api/v1/observability Token counter, USD expenditure, $25 budget gauge          |
|  /api/v1/assistant     Interactive guardrailed chat with full history             |
+------------------------------------------+----------------------------------------+
                                           |
         +---------------------------------+--------------------------------+
         |                                                                  |
         v                                                                  v
+-----------------------------------+              +--------------------------------+
|     ANOMALY DETECTION ENGINE      |              |   MULTI-AGENT GENAI PIPELINE   |
|                                   |              |                                |
|  - Deterministic threshold checks |              |  1. Diagnosis Agent (Multi-Shot|
|    (Normal / Warning / Critical)  |              |     azure/gpt-4o + fallback)   |
|  - Gradual vibration drift slope  |              |  2. Recommendation Agent (Tasks|
|  - Data quality flag filtering    |              |     & OSHA LOTO safety notes)  |
|    (Glitch / Missing / Duplicate) |              |  3. Verification Agent         |
+-----------------------------------+              |     (Confidence calibration)   |
                                                   +----------------+---------------+
                                                                    |
                                                                    v
+-----------------------------------------------------------------------------------+
|                       RAG RETRIEVAL & VECTOR DATABASE LAYER                       |
|   ChromaDB In-Memory Collection (`historical_fault_incidents`)                    |
|   - Indexes historical plant failure modes, symptoms, root cause & resolutions    |
|   - Zero-network deterministic vector embeddings for air-gapped security          |
+-----------------------------------------------------------------------------------+
                                           |
                                           v
+-----------------------------------------------------------------------------------+
|                          IN-MEMORY DATA STORE & INGESTION                         |
|   - In-Memory Python Dicts (Hackathon Specification: No Database Imports)         |
|   - Pre-seeded from `sensor_readings.csv`, `devices.csv`, `fault_incidents.csv`  |
+-----------------------------------------------------------------------------------+
```

---

## Prompting Strategy: Why Multi-Shot Prompting?

In industrial maintenance and reliability engineering, generic zero-shot prompts frequently produce vague, conversational responses with unstructured text or unrealistic corrective actions. 

We implemented **Multi-Shot In-Context Prompting** with 3 concrete exemplars:
1. **CNC High-Speed Spindle Bearing Spalling:** Models high-frequency vibration drift (>7.1 mm/s) + temperature rise (74°C) mapping to bearing raceway spalling and ceramic hybrid replacement.
2. **Hydraulic Stamping Press Relief Valve Erosion:** Models pressure drop (<4000 kPa) + motor current rise mapping to relief valve seal erosion and fluid particulate sampling.
3. **Rotary Screw Air Compressor Heat Exchanger Fouling:** Models discharge air overheat (>105°C) mapping to separator element restriction and acid recirculation descaling.

This guarantees:
- Strict JSON schema adherence without formatting failures.
- Direct grounding of root causes on observed telemetry evidence.
- Actionable priority, rationale, and specific OSHA Lockout/Tagout (LOTO) safety advisories.

---

## Role-Based Access Control (RBAC) Matrix

| Endpoint / Action | Maintenance Engineer | Operations Manager | IT Support | Administrator |
| :--- | :---: | :---: | :---: | :---: |
| View Fleet & Time-Series | ✅ | ✅ | ✅ | ✅ |
| Trigger AI Diagnosis | ✅ | ❌ | ❌ | ✅ |
| Review / Approve Diagnosis | ✅ | ❌ (View only) | ❌ | ✅ |
| Create / Update Tasks | ✅ | ❌ | ❌ | ✅ |
| View Manager Metrics & KPIs | ✅ | ✅ | ❌ | ✅ |
| Test Poll IT Connectors | ❌ | ❌ | ✅ | ✅ |
| Register New IoT Adapters | ❌ | ❌ | ✅ | ✅ |
| View AI Observability & Budget | ✅ | ✅ | ✅ | ✅ |
| Interactive AI Assistant | ✅ | ✅ | ✅ | ✅ |

---

## Idempotency Protection

To prevent duplicate work orders when engineers double-click or network retries occur:
- Clients send an `idempotency_key` (e.g. `IDEM-DIAG-AUTO-001`).
- The backend verifies if `idempotency_key` exists in `data_store.idempotency_records`.
- If matched, the previously generated `task_id` is returned immediately with HTTP 200 without creating a duplicate.
- Diagnoses also track `created_task_id` to prevent redundant task creation from the same approved diagnosis.
