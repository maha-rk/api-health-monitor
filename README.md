# API Health Monitor

A full-stack observability system that tracks the health of APIs using a finite-state machine, generates AI-powered incident summaries, and visualises system severity as a real-time animated night sky.

---

## What It Does

- Monitors multiple APIs by periodically running health checks (HTTP or simulated)
- Models each API's health using a **finite-state machine** with four states: `HEALTHY → DEGRADED → UNHEALTHY → RECOVERING → HEALTHY`
- Generates **incidents automatically** — only when state actually changes, not on every failure
- Summarises each incident in plain English using **Claude AI**
- Renders a **live canvas background** that shifts from blue-black (healthy) to red-black (critical) based on aggregate system severity
- Auto-checks every 30 seconds with no manual intervention needed

---

## Why a State Machine?

Most naive monitors alert on every failure. This creates noise — a single blip shouldn't page anyone.

The state machine introduces **hysteresis**: a service must fail consistently before being marked unhealthy, and must recover consistently before being marked healthy again. This means:

- One failure → `DEGRADED` (warning, not critical)
- Two consecutive failures from `DEGRADED` → `UNHEALTHY` (incident created)
- One success from `UNHEALTHY` → `RECOVERING` (cautious)
- Three consecutive successes from `RECOVERING` → `HEALTHY` (resolved)

Incidents are only generated on **state transitions**, not on individual check results.

---

## How Incidents Are Generated

```
health check result
      ↓
HealthStateMachine.record_result()
      ↓
state transition detected?
      ↓ yes
IncidentManager.record_incident()
      ↓
Claude AI generates 1-sentence summary
      ↓
Incident stored in memory, exposed via GET /incidents/
```

---

## Project Structure

```
api-health-monitor/
├── backend/
│   └── app/
│       ├── api/
│       │   ├── checks.py          # POST /check/ endpoint
│       │   ├── incidents.py       # GET /incidents/ endpoint
│       │   └── routes.py
│       ├── incidents/
│       │   ├── ai_client.py       # Claude AI summary generation
│       │   ├── incident_manager.py
│       │   └── incident_model.py
│       ├── models/
│       │   ├── check_result.py    # Pydantic model
│       │   └── health_state.py    # HealthState enum
│       ├── state/
│       │   ├── health_buffer.py   # Rolling window of results
│       │   ├── severity.py        # Severity score calculation
│       │   └── state_machine.py   # Core FSM logic
│       └── main.py
└── frontend/
    └── app/
        └── page.tsx               # Dashboard UI + canvas animation
```

---

## How to Run

### Prerequisites
- Python 3.11+
- Node.js 18+
- An Anthropic API key

### Backend

```bash
# From project root
cd ~/Desktop/api-health-monitor

# Set your API key
export ANTHROPIC_API_KEY=your_key_here

# Install dependencies
pip install fastapi uvicorn pydantic httpx anthropic --break-system-packages

# Start the server
python3 -m uvicorn backend.app.main:app --reload --port 8000
```

### Frontend

```bash
cd frontend
npm install
npm run dev
# Open http://localhost:3001
```

---

## How to Test

```bash
# From project root
pip install pytest --break-system-packages
pytest backend/app/tests/test_state_machine.py -v
```

Expected output:
```
test_initial_state_is_healthy                          PASSED
test_healthy_to_degraded_on_first_failure              PASSED
test_healthy_stays_healthy_on_success                  PASSED
test_degraded_to_unhealthy_on_two_consecutive_failures PASSED
test_degraded_recovers_to_healthy_when_no_failures     PASSED
test_unhealthy_to_recovering_on_one_success            PASSED
test_recovering_to_healthy_on_three_consecutive_successes PASSED
test_recovering_falls_back_to_degraded_on_failure      PASSED
test_severity_is_zero_when_healthy                     PASSED
test_severity_increases_with_failures                  PASSED
test_full_cycle_healthy_to_unhealthy_to_healthy        PASSED
```

---

## API Reference

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/` | Health check |
| `POST` | `/check/` | Run a health check for an API |
| `GET` | `/incidents/` | List all recorded incidents |

### POST /check/ — Request
```json
{ "api_id": "1" }
```

### POST /check/ — Response
```json
{
  "api_id": "1",
  "success": true,
  "latency_ms": 142,
  "status_code": 200,
  "state": "HEALTHY",
  "severity": 0
}
```

---

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Backend | Python, FastAPI, Pydantic v2 |
| State machine | Pure Python, custom FSM |
| AI summaries | Anthropic Claude (Haiku) |
| Frontend | Next.js, TypeScript, Tailwind CSS |
| Animation | HTML5 Canvas, requestAnimationFrame |
| HTTP checks | httpx (async) |