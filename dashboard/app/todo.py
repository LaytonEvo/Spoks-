"""To do: one list of what needs Layton, in priority order, each with one action (Layton, 9 Dec 2026: "clear, simple view to
know what actions to take"). Read-only: it only gathers what the other pages already know.

Groups: "now" (customers are affected, or a live flow is behind), "next" (ready when you are), "waiting" (on someone else).
"""
import datetime as dt
import re

from . import agents, builder, evoflows, snapshot

# Flows that can't go further until Luke builds something. F4's cart events and F8's transactional sending are both in (16 Dec 2026).
BLOCKED = {}
# QA findings the flow items below already cover (or that belong to Luke): not repeated as their own to-dos.
COVERED = {"template_missing", "not_pushed", "differs", "consent_build", "consent"}


def short(detail):
    """A finding in one readable line: its rule plus the first sentence of what it found, without a "Requested by" prefix."""
    parts = [x.strip() for x in re.sub(r"\s*\(“.*$", "", detail or "").split(": ") if x.strip()]
    if parts and parts[0].lower().startswith("requested by"):
        parts = parts[1:]
    if not parts:
        return (detail or "")[:100]
    head = parts[0]
    rest = re.split(r"(?<=[.!?])\s", ": ".join(parts[1:]), 1)[0] if len(parts) > 1 else ""
    line = f"{head}: {rest}" if rest else head
    return line if len(line) <= 110 else line[:107].rstrip() + "…"


def findings_for(key):
    """Every open QA finding about one email, in full, for its page (high first)."""
    q = agents.latest_qa() or {"findings": []}
    order = {"high": 0, "medium": 1, "low": 2, "info": 3}
    fs = [f for f in q["findings"] if f.get("item") == key or (f.get("where") or "").endswith(f"#edit/{key}")]
    fs.sort(key=lambda f: order.get(f["severity"], 4))
    return {"at": q.get("at"), "findings": [{"severity": f["severity"], "headline": short(f["detail"]), "detail": f["detail"],
                                             "fix": f.get("fix") or ""} for f in fs]}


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
                               "Re-approving updates it and it stays live (Evoflows, since 9 Dec). Publish its email drafts first.",
                        "action": {"label": "Review and approve", "href": f"#draft/{k}"}})
        elif st in ("off", "not_pushed") and (f.get("differs") or st == "not_pushed"):
            out.append({"id": f"approve:{k}", "group": "next", "rank": 4, "title": f"Approve {name(k)}",
                        "why": "Puts the flow and its emails on Evoflows, switched off. Nothing sends.",
                        "action": {"label": "Review and approve", "href": f"#draft/{k}"}})
        elif st == "off":
            out.append({"id": f"golive:{k}", "group": "next", "rank": 4, "title": f"Book the go-live hour for {name(k)} with Luke",
                        "why": "On Evoflows and matching what you approved. Only Luke switches it on.",
                        "action": {"label": "See the go-live checks", "href": f"#draft/{k}"}})

    # 3. High-severity QA findings that aren't covered above.
    q = agents.latest_qa() or {"findings": []}
    high = [f for f in q["findings"] if f["severity"] == "high" and f.get("check") not in COVERED
            and not str(f.get("check", "")).startswith("engine_flag")]
    qa_at = q.get("at") or ""
    # Layton, 21 Dec 2026: "too much text and difficult to read". One item per email, a short line per finding; the full
    # wording and the suggested change are on the email's own page (Suggested changes panel).
    by_email, other = {}, []
    for f in high:
        if "#edit/" in (f.get("where") or ""):
            by_email.setdefault(f["where"].split("#edit/")[-1], []).append(f)
        else:
            other.append(f)
    for f in other[:3]:  # not about one email (e.g. a connection): its own item, linking where the finding points
        out.append({"id": f"qa:{f['id']}", "group": "now", "rank": 3, "title": short(f["detail"]),
                    "why": f.get("fix") or "", "action": {"label": "Open", "href": f.get("where") or "#agents"}})
    for k, fs in list(by_email.items())[:6]:
        try:
            vs = builder._load(k)["versions"] if k else []
            nm = builder.live(k)["name"]
        except Exception:
            vs, nm = [], k
        stale = bool(qa_at and vs and (vs[-1].get("at") or "") > qa_at)
        n = len(fs)
        out.append({"id": f"qa:{k}", "group": "next" if stale else "now", "rank": 3,
                    "title": f"{nm}: {n} thing{'s' if n > 1 else ''} to check" + (" (changed since, rechecking)" if stale else ""),
                    "why": "The QA agent's suggested change is on the email's page.",
                    "points": list(dict.fromkeys(short(f["detail"]) for f in fs)),
                    "action": {"label": "See suggested changes", "href": f"#edit/{k}"}})
    if len(by_email) > 6 or len(other) > 3:
        n = sum(len(v) for v in list(by_email.values())[6:]) + max(0, len(other) - 3)
        out.append({"id": "qa:more", "group": "now", "rank": 3, "title": f"{n} more high-priority finding{'s' if n > 1 else ''}",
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
    # every waiting draft in a flow, for the one "Publish all" button (Layton, 22 Dec 2026: "there has got to be a way of just publishing all")
    pub_all = [{"key": e["key"], "n": e["pending_n"], "flow": name(fk)} for fk, es in by_flow.items() if fk for e in es]
    return {"items": out, "publish_all": pub_all, "counts": {g: sum(1 for i in out if i["group"] == g) for g in ("now", "next", "waiting")}}
