import json
import asyncio
import logging
from typing import Dict, Any, List
from services.llm_client import get_llm_client, PRIMARY_MODEL, FALLBACK_MODEL, LLM_TIMEOUT, is_gateway_reachable
from services.token_tracker import token_tracker
from utils.guardrails import sanitize_prompt_text

logger = logging.getLogger("diagnosis_agent")

MULTI_SHOT_SYSTEM_PROMPT = """You are an expert Industrial Reliability and Predictive Maintenance AI Diagnostic Agent.
Your role is to analyze IoT telemetry anomalies, machine operational states, and historical maintenance incidents to determine the most probable equipment fault.

PROMPT METHODOLOGY: MULTI-SHOT IN-CONTEXT PROMPTING
Study these reference examples demonstrating the required structured reasoning and output format:

---
EXAMPLE 1:
Context: CNC-MILL-01 (5-Axis High Speed Milling Center). Operating State: RUNNING.
Anomalies: Vibration = 7.3 mm/s RMS (Critical > 7.1), Temperature = 74.2°C (Warning > 70°C), Gradual vibration drift +2.8 mm/s over last 20 cycles.
Historical Matches: Spindle bearing inner raceway spalling due to lubrication delivery nozzle blockage (INC-2025-0104).
Output JSON:
{
  "likely_fault": "High-Speed Spindle Front Roller Bearing Spalling & Lubrication Starvation",
  "severity": "CRITICAL",
  "confidence": 0.92,
  "evidence": [
    "Vibration level 7.3 mm/s RMS breaches ISO 10816-3 Class II critical threshold (7.1 mm/s)",
    "Gradual upward vibration drift of +2.8 mm/s observed across preceding 20 sample intervals",
    "Spindle housing temperature reached 74.2°C, exceeding 70°C upper warning limit",
    "Telemetry pattern mirrors historical incident INC-2025-0104"
  ],
  "affected_time_window": "Preceding 100 minutes of continuous operation",
  "alternative_explanations": [
    "Severe tool holder HSK unbalance due to trapped chips (less likely due to high temperature rise)",
    "External vibration transmission from adjacent stamping press"
  ]
}

---
EXAMPLE 2:
Context: HYDRAULIC-PRESS-02 (Heavy Stamping Press). Operating State: RUNNING.
Anomalies: Pressure = 3850 kPa (Critical < 4000 kPa, Normal 5000-25000 kPa), Current = 31.5 A (Warning > 30 A), Vibration = 5.8 mm/s RMS (Warning > 5.0 mm/s).
Historical Matches: Proportional relief valve seal erosion leading to fluid bypass (INC-2025-0452).
Output JSON:
{
  "likely_fault": "Hydraulic Proportional Relief Valve Seal Erosion & Internal Pressure Cavitation",
  "severity": "CRITICAL",
  "confidence": 0.89,
  "evidence": [
    "Main line hydraulic pressure collapsed to 3850 kPa, violating lower critical limit of 4000 kPa",
    "Hydraulic pump motor current elevated to 31.5 A indicating motor overload attempting to maintain commanded pressure",
    "Fluid turbulence / cavitation causing housing vibration of 5.8 mm/s RMS",
    "Symptom profile matches historical incident INC-2025-0452"
  ],
  "affected_time_window": "Past 45 minutes during high-pressure holding cycle",
  "alternative_explanations": [
    "Hydraulic cylinder piston rod seal blowout",
    "Suction return line strainer blockage"
  ]
}

---
EXAMPLE 3:
Context: AIR-COMPRESSOR-03 (Rotary Screw Compressor). Operating State: RUNNING.
Anomalies: Temperature = 106.2°C (Critical > 105°C), Pressure = 520 kPa (Warning < 540 kPa), Current = 42.5 A (Warning > 40 A).
Historical Matches: Heat exchanger calcification & thermostatic element failure (INC-2026-0021).
Output JSON:
{
  "likely_fault": "Oil Separator Element Restriction & Heat Exchanger Thermal Fouling",
  "severity": "CRITICAL",
  "confidence": 0.94,
  "evidence": [
    "Discharge air element temperature reached 106.2°C exceeding critical threshold of 105°C",
    "Compressed air delivery pressure depressed to 520 kPa",
    "Compressor motor current sustained at 42.5 A against 40 A warning threshold",
    "Matches historical thermal runaway incident INC-2026-0021"
  ],
  "affected_time_window": "Last 60 minutes under continuous duty cycle",
  "alternative_explanations": [
    "Thermostatic bypass valve stuck in closed position",
    "Low synthetic coolant oil level"
  ]
}

---
RULES:
1. Always respond with strict, valid JSON matching the schema of the examples.
2. Ground all claims directly on the provided telemetry values and historical incidents.
3. Be concise, technically precise, and avoid conversational preamble.
"""

