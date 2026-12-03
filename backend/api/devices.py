import logging
from typing import Optional, List, Dict, Any
from fastapi import APIRouter, HTTPException, Query, Depends
from models.schemas import Device, SensorReading, UserProfile
from services.data_store import data_store
from services.anomaly_detector import anomaly_detector
from api.auth import get_current_user

router = APIRouter(prefix="/api/v1/devices", tags=["Devices & Fleet"])
logger = logging.getLogger("api_devices")

@router.get("", response_model=Dict[str, Any])
def list_devices(
    search: Optional[str] = Query(None, description="Search by ID, name, or manufacturer"),
    site: Optional[str] = Query(None, description="Filter by site"),
    line: Optional[str] = Query(None, description="Filter by line"),
    equipment_type: Optional[str] = Query(None, description="Filter by equipment type"),
    status: Optional[str] = Query(None, description="Filter by operating state"),
    alert_severity: Optional[str] = Query(None, description="Filter by alert severity"),
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
    current_user: UserProfile = Depends(get_current_user)
):
    """
    Fleet overview listing with search, multi-attribute filtering, and pagination.
    Dynamically recalculates active alert status based on latest sensor telemetry.
    """
    devices_list = list(data_store.devices.values())

    # Dynamically evaluate latest alerts
    for dev in devices_list:
        dev_readings = data_store.readings.get(dev.device_id, [])
        sev, _ = anomaly_detector.detect_anomalies_for_device(dev, dev_readings)
        dev.active_alert_severity = sev

    # Filter logic
    filtered = devices_list
    if search:
        s_term = search.strip().lower()
        filtered = [
            d for d in filtered
            if s_term in d.device_id.lower()
            or s_term in d.name.lower()
            or s_term in d.manufacturer.lower()
            or s_term in d.model.lower()
        ]

    if site:
        filtered = [d for d in filtered if d.site.lower() == site.lower()]
    if line:
        filtered = [d for d in filtered if d.line.lower() == line.lower()]
    if equipment_type:
        filtered = [d for d in filtered if d.equipment_type.lower() == equipment_type.lower()]
    if status:
        filtered = [d for d in filtered if d.operating_state.lower() == status.lower()]
    if alert_severity:
        filtered = [d for d in filtered if d.active_alert_severity.lower() == alert_severity.lower()]

    total_count = len(filtered)
    start_idx = (page - 1) * page_size
    end_idx = start_idx + page_size
    paged_devices = filtered[start_idx:end_idx]

    # Summary metrics for Fleet cards
    total_devices = len(devices_list)
    online_devices = sum(1 for d in devices_list if d.operating_state in ["RUNNING", "STANDBY"])
    active_alerts = sum(1 for d in devices_list if d.active_alert_severity in ["WARNING", "CRITICAL"])
    critical_alerts = sum(1 for d in devices_list if d.active_alert_severity == "CRITICAL")
    open_tasks = sum(1 for t in data_store.tasks.values() if t.status in ["OPEN", "IN_PROGRESS"])

    return {
        "summary": {
            "total_devices": total_devices,
            "online_devices": online_devices,
            "active_alerts": active_alerts,
            "critical_alerts": critical_alerts,
            "open_tasks": open_tasks
        },
        "meta": {
            "total_count": total_count,
            "page": page,
            "page_size": page_size,
            "total_pages": (total_count + page_size - 1) // page_size if page_size > 0 else 1
        },
        "devices": paged_devices
    }

@router.get("/{device_id}", response_model=Dict[str, Any])
def get_device_detail(device_id: str, current_user: UserProfile = Depends(get_current_user)):
    """
    Device detail metadata, latest readings, active alert status, source connector health,
    and associated incident / task summaries.
    """
    dev = data_store.devices.get(device_id)
    if not dev:
        raise HTTPException(status_code=404, detail=f"Device {device_id} not found in inventory")

    readings = data_store.readings.get(device_id, [])
    sev, evidences = anomaly_detector.detect_anomalies_for_device(dev, readings)
    dev.active_alert_severity = sev

    # Connector health
    connector = None
    for c in data_store.connectors.values():
        if device_id in c.devices_bound:
            connector = c
            break

    # Linked tasks & incidents
    linked_tasks = [t for t in data_store.tasks.values() if t.device_id == device_id]
    linked_incidents = [inc for inc in data_store.incidents.values() if inc.device_id == device_id]
    linked_diagnoses = [diag for diag in data_store.diagnoses.values() if diag.device_id == device_id]

    return {
        "device": dev,
        "current_alert_severity": sev,
        "active_evidences": evidences,
        "connector_health": connector,
        "recent_incidents": linked_incidents,
        "tasks": linked_tasks,
        "recent_diagnoses": linked_diagnoses
    }

@router.get("/{device_id}/readings", response_model=Dict[str, Any])
def get_device_readings(
    device_id: str,
    from_utc: Optional[str] = Query(None, alias="from", description="ISO UTC start timestamp"),
    to_utc: Optional[str] = Query(None, alias="to", description="ISO UTC end timestamp"),
    interval: Optional[int] = Query(None, description="Sub-sampling interval in minutes"),
    limit: int = Query(100, ge=1, le=500),
    current_user: UserProfile = Depends(get_current_user)
):
    """
    Returns time-series sensor readings for device with UTC range filtering,
    threshold envelopes, and data quality annotations.
    """
    if device_id not in data_store.devices:
        raise HTTPException(status_code=404, detail=f"Device {device_id} not found")

    dev = data_store.devices[device_id]
    readings = data_store.readings.get(device_id, [])

    filtered = readings
    if from_utc:
        filtered = [r for r in filtered if r.timestamp_utc >= from_utc]
    if to_utc:
        filtered = [r for r in filtered if r.timestamp_utc <= to_utc]

    # Sub-sampling if interval requested
    if interval and interval > 5:
        step = max(1, interval // 5)
        filtered = filtered[::step]

    # Limit
    limited = filtered[-limit:]

    return {
        "device_id": device_id,
        "device_name": dev.name,
        "total_records": len(limited),
        "thresholds": dev.thresholds,
        "readings": limited
    }
