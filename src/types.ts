export interface ResearchTask {
  id: string;
  original_query: string;
  rewritten_query: string | null;
  research_plan: Record<string, unknown> | null;
  research_findings: Record<string, unknown> | null;
  analysis: string | null;
  review_status: string | null;
  revision_count: number;
  status: string;
  error_message: string | null;
  started_at: string | null;
  completed_at: string | null;
  created_at: string;
  updated_at: string;
}

export interface ResearchSource {
  id: string;
  title: string | null;
  url: string;
  snippet: string | null;
  domain: string | null;
  published_at: string | null;
}

export interface AgentLog {
  id: string;
  agent_name: string;
  execution_status: string;
  error_message: string | null;
  execution_time_ms: number | null;
  created_at: string;
}

export interface Report {
  id: string;
  research_task_id: string;
  title: string;
  content: string;
  format: string;
  status: string;
  created_at: string;
  updated_at: string;
}

export interface UserProfile {
  email: string;
  full_name: string | null;
}