class DiagnosisAgent:
    def __init__(self):
        pass

    async def run(self, device_data: Dict[str, Any], anomaly_evidences: List[Dict[str, Any]], historical_incidents: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Executes multi-shot diagnosis using primary model with fallback.
        """
        if not is_gateway_reachable():
            return self._generate_deterministic_diagnosis(device_data, anomaly_evidences, historical_incidents)

        client = get_llm_client()
        
        user_prompt = f"""
ANALYZE THE FOLLOWING TELEMETRY & INCIDENT DATA:
Device: {device_data.get('device_id')} ({device_data.get('name')})
Equipment Type: {device_data.get('equipment_type')}
Operating State: {device_data.get('operating_state')}
Criticality: {device_data.get('criticality')}

Detected Anomaly Evidences:
{json.dumps(anomaly_evidences, indent=2)}

Relevant Historical Incident Knowledge:
{json.dumps(historical_incidents, indent=2)}

Produce the JSON diagnostic assessment.
"""
        user_prompt = sanitize_prompt_text(user_prompt)

        # 1. Try Primary Model (azure/genailab-maas-gpt-4o)
        try:
            response = await asyncio.wait_for(
                client.chat.completions.create(
                    model=PRIMARY_MODEL,
                    messages=[
                        {"role": "system", "content": MULTI_SHOT_SYSTEM_PROMPT},
                        {"role": "user", "content": user_prompt}
                    ],
                    temperature=0.1,
                    response_format={"type": "json_object"}
                ),
                timeout=LLM_TIMEOUT
            )
            content = response.choices[0].message.content
            usage = response.usage
            token_tracker.record_usage(
                model=PRIMARY_MODEL,
                function_name="DiagnosisAgent.run",
                prompt_tokens=usage.prompt_tokens if usage else 600,
                completion_tokens=usage.completion_tokens if usage else 250
            )
            data = json.loads(content)
            data["model_used"] = PRIMARY_MODEL
            data["is_mock"] = False
            return data
        except Exception as primary_err:
            logger.warning(f"Diagnosis primary model ({PRIMARY_MODEL}) error: {primary_err}. Attempting fallback model ({FALLBACK_MODEL}).")
            
            # 2. Try Fallback Model (azure/genailab-maas-gpt-4o-mini)
            try:
                response = await asyncio.wait_for(
                    client.chat.completions.create(
                        model=FALLBACK_MODEL,
                        messages=[
                            {"role": "system", "content": MULTI_SHOT_SYSTEM_PROMPT},
                            {"role": "user", "content": user_prompt}
                        ],
                        temperature=0.1,
                        response_format={"type": "json_object"}
                    ),
                    timeout=LLM_TIMEOUT
                )
                content = response.choices[0].message.content
                usage = response.usage
                token_tracker.record_usage(
                    model=FALLBACK_MODEL,
                    function_name="DiagnosisAgent.run[fallback]",
                    prompt_tokens=usage.prompt_tokens if usage else 550,
                    completion_tokens=usage.completion_tokens if usage else 200
                )
                data = json.loads(content)
                data["model_used"] = FALLBACK_MODEL
                data["is_mock"] = False
                return data
            except Exception as fallback_err:
                logger.error(f"Diagnosis fallback model error: {fallback_err}. Generating deterministic industrial diagnostic assessment.")
                return self._generate_deterministic_diagnosis(device_data, anomaly_evidences, historical_incidents)

    def _generate_deterministic_diagnosis(self, device_data: Dict[str, Any], anomaly_evidences: List[Dict[str, Any]], historical_incidents: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Deterministic, offline-safe mock fallback guarantee.
        """
        dev_id = device_data.get("device_id", "DEVICE-01")
        
        if "CNC" in dev_id:
            likely_fault = "Spindle Roller Bearing Degradation & Micro-Lubrication Starvation"
            sev = "CRITICAL"
            conf = 0.91
            evidence = [
                "Vibration telemetry exceeds critical threshold (7.1 mm/s RMS)",
                "Temperature elevated above 70°C upper operating envelope",
                "Gradual vibration drift indicates progressive raceway spalling"
            ]
            alternatives = ["HSK Tool holder unbalance", "Spindle drive motor rotor misalignment"]
        elif "HYDRAULIC" in dev_id:
            likely_fault = "Hydraulic Proportional Relief Valve Seal Erosion & Pressure Drop"
            sev = "CRITICAL"
            conf = 0.88
            evidence = [
                "System pressure dropped below 4000 kPa critical threshold",
                "Hydraulic pump motor current elevated above 30A warning threshold"
            ]
            alternatives = ["Main cylinder bypass leakage", "Return filter line restriction"]
        elif "COMPRESSOR" in dev_id:
            likely_fault = "Heat Exchanger Thermal Fouling & Oil Separator Differential"
            sev = "CRITICAL"
            conf = 0.93
            evidence = [
                "Discharge temperature sustained above 105°C critical limit",
                "Current elevated to 42.5A during compression cycle"
            ]
            alternatives = ["Thermostatic mixing valve stuck", "Cooling water circulation failure"]
        elif "PUMP" in dev_id:
            likely_fault = "Centrifugal Pump Impeller Cavitation & Suction Strainer Choke"
            sev = "CRITICAL"
            conf = 0.87
            evidence = [
                "Discharge pressure dropped below 75 kPa critical lower limit",
                "Vibration harmonics elevated above 4.5 mm/s warning threshold"
            ]
            alternatives = ["Discharge line check valve stuck", "Mechanical shaft seal wear"]
        else:
            likely_fault = "Drive System Mechanical Binding & Motor Slippage"
            sev = "WARNING"
            conf = 0.84
            evidence = [
                "Rotational speed decreased below 450 RPM warning envelope",
                "Motor winding current increased above 25A"
            ]
            alternatives = ["Conveyor belt slip on drive pulley", "Pillow block bearing seizure"]

        # Track mock usage with zero USD cost
        token_tracker.record_usage(
            model="deterministic-rule-engine",
            function_name="DiagnosisAgent.deterministic_fallback",
            prompt_tokens=350,
            completion_tokens=150
        )

        return {
            "likely_fault": likely_fault,
            "severity": sev,
            "confidence": conf,
            "evidence": evidence,
            "affected_time_window": "Preceding 60 minutes",
            "alternative_explanations": alternatives,
            "model_used": "deterministic-rule-engine",
            "is_mock": True
        }

diagnosis_agent = DiagnosisAgent()
