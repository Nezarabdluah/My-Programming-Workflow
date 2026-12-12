import { useState, useMemo } from 'react';
import { Play, Search, ShieldCheck, GitCompare, ChevronDown, ChevronRight } from 'lucide-react';
import type { VerifyResponse } from '../types';

interface GovernancePanelProps {
  verifyResult: VerifyResponse | null;
  verifying: boolean;
  onRunVerify: () => void;
}

type FilterTab = 'all' | 'governance' | 'mutation' | 'failed';

export function GovernancePanel({ verifyResult, verifying, onRunVerify }: GovernancePanelProps) {
  const [filter, setFilter] = useState<FilterTab>('all');
  const [search, setSearch] = useState('');
  const [showRawLog, setShowRawLog] = useState(false);

  const [diffLoading, setDiffLoading] = useState(false);
  const [diffOutput, setDiffOutput] = useState<{
    exitCode: number;
    durationMs: number;
    result: Record<string, unknown>;
  } | null>(null);

  const runDiffCheck = async () => {
    setDiffLoading(true);
    try {
      const resp = await fetch('/api/diff-check', { method: 'POST' });
      const json = await resp.json();
      setDiffOutput(json);
    } finally {
      setDiffLoading(false);
    }
  };

  const filteredChecks = useMemo(() => {
    if (!verifyResult) return [];
    const q = search.trim().toLowerCase();
    return verifyResult.checks.filter((check) => {
      if (filter === 'governance' && check.category !== 'governance') return false;
      if (filter === 'mutation' && check.category !== 'mutation') return false;
      if (filter === 'failed' && check.status !== 'FAIL') return false;
      if (!q) return true;
      return (
        check.id.toLowerCase().includes(q) ||
        check.name.toLowerCase().includes(q) ||
        check.detail.toLowerCase().includes(q)
      );
    });
  }, [verifyResult, filter, search]);

  return (
    <div className="space-y-8">
      <div className="flex flex-col gap-4 sm:flex-row sm:items-end sm:justify-between">
        <div>
          <h1 className="text-2xl font-semibold tracking-tight text-slate-900 text-balance">
            Governance & Mutation Verification
          </h1>
          <p className="mt-1 text-sm text-slate-600">
            Execute the full governance harness, 16 Golden Routing Evals, mutation detection suite, and Layer 2 Diff Gate.
          </p>
        </div>
        <div className="flex items-center gap-2.5 shrink-0">
          <button
            type="button"
            onClick={runDiffCheck}
            disabled={diffLoading}
            className="inline-flex items-center gap-1.5 rounded-md border border-slate-300 bg-white px-3.5 py-2 text-sm font-medium text-slate-700 transition-colors hover:bg-slate-50 disabled:opacity-50 whitespace-nowrap shrink-0"
          >
            <GitCompare className="h-4 w-4" />
            {diffLoading ? 'Checking Diff...' : 'Run Diff Gate'}
          </button>
          <button
            type="button"
            onClick={onRunVerify}
            disabled={verifying}
            className="inline-flex items-center gap-1.5 rounded-md bg-blue-600 px-4 py-2 text-sm font-medium text-white transition-colors hover:bg-blue-700 disabled:opacity-60 whitespace-nowrap shrink-0"
          >
            <Play className="h-4 w-4" />
            {verifying ? 'Running Suite...' : 'Run Verification'}
          </button>
        </div>
      </div>

      {/* Diff Gate result section if executed */}
      {diffOutput && (
        <section className="rounded-lg border border-slate-200 bg-white">
          <div className="flex items-center justify-between border-b border-slate-200 px-5 py-3.5">
            <div>
              <h2 className="text-sm font-semibold text-slate-900">Layer 2 Diff Gate Report</h2>
              <p className="text-xs text-slate-500 font-mono">
                python3 .agent/aos.py diff-check · {diffOutput.durationMs}ms
              </p>
            </div>
            <span
              className={`text-xs font-semibold ${
                diffOutput.result?.status === 'PASS' ? 'text-green-700' : 'text-amber-700'
              }`}
            >
              {String(diffOutput.result?.status || 'COMPLETED')}
            </span>
          </div>
          <div className="p-5">
            <pre className="max-h-56 overflow-auto rounded border border-slate-200 bg-slate-50 p-3.5 font-mono text-xs text-slate-800 whitespace-pre-wrap">
              {JSON.stringify(diffOutput.result, null, 2)}
            </pre>
          </div>
        </section>
      )}

      {/* Main Verification Results */}
      {!verifyResult && !verifying ? (
        <section className="rounded-lg border border-slate-200 bg-white px-6 py-14 text-center">
          <ShieldCheck className="mx-auto h-8 w-8 text-slate-400" />
          <h2 className="mt-3 text-base font-semibold text-slate-900">
            Ready to Run Governance Verification
          </h2>
          <p className="mx-auto mt-1 max-w-md text-sm text-slate-600">
            Executes <span className="font-mono text-slate-800">.agent/governance/verify.py</span> across all governance checks, golden routing evals, and mutation tests.
          </p>
          <button
            type="button"
            onClick={onRunVerify}
            className="mt-5 inline-flex items-center gap-2 rounded-md bg-blue-600 px-4 py-2 text-sm font-medium text-white hover:bg-blue-700 whitespace-nowrap"
          >
            <Play className="h-4 w-4" />
            Run Full Suite Now
          </button>
        </section>
      ) : verifying ? (
        <section className="rounded-lg border border-slate-200 bg-white p-6">
          <div className="text-sm font-medium text-slate-900">
            Executing 58 governance checks and 42 mutation tests...
          </div>
          <p className="mt-1 text-xs text-slate-500">
            Running live Python suite via <span className="font-mono">python3 .agent/aos.py verify</span>
          </p>
          <div className="mt-5 space-y-2.5 animate-pulse">
            {Array.from({ length: 6 }).map((_, idx) => (
              <div key={idx} className="h-9 rounded bg-slate-100" />
            ))}
          </div>
        </section>
      ) : verifyResult ? (
        <section className="rounded-lg border border-slate-200 bg-white">
          {/* Summary KPI strip */}
          <div className="grid grid-cols-2 divide-y divide-slate-200 border-b border-slate-200 sm:grid-cols-4 sm:divide-y-0 sm:divide-x">
            <div className="p-4">
              <div className="text-xs text-slate-500">Overall Result</div>
              <div
                className={`mt-1 text-base font-semibold ${
                  verifyResult.summary.overallPass ? 'text-green-700' : 'text-red-700'
                }`}
              >
                {verifyResult.summary.overallPass ? 'PASSED' : 'FAILED'}
              </div>
            </div>
            <div className="p-4">
              <div className="text-xs text-slate-500">Governance Checks</div>
              <div className="mt-1 text-base font-semibold text-slate-900 tabular-nums">
                {verifyResult.summary.governancePass} pass · {verifyResult.summary.governanceSkip} skip
              </div>
            </div>
            <div className="p-4">
              <div className="text-xs text-slate-500">Mutation Detection</div>
              <div className="mt-1 text-base font-semibold text-slate-900 tabular-nums">
                {verifyResult.summary.mutationsDetected} / {verifyResult.summary.mutationsTotal} detected
              </div>
            </div>
            <div className="p-4">
              <div className="text-xs text-slate-500">Execution Time</div>
              <div className="mt-1 font-mono text-base font-semibold text-slate-900 tabular-nums">
                {(verifyResult.durationMs / 1000).toFixed(2)}s
              </div>
            </div>
          </div>

          {/* Filter & Search Toolbar */}
          <div className="flex flex-col gap-3 border-b border-slate-200 px-5 py-3.5 sm:flex-row sm:items-center sm:justify-between">
            <div className="flex items-center gap-1 rounded-md bg-slate-100 p-1 self-start">
              {(
                [
                  { id: 'all', label: `All (${verifyResult.checks.length})` },
                  {
                    id: 'governance',
                    label: `Governance (${verifyResult.checks.filter((c) => c.category === 'governance').length})`,
                  },
                  {
                    id: 'mutation',
                    label: `Mutations (${verifyResult.checks.filter((c) => c.category === 'mutation').length})`,
                  },
                  {
                    id: 'failed',
                    label: `Failed (${verifyResult.checks.filter((c) => c.status === 'FAIL').length})`,
                  },
                ] as const
              ).map((tab) => (
                <button
                  key={tab.id}
                  type="button"
                  onClick={() => setFilter(tab.id)}
                  className={`rounded px-2.5 py-1 text-xs font-medium transition-colors whitespace-nowrap ${
                    filter === tab.id
                      ? 'bg-white text-slate-900 shadow-xs'
                      : 'text-slate-600 hover:text-slate-900'
                  }`}
                >
                  {tab.label}
                </button>
              ))}
            </div>

            <div className="relative w-full sm:w-64">
              <Search className="pointer-events-none absolute left-2.5 top-2.5 h-3.5 w-3.5 text-slate-400" />
              <input
                type="search"
                value={search}
                onChange={(e) => setSearch(e.target.value)}
                placeholder="Filter checks or mutations..."
                className="w-full rounded-md border border-slate-300 bg-white py-1.5 pl-8 pr-3 text-xs text-slate-900 placeholder:text-slate-400 focus:border-blue-600 focus:outline-none"
              />
            </div>
          </div>

          {/* Results table */}
          <div className="max-h-[460px] overflow-auto">
            {filteredChecks.length === 0 ? (
              <div className="px-5 py-10 text-center text-sm text-slate-500">
                No verification checks match the current filter.
              </div>
            ) : (
              <table className="w-full border-collapse text-left text-xs">
                <thead className="sticky top-0 border-b border-slate-200 bg-slate-50 text-slate-500">
                  <tr>
                    <th className="px-5 py-2.5 font-medium">ID</th>
                    <th className="px-3 py-2.5 font-medium">Category</th>
                    <th className="px-3 py-2.5 font-medium">Description</th>
                    <th className="px-5 py-2.5 font-medium text-right">Outcome</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-100">
                  {filteredChecks.map((check, i) => (
                    <tr key={`${check.id}-${i}`} className="hover:bg-slate-50/80">
                      <td className="px-5 py-2.5 font-mono font-medium text-slate-900 whitespace-nowrap">
                        {check.id}
                      </td>
                      <td className="px-3 py-2.5 capitalize text-slate-600 whitespace-nowrap">
                        {check.category}
                      </td>
                      <td className="px-3 py-2.5 text-slate-700">{check.detail}</td>
                      <td className="px-5 py-2.5 text-right font-mono font-medium whitespace-nowrap">
                        <span
                          className={
                            check.status === 'PASS'
                              ? 'text-green-700'
                              : check.status === 'FAIL'
                              ? 'text-red-700'
                              : 'text-amber-700'
                          }
                        >
                          {check.status}
                        </span>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            )}
          </div>

          {/* Expandable raw CLI output */}
          <div className="border-t border-slate-200 px-5 py-3">
            <button
              type="button"
              onClick={() => setShowRawLog((prev) => !prev)}
              className="inline-flex items-center gap-1.5 text-xs font-medium text-slate-600 hover:text-slate-900"
            >
              {showRawLog ? <ChevronDown className="h-3.5 w-3.5" /> : <ChevronRight className="h-3.5 w-3.5" />}
              {showRawLog ? 'Hide Raw Verification Output' : 'Show Raw Verification Output'}
            </button>
            {showRawLog && (
              <pre className="mt-3 max-h-72 overflow-auto rounded border border-slate-200 bg-slate-50 p-3.5 font-mono text-[11px] leading-relaxed text-slate-700 whitespace-pre-wrap">
                {verifyResult.rawOutput}
              </pre>
            )}
          </div>
        </section>
      ) : null}
    </div>
  );
}
