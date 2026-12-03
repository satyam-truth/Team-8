import uuid
from datetime import datetime, timezone
from typing import Optional, List, Dict, Any
from fastapi import APIRouter, HTTPException, Query, Depends
from models.schemas import (
    MaintenanceTask, TaskCreateRequest, TaskUpdateRequest,
    UserProfile, AuditEvent
)
from services.data_store import data_store
from api.auth import get_current_user, require_roles

router = APIRouter(prefix="/api/v1/tasks", tags=["Maintenance Tasks"])

@router.get("", response_model=Dict[str, Any])
def list_tasks(
    status: Optional[str] = Query(None, description="OPEN, IN_PROGRESS, RESOLVED, CLOSED"),
    assignee: Optional[str] = Query(None, description="Filter by assignee name"),
    device_id: Optional[str] = Query(None, description="Filter by device ID"),
    current_user: UserProfile = Depends(get_current_user)
):
    tasks_list = list(data_store.tasks.values())
    if status:
        tasks_list = [t for t in tasks_list if t.status.lower() == status.lower()]
    if assignee:
        tasks_list = [t for t in tasks_list if assignee.lower() in t.assignee.lower()]
    if device_id:
        tasks_list = [t for t in tasks_list if t.device_id.lower() == device_id.lower()]

    return {
        "count": len(tasks_list),
        "tasks": tasks_list
    }

@router.get("/{task_id}", response_model=MaintenanceTask)
def get_task(task_id: str, current_user: UserProfile = Depends(get_current_user)):
    task = data_store.tasks.get(task_id)
    if not task:
        raise HTTPException(status_code=404, detail=f"Task {task_id} not found")
    return task

@router.post("", response_model=MaintenanceTask)
def create_task(
    req: TaskCreateRequest,
    current_user: UserProfile = Depends(require_roles(["MAINTENANCE_ENGINEER", "ADMINISTRATOR"]))
):
    """
    Creates a new maintenance task with strict Idempotency protection.
    If an idempotency key is provided, returns the previously created task without duplicating.
    Also guards against duplicate tasks for the same diagnosis.
    """
    # 1. Idempotency Key check
    if req.idempotency_key and req.idempotency_key in data_store.idempotency_records:
        existing_id = data_store.idempotency_records[req.idempotency_key]
        if existing_id in data_store.tasks:
            return data_store.tasks[existing_id]

    # 2. Check if diagnosis already has an open task
    if req.diagnosis_id:
        existing_for_diag = next(
            (t for t in data_store.tasks.values() if t.diagnosis_id == req.diagnosis_id and t.status in ["OPEN", "IN_PROGRESS"]),
            None
        )
        if existing_for_diag:
            return existing_for_diag

    # Verify device exists
    if req.device_id not in data_store.devices:
        raise HTTPException(status_code=404, detail=f"Device {req.device_id} not found")

    new_id = f"TSK-{uuid.uuid4().hex[:6].upper()}"
    ts_now = datetime.now(timezone.utc).isoformat()

    new_task = MaintenanceTask(
        task_id=new_id,
        diagnosis_id=req.diagnosis_id,
        device_id=req.device_id,
        title=req.title,
        priority=req.priority,
        action=req.action,
        status="OPEN",
        assignee=req.assignee,
        due_date=req.due_date,
        created_at_utc=ts_now,
        closed_at_utc=None,
        request_idempotency_key=req.idempotency_key
    )

    data_store.tasks[new_id] = new_task

    if req.idempotency_key:
        data_store.idempotency_records[req.idempotency_key] = new_id

    # If linked to a diagnosis, update diagnosis with created_task_id
    if req.diagnosis_id and req.diagnosis_id in data_store.diagnoses:
        data_store.diagnoses[req.diagnosis_id].created_task_id = new_id

    # Audit event
    audit_event = AuditEvent(
        event_id=f"AUD-{uuid.uuid4().hex[:8].upper()}",
        timestamp_utc=ts_now,
        user_id=current_user.user_id,
        role=current_user.role,
        action_type="TASK_CREATION",
        entity_id=new_id,
        details={
            "device_id": req.device_id,
            "title": req.title,
            "priority": req.priority,
            "assignee": req.assignee,
            "diagnosis_id": req.diagnosis_id
        }
    )
    data_store.audit_logs.append(audit_event)

    return new_task

@router.patch("/{task_id}", response_model=MaintenanceTask)
def update_task(
    task_id: str,
    req: TaskUpdateRequest,
    current_user: UserProfile = Depends(require_roles(["MAINTENANCE_ENGINEER", "ADMINISTRATOR"]))
):
    task = data_store.tasks.get(task_id)
    if not task:
        raise HTTPException(status_code=404, detail=f"Task {task_id} not found")

    ts_now = datetime.now(timezone.utc).isoformat()
    changes = {}

    if req.title is not None:
        changes["title"] = (task.title, req.title)
        task.title = req.title
    if req.priority is not None:
        changes["priority"] = (task.priority, req.priority)
        task.priority = req.priority
    if req.action is not None:
        changes["action"] = (task.action, req.action)
        task.action = req.action
    if req.assignee is not None:
        changes["assignee"] = (task.assignee, req.assignee)
        task.assignee = req.assignee
    if req.due_date is not None:
        changes["due_date"] = (task.due_date, req.due_date)
        task.due_date = req.due_date
    if req.resolution_notes is not None:
        task.resolution_notes = req.resolution_notes

    if req.status is not None:
        changes["status"] = (task.status, req.status)
        task.status = req.status
        if req.status.upper() in ["CLOSED", "RESOLVED"] and not task.closed_at_utc:
            task.closed_at_utc = ts_now

    # Audit event
    audit_event = AuditEvent(
        event_id=f"AUD-{uuid.uuid4().hex[:8].upper()}",
        timestamp_utc=ts_now,
        user_id=current_user.user_id,
        role=current_user.role,
        action_type="TASK_UPDATE",
        entity_id=task_id,
        details=changes
    )
    data_store.audit_logs.append(audit_event)

    return task
