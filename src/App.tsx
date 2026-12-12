import { useState, useEffect, useCallback } from 'react';
import {
  LayoutDashboard,
  Compass,
  SlidersHorizontal,
  ShieldCheck,
  BookOpen,
  Database,
  Menu,
  X,
  Play,
} from 'lucide-react';
import type { OverviewData, SectionId, VerifyResponse } from './types';
import { OverviewPanel } from './components/OverviewPanel';
import { MethodologyPanel } from './components/MethodologyPanel';
import { GateSimulatorPanel } from './components/GateSimulatorPanel';
import { GovernancePanel } from './components/GovernancePanel';
import { KnowledgePanel } from './components/KnowledgePanel';
import { MemoryMcpPanel } from './components/MemoryMcpPanel';

const NAV_ITEMS: Array<{ id: SectionId; label: string; icon: typeof LayoutDashboard }> = [
  { id: 'overview', label: 'Overview', icon: LayoutDashboard },
  { id: 'methodology', label: 'Methodology & Roles', icon: Compass },
  { id: 'gate', label: 'Gate & Hydrator', icon: SlidersHorizontal },
  { id: 'governance', label: 'Governance Suite', icon: ShieldCheck },
  { id: 'knowledge', label: 'Knowledge Base', icon: BookOpen },
  { id: 'memory', label: 'Memory & MCP', icon: Database },
];

