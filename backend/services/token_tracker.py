import threading
from datetime import datetime, timezone
from typing import Dict, Any, List
from models.schemas import TokenUsageEvent, ObservabilitySummary

# GenAILab Model Pricing per 1K Tokens in USD
MODEL_PRICING = {
    "azure/genailab-maas-gpt-4o": {"prompt": 0.005, "completion": 0.015},
    "azure/genailab-maas-gpt-4o-mini": {"prompt": 0.00015, "completion": 0.0006},
    "azure/genailab-maas-gpt-35-turbo": {"prompt": 0.0005, "completion": 0.0015},
    "azure_ai/genailab-maas-DeepSeek-R1": {"prompt": 0.002, "completion": 0.008},
    "azure_ai/genailab-maas-DeepSeek-V3-0324": {"prompt": 0.001, "completion": 0.003},
    "azure_ai/genailab-maas-Llama-3.3-70B-Instruct": {"prompt": 0.0012, "completion": 0.004},
    "azure_ai/genailab-maas-Phi-4-reasoning": {"prompt": 0.0008, "completion": 0.0025},
    "azure/genailab-maas-text-embedding-3-large": {"prompt": 0.00013, "completion": 0.0},
}

DEFAULT_BUDGET_USD = 25.00

class TokenTracker:
    def __init__(self, budget_usd: float = DEFAULT_BUDGET_USD):
        self._lock = threading.Lock()
        self.budget_usd = budget_usd
        self.events: List[TokenUsageEvent] = []

    def calculate_cost(self, model: str, prompt_tokens: int, completion_tokens: int) -> float:
        pricing = MODEL_PRICING.get(model, {"prompt": 0.002, "completion": 0.006})
        cost = (prompt_tokens / 1000.0) * pricing["prompt"] + (completion_tokens / 1000.0) * pricing["completion"]
        return round(cost, 6)

    def record_usage(self, model: str, function_name: str, prompt_tokens: int, completion_tokens: int) -> TokenUsageEvent:
        cost = self.calculate_cost(model, prompt_tokens, completion_tokens)
        event = TokenUsageEvent(
            timestamp_utc=datetime.now(timezone.utc).isoformat(),
            model=model,
            function_name=function_name,
            prompt_tokens=prompt_tokens,
            completion_tokens=completion_tokens,
            total_tokens=prompt_tokens + completion_tokens,
            cost_usd=cost
        )
        with self._lock:
            self.events.append(event)
        return event

    def get_summary(self) -> ObservabilitySummary:
        with self._lock:
            total_tokens = sum(e.total_tokens for e in self.events)
            total_cost = sum(e.cost_usd for e in self.events)
            
            breakdown: Dict[str, Dict[str, Any]] = {}
            for e in self.events:
                if e.model not in breakdown:
                    breakdown[e.model] = {
                        "calls_count": 0,
                        "prompt_tokens": 0,
                        "completion_tokens": 0,
                        "total_tokens": 0,
                        "cost_usd": 0.0,
                        "functions": set()
                    }
                breakdown[e.model]["calls_count"] += 1
                breakdown[e.model]["prompt_tokens"] += e.prompt_tokens
                breakdown[e.model]["completion_tokens"] += e.completion_tokens
                breakdown[e.model]["total_tokens"] += e.total_tokens
                breakdown[e.model]["cost_usd"] = round(breakdown[e.model]["cost_usd"] + e.cost_usd, 6)
                breakdown[e.model]["functions"].add(e.function_name)

            for m in breakdown:
                breakdown[m]["functions"] = list(breakdown[m]["functions"])

            used_pct = round((total_cost / self.budget_usd) * 100.0, 4) if self.budget_usd > 0 else 0.0
            
            return ObservabilitySummary(
                total_tokens=total_tokens,
                total_cost_usd=round(total_cost, 6),
                budget_allocated_usd=self.budget_usd,
                budget_used_percentage=used_pct,
                model_breakdown=breakdown,
                recent_events=list(reversed(self.events[-50:]))
            )

# Global singleton
token_tracker = TokenTracker()
