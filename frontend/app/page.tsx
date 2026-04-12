"use client";

import { motion } from "framer-motion";
import { useEffect, useRef, useState, useCallback } from "react";

/* =======================
   TYPES & CONSTANTS (module-level)
======================= */

type HealthState = "HEALTHY" | "DEGRADED" | "UNHEALTHY" | "RECOVERING";

const initialApis = [
  { id: 1, name: "GitHub API", latency: null as number | null, state: "HEALTHY" as HealthState, uptime: 100, history: [] as number[] },
  { id: 2, name: "Payments Service", latency: null as number | null, state: "HEALTHY" as HealthState, uptime: 100, history: [] as number[] },
  { id: 3, name: "Auth Service", latency: null as number | null, state: "HEALTHY" as HealthState, uptime: 100, history: [] as number[] },
];

// Incident type
interface Incident {
  timestamp: string;
  api_id: string;
  from_state: string;
  to_state: string;
  summary: string;
  mttr_seconds: number | null;
}

// Map api_id → display name for incident panel
const apiNames: Record<string, string> = {
  "1": "GitHub API",
  "2": "Payments Service",
  "3": "Auth Service",
};

const stateGradients: Record<HealthState, string> = {
  HEALTHY: "from-green-400 to-green-600",
  DEGRADED: "from-yellow-400 to-yellow-600",
  UNHEALTHY: "from-red-400 to-red-600",
  RECOVERING: "from-blue-400 to-blue-600",
};

const stateSeverity: Record<HealthState, number> = {
  HEALTHY: 0,
  RECOVERING: 3,
  DEGRADED: 6,
  UNHEALTHY: 10,
};

/* =======================
   CANVAS NIGHT SCENE
======================= */

interface Star {
  x: number; y: number; r: number;
  a: number; phase: number; da: number;
}

interface Meteor {
  x: number; y: number; vx: number; vy: number;
  len: number; alpha: number;
}

interface Firefly {
  x: number; y: number; vx: number; vy: number;
  r: number; a: number; phase: number;
}

interface Tree {
  baseX: number; baseY: number; trunk: number;
  height: number; layers: number;
  phase: number; speed: number; amp: number;
}

