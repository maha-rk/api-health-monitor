import os
from groq import Groq

client = Groq(api_key=os.environ.get("GROQ_API_KEY"))


def generate_incident_summary(
    from_state: str,
    to_state: str,
    recent_results: list[bool],
    avg_latency_ms: float | None = None,
    api_name: str | None = None,
) -> str:
    """
    Generate a concise, context-aware incident summary using Groq (free tier).
    Keeps output to 1 sentence maximum.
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

    degrading = to_state in ("DEGRADED", "UNHEALTHY")
    service_str = f"'{api_name}'" if api_name else "the service"
    latency_str = f"{int(avg_latency_ms)}ms" if avg_latency_ms else "unknown"

    if degrading:
        direction = f"degrading from {from_state} to {to_state}"
    else:
        direction = f"recovering from {from_state} to {to_state}"

    prompt = f"""You are a terse site reliability engineer writing incident notes.

A health state transition just occurred for {service_str}: {direction}.

Context:
- Recent checks: {failure_count} failure(s) and {success_count} success(es) out of {total}
- Consecutive failures at end of window: {consecutive_failures}
- Average latency: {latency_str}

Write ONE sentence (max 20 words) summarising what happened.
Be specific. Do not say "the system". Use active, direct language.
Do not start with "I". Return only the sentence, nothing else."""

    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[{"role": "user", "content": prompt}],
        max_tokens=60,
        temperature=0.3,
    )

    return response.choices[0].message.content.strip()