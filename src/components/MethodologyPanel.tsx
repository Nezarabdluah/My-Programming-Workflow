import { useState, useEffect, useMemo } from 'react';
import { Copy, Check, BookOpen, ChevronDown, ChevronRight, X } from 'lucide-react';
import type { MethodologyResponse, OverviewData } from '../types';

interface MethodologyPanelProps {
  overview: OverviewData;
}

type MethodologyTab = 'constitution' | 'roles' | 'context';
type RoleId = 'owner' | 'architect' | 'implementer' | 'auditor' | 'scout';
type EffortTier = 'Low' | 'Medium' | 'High';
type BoundaryState = 'mid_task' | 'batch_complete' | 'ready_for_audit';

const PILLARS = [
  {
    num: '01',
    title: 'Benchmark-First, Contextual Adaptation',
    summary:
      'Research proven industry standards (Clean Architecture, SOLID, OWASP, WCAG) before designing non-trivial work, then adapt deliberately to real project constraints instead of copying blindly or applying ad-hoc patches.',
  },
  {
    num: '02',
    title: 'Forensic Root-Cause Before Code',
    summary:
      'Treat every reported issue as a symptom until its root cause is proven from actual source code and real evidence. Weigh architectural alternatives before editing a single line.',
  },
  {
    num: '03',
    title: 'Engineering Candor (Anti-Sycophancy)',
    summary:
      'Challenge security, architectural, or unnecessary-complexity risks directly with concrete alternatives rather than agreeing out of politeness. Final authority always stays with the human Owner.',
  },
  {
    num: '04',
    title: 'Role Separation & Independent Audit (Author ≠ Reviewer)',
    summary:
      'Never let a single context plan, implement, and rubber-stamp its own work. Separate architectural planning, isolated scoped execution, and clean-context independent auditing.',
  },
  {
    num: '05',
    title: 'Proactive Context-Health & Handoff Discipline',
    summary:
      'Prevent context saturation proactively at task boundaries or near ~60% usage with a clear Continue / Compact / New Session decision and ready-to-copy handoff prompt.',
  },
  {
    num: '06',
    title: 'Institutional Regression Loop',
    summary:
      'Never close a real-world failure with a localized patch alone. Pair every defect fix with an automated regression test and a durable prevention rule so it never repeats.',
  },
];

const LIFECYCLE_STEPS = [
  {
    step: '01',
    title: 'Exploration, Global Benchmarking & Forensic Diagnosis',
    owner: 'Architect / Manager · High Effort',
    detail: 'Capture concrete evidence, inspect actual code deeply, and compare against proven industry standards to isolate the root cause.',
  },
  {
    step: '02',
    title: 'Brainstorming, Contextual Adaptation & Sign-Off',
    owner: 'Architect / Manager + Owner',
    detail: 'Debate alternatives with Engineering Candor, adapt to project constraints, obtain Owner sign-off, and record durable ADRs.',
  },
  {
    step: '03',
    title: 'Atomic Task Specs & Module Branch Setup',
    owner: 'Architect / Manager · High Effort',
    detail: 'Branch from main, split into atomic specs with strict file allowlists and exact verification commands, always ending with an Auditor task.',
  },
  {
    step: '04',
    title: 'Isolated Scoped Execution',
    owner: 'Implementer · Medium or High Effort',
    detail: 'Run in a fresh session on task/Txx-* (or non-overlapping git worktree, single-writer-per-file), write tests, commit once, and return git diff --stat + check results.',
  },
  {
    step: '05',
    title: 'Line-by-Line Engineering Review & Module Merge',
    owner: 'Architect / Manager · High Effort',
    detail: 'Audit the complete diff line by line, resolve defects without skipping tests or lint, fast-forward merge (--ff-only) into module branch, and update Live Status Log.',
  },
  {
    step: '06',
    title: 'Independent Auditor Gate & Isolated QA Verification',
    owner: 'Independent Auditor · High Effort (Clean Session)',
    detail: 'Inspect full main..module diff in a clean session, classify findings (P0/P1/P2), close critical issues with regression tests, run full local CI, and verify on isolated QA/staging.',
  },
  {
    step: '07',
    title: 'Safe Release & Rollback Checkpoint',
    owner: 'Owner Explicit Sign-Off',
    detail: 'Create an immutable rollback tag (pre-release-YYYY-MM-DD-*), merge to main, and execute git push or deploy strictly upon explicit Owner instruction.',
  },
];

