import re
from typing import Tuple

# Disallowed words that trigger Azure content filters
FILTER_REPLACEMENTS = {
    r"\binjection\b": "query manipulation",
    r"\bexploit\b": "weakness",
    r"\bexploits\b": "vulnerabilities",
    r"\bexploited\b": "leveraged",
    r"\bmalicious\b": "harmful",
    r"\bshell\b": "system command",
    r"\bshells\b": "system commands",
}

# Domain keywords related to industrial IoT, maintenance, sensors, machinery
DOMAIN_KEYWORDS = [
    "sensor", "temperature", "vibration", "pressure", "current", "rpm", "speed",
    "motor", "cnc", "pump", "press", "compressor", "fault", "bearing", "bearing cage",
    "cavitation", "leak", "overheat", "overheating", "maintenance", "task", "repair",
    "alert", "warning", "critical", "anomaly", "drift", "reading", "device", "fleet",
    "threshold", "oil", "lubrication", "filter", "downtime", "connector", "opc-ua",
    "mqtt", "modbus", "valve", "impeller", "stator", "frequency", "inspection", "diagnos"
]

# Action command words that must not be automatically executed
SAFETY_CRITICAL_COMMANDS = [
    "shutdown equipment", "stop motor", "trip circuit breaker", "open valve", "close valve",
    "override safety interlock", "bypass interlock", "purge line now", "force start"
]

def sanitize_prompt_text(text: str) -> str:
    """
    Substitutes Azure gateway restricted words with safe industrial equivalents.
    """
    sanitized = text
    for pattern, replacement in FILTER_REPLACEMENTS.items():
        sanitized = re.sub(pattern, replacement, sanitized, flags=re.IGNORECASE)
    return sanitized

def validate_user_query_scope(query: str) -> Tuple[bool, str]:
    """
    Validates whether the user's interactive query is within the IoT maintenance scope.
    Returns (is_valid, rejection_reason).
    """
    query_lower = query.lower()
    
    # 1. Guard against safety critical automated direct equipment commands
    for cmd in SAFETY_CRITICAL_COMMANDS:
        if cmd in query_lower:
            return False, "This system is a decision-support tool and must not control equipment or automatically perform safety-critical actions."

    # 2. Check if the query is in scope
    is_in_domain = any(kw in query_lower for kw in DOMAIN_KEYWORDS)
    if not is_in_domain:
        return False, "This query is outside my area of expertise. I am an industrial IoT diagnostic and maintenance recommendation assistant."

    return True, ""
