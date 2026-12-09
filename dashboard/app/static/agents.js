"use strict";
// Agents: the manager's weekly brief (decide each recommendation), the QA & compliance report, approved actions,
// and the context the manager works from. Agents only report and draft; nothing here publishes or switches anything on.
const AG = { d: null, sev: "open", briefN: null, poll: null, sel: new Set(), fsel: new Set(), tab: "brief" };
const CAN_FIX = ["draft", "alt", "republish"];
const SEV = { high: ["high", "High"], medium: ["medium", "Medium"], low: ["low", "Low"], info: ["skip", "Info"] };
const RATE = { good: ["live", "Good"], watch: ["todo", "Watch"], act: ["high", "Act"] };
const OWNER = { qa: "QA agent", email: "Email agent", product: "Product agent", design: "Design agent", data: "Data agent", layton: "Layton", luke: "Luke", dashboard: "Dashboard" };
const when = (s) => (s || "").slice(0, 16).replace("T", " ");

async function renderAgents() {
  AG.tab = state.section === "design" ? "design" : state.section === "qa" || state.section === "fixes" ? "qa" : state.section === null && location.hash === "#agents" ? "brief" : AG.tab;
  $("#main").innerHTML = `<p class="muted">Loading…</p>`;
  AG.d = await api("/api/agents");
  if (AG.briefN && AG.d.brief && AG.d.brief.n !== AG.briefN) { try { AG.d.brief = await api(`/api/agents/brief/${AG.briefN}`); } catch (e) { AG.briefN = null; } }
  drawAgents();
  agWatch();
  if (state.section) { const el = document.getElementById(`ag-${state.section}`); if (el) el.scrollIntoView({ block: "start" }); state.section = null; }
}
// While a run is going, check a small status call quietly; the page only changes when a run finishes, keeps your place,
// and never redraws while you're typing a note (it shows a "new results" link instead).
function agWatch() {
  clearTimeout(AG.poll);
  if (!(AG.d.running.qa || AG.d.running.manager || AG.d.running.fix || AG.d.running.design)) return;
  AG.poll = setTimeout(async () => {
    if (state.page !== "agents") return;
    let st; try { st = await api("/api/agents/status"); } catch (e) { agWatch(); return; }
    const done = (AG.d.running.qa && !st.running.qa) || (AG.d.running.manager && !st.running.manager) || (AG.d.running.fix && !st.running.fix) || (AG.d.running.design && !st.running.design);
    if (!done) { agWatch(); return; }
    const typing = document.activeElement && document.activeElement.closest && document.activeElement.closest(".ag-dec, #ag-ctx");
    if (typing) { const h = $("#main h1"); if (h && !$("#ag-fresh")) h.insertAdjacentHTML("beforeend", ` <button type="button" class="btn-line" id="ag-fresh">New results: show them</button>`); return; }
    const y = window.scrollY; await renderAgents(); window.scrollTo(0, y);
  }, 10000);
}
// Advice (Layton, 9 Dec 2026): one ranked "Start here" list with one action each, compliance by flow, the rest folded away.
const COVERED = ["template_missing", "not_pushed", "differs", "consent_build", "consent"];  // flow states: on To do instead
AG.more = false; AG.open = AG.open || new Set();
function agCandidates(d) {
  const out = [], q = d.qa || { findings: [] };
  const decided = new Set(d.decisions.map((x) => x.rec));
  if (d.brief) d.brief.brief.recommendations.filter((r) => !decided.has(r.id)).forEach((r) =>
    out.push({ kind: "rec", score: { high: 100, medium: 70 }[r.impact] || 40, r }));
  const groups = {};
  q.findings.filter((f) => ["high", "medium"].includes(f.severity) && !COVERED.includes(f.check) && !String(f.check).startsWith("engine_flag"))
    .forEach((f) => { const g = groups[f.detail] || (groups[f.detail] = { kind: "qa", fs: [], score: 0 });
      g.fs.push(f); g.score = Math.max(g.score, f.severity === "high" ? (f.area === "compliance" ? 95 : 90) : (f.action && CAN_FIX.includes(f.action.type) ? 45 : 35)); });
  Object.values(groups).forEach((g) => { g.score += Math.min(g.fs.length, 5); out.push(g); });
  (d.design || []).filter((p) => p.status === "proposed" && p.changes.length).forEach((p) => out.push({ kind: "design", score: 50, p }));
  return out.sort((a, b) => b.score - a.score);
}
function agItem(c, n) {
  const imp = c.score >= 90 ? ["high", "High impact"] : c.score >= 60 ? ["todo", "Medium impact"] : ["skip", "Worth a look"];
  const head = (title, src) => `<div class="ag-rec-h"><b>${n}. ${title}</b> <span class="stat ${imp[0]}">${imp[1]}</span> <span class="muted small">${src}</span></div>`;
  if (c.kind === "rec") {
    const x = c.r;
    return `<div class="ag-rec">${head(esc(x.title), "from the manager's brief")}<p>${esc(x.why)}</p><p class="small"><b>Your decision:</b> ${esc(x.decision)}</p>
      <div class="ag-dec" data-rec="${esc(x.id)}"><input placeholder="Note for the agents (optional)" maxlength="500"><button type="button" class="btn" data-agdec="approve">Approve</button><button type="button" class="btn-line" data-agdec="later">Later</button><button type="button" class="btn-line" data-agdec="reject">Reject</button></div></div>`;
  }
  if (c.kind === "qa") {
    const f = c.fs[0], ids = c.fs.map((x) => x.id).join(","), fixable = c.fs.every((x) => x.action && CAN_FIX.includes(x.action.type));
    const where = c.fs.map((x) => `<a href="${esc(x.where)}">${esc(x.item)}</a>`).join(", ");
    const short = f.detail.split(/(?<=[.:;])\s/)[0].slice(0, 140) + (f.detail.length > 140 && f.detail.split(/(?<=[.:;])\s/)[0].length > 140 ? "…" : "");
    return `<div class="ag-rec">${head(esc(short), `QA · ${c.fs.length} email${c.fs.length > 1 ? "s" : ""}`)}
      ${short !== f.detail ? `<p class="small">${esc(f.detail)}</p>` : ""}<p class="small">In: ${where}</p>${f.fix ? `<p class="small"><b>Suggested fix:</b> ${esc(f.fix)}</p>` : ""}
      <div class="ag-bulk">${fixable ? `<button type="button" class="btn" data-agfix1="${esc(ids)}" ${d_running_fix() ? "disabled" : ""}>Agent drafts the fix</button>` : `<a class="btn" href="${esc(f.where)}">Open it</a>`}
        <button type="button" class="btn-line" data-agdis1="${esc(ids)}">Not an issue</button></div></div>`;
  }
  const p = c.p, sel = AG.dsel[p.id] || (AG.dsel[p.id] = new Set(p.changes.filter((x) => !x.problem).map((x) => x.i)));
  return `<div class="ag-rec">${head(`Layout: <a href="#edit/${esc(p.key)}">${esc(p.name)}</a>`, "design agent")}<p>${esc(p.verdict)}</p>
    <ul class="small">${p.changes.map((x) => `<li>${esc(x.label)}</li>`).join("")}</ul>
    <div class="ag-bulk"><button type="button" class="btn-line" data-dsprev="${esc(p.id)}">Preview before / after</button>
      <button type="button" class="btn" data-dsgo="${esc(p.id)}" ${sel.size ? "" : "disabled"}>Build it as a draft</button>
      <button type="button" class="btn-line" data-dsno="${esc(p.id)}">Dismiss</button></div></div>`;
}
const d_running_fix = () => AG.d && AG.d.running && AG.d.running.fix;
function agStart(d) {
  const all = agCandidates(d), top = all.slice(0, 5), more = all.slice(5, 15);
  return `<section class="panel" id="ag-start"><h2>Start here</h2>
    <p class="muted small">The highest-impact suggestions first, from the manager, the QA checks and the design agent. Wording fixes become drafts for you to check and publish.</p>
    ${d.running.fix ? `<p class="flag medium">Drafting the fixes you approved… they'll appear on To do.</p>` : ""}
    ${top.length ? top.map((c, i) => agItem(c, i + 1)).join("") : `<p class="muted">Nothing to suggest right now.</p>`}
    ${more.length ? (AG.more ? more.map((c, i) => agItem(c, i + 6)).join("") + `<button type="button" class="link-btn" data-agmore="0">Show fewer</button>`
      : `<button type="button" class="link-btn" data-agmore="1">Show the next ${more.length}</button>`) : ""}
    ${all.length > 15 ? `<p class="muted small">${all.length - 15} smaller notes are in “Every QA finding” below.</p>` : ""}</section>`;
}
function agCompliance(d) {
  const q = d.qa; if (!q) return "";
  const by = {};
  q.findings.filter((f) => f.area === "compliance" && f.severity !== "info" && !COVERED.includes(f.check)).forEach((f) => { const k = String(f.item).split("_")[0].toUpperCase(); (by[k] = by[k] || []).push(f); });
  const flows = [...new Set(q.findings.map((f) => String(f.item).split("_")[0].toUpperCase()).concat(Object.keys(by)))].filter((k) => /^F\d+$/.test(k)).sort((a, b) => +a.slice(1) - +b.slice(1));
  return `<section class="panel"><h2>Compliance by flow</h2><p class="muted small">Unsubscribe links, the company address, claims and deadlines (DMCC), sender names. Checked daily at 06:30 and after every publish; last run ${esc(when(q.at))}.</p>
    <div class="ag-status">${flows.map((k) => `<div><span class="stat ${by[k] ? "high" : "live"}">${by[k] ? `${by[k].length} to fix` : "All clear"}</span> <b>${k}</b>${by[k] ? `<p class="small">${by[k].slice(0, 3).map((f) => esc(f.detail)).join(" · ")}</p>` : ""}</div>`).join("")}</div></section>`;
}
function agFold(id, title, inner) {
  return inner ? `<details class="panel ag-fold" id="ag-${id}" ${AG.open.has(id) ? "open" : ""}><summary><b>${title}</b></summary>${inner}</details>` : "";
}
function drawAgents() {
  const d = AG.d, q = d.qa;
  if (state.section) AG.open.add(state.section === "fixes" ? "history" : state.section);
  $("#main").innerHTML = `<p class="eyebrow">Advice</p><h1>Advice</h1>
    <p class="muted" style="max-width:90ch">What the agents suggest to improve the emails, most important first. They check, analyse and draft; you decide. Nothing here publishes an email or switches a flow on. Things to publish or approve are on <a href="#todo">To do</a>.</p>
    <p class="small muted">Checks: ${q ? esc(when(q.at)) : "not run yet"} · Brief: ${d.brief ? esc(when(d.brief.at).slice(0, 10)) : "none yet"}
      <button type="button" class="link-btn small" data-agrun="qa" ${d.running.qa ? "disabled" : ""}>${d.running.qa ? "Checking…" : "Run checks now"}</button>
      <button type="button" class="link-btn small" data-agrun="manager" ${d.running.manager || !d.ai ? "disabled" : ""}>${d.running.manager ? "Writing…" : "Write a brief now"}</button></p>
    ${agStart(d)}${agCompliance(d)}
    ${agFold("brief", "This week's brief in full", agBrief(d) + agActions(d))}
    ${agFold("qa", `Every QA finding (${q ? q.findings.length : 0})`, agQa(d))}
    ${agFold("design", `Design suggestions in full (${(d.design || []).filter((p) => p.status === "proposed").length})`, agDesign(d))}
    ${agFold("history", "Fix history", agFixes(d))}
    ${agFold("team", "The agents and what they know", agTeam(d) + agContext(d))}`;
}
document.addEventListener("toggle", (e) => {
  if (state.page !== "agents" || !e.target.classList || !e.target.classList.contains("ag-fold")) return;
  const id = e.target.id.slice(3); if (e.target.open) AG.open.add(id); else AG.open.delete(id);
}, true);
document.addEventListener("click", async (e) => {
  if (state.page !== "agents") return;
  const t = e.target, y = window.scrollY;
  const mo = t.closest("[data-agmore]"); if (mo) { AG.more = mo.dataset.agmore === "1"; drawAgents(); window.scrollTo(0, y); return; }
  const fx = t.closest("[data-agfix1]");
  if (fx) {
    const ids = fx.dataset.agfix1.split(",");
    if (!confirm(`Let the agent draft the fix${ids.length > 1 ? ` in ${ids.length} emails` : ""}?\n\nIt's saved as a draft for you to check and publish (it'll show on To do).`)) return;
    fx.disabled = true;
    try { await api("/api/agents/fix", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ ids }) }); AG.d.running.fix = true; drawAgents(); window.scrollTo(0, y); agWatch(); }
    catch (err) { alertInline(fx, err.message); fx.disabled = false; }
    return;
  }
  const di = t.closest("[data-agdis1]");
  if (di) {
    const reason = prompt("Why isn't this an issue? (The agents and the manager see this, so it isn't raised again.)");
    if (!reason || !reason.trim()) return;
    try { await api("/api/agents/dismiss", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ ids: di.dataset.agdis1.split(","), reason }) }); await renderAgents(); window.scrollTo(0, y); }
    catch (err) { alertInline(di, err.message); }
  }
});
function agBrief(d) {
  const r = d.brief;
  const head = `<div class="ag-head"><h2>Manager's brief</h2><span class="muted small">${d.schedule.manager} · ${esc(d.manager_model)}${d.slack ? " · also posted to Slack" : ""}</span>
    ${d.briefs.length > 1 ? `<select id="ag-briefs">${d.briefs.map((b) => `<option value="${b.n}" ${r && r.n === b.n ? "selected" : ""}>Brief ${b.n} · ${esc(when(b.at).slice(0, 10))}</option>`).join("")}</select>` : ""}
    <button type="button" class="btn-line" data-agrun="manager" ${d.running.manager || !d.ai ? "disabled" : ""}>${d.running.manager ? "Writing…" : "Write a brief now"}</button></div>`;
  if (!d.ai) return `<section class="panel">${head}<p class="flag medium">The manager needs ANTHROPIC_API_KEY in Railway.</p></section>`;
  if (!r) return `<section class="panel">${head}<p class="muted">No brief yet. The first is written on Monday at 07:00, or press “Write a brief now” (takes a minute or two).</p></section>`;
  const b = r.brief, dec = Object.fromEntries(d.decisions.map((x) => [x.rec, x]));
  const rec = (x, i) => {
    const dd = dec[x.id];
    return `<div class="ag-rec"><div class="ag-rec-h"><b>${i + 1}. ${esc(x.title)}</b> <span class="stat ${x.impact === "high" ? "high" : x.impact === "medium" ? "todo" : "skip"}">${esc(x.impact)} impact</span> <span class="muted small">${esc(x.effort)} effort · ${esc(OWNER[x.owner] || x.owner)}</span></div>
      <p>${esc(x.why)}</p><p class="small muted"><b>Evidence:</b> ${esc(x.evidence)}</p><p class="small"><b>Your decision:</b> ${esc(x.decision)}</p>
      ${x.links && x.links.length ? `<p class="ag-links small">Review it: ${x.links.map((l) => `<a href="${esc(l.page.startsWith("#") ? "/" + l.page : l.page)}" target="_blank" rel="noopener">${esc(l.label)} ↗</a>`).join(" · ")}</p>` : ""}
      ${dd ? `<p class="small"><span class="stat ${dd.decision === "approve" ? "live" : dd.decision === "reject" ? "high" : "todo"}">${{ approve: "Approved", reject: "Rejected", later: "Later" }[dd.decision]}</span> by ${esc(dd.by)} ${esc(when(dd.at))}${dd.note ? ` · “${esc(dd.note)}”` : ""} <button type="button" class="link-btn small" data-agchange="${esc(x.id)}">Change</button></p>`
      : `<div class="ag-dec" data-rec="${esc(x.id)}"><input placeholder="Note for the agents (optional)" maxlength="500"><button type="button" class="btn" data-agdec="approve">Approve</button><button type="button" class="btn-line" data-agdec="later">Later</button><button type="button" class="btn-line" data-agdec="reject">Reject</button></div>`}</div>`;
  };
  const errNote = d.manager_error ? `<div class="flag high">The ${esc(d.manager_error.reason)} brief on ${esc(when(d.manager_error.at))} failed (${esc(d.manager_error.why)}). Showing the last good one; press “Write a brief now” to try again.</div>` : "";
  return `<section class="panel">${head}${errNote}<p class="muted small">Written ${esc(when(r.at))} (${esc(r.reason)}) from the QA run of ${esc(when(r.qa_at))}.</p>
    <p class="ag-headline">${esc(b.headline)}</p>
    <div class="ag-status">${b.status.map((s) => `<div><span class="stat ${RATE[s.rating][0]}">${RATE[s.rating][1]}</span> <b>${esc(s.area)}</b><p class="small">${esc(s.summary)}</p></div>`).join("")}</div>
    ${b.recommendations.length ? `<h3>Recommendations</h3>${b.recommendations.map(rec).join("")}` : `<p class="muted">No recommendations this week.</p>`}
    ${b.questions.length ? `<h3>Questions for you</h3><ul>${b.questions.map((q) => `<li>${esc(q)}</li>`).join("")}</ul>` : ""}
    ${b.fyi.length ? `<h3>For your information</h3><ul class="small">${b.fyi.map((q) => `<li>${esc(q)}</li>`).join("")}</ul>` : ""}
    ${b.agent_feedback.length ? `<details><summary class="small">Feedback to the agents (${b.agent_feedback.length})</summary><ul class="small">${b.agent_feedback.map((q) => `<li>${esc(q)}</li>`).join("")}</ul></details>` : ""}</section>`;
}
function agQa(d) {
  const q = d.qa;
  const head = `<div class="ag-head"><h2>QA &amp; compliance</h2><span class="muted small">${d.schedule.qa}</span>
    <button type="button" class="btn-line" data-agrun="qa" ${d.running.qa ? "disabled" : ""}>${d.running.qa ? "Checking… (a few minutes)" : "Run checks now"}</button></div>`;
  if (!q) return `<section class="panel">${head}<p class="muted">No run yet. The first runs at 06:30, or press “Run checks now”.</p></section>`;
  const list = q.findings.filter((f) => AG.sev === "open" ? f.severity !== "info" : AG.sev === "new" ? f.status === "new" && f.severity !== "info" : f.severity === AG.sev);
  const trend = d.qa_history.slice(-14);
  const max = Math.max(1, ...trend.map((t) => t.counts.high + t.counts.medium + t.counts.low));
  return `<section class="panel" id="ag-qa">${head}
    <p class="muted small">Last run ${esc(when(q.at))} (${esc(q.reason)}): ${q.emails} emails, ${q.links_checked} different link and image addresses loaded, ${q.ai_checked || 0} email${q.ai_checked === 1 ? "" : "s"} read by Claude this run${q.ai_pending ? ` (${q.ai_pending} still to read)` : ""}, ${q.seconds}s.${q.ai_note ? ` ${esc(q.ai_note)}` : ""}</p>
    ${q.checks_run ? `<details><summary class="small">What was checked</summary><ul class="small">${q.checks_run.map((c) => `<li>${esc(c)}</li>`).join("")}</ul></details>` : ""}
    <div class="ag-counts">${["high", "medium", "low", "info"].map((s) => `<button type="button" data-agsev="${s}" aria-pressed="${AG.sev === s}"><span class="stat ${SEV[s][0]}">${q.counts[s]}</span> ${SEV[s][1]}</button>`).join("")}
      <button type="button" data-agsev="open" aria-pressed="${AG.sev === "open"}">All open</button><button type="button" data-agsev="new" aria-pressed="${AG.sev === "new"}">New (${q.new})</button>
      <span class="muted small">${q.fixed ? `${q.fixed} fixed since the last run` : ""}</span>
      <span class="ag-spark" title="Open issues, last ${trend.length} runs">${trend.map((t) => `<i style="height:${Math.round(4 + 22 * (t.counts.high + t.counts.medium + t.counts.low) / max)}px" class="${t.counts.high ? "h" : ""}"></i>`).join("")}</span></div>
    ${list.length ? `<div class="ag-bulk">
        <button type="button" class="link-btn small" id="ag-selfix">Select all the agent can fix (${list.filter((f) => f.action && CAN_FIX.includes(f.action.type)).length})</button>
        <button type="button" class="link-btn small" id="ag-selnone">Clear</button>
        <span class="muted small">${AG.sel.size} selected</span>
        <button type="button" class="btn" id="ag-fixgo" ${[...AG.sel].some((id) => { const f = q.findings.find((x) => x.id === id); return f && f.action && CAN_FIX.includes(f.action.type); }) && !d.running.fix ? "" : "disabled"}>${d.running.fix ? "Fixing…" : "Approve: agent fixes the selected"}</button>
        <button type="button" class="btn-line" id="ag-dismiss" ${AG.sel.size ? "" : "disabled"}>Not an issue…</button></div>
      <div class="table-wrap"><table class="ag-t"><thead><tr><th></th><th></th><th>Where</th><th>What</th><th>Fix</th><th>Since</th></tr></thead><tbody>
      ${list.map((f) => `<tr><td><input type="checkbox" data-agsel="${esc(f.id)}" ${AG.sel.has(f.id) ? "checked" : ""} aria-label="Select"></td><td><span class="stat ${SEV[f.severity][0]}">${SEV[f.severity][1]}</span>${f.status === "new" && f.severity !== "info" ? ` <span class="m-badge">new</span>` : ""}</td>
        <td><a href="${esc(f.where)}">${esc(f.item)}</a><br><span class="muted small">${esc(f.area)}${f.flow_status ? ` · flow ${f.flow_status === "live" ? "<b>live</b>" : esc(f.flow_status)}` : ""}</span></td><td>${esc(f.detail)}${f.review ? `<div class="ag-rev ${f.review.verdict}">${f.review.verdict === "confirmed" ? "Verified as real" : f.review.verdict === "false_alarm" ? "False alarm" : "Note"} · ${esc(f.review.by)}${f.review.reason ? `: ${esc(f.review.reason)}` : ""}</div>` : ""}</td>
        <td class="small">${esc(f.fix || "")}${f.action ? `<br><span class="ag-who ${CAN_FIX.includes(f.action.type) ? "agent" : ""}">${esc(f.action.label)}</span>` : ""}</td><td class="small muted">${esc(f.since || "")}</td></tr>`).join("")}</tbody></table></div>`
      : `<p class="muted">Nothing here.</p>`}
    ${q.dismissed && q.dismissed.length ? `<details><summary class="small">Marked “not an issue” (${q.dismissed.length})</summary><ul class="small">${q.dismissed.map((f) => `<li>${esc(f.item)}: ${esc(f.detail)} — <i>${esc(f.dismissed.reason)}</i> (${esc(f.dismissed.by)}) <button type="button" class="link-btn small" data-agrestore="${esc(f.id)}">Restore</button></li>`).join("")}</ul></details>` : ""}
    ${q.resolved && q.resolved.length ? `<details><summary class="small">Fixed since the last run (${q.resolved.length})</summary><ul class="small">${q.resolved.map((f) => `<li>${esc(f.item)}: ${esc(f.detail)}</li>`).join("")}</ul></details>` : ""}</section>`;
}
function agActions(d) {
  if (!d.actions.length) return "";
  const open = d.actions.filter((a) => !["done", "dropped"].includes(a.status)), closed = d.actions.filter((a) => ["done", "dropped"].includes(a.status));
  const row = (a) => `<tr><td><b>${esc(a.title)}</b>${a.note ? `<br><span class="small muted">“${esc(a.note)}”</span>` : ""}</td><td>${esc(OWNER[a.owner] || a.owner)}</td><td class="small muted">${esc(a.approved_by)} ${esc(when(a.approved_at).slice(0, 10))}</td>
    <td><select data-agact="${esc(a.rec)}">${["to do", "doing", "done", "dropped"].map((s) => `<option ${a.status === s ? "selected" : ""}>${s}</option>`).join("")}</select></td></tr>`;
  return `<section class="panel"><h2>Approved actions <span class="muted">(${open.length} open)</span></h2>
    <div class="table-wrap"><table class="ag-t"><thead><tr><th>Action</th><th>Owner</th><th>Approved</th><th>Status</th></tr></thead><tbody>${open.map(row).join("")}</tbody></table></div>
    ${closed.length ? `<details><summary class="small">Done or dropped (${closed.length})</summary><table class="ag-t"><tbody>${closed.map(row).join("")}</tbody></table></details>` : ""}</section>`;
}
function agTeam(d) {
  const rows = [["Manager", "live", "Weekly brief, your decisions, feedback to the agents", d.ai ? "" : "ANTHROPIC_API_KEY"],
    ["QA & compliance", "live", "Every email and flow, daily and after each change", ""],
    ["Email marketing", "planned", "Flow performance and copy, once F3 has 2–3 weeks of sends", "F3 live"],
    ["Product", "planned", "Shopify sales, abandoned products, stock, prices", "A read-only Shopify key (orders, products)"],
    ["Design", "live", "Layout suggestions within the brand (suggestions mode); A/B tests once there's volume", ""],
    ["Data", "planned", "Tracking and data checks (part of QA until then)", "Opens and clicks on Evoflows"]];
  return `<section class="panel"><h2>The team</h2><div class="table-wrap"><table class="ag-t"><thead><tr><th>Agent</th><th>Status</th><th>Does</th><th>Waiting on</th></tr></thead><tbody>
    ${rows.map(([n, s, w, need]) => `<tr><td><b>${n}</b></td><td><span class="stat ${s === "live" ? "live" : "skip"}">${s}</span></td><td>${w}</td><td class="small muted">${esc(need)}</td></tr>`).join("")}</tbody></table></div></section>`;
}
function agContext(d) {
  return `<section class="panel"><details><summary><b>What the manager knows</b> <span class="muted small">standing context: keep it current so the brief is right</span></summary>
    <textarea id="ag-ctx" rows="10" maxlength="6000">${esc(d.context)}</textarea><button type="button" class="btn-line" id="ag-ctx-save">Save</button></details></section>`;
}
document.addEventListener("click", async (e) => {
  if (state.page !== "agents") return;
  const t = e.target;
  const run = t.closest("[data-agrun]");
  if (run) { run.disabled = true; try { await api(`/api/agents/run/${run.dataset.agrun}`, { method: "POST" }); AG.d.running[run.dataset.agrun] = true; run.textContent = run.dataset.agrun === "qa" ? "Checking… (a few minutes)" : "Writing… (waits for checks to finish)"; agWatch(); } catch (err) { alertInline(run, err.message); run.disabled = false; } return; }
  const sv = t.closest("[data-agsev]"); if (sv) { AG.sev = sv.dataset.agsev; drawAgents(); return; }
  const dc = t.closest("[data-agdec]");
  if (dc) {
    const box = dc.closest(".ag-dec"); dc.disabled = true;
    try { await api("/api/agents/decide", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ brief: AG.d.brief.n, rec: box.dataset.rec, decision: dc.dataset.agdec, note: box.querySelector("input").value }) }); renderAgents(); }
    catch (err) { alertInline(dc, err.message); dc.disabled = false; }
    return;
  }
  const ch = t.closest("[data-agchange]"); if (ch) { AG.d.decisions = AG.d.decisions.filter((x) => x.rec !== ch.dataset.agchange); drawAgents(); return; }
  if (t.id === "ag-fresh") { const y = window.scrollY; await renderAgents(); window.scrollTo(0, y); return; }
  if (t.id === "ag-ctx-save") { t.disabled = true; try { await api("/api/agents/context", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ text: $("#ag-ctx").value }) }); t.textContent = "Saved"; } catch (err) { alertInline(t, err.message); } t.disabled = false; }
});
document.addEventListener("change", async (e) => {
  if (state.page !== "agents") return;
  if (e.target.id === "ag-briefs") { AG.briefN = +e.target.value; AG.d.brief = await api(`/api/agents/brief/${AG.briefN}`); drawAgents(); return; }
  const a = e.target.dataset && e.target.dataset.agact;
  if (a) { try { AG.d.actions = (await api("/api/agents/action", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ rec: a, status: e.target.value }) })).actions; drawAgents(); } catch (err) { alertInline(e.target, err.message); } }
});

function agFixes(d) {
  const rows = d.fixes || [];
  if (!rows.length && !d.running.fix) return "";
  const ready = rows.filter((x) => x.status === "drafted");
  const st = { drafted: ["todo", "Draft ready"], published: ["live", "Published"], failed: ["high", "Failed"], nothing: ["skip", "No change"], discarded: ["skip", "Discarded"] };
  const row = (x) => `<tr><td>${x.status === "drafted" ? `<input type="checkbox" data-agfsel="${esc(x.id)}" ${AG.fsel.has(x.id) ? "checked" : ""} aria-label="Select">` : ""}</td>
    <td><a href="#edit/${esc(x.key)}">${esc(x.key)}</a>${x.version ? ` <span class="muted small">v${x.version}</span>` : ""}<br><span class="stat ${(st[x.status] || ["skip"])[0]}">${(st[x.status] || [0, x.status])[1]}</span></td>
    <td class="small">${x.what.map((w) => `<div>${esc(w)}</div>`).join("")}</td>
    <td class="small">${x.edits.length ? x.edits.map((e) => `<div><s>${esc(e.before)}</s> → <mark>${esc(e.text)}</mark></div>`).join("") : ""}<div class="muted">${esc(x.summary)}</div></td>
    <td>${x.status === "drafted" ? `<button type="button" class="link-btn small" data-agdiscard="${esc(x.id)}">Discard</button>` : `<span class="small muted">${esc(when(x.published_at || x.at))}</span>`}</td></tr>`;
  return `<section class="panel" id="ag-fixes"><div class="ag-head"><h2>Fixes from the agent</h2>${d.running.fix ? `<span class="muted">Working on the fixes you approved…</span>` : ""}</div>
    <p class="muted small">Each fix is saved as a draft of that email; open it to preview. Publishing sends the fixed emails to Evoflows (live flows use them from their next send).</p>
    ${ready.length ? `<div class="ag-bulk"><button type="button" class="link-btn small" id="ag-fall">Select all drafts (${ready.length})</button><span class="muted small">${AG.fsel.size} selected</span>
      <button type="button" class="btn" id="ag-fpub" ${AG.fsel.size ? "" : "disabled"}>Approve &amp; publish selected</button></div>` : ""}
    <div class="table-wrap"><table class="ag-t"><thead><tr><th></th><th>Email</th><th>Found</th><th>Change</th><th></th></tr></thead><tbody>${rows.slice(0, 40).map(row).join("")}</tbody></table></div></section>`;
}
document.addEventListener("change", (e) => {
  if (state.page !== "agents") return;
  const c = e.target.dataset && (e.target.dataset.agsel || e.target.dataset.agfsel);
  if (!c) return;
  const set = e.target.dataset.agsel ? AG.sel : AG.fsel;
  if (e.target.checked) set.add(c); else set.delete(c);
  const y = window.scrollY; drawAgents(); window.scrollTo(0, y);
});
document.addEventListener("click", async (e) => {
  if (state.page !== "agents") return;
  const t = e.target, y = window.scrollY, q = AG.d && AG.d.qa;
  const redraw = () => { drawAgents(); window.scrollTo(0, y); };
  if (t.id === "ag-selfix") { const list = q.findings.filter((f) => AG.sev === "open" ? f.severity !== "info" : AG.sev === "new" ? f.status === "new" : f.severity === AG.sev); list.filter((f) => f.action && CAN_FIX.includes(f.action.type)).forEach((f) => AG.sel.add(f.id)); redraw(); return; }
  if (t.id === "ag-selnone") { AG.sel.clear(); redraw(); return; }
  if (t.id === "ag-fall") { (AG.d.fixes || []).filter((x) => x.status === "drafted").forEach((x) => AG.fsel.add(x.id)); redraw(); return; }
  if (t.id === "ag-fixgo") {
    const ids = [...AG.sel].filter((id) => { const f = q.findings.find((x) => x.id === id); return f && f.action && CAN_FIX.includes(f.action.type); });
    const rep = ids.filter((id) => q.findings.find((x) => x.id === id).action.type === "republish").length;
    if (!confirm(`Let the agent fix ${ids.length} finding${ids.length > 1 ? "s" : ""}?\n\nWording and alt text fixes are saved as drafts for you to check and publish.${rep ? `\n${rep} of them re-publish the dashboard's version of an email to Evoflows straight away.` : ""}`)) return;
    t.disabled = true;
    try { await api("/api/agents/fix", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ ids }) }); AG.sel.clear(); AG.d.running.fix = true; redraw(); agWatch(); }
    catch (err) { alertInline(t, err.message); t.disabled = false; }
    return;
  }
  if (t.id === "ag-dismiss") {
    const reason = prompt(`Mark ${AG.sel.size} finding${AG.sel.size > 1 ? "s" : ""} as not an issue?\n\nWhy? (e.g. "Checked by hand: the Instagram link works.") Future runs and the manager see this.`);
    if (!reason || !reason.trim()) return;
    try { await api("/api/agents/dismiss", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ ids: [...AG.sel], reason }) }); AG.sel.clear(); await renderAgents(); window.scrollTo(0, y); }
    catch (err) { alertInline(t, err.message); }
    return;
  }
  const rs = t.closest("[data-agrestore]");
  if (rs) { await api("/api/agents/dismiss", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ restore: rs.dataset.agrestore }) }); rs.closest("li").remove(); return; }
  if (t.id === "ag-fpub") {
    const ids = [...AG.fsel];
    if (!confirm(`Approve and publish ${ids.length} fixed email${ids.length > 1 ? "s" : ""} to Evoflows?\n\nLive flows use them from their next send. Every version is kept, so each can be rolled back in its editor.`)) return;
    t.disabled = true; t.textContent = "Publishing…";
    try { AG.d.fixes = (await api("/api/agents/fixes/publish", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ ids }) })).fixes.slice().reverse(); AG.fsel.clear(); redraw(); }
    catch (err) { alertInline(t, err.message); t.disabled = false; }
    return;
  }
  const dc = t.closest("[data-agdiscard]");
  if (dc) { AG.d.fixes = (await api(`/api/agents/fixes/${dc.dataset.agdiscard}/discard`, { method: "POST" })).fixes.slice().reverse(); AG.fsel.delete(dc.dataset.agdiscard); redraw(); }
});

// ---------------- design agent ----------------
AG.dsel = {};
function agDesign(d) {
  const st = d.design_state || {}, rows = d.design || [];
  const open = rows.filter((p) => p.status === "proposed"), other = rows.filter((p) => p.status !== "proposed");
  const card = (p) => {
    const sel = AG.dsel[p.id] || (AG.dsel[p.id] = new Set(p.changes.filter((c) => !c.problem).map((c) => c.i)));
    return `<div class="ag-rec"><div class="ag-rec-h"><a href="#edit/${esc(p.key)}"><b>${esc(p.name)}</b></a> <span class="muted small">${esc(when(p.at))}</span></div>
      <p>${esc(p.verdict)}</p>
      ${p.changes.length ? p.changes.map((c) => `<label class="ai-edit"><input type="checkbox" data-dsop="${esc(p.id)}:${c.i}" ${sel.has(c.i) ? "checked" : ""} ${c.problem ? "disabled" : ""}>
        <span><b>${esc(c.label)}</b><br><span class="small">${esc(c.why)}</span>${c.problem ? `<br><span class="small" style="color:var(--high)">Can't do: ${esc(c.problem)}</span>` : ""}</span></label>`).join("")
        : `<p class="muted small">No layout changes suggested.</p>`}
      ${p.ideas && p.ideas.length ? `<details><summary class="small">A/B test ideas for later (${p.ideas.length})</summary><ul class="small">${p.ideas.map((x) => `<li>${esc(x)}</li>`).join("")}</ul></details>` : ""}
      ${p.notes && p.notes.length ? `<details><summary class="small">Notes for the email agent (${p.notes.length})</summary><ul class="small">${p.notes.map((x) => `<li>${esc(x)}</li>`).join("")}</ul></details>` : ""}
      <div class="ag-bulk">${p.changes.length ? `<button type="button" class="btn" data-dsgo="${esc(p.id)}" ${sel.size ? "" : "disabled"}>Approve: agent builds a draft with the ticked changes</button>` : ""}
        ${p.changes.length ? `<button type="button" class="btn-line" data-dsprev="${esc(p.id)}">Preview before / after</button>` : ""}
        <button type="button" class="btn-line" data-dsno="${esc(p.id)}">Dismiss</button></div></div>`;
  };
  return `<section class="panel" id="ag-design"><div class="ag-head"><h2>Design suggestions</h2><span class="muted small">Layout only, within the brand: order, spacing, brand blocks, library pictures. Copy stays as approved.</span>
    <button type="button" class="btn-line" id="ds-run" ${st.running || !d.ai ? "disabled" : ""}>${st.running ? `Reviewing… ${st.done}/${st.total}` : "Review all emails"}</button></div>
    ${open.length ? open.map(card).join("") : `<p class="muted">${rows.length ? "No open suggestions." : "No reviews yet. Press “Review all emails” (about 10 minutes for all 29), or open one email at a time from here later."}</p>`}
    ${other.length ? `<details><summary class="small">Earlier reviews (${other.length})</summary><ul class="small">${other.map((p) => `<li><a href="#edit/${esc(p.key)}">${esc(p.name)}</a>: ${esc(p.status)} · ${esc(when(p.at))}</li>`).join("")}</ul></details>` : ""}</section>`;
}
document.addEventListener("change", (e) => {
  if (state.page !== "agents" || !e.target.dataset || !e.target.dataset.dsop) return;
  const [pid, i] = e.target.dataset.dsop.split(":");
  const set = AG.dsel[pid]; if (e.target.checked) set.add(+i); else set.delete(+i);
  const b = document.querySelector(`[data-dsgo="${pid}"]`); if (b) b.disabled = !set.size;
});
document.addEventListener("click", async (e) => {
  if (state.page !== "agents") return;
  const t = e.target, y = window.scrollY;
  if (t.id === "ds-run") {
    if (!confirm("Ask the design agent to review all the emails' layouts? It takes about 10 minutes and a few pounds of Claude usage. Nothing changes until you approve.")) return;
    t.disabled = true;
    try { await api("/api/agents/design/run", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({}) }); AG.d.running.design = true; t.textContent = "Reviewing…"; agWatch(); }
    catch (err) { alertInline(t, err.message); t.disabled = false; }
    return;
  }
  const go = t.closest("[data-dsgo]");
  if (go) {
    const pid = go.dataset.dsgo, ops = [...(AG.dsel[pid] || [])];
    go.disabled = true; go.textContent = "Building the draft…";
    try { const r = await api(`/api/agents/design/${pid}/approve`, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ ops }) });
      await renderAgents(); window.scrollTo(0, y); if (r.warnings && r.warnings.length) alert("Draft saved, with checks to look at: " + r.warnings.join(" ")); }
    catch (err) { alertInline(go, err.message); go.disabled = false; go.textContent = "Approve: agent builds a draft with the ticked changes"; }
    return;
  }
  const no = t.closest("[data-dsno]");
  if (no) { await api(`/api/agents/design/${no.dataset.dsno}/dismiss`, { method: "POST" }); await renderAgents(); window.scrollTo(0, y); }
});

// side-by-side preview of a design suggestion: the email now, and with the ticked changes (nothing is saved)
async function agDesignPreview(pid, audience) {
  const p = (AG.d.design || []).find((x) => x.id === pid);
  const ops = [...(AG.dsel[pid] || [])];
  let ov = document.getElementById("ds-modal");
  if (!ov) { ov = document.createElement("div"); ov.id = "ds-modal"; ov.className = "modal"; document.body.appendChild(ov); }
  ov.innerHTML = `<div class="modal-card ds-prev" role="dialog" aria-modal="true"><div class="modal-head"><div><h2>${esc(p.name)}</h2>
      <p class="muted small">Left: the email now. Right: with the ${ops.length} ticked change${ops.length === 1 ? "" : "s"}. Shown with example data. Nothing is saved.</p></div>
      <div class="modal-actions"><div class="seg seg-light">${[["non", "Not a member"], ["free", "Free"], ["annual", "Annual"]].map(([k, l]) => `<button type="button" data-dsaud="${k}" aria-pressed="${audience === k}">${l}</button>`).join("")}</div>
      <button type="button" class="btn-ghost" data-dsclose="1">Close</button></div></div>
    <div class="ds-cols"><div><p class="small"><b>Now</b></p><iframe id="ds-before" title="Now" sandbox=""></iframe></div>
      <div><p class="small"><b>With the changes</b></p><iframe id="ds-after" title="With the changes" sandbox=""></iframe></div></div></div>`;
  ov.onclick = (e) => {
    if (e.target === ov || e.target.dataset.dsclose) { ov.remove(); return; }
    const a = e.target.closest("[data-dsaud]"); if (a) agDesignPreview(pid, a.dataset.dsaud);
  };
  try {
    const r = await api(`/api/agents/design/${pid}/preview`, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ ops, audience }) });
    $("#ds-before").srcdoc = r.before; $("#ds-after").srcdoc = r.after;
  } catch (err) { ov.querySelector(".ds-cols").innerHTML = `<p class="flag high">${esc(err.message)}</p>`; }
}
document.addEventListener("click", (e) => {
  if (state.page !== "agents") return;
  const b = e.target.closest("[data-dsprev]"); if (b) agDesignPreview(b.dataset.dsprev, "non");
});

document.addEventListener("click", (e) => {
  if (state.page !== "agents") return;
  const t = e.target.closest("[data-agtab]");
  if (!t || e.metaKey || e.ctrlKey) return;  // a modified click opens the tab in a new browser tab as usual
  e.preventDefault();
  AG.tab = t.dataset.agtab;
  history.replaceState(null, "", t.getAttribute("href"));
  drawAgents(); window.scrollTo(0, 0);
});
