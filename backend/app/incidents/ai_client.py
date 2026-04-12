import os
from typing import List, Optional


def generate_incident_summary(
    from_state: str,
    to_state: str,
    recent_results: List[bool],
    avg_latency_ms: Optional[float] = None,
    api_name: Optional[str] = None,
) -> str:
    """
    Generate a concise, context-aware incident summary.

    This function must NEVER raise or block.
    If the LLM is unavailable, a deterministic fallback is returned.
    """

    failure_count = sum(1 for r in recent_results if not r)
    success_count = len(recent_results) - failure_count
    total = len(recent_results)

    consecutive_failures = 0
    for r in reversed(recent_results):
        if not r:
            consecutive_failures += 1
        else:
            break

    service = api_name or "Service"
    latency_str = f"{int(avg_latency_ms)}ms" if avg_latency_ms is not None else "unknown latency"

    direction = (
        f"degrading from {from_state} to {to_state}"
        if to_state in ("DEGRADED", "UNHEALTHY")
        else f"recovering from {from_state} to {to_state}"
    )

    try:
        from groq import Groq

        api_key = os.environ.get("GROQ_API_KEY")
        if not api_key:
            raise RuntimeError("GROQ_API_KEY not set")

        client = Groq(api_key=api_key)

        prompt = f"""You are a terse site reliability engineer writing incident notes.

A health state transition just occurred for '{service}', {direction}.

Context:
- Recent checks: {failure_count} failure(s) and {success_count} success(es) out of {total}
- Consecutive failures at end of window: {consecutive_failures}
- Average latency: {latency_str}

Write ONE sentence (max 20 words).
Be specific. Do not say "the system". Use direct, active language.
Return ONLY the sentence.
"""

        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[{"role": "user", "content": prompt}],
            max_tokens=60,
            temperature=0.3,
        )

        return response.choices[0].message.content.strip()

    except Exception:
        latency_note = f", avg latency {int(avg_latency_ms)}ms" if avg_latency_ms is not None else ""
        return f"{service} transitioned {from_state} → {to_state}. {failure_count} recent failure(s){latency_note}."
