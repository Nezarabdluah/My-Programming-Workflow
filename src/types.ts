export type SectionId = 'overview' | 'methodology' | 'gate' | 'governance' | 'knowledge' | 'memory';

export interface MethodologySource {
  path: string;
  title: string;
  lineCount: number;
  exists: boolean;
}

export interface MethodologyResponse {
  bootLines: number;
  bootCap: number;
  sources: MethodologySource[];
}

export interface GateResource {
  capability: string;
  priority: number;
  capability_sources: string[];
  path: string;
  kind: string;
  mode: string;
  anchors?: string[];
}

export interface GateApproval {
  decision: string;
  execution_mode: string;
  provenance: string;
  reason: string;
  human_required: boolean;
  hard_stop_risks: string[];
}

export interface GateResult {
  status: string;
  execution_mode?: string;
  task_id?: string;
  approval?: GateApproval;
  budget_lines?: number;
  effective_capabilities?: string[];
  resources?: GateResource[];
  skipped_resources?: Array<{ path?: string; reason?: string; capability?: string }>;
  verification?: string[];
  total_lines?: number;
  truncated?: Array<{ path?: string; kept_lines?: number; total_lines?: number }>;
  brief_markdown?: string;
  error?: string;
  durationMs?: number;
}

export interface DoctorIssue {
  check: string;
  path: string;
  message: string;
}

export interface OverviewData {
  version: string;
  project: {
    project_id: string;
    project_type: string;
    languages: string[];
    technology_profiles: string[];
    architecture?: { style?: string; source_of_truth?: string };
    commands?: Record<string, string>;
    area_capability_rules?: Array<{ prefix: string; capabilities: string[] }>;
  };
  taskContract: {
    task_id: string;
    title: string;
    classification: 'simple' | 'medium' | 'sensitive';
    capabilities: string[];
    affected_areas: string[];
    risk: Record<string, boolean>;
    approval: {
      status: string;
      provenance: string;
      reference: string;
    };
    verification: string[];
  };
  doctor: {
    status: string;
    issues_count: number;
    warnings_count: number;
    issues: DoctorIssue[];
    warnings: DoctorIssue[];
  };
  gate: GateResult;
  sync: {
    status: string;
    version?: string;
    synced: string[];
    drifted: Array<{ path: string; reason: string }>;
  };
  budgets: Record<string, number>;
  capabilities: Array<{
    id: string;
    priority: number;
    label: string;
    requiresProfile: string | null;
    resourceCount: number;
  }>;
  riskFlags: string[];
  knowledgeStats: {
    totalLessons: number;
    constitutionsCount: number;
  };
}

export interface ParsedCheck {
  id: string;
  name: string;
  status: 'PASS' | 'FAIL' | 'SKIP_EXPECTED';
  detail: string;
  category: 'governance' | 'mutation';
}

export interface VerifyResponse {
  exitCode: number;
  durationMs: number;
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
  rawOutput: string;
  stderr: string;
}

export interface ConstitutionItem {
  id: string;
  filename: string;
  path: string;
  title: string;
  lineCount: number;
  wiredCapabilities: string[];
  lessonCount: number;
  lessons: string[];
}

export interface KnowledgeIndex {
  constitutions: ConstitutionItem[];
  lessons: Array<{
    id: string;
    constitutions: string[];
    paths: string[];
  }>;
}

export interface MemoryDoc {
  filename: string;
  path: string;
  title: string;
  lineCount: number;
  content: string;
}

export interface TechProfile {
  filename: string;
  path: string;
  id?: string;
  applies_when?: string[];
  capabilities?: string[];
  sensitive_paths?: string[];
  notes?: string[];
}

export interface McpTool {
  name: string;
  description: string;
  inputSchema?: Record<string, unknown>;
}

export interface McpResponse {
  live: boolean;
  durationMs: number;
  serverInfo: { name: string; version: string };
  protocolVersion: string;
  tools: McpTool[];
  clientConfig: Record<string, unknown>;
}
