import json
import asyncio
import logging
from typing import Dict, Any, List
from services.llm_client import get_llm_client, PRIMARY_MODEL, FALLBACK_MODEL, LLM_TIMEOUT, is_gateway_reachable
from services.token_tracker import token_tracker
from utils.guardrails import sanitize_prompt_text

logger = logging.getLogger("recommendation_agent")

RECOMMENDATION_SYSTEM_PROMPT = """You are an expert Industrial Maintenance Action & Plant Safety Specialist AI.
Given a machine diagnostic assessment, generate actionable inspection/repair tasks and safety lock-out procedures.

PROMPT METHODOLOGY: MULTI-SHOT IN-CONTEXT PROMPTING

---
EXAMPLE:
Diagnosis: High-Speed Spindle Roller Bearing Spalling (CNC-MILL-01)
Severity: CRITICAL
Output JSON:
{
  "recommended_actions": [
    {
      "action": "Perform acoustic ultrasound lubrication check on front spindle bearing housing",
      "priority": "CRITICAL",
      "rationale": "Confirms presence of metal-on-metal raceway impact versus lubrication starvation",
      "safety_note": "Ensure spindle is brought to 0 RPM and e-stop engaged before mounting magnetic sensor probe"
    },
    {
      "action": "Inspect micro-lubrication metering nozzle and clear particulate blockages",
      "priority": "HIGH",
      "rationale": "Prevents catastrophic seizure of the ceramic hybrid ball set",
      "safety_note": "Depressurize pneumatic oil delivery accumulator prior to loosening tubing fittings"
    },
    {
      "action": "Schedule spindle cartridge bearing replacement during next changeover window",
      "priority": "HIGH",
      "rationale": "Permanently eliminates risk of catastrophic spindle seizure and tooling damage",
      "safety_note": "Adhere strictly to Lockout/Tagout (LOTO) OSHA Standard 1910.147"
    }
  ],
  "safety_notes": [
    "Lockout/Tagout (LOTO) main 480V breaker before opening spindle enclosure.",
    "Allow spindle cooling fluid circuit to depressurize before disconnecting lines.",
    "Wear cut-resistant gloves when handling spindle tooling and collets."
  ],
  "needs_human_review": true
}

---
RULES:
1. Always output strict JSON matching the schema above.
2. Every recommendation must be actionable with Priority, Rationale, and Safety Note.
3. 'needs_human_review' must always be true (AI output is advisory).
"""

