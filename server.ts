import express from 'express';
import type { Request, Response } from 'express';
import { execFile, spawn } from 'node:child_process';
import fs from 'node:fs/promises';
import path from 'node:path';
import { promisify } from 'node:util';

const execFileAsync = promisify(execFile);

const ROOT = process.cwd();
const AGENT_DIR = path.resolve(ROOT, '.agent');
const PYTHON_BIN = process.platform === 'win32' ? 'python' : 'python3';

interface CliRunResult {
  stdout: string;
  stderr: string;
  exitCode: number;
  durationMs: number;
}

async function runPython(args: string[], stdinText?: string, timeoutMs = 45000): Promise<CliRunResult> {
  const started = Date.now();
  if (stdinText !== undefined) {
    return new Promise((resolve) => {
      const child = spawn(PYTHON_BIN, args, {
        cwd: ROOT,
        stdio: ['pipe', 'pipe', 'pipe'],
      });
      let stdout = '';
      let stderr = '';
      let settled = false;

      const timer = setTimeout(() => {
        if (!settled) {
          settled = true;
          child.kill('SIGTERM');
          resolve({
            stdout,
            stderr: stderr || 'Command timed out',
            exitCode: 124,
            durationMs: Date.now() - started,
          });
        }
      }, timeoutMs);

      child.stdout.on('data', (chunk: Buffer) => {
        stdout += chunk.toString('utf-8');
      });
      child.stderr.on('data', (chunk: Buffer) => {
        stderr += chunk.toString('utf-8');
      });
      child.on('error', (err) => {
        if (!settled) {
          settled = true;
          clearTimeout(timer);
          resolve({
            stdout,
            stderr: err.message,
            exitCode: 1,
            durationMs: Date.now() - started,
          });
        }
      });
      child.on('close', (code) => {
        if (!settled) {
          settled = true;
          clearTimeout(timer);
          resolve({
            stdout,
            stderr,
            exitCode: code ?? 0,
            durationMs: Date.now() - started,
          });
        }
      });

      child.stdin.write(stdinText);
      child.stdin.end();
    });
  }

  try {
    const { stdout, stderr } = await execFileAsync(PYTHON_BIN, args, {
      cwd: ROOT,
      timeout: timeoutMs,
      maxBuffer: 8 * 1024 * 1024,
    });
    return {
      stdout,
      stderr,
      exitCode: 0,
      durationMs: Date.now() - started,
    };
  } catch (err: unknown) {
    const e = err as { stdout?: string; stderr?: string; code?: number | string; message?: string };
    return {
      stdout: typeof e.stdout === 'string' ? e.stdout : '',
      stderr: typeof e.stderr === 'string' ? e.stderr : e.message || 'Execution failed',
      exitCode: typeof e.code === 'number' ? e.code : 1,
      durationMs: Date.now() - started,
    };
  }
}

function safeJsonParse<T>(raw: string, fallback: T): T {
  try {
    return JSON.parse(raw) as T;
  } catch {
    return fallback;
  }
}

function resolveSafeAgentPath(relPath: string): string | null {
  const cleaned = relPath.replace(/^\/+/, '');
  const resolved = path.resolve(ROOT, cleaned);
  if (!resolved.startsWith(AGENT_DIR + path.sep) && resolved !== AGENT_DIR) {
    return null;
  }
  return resolved;
}

interface ParsedCheck {
  id: string;
  name: string;
  status: 'PASS' | 'FAIL' | 'SKIP_EXPECTED';
  detail: string;
  category: 'governance' | 'mutation';
}

