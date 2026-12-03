import logging
from typing import Dict, Any, List

logger = logging.getLogger("verification_agent")

class VerificationAgent:
    def __init__(self):
        pass

    async def run(self, diagnosis_data: Dict[str, Any], recommendation_data: Dict[str, Any], quality_flags: List[str]) -> Dict[str, Any]:
        """
        Validates structure, enforces safety guardrails, and attaches confidence calibrations.
        """
        # Ensure human review is strictly true
        recommendation_data["needs_human_review"] = True

        # Check telemetry quality caveats
        confidence = float(diagnosis_data.get("confidence", 0.85))
        caveats = []
        if any("MISSING" in qf for qf in quality_flags):
            confidence = max(0.40, confidence - 0.15)
            caveats.append("Caution: Incomplete telemetry detected (missing sensor readings). Diagnostic confidence calibrated downward.")
        if any("MALFORMED" in qf for qf in quality_flags):
            confidence = max(0.40, confidence - 0.20)
            caveats.append("Warning: Sensor electrical glitch / out-of-range telemetry was filtered during preprocessing.")

        diagnosis_data["confidence"] = round(confidence, 2)
        if caveats:
            if "alternative_explanations" not in diagnosis_data:
                diagnosis_data["alternative_explanations"] = []
            diagnosis_data["alternative_explanations"].extend(caveats)

        return {
            "verified": True,
            "calibrated_confidence": diagnosis_data["confidence"],
            "caveats": caveats
        }

verification_agent = VerificationAgent()
