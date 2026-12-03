import uuid
from typing import Optional, List, Dict, Any
from fastapi import APIRouter, Query, Depends
from models.schemas import Alert, UserProfile
from services.data_store import data_store
from services.anomaly_detector import anomaly_detector
from api.auth import get_current_user

router = APIRouter(prefix="/api/v1/alerts", tags=["Alerts & Anomalies"])

@router.get("", response_model=Dict[str, Any])
def list_alerts(
    status: Optional[str] = Query(None, description="ACTIVE, ACKNOWLEDGED, RESOLVED"),
    severity: Optional[str] = Query(None, description="WARNING, CRITICAL"),
    current_user: UserProfile = Depends(get_current_user)
):
    """
    Evaluates current fleet sensor telemetry and returns active alerts with complete evidence chains.
    """
    alerts_list: List[Alert] = []

    for dev_id, dev in data_store.devices.items():
        readings = data_store.readings.get(dev_id, [])
        sev, evidences = anomaly_detector.detect_anomalies_for_device(dev, readings)
        if sev in ["WARNING", "CRITICAL"]:
            # Check if alert already stored or create on the fly
            existing_alert = next((a for a in data_store.alerts.values() if a.device_id == dev_id and a.status == "ACTIVE"), None)
            if existing_alert:
                existing_alert.severity = sev
                existing_alert.evidences = evidences
                alerts_list.append(existing_alert)
            else:
                alert_id = f"ALT-{uuid.uuid4().hex[:6].upper()}"
                last_ts = readings[-1].timestamp_utc if readings else "2026-11-20T08:15:00Z"
                new_alert = Alert(
                    alert_id=alert_id,
                    device_id=dev_id,
                    device_name=dev.name,
                    severity=sev,
                    status="ACTIVE",
                    timestamp_utc=last_ts,
                    summary=f"{sev} anomaly detected on {dev.name}: {len(evidences)} sensor thresholds breached.",
                    evidences=evidences
                )
                data_store.alerts[alert_id] = new_alert
                alerts_list.append(new_alert)

    # Filter
    filtered = alerts_list
    if status:
        filtered = [a for a in filtered if a.status.lower() == status.lower()]
    if severity:
        filtered = [a for a in filtered if a.severity.lower() == severity.lower()]

    return {
        "count": len(filtered),
        "alerts": filtered
    }
