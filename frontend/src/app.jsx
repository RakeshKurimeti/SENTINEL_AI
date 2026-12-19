
import React, { useEffect, useMemo, useState } from "react";

import {
  getHealth,
  getCloudLogs,
  analyzeLogs,
  runInvestigation
} from "./services/api";

import {
  Activity,
  AlertTriangle,
  ArrowDown,
  ArrowUpRight,
  Bot,
  Check,
  CheckCircle2,
  ChevronRight,
  Clock3,
  FileText,
  Filter,
  LayoutDashboard,
  Menu,
  Search,
  Server,
  Shield,
  ShieldCheck,
  Sparkles,
  Terminal,
  Workflow,
  X
} from "lucide-react";

import {
  Area,
  AreaChart,
  CartesianGrid,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis
} from "recharts";

// SAMPLE DATA - FOR VISUAL DESIGN ONLY
const chartData = [
  { time: "08:00", logs: 1200, alerts: 22 },
  { time: "09:00", logs: 1800, alerts: 35 },
  { time: "10:00", logs: 1450, alerts: 18 },
  { time: "11:00", logs: 2400, alerts: 54 },
  { time: "12:00", logs: 2100, alerts: 39 },
  { time: "13:00", logs: 2800, alerts: 72 },
  { time: "14:00", logs: 3200, alerts: 88 }
];

// ACTUAL FIVE BACKEND AGENTS
const agents = [
  {
    name: "Log Analysis Agent",
    detail:
      "Analyzes application logs using Gemini AI and identifies potential root causes."
  },
  {
    name: "Database Investigation Agent",
    detail:
      "Detects database timeouts, connection failures and retry evidence."
  },
  {
    name: "Infrastructure Investigation Agent",
    detail:
      "Monitors CPU, memory, disk utilization and local system health."
  },
  {
    name: "Deployment Investigation Agent",
    detail:
      "Checks available application logs for deployment-related failures."
  },
  {
    name: "Dependency Investigation Agent",
    detail:
      "Identifies service failures and possible cascading failures."
  }
];

function Badge({ level, children }) {
  const value = level || children;
  const cls = String(value)
    .toLowerCase()
    .replaceAll(" ", "-");

  return (
    <span className={`badge ${cls}`}>
      {children || value}
    </span>
  );
}

function StatCard({ title, value, note, icon: Icon, tone }) {
  return (
    <article className="stat-card">
      <div className="stat-top">
        <span>{title}</span>
        <span className={`stat-icon ${tone}`}>
          <Icon size={18} />
        </span>
      </div>

      <div className="stat-value">{value}</div>
      <div className="stat-note">{note}</div>
    </article>
  );
}

