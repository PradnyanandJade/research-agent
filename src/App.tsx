import {
  ArrowDownLeft,
  ArrowLeft,
  ArrowUpRight,
  BookOpen,
  Check,
  ChevronRight,
  CircleHelp,
  Clock3,
  FileText,
  Layers3,
  LoaderCircle,
  LogOut,
  Search,
  Sparkles,
  SquarePen,
  X,
} from "lucide-react";
import { useCallback, useEffect, useMemo, useState, type FormEvent } from "react";
import { apiRequest } from "./api";
import { useAuth } from "./auth";
import type {
  AgentLog,
  Report,
  ResearchSource,
  ResearchTask,
  UserProfile,
} from "./types";

type Page = "research" | "reports";

function formatDate(value: string) {
  return new Intl.DateTimeFormat(undefined, {
    month: "short",
    day: "numeric",
    year: "numeric",
  }).format(new Date(value));
}

function statusLabel(status: string) {
  return status.replace(/_/g, " ");
}

function StatusBadge({ status }: { status: string }) {
  return (
    <span className={`status-badge status-${status}`}>
      {status === "running" && <LoaderCircle size={12} className="spin" />}
      {status === "completed" && <Check size={12} />}
      {statusLabel(status)}
    </span>
  );
}

export default function App() {
  const { keycloak, ready, authenticated, error: authError } = useAuth();
  const [page, setPage] = useState<Page>("research");
  const [tasks, setTasks] = useState<ResearchTask[]>([]);
  const [reports, setReports] = useState<Report[]>([]);
  const [profile, setProfile] = useState<UserProfile | null>(null);
  const [selectedTask, setSelectedTask] = useState<ResearchTask | null>(null);
  const [selectedReport, setSelectedReport] = useState<Report | null>(null);
  const [sources, setSources] = useState<ResearchSource[]>([]);
  const [logs, setLogs] = useState<AgentLog[]>([]);
  const [query, setQuery] = useState("");
  const [provider, setProvider] = useState<"openai" | "groq">("openai");
  const [search, setSearch] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(true);
  const [submitting, setSubmitting] = useState(false);

  const loadOverview = useCallback(async () => {
    const [taskData, reportData, profileData] = await Promise.all([
      apiRequest<ResearchTask[]>("/research-tasks", keycloak),
      apiRequest<Report[]>("/reports", keycloak),
      apiRequest<UserProfile>("/users/me", keycloak),
    ]);
    setTasks(taskData);
    setReports(reportData);
    setProfile(profileData);
  }, [keycloak]);

  useEffect(() => {
    if (!ready || !authenticated) return;
    setLoading(true);
    setError(null);
    loadOverview()
      .catch((cause: Error) => setError(cause.message))
      .finally(() => setLoading(false));
  }, [ready, authenticated, loadOverview]);

  const loadTaskDetails = useCallback(
    async (taskId: string) => {
      const [taskData, sourceData, logData, reportData] = await Promise.all([
        apiRequest<ResearchTask>(`/research-tasks/${taskId}`, keycloak),
        apiRequest<ResearchSource[]>(`/research-tasks/${taskId}/sources`, keycloak),
        apiRequest<AgentLog[]>(`/research-tasks/${taskId}/agent-logs`, keycloak),
        apiRequest<Report[]>("/reports", keycloak),
      ]);
      setSelectedTask(taskData);
      setSources(sourceData);
      setLogs(logData);
      setReports(reportData);
      setTasks((current) =>
        current.map((task) => (task.id === taskData.id ? taskData : task)),
      );
    },
    [keycloak],
  );

  useEffect(() => {
    if (!selectedTask) return;
    let active = true;
    const refresh = () => {
      loadTaskDetails(selectedTask.id).catch((cause: Error) => {
        if (active) setError(cause.message);
      });
    };
    if (selectedTask.status === "running") {
      const interval = window.setInterval(refresh, 2500);
      return () => {
        active = false;
        window.clearInterval(interval);
      };
    }
    return () => {
      active = false;
    };
  }, [selectedTask?.id, selectedTask?.status, loadTaskDetails]);

  const visibleTasks = useMemo(() => {
    const needle = search.trim().toLowerCase();
    return tasks.filter((task) =>
      task.original_query.toLowerCase().includes(needle),
    );
  }, [tasks, search]);

  async function submitResearch(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const originalQuery = query.trim();
    if (!originalQuery) return;
    setSubmitting(true);
    setError(null);
    try {
      const task = await apiRequest<ResearchTask>("/research-tasks", keycloak, {
        method: "POST",
        body: JSON.stringify({ original_query: originalQuery }),
      });
      setTasks((current) => [task, ...current]);
      setSelectedTask(task);
      setQuery("");
      await apiRequest<ResearchTask>(`/research-tasks/${task.id}/run`, keycloak, {
        method: "POST",
        body: JSON.stringify({ provider }),
      });
      await loadTaskDetails(task.id);
    } catch (cause) {
      setError(cause instanceof Error ? cause.message : "Could not start research.");
      loadOverview().catch((loadError: Error) => setError(loadError.message));
    } finally {
      setSubmitting(false);
    }
  }

  function openTask(task: ResearchTask) {
    setError(null);
    setSources([]);
    setLogs([]);
    setSelectedTask(task);
    loadTaskDetails(task.id).catch((cause: Error) => setError(cause.message));
  }

  if (!ready) {
    return (
      <div className="auth-screen">
        <div className="auth-card">
          <div className="brand-mark"><Layers3 size={21} /></div>
          <LoaderCircle className="spin" size={20} />
          <span>Connecting to your workspace…</span>
        </div>
      </div>
    );
  }

  if (!authenticated) {
    return (
      <div className="auth-screen">
        <div className="auth-card login-card">
          <div className="brand-mark"><Layers3 size={21} /></div>
          <p className="eyebrow">YOUR RESEARCH WORKSPACE</p>
          <h1>Think deeper.<br />Find the signal.</h1>
          <p className="muted">Bring a question. Your research team will take it from there.</p>
          {authError && <p className="error-banner">{authError}</p>}
          <button className="primary-button full-button" onClick={() => keycloak.login()}>
            Sign in with Keycloak <ArrowUpRight size={16} />
          </button>
          <span className="auth-footnote">Secure sign-in powered by Keycloak</span>
        </div>
      </div>
    );
  }

  const reportForTask = selectedTask
    ? reports.find((report) => report.research_task_id === selectedTask.id) ?? null
    : null;
  const completedCount = tasks.filter((task) => task.status === "completed").length;
  const runningCount = tasks.filter((task) => task.status === "running").length;
  const displayName =
    profile?.full_name || keycloak.tokenParsed?.preferred_username || profile?.email || "Researcher";

  return (
    <div className="app-shell">
      <aside className="sidebar">
        <a className="brand" href="#" onClick={(event) => event.preventDefault()}>
          <span className="brand-mark"><Layers3 size={20} /></span>
          <span>fieldnotes<span className="brand-period">.</span></span>
        </a>
        <div className="workspace-label">WORKSPACE</div>
        <nav className="main-nav" aria-label="Main navigation">
          <button
            className={`nav-item ${page === "research" ? "active" : ""}`}
            onClick={() => { setPage("research"); setSelectedTask(null); }}
          >
            <Sparkles size={17} /> Research
            <span className="nav-count">{tasks.length}</span>
          </button>
          <button
            className={`nav-item ${page === "reports" ? "active" : ""}`}
            onClick={() => { setPage("reports"); setSelectedTask(null); setSelectedReport(null); }}
          >
            <BookOpen size={17} /> Reports
            <span className="nav-count">{reports.length}</span>
          </button>
        </nav>
        <div className="sidebar-bottom">
          <div className="sidebar-help"><CircleHelp size={16} /><span>Research assistant</span></div>
          <div className="profile-row">
            <div className="avatar">{displayName.slice(0, 1).toUpperCase()}</div>
            <div className="profile-copy">
              <strong>{displayName}</strong>
              <span>{profile?.email || "Signed in"}</span>
            </div>
            <button className="icon-button logout-button" title="Sign out" onClick={() => keycloak.logout()}>
              <LogOut size={16} />
            </button>
          </div>
        </div>
      </aside>

      <main className="main-content">
        <header className="topbar">
          <div className="breadcrumb">
            <span>Workspace</span><ChevronRight size={14} />
            <strong>{selectedTask ? "Research detail" : selectedReport ? "Report" : page === "research" ? "Research" : "Reports"}</strong>
          </div>
          <button className="topbar-user" onClick={() => keycloak.logout()} title="Sign out">
            <span className="avatar small-avatar">{displayName.slice(0, 1).toUpperCase()}</span>
            <span>{displayName}</span>
            <LogOut size={15} />
          </button>
        </header>

        {error && (
          <div className="error-banner global-error" role="alert">
            <span>{error}</span>
            <button className="icon-button" aria-label="Dismiss error" onClick={() => setError(null)}><X size={16} /></button>
          </div>
        )}

        {selectedTask ? (
          <TaskDetail
            task={selectedTask}
            sources={sources}
            logs={logs}
            report={reportForTask}
            onBack={() => setSelectedTask(null)}
          />
        ) : selectedReport ? (
          <section className="page-wrap report-detail-page">
            <button className="back-link" onClick={() => setSelectedReport(null)}><ArrowLeft size={15} /> All reports</button>
            <div className="report-document">
              <div className="report-kicker"><FileText size={14} /> RESEARCH REPORT</div>
              <h1>{selectedReport.title}</h1>
              <p className="muted">Created {formatDate(selectedReport.created_at)}</p>
              <div className="report-content">{selectedReport.content}</div>
            </div>
          </section>
        ) : page === "research" ? (
          <section className="page-wrap">
            <div className="page-heading">
              <div>
                <p className="eyebrow">YOUR RESEARCH DESK</p>
                <h1>Good research starts<br className="mobile-break" /> with a question.</h1>
                <p className="muted heading-subtitle">A team of AI agents will investigate, analyze, and write up the findings.</p>
              </div>
            </div>

            <form className="research-composer" onSubmit={submitResearch}>
              <div className="composer-topline">
                <span className="composer-icon"><SquarePen size={17} /></span>
                <span>What would you like to understand?</span>
                <span className="composer-hint">Be as specific as you like</span>
              </div>
              <textarea
                value={query}
                onChange={(event) => setQuery(event.target.value)}
                placeholder="e.g. How are cities adapting their power grids for electric vehicles?"
                rows={3}
                maxLength={10000}
                aria-label="Research question"
              />
              <div className="composer-footer">
                <label className="provider-picker">
                  <span>Research model</span>
                  <select value={provider} onChange={(event) => setProvider(event.target.value as "openai" | "groq")}>
                    <option value="openai">OpenAI</option>
                    <option value="groq">Groq</option>
                  </select>
                </label>
                <button className="primary-button" disabled={submitting || !query.trim()}>
                  {submitting ? <LoaderCircle className="spin" size={16} /> : <Sparkles size={16} />}
                  {submitting ? "Starting…" : "Start research"}
                  {!submitting && <ArrowUpRight size={15} />}
                </button>
              </div>
            </form>

            <div className="stats-row">
              <div className="stat-card"><span className="stat-icon mint"><Layers3 size={16} /></span><span className="stat-label">Total projects</span><strong>{tasks.length}</strong></div>
              <div className="stat-card"><span className="stat-icon lilac"><Check size={16} /></span><span className="stat-label">Completed</span><strong>{completedCount}</strong></div>
              <div className="stat-card"><span className="stat-icon amber"><Clock3 size={16} /></span><span className="stat-label">In progress</span><strong>{runningCount}</strong></div>
            </div>

            <div className="section-heading">
              <div><h2>Recent research</h2><p>Your latest questions and discoveries</p></div>
              <label className="search-box">
                <Search size={16} />
                <input value={search} onChange={(event) => setSearch(event.target.value)} placeholder="Find a project" />
              </label>
            </div>

            {loading ? (
              <div className="loading-state"><LoaderCircle className="spin" size={19} /> Loading your research…</div>
            ) : visibleTasks.length ? (
              <div className="task-list">
                {visibleTasks.map((task) => (
                  <button className="task-card" key={task.id} onClick={() => openTask(task)}>
                    <span className="task-card-icon"><FileText size={18} /></span>
                    <span className="task-card-copy">
                      <strong>{task.original_query}</strong>
                      <span>Created {formatDate(task.created_at)}{task.review_status ? ` · ${statusLabel(task.review_status)}` : ""}</span>
                    </span>
                    <StatusBadge status={task.status} />
                    <ChevronRight className="task-chevron" size={17} />
                  </button>
                ))}
              </div>
            ) : (
              <div className="empty-state">
                <span className="empty-icon"><ArrowDownLeft size={20} /></span>
                <strong>{search ? "No matching projects" : "Your first question goes here"}</strong>
                <p>{search ? "Try a different search term." : "Start a research project above and your workspace will grow from here."}</p>
              </div>
            )}
          </section>
        ) : (
          <section className="page-wrap">
            <div className="page-heading reports-heading">
              <div>
                <p className="eyebrow">KNOWLEDGE LIBRARY</p>
                <h1>Research, made<br className="mobile-break" /> readable.</h1>
                <p className="muted heading-subtitle">Every completed investigation, gathered in one place.</p>
              </div>
              <span className="report-count"><BookOpen size={17} /> {reports.length} {reports.length === 1 ? "report" : "reports"}</span>
            </div>
            {loading ? (
              <div className="loading-state"><LoaderCircle className="spin" size={19} /> Loading your reports…</div>
            ) : reports.length ? (
              <div className="report-grid">
                {reports.map((report) => (
                  <button className="report-card" key={report.id} onClick={() => setSelectedReport(report)}>
                    <span className="report-card-top"><span className="report-icon"><FileText size={18} /></span><StatusBadge status={report.status} /></span>
                    <strong>{report.title}</strong>
                    <span className="report-excerpt">{report.content.slice(0, 150).replace(/#/g, "").trim()}{report.content.length > 150 ? "…" : ""}</span>
                    <span className="report-card-footer">Created {formatDate(report.created_at)} <ArrowUpRight size={14} /></span>
                  </button>
                ))}
              </div>
            ) : (
              <div className="empty-state">
                <span className="empty-icon"><BookOpen size={20} /></span>
                <strong>No reports yet</strong>
                <p>Reports appear here once a research project is completed.</p>
                <button className="text-button" onClick={() => setPage("research")}>Start a research project <ArrowUpRight size={14} /></button>
              </div>
            )}
          </section>
        )}
      </main>
    </div>
  );
}

function TaskDetail({
  task,
  sources,
  logs,
  report,
  onBack,
}: {
  task: ResearchTask;
  sources: ResearchSource[];
  logs: AgentLog[];
  report: Report | null;
  onBack: () => void;
}) {
  return (
    <section className="page-wrap task-detail-page">
      <button className="back-link" onClick={onBack}><ArrowLeft size={15} /> Back to research</button>
      <div className="detail-heading">
        <div>
          <div className="detail-kicker">RESEARCH PROJECT <span>·</span> {formatDate(task.created_at)}</div>
          <h1>{task.original_query}</h1>
        </div>
        <StatusBadge status={task.status} />
      </div>
      {task.status === "running" && (
        <div className="running-banner"><LoaderCircle className="spin" size={17} /><span>Your research team is working on this. This page updates automatically.</span></div>
      )}
      {task.error_message && <div className="error-banner task-error">{task.error_message}</div>}
      <div className="detail-grid">
        <div className="detail-main">
          {report ? (
            <article className="detail-panel report-preview">
              <div className="panel-title"><span className="panel-icon"><FileText size={16} /></span><div><h2>{report.title}</h2><p>Final report · {report.format}</p></div><StatusBadge status={report.status} /></div>
              <div className="report-content">{report.content}</div>
            </article>
          ) : task.status === "running" ? (
            <div className="detail-panel processing-panel">
              <div className="processing-orb"><Sparkles size={21} /></div>
              <h2>Following the evidence</h2>
              <p>Our research agents are gathering sources and shaping their findings into a report.</p>
              <div className="progress-track"><span /></div>
              <div className="progress-caption">Research in progress</div>
            </div>
          ) : task.status === "pending" ? (
            <div className="detail-panel processing-panel">
              <div className="processing-orb"><Clock3 size={21} /></div>
              <h2>Waiting to start</h2>
              <p>This project is pending and has not been started yet.</p>
            </div>
          ) : (
            <div className="detail-panel processing-panel">
              <div className="processing-orb"><X size={20} /></div>
              <h2>Research could not be completed</h2>
              <p>Review the task status and error details above, then start a new project if needed.</p>
            </div>
          )}
          <div className="detail-panel sources-panel">
            <div className="panel-heading"><div><h2>Sources</h2><p>References uncovered during research</p></div><span className="count-pill">{sources.length}</span></div>
            {sources.length ? (
              <div className="source-list">
                {sources.map((source) => (
                  <a className="source-item" key={source.id} href={source.url} target="_blank" rel="noreferrer">
                    <span className="source-number">{String(sources.indexOf(source) + 1).padStart(2, "0")}</span>
                    <span className="source-copy"><strong>{source.title || source.domain || source.url}</strong><span>{source.snippet || source.url}</span></span>
                    <ArrowUpRight size={15} />
                  </a>
                ))}
              </div>
            ) : <p className="panel-empty">{task.status === "running" ? "Sources will appear as the research progresses." : "No sources were saved for this project."}</p>}
          </div>
        </div>
        <aside className="detail-aside">
          <div className="detail-panel">
            <div className="panel-heading"><div><h2>Agent activity</h2><p>How the team worked</p></div></div>
            {logs.length ? (
              <div className="activity-list">
                {logs.map((log) => (
                  <div className="activity-item" key={log.id}>
                    <span className={`activity-dot ${log.execution_status === "completed" ? "done" : log.execution_status === "failed" ? "failed" : ""}`}>
                      {log.execution_status === "completed" ? <Check size={11} /> : <span />}
                    </span>
                    <span className="activity-copy"><strong>{log.agent_name.replace(/_/g, " ")}</strong><span>{log.error_message || statusLabel(log.execution_status)}{log.execution_time_ms ? ` · ${(log.execution_time_ms / 1000).toFixed(1)}s` : ""}</span></span>
                  </div>
                ))}
              </div>
            ) : <p className="panel-empty">{task.status === "running" ? "Agent updates will show here." : "No agent activity recorded."}</p>}
          </div>
          <div className="detail-panel project-info">
            <h2>Project details</h2>
            <div><span>Status</span><StatusBadge status={task.status} /></div>
            <div><span>Review</span><strong>{task.review_status ? statusLabel(task.review_status) : "—"}</strong></div>
            <div><span>Revisions</span><strong>{task.revision_count}</strong></div>
            <div><span>Sources</span><strong>{sources.length}</strong></div>
            {task.completed_at && <div><span>Completed</span><strong>{formatDate(task.completed_at)}</strong></div>}
          </div>
        </aside>
      </div>
    </section>
  );
}
