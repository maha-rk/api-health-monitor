<h1 align="center">API Health Monitor</h1>

<p align="center">
  A full-stack observability system that tracks API health using a finite-state machine,
  generates AI-powered incident summaries, and visualises system severity as a live animated night sky.
</p>

> 🚀 **Core idea:** Instead of reacting to individual failures, this system accumulates evidence over time using a finite‑state machine, generating incidents only when system health *meaningfully changes*. The result is fewer false alerts and incidents that actually explain *why* a service degraded or recovered.

---

## ❓ Why This Exists

Most naive monitors alert on every failure. A single network blip shouldn't wake anyone up at 3am.

This system uses a **finite-state machine with hysteresis** — a service must fail *consistently* before being declared unhealthy, and must recover *consistently* before being cleared. This eliminates noise and generates incidents only when the system's health genuinely changes.

---

## 🎥 Quick Demo (30 Seconds)

1. Start backend and frontend.
2. Open the dashboard.
3. Wait ~30s to observe automatic health checks.
4. Click “Run Health Check” repeatedly on any service to force failures.
5. Observe:
   - State transitions (HEALTHY → DEGRADED → UNHEALTHY)
   - Incident history entries appearing
   - Uptime percentage changing
   - Background sky reacting to severity
6. Allow the service to recover and observe MTTR (“Resolved in Xm Ys”).

[▶ Watch demo video](screenshots/demo.mp4)

---

## 🧩 Architecture Overview

The system is organized into three intentionally simple layers, each with a single responsibility:

**1. Health Evaluation (Backend, State Layer)**  
A pure Python finite‑state machine processes raw health check results and determines the current service state (`HEALTHY`, `DEGRADED`, `UNHEALTHY`, `RECOVERING`).  
State transitions prioritize early degradation but conservative recovery to avoid alert flapping from transient failures.

**2. Incident Detection (Backend, Event Layer)**  
Incidents are generated **only when a service changes state**, not on individual check failures.  
This significantly reduces noise and allows meaningful metrics like **MTTR (Mean Time To Recovery)** to be calculated reliably on recovery.

**3. Observability UI (Frontend)**  
A Next.js dashboard consumes backend state and visualizes:
- service health and uptime
- latency trends (sparklines)
- incident history and recovery times  
An animated canvas reflects aggregate system severity, providing intuitive, at‑a‑glance situational awareness.

The frontend is a pure consumer of backend state; all health logic and decision‑making lives server‑side.

---

## 📸 Screenshots

### ✅ Healthy system
Calm baseline when all services are operating normally.

![Healthy dashboard](screenshots/dashboard-healthy.png)

---

### ⚠️ Degraded state with active incident
Partial system degradation with recovery in progress.

![Degraded dashboard](screenshots/dashboard-degraded.png)

---

### 📜 Incident history with state transitions
Incidents generated only on meaningful state changes.

![Incident history](screenshots/incident-history.png)

---

### ⏱ Recovery with MTTR calculated
Resolved incident showing Mean Time To Recovery.

![MTTR recovery](screenshots/mttr-recovery.png)

---

### 📈 Uptime and latency trends
Cumulative uptime percentage and latency history tracked over time.

![Uptime and latency](screenshots/uptime-latency.png)

---

## ⚙️ How the State Machine Works

```
HEALTHY ──(1 failure)──────────────► DEGRADED
                                         │
                              (2 consecutive failures)
                                         │
                                         ▼
HEALTHY ◄──(3 consecutive successes)── RECOVERING ◄──(1 success)── UNHEALTHY
```

**Transition rules:**
- `HEALTHY → DEGRADED` — 1 failure in rolling window
- `DEGRADED → UNHEALTHY` — 2 consecutive failures
- `DEGRADED → HEALTHY` — 0 failures in window
- `UNHEALTHY → RECOVERING` — 1 success
- `RECOVERING → HEALTHY` — 3 consecutive successes
- `RECOVERING → DEGRADED` — 1 failure (relapse)

Incidents are generated **only on state transitions** — not on individual check results.

---

## ✨ Features

- **Finite-state machine** with hysteresis — signal vs noise separation
- **Auto-polling every 30s** — checks all services in parallel, no manual intervention
- **AI incident summaries** — Llama 3.3 via Groq generates one-sentence summaries with failure context and latency data
- **Uptime % per service** — colour-coded green/yellow/red
- **Live latency sparklines** — last 10 readings rendered as SVG, colour matches health state
- **MTTR (Mean Time To Recovery)** — calculated on every resolution, shown as green badge
- **Incident count in browser tab** — `(N) API Health Monitor`
- **Real HTTP check** — GitHub API hit live, latency measured end-to-end
- **Animated night sky canvas** — severity drives sky colour, tree sway, meteor frequency

---

## 🧠 How Incidents Are Generated

```
health check result
      ↓
HealthStateMachine.record_result()
      ↓
state transition detected?
      ↓ yes
IncidentManager.record_incident()
      ├── calculate MTTR if recovery
      └── Groq/Llama generates 1-sentence summary
            (includes: service name, failure count,
             consecutive failures, avg latency, direction)
      ↓
Incident stored in memory → GET /incidents/
```

---


## 🏛️ Architecture Overview

The system is split into three clear layers:

- **Health evaluation** — A pure Python finite‑state machine processes health check results and determines service state.
- **Incident detection** — Incidents are generated only on state transitions, with MTTR calculated on recovery.
- **Observability UI** — A Next.js dashboard visualises state, trends, and incidents, with an animated canvas driven by aggregate system severity.

