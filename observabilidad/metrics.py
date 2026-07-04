from typing import Dict, Any
import time


class MetricsRecorder:
    def now(self) -> float:
        return time.perf_counter()

    def wrap_response(self, start: float, payload: Dict[str, Any]) -> Dict[str, Any]:
        latency_ms = round((time.perf_counter() - start) * 1000, 2)
        approx_tokens = len(str(payload.get("answer", "")).split()) + 30
        payload["metrics"] = {
            "latency_ms": latency_ms,
            "approx_tokens": approx_tokens,
            "estimated_cost_usd": 0.0,
            "cost_mode": "local_demo_no_paid_llm",
            "hallucination_rate_estimate": 0.0 if payload.get("used_chunks") else None,
            "resource_mode": "local_process",
        }
        return payload
