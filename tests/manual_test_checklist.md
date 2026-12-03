# Manual Test Verification Checklist

This document provides step-by-step verification procedures for testing the **IoT Device Fault Diagnosis & Predictive Maintenance Recommendation System**.

---

## Test Execution Summary

| Test # | Test Scenario | Automated Test Function | Manual UI Step | Status |
| :---: | :--- | :--- | :--- | :---: |
| **1** | Normal readings display without alert | `test_1_normal_readings_do_not_generate_alert` | Inspect baseline readings on healthy machines | ✅ PASS |
| **2** | Temperature exceedance creates alert | `test_2_temperature_threshold_exceedance_creates_alert` | Verify `AIR-COMPRESSOR-03` alert banner | ✅ PASS |
| **3** | Gradual vibration drift detected | `test_3_gradual_vibration_drift_detected` | Verify `CNC-MILL-01` drift indicator | ✅ PASS |
| **4** | Quality flags (missing/glitch/duplicate/stale) | `test_4_data_quality_flags_handled` | Check `COOLANT-PUMP-04` & `CONVEYOR-MOTOR-05` | ✅ PASS |
| **5** | Empty time range displays useful state | `test_5_empty_time_range_displays_empty_state` | Query future UTC time range | ✅ PASS |
| **6** | IoT connector outage & bounded retry | `test_6_iot_connector_retry_behavior_is_bounded` | Click "Test Health Probe" on `CONN-MQTT-05` | ✅ PASS |
| **7** | Invalid LLM output does not create task | `test_7_invalid_or_incomplete_llm_output_does_not_create_task` | Submit invalid task payload via API | ✅ PASS |
| **8** | Engineer diagnosis review workflow | `test_8_engineer_can_review_edit_approve_reject_and_audited` | Approve / Edit diagnosis modal in UI | ✅ PASS |
| **9** | Idempotency protection & duplicate prevention | `test_9_approved_diagnosis_creates_task_with_idempotency` | Double-click "Create Maintenance Task" | ✅ PASS |
| **10** | Role-based authorization enforcement | `test_10_unauthorized_roles_cannot_perform_restricted_actions` | Switch to Operations Manager and attempt edit | ✅ PASS |
| **11** | Task status updates, resolution, audit trail | `test_11_task_updates_and_closure_audited` | Drag / update task to `RESOLVED` on board | ✅ PASS |
| **12** | Manager metrics & documented definitions | `test_12_manager_metrics_use_documented_definitions` | Inspect `/manager` KPIs & definitions | ✅ PASS |
| **13** | System health endpoint & connectors | `test_13_health_and_integration_status` | Check `GET /api/v1/health` & `/integration` | ✅ PASS |

---

## Detailed Step-by-Step Manual Test Procedures

### Test 1: Normal Readings Display Without Generating an Alert
- **Steps:** Navigate to `/fleet`. Locate machines operating within baseline (e.g. initial readings window).
- **Expected Result:** Status badge displays green `NORMAL`. No threshold alert cards are triggered.

### Test 2: Temperature Threshold Exceedance Creates Alert with Evidence
- **Steps:** Click on `AIR-COMPRESSOR-03` (`/devices/AIR-COMPRESSOR-03`).
- **Expected Result:** Red alert banner displays: `Discharge air temperature sustained above 105°C critical limit (106.2°C observed)`. Evidence displays the specific rule: `UPPER_CRITICAL_THRESHOLD_EXCEEDED (>= 105.0 °C)`.

### Test 3: Gradual Vibration Drift Detected According to Configured Rule
- **Steps:** Click on `CNC-MILL-01` (`/devices/CNC-MILL-01`).
- **Expected Result:** The vibration chart displays gradual upward slope (+2.8 mm/s over 20 sampling intervals). The alert evidences chain lists `GRADUAL_VIBRATION_DRIFT_DETECTED (Drift +2.8 mm/s RMS over 20 cycles)`.

### Test 4: Missing, Malformed, Out-of-Range, Duplicate, and Late Readings Handled Correctly
- **Steps:** Inspect `COOLANT-PUMP-04` and `CONVEYOR-MOTOR-05`.
- **Expected Result:**
  - Reading at cycle #45 displays yellow marker labeled `MISSING_VALUE`. Chart interpolates without crashing.
  - Reading at cycle #50 displays purple marker labeled `MALFORMED_SENSOR_GLITCH` (filtered out of normal scaling).
  - Cycle #55 correctly flags `DUPLICATE_TIMESTAMP`.
  - `CONVEYOR-MOTOR-05` indicates `STALE_SOURCE_LAG` due to edge broker disconnect.

### Test 5: Empty Time Range Displays a Useful Empty State
- **Steps:** Request time range `from=2030-01-01T00:00:00Z` to `to=2030-01-02T00:00:00Z`.
- **Expected Result:** Chart displays friendly informational placeholder: `"No telemetry readings available in this time range"` rather than a broken or blank canvas.

### Test 6: IoT Connector Outage & Bounded Retry Behavior
- **Steps:** Navigate to `/integration`. Find `CONN-MQTT-05` in `DEGRADED` state. Click **Test Health Probe**.
- **Expected Result:** Probe confirms bounded retry status (e.g. `Probe attempt #4/5`). The system does not loop infinitely.

### Test 7: Invalid, Incomplete, or Unavailable LLM Output Does Not Create a Task
- **Steps:** Attempt to POST to `/api/v1/tasks` with an invalid device or malformed payload.
- **Expected Result:** Server responds with HTTP 404/400. In-memory task list count remains unchanged.

### Test 8: Engineer Review Workflow & Audit Log
- **Steps:** Log in as `maintenance@example.ai`. Open `/diagnoses`. Click **Review Details** on any pending diagnosis. Click **Approve Diagnosis** or **Edit Diagnosis**. Add technical notes.
- **Expected Result:** Status transitions to `APPROVED`. Navigate to `/manager` and inspect Audit Trail: an audit record is stored with `DIAGNOSIS_REVIEW`, engineer email, and timestamp.

### Test 9: Idempotency Protection Prevents Duplicate Tasks
- **Steps:** On an approved diagnosis, click **Create Maintenance Task**. Click it a second time.
- **Expected Result:** The existing work order is returned. Exactly one task is created in `/tasks`.

### Test 10: Role-Based Authorization Restrictions
- **Steps:** Switch role to `OPERATIONS_MANAGER` (`operations@example.ai`). Open `/diagnoses`.
- **Expected Result:** Approval action buttons are hidden in UI. Direct API POST to `/api/v1/diagnoses/{id}/review` responds with HTTP 403 Forbidden.

### Test 11: Task Updates, Resolution, and Closure
- **Steps:** In `/tasks`, click **Update Task / Status**. Set status to `RESOLVED` and enter completion notes.
- **Expected Result:** Task moves to Resolved lane. `closed_at_utc` timestamp is stamped. Audit trail registers `TASK_UPDATE`.

### Test 12: Manager Metrics & Documented Definitions
- **Steps:** Navigate to `/manager`.
- **Expected Result:** Displays context banner with ISO 10816-3 definitions, MTTR response time (18.4m), MTTR resolution time (3.8h), and baseline historical downtime breakdown (1,670 total recorded minutes).

### Test 13: System Health Endpoint
- **Steps:** Open `http://localhost:8000/api/v1/health` in browser or curl.
- **Expected Result:** Returns HTTP 200: `{"status": "healthy", "devices_loaded": 5, "active_connectors": 4, "vector_store": "ChromaDB Ready"}`.