function parseVerifyOutput(stdout: string): {
  checks: ParsedCheck[];
  summary: {
    governancePass: number;
    governanceSkip: number;
    governanceFail: number;
    mutationsDetected: number;
    mutationsMissed: number;
    mutationsTotal: number;
    overallPass: boolean;
  };
} {
  const checks: ParsedCheck[] = [];
  const lines = stdout.split(/\r?\n/);

  for (const line of lines) {
    const govMatch = line.match(/\[(PASS|FAIL|SKIP_EXPECTED)\s*\]\s+([a-zA-Z0-9_]+):\s*(.*)$/);
    if (govMatch) {
      const status = govMatch[1] as 'PASS' | 'FAIL' | 'SKIP_EXPECTED';
      const fnName = govMatch[2];
      const detail = govMatch[3].trim();
      const idMatch = detail.match(/(GOV-T\d+)/);
      checks.push({
        id: idMatch ? idMatch[1] : fnName,
        name: fnName,
        status,
        detail,
        category: 'governance',
      });
      continue;
    }

    const mutMatch = line.match(/MUTATION\s+([A-Z0-9-]+):\s*(.*)$/);
    if (mutMatch) {
      const passed = line.includes('✅') || mutMatch[2].toLowerCase().includes('detected');
      checks.push({
        id: mutMatch[1],
        name: `Mutation ${mutMatch[1]}`,
        status: passed ? 'PASS' : 'FAIL',
        detail: mutMatch[2].trim(),
        category: 'mutation',
      });
    }
  }

  const govChecks = checks.filter((c) => c.category === 'governance');
  const mutChecks = checks.filter((c) => c.category === 'mutation');

  return {
    checks,
    summary: {
      governancePass: govChecks.filter((c) => c.status === 'PASS').length,
      governanceSkip: govChecks.filter((c) => c.status === 'SKIP_EXPECTED').length,
      governanceFail: govChecks.filter((c) => c.status === 'FAIL').length,
      mutationsDetected: mutChecks.filter((c) => c.status === 'PASS').length,
      mutationsMissed: mutChecks.filter((c) => c.status === 'FAIL').length,
      mutationsTotal: mutChecks.length,
      overallPass: stdout.includes('FULL VERIFICATION PASSED'),
    },
  };
}

