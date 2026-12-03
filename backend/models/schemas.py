from datetime import datetime
from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field

# User & Auth
class UserLogin(BaseModel):
    username_or_email: str
    password: str

class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user_id: str
    email: str
    role: str
    full_name: str

class UserProfile(BaseModel):
    user_id: str
    email: str
    role: str
    full_name: str

# Device
class SensorThreshold(BaseModel):
    sensor: str
    unit: str
    normal_lower: Optional[float] = None
    normal_upper: Optional[float] = None
    warning_lower: Optional[float] = None
    warning_upper: Optional[float] = None
    critical_lower: Optional[float] = None
    critical_upper: Optional[float] = None

class Device(BaseModel):
    device_id: str
    name: str
    site: str
    line: str
    equipment_type: str
    manufacturer: str
    model: str
    criticality: str
    install_date: str
    operating_state: str
    data_source: str
    thresholds: Dict[str, SensorThreshold] = {}
    latest_readings: Dict[str, Any] = {}
    latest_timestamp_utc: Optional[str] = None
    active_alert_severity: Optional[str] = "NORMAL"

# Sensor Reading
class SensorReading(BaseModel):
    device_id: str
    timestamp_utc: str
    temperature_c: Optional[float] = None
    vibration_mm_s: Optional[float] = None
    pressure_kpa: Optional[float] = None
    current_a: Optional[float] = None
    rotational_speed_rpm: Optional[float] = None
    operating_state: str
    source_id: str
    quality_flag: str = "GOOD"

# Anomaly & Alert
class AnomalyEvidence(BaseModel):
    sensor: str
    observed_value: float
    threshold_value: float
    rule_applied: str
    time_window: str
    severity: str

class Alert(BaseModel):
    alert_id: str
    device_id: str
    device_name: str
    severity: str # WARNING, CRITICAL
    status: str # ACTIVE, ACKNOWLEDGED, RESOLVED
    timestamp_utc: str
    summary: str
    evidences: List[AnomalyEvidence]
    diagnosis_id: Optional[str] = None

# GenAI Structured Diagnosis
class RecommendedAction(BaseModel):
    action: str
    priority: str # LOW, MEDIUM, HIGH, CRITICAL
    rationale: str
    safety_note: Optional[str] = None

class DiagnosisResult(BaseModel):
    model_config = {"protected_namespaces": ()}
    diagnosis_id: str
    device_id: str
    device_name: str
    timestamp_utc: str
    likely_fault: str
    severity: str # LOW, MEDIUM, HIGH, CRITICAL
    confidence: float # 0.0 to 1.0
    evidence: List[str]
    affected_time_window: str
    alternative_explanations: List[str]
    recommended_actions: List[RecommendedAction]
    safety_notes: List[str]
    needs_human_review: bool = True
    status: str = "PENDING_REVIEW" # PENDING_REVIEW, APPROVED, EDITED, REJECTED, MORE_DATA_REQUESTED
    engineer_feedback: Optional[str] = None
    reviewed_by: Optional[str] = None
    reviewed_at_utc: Optional[str] = None
    created_task_id: Optional[str] = None
    model_used: str = "azure/genailab-maas-gpt-4o"
    tokens_consumed: int = 0
    estimated_cost_usd: float = 0.0
    is_mock_fallback: bool = False

class DiagnosisReviewRequest(BaseModel):
    action: str # "APPROVE", "EDIT", "REJECT", "REQUEST_MORE_DATA"
    edited_fault: Optional[str] = None
    edited_actions: Optional[List[RecommendedAction]] = None
    engineer_notes: Optional[str] = None

# Maintenance Task
class MaintenanceTask(BaseModel):
    task_id: str
    diagnosis_id: Optional[str] = None
    device_id: str
    title: str
    priority: str # LOW, MEDIUM, HIGH, CRITICAL
    action: str
    status: str # OPEN, IN_PROGRESS, RESOLVED, CLOSED
    assignee: str
    due_date: str
    created_at_utc: str
    closed_at_utc: Optional[str] = None
    resolution_notes: Optional[str] = None
    request_idempotency_key: Optional[str] = None

class TaskCreateRequest(BaseModel):
    device_id: str
    diagnosis_id: Optional[str] = None
    title: str
    priority: str
    action: str
    assignee: str
    due_date: str
    idempotency_key: Optional[str] = None

class TaskUpdateRequest(BaseModel):
    title: Optional[str] = None
    priority: Optional[str] = None
    action: Optional[str] = None
    status: Optional[str] = None
    assignee: Optional[str] = None
    due_date: Optional[str] = None
    resolution_notes: Optional[str] = None

# Historical Incidents
class FaultIncident(BaseModel):
    incident_id: str
    device_id: str
    start_timestamp_utc: str
    end_timestamp_utc: str
    fault_code: str
    symptoms: str
    root_cause: str
    resolution: str
    downtime_minutes: int

# IT Integration & Connector
class ConnectorStatus(BaseModel):
    connector_id: str
    protocol: str # OPC-UA, MQTT, Modbus TCP
    name: str
    target_endpoint: str
    status: str # ONLINE, DEGRADED, OFFLINE
    last_poll_utc: str
    last_success_utc: str
    last_error: Optional[str] = None
    retry_count: int = 0
    poll_interval_seconds: int = 30
    devices_bound: List[str]

# Audit Event
class AuditEvent(BaseModel):
    event_id: str
    timestamp_utc: str
    user_id: str
    role: str
    action_type: str # DIAGNOSIS_REVIEW, TASK_CHANGE, ROLE_CHANGE, CONNECTOR_CHANGE
    entity_id: str
    details: Dict[str, Any]

# AI Observability
class TokenUsageEvent(BaseModel):
    timestamp_utc: str
    model: str
    function_name: str
    prompt_tokens: int
    completion_tokens: int
    total_tokens: int
    cost_usd: float

class ObservabilitySummary(BaseModel):
    model_config = {"protected_namespaces": ()}
    total_tokens: int
    total_cost_usd: float
    budget_allocated_usd: float = 25.00
    budget_used_percentage: float
    model_breakdown: Dict[str, Dict[str, Any]]
    recent_events: List[TokenUsageEvent]

# Assistant Chat
class ChatMessage(BaseModel):
    role: str # user, assistant, system
    content: str
    timestamp_utc: Optional[str] = None

class ChatRequest(BaseModel):
    messages: List[ChatMessage]
    device_id: Optional[str] = None
    context_type: Optional[str] = "GENERAL" # GENERAL, DEVICE, DIAGNOSIS
