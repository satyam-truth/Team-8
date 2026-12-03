import csv
import math
import random
from datetime import datetime, timedelta, timezone

def generate_datasets(output_dir="data"):
    # Reference base time: 2026-11-20T00:00:00Z
    base_time = datetime(2026, 11, 20, 0, 0, 0, tzinfo=timezone.utc)

    # 1. DEVICES
    devices = [
        {
            "device_id": "CNC-MILL-01",
            "name": "5-Axis High Speed Milling Center #1",
            "site": "Detroit Plant Alpha",
            "line": "Machining Line 1",
            "equipment_type": "CNC Mill",
            "manufacturer": "DMG MORI",
            "model": "DMU 50 3rd Gen",
            "criticality": "CRITICAL",
            "install_date": "2021-03-15",
            "operating_state": "RUNNING",
            "data_source": "OPC-UA Server 01",
            "temp_unit": "°C",
            "vib_unit": "mm/s RMS",
            "press_unit": "kPa",
            "curr_unit": "A",
            "speed_unit": "RPM",
            "temp_normal_lower": 20.0, "temp_normal_upper": 70.0,
            "temp_warn_lower": 15.0, "temp_warn_upper": 70.0,
            "temp_crit_lower": 10.0, "temp_crit_upper": 85.0,
            "vib_warn_upper": 4.5, "vib_crit_upper": 7.1,
            "press_normal_lower": 300.0, "press_normal_upper": 600.0,
            "press_warn_lower": 270.0, "press_warn_upper": 630.0,
            "press_crit_lower": 240.0, "press_crit_upper": 700.0,
            "curr_normal_lower": 2.0, "curr_normal_upper": 15.0,
            "curr_warn_lower": 1.5, "curr_warn_upper": 15.0,
            "curr_crit_lower": 1.0, "curr_crit_upper": 18.0,
            "speed_normal_lower": 500.0, "speed_normal_upper": 12000.0,
            "speed_warn_lower": 450.0, "speed_warn_upper": 12500.0,
            "speed_crit_lower": 400.0, "speed_crit_upper": 13000.0,
        },
        {
            "device_id": "HYDRAULIC-PRESS-02",
            "name": "Heavy Stamping Hydraulic Press #2",
            "site": "Detroit Plant Alpha",
            "line": "Stamping Line 2",
            "equipment_type": "Hydraulic Press",
            "manufacturer": "Schuler",
            "model": "HCP-1200",
            "criticality": "HIGH",
            "install_date": "2019-07-22",
            "operating_state": "RUNNING",
            "data_source": "Modbus Gateway 02",
            "temp_unit": "°C",
            "vib_unit": "mm/s RMS",
            "press_unit": "kPa",
            "curr_unit": "A",
            "speed_unit": "RPM",
            "temp_normal_lower": 20.0, "temp_normal_upper": 65.0,
            "temp_warn_lower": 15.0, "temp_warn_upper": 65.0,
            "temp_crit_lower": 10.0, "temp_crit_upper": 80.0,
            "vib_warn_upper": 5.0, "vib_crit_upper": 8.0,
            "press_normal_lower": 5000.0, "press_normal_upper": 25000.0,
            "press_warn_lower": 4500.0, "press_warn_upper": 26000.0,
            "press_crit_lower": 4000.0, "press_crit_upper": 28000.0,
            "curr_normal_lower": 5.0, "curr_normal_upper": 30.0,
            "curr_warn_lower": 4.0, "curr_warn_upper": 30.0,
            "curr_crit_lower": 3.0, "curr_crit_upper": 36.0,
            "speed_normal_lower": 0.0, "speed_normal_upper": 1800.0,
            "speed_warn_lower": 0.0, "speed_warn_upper": 1900.0,
            "speed_crit_lower": 0.0, "speed_crit_upper": 2100.0,
        },
        {
            "device_id": "AIR-COMPRESSOR-03",
            "name": "Rotary Screw Utility Air Compressor #3",
            "site": "Munich Facility Bravo",
            "line": "Utility Services",
            "equipment_type": "Air Compressor",
            "manufacturer": "Atlas Copco",
            "model": "GA 75 VSD+",
            "criticality": "MEDIUM",
            "install_date": "2020-11-10",
            "operating_state": "RUNNING",
            "data_source": "MQTT Edge Gateway 03",
            "temp_unit": "°C",
            "vib_unit": "mm/s RMS",
            "press_unit": "kPa",
            "curr_unit": "A",
            "speed_unit": "RPM",
            "temp_normal_lower": 20.0, "temp_normal_upper": 90.0,
            "temp_warn_lower": 15.0, "temp_warn_upper": 90.0,
            "temp_crit_lower": 10.0, "temp_crit_upper": 105.0,
            "vib_warn_upper": 4.5, "vib_crit_upper": 7.1,
            "press_normal_lower": 600.0, "press_normal_upper": 900.0,
            "press_warn_lower": 540.0, "press_warn_upper": 950.0,
            "press_crit_lower": 500.0, "press_crit_upper": 1000.0,
            "curr_normal_lower": 5.0, "curr_normal_upper": 40.0,
            "curr_warn_lower": 4.0, "curr_warn_upper": 40.0,
            "curr_crit_lower": 3.0, "curr_crit_upper": 48.0,
            "speed_normal_lower": 500.0, "speed_normal_upper": 3600.0,
            "speed_warn_lower": 450.0, "speed_warn_upper": 3800.0,
            "speed_crit_lower": 400.0, "speed_crit_upper": 4000.0,
        },
        {
            "device_id": "COOLANT-PUMP-04",
            "name": "High Pressure Centrifugal Coolant Pump #4",
            "site": "Detroit Plant Alpha",
            "line": "Machining Line 1",
            "equipment_type": "Centrifugal Pump",
            "manufacturer": "Grundfos",
            "model": "CRNE 15-08",
            "criticality": "HIGH",
            "install_date": "2022-01-18",
            "operating_state": "RUNNING",
            "data_source": "OPC-UA Server 01",
            "temp_unit": "°C",
            "vib_unit": "mm/s RMS",
            "press_unit": "kPa",
            "curr_unit": "A",
            "speed_unit": "RPM",
            "temp_normal_lower": 10.0, "temp_normal_upper": 60.0,
            "temp_warn_lower": 5.0, "temp_warn_upper": 60.0,
            "temp_crit_lower": 0.0, "temp_crit_upper": 75.0,
            "vib_warn_upper": 4.5, "vib_crit_upper": 7.1,
            "press_normal_lower": 100.0, "press_normal_upper": 500.0,
            "press_warn_lower": 90.0, "press_warn_upper": 550.0,
            "press_crit_lower": 75.0, "press_crit_upper": 600.0,
            "curr_normal_lower": 1.0, "curr_normal_upper": 20.0,
            "curr_warn_lower": 0.8, "curr_warn_upper": 20.0,
            "curr_crit_lower": 0.5, "curr_crit_upper": 24.0,
            "speed_normal_lower": 500.0, "speed_normal_upper": 3000.0,
            "speed_warn_lower": 450.0, "speed_warn_upper": 3200.0,
            "speed_crit_lower": 400.0, "speed_crit_upper": 3500.0,
        },
        {
            "device_id": "CONVEYOR-MOTOR-05",
            "name": "Assembly Main Line Heavy Conveyor Drive #5",
            "site": "Munich Facility Bravo",
            "line": "Final Assembly Line 3",
            "equipment_type": "Conveyor Motor",
            "manufacturer": "SEW-EURODRIVE",
            "model": "DRN132M4",
            "criticality": "MEDIUM",
            "install_date": "2020-05-14",
            "operating_state": "RUNNING",
            "data_source": "MQTT Edge Gateway 05",
            "temp_unit": "°C",
            "vib_unit": "mm/s RMS",
            "press_unit": "kPa",
            "curr_unit": "A",
            "speed_unit": "RPM",
            "temp_normal_lower": 20.0, "temp_normal_upper": 75.0,
            "temp_warn_lower": 15.0, "temp_warn_upper": 75.0,
            "temp_crit_lower": 10.0, "temp_crit_upper": 90.0,
            "vib_warn_upper": 4.5, "vib_crit_upper": 7.1,
            "press_normal_lower": 0.0, "press_normal_upper": 100.0,
            "press_warn_lower": 0.0, "press_warn_upper": 100.0,
            "press_crit_lower": 0.0, "press_crit_upper": 120.0,
            "curr_normal_lower": 2.0, "curr_normal_upper": 25.0,
            "curr_warn_lower": 1.5, "curr_warn_upper": 25.0,
            "curr_crit_lower": 1.0, "curr_crit_upper": 30.0,
            "speed_normal_lower": 0.0, "speed_normal_upper": 1800.0,
            "speed_warn_lower": 450.0, "speed_warn_upper": 1800.0,
            "speed_crit_lower": 300.0, "speed_crit_upper": 1800.0,
        }
    ]

    # Write devices.csv
    devices_path = f"{output_dir}/devices.csv"
    with open(devices_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(devices[0].keys()))
        writer.writeheader()
        writer.writerows(devices)

    # 2. SENSOR READINGS (100 records per device = 500 rows)
    # 5-minute sampling interval spanning ~8.3 hours
    readings = []
    
    for dev in devices:
        dev_id = dev["device_id"]
        source_id = dev["data_source"]

        for i in range(100):
            timestamp = base_time + timedelta(minutes=i * 5)
            ts_str = timestamp.strftime("%Y-%m-%dT%H:%M:%SZ")
            quality = "GOOD"
            op_state = "RUNNING"

            # Scenarios per device:
            if dev_id == "CNC-MILL-01":
                # Scenario: Normal operation early on (0-60), then gradual vibration drift (61-85), then critical spike & high temp (86-99)
                if i < 60:
                    temp = round(45.0 + 2.5 * math.sin(i / 5.0) + random.uniform(-0.5, 0.5), 2)
                    vib = round(1.8 + 0.3 * math.cos(i / 4.0) + random.uniform(-0.1, 0.1), 2)
                    press = round(480.0 + 10.0 * math.sin(i / 3.0) + random.uniform(-2, 2), 1)
                    curr = round(8.2 + 0.5 * math.cos(i / 2.0), 2)
                    speed = round(8000 + random.randint(-100, 100), 0)
                elif i < 85:
                    # Gradual vibration drift
                    factor = (i - 60) / 25.0
                    temp = round(48.0 + factor * 16.0 + random.uniform(-0.5, 0.5), 2)
                    vib = round(2.5 + factor * 2.8 + random.uniform(-0.15, 0.15), 2) # crosses 4.5
                    press = round(470.0 + random.uniform(-5, 5), 1)
                    curr = round(9.0 + factor * 4.0, 2)
                    speed = round(7950 + random.randint(-80, 80), 0)
                else:
                    # Critical spike: Spindle bearing cage damage
                    temp = round(73.5 + (i - 85) * 0.7 + random.uniform(-0.3, 0.3), 2) # crosses 70 -> Warning/Critical
                    vib = round(5.2 + (i - 85) * 0.18 + random.uniform(-0.2, 0.2), 2) # reaches >7.1 (7.3 mm/s)
                    press = round(460.0 + random.uniform(-10, 10), 1)
                    curr = round(15.8 + random.uniform(-0.3, 0.8), 2)
                    speed = round(7800 + random.randint(-150, 150), 0)

            elif dev_id == "HYDRAULIC-PRESS-02":
                # Scenario: Stable baseline, then hydraulic relief valve leak causing pressure drop (<4500 kPa warning, <4000 kPa critical)
                if i < 70:
                    temp = round(42.0 + 1.8 * math.sin(i / 6.0) + random.uniform(-0.4, 0.4), 2)
                    vib = round(2.1 + 0.4 * math.sin(i / 3.0), 2)
                    press = round(18500.0 + 400.0 * math.cos(i / 5.0) + random.uniform(-50, 50), 1)
                    curr = round(16.5 + 1.0 * math.sin(i / 4.0), 2)
                    speed = round(1200 + random.randint(-20, 20), 0)
                elif i < 90:
                    temp = round(55.0 + (i - 70) * 0.6, 2)
                    vib = round(3.5 + random.uniform(-0.3, 0.3), 2)
                    # Pressure dropping rapidly into warning (<4500)
                    press = round(6500.0 - (i - 70) * 120.0 + random.uniform(-50, 50), 1)
                    curr = round(22.0 + (i - 70) * 0.4, 2)
                    speed = round(1180 + random.randint(-30, 30), 0)
                else:
                    # Critical pressure drop (<4000 kPa)
                    temp = round(68.0 + random.uniform(-0.5, 0.5), 2)
                    vib = round(5.8 + random.uniform(-0.2, 0.2), 2) # warning vib
                    press = round(3850.0 - (i - 90) * 15.0 + random.uniform(-30, 30), 1) # Critical <4000
                    curr = round(31.5 + random.uniform(-0.5, 0.5), 2) # Warning >30
                    speed = round(1150 + random.randint(-40, 40), 0)

            elif dev_id == "AIR-COMPRESSOR-03":
                # Scenario: Oil separator clog leading to temperature overheating (>90°C warning, >105°C critical)
                if i < 75:
                    temp = round(65.0 + 3.0 * math.sin(i / 7.0) + random.uniform(-0.5, 0.5), 2)
                    vib = round(2.2 + 0.2 * math.cos(i / 4.0), 2)
                    press = round(750.0 + 15.0 * math.sin(i / 5.0), 1)
                    curr = round(24.0 + 1.2 * math.sin(i / 3.0), 2)
                    speed = round(2400 + random.randint(-30, 30), 0)
                elif i < 92:
                    # Temp warning
                    temp = round(80.0 + (i - 75) * 0.9 + random.uniform(-0.3, 0.3), 2)
                    vib = round(3.4 + random.uniform(-0.2, 0.2), 2)
                    press = round(680.0 + random.uniform(-20, 20), 1)
                    curr = round(32.0 + (i - 75) * 0.5, 2)
                    speed = round(2380 + random.randint(-40, 40), 0)
                else:
                    # Critical overheat >105°C
                    temp = round(106.2 + (i - 92) * 0.4 + random.uniform(-0.2, 0.2), 2)
                    vib = round(4.8 + random.uniform(-0.2, 0.2), 2)
                    press = round(520.0 + random.uniform(-10, 10), 1) # low pressure
                    curr = round(42.5 + random.uniform(-0.5, 0.5), 2) # high current
                    speed = round(2350 + random.randint(-50, 50), 0)

            elif dev_id == "COOLANT-PUMP-04":
                # Scenario: Impeller cavitation + test cases for missing, malformed, and duplicate readings
                temp = round(35.0 + 1.5 * math.sin(i / 4.0) + random.uniform(-0.3, 0.3), 2)
                vib = round(1.6 + 0.3 * math.sin(i / 3.0), 2)
                press = round(320.0 + 10.0 * math.cos(i / 4.0), 1)
                curr = round(8.5 + 0.4 * math.sin(i / 2.0), 2)
                speed = round(1750 + random.randint(-20, 20), 0)

                # Inject test cases:
                if i == 45:
                    # Missing reading
                    temp = None
                    quality = "MISSING_VALUE"
                elif i == 50:
                    # Malformed / Out-of-bounds glitch
                    vib = 999.99
                    quality = "MALFORMED_SENSOR_GLITCH"
                elif i == 55:
                    # Duplicate timestamp scenario simulated by rewinding 5 mins
                    ts_prev = base_time + timedelta(minutes=(i - 1) * 5)
                    ts_str = ts_prev.strftime("%Y-%m-%dT%H:%M:%SZ")
                    quality = "DUPLICATE_TIMESTAMP"
                elif i >= 88:
                    # Cavitation: Low pressure (<90 kPa warning, <75 kPa critical) & high vibration (>4.5 warning)
                    press = round(72.0 - (i - 88) * 1.5 + random.uniform(-1, 1), 1) # <75 Critical
                    vib = round(5.4 + random.uniform(-0.2, 0.2), 2) # >4.5 Warning
                    curr = round(21.5 + random.uniform(-0.4, 0.4), 2) # >20 Warning

            elif dev_id == "CONVEYOR-MOTOR-05":
                # Scenario: Normal operation, then motor slip/jam (speed drops <450, current spikes >25), and late/stale readings
                if i < 80:
                    temp = round(38.0 + 2.0 * math.sin(i / 8.0) + random.uniform(-0.4, 0.4), 2)
                    vib = round(1.9 + 0.2 * math.cos(i / 4.0), 2)
                    press = round(25.0 + random.uniform(-2, 2), 1)
                    curr = round(12.0 + 0.8 * math.sin(i / 5.0), 2)
                    speed = round(1450 + random.randint(-25, 25), 0)
                elif i < 95:
                    # Mechanical binding: speed drops, current spikes
                    temp = round(58.0 + (i - 80) * 0.8, 2)
                    vib = round(3.8 + random.uniform(-0.2, 0.2), 2)
                    press = round(65.0 + random.uniform(-5, 5), 1)
                    curr = round(26.5 + (i - 80) * 0.25, 2) # Warning >25
                    speed = round(420.0 - (i - 80) * 8.0, 0) # Warning <450
                else:
                    # Late / stale reading scenario (IoT gateway disconnect / lag)
                    temp = round(68.5, 2)
                    vib = round(4.2, 2)
                    press = round(70.0, 1)
                    curr = round(28.5, 2)
                    speed = round(280.0, 0) # Critical <300
                    quality = "STALE_SOURCE_LAG"

            readings.append({
                "device_id": dev_id,
                "timestamp_utc": ts_str,
                "temperature_c": "" if temp is None else temp,
                "vibration_mm_s": "" if vib is None else vib,
                "pressure_kpa": "" if press is None else press,
                "current_a": "" if curr is None else curr,
                "rotational_speed_rpm": "" if speed is None else speed,
                "operating_state": op_state,
                "source_id": source_id,
                "quality_flag": quality
            })

    # Write sensor_readings.csv
    readings_path = f"{output_dir}/sensor_readings.csv"
    with open(readings_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=[
            "device_id", "timestamp_utc", "temperature_c", "vibration_mm_s",
            "pressure_kpa", "current_a", "rotational_speed_rpm",
            "operating_state", "source_id", "quality_flag"
        ])
        writer.writeheader()
        writer.writerows(readings)

    # 3. FAULT INCIDENTS (Historical incidents for RAG retrieval and maintenance context)
    incidents = [
        {
            "incident_id": "INC-2025-0104",
            "device_id": "CNC-MILL-01",
            "start_timestamp_utc": "2025-06-12T08:30:00Z",
            "end_timestamp_utc": "2025-06-12T14:45:00Z",
            "fault_code": "SPINDLE_BEARING_DEGRADATION",
            "symptoms": "High frequency vibration exceeding 6.8 mm/s RMS accompanied by temperature spike in spindle housing above 72°C.",
            "root_cause": "Spindle roller bearing inner raceway spalling caused by micro-lubrication delivery nozzle blockage.",
            "resolution": "Flushed and purged spindle lubrication lines, replaced roller bearing assembly, recalibrated vibration transducer.",
            "downtime_minutes": 375
        },
        {
            "incident_id": "INC-2025-0318",
            "device_id": "CNC-MILL-01",
            "start_timestamp_utc": "2025-09-04T11:15:00Z",
            "end_timestamp_utc": "2025-09-04T13:30:00Z",
            "fault_code": "TOOL_HOLDER_UNBALANCE",
            "symptoms": "Vibration harmonics peaking at 1X rotational frequency (4.9 mm/s), normal spindle temperature.",
            "root_cause": "Debris and metal chips trapped inside HSK-A63 taper clamping mechanism causing spindle runout.",
            "resolution": "Deep-cleaned taper bore, inspected collet fingers, replaced clamping spring pack, verified dynamic balance under 1.2 mm/s.",
            "downtime_minutes": 135
        },
        {
            "incident_id": "INC-2025-0452",
            "device_id": "HYDRAULIC-PRESS-02",
            "start_timestamp_utc": "2025-10-18T14:00:00Z",
            "end_timestamp_utc": "2025-10-18T22:30:00Z",
            "fault_code": "PROPORTIONAL_VALVE_LEAK",
            "symptoms": "System pressure fell below 4200 kPa during holding cycle with proportional valve solenoid overheating.",
            "root_cause": "Erosion of proportional relief valve spool seal ring due to particulate contamination in ISO VG 46 hydraulic fluid.",
            "resolution": "Replaced proportional relief valve valve body, swapped 10-micron return line filters, offline fluid conditioning filtration.",
            "downtime_minutes": 510
        },
        {
            "incident_id": "INC-2026-0021",
            "device_id": "AIR-COMPRESSOR-03",
            "start_timestamp_utc": "2026-01-15T06:00:00Z",
            "end_timestamp_utc": "2026-01-15T11:45:00Z",
            "fault_code": "THERMAL_OVERHEAT_CLOGGED_COOLER",
            "symptoms": "Discharge air temperature exceeded 102°C tripping thermal protection relay; cooling water delta-T diminished.",
            "root_cause": "Heavy calcification and scale fouling across heat exchanger tube bundle reducing thermal dissipation efficiency.",
            "resolution": "Descaled heat exchanger bundle using citric acid recirculation flush; replaced thermostatic mixing element.",
            "downtime_minutes": 345
        },
        {
            "incident_id": "INC-2026-0112",
            "device_id": "COOLANT-PUMP-04",
            "start_timestamp_utc": "2026-02-28T09:20:00Z",
            "end_timestamp_utc": "2026-02-28T12:00:00Z",
            "fault_code": "SUCTION_CAVITATION",
            "symptoms": "Discharge pressure dropped to 65 kPa, severe audible crackling noise, high vibration (5.6 mm/s), motor current rise.",
            "root_cause": "Suction suction strainer 80% choked by machining swarf and gelatinous bacterial slime from unbiocided coolant emulsion.",
            "resolution": "Pulled suction strainer, steam-cleaned intake chamber, dosed coolant reservoir with biocide, restored pressure to 350 kPa.",
            "downtime_minutes": 160
        },
        {
            "incident_id": "INC-2026-0205",
            "device_id": "CONVEYOR-MOTOR-05",
            "start_timestamp_utc": "2026-03-10T16:10:00Z",
            "end_timestamp_utc": "2026-03-10T18:40:00Z",
            "fault_code": "MECHANICAL_BINDING_SLIP",
            "symptoms": "Drive roller speed dropped below 400 RPM while current exceeded 27A, motor housing surface temperature reached 68°C.",
            "root_cause": "Worn drive belt slippage compounded by seized idler shaft pillow block bearing on conveyor section 3.",
            "resolution": "Replaced seized pillow block bearing, installed new high-torque synchronous timing belt, retensioned drive assembly.",
            "downtime_minutes": 150
        }
    ]

    # Write fault_incidents.csv
    incidents_path = f"{output_dir}/fault_incidents.csv"
    with open(incidents_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(incidents[0].keys()))
        writer.writeheader()
        writer.writerows(incidents)

    # 4. MAINTENANCE TASKS (Seed open and closed tasks)
    tasks = [
        {
            "task_id": "TSK-1001",
            "diagnosis_id": "DIAG-AUTO-001",
            "device_id": "CNC-MILL-01",
            "title": "Inspect Spindle Bearings & Vibration Transducer",
            "priority": "CRITICAL",
            "action": "Perform acoustic lubrication test on main spindle bearings. Check grease distribution nozzle and inspect accelerometer mounting bracket.",
            "status": "OPEN",
            "assignee": "Alex Mercer (Senior Reliability Tech)",
            "due_date": "2026-11-21T18:00:00Z",
            "created_at_utc": "2026-11-20T07:15:00Z",
            "closed_at_utc": ""
        },
        {
            "task_id": "TSK-1002",
            "diagnosis_id": "DIAG-AUTO-002",
            "device_id": "HYDRAULIC-PRESS-02",
            "title": "Check Hydraulic Relief Valve & Sample Oil",
            "priority": "HIGH",
            "action": "Measure pilot pressure on valve manifold block PV-02. Take fluid sample for particle count (ISO 4406). Check oil cooler return line.",
            "status": "IN_PROGRESS",
            "assignee": "Elena Rostova (Hydraulics Specialist)",
            "due_date": "2026-11-22T12:00:00Z",
            "created_at_utc": "2026-11-20T06:30:00Z",
            "closed_at_utc": ""
        },
        {
            "task_id": "TSK-0995",
            "diagnosis_id": "DIAG-PREV-098",
            "device_id": "AIR-COMPRESSOR-03",
            "title": "Monthly Air Filter & Condensate Drain Service",
            "priority": "LOW",
            "action": "Clean pre-filter mats, verify electronic zero-loss condensate drain actuation, check differential pressure gauge.",
            "status": "CLOSED",
            "assignee": "Marcus Vance (Plant Technician)",
            "due_date": "2026-11-18T17:00:00Z",
            "created_at_utc": "2026-11-17T08:00:00Z",
            "closed_at_utc": "2026-11-18T16:30:00Z"
        }
    ]

    # Write maintenance_tasks.csv
    tasks_path = f"{output_dir}/maintenance_tasks.csv"
    with open(tasks_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(tasks[0].keys()))
        writer.writeheader()
        writer.writerows(tasks)

    print(f"Generated 5 devices, {len(readings)} readings (100 per device), {len(incidents)} incidents, and {len(tasks)} maintenance tasks.")

if __name__ == "__main__":
    generate_datasets()
