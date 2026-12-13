const statusLine = document.querySelector("#status");
const incidentRoot = document.querySelector("#incidents");
let cachedIncidents = [];

function element(tag, className, text) {
  const node = document.createElement(tag);
  if (className) node.className = className;
  if (text !== undefined) node.textContent = text;
  return node;
}

function setStatus(message, error = false) {
  statusLine.textContent = message;
  statusLine.classList.toggle("error", error);
}

async function getJson(path, options) {
  const response = await fetch(path, options);
  if (!response.ok) {
    let detail = `Request failed (${response.status})`;
    try { detail = (await response.json()).error || detail; } catch {}
    throw new Error(detail);
  }
  return response.json();
}

function addList(parent, values, emptyMessage) {
  if (!values.length) {
    parent.append(element("li", "muted", emptyMessage));
    return;
  }
  for (const value of values) parent.append(element("li", "", value));
}

function renderIncident(item) {
  const card = element("article", `incident ${item.severity}`);
  const head = element("div", "incident-head");
  const titleGroup = element("div", "incident-title");
  titleGroup.append(element("h3", "", `${item.category.replaceAll("_", " ")} · ${item.system}`));
  titleGroup.append(element("span", `pill ${item.severity}`, item.severity.toUpperCase()));
  const id = element("span", "pill", item.id.slice(0, 8).toUpperCase());
  head.append(titleGroup, id);
  card.append(head);
  card.append(element("div", "incident-meta", `${item.event_count} correlated observation${item.event_count === 1 ? "" : "s"} · opened ${new Date(item.created_at).toLocaleString()}`));
  card.append(element("p", "impact", item.impact));

  const grid = element("div", "detail-grid");
  const evidence = element("section", "detail-box");
  evidence.append(element("h4", "", "OBSERVED EVIDENCE"));
  const evidenceList = element("ul");
  addList(evidenceList, item.evidence, "No evidence attached.");
  evidence.append(evidenceList);

  const hypotheses = element("section", "detail-box hypothesis");
  hypotheses.append(element("h4", "", "UNCONFIRMED HYPOTHESIS"));
  const hypothesisList = element("ul");
  addList(hypothesisList, item.hypotheses, "No hypothesis generated.");
  hypotheses.append(hypothesisList);
  grid.append(evidence, hypotheses);

  const recommendations = element("section", "detail-box");
  recommendations.append(element("h4", "", "OPERATOR CHECKS · READ ONLY"));
  const recommendationList = element("ul");
  addList(recommendationList, item.recommendations, "No recommendations available.");
  recommendations.append(recommendationList);
  grid.append(recommendations);
  card.append(grid);
  return card;
}

function renderIncidents() {
  const query = document.querySelector("#search").value.trim().toLowerCase();
  const filtered = cachedIncidents.filter(item => JSON.stringify(item).toLowerCase().includes(query));
  incidentRoot.replaceChildren();
  document.querySelector("#incident-count").textContent = filtered.length;
  if (!filtered.length) {
    incidentRoot.append(element("div", "empty", query ? "No incidents match that filter." : "No incidents yet. Analyze the synthetic sample to begin."));
    return;
  }
  for (const item of filtered) incidentRoot.append(renderIncident(item));
}

async function refresh() {
  const [incidents, audit] = await Promise.all([getJson("/api/incidents"), getJson("/api/audit")]);
  cachedIncidents = incidents;
  document.querySelector("#metric-open").textContent = incidents.filter(item => item.status === "open").length;
  document.querySelector("#metric-severe").textContent = incidents.filter(item => ["high", "critical"].includes(item.severity)).length;
  document.querySelector("#metric-events").textContent = incidents.reduce((total, item) => total + item.event_count, 0);
  document.querySelector("#metric-correlated").textContent = incidents.filter(item => item.event_count > 1).length;
  renderIncidents();
  renderAudit(audit);
  setStatus(`Loaded ${incidents.length} incidents and ${audit.length} audit records. No corrective actions are executed.`);
}

function renderAudit(rows) {
  const root = document.querySelector("#audit-list");
  root.replaceChildren();
  if (!rows.length) {
    root.append(element("div", "empty", "No audit events yet."));
    return;
  }
  for (const item of rows) {
    const row = element("div", "audit-row");
    row.append(element("span", "", new Date(item.time).toLocaleString()));
    row.append(element("strong", "", item.action));
    row.append(element("span", "", item.detail));
    root.append(row);
  }
}

document.querySelector("#analyze-button").addEventListener("click", async event => {
  const button = event.currentTarget;
  button.disabled = true;
  setStatus("Analyzing synthetic events…");
  try {
    const results = await getJson("/api/demo", { method: "POST" });
    await refresh();
    setStatus(`Processed ${results.length} synthetic events. Repeated symptoms were grouped for review.`);
  } catch (error) { setStatus(error.message, true); }
  finally { button.disabled = false; }
});

document.querySelector("#refresh-button").addEventListener("click", async () => {
  setStatus("Refreshing records…");
  try { await refresh(); } catch (error) { setStatus(error.message, true); }
});

document.querySelector("#search").addEventListener("input", renderIncidents);
document.querySelector("#audit-button").addEventListener("click", event => {
  const panel = document.querySelector("#audit-panel");
  panel.hidden = !panel.hidden;
  event.currentTarget.setAttribute("aria-expanded", String(!panel.hidden));
  event.currentTarget.textContent = panel.hidden ? "Show audit log" : "Hide audit log";
});

refresh().catch(error => setStatus(error.message, true));