export default function App() {
  const [activeSection, setActiveSection] = useState<SectionId>('overview');
  const [mobileMenuOpen, setMobileMenuOpen] = useState(false);

  const [overview, setOverview] = useState<OverviewData | null>(null);
  const [loading, setLoading] = useState(true);
  const [refreshing, setRefreshing] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const [verifyResult, setVerifyResult] = useState<VerifyResponse | null>(null);
  const [verifying, setVerifying] = useState(false);

  const loadOverview = useCallback(async (isRefresh = false) => {
    if (isRefresh) setRefreshing(true);
    else setLoading(true);
    setError(null);
    try {
      const resp = await fetch('/api/overview');
      if (!resp.ok) {
        throw new Error(`Overview API returned HTTP ${resp.status}`);
      }
      const json = (await resp.json()) as OverviewData;
      setOverview(json);
    } catch (err: unknown) {
      setError(err instanceof Error ? err.message : 'Unable to reach AOS backend');
    } finally {
      setLoading(false);
      setRefreshing(false);
    }
  }, []);

  useEffect(() => {
    loadOverview(false);
  }, [loadOverview]);

  const handleRunVerify = useCallback(async () => {
    setVerifying(true);
    try {
      const resp = await fetch('/api/verify', { method: 'POST' });
      const json = (await resp.json()) as VerifyResponse;
      setVerifyResult(json);
    } finally {
      setVerifying(false);
    }
  }, []);

  const handleSelectSection = (id: SectionId) => {
    setActiveSection(id);
    setMobileMenuOpen(false);
  };

  const activeNav = NAV_ITEMS.find((item) => item.id === activeSection) || NAV_ITEMS[0];

  return (
    <div className="min-h-screen bg-slate-50 text-slate-900 flex">
      {/* Desktop Sidebar */}
      <aside className="hidden lg:flex lg:w-64 lg:flex-col lg:fixed lg:inset-y-0 border-r border-slate-200 bg-white">
        <div className="flex h-14 items-center border-b border-slate-200 px-5">
          <span className="text-base font-bold tracking-tight text-slate-900 whitespace-nowrap">
            AOS Control Center
          </span>
        </div>

        <nav className="flex-1 space-y-1 px-3 py-4" aria-label="Primary Navigation">
          {NAV_ITEMS.map((item) => {
            const Icon = item.icon;
            const isActive = activeSection === item.id;
            return (
              <button
                key={item.id}
                type="button"
                onClick={() => handleSelectSection(item.id)}
                className={`flex w-full items-center gap-2.5 rounded-md px-3 py-2 text-sm font-medium transition-colors whitespace-nowrap ${
                  isActive
                    ? 'bg-blue-50 text-blue-700'
                    : 'text-slate-600 hover:bg-slate-100 hover:text-slate-900'
                }`}
              >
                <Icon className="h-4 w-4 shrink-0" />
                <span>{item.label}</span>
              </button>
            );
          })}
        </nav>

        <div className="border-t border-slate-200 px-5 py-4 text-xs text-slate-500">
          <div className="font-medium text-slate-700">
            AOS {overview ? `v${overview.version}` : 'v9.0.0'}
          </div>
          <div className="mt-0.5 truncate font-mono text-[11px]">
            {overview?.project?.project_id || 'my-programming-workflow'}
          </div>
        </div>
      </aside>

      {/* Mobile Drawer */}
      {mobileMenuOpen && (
        <div className="fixed inset-0 z-40 flex lg:hidden">
          <div
            className="fixed inset-0 bg-slate-900/30"
            onClick={() => setMobileMenuOpen(false)}
            aria-hidden="true"
          />
          <aside className="relative z-50 flex w-64 max-w-xs flex-col bg-white border-r border-slate-200">
            <div className="flex h-14 items-center justify-between border-b border-slate-200 px-5">
              <span className="text-base font-bold tracking-tight text-slate-900 whitespace-nowrap">
                AOS Control Center
              </span>
              <button
                type="button"
                onClick={() => setMobileMenuOpen(false)}
                className="rounded p-1.5 text-slate-500 hover:bg-slate-100 hover:text-slate-900"
                aria-label="Close navigation"
              >
                <X className="h-4 w-4" />
              </button>
            </div>
            <nav className="flex-1 space-y-1 px-3 py-4">
              {NAV_ITEMS.map((item) => {
                const Icon = item.icon;
                const isActive = activeSection === item.id;
                return (
                  <button
                    key={item.id}
                    type="button"
                    onClick={() => handleSelectSection(item.id)}
                    className={`flex w-full items-center gap-2.5 rounded-md px-3 py-2.5 text-sm font-medium transition-colors whitespace-nowrap ${
                      isActive
                        ? 'bg-blue-50 text-blue-700'
                        : 'text-slate-600 hover:bg-slate-100 hover:text-slate-900'
                    }`}
                  >
                    <Icon className="h-4 w-4 shrink-0" />
                    <span>{item.label}</span>
                  </button>
                );
              })}
            </nav>
          </aside>
        </div>
      )}

      {/* Main Content Area */}
      <div className="flex min-w-0 flex-1 flex-col lg:pl-64">
        {/* Top Bar Contract: Breadcrumb trail left, single primary action right */}
        <header className="sticky top-0 z-20 flex h-14 items-center justify-between gap-4 border-b border-slate-200 bg-white px-4 sm:px-6 lg:px-8">
          <div className="flex items-center gap-3 min-w-0">
            <button
              type="button"
              onClick={() => setMobileMenuOpen(true)}
              className="rounded-md p-1.5 text-slate-600 hover:bg-slate-100 lg:hidden"
              aria-label="Open navigation"
            >
              <Menu className="h-5 w-5" />
            </button>
            <div className="flex items-center gap-2 text-sm min-w-0 truncate">
              <span className="text-slate-500 whitespace-nowrap">AOS Control Center</span>
              <span className="text-slate-300" aria-hidden="true">/</span>
              <span className="font-medium text-slate-900 truncate">{activeNav.label}</span>
            </div>
          </div>

          <button
            type="button"
            onClick={() => {
              setActiveSection('governance');
              handleRunVerify();
            }}
            disabled={verifying}
            className="inline-flex items-center gap-1.5 rounded-md bg-blue-600 px-3.5 py-1.5 text-xs font-medium text-white transition-colors hover:bg-blue-700 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-blue-600 disabled:opacity-60 whitespace-nowrap shrink-0"
          >
            <Play className="h-3.5 w-3.5" />
            {verifying ? 'Verifying...' : 'Run Verification'}
          </button>
        </header>

        <main className="mx-auto w-full max-w-6xl flex-1 px-4 py-7 sm:px-6 lg:px-8">
          {loading ? (
            <div className="space-y-6 animate-pulse">
              <div className="h-8 w-72 rounded bg-slate-200" />
              <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-4">
                {Array.from({ length: 4 }).map((_, i) => (
                  <div key={i} className="h-24 rounded-lg bg-slate-200" />
                ))}
              </div>
              <div className="h-72 rounded-lg bg-slate-200" />
            </div>
          ) : error || !overview ? (
            <div className="rounded-lg border border-red-200 bg-white p-6">
              <h2 className="text-base font-semibold text-red-700">Unable to load AOS runtime state</h2>
              <p className="mt-1 text-sm text-slate-600">{error}</p>
              <button
                type="button"
                onClick={() => loadOverview(false)}
                className="mt-4 rounded-md bg-blue-600 px-4 py-2 text-sm font-medium text-white hover:bg-blue-700"
              >
                Retry Connection
              </button>
            </div>
          ) : (
            <>
              {activeSection === 'overview' && (
                <OverviewPanel
                  data={overview}
                  verifyResult={verifyResult}
                  verifying={verifying}
                  refreshing={refreshing}
                  onRefresh={() => loadOverview(true)}
                  onRunVerify={handleRunVerify}
                  onNavigate={handleSelectSection}
                />
              )}
              {activeSection === 'methodology' && <MethodologyPanel overview={overview} />}
              {activeSection === 'gate' && <GateSimulatorPanel overview={overview} />}
              {activeSection === 'governance' && (
                <GovernancePanel
                  verifyResult={verifyResult}
                  verifying={verifying}
                  onRunVerify={handleRunVerify}
                />
              )}
              {activeSection === 'knowledge' && <KnowledgePanel />}
              {activeSection === 'memory' && <MemoryMcpPanel />}
            </>
          )}
        </main>
      </div>
    </div>
  );
}
