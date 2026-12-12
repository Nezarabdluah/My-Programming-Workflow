import { useState, useEffect } from 'react';
import { Copy, Check, Terminal } from 'lucide-react';
import type { McpResponse, MemoryDoc, TechProfile } from '../types';

export function MemoryMcpPanel() {
  const [memoryDocs, setMemoryDocs] = useState<MemoryDoc[]>([]);
  const [techProfiles, setTechProfiles] = useState<TechProfile[]>([]);
  const [mcp, setMcp] = useState<McpResponse | null>(null);
  const [selectedMem, setSelectedMem] = useState<string>('');
  const [loading, setLoading] = useState(true);
  const [copiedConfig, setCopiedConfig] = useState(false);

  useEffect(() => {
    let active = true;
    Promise.all([
      fetch('/api/memory').then((r) => r.json()),
      fetch('/api/mcp').then((r) => r.json()),
    ])
      .then(([memJson, mcpJson]) => {
        if (!active) return;
        const docs: MemoryDoc[] = memJson.memoryDocs || [];
        setMemoryDocs(docs);
        setTechProfiles(memJson.technologyProfiles || []);
        setMcp(mcpJson);
        if (docs.length > 0) {
          setSelectedMem(docs[0].filename);
        }
      })
      .finally(() => {
        if (active) setLoading(false);
      });
    return () => {
      active = false;
    };
  }, []);

  const currentDoc = memoryDocs.find((d) => d.filename === selectedMem);

  const copyMcpConfig = async () => {
    if (!mcp) return;
    try {
      await navigator.clipboard.writeText(JSON.stringify(mcp.clientConfig, null, 2));
      setCopiedConfig(true);
      setTimeout(() => setCopiedConfig(false), 1800);
    } catch {
      // Clipboard may be restricted inside iframe
    }
  };

  if (loading) {
    return (
      <div className="space-y-4 animate-pulse">
        <div className="h-7 w-64 rounded bg-slate-200" />
        <div className="h-80 rounded-lg bg-slate-200" />
      </div>
    );
  }

  return (
    <div className="space-y-8">
      <div>
        <h1 className="text-2xl font-semibold tracking-tight text-slate-900 text-balance">
          Memory, Technology Profiles & MCP Server
        </h1>
        <p className="mt-1 text-sm text-slate-600">
          Inspect durable boot memory, stack-specific Technology Profiles, and live tools exported by the zero-dependency stdio MCP server.
        </p>
      </div>

      {/* Durable Memory Reader */}
      <section className="rounded-lg border border-slate-200 bg-white">
        <div className="flex flex-col gap-3 border-b border-slate-200 px-5 py-4 sm:flex-row sm:items-center sm:justify-between">
          <div>
            <h2 className="text-base font-semibold text-slate-900">Durable Boot Memory</h2>
            <p className="text-xs text-slate-500 font-mono">.agent/04-memory/</p>
          </div>
          <div className="flex flex-wrap gap-1 rounded-md bg-slate-100 p-1">
            {memoryDocs.map((doc) => (
              <button
                key={doc.filename}
                type="button"
                onClick={() => setSelectedMem(doc.filename)}
                className={`rounded px-2.5 py-1 text-xs font-medium transition-colors whitespace-nowrap ${
                  selectedMem === doc.filename
                    ? 'bg-white text-slate-900 shadow-xs'
                    : 'text-slate-600 hover:text-slate-900'
                }`}
              >
                {doc.filename.replace(/\.md$/, '')}
              </button>
            ))}
          </div>
        </div>

        <div className="p-5">
          {currentDoc ? (
            <div>
              <div className="mb-3 flex items-center justify-between text-xs text-slate-500">
                <span className="font-mono">{currentDoc.path}</span>
                <span className="tabular-nums">{currentDoc.lineCount} lines</span>
              </div>
              <pre className="max-h-96 overflow-auto rounded-md border border-slate-200 bg-slate-50 p-4 font-mono text-xs leading-relaxed text-slate-800 whitespace-pre-wrap">
                {currentDoc.content}
              </pre>
            </div>
          ) : (
            <div className="py-8 text-center text-sm text-slate-500">No memory documents found.</div>
          )}
        </div>
      </section>

      {/* Live MCP Server Inspector */}
      {mcp && (
        <section className="rounded-lg border border-slate-200 bg-white">
          <div className="flex flex-col gap-2 border-b border-slate-200 px-5 py-4 sm:flex-row sm:items-center sm:justify-between">
            <div>
              <h2 className="text-base font-semibold text-slate-900">
                Zero-Dependency MCP Server
              </h2>
              <p className="text-xs text-slate-500">
                Server <span className="font-mono">{mcp.serverInfo.name}</span> v{mcp.serverInfo.version}
                <span className="mx-1.5 text-slate-300" aria-hidden="true">·</span>
                Protocol {mcp.protocolVersion}
                <span className="mx-1.5 text-slate-300" aria-hidden="true">·</span>
                <span className="font-mono tabular-nums">{mcp.tools.length} tools verified via stdio JSON-RPC</span>
              </p>
            </div>
            <button
              type="button"
              onClick={copyMcpConfig}
              className="inline-flex items-center gap-1.5 self-start rounded-md border border-slate-300 bg-white px-3 py-1.5 text-xs font-medium text-slate-700 hover:bg-slate-50 whitespace-nowrap shrink-0"
            >
              {copiedConfig ? <Check className="h-3.5 w-3.5 text-green-600" /> : <Copy className="h-3.5 w-3.5" />}
              {copiedConfig ? 'Copied JSON' : 'Copy Client Config'}
            </button>
          </div>

          <div className="grid grid-cols-1 divide-y divide-slate-200 lg:grid-cols-12 lg:divide-y-0 lg:divide-x">
            <div className="overflow-x-auto lg:col-span-8">
              <table className="w-full border-collapse text-left text-xs">
                <thead className="border-b border-slate-200 bg-slate-50 text-slate-500">
                  <tr>
                    <th className="px-5 py-2.5 font-medium">Tool Name</th>
                    <th className="px-4 py-2.5 font-medium">Description</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-100">
                  {mcp.tools.map((tool) => (
                    <tr key={tool.name} className="hover:bg-slate-50">
                      <td className="px-5 py-2.5 font-mono font-medium text-slate-900 whitespace-nowrap">
                        {tool.name}
                      </td>
                      <td className="px-4 py-2.5 text-slate-600">{tool.description}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>

            <div className="p-5 lg:col-span-4">
              <div className="flex items-center gap-1.5 text-xs font-medium text-slate-700">
                <Terminal className="h-3.5 w-3.5 text-slate-500" />
                MCP Client Registration
              </div>
              <pre className="mt-2.5 overflow-auto rounded-md border border-slate-200 bg-slate-50 p-3.5 font-mono text-[11px] leading-relaxed text-slate-800">
                {JSON.stringify(mcp.clientConfig, null, 2)}
              </pre>
            </div>
          </div>
        </section>
      )}

      {/* Technology Profiles Table */}
      <section className="rounded-lg border border-slate-200 bg-white">
        <div className="border-b border-slate-200 px-5 py-4">
          <h2 className="text-base font-semibold text-slate-900">Technology Profiles</h2>
          <p className="text-xs text-slate-500 font-mono">.agent/profiles/technology/</p>
        </div>

        <div className="overflow-x-auto">
          <table className="w-full border-collapse text-left text-xs">
            <thead className="border-b border-slate-200 bg-slate-50 text-slate-500">
              <tr>
                <th className="px-5 py-2.5 font-medium">Profile ID</th>
                <th className="px-4 py-2.5 font-medium">Triggers</th>
                <th className="px-4 py-2.5 font-medium">Capabilities</th>
                <th className="px-5 py-2.5 font-medium">Sensitive Paths</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {techProfiles.map((profile) => (
                <tr key={profile.filename} className="hover:bg-slate-50">
                  <td className="px-5 py-2.5 font-mono font-medium text-slate-900 whitespace-nowrap">
                    {profile.id || profile.filename}
                  </td>
                  <td className="px-4 py-2.5 text-slate-600">
                    {(profile.applies_when || []).join(', ') || '—'}
                  </td>
                  <td className="px-4 py-2.5 text-slate-700">
                    {(profile.capabilities || []).join(' · ') || '—'}
                  </td>
                  <td className="px-5 py-2.5 font-mono text-[11px] text-slate-500">
                    {(profile.sensitive_paths || []).slice(0, 4).join(', ') || '—'}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </section>
    </div>
  );
}