function NightCanvas({ severityRef }: { severityRef: React.MutableRefObject<number> }) {
  const canvasRef = useRef<HTMLCanvasElement>(null);
  const starsRef = useRef<Star[]>([]);
  const meteorsRef = useRef<Meteor[]>([]);
  const firefliesRef = useRef<Firefly[]>([]);
  const treesRef = useRef<Tree[]>([]);
  const tRef = useRef(0);
  const auroraOffRef = useRef(0);
  const rafRef = useRef<number>(0);
  // severityRef is passed in from Dashboard and written by the LERP loop directly

  const buildTrees = useCallback((W: number, H: number) => {
    const make = (baseX: number, baseY: number): Tree => ({
      baseX, baseY,
      trunk: 12 + Math.random() * 8,
      height: 130 + Math.random() * 90,
      layers: 6 + Math.floor(Math.random() * 3),
      phase: Math.random() * Math.PI * 2,
      speed: 0.4 + Math.random() * 0.5,
      amp: 0.030 + Math.random() * 0.018,
    });
    const ys = H * 0.78;
    treesRef.current = [
      ...Array.from({ length: 8 }, (_, i) => make(W * (0.01 + i * 0.038), ys - Math.random() * 35)),
      ...Array.from({ length: 8 }, (_, i) => make(W * (0.99 - i * 0.038), ys - Math.random() * 35)),
    ];
  }, []);

  useEffect(() => {
    const canvas = canvasRef.current;
    if (!canvas) return;
    const ctx = canvas.getContext("2d")!;

    const initStars = (W: number, H: number) => {
      starsRef.current = Array.from({ length: 340 }, () => ({
        x: Math.random() * W,
        y: Math.random() * H * 0.74,
        r: 0.4 + Math.random() * 1.5,
        a: Math.random(),
        phase: Math.random() * Math.PI * 2,
        da: 0.003 + Math.random() * 0.007,
      }));
    };

    const initFireflies = (W: number, H: number) => {
      firefliesRef.current = Array.from({ length: 30 }, () => ({
        x: Math.random() * W,
        y: H * 0.70 + Math.random() * H * 0.25,
        vx: (Math.random() - 0.5) * 0.5,
        vy: (Math.random() - 0.5) * 0.35,
        r: 0.8 + Math.random() * 1.2,
        a: Math.random(),
        phase: Math.random() * Math.PI * 2,
      }));
    };

    const spawnMeteor = () => {
      const W = canvas.width;
      meteorsRef.current.push({
        x: Math.random() * W * 0.65,
        y: 0,
        vx: 6 + Math.random() * 6,
        vy: 3 + Math.random() * 3.5,
        len: 120 + Math.random() * 200,
        alpha: 1,
      });
    };

    const resize = () => {
      const W = canvas.width = window.innerWidth;
      const H = canvas.height = window.innerHeight;
      initStars(W, H);
      initFireflies(W, H);
      buildTrees(W, H);
    };

    resize();
    window.addEventListener("resize", resize);

    let meteorTimer: ReturnType<typeof setTimeout> | undefined;
    const scheduleMeteor = () => {
      const interval = Math.max(12000 - severityRef.current * 900, 3500);
      meteorTimer = setTimeout(() => {
        spawnMeteor();
        scheduleMeteor();
      }, interval + Math.random() * 3000);
    };
    spawnMeteor();
    scheduleMeteor();

    const drawSky = (W: number, H: number) => {
      const sev = severityRef.current;
      // sev 0: deep blue-black. sev 10: deep red-black. gentle smooth shift.
      const redTint = Math.floor(sev * 10);
      const greenTint = Math.floor(sev * 2);
      const blueBase = Math.max(4, 22 - Math.floor(sev * 1.8));
      const g = ctx.createLinearGradient(0, 0, 0, H);
      g.addColorStop(0, `rgb(${2 + redTint},${4 + greenTint},${blueBase})`);
      g.addColorStop(0.45, `rgb(${2 + redTint},${4 + greenTint},${blueBase + 12})`);
      g.addColorStop(0.75, "#030918");
      g.addColorStop(1, "#000008");
      ctx.fillStyle = g;
      ctx.fillRect(0, 0, W, H);
    };

    const drawAurora = (W: number, H: number, t: number) => {
      auroraOffRef.current += 0.003;
      const ao = auroraOffRef.current;
      const layers = [
        ["rgba(56,189,248,0)", "rgba(56,189,248,.08)", "rgba(99,102,241,.05)", "rgba(56,189,248,0)"],
        ["rgba(99,102,241,0)", "rgba(99,102,241,.07)", "rgba(168,85,247,.05)", "rgba(99,102,241,0)"],
        ["rgba(20,184,166,0)", "rgba(20,184,166,.06)", "rgba(56,189,248,.04)", "rgba(20,184,166,0)"],
      ];
      layers.forEach((cols, l) => {
        const g = ctx.createLinearGradient(0, H * 0.08, 0, H * 0.48);
        cols.forEach((c, i) => g.addColorStop(i / 3, c));
        ctx.save();
        ctx.globalAlpha = 0.5 + Math.sin(t * 0.5 + l * 2) * 0.3;
        ctx.beginPath();
        ctx.moveTo(0, H * 0.1);
        for (let x = 0; x <= W; x += 25) {
          const y = H * 0.22 + Math.sin(x / W * Math.PI * 3 + ao + l * 1.1) * 45
            + Math.sin(x / W * Math.PI * 7 + ao * 0.7) * 20;
          ctx.lineTo(x, y);
        }
        ctx.lineTo(W, H * 0.04);
        ctx.lineTo(0, H * 0.04);
        ctx.closePath();
        ctx.fillStyle = g;
        ctx.fill();
        ctx.restore();
      });
    };

    const drawStars = () => {
      starsRef.current.forEach(s => {
        s.phase += s.da;
        const a = 0.3 + 0.7 * (0.5 + 0.5 * Math.sin(s.phase));
        ctx.beginPath();
        ctx.arc(s.x, s.y, s.r, 0, Math.PI * 2);
        ctx.fillStyle = `rgba(255,255,255,${a})`;
        ctx.fill();
      });
    };

    const drawMeteors = () => {
      meteorsRef.current = meteorsRef.current.filter(m => m.alpha > 0);
      meteorsRef.current.forEach(m => {
        m.x += m.vx; m.y += m.vy; m.alpha -= 0.011;
        const angle = Math.atan2(m.vy, m.vx);
        const ex = m.x - Math.cos(angle) * m.len;
        const ey = m.y - Math.sin(angle) * m.len;
        const g = ctx.createLinearGradient(ex, ey, m.x, m.y);
        g.addColorStop(0, "rgba(255,255,255,0)");
        g.addColorStop(0.65, `rgba(200,230,255,${m.alpha * 0.5})`);
        g.addColorStop(1, `rgba(255,255,255,${m.alpha})`);
        ctx.beginPath();
        ctx.moveTo(ex, ey);
        ctx.lineTo(m.x, m.y);
        ctx.strokeStyle = g;
        ctx.lineWidth = 1.8;
        ctx.stroke();
        ctx.beginPath();
        ctx.arc(m.x, m.y, 2, 0, Math.PI * 2);
        ctx.fillStyle = `rgba(255,255,255,${m.alpha})`;
        ctx.fill();
      });
    };

    const drawFireflies = (W: number, H: number, t: number) => {
      firefliesRef.current.forEach(f => {
        f.x += f.vx + Math.sin(t * 0.8 + f.phase) * 0.35;
        f.y += f.vy + Math.cos(t * 0.6 + f.phase) * 0.25;
        f.phase += 0.02;
        if (f.x < 0) f.x = W;
        if (f.x > W) f.x = 0;
        if (f.y < H * 0.65 || f.y > H) f.vy *= -1;
        const a = 0.3 + 0.7 * (0.5 + 0.5 * Math.sin(t * 2.5 + f.phase));
        const g = ctx.createRadialGradient(f.x, f.y, 0, f.x, f.y, f.r * 7);
        g.addColorStop(0, `rgba(253,224,71,${a})`);
        g.addColorStop(0.4, `rgba(253,224,71,${a * 0.35})`);
        g.addColorStop(1, "rgba(253,224,71,0)");
        ctx.beginPath();
        ctx.arc(f.x, f.y, f.r * 7, 0, Math.PI * 2);
        ctx.fillStyle = g;
        ctx.fill();
        ctx.beginPath();
        ctx.arc(f.x, f.y, f.r, 0, Math.PI * 2);
        ctx.fillStyle = `rgba(255,250,200,${a})`;
        ctx.fill();
      });
    };

    const drawTree = (tr: Tree, t: number) => {
      ctx.save();
      const sevFactor = 1 + severityRef.current * 0.15;
      const sw = Math.sin(t * tr.speed + tr.phase) * tr.amp * sevFactor;
      ctx.translate(tr.baseX, tr.baseY);
      ctx.fillStyle = "rgba(0,0,0,0.93)";
      ctx.beginPath();
      ctx.rect(-tr.trunk / 2, 0, tr.trunk, -tr.height * 0.22);
      ctx.fill();
      const layH = tr.height / tr.layers;
      for (let i = 0; i < tr.layers; i++) {
        const frac = i / tr.layers;
        const w = tr.trunk * 4.2 * (1 - frac * 0.55);
        const y = -tr.height * 0.18 - layH * i * 1.1;
        const angle = sw * (i + 1) * 1.8;
        ctx.save();
        ctx.translate(0, y + layH * 0.4);
        ctx.rotate(angle);
        ctx.beginPath();
        ctx.moveTo(0, -layH * 0.95);
        ctx.bezierCurveTo(w * 0.6, -layH * 0.45, w * 0.7, 0.1, w * 0.2, layH * 0.35);
        ctx.lineTo(-w * 0.2, layH * 0.35);
        ctx.bezierCurveTo(-w * 0.7, 0.1, -w * 0.6, -layH * 0.45, 0, -layH * 0.95);
        ctx.closePath();
        ctx.fill();
        ctx.restore();
      }
      ctx.restore();
    };

    const drawGround = (W: number, H: number, t: number) => {
      const g = ctx.createLinearGradient(0, H * 0.72, 0, H);
      g.addColorStop(0, "#010208");
      g.addColorStop(1, "#000004");
      ctx.fillStyle = g;
      ctx.beginPath();
      ctx.moveTo(0, H * 0.78);
      for (let x = 0; x <= W; x += 35) {
        const y = H * 0.78 + Math.sin(x / W * Math.PI * 4 + t * 0.15) * 3;
        ctx.lineTo(x, y);
      }
      ctx.lineTo(W, H);
      ctx.lineTo(0, H);
      ctx.closePath();
      ctx.fill();
    };

    const drawFog = (W: number, H: number) => {
      const g = ctx.createLinearGradient(0, H * 0.68, 0, H * 0.82);
      g.addColorStop(0, "rgba(0,0,0,0)");
      g.addColorStop(0.5, "rgba(5,10,30,0.4)");
      g.addColorStop(1, "rgba(0,0,0,0)");
      ctx.fillStyle = g;
      ctx.fillRect(0, H * 0.68, W, H * 0.14);
    };

    const loop = () => {
      tRef.current += 0.016;
      const t = tRef.current;
      const W = canvas.width;
      const H = canvas.height;
      ctx.clearRect(0, 0, W, H);
      drawSky(W, H);
      drawAurora(W, H, t);
      drawStars();
      drawMeteors();
      drawFireflies(W, H, t);
      drawGround(W, H, t);
      drawFog(W, H);
      treesRef.current.forEach(tr => drawTree(tr, t));
      rafRef.current = requestAnimationFrame(loop);
    };

    loop();

    return () => {
      cancelAnimationFrame(rafRef.current);
      clearTimeout(meteorTimer);
      window.removeEventListener("resize", resize);
    };
  }, [buildTrees]);

  return (
    <canvas
      ref={canvasRef}
      className="fixed inset-0 -z-10"
      style={{ width: "100%", height: "100%" }}
    />
  );
}


