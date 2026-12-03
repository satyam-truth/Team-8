import os
import csv
import logging
from typing import Dict, List, Optional
from models.schemas import (
    Device, SensorReading, SensorThreshold, Alert,
    DiagnosisResult, MaintenanceTask, FaultIncident,
    ConnectorStatus, AuditEvent
)

logger = logging.getLogger("data_store")

class DataStore:
    def __init__(self, data_dir: str = "../data"):
        self.data_dir = data_dir
        self.devices: Dict[str, Device] = {}
        self.readings: Dict[str, List[SensorReading]] = {} # device_id -> readings list
        self.alerts: Dict[str, Alert] = {}
        self.diagnoses: Dict[str, DiagnosisResult] = {}
        self.tasks: Dict[str, MaintenanceTask] = {}
        self.incidents: Dict[str, FaultIncident] = {}
        self.connectors: Dict[str, ConnectorStatus] = {}
        self.audit_logs: List[AuditEvent] = []
        self.idempotency_records: Dict[str, str] = {} # idempotency_key -> task_id

    def load_seed_data(self):
        # Resolve path
        base_dir = os.path.abspath(self.data_dir)
        devices_csv = os.path.join(base_dir, "devices.csv")
        readings_csv = os.path.join(base_dir, "sensor_readings.csv")
        incidents_csv = os.path.join(base_dir, "fault_incidents.csv")
        tasks_csv = os.path.join(base_dir, "maintenance_tasks.csv")

        # 1. Load Devices
        if os.path.exists(devices_csv):
            with open(devices_csv, mode="r", encoding="utf-8") as f:
                reader = csv.DictReader(f)
                for row in reader:
                    dev_id = row["device_id"]
                    thresholds = {
                        "temperature": SensorThreshold(
                            sensor="Temperature",
                            unit=row.get("temp_unit", "°C"),
                            normal_lower=float(row["temp_normal_lower"]) if row.get("temp_normal_lower") else None,
                            normal_upper=float(row["temp_normal_upper"]) if row.get("temp_normal_upper") else None,
                            warning_lower=float(row["temp_warn_lower"]) if row.get("temp_warn_lower") else None,
                            warning_upper=float(row["temp_warn_upper"]) if row.get("temp_warn_upper") else None,
                            critical_lower=float(row["temp_crit_lower"]) if row.get("temp_crit_lower") else None,
                            critical_upper=float(row["temp_crit_upper"]) if row.get("temp_crit_upper") else None,
                        ),
                        "vibration": SensorThreshold(
                            sensor="Vibration",
                            unit=row.get("vib_unit", "mm/s RMS"),
                            normal_lower=0.0,
                            normal_upper=float(row["vib_warn_upper"]) if row.get("vib_warn_upper") else None,
                            warning_upper=float(row["vib_warn_upper"]) if row.get("vib_warn_upper") else None,
                            critical_upper=float(row["vib_crit_upper"]) if row.get("vib_crit_upper") else None,
                        ),
                        "pressure": SensorThreshold(
                            sensor="Pressure",
                            unit=row.get("press_unit", "kPa"),
                            normal_lower=float(row["press_normal_lower"]) if row.get("press_normal_lower") else None,
                            normal_upper=float(row["press_normal_upper"]) if row.get("press_normal_upper") else None,
                            warning_lower=float(row["press_warn_lower"]) if row.get("press_warn_lower") else None,
                            warning_upper=float(row["press_warn_upper"]) if row.get("press_warn_upper") else None,
                            critical_lower=float(row["press_crit_lower"]) if row.get("press_crit_lower") else None,
                            critical_upper=float(row["press_crit_upper"]) if row.get("press_crit_upper") else None,
                        ),
                        "current": SensorThreshold(
                            sensor="Current",
                            unit=row.get("curr_unit", "A"),
                            normal_lower=float(row["curr_normal_lower"]) if row.get("curr_normal_lower") else None,
                            normal_upper=float(row["curr_normal_upper"]) if row.get("curr_normal_upper") else None,
                            warning_lower=float(row["curr_warn_lower"]) if row.get("curr_warn_lower") else None,
                            warning_upper=float(row["curr_warn_upper"]) if row.get("curr_warn_upper") else None,
                            critical_lower=float(row["curr_crit_lower"]) if row.get("curr_crit_lower") else None,
                            critical_upper=float(row["curr_crit_upper"]) if row.get("curr_crit_upper") else None,
                        ),
                        "rotational_speed": SensorThreshold(
                            sensor="Rotational Speed",
                            unit=row.get("speed_unit", "RPM"),
                            normal_lower=float(row["speed_normal_lower"]) if row.get("speed_normal_lower") else None,
                            normal_upper=float(row["speed_normal_upper"]) if row.get("speed_normal_upper") else None,
                            warning_lower=float(row["speed_warn_lower"]) if row.get("speed_warn_lower") else None,
                            warning_upper=float(row["speed_warn_upper"]) if row.get("speed_warn_upper") else None,
                            critical_lower=float(row["speed_crit_lower"]) if row.get("speed_crit_lower") else None,
                            critical_upper=float(row["speed_crit_upper"]) if row.get("speed_crit_upper") else None,
                        )
                    }
                    self.devices[dev_id] = Device(
                        device_id=dev_id,
                        name=row["name"],
                        site=row["site"],
                        line=row["line"],
                        equipment_type=row["equipment_type"],
                        manufacturer=row["manufacturer"],
                        model=row["model"],
                        criticality=row["criticality"],
                        install_date=row["install_date"],
                        operating_state=row["operating_state"],
                        data_source=row["data_source"],
                        thresholds=thresholds,
                        latest_readings={},
                        latest_timestamp_utc=None,
                        active_alert_severity="NORMAL"
                    )

        # 2. Load Sensor Readings
        if os.path.exists(readings_csv):
            with open(readings_csv, mode="r", encoding="utf-8") as f:
                reader = csv.DictReader(f)
                for row in reader:
                    dev_id = row["device_id"]
                    if dev_id not in self.readings:
                        self.readings[dev_id] = []
                    
                    def safe_float(val):
                        try:
                            return float(val) if val not in (None, "") else None
                        except ValueError:
                            return None

                    reading = SensorReading(
                        device_id=dev_id,
                        timestamp_utc=row["timestamp_utc"],
                        temperature_c=safe_float(row["temperature_c"]),
                        vibration_mm_s=safe_float(row["vibration_mm_s"]),
                        pressure_kpa=safe_float(row["pressure_kpa"]),
                        current_a=safe_float(row["current_a"]),
                        rotational_speed_rpm=safe_float(row["rotational_speed_rpm"]),
                        operating_state=row["operating_state"],
                        source_id=row["source_id"],
                        quality_flag=row.get("quality_flag", "GOOD")
                    )
                    self.readings[dev_id].append(reading)

            # Update latest reading on devices
            for dev_id, r_list in self.readings.items():
                if r_list and dev_id in self.devices:
                    last_r = r_list[-1]
                    self.devices[dev_id].latest_timestamp_utc = last_r.timestamp_utc
                    self.devices[dev_id].latest_readings = {
                        "temperature": last_r.temperature_c,
                        "vibration": last_r.vibration_mm_s,
                        "pressure": last_r.pressure_kpa,
                        "current": last_r.current_a,
                        "rotational_speed": last_r.rotational_speed_rpm,
                        "quality_flag": last_r.quality_flag
                    }

        # 3. Load Fault Incidents
        if os.path.exists(incidents_csv):
            with open(incidents_csv, mode="r", encoding="utf-8") as f:
                reader = csv.DictReader(f)
                for row in reader:
                    inc_id = row["incident_id"]
                    self.incidents[inc_id] = FaultIncident(
                        incident_id=inc_id,
                        device_id=row["device_id"],
                        start_timestamp_utc=row["start_timestamp_utc"],
                        end_timestamp_utc=row["end_timestamp_utc"],
                        fault_code=row["fault_code"],
                        symptoms=row["symptoms"],
                        root_cause=row["root_cause"],
                        resolution=row["resolution"],
                        downtime_minutes=int(row["downtime_minutes"])
                    )

        # 4. Load Tasks
        if os.path.exists(tasks_csv):
            with open(tasks_csv, mode="r", encoding="utf-8") as f:
                reader = csv.DictReader(f)
                for row in reader:
                    tsk_id = row["task_id"]
                    self.tasks[tsk_id] = MaintenanceTask(
                        task_id=tsk_id,
                        diagnosis_id=row.get("diagnosis_id") or None,
                        device_id=row["device_id"],
                        title=row["title"],
                        priority=row["priority"],
                        action=row["action"],
                        status=row["status"],
                        assignee=row["assignee"],
                        due_date=row["due_date"],
                        created_at_utc=row["created_at_utc"],
                        closed_at_utc=row.get("closed_at_utc") or None
                    )

        # 5. Initialize Connectors
        self.connectors = {
            "CONN-OPCUA-01": ConnectorStatus(
                connector_id="CONN-OPCUA-01",
                protocol="OPC-UA",
                name="Detroit Plant Core Industrial OPC-UA Server",
                target_endpoint="opc.tcp://10.240.12.10:4840/UA/DetroitPlant",
                status="ONLINE",
                last_poll_utc="2026-11-20T08:15:00Z",
                last_success_utc="2026-11-20T08:15:00Z",
                last_error=None,
                retry_count=0,
                poll_interval_seconds=15,
                devices_bound=["CNC-MILL-01", "COOLANT-PUMP-04"]
            ),
            "CONN-MODBUS-02": ConnectorStatus(
                connector_id="CONN-MODBUS-02",
                protocol="Modbus TCP",
                name="Detroit Stamping Line 2 Modbus TCP Bridge",
                target_endpoint="tcp://10.240.14.50:502",
                status="ONLINE",
                last_poll_utc="2026-11-20T08:14:45Z",
                last_success_utc="2026-11-20T08:14:45Z",
                last_error=None,
                retry_count=0,
                poll_interval_seconds=30,
                devices_bound=["HYDRAULIC-PRESS-02"]
            ),
            "CONN-MQTT-03": ConnectorStatus(
                connector_id="CONN-MQTT-03",
                protocol="MQTT",
                name="Munich Utility Edge Broker (EMQX)",
                target_endpoint="tls://edge-mqtt.munich.internal:8883/plant/sensors/#",
                status="ONLINE",
                last_poll_utc="2026-11-20T08:15:00Z",
                last_success_utc="2026-11-20T08:15:00Z",
                last_error=None,
                retry_count=0,
                poll_interval_seconds=10,
                devices_bound=["AIR-COMPRESSOR-03"]
            ),
            "CONN-MQTT-05": ConnectorStatus(
                connector_id="CONN-MQTT-05",
                protocol="MQTT",
                name="Munich Assembly Line 3 Edge Broker",
                target_endpoint="tls://edge-conveyor.munich.internal:8883/assembly/#",
                status="DEGRADED",
                last_poll_utc="2026-11-20T08:15:00Z",
                last_success_utc="2026-11-20T07:45:00Z",
                last_error="MQTT QoS-1 Keepalive timeout from broker; 3 dropped packets detected",
                retry_count=3,
                poll_interval_seconds=10,
                devices_bound=["CONVEYOR-MOTOR-05"]
            )
        }

        logger.info(f"Loaded {len(self.devices)} devices, {sum(len(r) for r in self.readings.values())} readings, {len(self.incidents)} incidents, and {len(self.tasks)} tasks into memory.")

data_store = DataStore()
