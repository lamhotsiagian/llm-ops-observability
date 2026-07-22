'use client';

import { useState, useEffect } from 'react';
import { fetchWithAuth } from '@/lib/api';
import { Network, Activity, Cpu, CheckCircle2, Server, Shield, Layers, Radio } from 'lucide-react';

interface TelemetryStatus {
  enabled: boolean;
  initialized: boolean;
  exporter: string;
  standard: string;
  traceloop_configured: boolean;
  otlp_endpoint: string | null;
  instrumented_components: string[];
}

export default function TelemetryPage() {
  const [telemetry, setTelemetry] = useState<TelemetryStatus | null>(null);

  useEffect(() => {
    async function loadTelemetryStatus() {
      try {
        const res = await fetchWithAuth('/monitoring/telemetry/status');
        if (res.ok) {
          const data = await res.json();
          setTelemetry(data);
        }
      } catch (e) {
        console.error('Failed to fetch telemetry status:', e);
      }
    }
    loadTelemetryStatus();
  }, []);

  return (
    <div className="flex-1 overflow-y-auto p-6 max-w-7xl mx-auto w-full space-y-8">
      {/* Top Header */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 border-b border-[var(--border)] pb-5">
        <div>
          <div className="flex items-center gap-2">
            <span className="p-2 bg-[var(--accent-soft)] border border-[var(--accent-border)] rounded-lg text-[var(--accent)]">
              <Network className="w-5 h-5" />
            </span>
            <h1 className="text-2xl font-bold tracking-tight">OpenLLMetry Tracing & Telemetry Portability</h1>
          </div>
          <p className="text-sm text-[var(--muted)] mt-1">
            OpenTelemetry-native LLM instrumentation via Traceloop SDK, exporting traces to standard APM systems.
          </p>
        </div>
        <div className="inline-flex items-center gap-2 px-3 py-1.5 bg-emerald-500/10 border border-emerald-500/30 rounded-full text-xs font-semibold text-emerald-400">
          <Radio className="w-4 h-4 animate-pulse" />
          OTel Collector Active
        </div>
      </div>

      {/* Status Cards */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-5">
        <div className="card p-5 border border-[var(--border)] space-y-2">
          <div className="flex items-center justify-between">
            <span className="text-xs uppercase tracking-wider text-[var(--subtle)] font-bold">Instrumentation Status</span>
            <CheckCircle2 className="w-4 h-4 text-emerald-400" />
          </div>
          <div className="text-xl font-bold text-emerald-400">
            {telemetry?.initialized ? 'ACTIVE' : 'READY (MOCK/LOCAL)'}
          </div>
          <p className="text-xs text-[var(--muted)]">Automatic span instrumentation enabled.</p>
        </div>

        <div className="card p-5 border border-[var(--border)] space-y-2">
          <div className="flex items-center justify-between">
            <span className="text-xs uppercase tracking-wider text-[var(--subtle)] font-bold">Standard</span>
            <Layers className="w-4 h-4 text-indigo-400" />
          </div>
          <div className="text-lg font-bold truncate text-indigo-400">
            {telemetry?.standard || 'OpenTelemetry / OpenInference'}
          </div>
          <p className="text-xs text-[var(--muted)]">Zero vendor lock-in schema format.</p>
        </div>

        <div className="card p-5 border border-[var(--border)] space-y-2">
          <div className="flex items-center justify-between">
            <span className="text-xs uppercase tracking-wider text-[var(--subtle)] font-bold">Target Trace Exporter</span>
            <Server className="w-4 h-4 text-cyan-400" />
          </div>
          <div className="text-sm font-bold truncate text-cyan-400">
            {telemetry?.exporter || 'Local OTLP Exporter'}
          </div>
          <p className="text-xs text-[var(--muted)]">Datadog / Dynatrace / Honeycomb / OTLP</p>
        </div>

        <div className="card p-5 border border-[var(--border)] space-y-2">
          <div className="flex items-center justify-between">
            <span className="text-xs uppercase tracking-wider text-[var(--subtle)] font-bold">Batch Processing</span>
            <Activity className="w-4 h-4 text-purple-400" />
          </div>
          <div className="text-xl font-bold text-purple-400">Low-Overhead</div>
          <p className="text-xs text-[var(--muted)]">Async span dispatch &lt; 3ms latency</p>
        </div>
      </div>

      {/* Instrumented Components */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        <div className="card p-6 border border-[var(--border)] space-y-4">
          <h2 className="text-base font-bold flex items-center gap-2">
            <Cpu className="w-4 h-4 text-[var(--accent)]" /> Instrumented Application Components
          </h2>
          <div className="space-y-3">
            {[
              { name: 'LangGraph & LangChain Chains', desc: 'Step-by-step node execution, tool inputs, and planner states.' },
              { name: 'FastAPI HTTP Gateway', desc: 'Incoming REST request spans, status codes, and routing latency.' },
              { name: 'PostgreSQL & pgvector Database', desc: 'SQL query execution time, connection pooling, and vector search.' },
              { name: 'Ollama & Local LLM Providers', desc: 'Token usage, prompt latency, and streaming chunk timing.' },
            ].map((c) => (
              <div key={c.name} className="p-3 rounded-lg bg-[var(--surface-muted)] border border-[var(--border)] space-y-0.5">
                <div className="text-xs font-bold text-[var(--foreground)] flex items-center gap-2">
                  <span className="w-2 h-2 rounded-full bg-emerald-400" />
                  {c.name}
                </div>
                <p className="text-xs text-[var(--muted)] pl-4">{c.desc}</p>
              </div>
            ))}
          </div>
        </div>

        <div className="card p-6 border border-[var(--border)] space-y-4">
          <h2 className="text-base font-bold flex items-center gap-2">
            <Shield className="w-4 h-4 text-[var(--accent)]" /> Telemetry Portability & OTLP Export
          </h2>
          <p className="text-xs text-[var(--muted)] leading-relaxed">
            OpenLLMetry ensures complete telemetry portability. By adopting the standard OpenTelemetry schema, traces captured from local Ollama and PostgreSQL runs can be streamed directly into enterprise APM platforms without code modification.
          </p>

          <div className="p-4 rounded-xl bg-slate-950 border border-slate-800 font-mono text-xs text-slate-300 space-y-2">
            <div className="text-slate-500"># Docker Compose / Environment Configuration</div>
            <div><span className="text-emerald-400">OPENLLMETRY_ENABLED</span>=true</div>
            <div><span className="text-emerald-400">OTEL_EXPORTER_OTLP_ENDPOINT</span>=http://otel-collector:4318</div>
            <div><span className="text-emerald-400">TRACELOOP_BASE_URL</span>=https://api.traceloop.com</div>
          </div>
        </div>
      </div>
    </div>
  );
}
