import React, { useEffect, useState } from "react";
import { createRoot } from "react-dom/client";
import "./style.css";

type Mode = "research_radar" | "decision_mission" | "repository_steward";
type View =
  | "Overview"
  | "Setup"
  | "Responsibilities"
  | "Run detail"
  | "Decisions"
  | "Settings & usage";
type Case = {
  source_mode: string;
  contract: {
    mode: Mode;
    objective: string;
    provider: string;
    hosted_model: string | null;
    report_detail: string;
  };
};
type Contract = {
  id: string;
  status: string;
  objective: string;
  mode: Mode;
  latest_version: number;
  active_version: number | null;
  source_mode: string;
};
type Run = {
  id: string;
  contract_id: string;
  version: number;
  slot: string;
  state: string;
};
type Version = { version: number; hash: string; case: Case };
type Decision = {
  id: string;
  run_id: string;
  kind: string;
  reason: string;
  state: string;
  occurrences: number;
};
type Feedback = {
  id: string;
  run_id: string;
  state: string;
  previous: string;
  proposed: string;
};
type ModelAttempt = {
  provider: string;
  model: string;
  input_tokens: number | null;
  output_tokens: number | null;
};
type Evidence = {
  id: string;
  uri: string;
  excerpt: string;
  content_hash: string;
};
type Report = {
  reading_notes?: {reading_priority:number;title:string;source:string;type:string;date:string|null;authors:string[];problem_context:string;reported_contribution:string;concepts:string[];relevance:string[];why_read:string;prerequisites:string;activity:string;limitations:string}[];
  status: string;
  mode: string;
  provider: string;
  findings: { text: string; evidence_id: string }[];
  evidence: Evidence[];
  issues: string[];
  limitations: string[];
  matrix?: {
    option: string;
    criterion: string;
    assessment: string;
    evidence: string[];
  }[];
  recommendation?: string;
};
type RunDetail = Run & {
  report: Report | null;
  attempts: { node: string; attempt: number; state: string }[];
  tasks: { node: string; state: string; spec: string }[];
  model_attempts: ModelAttempt[];
};
const names: Record<Mode, string> = {
  research_radar: "Research Radar",
  decision_mission: "Technical Decision Mission",
  repository_steward: "Repository Steward",
};
const objectives: Record<Mode, string> = {
  research_radar: "Track material reliability research.",
  decision_mission: "Choose a database for concurrent inventory updates.",
  repository_steward: "Summarize recent repository changes.",
};
const views: View[] = [
  "Overview",
  "Setup",
  "Responsibilities",
  "Run detail",
  "Decisions",
  "Settings & usage",
];
let csrf = "";
async function api<T>(
  path: string,
  method = "GET",
  body?: unknown,
): Promise<T> {
  if (!csrf && method !== "GET") {
    const session = await fetch("/api/v1/session").then((r) => r.json());
    csrf = session.csrf;
  }
  const res = await fetch("/api/v1" + path, {
    method,
    headers: { "Content-Type": "application/json", "X-Alter-CSRF": csrf },
    body: body === undefined ? undefined : JSON.stringify(body),
  });
  const result = await res.json();
  if (!res.ok) {
    if (res.status === 403) csrf = "";
    throw Error(result.error || result.detail || "Request failed");
  }
  return result;
}
function Tag({ value }: { value: string }) {
  return (
    <span className={"tag " + value.toLowerCase()}>
      {value.replaceAll("_", " ")}
    </span>
  );
}
function App() {
  const [view, go] = useState<View>("Overview"),
    [contracts, setContracts] = useState<Contract[]>([]),
    [runs, setRuns] = useState<Run[]>([]);
  const [decisions, setDecisions] = useState<Decision[]>([]),
    [feedback, setFeedback] = useState<Feedback[]>([]);
  const [detail, showDetail] = useState<RunDetail | null>(null),
    [runId, selectRun] = useState(""),
    [error, fail] = useState(""),
    [busy, setBusy] = useState(false);
  const [usage, setUsage] = useState<{
    provider: string;
    model_attempts: ModelAttempt[];
    reported_attention: {
      category: string;
      observations: number;
      measured_seconds: number;
    }[];
  } | null>(null);
  const [mode, setMode] = useState<Mode>("research_radar"),
    [objective, setObjective] = useState(objectives.research_radar);
  const [source, setSource] = useState("fixture"),
    [provider, setProvider] = useState("mock"),
    [model, setModel] = useState("mistral:latest");
  const [keyword, setKeyword] = useState("reliability"),
    [repo, setRepo] = useState("octocat/Hello-World"),
    [interval, setIntervalSeconds] = useState(86400);
  const [workload, setWorkload] = useState(
      "Concurrent updates to independent inventory rows.",
    ),
    [options, setOptions] = useState("sqlite, postgresql"),
    [criteria, setCriteria] = useState("independent_row_writes");
  const [draft, setDraft] = useState(""),
    [editId, setEditId] = useState(""),
    [version, setVersion] = useState<Version | null>(null),
    [notice, notify] = useState("");
  const [attentionKind, setAttentionKind] = useState("review"),
    [activeSeconds, setActiveSeconds] = useState("");
  async function refresh() {
    const [cs, rs, ds, fs, us] = await Promise.all([
      api<Contract[]>("/contracts"),
      api<Run[]>("/runs"),
      api<Decision[]>("/decisions"),
      api<Feedback[]>("/feedback"),
      api<typeof usage>("/usage"),
    ]);
    setContracts(cs);
    setRuns(rs);
    setDecisions(ds);
    setFeedback(fs);
    setUsage(us);
  }
  useEffect(() => {
    let active = true;
    async function poll() {
      if (active)
        try {
          await refresh();
        } catch (e) {
          if (active) fail(String(e));
        }
    }
    void poll();
    const t = window.setInterval(poll, 3500);
    return () => {
      active = false;
      clearInterval(t);
    };
  }, []);
  useEffect(() => {
    if (!runId) return;
    let active = true;
    async function read() {
      try {
        const d = await api<RunDetail>("/runs/" + runId);
        if (active) showDetail(d);
      } catch (e) {
        if (active) fail(String(e));
      }
    }
    void read();
    const t = window.setInterval(read, 2500);
    return () => {
      active = false;
      clearInterval(t);
    };
  }, [runId]);
  async function act(fn: () => Promise<void>) {
    setBusy(true);
    fail("");
    notify("");
    try {
      await fn();
      await refresh();
    } catch (e) {
      fail(String(e));
    } finally {
      setBusy(false);
    }
  }
  const action = (fn: () => Promise<void>) => () => {
    if (!busy) void act(fn);
  };
  function openRun(id: string) {
    selectRun(id);
    go("Run detail");
  }
  async function review(c: Contract) {
    const d = await api<{ versions: Version[] }>("/contracts/" + c.id);
    setVersion(d.versions[0]);
    setEditId(c.id);
    setDraft(JSON.stringify(d.versions[0].case, null, 2));
    go("Responsibilities");
  }
  const split = (s: string) =>
    s
      .split(",")
      .map((x) => x.trim())
      .filter(Boolean);
  const compile = action(async () => {
    const data = await api<{ status: string; case?: Case; fields?: string[] }>(
      "/contracts/compile",
      "POST",
      {
        mode,
        objective,
        source_mode: source,
        provider,
        model: provider === "mock" ? null : model,
        keyword,
        repository: repo,
        interval_seconds: interval,
        grant_expires_at:
          source === "public" ? Math.floor(Date.now() / 1000) + 86400 : null,
        workload,
        options: split(options),
        criteria: split(criteria),
      },
    );
    if (!data.case) throw Error("Supply " + data.fields?.join(", "));
    setEditId("");
    setVersion(null);
    setDraft(JSON.stringify(data.case, null, 2));
  });
  function recent() {
    return runs.length ? (
      <div className="list">
        {runs.map((r) => (
          <button key={r.id} className="row" onClick={() => openRun(r.id)}>
            <span>
              <strong>
                {contracts.find((c) => c.id === r.contract_id)?.objective ||
                  r.id}
              </strong>
              <small>
                Version {r.version} · {r.slot}
              </small>
            </span>
            <Tag value={r.state} />
          </button>
        ))}
      </div>
    ) : (
      <p className="empty">
        Runs appear here after you activate a responsibility.
      </p>
    );
  }
  return (
    <div className="app">
      <aside>
        <div className="brand">
          <span className="mark">A</span> ALTER
        </div>
        <nav aria-label="Workspace">
          {views.map((v) => (
            <button
              className={view === v ? "selected" : ""}
              key={v}
              onClick={() => {
                go(v);
                fail("");
                notify("");
                if (v === "Setup") {
                  setDraft("");
                  setEditId("");
                  setVersion(null);
                }
              }}
            >
              {v}
              {v === "Decisions" &&
                decisions.some((d) => d.state === "OPEN") && (
                  <b>{decisions.filter((d) => d.state === "OPEN").length}</b>
                )}
            </button>
          ))}
        </nav>
        <footer>
          Single-owner workspace
          <br />
          Local deployment
        </footer>
      </aside>
      <main>
        <header>
          <small>ALTER / Workspace</small>
          <h1>{view}</h1>
        </header>
        {error && (
          <p role="alert" className="alert">
            {error}
          </p>
        )}
        {notice && <p role="status">{notice}</p>}
        {view === "Overview" && (
          <>
            <section className="stats">
              {[
                [
                  "Active responsibilities",
                  contracts.filter((c) => c.status === "ACTIVE").length,
                ],
                ["Recent runs", runs.length],
                [
                  "Open decisions",
                  decisions.filter((d) => d.state === "OPEN").length,
                ],
              ].map(([k, n]) => (
                <div key={k}>
                  <small>{k}</small>
                  <strong>{n}</strong>
                </div>
              ))}
            </section>
            <div className="heading">
              <h2>Recent runs</h2>
              <button
                className="primary"
                onClick={() => {
                  go("Setup");
                  setDraft("");
                  setEditId("");
                }}
              >
                New responsibility
              </button>
            </div>
            {recent()}
          </>
        )}
        {view === "Setup" && (
          <>
            <section className="panel form">
              <label>
                Workflow
                <select
                  value={mode}
                  onChange={(e) => {
                    const m = e.target.value as Mode;
                    setMode(m);
                    setObjective(objectives[m]);
                    setDraft("");
                  }}
                >
                  {Object.entries(names).map(([id, n]) => (
                    <option key={id} value={id}>
                      {n}
                    </option>
                  ))}
                </select>
              </label>
              <label>
                Objective
                <input
                  value={objective}
                  onChange={(e) => setObjective(e.target.value)}
                />
              </label>
              {mode === "research_radar" && (
                <label>
                  Materiality keyword
                  <input
                    value={keyword}
                    onChange={(e) => setKeyword(e.target.value)}
                  />
                </label>
              )}
              {mode === "repository_steward" && (
                <label>
                  Public repository (owner/name)
                  <input
                    value={repo}
                    onChange={(e) => setRepo(e.target.value)}
                  />
                </label>
              )}
              {mode === "decision_mission" && (
                <>
                  <label>
                    Workload
                    <input
                      value={workload}
                      onChange={(e) => setWorkload(e.target.value)}
                    />
                  </label>
                  <label>
                    Options (comma-separated)
                    <input
                      value={options}
                      onChange={(e) => setOptions(e.target.value)}
                    />
                  </label>
                  <label>
                    Criteria (comma-separated)
                    <input
                      value={criteria}
                      onChange={(e) => setCriteria(e.target.value)}
                    />
                  </label>
                </>
              )}
              <div className="pair">
                <label>
                  Sources
                  <select
                    value={source}
                    onChange={(e) => setSource(e.target.value)}
                  >
                    <option value="fixture">Synthetic fixture</option>
                    <option value="public">
                      Approved public sources · 24h grant
                    </option>
                  </select>
                </label>
                <label>
                  Inference
                  <select
                    value={provider}
                    onChange={(e) => {
                      setProvider(e.target.value);
                      setModel(
                        e.target.value === "ollama" ? "mistral:latest" : "",
                      );
                    }}
                  >
                    <option value="mock">Deterministic mock</option>
                    <option value="ollama">Local Ollama</option>
                    <option value="gemini">Gemini free tier</option>
                  </select>
                </label>
              </div>
              {provider !== "mock" && (
                <label>
                  Configured model ID
                  <input
                    value={model}
                    onChange={(e) => setModel(e.target.value)}
                  />
                </label>
              )}
              {mode !== "decision_mission" && (
                <label>
                  Interval in seconds
                  <input
                    type="number"
                    min="60"
                    value={interval}
                    onChange={(e) => setIntervalSeconds(Number(e.target.value))}
                  />
                </label>
              )}
              <button className="primary" disabled={busy} onClick={compile}>
                Compile draft
              </button>
            </section>
            {draft && (
              <section className="panel">
                <label>
                  Review editable contract and source scope
                  <textarea
                    value={draft}
                    onChange={(e) => setDraft(e.target.value)}
                  />
                </label>
                <button
                  disabled={busy}
                  onClick={action(async () => {
                    const c = await api<{ id: string }>(
                      "/contracts",
                      "POST",
                      JSON.parse(draft),
                    );
                    go("Responsibilities");
                    setDraft("");
                    notify("Draft saved. Review its scope before activation.");
                    setEditId(c.id);
                  })}
                >
                  Save draft
                </button>
              </section>
            )}
          </>
        )}
        {view === "Responsibilities" && (
          <>
            <div className="list">
              {contracts.map((c) => (
                <div className="card" key={c.id}>
                  <div>
                    <small>
                      {names[c.mode]} · {c.source_mode}
                    </small>
                    <h3>{c.objective}</h3>
                    <Tag value={c.status} />
                  </div>
                  <div className="actions">
                    <button disabled={busy} onClick={action(() => review(c))}>
                      Review
                    </button>
                    {c.status === "ACTIVE" && (
                      <>
                        <button
                          disabled={busy}
                          onClick={action(async () => {
                            const r = await api<{ id: string }>(
                              "/contracts/" + c.id + "/run",
                              "POST",
                              { request_key: crypto.randomUUID() },
                            );
                            openRun(r.id);
                          })}
                        >
                          Run now
                        </button>
                        <button
                          disabled={busy}
                          onClick={action(async () => {
                            await api("/contracts/" + c.id + "/pause", "POST");
                          })}
                        >
                          Pause
                        </button>
                      </>
                    )}
                  </div>
                </div>
              ))}
            </div>
            {!contracts.length && (
              <p className="empty">
                Create your first responsibility in Setup.
              </p>
            )}
            {version && editId && (
              <section className="panel">
                <h2>Version {version.version}</h2>
                <code>{version.hash}</code>
                <label>
                  Contract and source scope
                  <textarea
                    value={draft}
                    onChange={(e) => setDraft(e.target.value)}
                  />
                </label>
                <div className="actions">
                  <button
                    disabled={busy}
                    onClick={action(async () => {
                      await api(
                        "/contracts/" + editId + "/versions",
                        "POST",
                        JSON.parse(draft),
                      );
                      setVersion(null);
                      notify("Revised draft saved. Review the new version.");
                    })}
                  >
                    Save revision
                  </button>
                  <button
                    className="primary"
                    disabled={
                      busy || draft !== JSON.stringify(version.case, null, 2)
                    }
                    onClick={action(async () => {
                      await api("/contracts/" + editId + "/activate", "POST", {
                        version: version.version,
                        allow_public_sources:
                          version.case.source_mode !== "fixture",
                        allow_model: version.case.contract.hosted_model,
                      });
                      notify(
                        "Approved scope and activated version " +
                          version.version,
                      );
                      setVersion(null);
                    })}
                  >
                    Approve scope and activate
                  </button>
                  <button
                    className="danger"
                    onClick={action(async () => {
                      if (
                        window.confirm(
                          "Permanently delete this responsibility, its runs, and its deliverables?",
                        )
                      ) {
                        await api(
                          "/contracts/" + editId + "?confirm=" + editId,
                          "DELETE",
                        );
                        setVersion(null);
                        selectRun("");
                        showDetail(null);
                      }
                    })}
                  >
                    Delete responsibility
                  </button>
                </div>
              </section>
            )}
          </>
        )}
        {view === "Run detail" &&
          (!detail ? (
            recent()
          ) : (
            <>
              <section className="panel">
                <div className="heading">
                  <h2>Run {detail.id.slice(0, 8)}</h2>
                  <Tag value={detail.state} />
                </div>
                <p>
                  Version {detail.version} · {detail.slot}
                </p>
                {detail.state === "OPEN" && (
                  <button
                    onClick={action(async () => {
                      await api("/runs/" + detail.id + "/cancel", "POST");
                    })}
                  >
                    Cancel run
                  </button>
                )}
                {detail.report && (
                  <>
                    <small>
                      {detail.report.mode} · {detail.report.provider}
                    </small>
                    <h3>Findings</h3>
                    {detail.report.findings.map((f) => (
                      <p key={f.evidence_id}>
                        {f.text} <code>{f.evidence_id}</code>
                      </p>
                    ))}
                    {!detail.report.findings.length && (
                      <p>No verified material findings.</p>
                    )}
                    {detail.report.matrix && (
                      <table>
                        <thead>
                          <tr>
                            <th>Criterion</th>
                            <th>Option</th>
                            <th>Assessment</th>
                          </tr>
                        </thead>
                        <tbody>
                          {detail.report.matrix.map((c) => (
                            <tr key={c.option + c.criterion}>
                              <td>{c.criterion}</td>
                              <td>{c.option}</td>
                              <td>{c.assessment}</td>
                            </tr>
                          ))}
                        </tbody>
                      </table>
                    )}
                    {detail.report.recommendation && (
                      <p>{detail.report.recommendation}</p>
                    )}
                    <h3>Evidence</h3>
                    {detail.report.reading_notes?.map(n=><details key={n.source}><summary>{n.reading_priority}. {n.title}</summary>
                      <p>{n.authors.join(", ")} · {n.date} · {n.type}</p>
                      <p><strong>Abstract context</strong> {n.problem_context}</p><p><strong>Authors’ contribution</strong> {n.reported_contribution}</p>
                      <p>{n.why_read} · {n.relevance.join(", ")} · {n.concepts.join(", ")}</p>
                      <p><strong>Study</strong> {n.prerequisites} {n.activity}</p><p>{n.limitations}</p>
                      <a href={n.source} rel="noreferrer" target="_blank">Read original preprint</a></details>)}
                    {detail.report.evidence.map((e) => (
                      <details key={e.id}>
                        <summary>{e.id}</summary>
                        <p>{e.excerpt}</p>
                        {e.uri.startsWith("https://") ? (
                          <a href={e.uri} rel="noreferrer" target="_blank">
                            Open source
                          </a>
                        ) : (
                          <code>{e.uri}</code>
                        )}
                        <small>SHA-256 · {e.content_hash}</small>
                      </details>
                    ))}
                    <h3>Limitations and gaps</h3>
                    {[
                      ...detail.report.issues,
                      ...detail.report.limitations,
                    ].map((s) => (
                      <p key={s}>{s}</p>
                    ))}
                    <div className="actions">
                      {["compact", "standard"].map((style) => (
                        <button
                          key={style}
                          onClick={action(async () => {
                            await api(
                              "/artifacts/" + detail.id + "/feedback",
                              "POST",
                              { detail: style },
                            );
                            go("Decisions");
                          })}
                        >
                          Propose {style} citations
                        </button>
                      ))}
                      <a
                        href={"/api/v1/runs/" + detail.id + "/artifacts"}
                        download="artifacts.json"
                      >
                        Download deliverable
                      </a>
                    </div>
                  </>
                )}
              </section>
              <section className="panel">
                <h2>Execution trace</h2>
                {detail.tasks.map((t) => (
                  <p key={t.node}>
                    <code>{t.node}</code> · {t.state} · requires{" "}
                    {JSON.parse(t.spec).depends_on.join(", ") ||
                      "no predecessor"}
                  </p>
                ))}
                <h3>Attempts</h3>
                {detail.attempts.map((a) => (
                  <p key={a.node + a.attempt}>
                    {a.node} · attempt {a.attempt} · {a.state}
                  </p>
                ))}
              </section>
              <section className="panel">
                <h2>Record active time</h2>
                <div className="pair">
                  <label>
                    Activity
                    <select
                      value={attentionKind}
                      onChange={(e) => setAttentionKind(e.target.value)}
                    >
                      {[
                        "setup",
                        "instruction",
                        "approval",
                        "review",
                        "correction",
                        "repair",
                        "administration",
                        "manual_baseline",
                      ].map((k) => (
                        <option key={k}>{k}</option>
                      ))}
                    </select>
                  </label>
                  <label>
                    Measured seconds
                    <input
                      type="number"
                      min="0"
                      max="86400"
                      value={activeSeconds}
                      onChange={(e) => setActiveSeconds(e.target.value)}
                    />
                  </label>
                </div>
                <button
                  disabled={busy || activeSeconds === ""}
                  onClick={action(async () => {
                    await api("/runs/" + detail.id + "/attention", "POST", {
                      category: attentionKind,
                      seconds: Number(activeSeconds),
                    });
                    setActiveSeconds("");
                    notify("Active time recorded.");
                  })}
                >
                  Save observation
                </button>
              </section>
            </>
          ))}
        {view === "Decisions" && (
          <>
            <h2>Inbox</h2>
            {!decisions.length && (
              <p className="empty">No decisions recorded.</p>
            )}
            {decisions.map((d) => (
              <div className="card" key={d.id}>
                <div>
                  <Tag value={d.state} />
                  <h3>{d.reason}</h3>
                  <small>
                    {d.kind} · {d.occurrences} occurrence(s)
                  </small>
                </div>
                <div className="actions">
                  <button onClick={() => openRun(d.run_id)}>Inspect run</button>
                  {d.state === "OPEN" && (
                    <button
                      onClick={action(async () => {
                        await api("/decisions/" + d.id + "/resolve", "POST");
                      })}
                    >
                      Mark reviewed
                    </button>
                  )}
                </div>
              </div>
            ))}
            <h2>Preference changes</h2>
            {!feedback.length && (
              <p className="empty">
                Propose a citation format from a deliverable.
              </p>
            )}
            {feedback.map((f) => (
              <div className="card" key={f.id}>
                <span>
                  {f.previous} → {f.proposed} <Tag value={f.state} />
                </span>
                {f.state === "PENDING" && (
                  <div className="actions">
                    {[true, false].map((a) => (
                      <button
                        key={String(a)}
                        onClick={action(async () => {
                          await api("/feedback/" + f.id + "/resolve", "POST", {
                            accept: a,
                          });
                        })}
                      >
                        {a ? "Approve change" : "Reject"}
                      </button>
                    ))}
                  </div>
                )}
              </div>
            ))}
          </>
        )}
        {view === "Settings & usage" && (
          <section className="panel">
            <h2>Zero-spend deployment</h2>
            <p>
              Per run, daily, and monthly monetary limits are $0.00. Paid
              fallback is disabled.
            </p>
            <p>Configured provider · {usage?.provider}</p>
            <h3>Model attempts</h3>
            {usage?.model_attempts.length ? (
              usage.model_attempts.map((a, i) => (
                <p key={i}>
                  {a.provider} / {a.model} · input {a.input_tokens ?? "unknown"}{" "}
                  · output {a.output_tokens ?? "unknown"}
                </p>
              ))
            ) : (
              <p>No model attempts recorded.</p>
            )}
            <h3>Reported active time</h3>
            {usage?.reported_attention.length ? (
              usage.reported_attention.map((sample) => (
                <p key={sample.category}>
                  {sample.category.replaceAll("_", " ")} ·{" "}
                  {sample.measured_seconds} seconds from {sample.observations}{" "}
                  observation(s)
                </p>
              ))
            ) : (
              <p>No active time recorded.</p>
            )}
            <a href="/api/v1/export" download="alter-workspace.json">
              Export local workspace
            </a>
          </section>
        )}
      </main>
    </div>
  );
}
createRoot(document.getElementById("root")!).render(<App />);