class RecommendationAgent:
    def __init__(self):
        pass

    async def run(self, device_data: Dict[str, Any], diagnosis_data: Dict[str, Any]) -> Dict[str, Any]:
        if not is_gateway_reachable():
            return self._generate_deterministic_recommendations(device_data, diagnosis_data)

        client = get_llm_client()
        user_prompt = f"""
DIAGNOSIS TO GENERATE RECOMMENDATIONS FOR:
Device: {device_data.get('device_id')} ({device_data.get('name')})
Likely Fault: {diagnosis_data.get('likely_fault')}
Severity: {diagnosis_data.get('severity')}
Evidence: {json.dumps(diagnosis_data.get('evidence', []))}

Generate the structured actionable recommendations and safety procedures in JSON.
"""
        user_prompt = sanitize_prompt_text(user_prompt)

        # 1. Primary Model
        try:
            response = await asyncio.wait_for(
                client.chat.completions.create(
                    model=PRIMARY_MODEL,
                    messages=[
                        {"role": "system", "content": RECOMMENDATION_SYSTEM_PROMPT},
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
                function_name="RecommendationAgent.run",
                prompt_tokens=usage.prompt_tokens if usage else 500,
                completion_tokens=usage.completion_tokens if usage else 300
            )
            return json.loads(content)
        except Exception as primary_err:
            logger.warning(f"Recommendation primary model error: {primary_err}. Trying fallback {FALLBACK_MODEL}.")
            
            # 2. Fallback Model
            try:
                response = await asyncio.wait_for(
                    client.chat.completions.create(
                        model=FALLBACK_MODEL,
                        messages=[
                            {"role": "system", "content": RECOMMENDATION_SYSTEM_PROMPT},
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
                    function_name="RecommendationAgent.run[fallback]",
                    prompt_tokens=usage.prompt_tokens if usage else 450,
                    completion_tokens=usage.completion_tokens if usage else 250
                )
                return json.loads(content)
            except Exception as fallback_err:
                logger.error(f"Recommendation fallback error: {fallback_err}. Using deterministic recommendation set.")
                return self._generate_deterministic_recommendations(device_data, diagnosis_data)

    def _generate_deterministic_recommendations(self, device_data: Dict[str, Any], diagnosis_data: Dict[str, Any]) -> Dict[str, Any]:
        dev_id = device_data.get("device_id", "DEV")
        
        if "CNC" in dev_id:
            actions = [
                {
                    "action": "Perform acoustic ultrasound lubrication check on spindle cartridge",
                    "priority": "CRITICAL",
                    "rationale": "Verifies bearing roller surface micro-pitting and oil film thickness",
                    "safety_note": "De-energize spindle drive before mounting acoustic sensor"
                },
                {
                    "action": "Inspect micro-lubrication metering nozzle and purge air lines",
                    "priority": "HIGH",
                    "rationale": "Restores required micro-droplet oil delivery to ceramic hybrid bearings",
                    "safety_note": "Depressurize pneumatic oil delivery manifold before loosening fittings"
                }
            ]
            safety = [
                "Strict OSHA LOTO protocol required on 480V main bus",
                "Allow spindle chiller jacket to cool before line disconnection"
            ]
        elif "HYDRAULIC" in dev_id:
            actions = [
                {
                    "action": "Inspect proportional pressure relief valve spool and valve seat for wire drawing",
                    "priority": "CRITICAL",
                    "rationale": "Restores system clamping pressure above 5000 kPa baseline",
                    "safety_note": "Relieve stored accumulator pressure completely prior to valve removal"
                },
                {
                    "action": "Extract 500mL fluid sample for ISO 4406 cleanliness particle count",
                    "priority": "MEDIUM",
                    "rationale": "Ensures fluid degradation did not contaminate downstream servo valves",
                    "safety_note": "Wear nitrile chemical safety gloves and eye protection"
                }
            ]
            safety = [
                "De-energize 100-ton hydraulic ram mechanical locking pins",
                "Bleed all hydraulic accumulators to 0 bar gauge"
            ]
        elif "COMPRESSOR" in dev_id:
            actions = [
                {
                    "action": "Inspect and replace air/oil separator filter element",
                    "priority": "CRITICAL",
                    "rationale": "Relieves thermal blockage and eliminates compressed air restriction",
                    "safety_note": "Verify internal receiver tank pressure is at 0 PSI before unbolting separator lid"
                },
                {
                    "action": "Flush aftercooler heat exchanger tube bundle with descaling chemical",
                    "priority": "HIGH",
                    "rationale": "Restores heat rejection efficiency and lowers discharge air temp below 90°C",
                    "safety_note": "Neutralize and flush wastewater in accordance with environmental standards"
                }
            ]
            safety = [
                "Lockout electrical disconnect switch",
                "Depressurize all receiver tanks and safety relief valves"
            ]
        else:
            actions = [
                {
                    "action": "Perform mechanical alignment and tension check on drive transmission",
                    "priority": "HIGH",
                    "rationale": "Eliminates mechanical slip and normalizes drive current",
                    "safety_note": "Lock out drive motor controller before tensioning belts"
                }
            ]
            safety = [
                "Apply lockout padlock and tag on main breaker",
                "Verify zero motion state with mechanical wheel chock"
            ]

        token_tracker.record_usage(
            model="deterministic-rule-engine",
            function_name="RecommendationAgent.deterministic_fallback",
            prompt_tokens=250,
            completion_tokens=150
        )

        return {
            "recommended_actions": actions,
            "safety_notes": safety,
            "needs_human_review": True
        }

recommendation_agent = RecommendationAgent()
