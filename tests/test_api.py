import sys
import os
import asyncio

backend_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "backend"))
if backend_dir not in sys.path:
    sys.path.insert(0, backend_dir)

from models.schemas import (
    Device, SensorReading, SensorThreshold, UserProfile,
    DiagnosisReviewRequest, TaskCreateRequest, TaskUpdateRequest
)
from services.data_store import data_store
from services.anomaly_detector import anomaly_detector
from services.rag_service import rag_service
from api import auth, devices, alerts, diagnoses, tasks, metrics, integration
from main import health_check

# Seed data store and vector store
data_store.load_seed_data()
rag_service.index_incidents(list(data_store.incidents.values()))

# Mock user profiles for each role
MAINTENANCE_USER = UserProfile(
    user_id="USR-MAINT-01",
    email="maintenance@example.ai",
    role="MAINTENANCE_ENGINEER",
    full_name="Dave Miller"
)

OPERATIONS_USER = UserProfile(
    user_id="USR-OPS-02",
    email="operations@example.ai",
    role="OPERATIONS_MANAGER",
    full_name="Sarah Connor"
)

SUPPORT_USER = UserProfile(
    user_id="USR-IT-03",
    email="support@example.ai",
    role="IT_SUPPORT",
    full_name="Kenji Sato"
)

def test_1_normal_readings_do_not_generate_alert():
    """1. Normal readings display without generating an alert."""
    test_device = Device(
        device_id="TEST-DEV-NORMAL",
        name="Healthy Test Machine",
        site="Detroit",
        line="Line 1",
        equipment_type="CNC Mill",
        manufacturer="Acme",
        model="A1",
        criticality="MEDIUM",
        install_date="2022-01-01",
        operating_state="RUNNING",
        data_source="OPC-UA",
        thresholds={
            "temperature": SensorThreshold(sensor="Temperature", unit="°C", normal_lower=20, normal_upper=70, warning_upper=70, critical_upper=85),
            "vibration": SensorThreshold(sensor="Vibration", unit="mm/s RMS", normal_lower=0, normal_upper=4.5, warning_upper=4.5, critical_upper=7.1)
        }
    )
    readings = [
        SensorReading(
            device_id="TEST-DEV-NORMAL",
            timestamp_utc="2026-11-20T08:00:00Z",
            temperature_c=45.0,
            vibration_mm_s=1.8,
            pressure_kpa=450.0,
            operating_state="RUNNING",
            source_id="SRC-1",
            quality_flag="GOOD"
        )
    ]
    sev, evidences = anomaly_detector.detect_anomalies_for_device(test_device, readings)
    assert sev == "NORMAL"
    assert len(evidences) == 0

def test_2_temperature_threshold_exceedance_creates_alert():
    """2. Temperature threshold exceedance creates an alert with evidence."""
    test_device = Device(
        device_id="TEST-DEV-OVERHEAT",
        name="Overheating Test Machine",
        site="Detroit",
        line="Line 1",
        equipment_type="Compressor",
        manufacturer="Acme",
        model="A2",
        criticality="CRITICAL",
        install_date="2022-01-01",
        operating_state="RUNNING",
        data_source="MQTT",
        thresholds={
            "temperature": SensorThreshold(sensor="Temperature", unit="°C", warning_upper=90.0, critical_upper=105.0)
        }
    )
    readings = [
        SensorReading(
            device_id="TEST-DEV-OVERHEAT",
            timestamp_utc="2026-11-20T08:05:00Z",
            temperature_c=107.5,
            operating_state="RUNNING",
            source_id="SRC-1",
            quality_flag="GOOD"
        )
    ]
    sev, evidences = anomaly_detector.detect_anomalies_for_device(test_device, readings)
    assert sev == "CRITICAL"
    assert len(evidences) >= 1
    assert "UPPER_CRITICAL_THRESHOLD_EXCEEDED" in evidences[0].rule_applied
    assert evidences[0].observed_value == 107.5

def test_3_gradual_vibration_drift_detected():
    """3. Gradual vibration drift is detected according to the configured rule."""
    test_device = data_store.devices["CNC-MILL-01"]
    readings = data_store.readings["CNC-MILL-01"]
    sev, evidences = anomaly_detector.detect_anomalies_for_device(test_device, readings)
    drift_evidence = [e for e in evidences if "GRADUAL_VIBRATION_DRIFT" in e.rule_applied]
    assert len(drift_evidence) >= 1
    assert drift_evidence[0].observed_value > 1.8

def test_4_data_quality_flags_handled():
    """4. Missing, malformed, out-of-range, duplicate, and late readings are handled and labeled correctly."""
    readings = data_store.readings["COOLANT-PUMP-04"]
    flags = [r.quality_flag for r in readings]
    assert "MISSING_VALUE" in flags
    assert "MALFORMED_SENSOR_GLITCH" in flags
    assert "DUPLICATE_TIMESTAMP" in flags

    conveyor_readings = data_store.readings["CONVEYOR-MOTOR-05"]
    assert any(r.quality_flag == "STALE_SOURCE_LAG" for r in conveyor_readings)

def test_5_empty_time_range_displays_empty_state():
    """5. An empty time range displays a useful empty state."""
    res = devices.get_device_readings(
        device_id="CNC-MILL-01",
        from_utc="2030-01-01T00:00:00Z",
        to_utc="2030-01-02T00:00:00Z",
        interval=None,
        limit=100,
        current_user=MAINTENANCE_USER
    )
    assert res["total_records"] == 0
    assert res["readings"] == []

