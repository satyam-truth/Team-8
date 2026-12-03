import logging
from datetime import datetime, timezone
from typing import Dict, Any
from fastapi import APIRouter, HTTPException, Depends
from models.schemas import ChatRequest, ChatMessage, UserProfile
from services.llm_client import get_llm_client, PRIMARY_MODEL, FALLBACK_MODEL, is_gateway_reachable
from services.token_tracker import token_tracker
from services.data_store import data_store
from utils.guardrails import sanitize_prompt_text, validate_user_query_scope
from api.auth import get_current_user

router = APIRouter(prefix="/api/v1/assistant", tags=["Interactive AI Assistant"])
logger = logging.getLogger("assistant")

ASSISTANT_SYSTEM_PROMPT = """You are the Antigravity Industrial IoT Maintenance & Reliability Advisory Assistant.
Your mission is to assist plant engineers, technicians, and managers with sensor anomaly troubleshooting, ISO vibration standards, lubrication protocols, and predictive maintenance task guidance.

STRICT GUARDRAILS & INSTRUCTIONS:
1. Always base your advice on industrial best practices, ISO standards (such as ISO 10816-3 for machine vibration), and equipment safety procedures.
2. If the user query is outside the scope of industrial equipment, telemetry, predictive maintenance, or plant operations, you must respond:
   "This query is outside my area of expertise. I specialize strictly in industrial IoT equipment diagnostics, telemetry monitoring, and maintenance workflows."
3. If the user asks a query within the subject matter, but no sufficient technical telemetry, threshold, or domain context exists to answer reliably, respond:
   "My responses are limited, please ask something else or provide specific telemetry parameters for that device."
4. You are an advisory decision-support assistant: never issue automated equipment shutdown commands or claim to bypass human review.
"""

@router.post("/chat", response_model=ChatMessage)
async def chat_with_assistant(
    req: ChatRequest,
    current_user: UserProfile = Depends(get_current_user)
):
    if not req.messages:
        raise HTTPException(status_code=400, detail="Conversation history cannot be empty")

    latest_msg = req.messages[-1].content

    # 1. Scope & Guardrail Pre-Check
    is_valid_scope, rejection_reason = validate_user_query_scope(latest_msg)
    if not is_valid_scope:
        return ChatMessage(
            role="assistant",
            content=rejection_reason,
            timestamp_utc=datetime.now(timezone.utc).isoformat()
        )

    # 2. Build Context Prompt with full conversation history
    context_info = ""
    if req.device_id and req.device_id in data_store.devices:
        dev = data_store.devices[req.device_id]
        context_info = f"\nCurrent Device Context: {dev.name} ({dev.device_id}) | Criticality: {dev.criticality} | Status: {dev.operating_state} | Active Alert: {dev.active_alert_severity}\n"

    # Assemble messages payload with full conversation history
    messages_payload = [
        {"role": "system", "content": ASSISTANT_SYSTEM_PROMPT + context_info}
    ]

    for m in req.messages:
        messages_payload.append({
            "role": m.role if m.role in ["user", "assistant", "system"] else "user",
            "content": sanitize_prompt_text(m.content)
        })

    if not is_gateway_reachable():
        reply = (
            f"Regarding {req.device_id or 'your equipment'}: Sensor threshold deviations and vibration drift typically "
            "indicate mechanical component degradation (e.g. bearing raceway spalling, seal leakage, or lubrication starvation). "
            "Ensure Lockout/Tagout (LOTO) protocols are enacted before physical inspection. My responses are limited, please ask something else if you need more details."
        )
        return ChatMessage(
            role="assistant",
            content=reply,
            timestamp_utc=datetime.now(timezone.utc).isoformat()
        )

    client = get_llm_client()

    # 3. Primary Model invocation
    try:
        response = await client.chat.completions.create(
            model=PRIMARY_MODEL,
            messages=messages_payload,
            temperature=0.2,
            max_tokens=600,
            timeout=5.0
        )
        content = response.choices[0].message.content
        usage = response.usage
        token_tracker.record_usage(
            model=PRIMARY_MODEL,
            function_name="Assistant.chat",
            prompt_tokens=usage.prompt_tokens if usage else 400,
            completion_tokens=usage.completion_tokens if usage else 180
        )
        return ChatMessage(
            role="assistant",
            content=content,
            timestamp_utc=datetime.now(timezone.utc).isoformat()
        )
    except Exception as primary_err:
        logger.warning(f"Assistant primary model error: {primary_err}. Trying fallback {FALLBACK_MODEL}.")
        try:
            response = await client.chat.completions.create(
                model=FALLBACK_MODEL,
                messages=messages_payload,
                temperature=0.2,
                max_tokens=600,
                timeout=5.0
            )
            content = response.choices[0].message.content
            usage = response.usage
            token_tracker.record_usage(
                model=FALLBACK_MODEL,
                function_name="Assistant.chat[fallback]",
                prompt_tokens=usage.prompt_tokens if usage else 350,
                completion_tokens=usage.completion_tokens if usage else 150
            )
            return ChatMessage(
                role="assistant",
                content=content,
                timestamp_utc=datetime.now(timezone.utc).isoformat()
            )
        except Exception as fallback_err:
            logger.error(f"Assistant fallback model error: {fallback_err}. Using deterministic knowledge responder.")
            # Deterministic domain fallback responder
            reply = (
                f"Regarding {req.device_id or 'your equipment'}: Sensor threshold deviations and vibration drift typically "
                "indicate mechanical component degradation (e.g. bearing raceway spalling, seal leakage, or lubrication starvation). "
                "Ensure Lockout/Tagout (LOTO) protocols are enacted before physical inspection. My responses are limited, please ask something else if you need more details."
            )
            return ChatMessage(
                role="assistant",
                content=reply,
                timestamp_utc=datetime.now(timezone.utc).isoformat()
            )
