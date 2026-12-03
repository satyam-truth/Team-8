import logging
from typing import List, Dict, Tuple, Optional
from datetime import datetime, timezone
from models.schemas import Device, SensorReading, Alert, AnomalyEvidence

logger = logging.getLogger("anomaly_detector")

class AnomalyDetector:
    def __init__(self):
        pass

    def detect_anomalies_for_device(self, device: Device, readings: List[SensorReading]) -> Tuple[str, List[AnomalyEvidence]]:
        """
        Runs deterministic explainable rule-based anomaly detection over the time-series.
        Returns highest severity ("NORMAL", "WARNING", "CRITICAL") and list of AnomalyEvidence objects.
        """
        if not readings:
            return "NORMAL", []

        evidences: List[AnomalyEvidence] = []
        highest_severity = "NORMAL"

        def upgrade_severity(current: str, new_sev: str) -> str:
            if new_sev == "CRITICAL" or current == "CRITICAL":
                return "CRITICAL"
            if new_sev == "WARNING" or current == "WARNING":
                return "WARNING"
            return "NORMAL"

        thresholds = device.thresholds

        # 1. Inspect recent readings (last 10 readings window)
        recent_window = readings[-10:] if len(readings) >= 10 else readings
        time_window_str = f"{recent_window[0].timestamp_utc} to {recent_window[-1].timestamp_utc}"
        latest = readings[-1]

        # 2. Check Data Quality flags first
        if latest.quality_flag in ["MALFORMED_SENSOR_GLITCH", "OUT_OF_RANGE"]:
            evidences.append(AnomalyEvidence(
                sensor="Sensor Telemetry Quality",
                observed_value=999.99,
                threshold_value=100.0,
                rule_applied="SENSOR_INTEGRITY_CHECK",
                time_window=latest.timestamp_utc,
                severity="WARNING"
            ))
            highest_severity = upgrade_severity(highest_severity, "WARNING")

        if latest.quality_flag == "STALE_SOURCE_LAG":
            evidences.append(AnomalyEvidence(
                sensor="Connector Heartbeat",
                observed_value=1.0,
                threshold_value=0.0,
                rule_applied="STALE_DATA_HEARTBEAT_TIMEOUT",
                time_window=latest.timestamp_utc,
                severity="WARNING"
            ))
            highest_severity = upgrade_severity(highest_severity, "WARNING")

        # 3. Check Temperature Thresholds
        temp_th = thresholds.get("temperature")
        if temp_th and latest.temperature_c is not None:
            val = latest.temperature_c
            if temp_th.critical_upper is not None and val >= temp_th.critical_upper:
                evidences.append(AnomalyEvidence(
                    sensor="Temperature",
                    observed_value=val,
                    threshold_value=temp_th.critical_upper,
                    rule_applied=f"UPPER_CRITICAL_THRESHOLD_EXCEEDED (>= {temp_th.critical_upper} {temp_th.unit})",
                    time_window=latest.timestamp_utc,
                    severity="CRITICAL"
                ))
                highest_severity = upgrade_severity(highest_severity, "CRITICAL")
            elif temp_th.warning_upper is not None and val >= temp_th.warning_upper:
                evidences.append(AnomalyEvidence(
                    sensor="Temperature",
                    observed_value=val,
                    threshold_value=temp_th.warning_upper,
                    rule_applied=f"UPPER_WARNING_THRESHOLD_EXCEEDED (>= {temp_th.warning_upper} {temp_th.unit})",
                    time_window=latest.timestamp_utc,
                    severity="WARNING"
                ))
                highest_severity = upgrade_severity(highest_severity, "WARNING")
            elif temp_th.critical_lower is not None and val <= temp_th.critical_lower:
                evidences.append(AnomalyEvidence(
                    sensor="Temperature",
                    observed_value=val,
                    threshold_value=temp_th.critical_lower,
                    rule_applied=f"LOWER_CRITICAL_THRESHOLD_EXCEEDED (<= {temp_th.critical_lower} {temp_th.unit})",
                    time_window=latest.timestamp_utc,
                    severity="CRITICAL"
                ))
                highest_severity = upgrade_severity(highest_severity, "CRITICAL")
            elif temp_th.warning_lower is not None and val <= temp_th.warning_lower:
                evidences.append(AnomalyEvidence(
                    sensor="Temperature",
                    observed_value=val,
                    threshold_value=temp_th.warning_lower,
                    rule_applied=f"LOWER_WARNING_THRESHOLD_EXCEEDED (<= {temp_th.warning_lower} {temp_th.unit})",
                    time_window=latest.timestamp_utc,
                    severity="WARNING"
                ))
                highest_severity = upgrade_severity(highest_severity, "WARNING")

        # 4. Check Vibration Thresholds & Gradual Drift
        vib_th = thresholds.get("vibration")
        if vib_th and latest.vibration_mm_s is not None and latest.quality_flag != "MALFORMED_SENSOR_GLITCH":
            val = latest.vibration_mm_s
            if vib_th.critical_upper is not None and val >= vib_th.critical_upper:
                evidences.append(AnomalyEvidence(
                    sensor="Vibration",
                    observed_value=val,
                    threshold_value=vib_th.critical_upper,
                    rule_applied=f"UPPER_CRITICAL_THRESHOLD_EXCEEDED (>= {vib_th.critical_upper} {vib_th.unit})",
                    time_window=latest.timestamp_utc,
                    severity="CRITICAL"
                ))
                highest_severity = upgrade_severity(highest_severity, "CRITICAL")
            elif vib_th.warning_upper is not None and val >= vib_th.warning_upper:
                evidences.append(AnomalyEvidence(
                    sensor="Vibration",
                    observed_value=val,
                    threshold_value=vib_th.warning_upper,
                    rule_applied=f"UPPER_WARNING_THRESHOLD_EXCEEDED (>= {vib_th.warning_upper} {vib_th.unit})",
                    time_window=latest.timestamp_utc,
                    severity="WARNING"
                ))
                highest_severity = upgrade_severity(highest_severity, "WARNING")

            # Check Gradual Vibration Drift (Slope over last 20 readings)
            if len(readings) >= 20:
                past_vib = [r.vibration_mm_s for r in readings[-20:] if r.vibration_mm_s is not None and r.vibration_mm_s < 100]
                if len(past_vib) >= 15:
                    delta = past_vib[-1] - past_vib[0]
                    if delta > 1.8: # Persistent upward trend > 1.8 mm/s over 20 readings (~100 mins)
                        evidences.append(AnomalyEvidence(
                            sensor="Vibration Trend",
                            observed_value=round(delta, 2),
                            threshold_value=1.8,
                            rule_applied=f"GRADUAL_VIBRATION_DRIFT_DETECTED (Drift +{round(delta, 2)} {vib_th.unit} over 20 cycles)",
                            time_window=time_window_str,
                            severity="WARNING"
                        ))
                        highest_severity = upgrade_severity(highest_severity, "WARNING")

        # 5. Check Pressure Thresholds
        press_th = thresholds.get("pressure")
        if press_th and latest.pressure_kpa is not None:
            val = latest.pressure_kpa
            if press_th.critical_lower is not None and val <= press_th.critical_lower:
                evidences.append(AnomalyEvidence(
                    sensor="Pressure",
                    observed_value=val,
                    threshold_value=press_th.critical_lower,
                    rule_applied=f"LOWER_CRITICAL_THRESHOLD_EXCEEDED (<= {press_th.critical_lower} {press_th.unit})",
                    time_window=latest.timestamp_utc,
                    severity="CRITICAL"
                ))
                highest_severity = upgrade_severity(highest_severity, "CRITICAL")
            elif press_th.warning_lower is not None and val <= press_th.warning_lower:
                evidences.append(AnomalyEvidence(
                    sensor="Pressure",
                    observed_value=val,
                    threshold_value=press_th.warning_lower,
                    rule_applied=f"LOWER_WARNING_THRESHOLD_EXCEEDED (<= {press_th.warning_lower} {press_th.unit})",
                    time_window=latest.timestamp_utc,
                    severity="WARNING"
                ))
                highest_severity = upgrade_severity(highest_severity, "WARNING")
            elif press_th.critical_upper is not None and val >= press_th.critical_upper:
                evidences.append(AnomalyEvidence(
                    sensor="Pressure",
                    observed_value=val,
                    threshold_value=press_th.critical_upper,
                    rule_applied=f"UPPER_CRITICAL_THRESHOLD_EXCEEDED (>= {press_th.critical_upper} {press_th.unit})",
                    time_window=latest.timestamp_utc,
                    severity="CRITICAL"
                ))
                highest_severity = upgrade_severity(highest_severity, "CRITICAL")
            elif press_th.warning_upper is not None and val >= press_th.warning_upper:
                evidences.append(AnomalyEvidence(
                    sensor="Pressure",
                    observed_value=val,
                    threshold_value=press_th.warning_upper,
                    rule_applied=f"UPPER_WARNING_THRESHOLD_EXCEEDED (>= {press_th.warning_upper} {press_th.unit})",
                    time_window=latest.timestamp_utc,
                    severity="WARNING"
                ))
                highest_severity = upgrade_severity(highest_severity, "WARNING")

        # 6. Check Current & Rotational Speed
        curr_th = thresholds.get("current")
        if curr_th and latest.current_a is not None:
            val = latest.current_a
            if curr_th.critical_upper is not None and val >= curr_th.critical_upper:
                evidences.append(AnomalyEvidence(
                    sensor="Current",
                    observed_value=val,
                    threshold_value=curr_th.critical_upper,
                    rule_applied=f"UPPER_CRITICAL_THRESHOLD_EXCEEDED (>= {curr_th.critical_upper} {curr_th.unit})",
                    time_window=latest.timestamp_utc,
                    severity="CRITICAL"
                ))
                highest_severity = upgrade_severity(highest_severity, "CRITICAL")
            elif curr_th.warning_upper is not None and val >= curr_th.warning_upper:
                evidences.append(AnomalyEvidence(
                    sensor="Current",
                    observed_value=val,
                    threshold_value=curr_th.warning_upper,
                    rule_applied=f"UPPER_WARNING_THRESHOLD_EXCEEDED (>= {curr_th.warning_upper} {curr_th.unit})",
                    time_window=latest.timestamp_utc,
                    severity="WARNING"
                ))
                highest_severity = upgrade_severity(highest_severity, "WARNING")

        speed_th = thresholds.get("rotational_speed")
        if speed_th and latest.rotational_speed_rpm is not None:
            val = latest.rotational_speed_rpm
            if speed_th.critical_lower is not None and val <= speed_th.critical_lower:
                evidences.append(AnomalyEvidence(
                    sensor="Rotational Speed",
                    observed_value=val,
                    threshold_value=speed_th.critical_lower,
                    rule_applied=f"LOWER_CRITICAL_THRESHOLD_EXCEEDED (<= {speed_th.critical_lower} {speed_th.unit})",
                    time_window=latest.timestamp_utc,
                    severity="CRITICAL"
                ))
                highest_severity = upgrade_severity(highest_severity, "CRITICAL")
            elif speed_th.warning_lower is not None and val <= speed_th.warning_lower:
                evidences.append(AnomalyEvidence(
                    sensor="Rotational Speed",
                    observed_value=val,
                    threshold_value=speed_th.warning_lower,
                    rule_applied=f"LOWER_WARNING_THRESHOLD_EXCEEDED (<= {speed_th.warning_lower} {speed_th.unit})",
                    time_window=latest.timestamp_utc,
                    severity="WARNING"
                ))
                highest_severity = upgrade_severity(highest_severity, "WARNING")

        return highest_severity, evidences

anomaly_detector = AnomalyDetector()
