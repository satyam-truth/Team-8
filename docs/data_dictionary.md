# Data Dictionary: Industrial IoT Fault Diagnosis System

This document specifies the synthetic datasets, telemetry schemas, engineering units, quality flags, and null behaviors utilized in the **Antigravity IoT Fault Diagnosis and Maintenance Recommendation System**.

---

## 1. Sensor Readings (`data/sensor_readings.csv`)

| Field Name | Type | Unit | Description | Null / Edge Case Handling |
| :--- | :--- | :--- | :--- | :--- |
| `device_id` | String | - | Unique equipment identifier (e.g. `CNC-MILL-01`) | Mandatory, never null |
| `timestamp_utc` | ISO 8601 String | UTC | Reading capture timestamp (`YYYY-MM-DDTHH:MM:SSZ`) | Stored & exchanged in UTC |
| `temperature_c` | Float | °C | Component surface / bearing temperature | Empty string on sensor disconnection (`MISSING_VALUE`) |
| `vibration_mm_s`| Float | mm/s RMS | Broadband vibration velocity per ISO 10816-3 | Can spike to 999.99 on transient electrical glitch |
| `pressure_kpa` | Float | kPa | Hydraulic line / compressed air delivery pressure | None if uncommanded or sensor offline |
| `current_a` | Float | Amperes (A) | Drive motor current consumption | Nullable if motor commanded off |
| `rotational_speed_rpm` | Float | RPM | Spindle / motor output rotational speed | 0.0 during machine idle/standby |
| `operating_state`| Enum String | - | Machine operating mode: `RUNNING`, `STANDBY`, `OFFLINE` | Defaults to `RUNNING` |
| `source_id` | String | - | Ingesting fieldbus connector (e.g. `OPC-UA Server 01`) | Matches `connectors.csv` |
| `quality_flag` | Enum String | - | Telemetry integrity indicator: `GOOD`, `MISSING_VALUE`, `MALFORMED_SENSOR_GLITCH`, `DUPLICATE_TIMESTAMP`, `STALE_SOURCE_LAG` | Used by anomaly detector to filter noise |

---

## 2. Equipment Inventory (`data/devices.csv`)

| Field Name | Type | Description |
| :--- | :--- | :--- |
| `device_id` | String | Primary asset identifier (`CNC-MILL-01`, `HYDRAULIC-PRESS-02`, `AIR-COMPRESSOR-03`, `COOLANT-PUMP-04`, `CONVEYOR-MOTOR-05`) |
| `name` | String | Human-readable asset name and functional description |
| `site` | String | Physical production plant facility (`Detroit Plant Alpha`, `Munich Facility Bravo`) |
| `line` | String | Manufacturing line workcenter (`Machining Line 1`, `Stamping Line 2`, `Utility Services`, `Final Assembly Line 3`) |
| `equipment_type` | String | Equipment category (`CNC Mill`, `Hydraulic Press`, `Air Compressor`, `Centrifugal Pump`, `Conveyor Motor`) |
| `manufacturer` | String | Original Equipment Manufacturer (OEM: DMG MORI, Schuler, Atlas Copco, Grundfos, SEW-EURODRIVE) |
| `model` | String | OEM machine model number |
| `criticality` | String | Asset criticality rating (`CRITICAL`, `HIGH`, `MEDIUM`, `LOW`) |
| `install_date` | Date | Initial machine commissioning date |
| `operating_state`| String | Current runtime status (`RUNNING`, `STANDBY`, `OFFLINE`) |
| `data_source` | String | Primary OT connector bridge |
| `temp_normal_lower` / `upper` | Float | Normal baseline temperature operating window (°C) |
| `temp_warn_lower` / `upper` | Float | Warning notification temperature thresholds (°C) |
| `temp_crit_lower` / `upper` | Float | Critical alarm temperature thresholds (°C) |
| `vib_warn_upper` / `crit_upper`| Float | ISO 10816-3 Warning (4.5 or 5.0 mm/s) & Critical (7.1 or 8.0 mm/s) |
| `press_warn_lower` / `upper` | Float | Pressure operating boundaries (kPa) |
| `press_crit_lower` / `upper` | Float | Pressure critical safety envelope (kPa) |

---

## 3. Historical Fault Incidents (`data/fault_incidents.csv`)

| Field Name | Type | Description |
| :--- | :--- | :--- |
| `incident_id` | String | Historical incident record identifier (`INC-2025-0104`) |
| `device_id` | String | Equipment ID associated with historical failure |
| `start_timestamp_utc` | ISO 8601 | Failure event onset timestamp |
| `end_timestamp_utc` | ISO 8601 | Repair completion and restoration timestamp |
| `fault_code` | String | Standard maintenance failure taxonomy (`SPINDLE_BEARING_DEGRADATION`, `SUCTION_CAVITATION`) |
| `symptoms` | String | Pre-failure sensor readings, audible noise, and visual indicators |
| `root_cause` | String | Verified mechanical/electrical root cause determined via post-mortem |
| `resolution` | String | Repair actions executed by maintenance technicians |
| `downtime_minutes` | Integer | Total line stoppage duration in minutes |

---

## 4. Maintenance Tasks (`data/maintenance_tasks.csv`)

| Field Name | Type | Description |
| :--- | :--- | :--- |
| `task_id` | String | Maintenance work order ID (`TSK-1001`) |
| `diagnosis_id` | String | Optional link to approved GenAI diagnosis (`DIAG-AUTO-001`) |
| `device_id` | String | Target equipment asset ID |
| `title` | String | Work order title / summary |
| `priority` | Enum String | `CRITICAL`, `HIGH`, `MEDIUM`, `LOW` |
| `action` | String | Specific technical inspection and maintenance steps |
| `status` | Enum String | `OPEN`, `IN_PROGRESS`, `RESOLVED`, `CLOSED` |
| `assignee` | String | Dispatched reliability technician |
| `due_date` | ISO 8601 | Scheduled completion deadline |
| `created_at_utc` | ISO 8601 | Task creation timestamp |
| `closed_at_utc` | ISO 8601 | Verified task sign-off timestamp (null while open) |
