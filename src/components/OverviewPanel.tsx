import { ArrowRight, CheckCircle2, AlertTriangle, XCircle, RefreshCw } from 'lucide-react';
import type { OverviewData, SectionId, VerifyResponse } from '../types';

interface OverviewPanelProps {
  data: OverviewData;
  verifyResult: VerifyResponse | null;
  verifying: boolean;
  refreshing: boolean;
  onRefresh: () => void;
  onRunVerify: () => void;
  onNavigate: (section: SectionId) => void;
}

export function OverviewPanel({
  data,
  verifyResult,
  verifying,
  refreshing,
  onRefresh,
  onRunVerify,
  onNavigate,
}: OverviewPanelProps) {
  const { doctor, gate, sync, taskContract, project, knowledgeStats } = data;
  const activeRisks = Object.entries(taskContract.risk || {})
    .filter(([, enabled]) => enabled)
    .map(([flag]) => flag.replace(/_/g, ' '));

  const doctorHealthy = doctor.status === 'HEALTHY';
  const gateReady = gate.status === 'READY';
  const syncHealthy = sync.status === 'PASS' && (sync.drifted?.length ?? 0) === 0;

  return (
    <div className="space-y-8">
      {/* Header summary row */}
      <div className="flex flex-col gap-4 sm:flex-row sm:items-end sm:justify-between">
        <div>
          <h1 className="text-2xl font-semibold tracking-tight text-slate-900 text-balance">
            Agent Operating System Overview
          </h1>
          <p className="mt-1 text-sm text-slate-600">
            Live runtime state from <span className="font-mono text-slate-800">.agent/</span>
            <span className="mx-2 text-slate-300" aria-hidden="true">·</span>
            Release {data.version}
            <span className="mx-2 text-slate-300" aria-hidden="true">·</span>
            Project {project.project_id}
          </p>
        </div>
        <button
          type="button"
          onClick={onRefresh}
          disabled={refreshing}
          className="inline-flex items-center gap-2 self-start rounded-md border border-slate-300 bg-white px-3.5 py-2 text-sm font-medium text-slate-700 transition-colors hover:bg-slate-50 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-blue-600 disabled:opacity-50 whitespace-nowrap shrink-0"
        >
          <RefreshCw className={`h-4 w-4 ${refreshing ? 'animate-spin' : ''}`} />
          Refresh State
        </button>
      </div>

      {/* Primary KPI strip (flat single-elevation grid with hairline dividers) */}
      <div className="grid grid-cols-1 divide-y divide-slate-200 rounded-lg border border-slate-200 bg-white sm:grid-cols-2 sm:divide-y-0 lg:grid-cols-4 lg:divide-x">
        <div className="p-5">
          <div className="text-xs font-medium text-slate-500">Execution Gate</div>
          <div className="mt-2 flex items-center gap-2">
            {gateReady ? (
              <CheckCircle2 className="h-4 w-4 text-green-600 shrink-0" />
            ) : (
              <XCircle className="h-4 w-4 text-red-600 shrink-0" />
            )}
            <span className="text-xl font-semibold text-slate-900 tabular-nums">
              {gate.status || 'UNKNOWN'}
            </span>
          </div>
          <div className="mt-1.5 text-xs text-slate-600">
            Mode {gate.execution_mode || 'N/A'}
            <span className="mx-1.5 text-slate-300" aria-hidden="true">·</span>
            Budget <span className="font-mono tabular-nums">{gate.budget_lines ?? 0}</span> lines
          </div>
        </div>

        <div className="p-5">
          <div className="text-xs font-medium text-slate-500">System Doctor</div>
          <div className="mt-2 flex items-center gap-2">
            {doctorHealthy ? (
              <CheckCircle2 className="h-4 w-4 text-green-600 shrink-0" />
            ) : (
              <AlertTriangle className="h-4 w-4 text-amber-600 shrink-0" />
            )}
            <span className="text-xl font-semibold text-slate-900 tabular-nums">
              {doctor.status}
            </span>
          </div>
          <div className="mt-1.5 text-xs text-slate-600 tabular-nums">
            {doctor.issues_count} issues
            <span className="mx-1.5 text-slate-300" aria-hidden="true">·</span>
            {doctor.warnings_count} warnings
          </div>
        </div>

        <div className="p-5">
          <div className="text-xs font-medium text-slate-500">IDE Adapters</div>
          <div className="mt-2 flex items-center gap-2">
            {syncHealthy ? (
              <CheckCircle2 className="h-4 w-4 text-green-600 shrink-0" />
            ) : (
              <AlertTriangle className="h-4 w-4 text-amber-600 shrink-0" />
            )}
            <span className="text-xl font-semibold text-slate-900 tabular-nums">
              {sync.synced?.length ?? 0} synced
            </span>
          </div>
          <div className="mt-1.5 text-xs text-slate-600 tabular-nums">
            {sync.drifted?.length ?? 0} drifted
            <span className="mx-1.5 text-slate-300" aria-hidden="true">·</span>
            Zero-drift policy
          </div>
        </div>

        <div className="p-5">
          <div className="text-xs font-medium text-slate-500">Knowledge Graph</div>
          <div className="mt-2 text-xl font-semibold text-slate-900 tabular-nums">
            {knowledgeStats.totalLessons} lessons
          </div>
          <div className="mt-1.5 text-xs text-slate-600 tabular-nums">
            {knowledgeStats.constitutionsCount} constitutions
            <span className="mx-1.5 text-slate-300" aria-hidden="true">·</span>
            {data.capabilities.length} capabilities
          </div>
        </div>
      </div>

      {/* Active Task Contract + Last Governance Verification */}
      <div className="grid grid-cols-1 gap-6 lg:grid-cols-12">
        <section className="rounded-lg border border-slate-200 bg-white lg:col-span-7">
          <div className="flex items-center justify-between border-b border-slate-200 px-5 py-4">
            <div>
              <h2 className="text-base font-semibold text-slate-900">Active Task Contract</h2>
              <p className="text-xs text-slate-500 font-mono">.agent/task-contracts/current.json</p>
            </div>
            <button
              type="button"
              onClick={() => onNavigate('gate')}
              className="inline-flex items-center gap-1 text-xs font-medium text-blue-600 hover:text-blue-700 whitespace-nowrap shrink-0"
            >
              Simulate Gate
              <ArrowRight className="h-3.5 w-3.5" />
            </button>
          </div>

          <div className="divide-y divide-slate-100 px-5">
            <div className="py-3.5">
              <div className="text-xs text-slate-500">Task</div>
              <div className="mt-1 text-sm font-medium text-slate-900">
                <span className="font-mono text-slate-700 mr-2">{taskContract.task_id}</span>
                {taskContract.title}
              </div>
            </div>

            <div className="grid grid-cols-1 gap-4 py-3.5 sm:grid-cols-3">
              <div>
                <div className="text-xs text-slate-500">Classification</div>
                <div className="mt-1 text-sm font-medium capitalize text-slate-900">
                  {taskContract.classification}
                </div>
              </div>
              <div>
                <div className="text-xs text-slate-500">Approval Provenance</div>
                <div className="mt-1 text-sm font-medium text-slate-900">
                  {taskContract.approval?.provenance} · {taskContract.approval?.status}
                </div>
              </div>
              <div>
                <div className="text-xs text-slate-500">Resolved Resources</div>
                <div className="mt-1 text-sm font-medium text-slate-900 tabular-nums">
                  {gate.resources?.length ?? 0} files
                </div>
              </div>
            </div>

            <div className="py-3.5">
              <div className="text-xs text-slate-500">Effective Capabilities</div>
              <div className="mt-1 text-sm text-slate-800">
                {(gate.effective_capabilities || taskContract.capabilities).join(' · ')}
              </div>
            </div>

            <div className="py-3.5">
              <div className="text-xs text-slate-500">Declared Risk Flags</div>
              <div className="mt-1 text-sm text-slate-800">
                {activeRisks.length > 0 ? activeRisks.join(' · ') : 'None declared'}
              </div>
            </div>

            <div className="py-3.5">
              <div className="text-xs text-slate-500">Approval Reference</div>
              <div className="mt-1 text-sm text-slate-700">
                {taskContract.approval?.reference}
              </div>
            </div>
          </div>
        </section>

        <section className="flex flex-col justify-between rounded-lg border border-slate-200 bg-white lg:col-span-5">
          <div>
            <div className="flex items-center justify-between border-b border-slate-200 px-5 py-4">
              <div>
                <h2 className="text-base font-semibold text-slate-900">Governance Suite</h2>
                <p className="text-xs text-slate-500 font-mono">python3 .agent/aos.py verify</p>
              </div>
              <button
                type="button"
                onClick={() => onNavigate('governance')}
                className="inline-flex items-center gap-1 text-xs font-medium text-blue-600 hover:text-blue-700 whitespace-nowrap shrink-0"
              >
                Open Suite
                <ArrowRight className="h-3.5 w-3.5" />
              </button>
            </div>

            <div className="p-5">
              {verifyResult ? (
                <div className="space-y-4">
                  <div className="flex items-center justify-between">
                    <span className="text-sm font-medium text-slate-900">
                      {verifyResult.summary.overallPass ? 'Full verification passed' : 'Verification reported issues'}
                    </span>
                    <span className="font-mono text-xs text-slate-500 tabular-nums">
                      {(verifyResult.durationMs / 1000).toFixed(2)}s
                    </span>
                  </div>
                  <div className="grid grid-cols-2 gap-4 border-t border-slate-100 pt-4">
                    <div>
                      <div className="text-xs text-slate-500">Governance Checks</div>
                      <div className="mt-1 text-lg font-semibold text-green-700 tabular-nums">
                        {verifyResult.summary.governancePass} pass
                      </div>
                      <div className="text-xs text-slate-500 tabular-nums">
                        {verifyResult.summary.governanceSkip} skipped · {verifyResult.summary.governanceFail} failed
                      </div>
                    </div>
                    <div>
                      <div className="text-xs text-slate-500">Mutation Detection</div>
                      <div className="mt-1 text-lg font-semibold text-green-700 tabular-nums">
                        {verifyResult.summary.mutationsDetected}/{verifyResult.summary.mutationsTotal}
                      </div>
                      <div className="text-xs text-slate-500 tabular-nums">
                        {verifyResult.summary.mutationsMissed} missed
                      </div>
                    </div>
                  </div>
                </div>
              ) : (
                <div className="space-y-3">
                  <p className="text-sm text-slate-600">
                    Run the full governance suite, 16 Golden Routing Evals, and mutation tests directly against this repository.
                  </p>
                  <button
                    type="button"
                    onClick={onRunVerify}
                    disabled={verifying}
                    className="inline-flex items-center justify-center rounded-md bg-blue-600 px-4 py-2 text-sm font-medium text-white transition-colors hover:bg-blue-700 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-blue-600 disabled:opacity-60 whitespace-nowrap shrink-0"
                  >
                    {verifying ? 'Running Verification...' : 'Run Full Verification'}
                  </button>
                </div>
              )}
            </div>
          </div>

          <div className="border-t border-slate-200 px-5 py-4">
            <div className="text-xs font-medium text-slate-500">Registered Verification Commands</div>
            <div className="mt-2 space-y-1.5">
              {Object.entries(project.commands || {}).map(([name, cmd]) => (
                <div key={name} className="text-xs">
                  <span className="font-mono font-medium text-slate-800">{name}</span>
                  <div className="truncate font-mono text-slate-500" title={cmd}>
                    {cmd}
                  </div>
                </div>
              ))}
            </div>
          </div>
        </section>
      </div>

      {/* Managed AI Tool Adapters Table */}
      <section className="rounded-lg border border-slate-200 bg-white">
        <div className="flex items-center justify-between border-b border-slate-200 px-5 py-4">
          <div>
            <h2 className="text-base font-semibold text-slate-900">Managed Tool Adapters</h2>
            <p className="text-xs text-slate-500">
              Verified via <span className="font-mono">adapter_sync.py</span> single-source parity check
            </p>
          </div>
          <span className="text-xs font-medium text-green-700">
            {syncHealthy ? 'All Synced' : `${sync.drifted?.length ?? 0} Drifted`}
          </span>
        </div>

        <div className="overflow-x-auto">
          <table className="w-full border-collapse text-left text-sm">
            <thead>
              <tr className="border-b border-slate-200 bg-slate-50 text-xs font-medium text-slate-500">
                <th className="px-5 py-2.5">Adapter File</th>
                <th className="px-5 py-2.5">Target Tool</th>
                <th className="px-5 py-2.5 text-right">Sync Status</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {(sync.synced || []).map((adapterPath) => (
                <tr key={adapterPath} className="hover:bg-slate-50/70">
                  <td className="px-5 py-2.5 font-mono text-xs text-slate-800">{adapterPath}</td>
                  <td className="px-5 py-2.5 text-xs text-slate-600">{describeAdapter(adapterPath)}</td>
                  <td className="px-5 py-2.5 text-right text-xs font-medium text-green-700">Synced</td>
                </tr>
              ))}
              {(sync.drifted || []).map((item) => (
                <tr key={item.path} className="bg-red-50/40">
                  <td className="px-5 py-2.5 font-mono text-xs text-slate-800">{item.path}</td>
                  <td className="px-5 py-2.5 text-xs text-red-700">{item.reason}</td>
                  <td className="px-5 py-2.5 text-right text-xs font-medium text-red-700">Drifted</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </section>
    </div>
  );
}

function describeAdapter(filePath: string): string {
  if (filePath.includes('CLAUDE')) return 'Claude Code root adapter';
  if (filePath.includes('.claude/settings')) return 'Claude Code pre-tool & stop hooks';
  if (filePath.includes('AGENTS')) return 'Universal AGENTS.md runtime contract';
  if (filePath.includes('.cursor/rules')) return 'Cursor project rule module';
  if (filePath.includes('.cursorrules')) return 'Cursor legacy root rules';
  if (filePath.includes('.windsurf/rules')) return 'Windsurf rule module';
  if (filePath.includes('.windsurfrules')) return 'Windsurf legacy root rules';
  if (filePath.includes('copilot')) return 'GitHub Copilot instructions';
  return 'Managed IDE adapter';
}
