"""To do: one list of what needs Layton, in priority order, each with one action (Layton, 9 Dec 2026: "clear, simple view to
know what actions to take"). Read-only: it only gathers what the other pages already know.

Groups: "now" (customers are affected, or a live flow is behind), "next" (ready when you are), "waiting" (on someone else).
"""
import datetime as dt

from . import agents, builder, evoflows, snapshot

# Flows that can't go further until Luke builds something (Evoflows phase 2 / transactional sending).
BLOCKED = {"f4_cart": "Luke's cart events (the on-site tracker, after the cookie pop-up fix)",
           "f8_order_confirmation": "Luke's transactional sending and the order fields"}
# Flows that were live before a re-approve switched them off (9 Dec 2026): flag them until Luke switches them back on.
RECENTLY_LIVE = {"f2_free", "f2_annual", "f1_welcome", "f3_checkout"}
# QA findings the flow items below already cover (or that belong to Luke): not repeated as their own to-dos.
COVERED = {"template_missing", "not_pushed", "differs", "consent_build", "consent"}


def _flows():
    man = evoflows.manifest()["flows"]
    snap = {f["id"]: f for f in snapshot.merged()["flows"] if f.get("platform") == "evoflows"}
    return man, snap


def items():
    man, snap = _flows()
    name = lambda k: (snap.get(k) or {}).get("name") or man.get(k, {}).get("name") or k
    status = lambda k: (snap.get(k) or {}).get("status", "not_pushed")
    out = []

    # 1. Emails with a draft waiting: one item per flow, live flows first.
    by_flow = {}
    for e in builder.emails():
        if e["pending"]:
            by_flow.setdefault(e["flow"] or "", []).append(e)
    for fk, es in by_flow.items():
        notes = []
        for e in es:
            v = builder._load(e["key"])["versions"][-1]
            notes.append(v.get("note") or "")
        facts = any("Plan facts" in x or "plan facts" in x for x in notes)
        live = status(fk) == "live"
        why = ("Corrects claims customers are getting now (e.g. Free's \"5% off everything\")." if facts and live
               else "A live flow: customers get the old version until you publish." if live
               else "Not live yet, so nobody gets these until the flow goes on.")
        approved = sum(1 for e in es if e["pending"] == "approved")
        out.append({"id": f"publish:{fk}", "group": "now" if live else "next", "rank": 1 if (facts and live) else 2 if live else 5,
                    "title": (f"Publish {es[0]['name']} (v{es[0]['pending_n']} {'approved' if es[0]['pending'] == 'approved' else 'draft'})" if len(es) == 1
                              else f"Publish {len(es)} emails in {name(fk) if fk else 'new emails'}"),
                    "why": why + (f" {approved} already approved, just publish." if approved else ""),
                    "action": {"label": "Review and publish", "href": f"#edit/{es[0]['key']}"},
                    "items": [{"label": f"{e['name']} · v{e['pending_n']} {'approved' if e['pending'] == 'approved' else 'draft'}",
                               "href": f"#edit/{e['key']}"} for e in es]})

    # 2. Flows on Evoflows: behind the approved build, ready to approve, ready to switch on, or waiting on Luke.
    for k in man:
        st, f = status(k), snap.get(k) or {}
        if k in BLOCKED:
            out.append({"id": f"blocked:{k}", "group": "waiting", "rank": 9, "title": f"{name(k)}: waiting on Luke",
                        "why": f"Built and checked. Needs {BLOCKED[k]}.", "action": {"label": "See the flow", "href": f"#flow/{k}"}})
            continue
        if st == "live" and f.get("differs"):
            out.append({"id": f"reapprove:{k}", "group": "now", "rank": 2, "title": f"Re-approve {name(k)}",
                        "why": "It's live, but the flow on Evoflows is behind what you approved (e.g. a new exit or condition). "
                               "Re-approving switches it OFF on Evoflows until Luke switches it back on, so publish its email drafts "
                               "first and do it when Luke is ready.",
                        "action": {"label": "Review and approve", "href": f"#draft/{k}"}})
        elif st in ("off", "not_pushed") and (f.get("differs") or st == "not_pushed"):
            out.append({"id": f"approve:{k}", "group": "next", "rank": 4, "title": f"Approve {name(k)}",
                        "why": "Puts the flow and its emails on Evoflows, switched off. Nothing sends.",
                        "action": {"label": "Review and approve", "href": f"#draft/{k}"}})
        elif st == "off" and any(l.get("push") == f"approve {k}" for l in evoflows.push_log()[:5]) and k in RECENTLY_LIVE:
            out.append({"id": f"relive:{k}", "group": "now", "rank": 1, "title": f"Ask Luke to switch {name(k)} back on",
                        "why": "It was live, and re-approving it switched it off on Evoflows. Nobody gets its emails until Luke switches it on.",
                        "action": {"label": "See the flow", "href": f"#flow/{k}"}})
        elif st == "off":
            out.append({"id": f"golive:{k}", "group": "next", "rank": 4, "title": f"Book the go-live hour for {name(k)} with Luke",
                        "why": "On Evoflows and matching what you approved. Only Luke switches it on.",
                        "action": {"label": "See the go-live checks", "href": f"#draft/{k}"}})

    # 3. High-severity QA findings that aren't covered above.
    q = agents.latest_qa() or {"findings": []}
    high = [f for f in q["findings"] if f["severity"] == "high" and f.get("check") not in COVERED
            and not str(f.get("check", "")).startswith("engine_flag")]
    qa_at = q.get("at") or ""
    for f in high[:5]:
        # UX review, 14 Dec 2026: a finding about an email that changed after the QA run may already be fixed: say so, don't shout.
        k = (f.get("where") or "").split("#edit/")[-1] if "#edit/" in (f.get("where") or "") else ""
        try:
            vs = builder._load(k)["versions"] if k else []
        except Exception:
            vs = []
        stale = bool(qa_at and vs and (vs[-1].get("at") or "") > qa_at)
        out.append({"id": f"qa:{f['id']}", "group": "next" if stale else "now", "rank": 3,
                    "title": ("Checked before your last change, rechecking: " if stale else "") + f["detail"],
                    "why": f"Found by the QA agent in {f['item']}" + (f" (run {qa_at[8:10]}/{qa_at[5:7]} {qa_at[11:16]})" if qa_at else "") + "."
                           + (f" Fix: {f['fix']}" if f.get("fix") else ""),
                    "action": {"label": "Open", "href": f.get("where") or "#agents"}})
    if len(high) > 5:
        out.append({"id": "qa:more", "group": "now", "rank": 3, "title": f"{len(high) - 5} more high-priority findings",
                    "why": "On the Advice page.", "action": {"label": "Open Advice", "href": "#agents"}})

    # 4. The manager's recommendations you haven't decided.
    b = agents.briefs()
    if b:
        decided = {d["rec"] for d in agents.decisions()}
        open_ = [r for r in b[-1]["brief"]["recommendations"] if r["id"] not in decided]
        for r in open_:
            out.append({"id": f"rec:{r['id']}", "group": "next", "rank": 3 if r.get("impact") == "high" else 6,
                        "title": f"Decide: {r['title']}", "why": r.get("why", "")[:240],
                        "action": {"label": "Decide on Advice", "href": "#agents"}})

    # 5. Agent fixes that failed in the last fortnight.
    since = (dt.datetime.now(dt.timezone.utc) - dt.timedelta(days=14)).isoformat()
    for x in [x for x in agents.fixes() if x.get("status") == "failed" and (x.get("at") or "") >= since][-3:]:
        out.append({"id": f"fixfail:{x['id']}", "group": "next", "rank": 7, "title": f"An agent fix didn't work: {x['key']}",
                    "why": (x.get("summary") or "")[:240], "action": {"label": "Open the email", "href": f"#edit/{x['key']}"}})

    # 6. Rebuilt emails ready to become drafts (one button; drafts only, nothing is published).
    from . import rollout
    for n, note in rollout.offered():
        out.append({"id": f"rebuild:{n}", "group": "now", "rank": 1, "title": "Create the drafts from today's full check",
                    "why": note[:300] + ". This only makes drafts; you review and publish each flow as usual.",
                    "action": {"label": "Create the drafts", "post": f"/api/rebuilds/{n}"}})

    out.sort(key=lambda i: ({"now": 0, "next": 1, "waiting": 2}[i["group"]], i["rank"]))
    return {"items": out, "counts": {g: sum(1 for i in out if i["group"] == g) for g in ("now", "next", "waiting")}}