async function createApp() {
  const app = express();
  app.use(express.json({ limit: '1mb' }));

  app.get('/api/health', (_req: Request, res: Response) => {
    res.json({ status: 'ok', service: 'aos-control-center' });
  });

  app.get('/api/overview', async (_req: Request, res: Response) => {
    try {
      const [
        versionRaw,
        projectRaw,
        taskRaw,
        contextMapRaw,
        traceabilityRaw,
        doctorRun,
        gateRun,
        syncRun,
      ] = await Promise.all([
        fs.readFile(path.join(AGENT_DIR, 'VERSION'), 'utf-8').catch(() => '9.0.0'),
        fs.readFile(path.join(AGENT_DIR, 'profiles', 'project.json'), 'utf-8'),
        fs.readFile(path.join(AGENT_DIR, 'task-contracts', 'current.json'), 'utf-8'),
        fs.readFile(path.join(AGENT_DIR, '01-core', 'context-map.json'), 'utf-8'),
        fs.readFile(path.join(AGENT_DIR, '05-references', 'books', 'knowledge-traceability.json'), 'utf-8'),
        runPython(['.agent/aos.py', 'doctor']),
        runPython(['.agent/aos.py', 'gate']),
        runPython(['.agent/aos.py', 'sync', '--check']),
      ]);

      const project = safeJsonParse<Record<string, unknown>>(projectRaw, {});
      const taskContract = safeJsonParse<Record<string, unknown>>(taskRaw, {});
      const contextMap = safeJsonParse<{
        budget_lines?: Record<string, number>;
        capabilities?: Record<string, { priority: number; catalog_label?: string; requires_profile?: string; resources: unknown[] }>;
        risk_capability_map?: Record<string, string[]>;
      }>(contextMapRaw, {});
      const traceability = safeJsonParse<{ total_lessons?: number; constitutions_count?: number }>(traceabilityRaw, {});

      const doctor = safeJsonParse<Record<string, unknown>>(doctorRun.stdout, {
        status: 'ERROR',
        issues_count: 1,
        warnings_count: 0,
        issues: [{ check: 'runtime', path: '.agent/aos.py', message: doctorRun.stderr || 'Doctor failed' }],
        warnings: [],
      });
      const gate = safeJsonParse<Record<string, unknown>>(gateRun.stdout, {
        status: 'FAIL',
        error: gateRun.stderr || 'Gate evaluation failed',
      });
      const sync = safeJsonParse<Record<string, unknown>>(syncRun.stdout, {
        status: 'FAIL',
        synced: [],
        drifted: [],
      });

      const capabilities = Object.entries(contextMap.capabilities || {}).map(([key, val]) => ({
        id: key,
        priority: val.priority,
        label: val.catalog_label || key,
        requiresProfile: val.requires_profile || null,
        resourceCount: Array.isArray(val.resources) ? val.resources.length : 0,
      }));

      const versionMatch = versionRaw.match(/aos_version:\s*([^\r\n]+)/i);
      const parsedVersion = versionMatch ? versionMatch[1].trim() : versionRaw.trim().split(/\r?\n/)[0] || '9.0.0';

      res.json({
        version: parsedVersion,
        project,
        taskContract,
        doctor,
        gate,
        sync,
        budgets: contextMap.budget_lines || { simple: 180, medium: 360, sensitive: 620 },
        capabilities,
        riskFlags: Object.keys(contextMap.risk_capability_map || {}),
        knowledgeStats: {
          totalLessons: traceability.total_lessons ?? 114,
          constitutionsCount: traceability.constitutions_count ?? 10,
        },
      });
    } catch (err: unknown) {
      const message = err instanceof Error ? err.message : 'Failed to load AOS overview';
      res.status(500).json({ error: message });
    }
  });

  app.post('/api/gate/hydrate', async (req: Request, res: Response) => {
    const rawMax = req.body?.maxLines;
    const args = ['.agent/aos.py', 'hydrate', '--json'];
    if (typeof rawMax === 'number' && Number.isFinite(rawMax) && rawMax >= 40 && rawMax <= 1200) {
      args.push('--max-lines', String(Math.round(rawMax)));
    }
    const run = await runPython(args);
    const parsed = safeJsonParse<Record<string, unknown>>(run.stdout, {
      status: 'FAIL',
      error: run.stderr || 'Hydration failed',
    });
    res.status(run.exitCode === 0 ? 200 : 400).json({
      ...parsed,
      durationMs: run.durationMs,
    });
  });

  app.post('/api/gate/simulate', async (req: Request, res: Response) => {
    const payload = req.body || {};
    const pyScript = `
import json, sys, importlib.util
from pathlib import Path

root = Path(".")
core = root / ".agent/01-core"
spec = importlib.util.spec_from_file_location("aos_sim_gate", core / "execution_gate.py")
gate = importlib.util.module_from_spec(spec)
spec.loader.exec_module(gate)

sim_input = json.loads(sys.stdin.read())
base_task = json.loads((root / ".agent/task-contracts/current.json").read_text(encoding="utf-8"))
project = json.loads((root / ".agent/profiles/project.json").read_text(encoding="utf-8"))
policy = json.loads((core / "approval-policy.json").read_text(encoding="utf-8"))
registry = json.loads((core / "approval-registry.json").read_text(encoding="utf-8"))
cmap = json.loads((core / "context-map.json").read_text(encoding="utf-8"))

task = dict(base_task)
if isinstance(sim_input.get("classification"), str):
    task["classification"] = sim_input["classification"]
if isinstance(sim_input.get("capabilities"), list):
    task["capabilities"] = [str(c) for c in sim_input["capabilities"]]
if isinstance(sim_input.get("risk"), dict):
    merged_risk = dict(base_task.get("risk", {}))
    for k, v in sim_input["risk"].items():
        if k in merged_risk:
            merged_risk[k] = bool(v)
    task["risk"] = merged_risk
if isinstance(sim_input.get("approval"), dict):
    merged_approval = dict(base_task.get("approval", {}))
    for k in ("status", "provenance", "reference"):
        if k in sim_input["approval"] and isinstance(sim_input["approval"][k], str):
            merged_approval[k] = sim_input["approval"][k]
    task["approval"] = merged_approval

hydrate = bool(sim_input.get("hydrate", False))
try:
    result = gate.evaluate_execution(task, project, policy, registry, cmap, hydrate=hydrate, root=root)
    print(json.dumps(result, ensure_ascii=False))
except Exception as exc:
    print(json.dumps({"status": "ERROR", "error": str(exc)}, ensure_ascii=False))
`;
    const run = await runPython(['-c', pyScript], JSON.stringify(payload), 20000);
    const parsed = safeJsonParse<Record<string, unknown>>(run.stdout, {
      status: 'ERROR',
      error: run.stderr || 'Simulation failed',
    });
    res.json({
      ...parsed,
      durationMs: run.durationMs,
    });
  });

  app.post('/api/verify', async (_req: Request, res: Response) => {
    const run = await runPython(['.agent/aos.py', 'verify'], undefined, 60000);
    const parsed = parseVerifyOutput(run.stdout);
    res.json({
      exitCode: run.exitCode,
      durationMs: run.durationMs,
      ...parsed,
      rawOutput: run.stdout,
      stderr: run.stderr,
    });
  });

  app.post('/api/diff-check', async (_req: Request, res: Response) => {
    const run = await runPython(['.agent/aos.py', 'diff-check'], undefined, 30000);
    const parsed = safeJsonParse<Record<string, unknown>>(run.stdout, {
      status: 'ERROR',
      error: run.stderr || 'Diff gate execution failed',
    });
    res.json({
      exitCode: run.exitCode,
      durationMs: run.durationMs,
      result: parsed,
    });
  });

  app.get('/api/knowledge', async (_req: Request, res: Response) => {
    try {
      const [traceRaw, cmapRaw] = await Promise.all([
        fs.readFile(path.join(AGENT_DIR, '05-references', 'books', 'knowledge-traceability.json'), 'utf-8'),
        fs.readFile(path.join(AGENT_DIR, '01-core', 'context-map.json'), 'utf-8'),
      ]);
      const trace = safeJsonParse<{ lessons?: Record<string, string[]> }>(traceRaw, { lessons: {} });
      const cmap = safeJsonParse<{
        capabilities?: Record<string, { resources?: Array<{ path: string }> }>;
      }>(cmapRaw, { capabilities: {} });

      const constDir = path.join(AGENT_DIR, '05-references', 'books', 'constitutions');
      const entries = (await fs.readdir(constDir)).filter((f) => f.endsWith('.md')).sort();

      const lessonsMap = trace.lessons || {};
      const constitutions = await Promise.all(
        entries.map(async (filename) => {
          const relPath = `.agent/05-references/books/constitutions/${filename}`;
          const content = await fs.readFile(path.join(constDir, filename), 'utf-8');
          const lines = content.split(/\r?\n/);
          const titleLine = lines.find((l) => l.startsWith('# ')) || filename;
          const title = titleLine.replace(/^#\s+/, '').trim();
          const wiredCapabilities = Object.entries(cmap.capabilities || {})
            .filter(([, cap]) => (cap.resources || []).some((r) => r.path === relPath))
            .map(([capName]) => capName);
          const lessons = Object.entries(lessonsMap)
            .filter(([, paths]) => paths.includes(relPath))
            .map(([lessonId]) => lessonId);

          return {
            id: filename.replace(/\.md$/, ''),
            filename,
            path: relPath,
            title,
            lineCount: lines.length,
            wiredCapabilities,
            lessonCount: lessons.length,
            lessons,
          };
        })
      );

      const lessonsList = Object.entries(lessonsMap)
        .sort(([a], [b]) => a.localeCompare(b))
        .map(([id, paths]) => ({
          id,
          constitutions: paths.map((p) => path.basename(p, '.md')),
          paths,
        }));

      res.json({
        constitutions,
        lessons: lessonsList,
      });
    } catch (err: unknown) {
      const message = err instanceof Error ? err.message : 'Failed to load knowledge index';
      res.status(500).json({ error: message });
    }
  });

  app.post('/api/knowledge/search', async (req: Request, res: Response) => {
    const query = typeof req.body?.query === 'string' ? req.body.query.trim() : '';
    if (!query) {
      res.json({ query: '', hits: [] });
      return;
    }
    const pyScript = `
import json, sys, importlib.util
from pathlib import Path
spec = importlib.util.spec_from_file_location("aos_mcp_search", Path(".agent/01-core/mcp_server.py"))
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)
payload = json.loads(sys.stdin.read())
res = mod.search_knowledge(payload.get("query", ""), max_hits=16, root=Path("."))
print(json.dumps(res, ensure_ascii=False))
`;
    const run = await runPython(['-c', pyScript], JSON.stringify({ query }), 15000);
    const parsed = safeJsonParse<Record<string, unknown>>(run.stdout, { query, hits: [] });
    res.json(parsed);
  });

  app.get('/api/knowledge/file', async (req: Request, res: Response) => {
    const relPath = typeof req.query.path === 'string' ? req.query.path : '';
    const resolved = resolveSafeAgentPath(relPath);
    if (!resolved) {
      res.status(400).json({ error: 'Invalid path: access is restricted to .agent/ files.' });
      return;
    }
    try {
      const content = await fs.readFile(resolved, 'utf-8');
      res.json({
        path: relPath,
        content,
        lineCount: content.split(/\r?\n/).length,
      });
    } catch {
      res.status(404).json({ error: 'Document not found' });
    }
  });

  app.get('/api/memory', async (_req: Request, res: Response) => {
    try {
      const memDir = path.join(AGENT_DIR, '04-memory');
      const memFiles = (await fs.readdir(memDir))
        .filter((f) => f.endsWith('.md'))
        .sort();

      const memoryDocs = await Promise.all(
        memFiles.map(async (filename) => {
          const full = path.join(memDir, filename);
          const content = await fs.readFile(full, 'utf-8');
          const lines = content.split(/\r?\n/);
          const titleLine = lines.find((l) => l.startsWith('# ')) || filename;
          return {
            filename,
            path: `.agent/04-memory/${filename}`,
            title: titleLine.replace(/^#\s+/, '').trim(),
            lineCount: lines.length,
            content,
          };
        })
      );

      const techDir = path.join(AGENT_DIR, 'profiles', 'technology');
      const techFiles = (await fs.readdir(techDir))
        .filter((f) => f.endsWith('.json'))
        .sort();

      const technologyProfiles = await Promise.all(
        techFiles.map(async (filename) => {
          const raw = await fs.readFile(path.join(techDir, filename), 'utf-8');
          return {
            filename,
            path: `.agent/profiles/technology/${filename}`,
            ...safeJsonParse<Record<string, unknown>>(raw, {}),
          };
        })
      );

      res.json({
        memoryDocs,
        technologyProfiles,
      });
    } catch (err: unknown) {
      const message = err instanceof Error ? err.message : 'Failed to read memory and profiles';
      res.status(500).json({ error: message });
    }
  });

  app.get('/api/mcp', async (_req: Request, res: Response) => {
    const rpcInput = [
      JSON.stringify({
        jsonrpc: '2.0',
        id: 1,
        method: 'initialize',
        params: {
          protocolVersion: '2024-11-05',
          capabilities: {},
          clientInfo: { name: 'aos-control-center', version: '9.0.0' },
        },
      }),
      JSON.stringify({
        jsonrpc: '2.0',
        id: 2,
        method: 'tools/list',
        params: {},
      }),
    ].join('\n') + '\n';

    const run = await runPython(['.agent/aos.py', 'mcp'], rpcInput, 15000);
    const messages = run.stdout
      .split(/\r?\n/)
      .filter((line) => line.trim().startsWith('{'))
      .map((line) => safeJsonParse<Record<string, unknown>>(line, {}));

    const initMsg = messages.find((m) => m.id === 1) as { result?: Record<string, unknown> } | undefined;
    const toolsMsg = messages.find((m) => m.id === 2) as { result?: { tools?: unknown[] } } | undefined;

    res.json({
      live: Boolean(toolsMsg?.result?.tools),
      durationMs: run.durationMs,
      serverInfo: initMsg?.result?.serverInfo || { name: 'aos-governance-mcp', version: '9.0.0' },
      protocolVersion: initMsg?.result?.protocolVersion || '2024-11-05',
      tools: toolsMsg?.result?.tools || [],
      clientConfig: {
        mcpServers: {
          aos: {
            command: 'python3',
            args: ['.agent/aos.py', 'mcp'],
          },
        },
      },
    });
  });

  app.get('/api/methodology', async (_req: Request, res: Response) => {
    try {
      const sourcePaths = [
        '.agent/01-core/collaboration-rules.md',
        '.agent/03-workflows/multi-role-delivery.md',
        '.agent/01-core/token-budget.md',
        '.agent/03-workflows/end-session.md',
        '.agent/03-workflows/improve-user-experience.md',
        '.agent/05-references/books/constitutions/agent-reasoning-constitution.md',
      ];

      const sources = await Promise.all(
        sourcePaths.map(async (relPath) => {
          const full = path.resolve(ROOT, relPath);
          const content = await fs.readFile(full, 'utf-8').catch(() => '');
          const lines = content ? content.split(/\r?\n/) : [];
          const heading = lines.find((l) => l.startsWith('# '))?.replace(/^#\s+/, '').trim() || path.basename(relPath);
          return {
            path: relPath,
            title: heading,
            lineCount: lines.length,
            exists: Boolean(content),
          };
        })
      );

      const bootFiles = [
        path.join(AGENT_DIR, '01-core', 'boot-manifest.md'),
        path.join(AGENT_DIR, 'VERSION'),
        path.join(AGENT_DIR, '04-memory', 'project-context.md'),
        path.join(AGENT_DIR, '04-memory', 'learned-mistakes.md'),
        path.join(AGENT_DIR, '04-memory', 'active-tasks.md'),
      ];
      const bootCounts = await Promise.all(
        bootFiles.map(async (fp) => {
          const text = await fs.readFile(fp, 'utf-8').catch(() => '');
          return text ? text.split('\n').length : 0;
        })
      );
      const bootLines = bootCounts.reduce((sum, count) => sum + count, 0);

      res.json({
        bootLines,
        bootCap: 150,
        sources,
      });
    } catch (err: unknown) {
      const message = err instanceof Error ? err.message : 'Failed to load methodology sources';
      res.status(500).json({ error: message });
    }
  });

  if (process.env.NODE_ENV === 'production') {
    const distDir = path.resolve(ROOT, 'dist');
    app.use(express.static(distDir));
    app.get('/{*path}', (_req: Request, res: Response) => {
      res.sendFile(path.join(distDir, 'index.html'));
    });
  } else {
    const { createServer: createViteServer } = await import('vite');
    const vite = await createViteServer({
      server: { middlewareMode: true, hmr: false },
      appType: 'spa',
    });
    app.use(vite.middlewares);
  }

  const port = Number(process.env.PORT || 3000);
  app.listen(port, '0.0.0.0', () => {
    console.log(`AOS Control Center listening on http://0.0.0.0:${port}`);
  });
}

createApp().catch((err) => {
  console.error('Failed to start AOS Control Center:', err);
  process.exit(1);
});