/* =======================
   SPARKLINE COMPONENT
======================= */

function Sparkline({ data, color = "#38bdf8" }: { data: number[]; color?: string }) {
  if (data.length < 2) {
    return <div className="h-8 flex items-center"><span className="text-slate-600 text-xs">—</span></div>;
  }
  const w = 80, h = 32;
  const min = Math.min(...data);
  const max = Math.max(...data);
  const range = max - min || 1;
  const pts = data.map((v, i) => {
    const x = (i / (data.length - 1)) * w;
    const y = h - ((v - min) / range) * (h - 4) - 2;
    return `${x},${y}`;
  }).join(" ");
  return (
    <svg width={w} height={h} className="overflow-visible">
      <polyline
        points={pts}
        fill="none"
        stroke={color}
        strokeWidth="1.5"
        strokeLinecap="round"
        strokeLinejoin="round"
        opacity="0.8"
      />
      {/* Latest point dot */}
      {(() => {
        const last = data[data.length - 1];
        const x = w;
        const y = h - ((last - min) / range) * (h - 4) - 2;
        return <circle cx={x} cy={y} r="2.5" fill={color} />;
      })()}
    </svg>
  );
}

/* =======================
   DASHBOARD (single default export)
======================= */

export default function Dashboard() {
  const [apis, setApis] = useState(initialApis);
  const [incidents, setIncidents] = useState<Incident[]>([]);
  const [loadingId, setLoadingId] = useState<number | null>(null);

  // Lifted up — shared between LERP loop and NightCanvas
  const severityRef = useRef(0);

  // ── fetch incidents from backend ──────────────────────────────────────────
  const fetchIncidents = useCallback(() => {
    fetch("http://localhost:8000/incidents/")
      .then((res) => {
        if (!res.ok) throw new Error("Failed to fetch incidents");
        return res.json();
      })
      .then((data) => setIncidents(data))
      .catch((err) => {
        console.error("Incident fetch error:", err);
        setIncidents([]);
      });
  }, []);

  // load incidents once on mount
  useEffect(() => { fetchIncidents(); }, [fetchIncidents]);

  // ── auto-polling: run all checks every 30s ────────────────────────────────
  const [isPolling, setIsPolling] = useState(false);

  useEffect(() => {
    const checkOne = async (apiId: number) => {
      try {
        const controller = new AbortController();
        const timeout = setTimeout(() => controller.abort(), 8000);
        const res = await fetch("http://localhost:8000/check/", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ api_id: apiId.toString() }),
          signal: controller.signal,
        });
        clearTimeout(timeout);
        if (res.ok) {
          const data = await res.json();
          setApis(prev =>
            prev.map(a =>
              a.id === apiId
                ? { ...a, state: data.state as HealthState, latency: data.latency_ms ?? null, uptime: data.uptime_pct ?? a.uptime, history: data.latency_history ?? a.history }
                : a
            )
          );
        }
      } catch {
        // silently skip — network error or timeout
      }
    };

    const poll = async () => {
      setIsPolling(true);
      // Run all checks in parallel — don't let one slow check block others
      await Promise.all(initialApis.map(api => checkOne(api.id)));
      await fetchIncidents();
      setIsPolling(false);
    };

    poll();
    const id = setInterval(poll, 30000);
    return () => clearInterval(id);
  }, [fetchIncidents]);

  // ── run health check against backend ─────────────────────────────────────
  const runCheck = useCallback(async (apiId: number) => {
    setLoadingId(apiId);
    try {
      const controller = new AbortController();
      // Safety timeout — never leave button stuck longer than 20s
      const timeout = setTimeout(() => controller.abort(), 20000);
      const res = await fetch("http://localhost:8000/check/", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ api_id: apiId.toString() }),
        signal: controller.signal,
      });
      clearTimeout(timeout);
      if (!res.ok) throw new Error("Check failed");
      const data = await res.json();

      setApis(prev =>
        prev.map(a =>
          a.id === apiId
            ? { ...a, state: data.state as HealthState, latency: data.latency_ms ?? null, uptime: data.uptime_pct ?? a.uptime, history: data.latency_history ?? a.history }
            : a
        )
      );

      fetchIncidents();
    } catch (err) {
      console.error("Health check error:", err);
    } finally {
      setLoadingId(null);
    }
  }, [fetchIncidents]);

  // ── severity → canvas (FIXED: faster LERP, driven by target severity) ────
  const severity = apis.reduce((sum, api) => sum + stateSeverity[api.state], 0) / apis.length;
  const targetSeverityRef = useRef(severity);

  useEffect(() => {
    targetSeverityRef.current = severity;
  }, [severity]);

  useEffect(() => {
    const id = setInterval(() => {
      const target = Math.max(0, Math.min(targetSeverityRef.current, 10));
      const current = severityRef.current;
      const diff = target - current;
      severityRef.current = Math.abs(diff) < 0.01 ? target : current + diff * 0.08;
    }, 16);
    return () => clearInterval(id);
  }, []);

  // Update page title with incident count
  const unresolvedCount = incidents.filter(i => !i.mttr_seconds).length;

  useEffect(() => {
    document.title = unresolvedCount > 0
      ? `(${unresolvedCount}) API Health Monitor`
      : "API Health Monitor";
  }, [unresolvedCount]);

  return (
    <div className="relative min-h-screen overflow-hidden text-white">

      <NightCanvas severityRef={severityRef} />

      <div
        className="pointer-events-none fixed inset-0 -z-[5]"
        style={{ background: "radial-gradient(ellipse at center, transparent 40%, rgba(0,0,4,0.65) 100%)" }}
      />

      {/* Hero */}
      <section className="max-w-6xl mx-auto px-6 pt-32 pb-24">
        <motion.h1
          className="text-5xl md:text-7xl font-bold tracking-tight"
          initial={{ opacity: 0, y: 30 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.8 }}
        >
          API Health
          <span className="block bg-gradient-to-r from-sky-400 to-indigo-400 bg-clip-text text-transparent">
            Observability
          </span>
        </motion.h1>

        <motion.p
          className="mt-8 max-w-xl text-lg text-slate-300"
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.8, delay: 0.2 }}
        >
          Live insight into reliability, degradation, and recovery —
          visualised against a real‑time system sky.
        </motion.p>

        <motion.div
          className="mt-4 flex items-center gap-2 text-sm text-slate-500"
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          transition={{ duration: 0.8, delay: 0.4 }}
        >
          <span className={`inline-block w-2 h-2 rounded-full ${isPolling ? "bg-sky-400 animate-pulse" : "bg-slate-600"}`} />
          {isPolling ? "Checking services…" : "Auto-checking every 30s"}
        </motion.div>
      </section>

      {/* API Cards */}
      <section className="max-w-6xl mx-auto px-6 pb-32">
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-10">
          {apis.map((api, idx) => (
            <motion.div
              key={api.id}
              className="relative rounded-xl bg-slate-900/65 border border-white/5 p-6 backdrop-blur shadow-xl"
              initial={{ opacity: 0, y: 40 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ duration: 0.6, delay: 0.3 + idx * 0.15 }}
              whileHover={{ y: -6, transition: { duration: 0.2 } }}
            >
              <div
                className={`absolute inset-0 rounded-xl bg-gradient-to-br ${stateGradients[api.state]} opacity-20 blur-xl`}
              />

              <div className="relative">
                <div className="flex justify-between items-start">
                  <h3 className="text-xl font-semibold">{api.name}</h3>
                  <span className={`rounded-full px-3 py-1 text-xs bg-gradient-to-r ${stateGradients[api.state]}`}>
                    {api.state}
                  </span>
                </div>

                <div className="mt-6 flex justify-between items-start">
                  <div>
                    <p className="text-sm text-slate-400">Latency</p>
                    <p className="text-3xl font-bold">
                      {api.latency ? `${api.latency} ms` : "—"}
                    </p>
                  </div>
                  <div className="text-right">
                    <p className="text-sm text-slate-400">Uptime</p>
                    <p className={`text-xl font-bold ${api.uptime >= 99 ? "text-green-400" : api.uptime >= 95 ? "text-yellow-400" : "text-red-400"}`}>
                      {api.uptime.toFixed(1)}%
                    </p>
                  </div>
                </div>
                <div className="mt-3">
                  <p className="text-xs text-slate-500 mb-1">Latency trend</p>
                  <Sparkline
                    data={api.history}
                    color={api.state === "HEALTHY" ? "#4ade80" : api.state === "DEGRADED" ? "#facc15" : api.state === "RECOVERING" ? "#60a5fa" : "#f87171"}
                  />
                </div>

                <button
                  className="mt-8 w-full rounded-lg bg-white/10 py-3 text-sm hover:bg-white/20 transition disabled:opacity-50"
                  onClick={() => runCheck(api.id)}
                  disabled={loadingId === api.id}
                >
                  {loadingId === api.id ? "Checking…" : "Run Health Check"}
                </button>
              </div>
            </motion.div>
          ))}
        </div>
      </section>

      {/* Incident History */}
      <section className="max-w-5xl mx-auto px-6 pb-32">
        <h2 className="text-3xl font-semibold mb-6">Incident History</h2>

        {incidents.length === 0 ? (
          <div className="text-slate-400">No incidents recorded yet.</div>
        ) : (
          <div className="space-y-4">
            {[...incidents].reverse().map((incident, idx) => (
              <div
                key={idx}
                className="rounded-lg border border-white/10 bg-slate-900/60 p-5"
              >
                <div className="flex justify-between items-start">
                  <div className="text-sm text-slate-400">
                    {new Date(incident.timestamp).toLocaleString()}
                  </div>
                  <div className="flex items-center gap-2">
                    {incident.mttr_seconds && (
                      <span className="text-xs text-green-400 bg-green-400/10 rounded px-2 py-1">
                        Resolved in {incident.mttr_seconds < 60
                          ? `${incident.mttr_seconds}s`
                          : `${Math.floor(incident.mttr_seconds / 60)}m ${Math.round(incident.mttr_seconds % 60)}s`}
                      </span>
                    )}
                    <div className="text-xs text-slate-500 bg-white/5 rounded px-2 py-1">
                      {apiNames[incident.api_id] ?? `API ${incident.api_id}`}
                    </div>
                  </div>
                </div>
                <div className="mt-1 font-medium">
                  {incident.from_state} → {incident.to_state}
                </div>
                <div className="mt-2 text-slate-300 text-sm">
                  {incident.summary}
                </div>
              </div>
            ))}
          </div>
        )}
      </section>

    </div>
  );
}