export default function App() {
  const [page, setPage] = useState("Overview");

  const [logs, setLogs] = useState([]);
  const [backendStatus, setBackendStatus] = useState("Checking");

  const [loadingLogs, setLoadingLogs] = useState(true);

  const [analysis, setAnalysis] = useState("");
  const [analyzing, setAnalyzing] = useState(false);

  const [investigation, setInvestigation] = useState(null);
  const [investigating, setInvestigating] = useState(false);

  const [apiError, setApiError] = useState("");

  const [search, setSearch] = useState("");
  const [severity, setSeverity] = useState("All");

  const [mobileNav, setMobileNav] = useState(false);
  const [notice, setNotice] = useState("");

  // LOAD BACKEND DATA
  useEffect(() => {
    async function loadBackendData() {
      try {
        setBackendStatus("Checking");

        const health = await getHealth();

        if (health.status !== "healthy") {
          throw new Error("Backend is not healthy");
        }

        setBackendStatus("Connected");

        const actualLogs = await getCloudLogs({ limit: 100 });
        console.log("Fetched logs:", actualLogs);
        console.log("Total logs:", actualLogs.length);
        console.log(
          "Severity values:",
           actualLogs.map(log => log.severity)
);
        setLogs(actualLogs);

        setApiError("");
      } catch (error) {
        console.error("Backend connection error:", error);

        setBackendStatus("Disconnected");
        setApiError(error.message);
      } finally {
        setLoadingLogs(false);
      }
    }

    loadBackendData();
  }, []);
  
  // AUTOMATIC CLOUD LOG REFRESH
useEffect(() => {
  const interval = setInterval(async () => {
    try {
      const latestLogs = await getCloudLogs({ limit: 100 });
      setLogs(latestLogs);
      setApiError("");
    } catch (error) {
      console.error("Cloud log refresh failed:", error);
    }
  }, 10000);

  return () => clearInterval(interval);
}, []);

  // FILTER LOGS
  const filteredLogs = useMemo(() => {
    return logs.filter((log) => {
      const matchesSeverity =
        severity === "All" ||
        log.level === severity ||
        (severity === "Critical" && log.severity >= 6);

      const haystack =
        `${log.id} ${log.message} ${log.source} ${log.host}`.toLowerCase();

      return (
        matchesSeverity &&
        haystack.includes(search.toLowerCase())
      );
    });
  }, [logs, search, severity]);
  // BUILD CHART DATA FROM SUPABASE LOGS
  const liveChartData = useMemo(() => {
    const groups = {};

    logs.forEach((log) => {
      if (!log.timestamp) return;

      const date = new Date(log.timestamp);
      if (Number.isNaN(date.getTime())) return;

      // Group logs into 10-minute intervals.
      date.setMinutes(Math.floor(date.getMinutes() / 10) * 10, 0, 0);
      const key = date.toISOString();

      if (!groups[key]) {
        groups[key] = {
          timestamp: date.getTime(),
          time: date.toLocaleTimeString("en-GB", {
            hour: "2-digit",
            minute: "2-digit",
          }),
          logs: 0,
          alerts: 0,
        };
      }

      groups[key].logs += 1;
      if (Number(log.severity) >= 6) {
        groups[key].alerts += 1;
      }
    });

    return Object.values(groups).sort((a, b) => a.timestamp - b.timestamp);
  }, [logs]);

  // BUILD SEVERITY DISTRIBUTION FROM CLOUD LOGS
  const severityDistribution = useMemo(() => {
    return Array.from({ length: 10 }, (_, index) => {
      const severity = index + 1;
      return {
        severity,
        count: logs.filter((log) => Number(log.severity) === severity).length,
      };
    });
  }, [logs]);

  // REFRESH LOGS
  const refreshLogs = async () => {
    try {
      setLoadingLogs(true);
      setApiError("");

      const actualLogs = await getCloudLogs({ limit: 100 }); 
      setLogs(actualLogs);
      setNotice("Supabase cloud logs refreshed successfully.");
    } catch (error) {
      setApiError(error.message);
      setNotice("Unable to refresh application logs.");
    } finally {
      setLoadingLogs(false);
    }
  };

  // GEMINI LOG ANALYSIS
  const runAnalysis = async () => {
    try {
      setAnalyzing(true);
      setApiError("");
      setAnalysis("");

      const result = await analyzeLogs();

      setAnalysis(
        result.report || "No analysis report received."
      );
    } catch (error) {
      console.error("AI analysis error:", error);

      setApiError(error.message || "AI analysis failed.");
    } finally {
      setAnalyzing(false);
    }
  };

  // COMPLETE LANGGRAPH INVESTIGATION
  const runFullInvestigation = async () => {
    try {
      setInvestigating(true);
      setApiError("");
      setNotice("");
      setInvestigation(null);

      const result = await runInvestigation();

      setInvestigation(result);

      if (result.investigation_status === "COMPLETED") {
        setNotice(
          "Full multi-agent investigation completed successfully."
        );
      } else {
        setNotice(
          "Investigation completed with errors. Review agent results."
        );
      }
    } catch (error) {
      console.error("Full investigation error:", error);

      setApiError(
        error.message || "Full investigation failed."
      );
    } finally {
      setInvestigating(false);
    }
  };

  // NAVIGATION
  const navItems = [
    { name: "Overview", icon: LayoutDashboard },
    { name: "Logs", icon: Terminal },
    { name: "Incidents", icon: AlertTriangle },
    { name: "AI Agents", icon: Workflow }
  ];

  return (
    <div className="app-shell">

      {/* SIDEBAR */}
      <aside className={`sidebar ${mobileNav ? "open" : ""}`}>

        <div className="brand">
          <div className="brand-mark">
            <ShieldCheck size={23} />
          </div>

          <div>
            <strong>SENTINEL AI</strong>
            <small>LOG INTELLIGENCE</small>
          </div>

          <button
            className="mobile-close"
            onClick={() => setMobileNav(false)}
          >
            <X size={18} />
          </button>
        </div>

        <div className="workspace-label">WORKSPACE</div>

        <nav>
          {navItems.map((item) => (
            <button
              key={item.name}
              className={`nav-item ${
                page === item.name ? "active" : ""
              }`}
              onClick={() => {
                setPage(item.name);
                setMobileNav(false);
              }}
            >
              <item.icon size={18} />

              {item.name}

              {page === item.name && (
                <ChevronRight
                  size={15}
                  className="nav-arrow"
                />
              )}
            </button>
          ))}
        </nav>

        <div className="sidebar-bottom">

          <div className="system-card">
            <span className="pulse-dot" />

            <div>
              <b>
                {backendStatus === "Connected"
                  ? "Backend connected"
                  : backendStatus === "Checking"
                  ? "Connecting..."
                  : "Backend disconnected"}
              </b>

              <small>
                {loadingLogs
                  ? "Loading application logs..."
                  : `${logs.length} application logs received`}
              </small>
            </div>
          </div>

          <div className="user-row">
            <div className="avatar">SA</div>

            <div>
              <b>System Analyst</b>
              <small>Sentinel AI workspace</small>
            </div>
          </div>

        </div>
      </aside>

      {/* MAIN CONTENT */}
      <main className="main-area">

        {/* TOPBAR */}
        <header className="topbar">

          <button
            className="menu-button"
            onClick={() => setMobileNav(true)}
          >
            <Menu size={20} />
          </button>

          <div className="breadcrumbs">
            Workspace <span>/</span> <b>{page}</b>
          </div>

          <div className="top-actions">
            <span className="live-indicator">
              <i /> BACKEND CONNECTED
            </span>

            <span className="top-date">
              <Clock3 size={14} />
              Monitoring enabled
            </span>

            <div className="avatar small-avatar">SA</div>
          </div>

        </header>

        <div className="content">

          {/* PAGE HEADING */}
          <div className="page-heading">

            <div>
              <div className="eyebrow">
                APPLICATION INCIDENT MONITORING
              </div>

              <h1>
                {page === "Overview"
                  ? "Command center"
                  : page}
              </h1>

              <p>
                {page === "Overview"
                  ? "Monitor application health, investigate failures and identify root causes."
                  : page === "Logs"
                  ? "Search, filter and investigate application logs."
                  : page === "Incidents"
                  ? "Review the latest multi-agent incident investigation."
                  : "Monitor the five-agent investigation workflow."}
              </p>
            </div>

            <button
              className="button primary"
              onClick={refreshLogs}
              disabled={loadingLogs}
            >
              <Activity size={16} />

              {loadingLogs
                ? "Refreshing..."
                : "Refresh logs"}
            </button>

          </div>

          {/* NOTIFICATION */}
          {notice && (
            <div className="notice">
              <CheckCircle2 size={16} />

              {notice}

              <button onClick={() => setNotice("")}>
                <X size={15} />
              </button>
            </div>
          )}

          {/* ERROR */}
          {apiError && (
            <div className="notice">
              <AlertTriangle size={16} />
              {apiError}
            </div>
          )}

          {/* FULL INVESTIGATION SECTION */}
          {page === "Overview" && (
            <section className="panel investigation-panel">

              <div className="panel-heading">
                <div>
                  <h2>AI Incident Investigation</h2>

                  <p>
                    Run all five investigation agents through LangGraph.
                  </p>
                </div>

                <Badge level="info">
                  MULTI-AGENT SYSTEM
                </Badge>
              </div>

              <button
                className="button primary"
                onClick={runFullInvestigation}
                disabled={
                  investigating ||
                  backendStatus !== "Connected"
                }
              >
                <Sparkles size={16} />

                {investigating
                  ? "Investigating incident..."
                  : "Run Full Investigation"}
              </button>

              {investigating && (
                <div className="empty-state">
                  <Activity size={20} />

                  <p>
                    Running Log Analysis, Database,
                    Infrastructure, Deployment and Dependency
                    agents. Please wait...
                  </p>
                </div>
              )}

              {/* INVESTIGATION RESULTS */}
              {investigation && (
                <div className="investigation-results">

                  <div className="investigation-summary">

                    <div>
                      <span>Incident ID</span>
                      <strong>
                        {investigation.incident_id}
                      </strong>
                    </div>

                    <div>
                      <span>Investigation Status</span>

                      <Badge
                        level={
                          investigation.investigation_status ===
                          "COMPLETED"
                            ? "success"
                            : "warning"
                        }
                      >
                        {investigation.investigation_status}
                      </Badge>
                    </div>

                    <div>
                      <span>Investigation Time</span>
                      <strong>
                        {investigation.investigation_time
                          ? new Date(
                              investigation.investigation_time
                            ).toLocaleString()
                          : "Unavailable"}
                      </strong>
                    </div>

                  </div>

                  <h3>Agent Investigation Results</h3>

                  {/* LOG ANALYSIS */}
                  <details className="analysis-block" open>
                    <summary>
                      <Bot size={17} />
                      Log Analysis Agent
                    </summary>

                    <div className="analysis-report">
                      {investigation.log_analysis ||
                        "No report available."}
                    </div>
                  </details>

                  {/* DATABASE */}
                  <details className="analysis-block">
                    <summary>
                      <Bot size={17} />
                      Database Investigation Agent
                    </summary>

                    <pre>
                      {JSON.stringify(
                        investigation.database_findings,
                        null,
                        2
                      )}
                    </pre>
                  </details>

                  {/* INFRASTRUCTURE */}
                  <details className="analysis-block">
                    <summary>
                      <Bot size={17} />
                      Infrastructure Investigation Agent
                    </summary>

                    <pre>
                      {JSON.stringify(
                        investigation.infrastructure_findings,
                        null,
                        2
                      )}
                    </pre>
                  </details>

                  {/* DEPLOYMENT */}
                  <details className="analysis-block">
                    <summary>
                      <Bot size={17} />
                      Deployment Investigation Agent
                    </summary>

                    <pre>
                      {JSON.stringify(
                        investigation.deployment_findings,
                        null,
                        2
                      )}
                    </pre>
                  </details>

                  {/* DEPENDENCY */}
                  <details className="analysis-block">
                    <summary>
                      <Bot size={17} />
                      Dependency Investigation Agent
                    </summary>

                    <pre>
                      {JSON.stringify(
                        investigation.dependency_findings,
                        null,
                        2
                      )}
                    </pre>
                  </details>

                  {/* AGENT ERRORS */}
                  {investigation.agent_errors?.length > 0 && (
                    <div className="notice">
                      <AlertTriangle size={16} />

                      <div>
                        <strong>Agent errors</strong>

                        <ul>
                          {investigation.agent_errors.map(
                            (error, index) => (
                              <li key={index}>{error}</li>
                            )
                          )}
                        </ul>
                      </div>
                    </div>
                  )}

                  {/* SAFETY NOTE */}
                  <div className="approval-note">
                    <AlertTriangle size={16} />

                    <span>
                      Findings are investigative recommendations.
                      No production database, deployment or
                      infrastructure changes have been executed.
                    </span>
                  </div>

                </div>
              )}

            </section>
          )}

          {/* OVERVIEW PAGE */}
          {page === "Overview" && (
            <>

              <section className="stats-grid">

                <StatCard
                  title="Total logs received"
                  value={logs.length}
                  note="Records retrieved from Supabase"
                  icon={FileText}
                  tone="blue"
                />

                <StatCard
                  title="Error logs"
                  value={
                    logs.filter(
                      (log) => log.level === "ERROR"
                    ).length
                  }
                  note="From Supabase cloud logs"
                  icon={AlertTriangle}
                  tone="red"
                />

                <StatCard
                  title="Warning logs"
                  value={
                    logs.filter(
                      (log) => log.level === "WARNING"
                    ).length
                  }
                  note="From Supabase cloud logs"
                  icon={Activity}
                  tone="amber"
                />

                <StatCard
                  title="Backend status"
                  value={backendStatus}
                  note="FastAPI health check"
                  icon={CheckCircle2}
                  tone="green"
                />

                <StatCard
                  title="Critical logs"
                  value={logs.filter((log) => log.severity >= 6).length}
                  note="Severity scores 6–10"
                  icon={Shield}
                  tone="red"
                />

              </section>

              <section className="dashboard-grid">

                <article className="panel chart-panel">

                  <div className="panel-heading">
                    <div>
                      <h2>Live Log Activity</h2>
                      <p>
                        Actual monitoring records from Supabase
                      </p>
                    </div>

                    <Badge level="success">
                     CLOUD DATA
                    </Badge>
                  </div>

                  <div className="chart-wrap">

                    <ResponsiveContainer
                      width="100%"
                      height="100%"
                    >
                      <AreaChart
                        data={liveChartData}
                        margin={{
                          top: 10,
                          right: 8,
                          left: -18,
                          bottom: 0
                        }}
                      >
                        <defs>
                          <linearGradient
                            id="logFill"
                            x1="0"
                            y1="0"
                            x2="0"
                            y2="1"
                          >
                            <stop
                              offset="0%"
                              stopColor="#38bdf8"
                              stopOpacity={0.25}
                            />

                            <stop
                              offset="100%"
                              stopColor="#38bdf8"
                              stopOpacity={0}
                            />
                          </linearGradient>
                        </defs>

                        <CartesianGrid
                          stroke="#243247"
                          strokeDasharray="3 3"
                          vertical={false}
                        />

                        <XAxis
                          dataKey="time"
                          stroke="#71839a"
                          tickLine={false}
                          axisLine={false}
                        />

                        <YAxis
                          stroke="#71839a"
                          tickLine={false}
                          axisLine={false}
                        />

                        <Tooltip
                          contentStyle={{
                            background: "#111d2d",
                            border: "1px solid #2a3b52",
                            borderRadius: 10,
                            color: "#e8f1fb"
                          }}
                        />

                        <Area
                          type="monotone"
                          dataKey="logs"
                          stroke="#38bdf8"
                          strokeWidth={2.5}
                          fill="url(#logFill)"
                        />

                        <Area
                          type="monotone"
                          dataKey="alerts"
                          stroke="#f59e0b"
                          strokeWidth={2}
                          fill="transparent"
                        />

                      </AreaChart>
                    </ResponsiveContainer>

                  </div>

                  
<div className="chart-legend">
  <span>
    <i className="legend-blue" />
    Total cloud logs
  </span>

  <span>
    <i className="legend-amber" />
    Critical logs (6–10)
  </span>
</div>

</article>

<article className="panel">

  <div className="panel-heading">
    <div>
      <h2>Investigation Agents</h2>
      <p>Configured backend agents</p>
    </div>

    <Bot size={18} />
  </div>

  <div className="agent-mini-list">
    {agents.map((agent) => (
      <div
        className="agent-mini"
        key={agent.name}
      >
        <span className="agent-dot active-dot" />
        <span>{agent.name}</span>

        <Badge level="success">
          Ready
        </Badge>
      </div>
    ))}
  </div>

  <button
    className="button secondary full-button"
    onClick={() => setPage("AI Agents")}
  >
    Open agent workflow
    <ChevronRight size={15} />
  </button>

</article>

</section>

{/* SEVERITY DISTRIBUTION */}
<section className="panel severity-panel">

  <div className="panel-heading">
    <div>
      <h2>Severity Distribution</h2>
      <p>Cloud logs grouped by severity score</p>
    </div>

    <Badge level="success">
      CLOUD DATA
    </Badge>
  </div>

  <div className="severity-list">
    {severityDistribution.map((item) => (
      <div className="severity-row" key={item.severity}>

        <span className="severity-label">
          {item.severity}/10
        </span>

        <div className="severity-track">
          <div
            className={`severity-fill ${
              item.severity >= 6 ? "critical" : "normal"
            }`}
            style={{
              width: `${
                logs.length
                  ? (item.count / logs.length) * 100
                  : 0
              }%`,
            }}
          />
        </div>

        <span className="severity-count">
          {item.count}
        </span>

      </div>
    ))}
  </div>

</section>

<section className="panel">

  <div className="panel-heading">
    <div>
      <h2>Recent Application Events</h2>
      <p>
        Latest activity from connected application services
      </p>
    </div>

    <button
      className="text-button"
      onClick={() => setPage("Logs")}
    >
      View all
      <ArrowUpRight size={14} />
    </button>
  </div>

  <LogTable
    logs={logs.slice(0, 5)}
    compact
  />

</section>
</>
          )}

          {/* LOGS PAGE */}
          {page === "Logs" && (
            <section className="panel">
              <div className="panel-heading">
                <div>
                  <h2>Application Log Explorer</h2>
                  <p>Inspect events received from Supabase cloud monitoring.</p>
                </div>
                <Badge level="info">{filteredLogs.length} RESULTS</Badge>
              </div>

              <div className="filter-bar">
                <div className="search-box">
                  <Search size={16} />
                  <input
                    value={search}
                    onChange={(e) => setSearch(e.target.value)}
                    placeholder="Search message, service, host or ID..."
                  />
                  {search && (
                    <button onClick={() => setSearch("")}>
                      <X size={14} />
                    </button>
                  )}
                </div>

                <div className="select-wrap">
                  <Filter size={15} />
                  <select
                    value={severity}
                    onChange={(e) => setSeverity(e.target.value)}
                  >
                    <option value="All">All severities</option>
                    <option value="INFO">INFO</option>
                    <option value="ERROR">ERROR</option>
                    <option value="WARNING">WARNING</option>
                    <option value="Critical">Critical (6–10)</option>
                  </select>
                </div>
              </div>

              {!loadingLogs && (
                <div className="analysis-action">
                  <button
                    className="button primary"
                    onClick={runAnalysis}
                    disabled={analyzing || logs.length === 0}
                  >
                    <Sparkles size={16} />
                    {analyzing ? "Analyzing logs..." : "Run Gemini Log Analysis"}
                  </button>
                </div>
              )}

              {analysis && (
                <section className="analysis-block">
                  <div className="analysis-title">
                    <Sparkles size={16} />
                    Gemini AI Investigation Report
                  </div>
                  <div className="analysis-report">{analysis}</div>
                </section>
              )}

              {loadingLogs ? (
                <div className="empty-state">
                  <Activity size={20} />
                  Loading cloud application logs...
                </div>
              ) : (
                <>
                  <LogTable logs={filteredLogs} />
                  {filteredLogs.length === 0 && (
                    <div className="empty-state">No logs match your search.</div>
                  )}
                  <div className="table-foot">
                    Showing {filteredLogs.length} records from the latest cloud logs retrieved.
                  </div>
                </>
              )}
            </section>
          )}

          {/* INCIDENTS PAGE */}
          {page === "Incidents" && (
            <section className="panel">

              <div className="panel-heading">
                <div>
                  <h2>Incident Investigation</h2>
                  <p>
                    Review the latest full multi-agent investigation.
                  </p>
                </div>

                <Badge level="info">
                  {investigation
                    ? investigation.investigation_status
                    : "NOT STARTED"}
                </Badge>
              </div>

              {!investigation ? (
                <div className="empty-state">
                  No investigation has been run yet.

                  <button
                    className="button primary"
                    onClick={runFullInvestigation}
                    disabled={investigating}
                  >
                    <Sparkles size={16} />
                    {investigating
                      ? "Investigating..."
                      : "Start Investigation"}
                  </button>
                </div>
              ) : (
                <div className="investigation-results">

                  <h3>
                    Incident {investigation.incident_id}
                  </h3>

                  <details open className="analysis-block">
                    <summary>Log Analysis Findings</summary>

                    <div className="analysis-report">
                      {investigation.log_analysis}
                    </div>
                  </details>

                  <details className="analysis-block">
                    <summary>Database Findings</summary>

                    <pre>
                      {JSON.stringify(
                        investigation.database_findings,
                        null,
                        2
                      )}
                    </pre>
                  </details>

                  <details className="analysis-block">
                    <summary>Infrastructure Findings</summary>

                    <pre>
                      {JSON.stringify(
                        investigation.infrastructure_findings,
                        null,
                        2
                      )}
                    </pre>
                  </details>

                  <details className="analysis-block">
                    <summary>Deployment Findings</summary>

                    <pre>
                      {JSON.stringify(
                        investigation.deployment_findings,
                        null,
                        2
                      )}
                    </pre>
                  </details>

                  <details className="analysis-block">
                    <summary>Dependency Findings</summary>

                    <pre>
                      {JSON.stringify(
                        investigation.dependency_findings,
                        null,
                        2
                      )}
                    </pre>
                  </details>

                </div>
              )}

            </section>
          )}

          {/* AI AGENTS PAGE */}
          {page === "AI Agents" && (
            <section className="panel workflow-panel">

              <div className="panel-heading">

                <div>
                  <h2>Multi-Agent Investigation Workflow</h2>

                  <p>
                    Actual LangGraph backend investigation pipeline.
                  </p>
                </div>

                <Badge level="success">
                  WORKFLOW CONFIGURED
                </Badge>

              </div>

              <div className="workflow-intro">
                <Bot size={22} />

                <div>
                  <b>
                    How SENTINEL AI investigates an incident
                  </b>

                  <p>
                    Five specialized agents execute sequentially
                    through the LangGraph orchestrator.
                  </p>
                </div>
              </div>

              <div className="workflow-list">

                {agents.map((agent, index) => (
                  <React.Fragment key={agent.name}>

                    <article className="workflow-step">

                      <div className="step-number">
                        {String(index + 1).padStart(2, "0")}
                      </div>

                      <div className="step-icon">
                        <Bot size={19} />
                      </div>

                      <div className="step-copy">
                        <h3>{agent.name}</h3>
                        <p>{agent.detail}</p>
                      </div>

                      <Badge level="success">
                        Ready
                      </Badge>

                    </article>

                    {index !== agents.length - 1 && (
                      <div className="workflow-connector">
                        <ArrowDown size={16} />
                      </div>
                    )}

                  </React.Fragment>
                ))}

              </div>

              <div className="workflow-note">
                <Sparkles size={16} />

                <span>
                  Agents execute in sequence. Their outputs are
                  combined into one investigation result. Live
                  streaming of individual agent execution is not
                  implemented yet.
                </span>
              </div>

              <button
                className="button primary"
                onClick={runFullInvestigation}
                disabled={investigating}
              >
                <Sparkles size={16} />

                {investigating
                  ? "Running investigation..."
                  : "Run All Five Agents"}
              </button>

            </section>
          )}

          {/* FOOTER */}
          <footer className="footer">
            <span>
              © 2026 SENTINEL AI · Multi-Agent Incident Investigation
            </span>

            <span>
              <i className="pulse-dot" />
              Backend-connected prototype
            </span>
          </footer>

        </div>
      </main>

    </div>
  );
}

// REUSABLE LOG TABLE
function LogTable({ logs, compact = false }) {
  return (
    <div className="table-scroll">

      <table>

        <thead>
          <tr>
            <th>EVENT ID</th>
            <th>TIME</th>
            <th>SOURCE / MESSAGE</th>
            <th>HOST</th>
            <th>SEVERITY</th>
          </tr>
        </thead>

        <tbody>

          {logs.map((log) => (
            <tr key={log.id}>

              <td className="mono">
                {log.id}
              </td>

              <td className="time-cell">
                {log.time}
              </td>

              <td>
                <div className="log-message">
                  <b>{log.source}</b>
                  <span>{log.message}</span>
                </div>
              </td>

              <td className="host-cell">
                {log.host}
              </td>

              <td>
               <Badge level={log.level}>
                 {log.level} · {log.severity ?? "N/A"}/10
               </Badge>
              </td>

            </tr>
          ))}

        </tbody>

      </table>

    </div>
  );
}
