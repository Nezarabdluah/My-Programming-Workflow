import { useState, useEffect } from 'react';
import { Search, BookOpen } from 'lucide-react';
import type { ConstitutionItem, KnowledgeIndex } from '../types';

interface SearchHit {
  path?: string;
  file?: string;
  line?: number;
  excerpt?: string;
  snippet?: string;
  text?: string;
}

export function KnowledgePanel() {
  const [index, setIndex] = useState<KnowledgeIndex | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const [selectedPath, setSelectedPath] = useState<string | null>(null);
  const [docContent, setDocContent] = useState<string>('');
  const [docLoading, setDocLoading] = useState(false);

  const [query, setQuery] = useState('');
  const [searching, setSearching] = useState(false);
  const [searchHits, setSearchHits] = useState<SearchHit[] | null>(null);

  const [lessonFilter, setLessonFilter] = useState<string>('all');

  useEffect(() => {
    let active = true;
    fetch('/api/knowledge')
      .then((r) => {
        if (!r.ok) throw new Error('Failed to load knowledge index');
        return r.json();
      })
      .then((data: KnowledgeIndex) => {
        if (!active) return;
        setIndex(data);
        if (data.constitutions.length > 0) {
          openDocument(data.constitutions[0].path);
        }
      })
      .catch((err: unknown) => {
        if (active) setError(err instanceof Error ? err.message : 'Unable to load knowledge graph');
      })
      .finally(() => {
        if (active) setLoading(false);
      });
    return () => {
      active = false;
    };
  }, []);

  const openDocument = async (filePath: string) => {
    setSelectedPath(filePath);
    setDocLoading(true);
    try {
      const resp = await fetch(`/api/knowledge/file?path=${encodeURIComponent(filePath)}`);
      const json = await resp.json();
      setDocContent(json.content || json.error || '');
    } finally {
      setDocLoading(false);
    }
  };

  const handleSearch = async (e: React.FormEvent) => {
    e.preventDefault();
    const trimmed = query.trim();
    if (!trimmed) {
      setSearchHits(null);
      return;
    }
    setSearching(true);
    try {
      const resp = await fetch('/api/knowledge/search', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ query: trimmed }),
      });
      const json = await resp.json();
      setSearchHits(Array.isArray(json.hits) ? json.hits : []);
    } finally {
      setSearching(false);
    }
  };

  if (loading) {
    return (
      <div className="space-y-4 animate-pulse">
        <div className="h-7 w-64 rounded bg-slate-200" />
        <div className="grid grid-cols-1 gap-6 lg:grid-cols-12">
          <div className="h-96 rounded-lg bg-slate-200 lg:col-span-4" />
          <div className="h-96 rounded-lg bg-slate-200 lg:col-span-8" />
        </div>
      </div>
    );
  }

  if (error || !index) {
    return (
      <div className="rounded-lg border border-red-200 bg-red-50 p-5 text-sm text-red-800">
        {error || 'Knowledge index unavailable.'}
      </div>
    );
  }

  const selectedConstitution: ConstitutionItem | undefined = index.constitutions.find(
    (c) => c.path === selectedPath
  );

  const visibleLessons =
    lessonFilter === 'all'
      ? index.lessons
      : index.lessons.filter((l) => l.constitutions.includes(lessonFilter));

  return (
    <div className="space-y-8">
      <div className="flex flex-col gap-4 sm:flex-row sm:items-end sm:justify-between">
        <div>
          <h1 className="text-2xl font-semibold tracking-tight text-slate-900 text-balance">
            Constitutions & 114-Lesson Knowledge Ledger
          </h1>
          <p className="mt-1 text-sm text-slate-600">
            {index.constitutions.length} stack-agnostic engineering constitutions traced 1:1 to {index.lessons.length} distilled lessons.
          </p>
        </div>

        <form onSubmit={handleSearch} className="flex items-center gap-2">
          <div className="relative w-64">
            <Search className="pointer-events-none absolute left-2.5 top-2.5 h-3.5 w-3.5 text-slate-400" />
            <input
              type="search"
              value={query}
              onChange={(e) => {
                setQuery(e.target.value);
                if (!e.target.value.trim()) setSearchHits(null);
              }}
              placeholder="Search constitutions & REF..."
              className="w-full rounded-md border border-slate-300 bg-white py-1.5 pl-8 pr-3 text-xs text-slate-900 placeholder:text-slate-400 focus:border-blue-600 focus:outline-none"
            />
          </div>
          <button
            type="submit"
            disabled={searching}
            className="rounded-md bg-blue-600 px-3.5 py-1.5 text-xs font-medium text-white hover:bg-blue-700 disabled:opacity-60 whitespace-nowrap shrink-0"
          >
            {searching ? 'Searching...' : 'Search'}
          </button>
        </form>
      </div>

      {/* Live MCP Knowledge Search Hits */}
      {searchHits !== null && (
        <section className="rounded-lg border border-slate-200 bg-white">
          <div className="flex items-center justify-between border-b border-slate-200 px-5 py-3">
            <h2 className="text-sm font-semibold text-slate-900">
              Search Results for “{query}” ({searchHits.length})
            </h2>
            <button
              type="button"
              onClick={() => {
                setQuery('');
                setSearchHits(null);
              }}
              className="text-xs font-medium text-slate-500 hover:text-slate-900"
            >
              Clear Search
            </button>
          </div>
          {searchHits.length === 0 ? (
            <div className="px-5 py-6 text-sm text-slate-500">
              No matches found across constitutions or REF catalog.
            </div>
          ) : (
            <div className="divide-y divide-slate-100 max-h-64 overflow-y-auto">
              {searchHits.map((hit, idx) => {
                const filePath = hit.path || hit.file || '';
                return (
                  <div key={`${filePath}-${hit.line}-${idx}`} className="flex items-start justify-between gap-4 px-5 py-3 hover:bg-slate-50">
                    <div className="min-w-0">
                      <div className="font-mono text-xs font-medium text-slate-800 truncate">
                        {filePath}
                        {hit.line ? `:${hit.line}` : ''}
                      </div>
                      <p className="mt-0.5 font-mono text-[11px] text-slate-600 line-clamp-3 whitespace-pre-wrap">
                        {hit.excerpt || hit.snippet || hit.text}
                      </p>
                    </div>
                    {filePath.startsWith('.agent/') && (
                      <button
                        type="button"
                        onClick={() => openDocument(filePath)}
                        className="text-xs font-medium text-blue-600 hover:text-blue-700 whitespace-nowrap shrink-0"
                      >
                        Open
                      </button>
                    )}
                  </div>
                );
              })}
            </div>
          )}
        </section>
      )}

      {/* Constitutions Split Workbench */}
      <div className="grid grid-cols-1 gap-6 lg:grid-cols-12">
        <aside className="rounded-lg border border-slate-200 bg-white lg:col-span-4">
          <div className="border-b border-slate-200 px-4 py-3.5">
            <h2 className="text-sm font-semibold text-slate-900">Wired Constitutions</h2>
            <p className="text-xs text-slate-500">Select a constitution to inspect its rules</p>
          </div>
          <div className="divide-y divide-slate-100">
            {index.constitutions.map((item) => {
              const active = selectedPath === item.path;
              return (
                <button
                  key={item.id}
                  type="button"
                  onClick={() => openDocument(item.path)}
                  className={`w-full px-4 py-3 text-left transition-colors ${
                    active ? 'bg-blue-50/70 text-blue-900' : 'hover:bg-slate-50 text-slate-800'
                  }`}
                >
                  <div className="flex items-center justify-between gap-2">
                    <span className="text-sm font-medium truncate">{item.id}</span>
                    <span className="font-mono text-xs text-slate-500 tabular-nums shrink-0">
                      {item.lessonCount}L
                    </span>
                  </div>
                  <div className="mt-1 text-xs text-slate-500 truncate">
                    {item.wiredCapabilities.join(' · ') || 'Wired'} · {item.lineCount} lines
                  </div>
                </button>
              );
            })}
          </div>
        </aside>

        <section className="rounded-lg border border-slate-200 bg-white lg:col-span-8">
          <div className="flex flex-col gap-1 border-b border-slate-200 px-5 py-3.5 sm:flex-row sm:items-center sm:justify-between">
            <div className="min-w-0">
              <h2 className="text-sm font-semibold text-slate-900 truncate">
                {selectedConstitution?.title || selectedPath || 'Document Viewer'}
              </h2>
              <p className="font-mono text-xs text-slate-500 truncate">{selectedPath}</p>
            </div>
            {selectedConstitution && (
              <div className="text-xs text-slate-600 tabular-nums whitespace-nowrap shrink-0">
                {selectedConstitution.lessonCount} lessons · {selectedConstitution.lineCount} lines
              </div>
            )}
          </div>
          <div className="p-5">
            {docLoading ? (
              <div className="space-y-2.5 animate-pulse">
                <div className="h-4 w-1/2 rounded bg-slate-100" />
                <div className="h-4 w-5/6 rounded bg-slate-100" />
                <div className="h-4 w-3/4 rounded bg-slate-100" />
              </div>
            ) : (
              <pre className="max-h-[520px] overflow-auto rounded-md border border-slate-200 bg-slate-50 p-4 font-mono text-xs leading-relaxed text-slate-800 whitespace-pre-wrap">
                {docContent}
              </pre>
            )}
          </div>
        </section>
      </div>

      {/* 114-Lesson Traceability Table */}
      <section className="rounded-lg border border-slate-200 bg-white">
        <div className="flex flex-col gap-3 border-b border-slate-200 px-5 py-4 sm:flex-row sm:items-center sm:justify-between">
          <div>
            <h2 className="text-base font-semibold text-slate-900">1:1 Lesson Traceability Matrix</h2>
            <p className="text-xs text-slate-500 font-mono">
              .agent/05-references/books/knowledge-traceability.json
            </p>
          </div>
          <div className="flex items-center gap-2">
            <label htmlFor="lesson-filter" className="text-xs text-slate-600 whitespace-nowrap">
              Constitution
            </label>
            <select
              id="lesson-filter"
              value={lessonFilter}
              onChange={(e) => setLessonFilter(e.target.value)}
              className="rounded-md border border-slate-300 bg-white px-2.5 py-1.5 text-xs text-slate-900 focus:border-blue-600 focus:outline-none"
            >
              <option value="all">All ({index.lessons.length} lessons)</option>
              {index.constitutions.map((c) => (
                <option key={c.id} value={c.id}>
                  {c.id} ({c.lessonCount})
                </option>
              ))}
            </select>
          </div>
        </div>

        <div className="max-h-72 overflow-auto">
          <table className="w-full border-collapse text-left text-xs">
            <thead className="sticky top-0 border-b border-slate-200 bg-slate-50 text-slate-500">
              <tr>
                <th className="px-5 py-2 font-medium">Lesson ID</th>
                <th className="px-3 py-2 font-medium">Wired Constitutions</th>
                <th className="px-5 py-2 font-medium text-right">Action</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {visibleLessons.map((lesson) => (
                <tr key={lesson.id} className="hover:bg-slate-50">
                  <td className="px-5 py-2 font-mono font-medium text-slate-900 tabular-nums">
                    {lesson.id}
                  </td>
                  <td className="px-3 py-2 text-slate-700">
                    {lesson.constitutions.join(' · ')}
                  </td>
                  <td className="px-5 py-2 text-right">
                    <button
                      type="button"
                      onClick={() => openDocument(lesson.paths[0])}
                      className="inline-flex items-center gap-1 font-medium text-blue-600 hover:text-blue-700 whitespace-nowrap"
                    >
                      <BookOpen className="h-3.5 w-3.5" />
                      View
                    </button>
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