const ROLES: Array<{
  id: RoleId;
  name: string;
  defaultEffort: EffortTier;
  effortLabel: string;
  ownership: string;
  prohibitions: string;
}> = [
  {
    id: 'owner',
    name: 'Owner (Navigator)',
    defaultEffort: 'High',
    effortLabel: 'Human Leadership',
    ownership:
      'Product priorities, architectural sign-off, session orchestration, and explicit authorization for main merges, git push, and destructive operations.',
    prohibitions: 'Final human decision authority.',
  },
  {
    id: 'architect',
    name: 'Architect / Manager',
    defaultEffort: 'High',
    effortLabel: 'High',
    ownership:
      'Deep research, forensic root-cause analysis, architecture design, atomic task specs, line-by-line diff review, --ff-only module merges, and Live Status Log updates.',
    prohibitions: 'No remote git push and no touching production data or environments without explicit Owner approval.',
  },
  {
    id: 'implementer',
    name: 'Implementer',
    defaultEffort: 'Medium',
    effortLabel: 'High (security/migrations) · Medium (isolated tasks)',
    ownership:
      'Isolated task branch or worktree, verbatim execution of one atomic spec within allowed files only, writing unit/regression tests, single clean commit, returning diff --stat + check output.',
    prohibitions: 'No edits outside the allowed file list, no unilateral architecture changes, and no verbose narrative reports.',
  },
  {
    id: 'auditor',
    name: 'Independent Auditor',
    defaultEffort: 'High',
    effortLabel: 'High',
    ownership:
      'Fresh clean session (wrote zero lines of the module), full diff security/architecture review, P0/P1/P2 triage, full local CI execution, and isolated QA/staging verification.',
    prohibitions: 'No merging into main and no deployment without explicit Owner approval.',
  },
  {
    id: 'scout',
    name: 'Scout / Assistant',
    defaultEffort: 'Low',
    effortLabel: 'Low–Medium',
    ownership:
      'Wide read-only codebase scans, log summarization, small mechanical fixes, and routine documentation updates.',
    prohibitions: 'No security or financial decisions and no authoring major architectural specs.',
  },
];

const GUARDRAILS = [
  'No direct commits on main, and no git push or deployment without explicit Owner approval.',
  'Production environments and production data are strictly off-limits — run all experiments and migrations on isolated QA/staging first.',
  'No "Done" without real executable evidence — never delete or skip failing tests and never disable lint rules to pass a build.',
  'Zero secrets inside the repository and zero raw technical error leaks to end users.',
];

const UI_ANNEX_PRINCIPLES = [
  { num: '01', name: 'Smart Defaults', detail: 'Pre-configure obvious settings cleanly without over-assuming or injecting fake data.' },
  { num: '02', name: 'One-Click Actionable Guidance', detail: 'Every error or missing prerequisite guides the user straight to the fix — zero walls of text or raw technical errors.' },
  { num: '03', name: 'Two-Layer Progressive Disclosure', detail: 'Keep ~95% of routine daily work clean with minimal clicks; place deep governance and advanced controls in a secondary layer.' },
  { num: '04', name: 'Zero Bloat', detail: 'Every element rendered on screen must perform a concrete user function.' },
  { num: '05', name: 'Single Logical Place', detail: 'Avoid duplicating the same action or configuration across multiple screens.' },
  { num: '06', name: 'Craftsmanship & Accessibility', detail: 'Verified light/dark contrast (never color-only state), clean print/export output, and complete loading, empty, and error states.' },
  { num: '07', name: 'Self-Guiding Interface', detail: 'Pair complex workflows with concise, contextual, up-to-date inline guidance.' },
  { num: '08', name: 'Mobile-First Ergonomics', detail: 'Zero horizontal overflow on narrow viewports, ≥ 44px touch targets, verified across desktop/mobile and light/dark modes.' },
];