All backend logic is deterministic and test‑covered; the frontend is a pure consumer of backend state.

---

## 🗂 Project Structure

```
api-health-monitor/
├── backend/
│   └── app/
│       ├── api/
│       │   ├── checks.py          # POST /check/ — runs health checks, tracks uptime + latency history
│       │   ├── incidents.py       # GET /incidents/ — returns incident log
│       │   └── routes.py
│       ├── incidents/
│       │   ├── ai_client.py       # Groq/Llama AI summary generation
│       │   ├── incident_manager.py # MTTR calculation + incident storage
│       │   └── incident_model.py  # Pydantic model with mttr_seconds field
│       ├── models/
│       │   ├── check_result.py    # Pydantic v2 model
│       │   └── health_state.py    # HealthState enum
│       ├── state/
│       │   ├── health_buffer.py   # Rolling deque of check results
│       │   ├── severity.py        # 0-10 severity score
│       │   └── state_machine.py   # Core FSM — single entry point for state mutation
│       └── main.py
├── frontend/
│   └── app/
│       └── page.tsx               # Dashboard + canvas animation + sparklines
└── backend/app/tests/
    └── test_state_machine.py      # 11 deterministic FSM transition tests
```

---

## ▶️ How to Run

### Prerequisites
- Python 3.11+
- Node.js 18+
- A Groq API key (free at [console.groq.com](https://console.groq.com))

### 1. Clone and configure

```bash
git clone https://github.com/yourusername/api-health-monitor
cd api-health-monitor
```

Create `backend/.env`:
```
GROQ_API_KEY=gsk_your_key_here
```

### 2. Backend

```bash
python3 -m pip install fastapi uvicorn pydantic httpx groq python-dotenv
python3 -m uvicorn backend.app.main:app --port 8000
```

### 3. Frontend

```bash
cd frontend
npm install
npm run dev
# Open http://localhost:3000 (or 3001 if 3000 is in use)
```

---

## ✅ How to Test

```bash
python3 -m pip install pytest
python3 -m pytest backend/app/tests/test_state_machine.py -v
```

Expected output:
```
test_initial_state_is_healthy                             PASSED
test_healthy_stays_healthy_on_success                     PASSED
test_healthy_to_degraded_on_first_failure                 PASSED
test_degraded_to_unhealthy_on_two_consecutive_failures    PASSED
test_degraded_recovers_to_healthy_when_no_failures        PASSED
test_unhealthy_to_recovering_on_one_success               PASSED
test_recovering_to_healthy_on_three_consecutive_successes PASSED
test_recovering_falls_back_to_degraded_on_failure         PASSED
test_severity_is_zero_when_healthy                        PASSED
test_severity_increases_with_failures                     PASSED
test_full_cycle_healthy_to_unhealthy_to_healthy           PASSED

11 passed in 0.05s
```

---

## 📡 API Reference

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/` | Liveness check |
| `POST` | `/check/` | Run a health check for an API |
| `GET` | `/incidents/` | List all recorded incidents |
| `GET` | `/check/stats` | Uptime % and latency history per API |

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
  "severity": 0,
  "uptime_pct": 94.3,
  "latency_history": [142, 138, 201, 119, 155]
}
```

### GET /incidents/ — Response
```json
[
  {
    "timestamp": "2026-04-11T14:27:22Z",
    "api_id": "2",
    "from_state": "DEGRADED",
    "to_state": "UNHEALTHY",
    "summary": "Payments Service degraded to UNHEALTHY after 2 consecutive failures.",
    "mttr_seconds": 61.5
  }
]
```

---

## 🧰 Tech Stack

| Layer | Technology |
|-------|-----------|
| Backend | Python, FastAPI, Pydantic v2 |
| State machine | Pure Python, custom FSM |
| AI summaries | Llama 3.3 70B via Groq (free tier) |
| Frontend | Next.js 16, TypeScript, Tailwind CSS |
| Animation | HTML5 Canvas, requestAnimationFrame |
| HTTP checks | httpx (async) with timeout handling |
| Testing | pytest with unittest.mock |

---

## ⚠️ Known Limitations

- Incidents and metrics are stored in memory and reset on restart.
- Only one real external API (GitHub) is checked; others are simulated for reliability.
- No authentication or persistence layer — intentionally excluded to keep focus on observability logic.

---

## 🧩 Design Decisions

**Why a state machine instead of threshold alerts?**
Threshold alerts fire on every breach. A state machine accumulates evidence before changing state, which means fewer false positives and incidents that actually mean something.

**Why in-memory storage?**
Simplicity. The architecture is deliberately minimal — adding a database would obscure the core ideas without adding anything meaningful for a monitoring prototype. The state machine logic, incident detection, and AI integration are the interesting parts.

**Why Groq instead of a hosted LLM API?**
Free tier with no credit card required, fast inference, and Llama 3.3 70B produces summaries that are specific and useful. The prompt includes failure count, consecutive failures, latency, and service name so output is always contextually accurate.

---

## 💡 What I Learned

- How to model noisy real‑world signals using a finite‑state machine with hysteresis instead of reacting to individual events.
- Why incidents should be generated on **state transitions**, not raw failures, to avoid alert fatigue.
- How uptime and MTTR provide more meaningful reliability insight than instantaneous metrics.
- The importance of defensive error handling in polling systems so background failures never halt core functionality.
- How to integrate AI meaningfully by generating contextual explanations, not predictions.