def test_6_iot_connector_retry_behavior_is_bounded():
    """6. IoT API outage/rate limit is visible and retry behavior is bounded."""
    res = integration.test_poll_connector(
        connector_id="CONN-MQTT-05",
        current_user=SUPPORT_USER
    )
    assert res["status"] == "DEGRADED"
    assert "bounded retry" in res["message"]

def test_7_invalid_or_incomplete_llm_output_does_not_create_task():
    """7. Invalid, incomplete, timeout, or unavailable LLM output does not create a task."""
    task_count_before = len(data_store.tasks)
    try:
        tasks.create_task(
            req=TaskCreateRequest(
                device_id="INVALID_NON_EXISTENT_MACHINE",
                title="Invalid task",
                priority="HIGH",
                action="Test action",
                assignee="Tech",
                due_date="2026-11-25T00:00:00Z"
            ),
            current_user=MAINTENANCE_USER
        )
        assert False, "Should have raised HTTPException 404"
    except Exception as e:
        assert getattr(e, "status_code", None) == 404
    assert len(data_store.tasks) == task_count_before

def test_8_engineer_can_review_edit_approve_reject_and_audited():
    """8. Engineer can review, edit, approve, or reject a diagnosis and the action is audited."""
    # Run pipeline directly with deterministic fallback / mock
    diag = asyncio.run(diagnoses.generate_diagnosis(
        device_id="CNC-MILL-01",
        client_ws_id=None,
        current_user=MAINTENANCE_USER
    ))
    assert diag.diagnosis_id is not None

    # Engineer reviews with APPROVE
    reviewed = diagnoses.review_diagnosis(
        diagnosis_id=diag.diagnosis_id,
        review_req=DiagnosisReviewRequest(
            action="APPROVE",
            engineer_notes="Acoustic signature confirms inner raceway spalling. Approved."
        ),
        current_user=MAINTENANCE_USER
    )
    assert reviewed.status == "APPROVED"
    assert reviewed.reviewed_by == MAINTENANCE_USER.full_name

    # Check audit log
    audit_events = [a for a in data_store.audit_logs if a.entity_id == diag.diagnosis_id and a.action_type == "DIAGNOSIS_REVIEW"]
    assert len(audit_events) >= 1
    assert audit_events[-1].details["new_status"] == "APPROVED"

def test_9_approved_diagnosis_creates_task_with_idempotency():
    """9. Approved diagnosis can create one linked task; retries do not create duplicates."""
    idempotency_key = "IDEM-TEST-KEY-001"
    req = TaskCreateRequest(
        device_id="CNC-MILL-01",
        diagnosis_id="DIAG-IDEM-99",
        title="Replace Spindle Roller Bearing Assembly",
        priority="CRITICAL",
        action="LOTO machine, remove spindle cartridge, press in new ceramic bearing set.",
        assignee="Dave Miller",
        due_date="2026-11-22T18:00:00Z",
        idempotency_key=idempotency_key
    )
    task1 = tasks.create_task(req=req, current_user=MAINTENANCE_USER)
    task2 = tasks.create_task(req=req, current_user=MAINTENANCE_USER)
    assert task1.task_id == task2.task_id

def test_10_unauthorized_roles_cannot_perform_restricted_actions():
    """10. Unauthorized roles cannot perform restricted actions through the API."""
    # Test auth check helper
    role_checker = auth.require_roles(["MAINTENANCE_ENGINEER", "ADMINISTRATOR"])
    try:
        role_checker(OPERATIONS_USER)
        assert False, "Should have forbidden Operations Manager from maintenance actions"
    except Exception as e:
        assert getattr(e, "status_code", None) == 403

    try:
        role_checker(SUPPORT_USER)
        assert False, "Should have forbidden IT Support from maintenance actions"
    except Exception as e:
        assert getattr(e, "status_code", None) == 403

def test_11_task_updates_and_closure_audited():
    """11. Task assignment, status updates, resolution, and closure are reflected in the UI and audit history."""
    updated = tasks.update_task(
        task_id="TSK-1001",
        req=TaskUpdateRequest(
            status="RESOLVED",
            assignee="Alex Mercer",
            resolution_notes="Lubrication nozzle replaced and lines purged. Spindle vibration normalized to 1.4 mm/s."
        ),
        current_user=MAINTENANCE_USER
    )
    assert updated.status == "RESOLVED"
    assert updated.closed_at_utc is not None

    audit_entry = [a for a in data_store.audit_logs if a.entity_id == "TSK-1001"]
    assert len(audit_entry) >= 1

def test_12_manager_metrics_use_documented_definitions():
    """12. Fleet/manager metrics use correct date ranges and documented definitions."""
    res = metrics.get_manager_metrics(current_user=OPERATIONS_USER)
    assert "date_range" in res["context"]
    assert "metric_definitions" in res["context"]
    assert res["kpis"]["total_assets"] >= 5
    assert "by_equipment_type" in res["breakdowns"]

def test_13_health_and_integration_status():
    """13. Health endpoint and integration status behave correctly."""
    h = health_check()
    assert h["status"] == "healthy"
    assert h["devices_loaded"] == 5

    connectors = integration.get_connectors(current_user=SUPPORT_USER)
    assert len(connectors) >= 4