export function MethodologyPanel({ overview }: MethodologyPanelProps) {
  const [activeTab, setActiveTab] = useState<MethodologyTab>('constitution');
  const [meta, setMeta] = useState<MethodologyResponse | null>(null);
  const [showUiAnnex, setShowUiAnnex] = useState(false);

  // Role & Kickoff Prompt Builder state
  const [selectedRole, setSelectedRole] = useState<RoleId>('architect');
  const [effortTier, setEffortTier] = useState<EffortTier>('High');
  const [taskScope, setTaskScope] = useState<string>(
    `${overview.taskContract.task_id}: ${overview.taskContract.title}`
  );
  const [allowedFiles, setAllowedFiles] = useState<string>(
    (overview.taskContract.affected_areas || []).slice(0, 3).join(', ')
  );
  const [copiedRolePrompt, setCopiedRolePrompt] = useState(false);

  // Context-Health Advisory state
  const [contextPct, setContextPct] = useState<number>(62);
  const [boundaryState, setBoundaryState] = useState<BoundaryState>('batch_complete');
  const [currentRole, setCurrentRole] = useState<RoleId>('implementer');
  const [copiedHandoff, setCopiedHandoff] = useState(false);

  // Inline source viewer modal/panel
  const [viewingPath, setViewingPath] = useState<string | null>(null);
  const [viewingContent, setViewingContent] = useState<string>('');
  const [viewingLoading, setViewingLoading] = useState(false);

  useEffect(() => {
    fetch('/api/methodology')
      .then((r) => r.json())
      .then((json: MethodologyResponse) => setMeta(json))
      .catch(() => setMeta(null));
  }, []);

  const openSource = async (relPath: string) => {
    setViewingPath(relPath);
    setViewingLoading(true);
    try {
      const resp = await fetch(`/api/knowledge/file?path=${encodeURIComponent(relPath)}`);
      const json = await resp.json();
      setViewingContent(json.content || json.error || '');
    } finally {
      setViewingLoading(false);
    }
  };

  const roleDetails = ROLES.find((r) => r.id === selectedRole) || ROLES[1];

  const kickoffPrompt = useMemo(() => {
    const scopeLine = taskScope.trim() || overview.taskContract.task_id;
    const filesLine = allowedFiles.trim() || '(specify exact allowed file paths)';
    if (selectedRole === 'owner') {
      return [
        `Owner (Navigator) Release & Governance Checklist`,
        `Task: ${scopeLine}`,
        `1. Confirm Architect / Manager diagnosed root cause and benchmarked alternatives before edits.`,
        `2. Verify Implementer stayed strictly within allowed files and returned real verification outputs.`,
        `3. Confirm clean-context Independent Auditor reviewed main..module diff and closed all P0 findings with regression tests.`,
        `4. Verify rollback tag (pre-release-YYYY-MM-DD-*) exists before authorizing merge to main, git push, or deployment.`,
      ].join('\n');
    }
    return [
      `Role: ${roleDetails.name}`,
      `Recommended Reasoning Effort: ${effortTier} (model-neutral — select runtime model externally)`,
      `Task: ${scopeLine}`,
      `Live Reconciliation: Read .agent/01-core/boot-manifest.md, active-tasks.md, project-context.md, and verify against \`git status\` and \`git log -n 5\`.`,
      selectedRole === 'implementer'
        ? `Allowed Files Only: ${filesLine}\nConstraints: Single clean commit on task branch, run real verification commands, return strictly \`git diff --stat\` + command outputs.`
        : selectedRole === 'auditor'
        ? `Audit Scope: Fresh clean-context review (Author ≠ Reviewer). Inspect full diff, classify findings as P0 / P1 / P2, run full local CI, and verify on isolated QA/staging.`
        : selectedRole === 'scout'
        ? `Scout Scope: Read-only targeted grep/diff scan. Return concise structured findings only — do not modify files or make architectural decisions.`
        : `Protocol: Apply Benchmark-First & Contextual Adaptation, Forensic Root-Cause before code, and Engineering Candor. Wait for Owner sign-off before any remote push or main merge.`,
    ].join('\n');
  }, [roleDetails.name, effortTier, taskScope, allowedFiles, selectedRole, overview.taskContract.task_id]);

  const contextAdvisory = useMemo(() => {
    if (boundaryState === 'ready_for_audit') {
      return {
        action: 'Open New Clean Session',
        tone: 'text-amber-700',
        reason: 'Author ≠ Reviewer requires an independent clean session with zero prior implementation context.',
        nextRole: 'Independent Auditor',
        nextEffort: 'High' as EffortTier,
      };
    }
    if (contextPct >= 75) {
      return {
        action: 'Open New Clean Session',
        tone: 'text-red-700',
        reason: 'Context saturation is high (≥ 75%). Persist evidence to Live Status Log and hand off to a fresh session.',
        nextRole: currentRole === 'implementer' ? 'Architect / Manager' : 'Implementer',
        nextEffort: 'High' as EffortTier,
      };
    }
    if (contextPct >= 58 || boundaryState === 'batch_complete') {
      return {
        action: 'Compact Context or Start Clean Session',
        tone: 'text-amber-700',
        reason: 'Approaching the ~60% context threshold or at a clean task boundary. Summarize durable state before continuing.',
        nextRole: currentRole === 'implementer' ? 'Architect / Manager' : 'Implementer',
        nextEffort: 'Medium' as EffortTier,
      };
    }
    return {
      action: 'Continue in Current Session',
      tone: 'text-green-700',
      reason: 'Context utilization is healthy and mid-task momentum is intact. Prefer git diff and targeted grep reads.',
      nextRole: ROLES.find((r) => r.id === currentRole)?.name || 'Implementer',
      nextEffort: 'Medium' as EffortTier,
    };
  }, [contextPct, boundaryState, currentRole]);

  const handoffPrompt = useMemo(() => {
    return [
      `[Context-Health Handoff Advisory]`,
      `Action: ${contextAdvisory.action} (Estimated Load: ${contextPct}%)`,
      `Next Role: ${contextAdvisory.nextRole} · Reasoning Effort: ${contextAdvisory.nextEffort}`,
      `Anchor: Reconcile .agent/04-memory/project-context.md & active-tasks.md against \`git status\` and \`git log -n 5\`.`,
      `Active Task: ${overview.taskContract.task_id} — ${overview.taskContract.title}`,
      `Rule: Unrecorded equals undone. Do not skip tests, disable lint, or push without explicit Owner instruction.`,
    ].join('\n');
  }, [contextAdvisory, contextPct, overview.taskContract.task_id, overview.taskContract.title]);

  const copyText = async (text: string, onSuccess: () => void) => {
    try {
      await navigator.clipboard.writeText(text);
      onSuccess();
    } catch {
      // Clipboard may be restricted in sandboxed iframes
    }
  };

  return (
    <div className="space-y-8">
      {/* Header + Segmented View Tabs */}
      <div className="flex flex-col gap-4 sm:flex-row sm:items-end sm:justify-between">
        <div>
          <h1 className="text-2xl font-semibold tracking-tight text-slate-900 text-balance">
            Engineering Methodology & Role Protocol
          </h1>
          <p className="mt-1 text-sm text-slate-600">
            Stack-agnostic, model-neutral operating constitution
            {meta && (
              <>
                <span className="mx-2 text-slate-300" aria-hidden="true">·</span>
                Boot budget <span className="font-mono tabular-nums text-slate-800">{meta.bootLines}/{meta.bootCap}</span> lines
                <span className="mx-2 text-slate-300" aria-hidden="true">·</span>
                {meta.sources.length} normative files wired
              </>
            )}
          </p>
        </div>

        <div className="flex items-center gap-1 rounded-md bg-slate-100 p-1 self-start">
          {(
            [
              { id: 'constitution', label: 'Constitution' },
              { id: 'roles', label: 'Roles & Prompts' },
              { id: 'context', label: 'Context Advisor' },
            ] as const
          ).map((tab) => (
            <button
              key={tab.id}
              type="button"
              onClick={() => setActiveTab(tab.id)}
              className={`rounded px-3 py-1.5 text-xs font-medium transition-colors whitespace-nowrap ${
                activeTab === tab.id
                  ? 'bg-white text-slate-900 shadow-xs'
                  : 'text-slate-600 hover:text-slate-900'
              }`}
            >
              {tab.label}
            </button>
          ))}
        </div>
      </div>

      {/* Inline Source Viewer if user clicked a .agent/ file */}
      {viewingPath && (
        <section className="rounded-lg border border-slate-200 bg-white">
          <div className="flex items-center justify-between border-b border-slate-200 px-5 py-3">
            <div className="min-w-0">
              <div className="text-xs font-medium text-slate-500">Live Repository Source</div>
              <div className="font-mono text-xs font-medium text-slate-900 truncate">{viewingPath}</div>
            </div>
            <button
              type="button"
              onClick={() => setViewingPath(null)}
              className="rounded p-1.5 text-slate-500 hover:bg-slate-100 hover:text-slate-900"
              aria-label="Close source preview"
            >
              <X className="h-4 w-4" />
            </button>
          </div>
          <div className="p-5">
            {viewingLoading ? (
              <div className="h-32 animate-pulse rounded bg-slate-100" />
            ) : (
              <pre className="max-h-80 overflow-auto rounded-md border border-slate-200 bg-slate-50 p-4 font-mono text-xs leading-relaxed text-slate-800 whitespace-pre-wrap">
                {viewingContent}
              </pre>
            )}
          </div>
        </section>
      )}

      {/* TAB 1: CONSTITUTION, LIFECYCLE, GUARDRAILS & OPTIONAL UI ANNEX */}
      {activeTab === 'constitution' && (
        <div className="space-y-8">
          {/* Six Pillars */}
          <section className="rounded-lg border border-slate-200 bg-white">
            <div className="flex items-center justify-between border-b border-slate-200 px-5 py-4">
              <div>
                <h2 className="text-base font-semibold text-slate-900">Six Pillars of Engineering Philosophy</h2>
                <p className="text-xs text-slate-500">
                  Correctness and Clean Architecture before speed · Model-neutral & project-agnostic
                </p>
              </div>
              <button
                type="button"
                onClick={() => openSource('.agent/01-core/collaboration-rules.md')}
                className="inline-flex items-center gap-1 text-xs font-medium text-blue-600 hover:text-blue-700 whitespace-nowrap shrink-0"
              >
                <BookOpen className="h-3.5 w-3.5" />
                View Source
              </button>
            </div>
            <div className="grid grid-cols-1 divide-y divide-slate-200 md:grid-cols-2 md:divide-y-0">
              {PILLARS.map((pillar, index) => (
                <div
                  key={pillar.num}
                  className={`p-5 ${index % 2 === 1 ? 'md:border-l md:border-slate-200' : ''} ${
                    index >= 2 ? 'md:border-t md:border-slate-200' : ''
                  }`}
                >
                  <div className="flex items-baseline gap-2.5">
                    <span className="font-mono text-xs font-semibold text-blue-600 tabular-nums">
                      {pillar.num}
                    </span>
                    <h3 className="text-sm font-semibold text-slate-900">{pillar.title}</h3>
                  </div>
                  <p className="mt-2 text-sm leading-relaxed text-slate-600">{pillar.summary}</p>
                </div>
              ))}
            </div>
          </section>

          {/* 7-Step End-to-End Lifecycle */}
          <section className="rounded-lg border border-slate-200 bg-white">
            <div className="flex items-center justify-between border-b border-slate-200 px-5 py-4">
              <div>
                <h2 className="text-base font-semibold text-slate-900">Seven-Step Delivery & Independent Audit Lifecycle</h2>
                <p className="text-xs text-slate-500 font-mono">.agent/03-workflows/multi-role-delivery.md</p>
              </div>
              <button
                type="button"
                onClick={() => openSource('.agent/03-workflows/multi-role-delivery.md')}
                className="inline-flex items-center gap-1 text-xs font-medium text-blue-600 hover:text-blue-700 whitespace-nowrap shrink-0"
              >
                <BookOpen className="h-3.5 w-3.5" />
                View Workflow
              </button>
            </div>
            <div className="divide-y divide-slate-100">
              {LIFECYCLE_STEPS.map((item) => (
                <div key={item.step} className="grid grid-cols-1 gap-2 px-5 py-3.5 sm:grid-cols-12 sm:items-start">
                  <div className="sm:col-span-4">
                    <div className="flex items-baseline gap-2">
                      <span className="font-mono text-xs font-semibold text-slate-400 tabular-nums">
                        {item.step}
                      </span>
                      <span className="text-sm font-medium text-slate-900">{item.title}</span>
                    </div>
                    <div className="mt-0.5 pl-6 text-xs text-slate-500">{item.owner}</div>
                  </div>
                  <p className="text-sm text-slate-600 sm:col-span-8">{item.detail}</p>
                </div>
              ))}
            </div>
          </section>

          {/* Safety Guardrails + Wired Sources */}
          <div className="grid grid-cols-1 gap-6 lg:grid-cols-12">
            <section className="rounded-lg border border-slate-200 bg-white lg:col-span-6">
              <div className="border-b border-slate-200 px-5 py-4">
                <h2 className="text-base font-semibold text-slate-900">Safety Guardrails (Red Lines)</h2>
                <p className="text-xs text-slate-500">Enforced across pre-tool hooks, Diff Gate, and governance checks</p>
              </div>
              <ul className="divide-y divide-slate-100 px-5">
                {GUARDRAILS.map((rule, idx) => (
                  <li key={idx} className="py-3 text-sm text-slate-700">
                    <span className="mr-2 font-mono text-xs font-semibold text-red-700 tabular-nums">
                      0{idx + 1}
                    </span>
                    {rule}
                  </li>
                ))}
              </ul>
            </section>

            <section className="rounded-lg border border-slate-200 bg-white lg:col-span-6">
              <div className="border-b border-slate-200 px-5 py-4">
                <h2 className="text-base font-semibold text-slate-900">Normative Sources in Repository</h2>
                <p className="text-xs text-slate-500">Hydrated on demand via Context Broker · Model-neutral verified (GOV-T58)</p>
              </div>
              <div className="divide-y divide-slate-100">
                {(meta?.sources || []).map((src) => (
                  <div key={src.path} className="flex items-center justify-between gap-3 px-5 py-2.5 text-xs">
                    <div className="min-w-0">
                      <div className="font-mono text-slate-800 truncate">{src.path}</div>
                      <div className="text-slate-500 tabular-nums">{src.lineCount} lines</div>
                    </div>
                    <button
                      type="button"
                      onClick={() => openSource(src.path)}
                      className="font-medium text-blue-600 hover:text-blue-700 whitespace-nowrap shrink-0"
                    >
                      Inspect
                    </button>
                  </div>
                ))}
              </div>
            </section>
          </div>

          {/* Optional Product & UX Annex (Progressive Disclosure — UI projects only) */}
          <section className="rounded-lg border border-slate-200 bg-white">
            <button
              type="button"
              onClick={() => setShowUiAnnex((prev) => !prev)}
              className="flex w-full items-center justify-between px-5 py-4 text-left hover:bg-slate-50/70 transition-colors"
            >
              <div>
                <h2 className="text-base font-semibold text-slate-900">
                  Optional Annex: 8-Principle Product & UX Craftsmanship
                </h2>
                <p className="text-xs text-slate-500">
                  Applies strictly to UI projects via <span className="font-mono">frontend</span> capability · Excluded from backend/CLI core
                </p>
              </div>
              <span className="inline-flex items-center gap-1 text-xs font-medium text-slate-600 whitespace-nowrap shrink-0">
                {showUiAnnex ? <ChevronDown className="h-4 w-4" /> : <ChevronRight className="h-4 w-4" />}
                {showUiAnnex ? 'Hide Annex' : 'Expand 8 Principles'}
              </span>
            </button>

            {showUiAnnex && (
              <div className="border-t border-slate-200">
                <div className="grid grid-cols-1 divide-y divide-slate-100 sm:grid-cols-2 sm:divide-y-0">
                  {UI_ANNEX_PRINCIPLES.map((item, idx) => (
                    <div
                      key={item.num}
                      className={`p-4 ${idx % 2 === 1 ? 'sm:border-l sm:border-slate-100' : ''} ${
                        idx >= 2 ? 'sm:border-t sm:border-slate-100' : ''
                      }`}
                    >
                      <div className="text-sm font-medium text-slate-900">
                        <span className="mr-2 font-mono text-xs text-slate-400 tabular-nums">{item.num}</span>
                        {item.name}
                      </div>
                      <p className="mt-1 text-xs leading-relaxed text-slate-600">{item.detail}</p>
                    </div>
                  ))}
                </div>
                <div className="flex justify-end border-t border-slate-100 px-5 py-3">
                  <button
                    type="button"
                    onClick={() => openSource('.agent/03-workflows/improve-user-experience.md')}
                    className="inline-flex items-center gap-1 text-xs font-medium text-blue-600 hover:text-blue-700"
                  >
                    <BookOpen className="h-3.5 w-3.5" />
                    Inspect improve-user-experience.md
                  </button>
                </div>
              </div>
            )}
          </section>
        </div>
      )}

      {/* TAB 2: FIVE-ROLE MATRIX & MODEL-NEUTRAL KICKOFF PROMPT BUILDER */}
      {activeTab === 'roles' && (
        <div className="space-y-6">
          <section className="rounded-lg border border-slate-200 bg-white overflow-hidden">
            <div className="border-b border-slate-200 px-5 py-4">
              <h2 className="text-base font-semibold text-slate-900">Five-Role Matrix & Reasoning Effort Tiers</h2>
              <p className="text-xs text-slate-500">
                Select any role to inspect boundaries and synthesize a model-neutral session kickoff prompt
              </p>
            </div>
            <div className="overflow-x-auto">
              <table className="w-full border-collapse text-left text-xs">
                <thead className="border-b border-slate-200 bg-slate-50 text-slate-500">
                  <tr>
                    <th className="px-5 py-2.5 font-medium">Role</th>
                    <th className="px-4 py-2.5 font-medium">Ownership & Permissions</th>
                    <th className="px-4 py-2.5 font-medium">Hard Prohibitions</th>
                    <th className="px-5 py-2.5 font-medium text-right">Effort Tier</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-100">
                  {ROLES.map((role) => {
                    const active = selectedRole === role.id;
                    return (
                      <tr
                        key={role.id}
                        onClick={() => {
                          setSelectedRole(role.id);
                          setEffortTier(role.defaultEffort);
                        }}
                        className={`cursor-pointer transition-colors ${
                          active ? 'bg-blue-50/70' : 'hover:bg-slate-50'
                        }`}
                      >
                        <td className="px-5 py-3 font-medium text-slate-900 whitespace-nowrap">
                          {role.name}
                        </td>
                        <td className="px-4 py-3 text-slate-700 max-w-md">{role.ownership}</td>
                        <td className="px-4 py-3 text-slate-600 max-w-xs">{role.prohibitions}</td>
                        <td className="px-5 py-3 text-right font-mono text-slate-800 whitespace-nowrap">
                          {role.effortLabel}
                        </td>
                      </tr>
                    );
                  })}
                </tbody>
              </table>
            </div>
          </section>

          {/* Kickoff Prompt Builder */}
          <section className="grid grid-cols-1 gap-6 lg:grid-cols-12">
            <div className="rounded-lg border border-slate-200 bg-white p-5 space-y-4 lg:col-span-5">
              <div>
                <h2 className="text-base font-semibold text-slate-900">Kickoff Prompt Parameters</h2>
                <p className="text-xs text-slate-500">Strictly model-neutral: emits role and effort tier only</p>
              </div>

              <div>
                <label className="block text-xs font-medium text-slate-700">Target Role</label>
                <div className="mt-1.5 flex flex-wrap gap-1.5">
                  {ROLES.filter((r) => r.id !== 'owner').map((role) => (
                    <button
                      key={role.id}
                      type="button"
                      onClick={() => {
                        setSelectedRole(role.id);
                        setEffortTier(role.defaultEffort);
                      }}
                      className={`rounded border px-2.5 py-1.5 text-xs font-medium transition-colors whitespace-nowrap ${
                        selectedRole === role.id
                          ? 'border-blue-600 bg-blue-50 text-blue-700'
                          : 'border-slate-200 bg-white text-slate-600 hover:text-slate-900'
                      }`}
                    >
                      {role.name}
                    </button>
                  ))}
                </div>
              </div>

              <div>
                <label className="block text-xs font-medium text-slate-700">Reasoning Effort Tier</label>
                <div className="mt-1.5 grid grid-cols-3 gap-1 rounded-md bg-slate-100 p-1">
                  {(['Low', 'Medium', 'High'] as const).map((tier) => (
                    <button
                      key={tier}
                      type="button"
                      onClick={() => setEffortTier(tier)}
                      className={`rounded px-2.5 py-1.5 text-xs font-medium transition-colors whitespace-nowrap ${
                        effortTier === tier
                          ? 'bg-white text-slate-900 shadow-xs'
                          : 'text-slate-600 hover:text-slate-900'
                      }`}
                    >
                      {tier}
                    </button>
                  ))}
                </div>
              </div>

              <div>
                <label htmlFor="prompt-scope" className="block text-xs font-medium text-slate-700">
                  Task Reference
                </label>
                <input
                  id="prompt-scope"
                  type="text"
                  value={taskScope}
                  onChange={(e) => setTaskScope(e.target.value)}
                  className="mt-1.5 w-full rounded-md border border-slate-300 bg-white px-3 py-1.5 text-xs font-mono text-slate-800 focus:border-blue-600 focus:outline-none"
                />
              </div>

              {selectedRole === 'implementer' && (
                <div>
                  <label htmlFor="prompt-files" className="block text-xs font-medium text-slate-700">
                    Allowed Files (Strict Allowlist)
                  </label>
                  <input
                    id="prompt-files"
                    type="text"
                    value={allowedFiles}
                    onChange={(e) => setAllowedFiles(e.target.value)}
                    className="mt-1.5 w-full rounded-md border border-slate-300 bg-white px-3 py-1.5 text-xs font-mono text-slate-800 focus:border-blue-600 focus:outline-none"
                  />
                </div>
              )}
            </div>

            <div className="rounded-lg border border-slate-200 bg-white lg:col-span-7 flex flex-col">
              <div className="flex items-center justify-between border-b border-slate-200 px-5 py-4">
                <div>
                  <h2 className="text-base font-semibold text-slate-900">Ready-to-Copy Session Prompt</h2>
                  <p className="text-xs text-slate-500">
                    {roleDetails.name} · Effort {effortTier}
                  </p>
                </div>
                <button
                  type="button"
                  onClick={() =>
                    copyText(kickoffPrompt, () => {
                      setCopiedRolePrompt(true);
                      setTimeout(() => setCopiedRolePrompt(false), 1800);
                    })
                  }
                  className="inline-flex items-center gap-1.5 rounded-md border border-slate-300 bg-white px-3 py-1.5 text-xs font-medium text-slate-700 hover:bg-slate-50 whitespace-nowrap shrink-0"
                >
                  {copiedRolePrompt ? (
                    <Check className="h-3.5 w-3.5 text-green-600" />
                  ) : (
                    <Copy className="h-3.5 w-3.5" />
                  )}
                  {copiedRolePrompt ? 'Copied' : 'Copy Prompt'}
                </button>
              </div>
              <div className="p-5 flex-1">
                <pre className="h-full min-h-48 overflow-auto rounded-md border border-slate-200 bg-slate-50 p-4 font-mono text-xs leading-relaxed text-slate-800 whitespace-pre-wrap">
                  {kickoffPrompt}
                </pre>
              </div>
            </div>
          </section>
        </div>
      )}

      {/* TAB 3: PROACTIVE CONTEXT-HEALTH & ~60% HANDOFF ADVISOR */}
      {activeTab === 'context' && (
        <div className="grid grid-cols-1 gap-6 lg:grid-cols-12">
          <section className="rounded-lg border border-slate-200 bg-white p-5 space-y-5 lg:col-span-5">
            <div>
              <h2 className="text-base font-semibold text-slate-900">Session Telemetry Inputs</h2>
              <p className="text-xs text-slate-500">
                Evaluate the ~60% proactive threshold and Author ≠ Reviewer handoff boundary
              </p>
            </div>

            <div>
              <div className="flex items-center justify-between text-xs font-medium text-slate-700">
                <label htmlFor="ctx-pct">Estimated Context Utilization</label>
                <span className="font-mono tabular-nums text-slate-900">{contextPct}%</span>
              </div>
              <input
                id="ctx-pct"
                type="range"
                min={10}
                max={95}
                step={1}
                value={contextPct}
                onChange={(e) => setContextPct(Number(e.target.value))}
                className="mt-2 w-full accent-blue-600"
              />
              <div className="mt-1 flex justify-between font-mono text-[11px] text-slate-400 tabular-nums">
                <span>10% Healthy</span>
                <span>60% Advisory</span>
                <span>95% Saturated</span>
              </div>
            </div>

            <div>
              <label className="block text-xs font-medium text-slate-700">Task Boundary State</label>
              <div className="mt-1.5 space-y-1.5">
                {(
                  [
                    { id: 'mid_task', label: 'Mid-Task (Active Implementation)' },
                    { id: 'batch_complete', label: 'Task / Batch Completed' },
                    { id: 'ready_for_audit', label: 'Module Complete — Ready for Audit' },
                  ] as const
                ).map((item) => (
                  <button
                    key={item.id}
                    type="button"
                    onClick={() => setBoundaryState(item.id)}
                    className={`w-full rounded-md border px-3 py-2 text-left text-xs font-medium transition-colors ${
                      boundaryState === item.id
                        ? 'border-blue-600 bg-blue-50 text-blue-700'
                        : 'border-slate-200 bg-white text-slate-700 hover:bg-slate-50'
                    }`}
                  >
                    {item.label}
                  </button>
                ))}
              </div>
            </div>

            <div>
              <label htmlFor="cur-role" className="block text-xs font-medium text-slate-700">
                Current Active Role
              </label>
              <select
                id="cur-role"
                value={currentRole}
                onChange={(e) => setCurrentRole(e.target.value as RoleId)}
                className="mt-1.5 w-full rounded-md border border-slate-300 bg-white px-2.5 py-2 text-xs text-slate-900 focus:border-blue-600 focus:outline-none"
              >
                <option value="architect">Architect / Manager</option>
                <option value="implementer">Implementer</option>
                <option value="auditor">Independent Auditor</option>
                <option value="scout">Scout / Assistant</option>
              </select>
            </div>
          </section>

          <section className="rounded-lg border border-slate-200 bg-white lg:col-span-7 flex flex-col">
            <div className="border-b border-slate-200 px-5 py-4">
              <div className="text-xs font-medium text-slate-500">Recommended Action</div>
              <div className={`mt-1 text-lg font-semibold ${contextAdvisory.tone}`}>
                {contextAdvisory.action}
              </div>
              <p className="mt-1 text-sm text-slate-600">{contextAdvisory.reason}</p>
              <div className="mt-3 flex flex-wrap gap-4 text-xs text-slate-600">
                <span>
                  Next Role: <strong className="font-medium text-slate-900">{contextAdvisory.nextRole}</strong>
                </span>
                <span aria-hidden="true" className="text-slate-300">·</span>
                <span>
                  Effort Tier: <strong className="font-mono font-medium text-slate-900">{contextAdvisory.nextEffort}</strong>
                </span>
              </div>
            </div>

            <div className="p-5 flex-1 flex flex-col">
              <div className="mb-2.5 flex items-center justify-between">
                <span className="text-xs font-medium text-slate-700">Handoff Advisory Prompt</span>
                <button
                  type="button"
                  onClick={() =>
                    copyText(handoffPrompt, () => {
                      setCopiedHandoff(true);
                      setTimeout(() => setCopiedHandoff(false), 1800);
                    })
                  }
                  className="inline-flex items-center gap-1.5 rounded-md border border-slate-300 bg-white px-3 py-1.5 text-xs font-medium text-slate-700 hover:bg-slate-50 whitespace-nowrap shrink-0"
                >
                  {copiedHandoff ? <Check className="h-3.5 w-3.5 text-green-600" /> : <Copy className="h-3.5 w-3.5" />}
                  {copiedHandoff ? 'Copied' : 'Copy Handoff'}
                </button>
              </div>
              <pre className="flex-1 min-h-40 overflow-auto rounded-md border border-slate-200 bg-slate-50 p-4 font-mono text-xs leading-relaxed text-slate-800 whitespace-pre-wrap">
                {handoffPrompt}
              </pre>
            </div>
          </section>
        </div>
      )}
    </div>
  );
}
