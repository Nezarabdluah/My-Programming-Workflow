import { useState, useEffect } from 'react';
import { Play, FileText, Copy, Check, AlertTriangle, CheckCircle2, XCircle } from 'lucide-react';
import type { GateResult, OverviewData } from '../types';

interface GateSimulatorPanelProps {
  overview: OverviewData;
}

export function GateSimulatorPanel({ overview }: GateSimulatorPanelProps) {
  const [classification, setClassification] = useState<'simple' | 'medium' | 'sensitive'>(
    overview.taskContract.classification || 'sensitive'
  );
  const [selectedCaps, setSelectedCaps] = useState<string[]>(
    overview.taskContract.capabilities || ['architecture', 'security', 'testing']
  );
  const [riskFlags, setRiskFlags] = useState<Record<string, boolean>>(
    overview.taskContract.risk || {}
  );
  const [approvalStatus, setApprovalStatus] = useState<string>(
    overview.taskContract.approval?.status || 'approved'
  );
  const [provenance, setProvenance] = useState<string>(
    overview.taskContract.approval?.provenance || 'human'
  );
  const [reference, setReference] = useState<string>(
    overview.taskContract.approval?.reference || ''
  );
  const [maxLines, setMaxLines] = useState<number>(360);

  const [simResult, setSimResult] = useState<GateResult | null>(overview.gate);
  const [simLoading, setSimLoading] = useState(false);

  const [hydratedBrief, setHydratedBrief] = useState<string>('');
  const [hydratedMeta, setHydratedMeta] = useState<{
    totalLines?: number;
    budgetLines?: number;
    durationMs?: number;
  } | null>(null);
  const [hydrating, setHydrating] = useState(false);
  const [copied, setCopied] = useState(false);

  const runHydrate = async (capLines: number) => {
    setHydrating(true);
    try {
      const resp = await fetch('/api/gate/hydrate', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ maxLines: capLines }),
      });
      const json = await resp.json();
      if (json.context) {
        setHydratedBrief(json.context.brief_markdown || '');
        setHydratedMeta({
          totalLines: json.context.total_lines,
          budgetLines: json.context.budget_lines,
          durationMs: json.durationMs,
        });
      }
    } finally {
      setHydrating(false);
    }
  };

  useEffect(() => {
    runHydrate(360);
  }, []);

  const toggleCapability = (id: string) => {
    setSelectedCaps((prev) =>
      prev.includes(id) ? prev.filter((item) => item !== id) : [...prev, id]
    );
  };

  const toggleRisk = (flag: string) => {
    setRiskFlags((prev) => ({ ...prev, [flag]: !prev[flag] }));
  };

  const runSimulation = async () => {
    setSimLoading(true);
    try {
      const resp = await fetch('/api/gate/simulate', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          classification,
          capabilities: selectedCaps,
          risk: riskFlags,
          approval: {
            status: approvalStatus,
            provenance,
            reference,
          },
          hydrate: false,
        }),
      });
      const json = (await resp.json()) as GateResult;
      setSimResult(json);
    } finally {
      setSimLoading(false);
    }
  };

  const handleCopyBrief = async () => {
    if (!hydratedBrief) return;
    try {
      await navigator.clipboard.writeText(hydratedBrief);
      setCopied(true);
      setTimeout(() => setCopied(false), 1800);
    } catch {
      // Clipboard may be restricted inside iframe
    }
  };

  const isReady = simResult?.status === 'READY';
  const isBlocked = simResult?.status === 'BLOCKED';

  return (
    <div className="space-y-8">
      <div>
        <h1 className="text-2xl font-semibold tracking-tight text-slate-900 text-balance">
          Execution Gate & Context Hydrator
        </h1>
        <p className="mt-1 text-sm text-slate-600">
          Test approval policies, hard-stop risk routing, and line-budgeted context hydration directly against <span className="font-mono text-slate-800">execution_gate.py</span> without altering repository files.
        </p>
      </div>

      {/* Interactive Gate Simulator */}
      <div className="grid grid-cols-1 gap-6 lg:grid-cols-12">
        <div className="rounded-lg border border-slate-200 bg-white lg:col-span-5">
          <div className="border-b border-slate-200 px-5 py-4">
            <h2 className="text-base font-semibold text-slate-900">Contract Parameters</h2>
            <p className="text-xs text-slate-500">Adjust classification, risks, capabilities, and approval provenance</p>
          </div>

          <div className="space-y-5 p-5">
            {/* Classification segmented control */}
            <div>
              <label className="block text-xs font-medium text-slate-700">Task Classification</label>
              <div className="mt-2 grid grid-cols-3 gap-1 rounded-md bg-slate-100 p-1">
                {(['simple', 'medium', 'sensitive'] as const).map((level) => (
                  <button
                    key={level}
                    type="button"
                    onClick={() => setClassification(level)}
                    className={`rounded px-2.5 py-1.5 text-xs font-medium capitalize transition-colors whitespace-nowrap ${
                      classification === level
                        ? 'bg-white text-slate-900 shadow-xs'
                        : 'text-slate-600 hover:text-slate-900'
                    }`}
                  >
                    {level} ({overview.budgets[level] ?? 0}L)
                  </button>
                ))}
              </div>
            </div>

            {/* Approval controls */}
            <div className="grid grid-cols-2 gap-3">
              <div>
                <label htmlFor="approval-status" className="block text-xs font-medium text-slate-700">
                  Approval Status
                </label>
                <select
                  id="approval-status"
                  value={approvalStatus}
                  onChange={(e) => setApprovalStatus(e.target.value)}
                  className="mt-1.5 w-full rounded-md border border-slate-300 bg-white px-2.5 py-1.5 text-sm text-slate-900 focus:border-blue-600 focus:outline-none"
                >
                  <option value="approved">approved</option>
                  <option value="pending">pending</option>
                  <option value="rejected">rejected</option>
                </select>
              </div>
              <div>
                <label htmlFor="approval-provenance" className="block text-xs font-medium text-slate-700">
                  Provenance
                </label>
                <select
                  id="approval-provenance"
                  value={provenance}
                  onChange={(e) => setProvenance(e.target.value)}
                  className="mt-1.5 w-full rounded-md border border-slate-300 bg-white px-2.5 py-1.5 text-sm text-slate-900 focus:border-blue-600 focus:outline-none"
                >
                  <option value="human">human</option>
                  <option value="policy">policy</option>
                  <option value="adr">adr</option>
                  <option value="approved_pattern">approved_pattern</option>
                </select>
              </div>
            </div>

            <div>
              <label htmlFor="approval-ref" className="block text-xs font-medium text-slate-700">
                Provenance Reference
              </label>
              <input
                id="approval-ref"
                type="text"
                value={reference}
                onChange={(e) => setReference(e.target.value)}
                className="mt-1.5 w-full rounded-md border border-slate-300 bg-white px-3 py-1.5 text-xs font-mono text-slate-800 focus:border-blue-600 focus:outline-none"
                placeholder="ADR ID, pattern ID, or human sign-off note"
              />
            </div>

            {/* Risk flags */}
            <div>
              <div className="text-xs font-medium text-slate-700">Risk Flags</div>
              <div className="mt-2 grid grid-cols-1 gap-1.5 sm:grid-cols-2">
                {overview.riskFlags.map((flag) => (
                  <label
                    key={flag}
                    className="flex cursor-pointer items-center gap-2 rounded border border-slate-200 px-2.5 py-1.5 text-xs text-slate-700 hover:bg-slate-50"
                  >
                    <input
                      type="checkbox"
                      checked={Boolean(riskFlags[flag])}
                      onChange={() => toggleRisk(flag)}
                      className="h-3.5 w-3.5 rounded border-slate-300 text-blue-600 focus:ring-blue-600"
                    />
                    <span className="truncate font-mono">{flag}</span>
                  </label>
                ))}
              </div>
            </div>

            {/* Explicit capabilities */}
            <div>
              <div className="text-xs font-medium text-slate-700">Explicit Capabilities</div>
              <div className="mt-2 flex flex-wrap gap-1.5">
                {overview.capabilities.map((cap) => {
                  const active = selectedCaps.includes(cap.id);
                  return (
                    <button
                      key={cap.id}
                      type="button"
                      onClick={() => toggleCapability(cap.id)}
                      className={`rounded border px-2.5 py-1 text-xs font-medium transition-colors whitespace-nowrap ${
                        active
                          ? 'border-blue-600 bg-blue-50 text-blue-700'
                          : 'border-slate-200 bg-white text-slate-600 hover:border-slate-300 hover:text-slate-900'
                      }`}
                    >
                      {cap.id}
                    </button>
                  );
                })}
              </div>
            </div>

            <button
              type="button"
              onClick={runSimulation}
              disabled={simLoading}
              className="inline-flex w-full items-center justify-center gap-2 rounded-md bg-blue-600 px-4 py-2 text-sm font-medium text-white transition-colors hover:bg-blue-700 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-blue-600 disabled:opacity-60 whitespace-nowrap"
            >
              <Play className="h-4 w-4" />
              {simLoading ? 'Evaluating Gate...' : 'Evaluate Execution Gate'}
            </button>
          </div>
        </div>

        {/* Simulation Decision Output */}
        <div className="rounded-lg border border-slate-200 bg-white lg:col-span-7">
          <div className="flex items-center justify-between border-b border-slate-200 px-5 py-4">
            <div>
              <h2 className="text-base font-semibold text-slate-900">Gate Evaluation Result</h2>
              <p className="text-xs text-slate-500">
                Deterministic approval decision and Context Broker resource routing
              </p>
            </div>
            {simResult?.durationMs !== undefined && (
              <span className="font-mono text-xs text-slate-500 tabular-nums">
                {simResult.durationMs}ms
              </span>
            )}
          </div>

          {simResult ? (
            <div className="divide-y divide-slate-200">
              <div className="grid grid-cols-1 gap-4 p-5 sm:grid-cols-3">
                <div>
                  <div className="text-xs text-slate-500">Gate Decision</div>
                  <div className="mt-1.5 flex items-center gap-1.5">
                    {isReady ? (
                      <CheckCircle2 className="h-4 w-4 text-green-600 shrink-0" />
                    ) : isBlocked ? (
                      <XCircle className="h-4 w-4 text-red-600 shrink-0" />
                    ) : (
                      <AlertTriangle className="h-4 w-4 text-amber-600 shrink-0" />
                    )}
                    <span
                      className={`text-base font-semibold ${
                        isReady ? 'text-green-700' : isBlocked ? 'text-red-700' : 'text-amber-700'
                      }`}
                    >
                      {simResult.status}
                    </span>
                  </div>
                </div>
                <div>
                  <div className="text-xs text-slate-500">Execution Mode</div>
                  <div className="mt-1.5 font-mono text-sm font-medium text-slate-900">
                    {simResult.execution_mode || 'N/A'}
                  </div>
                </div>
                <div>
                  <div className="text-xs text-slate-500">Context Budget</div>
                  <div className="mt-1.5 font-mono text-sm font-medium text-slate-900 tabular-nums">
                    {simResult.budget_lines ? `${simResult.budget_lines} lines` : '—'}
                  </div>
                </div>
              </div>

              {simResult.error && (
                <div className="bg-red-50/70 px-5 py-3 text-sm text-red-800">
                  {simResult.error}
                </div>
              )}

              {simResult.approval && (
                <div className="px-5 py-3.5 text-sm text-slate-700">
                  <span className="font-medium text-slate-900">Reason: </span>
                  {simResult.approval.reason}
                  {simResult.approval.hard_stop_risks && simResult.approval.hard_stop_risks.length > 0 && (
                    <span className="block mt-1 text-xs text-amber-800">
                      Hard-stop risks triggered: {simResult.approval.hard_stop_risks.join(', ')}
                    </span>
                  )}
                </div>
              )}

              {/* Routed Resources Table */}
              <div>
                <div className="flex items-center justify-between px-5 py-3 bg-slate-50/70">
                  <span className="text-xs font-medium text-slate-600">
                    Broker-Selected Resources ({simResult.resources?.length ?? 0})
                  </span>
                  {simResult.effective_capabilities && simResult.effective_capabilities.length > 0 && (
                    <span className="text-xs text-slate-500 truncate max-w-md">
                      {simResult.effective_capabilities.join(' · ')}
                    </span>
                  )}
                </div>
                {simResult.resources && simResult.resources.length > 0 ? (
                  <div className="max-h-80 overflow-y-auto">
                    <table className="w-full border-collapse text-left text-xs">
                      <thead className="sticky top-0 bg-slate-50 border-b border-slate-200 text-slate-500">
                        <tr>
                          <th className="px-5 py-2 font-medium">Resource Path</th>
                          <th className="px-3 py-2 font-medium">Capability</th>
                          <th className="px-3 py-2 font-medium">Kind</th>
                          <th className="px-5 py-2 font-medium text-right">Mode</th>
                        </tr>
                      </thead>
                      <tbody className="divide-y divide-slate-100">
                        {simResult.resources.map((res, idx) => (
                          <tr key={`${res.path}-${idx}`} className="hover:bg-slate-50">
                            <td className="px-5 py-2 font-mono text-slate-800">
                              <div>{res.path}</div>
                              {res.anchors && res.anchors.length > 0 && (
                                <div className="text-[11px] text-slate-500">
                                  Anchors: {res.anchors.join(', ')}
                                </div>
                              )}
                            </td>
                            <td className="px-3 py-2 text-slate-700">{res.capability}</td>
                            <td className="px-3 py-2 text-slate-600 capitalize">{res.kind}</td>
                            <td className="px-5 py-2 text-right font-mono text-slate-600">{res.mode}</td>
                          </tr>
                        ))}
                      </tbody>
                    </table>
                  </div>
                ) : (
                  <div className="px-5 py-8 text-center text-sm text-slate-500">
                    {isBlocked
                      ? 'No resources loaded while Execution Gate is blocked pending approval.'
                      : 'Evaluate the contract to view resolved resources.'}
                  </div>
                )}
              </div>
            </div>
          ) : null}
        </div>
      </div>

      {/* Live Hydrated Mission Brief */}
      <section className="rounded-lg border border-slate-200 bg-white">
        <div className="flex flex-col gap-3 border-b border-slate-200 px-5 py-4 sm:flex-row sm:items-center sm:justify-between">
          <div>
            <h2 className="text-base font-semibold text-slate-900">Budgeted Mission Brief</h2>
            <p className="text-xs text-slate-500">
              Live output from <span className="font-mono">python3 .agent/aos.py hydrate</span>
              {hydratedMeta?.totalLines !== undefined && (
                <>
                  <span className="mx-1.5 text-slate-300" aria-hidden="true">·</span>
                  <span className="font-mono tabular-nums">
                    {hydratedMeta.totalLines} / {hydratedMeta.budgetLines} lines
                  </span>
                </>
              )}
            </p>
          </div>
          <div className="flex flex-wrap items-center gap-3">
            <div className="flex items-center gap-2 text-xs text-slate-700">
              <label htmlFor="line-cap" className="whitespace-nowrap">Line Cap</label>
              <input
                id="line-cap"
                type="range"
                min={80}
                max={620}
                step={20}
                value={maxLines}
                onChange={(e) => setMaxLines(Number(e.target.value))}
                className="w-28 accent-blue-600"
              />
              <span className="w-10 font-mono tabular-nums text-right">{maxLines}L</span>
            </div>
            <button
              type="button"
              onClick={() => runHydrate(maxLines)}
              disabled={hydrating}
              className="inline-flex items-center gap-1.5 rounded-md border border-slate-300 bg-white px-3 py-1.5 text-xs font-medium text-slate-700 hover:bg-slate-50 disabled:opacity-50 whitespace-nowrap shrink-0"
            >
              <FileText className="h-3.5 w-3.5" />
              {hydrating ? 'Hydrating...' : 'Hydrate Brief'}
            </button>
            <button
              type="button"
              onClick={handleCopyBrief}
              disabled={!hydratedBrief}
              className="inline-flex items-center gap-1.5 rounded-md border border-slate-300 bg-white px-3 py-1.5 text-xs font-medium text-slate-700 hover:bg-slate-50 disabled:opacity-50 whitespace-nowrap shrink-0"
            >
              {copied ? <Check className="h-3.5 w-3.5 text-green-600" /> : <Copy className="h-3.5 w-3.5" />}
              {copied ? 'Copied' : 'Copy Brief'}
            </button>
          </div>
        </div>

        <div className="p-5">
          {hydrating && !hydratedBrief ? (
            <div className="space-y-2 animate-pulse">
              <div className="h-4 w-1/3 rounded bg-slate-100" />
              <div className="h-4 w-5/6 rounded bg-slate-100" />
              <div className="h-4 w-2/3 rounded bg-slate-100" />
            </div>
          ) : (
            <pre className="max-h-[420px] overflow-auto rounded-md border border-slate-200 bg-slate-50 p-4 font-mono text-xs leading-relaxed text-slate-800 whitespace-pre-wrap">
              {hydratedBrief || 'No hydrated brief loaded yet.'}
            </pre>
          )}
        </div>
      </section>
    </div>
  );
}
