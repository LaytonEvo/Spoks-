"""Evoflows part of the dashboard snapshot: our flows on the new engine, in the same shape as the Klaviyo flows.

Reads the engine (GET /flows, /flows/{key}, /metrics) and the approved builds shipped in app/evoflows_out (manifest,
flow definitions, previews). Written to DATA_DIR/evosnap.json, rebuilt every 15 minutes and on Refresh. Read-only:
nothing here pushes, enables or sends.
"""
import datetime as dt
import json
import logging
import re
import threading
import time

from . import config, evoflows

CACHE = config.DATA_DIR / "evosnap.json"
OUT = evoflows.OUT
# Our copy talks about membership's "5% / 10% off" all the time; that isn't a discount code. Flag only real codes.
CODE_RE = re.compile(r"coupon_code|discount_code|/discount/|\bcode\s+[A-Z0-9]{4,}\b")
PERIODS = {"last_30_days": "30d", "last_90_days": "90d", "last_365_days": "365d"}
log = logging.getLogger("uvicorn.error")
_lock = threading.Lock()
status = {"running": False, "step": "", "error": None, "finished_at": None}

FIELD = {  # condition fields in plain words
    "flags.is_annual": "annual member", "flags.is_member": "member (Free or annual)", "flags.is_free_member": "Free member",
    "flags.has_hardware": "order has a trolley, clubs or used clubs", "flags.has_trolley": "order has a trolley",
    "flags.has_clubs": "order has clubs", "flags.has_electric_trolley": "order has an electric trolley", "flags.has_shoes": "order has shoes", "checkout.total": "basket value",
    "order.total": "order value", "order.age_days": "order age (days)", "order.source": "order source",
    "customer.orders_count": "orders placed", "event.data.tier": "membership tier", "contact.consent": "consent",
    "contact.uuid": "test group (random ID)", "contact.bucket": "test group (0-99)",
}
OPS = {"eq": "is", "ne": "is not", "gt": "over", "gte": "at least", "lt": "under", "lte": "at most", "in": "is one of",
       "nin": "is none of", "contains": "includes", "not_contains": "doesn't include", "exists": "is set"}
TRIGGER = {"checkout_abandoned": "When someone leaves a checkout without buying", "cart_abandoned": "When someone leaves a basket without starting a checkout", "order_fulfilled": "When an order is fulfilled",
           "order_placed": "When an order is placed", "subscribed": "When someone subscribes to the mailing list"}
BRANCH = {"variant_a": "A/B test: version A", "variant_b": "A/B test: version B", "annual": "Annual members", "big": "£300 or more", "small": "Under £300", "hardware": "Hardware",
          "everything_else": "Everything else", "everything": "Everything else", "other": "Not Annual members", "annual2": "Joined the Annual plan since Email 1", "other2": "Not Annual members"}
BRANCH_SUFFIX = {"member": "Members", "offer": "Order 10 days old or less: 10% credit offer", "old": "Order over 10 days old: no offer (too late to join in the 14 days)",
                 "trolley": "Trolley: review at about 2 weeks", "clubs": "Clubs and the rest: review at about 4 weeks",
                 "remind": "Still not a member, order 12 days old or less: reminder", "skip": "Joined, or the 14-day offer has nearly closed: no reminder"}


def _branch_label(bid):
    # F4 repeats its splits for hardware and everything else, with ids like "annualh" / "bige" (Layton, 10 Dec: "what are all the h's?")
    if bid not in BRANCH and bid[-1:] in ("h", "e") and bid[:-1] in BRANCH:
        return BRANCH[bid[:-1]]
    return BRANCH.get(bid) or BRANCH_SUFFIX.get(bid.rsplit("_", 1)[-1]) or bid.replace("_", " ").capitalize()


def label(c):
    """A condition as words: {"field": "checkout.total", "gte": 300} -> "basket value at least £300"."""
    if not c:
        return ""
    if "all" in c:
        return " and ".join(label(x) for x in c["all"])
    if "any" in c:
        return "(" + " or ".join(label(x) for x in c["any"]) + ")"
    if "not" in c:
        inner = c["not"]
        if inner.get("field") == "customer.orders_count" and inner.get("gt") == 0:
            return "has never ordered"
        if set(inner) >= {"field", "eq"} and inner["eq"] is True:
            return "not " + FIELD.get(inner["field"], inner["field"])
        return "not (" + label(inner) + ")"
    f = c.get("field", "?")
    op = next((k for k in OPS if k in c), None)
    v = c.get(op)
    name = FIELD.get(f, f)
    if op == "eq" and v is True:
        return name
    if op == "eq" and v is False:
        return "not " + name
    if f == "customer.orders_count" and op == "gt" and v == 0:
        return "has ordered"
    if f in ("checkout.total", "order.total") and isinstance(v, (int, float)):
        v = f"£{v:,.0f}"
    if isinstance(v, list):
        v = " or ".join(str(x) for x in v)
    return f"{name} {OPS.get(op, op)}{'' if op == 'exists' else ' ' + str(v)}"


def _delay(s):
    f = s.get("for", {})
    parts = [f"{f[k]} {k[:-1] if f[k] == 1 else k}" for k in ("days", "hours", "minutes") if f.get(k)]
    out = "Wait " + (" ".join(parts) or "0 minutes")
    if s.get("until_time"):
        out += f", then send at {s['until_time']}"
    return out


def _subject(text):
    return (text or "").replace("{{ if .Tx.Data.first_name }}, {{ .Tx.Data.first_name }}{{ end }}", "[, first name]")


def _rates(sent, unsub, bounced):
    return {"unsubscribe_rate": unsub / sent if sent else None, "bounce_rate": bounced / sent if sent else None}


def steps_from(defn_steps, manifest, step_metrics):
    out = []
    for s in defn_steps:
        t = s.get("type")
        if t == "wait":
            out.append({"kind": "delay", "label": _delay(s) + (f" (only if {label(s['when'])})" if s.get("when") else "")})
        elif t == "email":
            key = s.get("template")
            tm = manifest["templates"].get(key, {})
            try:  # published builder edits win over the repo build
                from . import builder
                lv = builder.live(key)
                if not tm:  # an A/B test version (not in the repo manifest)
                    tm = {"name": lv["name"], "subject": lv["subject"], "preview_text": lv["preview_text"], "from_name": lv["from_name"]}
                if lv.get("status") == "published":
                    tm = {**tm, "subject": lv["subject"], "preview_text": lv["preview_text"], "from_name": lv["from_name"],
                          "edited": f"v{lv['n']}"}
            except Exception:
                pass
            m = {"kind": "email", "action_id": s["id"], "message_id": key, "name": tm.get("name") or key, "status": None,
                 "subject": _subject(tm.get("subject")), "preview_text": tm.get("preview_text"), "from_label": tm.get("from_name"),
                 "template_id": key, "utm": True, "smart_sending": s.get("max_per_contact_hours") != 0,
                 "only_if": label(s.get("when")), "platform": "evoflows", "edited": tm.get("edited"), "rendered": (OUT / "previews" / f"{key}.html").exists()}
            if s.get("max_per_contact_hours") == 0:
                m["cap_note"] = "Always sends straight away (past the 16-hour cap)"
            m["metrics"] = {}
            for tf, per in step_metrics.items():
                st = per.get(s["id"])
                if st:
                    sent = st.get("sent") or 0
                    rev = st.get("revenue_after") or 0
                    m["metrics"][tf] = {"recipients": sent, "conversions": st.get("converted_after") or 0, "conversion_value": rev,
                                        "revenue_per_recipient": rev / sent if sent else None, **_engagement(st, sent),
                                        **_rates(sent, st.get("unsubscribed") or 0, st.get("bounced") or 0),
                                        "skipped": st.get("skipped") or 0, "errors": st.get("errors") or 0,
                                        "unsubscribed": st.get("unsubscribed") or 0, "bounced": st.get("bounced") or 0}
            out.append(m)
        elif t == "split":
            branches = []
            for b in s.get("branches", []):
                branches.append({"label": _branch_label(b["id"]),
                                 "condition": label(b["when"]) if b.get("when") else "everyone not matched above",
                                 "steps": steps_from(b.get("steps", []), manifest, step_metrics)})
            out.append({"kind": "split", "split_type": "evoflows", "label": "First match wins", "branches": branches})
        elif t == "exit":
            out.append({"kind": "other", "label": f"Leaves the flow ({s.get('reason', '')})"})
        elif t == "set":
            out.append({"kind": "update", "label": f"Set {s.get('attribute')} = {s.get('value')}"})
        else:
            out.append({"kind": "other", "label": t or "step"})
    return out


def _iter_emails(steps):
    for s in steps:
        if s["kind"] == "email":
            yield s
        for b in s.get("branches", []):
            yield from _iter_emails(b["steps"])


def _week_monday(label_):
    try:
        if "-" in label_ and len(label_) <= 8:  # "2026-41" (ISO year-week)
            y, w = label_.split("-")
            return dt.date.fromisocalendar(int(y), int(w), 1).isoformat()
        return dt.date.fromisoformat(label_[:10]).isoformat()
    except ValueError:
        return None


def _flag(level, text, fix="", label="", href=""):
    """A flow check, with what to do about it and (where there's one) the button that does it (Layton, 9 Dec 2026)."""
    out = {"level": level, "text": text}
    if fix:
        out["fix"] = fix
    if label and href:
        out["action"] = {"label": label, "href": href}
    return out


def flow_flags(flow, tf):
    f, t = [], flow["totals"].get(tf) or {}
    k = flow["id"]
    sent = t.get("recipients") or 0
    if flow["status"] == "live" and not sent:
        f.append(_flag("medium", "Switched on but sent nothing in this period",
                       "Normal if nobody has triggered it yet (F2, for example, only starts when someone joins in the member portal). "
                       "If you expected sends, check who has entered it, and ask Luke to check the trigger.",
                       "See who's in it", f"#flow/{k}/people"))
    if flow.get("differs"):
        f.append(_flag("medium", "What's on Evoflows is behind what you approved",
                       "Approve it again: the app uploads the flow and its emails as approved. If the flow is live, ask Luke to check "
                       "it's still switched on afterwards.", "Re-approve", f"#draft/{k}"))
    if flow["status"] == "not_pushed":
        f.append(_flag("info", "Built and approved here, not on Evoflows yet",
                       "Approving puts it on Evoflows, switched off. Nothing sends until Luke switches it on.", "Review and approve", f"#draft/{k}"))
    if sent >= 100:
        u, b = t.get("unsubscribe_rate") or 0, t.get("bounce_rate") or 0
        unsub_fix = ("Look at which email the unsubscribes come from (Journey tab), then its subject line and how soon it follows "
                     "the one before. The agents' suggestions are on Advice.")
        if u > 0.01:
            f.append(_flag("high", f"Unsubscribe rate {u * 100:.1f}% (limit 0.5%)", unsub_fix, "Open Advice", "#agents"))
        elif u > 0.005:
            f.append(_flag("medium", f"Unsubscribe rate {u * 100:.1f}% (limit 0.5%)", unsub_fix, "Open Advice", "#agents"))
        if b > 0.02:
            f.append(_flag("medium", f"Bounce rate {b * 100:.1f}%", "Usually old or mistyped addresses. Ask Luke to check the "
                           "suppression list on Evoflows.", "Engine & events", "#evoflows"))
        if (t.get("complained") or 0) / sent > 0.001:
            f.append(_flag("high", f"Spam complaints {(t['complained'] / sent) * 100:.2f}% (keep under 0.10%)",
                           "Check who's getting it: complaints usually mean people who didn't expect the email. Tell Luke today.",
                           "See who's in it", f"#flow/{k}/people"))
    if t.get("errors"):
        f.append(_flag("medium", f"{t['errors']} send error{'s' if t['errors'] != 1 else ''} in this period",
                       "Send errors are on Evoflows' side: ask Luke. The details are under Engine & events.", "Engine & events", "#evoflows"))
    enrolled = t.get("enrolled") or 0
    if enrolled >= 20 and (t.get("refused_no_consent") or 0) / enrolled > 0.2:
        f.append(_flag("info", f"{t['refused_no_consent']} of {enrolled} people entered without email consent, so got nothing",
                       "Expected: Evoflows only emails people who've agreed to marketing. Nothing to do."))
    return f


def _manifest():
    try:
        return json.loads((OUT / "manifest.json").read_text())
    except Exception:
        return {"flows": {}, "templates": {}}


def _engagement(t, sent):
    """Opens and clicks (Evoflows tracks them from Dec 2026). Only sends made since tracking started count, so a rate is
    Evoflows' own open_rate/click_rate, or opened over open_tracked_sent; never opened over all sends. Absent = None (n/a)."""
    def rate(rk, num, den):
        if t.get(rk) is not None:
            return t[rk]
        if t.get(num) is not None and t.get(den):
            return t[num] / t[den]
        return None
    return {"open_rate": rate("open_rate", "opened", "open_tracked_sent"), "click_rate": rate("click_rate", "clicked", "click_tracked_sent"),
            "opens": t.get("opened"), "clicks": t.get("clicked"), "tracked_sends": t.get("open_tracked_sent"), "click_tracked": t.get("click_tracked_sent")}


def _emails_differ(keys):
    """Templates whose html on Evoflows isn't what Approve would push now (tracking query strings ignored)."""
    import hashlib
    from . import agents, builder
    h = lambda x: hashlib.sha256(evoflows.comparable(x).encode()).hexdigest()
    out = []
    for k in keys:
        try:
            st, res = evoflows._call("GET", f"/templates/{k}")
            if st == 404 or (st < 400 and res and h(res.get("html")) != h(builder.template_body(k)["html"])):
                out.append(k)
        except Exception:
            pass
        time.sleep(0.2)
    return out


def build():
    if not evoflows.enabled() or not _lock.acquire(blocking=False):
        return
    status.update(running=True, error=None, step="Reading Evoflows")
    try:
        from . import snapshot  # message checks shared with the Klaviyo side
        man = _manifest()
        listed = {f["key"]: f for f in (evoflows._get("/flows", fresh=True) or {}).get("flows", [])}
        flows = []
        for key, meta in man["flows"].items():
            status["step"] = f"Reading {meta['name']}"
            from . import abtest  # a running A/B test is the expected version
            built = abtest.definition(key)
            eng = listed.get(key)
            live_def, differs = None, False
            emails_differ = []
            if eng:
                code, res = evoflows._call("GET", f"/flows/{key}")
                if code < 400 and res:
                    live_def = res
                    differs = any(res.get(k) != built.get(k) for k in ("trigger", "entry", "steps", "consent", "exit", "send_window", "utm"))
                # an email edited since the push (published in the builder, or a rebuilt approved build) also needs re-approval
                status["step"] = f"Comparing {meta['name']} emails"
                emails_differ = _emails_differ(meta.get("templates", []))
                differs = differs or bool(emails_differ)
            defn = live_def or built
            step_metrics, totals, weekly = {}, {}, None
            if eng:
                for tf, per in PERIODS.items():
                    try:
                        m = evoflows._get(f"/metrics?flow={key}&period={per}&by=step", fresh=True)
                    except evoflows.EvoflowsError as e:
                        log.warning("Evoflows metrics %s %s: %s", key, per, str(e)[:200])
                        continue
                    t = m.get("totals") or {}
                    sent = t.get("sent") or 0
                    rev = t.get("revenue") or 0
                    totals[tf] = {"recipients": sent, "revenue": rev, "conversions": t.get("converted_after_email") or 0,
                                  "revenue_per_recipient": rev / sent if sent else None, **_engagement(t, sent),
                                  "conversion_rate": t.get("conversion_rate") if sent else None,
                                  "unsubscribe_rate": t.get("unsubscribe_rate") if sent else None,
                                  "bounce_rate": t.get("bounce_rate") if sent else None,
                                  **{k: t.get(k) for k in ("enrolled", "active", "finished", "exited", "refused_no_consent",
                                                          "complained", "errors", "skipped", "converted", "dry_run")}}
                    step_metrics[tf] = {s["id"]: s for s in m.get("steps") or []}
                    time.sleep(0.3)  # stay well under the engine's 60 requests a minute
                try:
                    w = evoflows._get(f"/metrics?flow={key}&period=365d&by=week", fresh=True)
                    rows = [(r, _week_monday(str(r.get("week", "")))) for r in w.get("weeks") or []]
                    rows = [(r, d) for r, d in rows if d]
                    weekly = {"weeks": [d for _, d in rows], "recipients": [r.get("sent") or 0 for r, _ in rows],
                              "conversion_value": [r.get("revenue") or 0 for r, _ in rows],
                              "conversions": [r.get("converted_after_email") or 0 for r, _ in rows],
                              # opens/clicks (tracked sends only; absent before tracking): named as Compare reads them
                              "opens_unique": [r.get("opened") or 0 for r, _ in rows], "clicks_unique": [r.get("clicked") or 0 for r, _ in rows],
                              "open_tracked": [r.get("open_tracked_sent") or 0 for r, _ in rows],
                              "click_tracked": [r.get("click_tracked_sent") or 0 for r, _ in rows]}
                except evoflows.EvoflowsError as e:
                    log.warning("Evoflows weekly %s: %s", key, str(e)[:200])
            trig = defn.get("trigger") or {}
            trigger = TRIGGER.get(trig.get("type")) or (f"When the “{trig.get('event_name')}” event arrives" if trig.get("type") == "custom" else trig.get("type", ""))
            only = [label(trig["when"])] if trig.get("when") else []
            ent = defn.get("entry") or {}
            flow = {
                "id": key, "name": meta["name"], "platform": "evoflows", "programme": meta.get("programme"),
                "status": ("live" if eng.get("enabled") else "off") if eng else "not_pushed",
                "version": eng.get("version") if eng else None, "enabled_at": eng.get("enabled_at") if eng else None,
                "updated": (eng or {}).get("updated_at"), "trigger_type": trig.get("type"), "trigger": trigger,
                "flow_filter": "; ".join(only), "exit": label((defn.get("exit") or {}).get("when")),
                "reentry_text": (f"Can come back after {ent['reentry_after_days']} days" if ent.get("reentry_after_days") else "Once per person"),
                "consent": defn.get("consent"), "reentry": None, "summary": meta.get("summary"),
                "replaces": meta.get("replaces", []), "deviations": meta.get("deviations", []), "differs": differs, "emails_differ": emails_differ,
                "steps": steps_from(defn.get("steps", []), man, step_metrics), "totals": totals, "weekly": weekly,
                # the raw definition (what's on Evoflows, else the approved build), for the journey simulator
                "definition": {k: defn.get(k) for k in ("trigger", "entry", "exit", "consent", "send_window", "steps",
                                                        "max_per_contact_hours")},
            }
            for m in _iter_emails(flow["steps"]):
                try:
                    m["_text"] = snapshot._plain_text((OUT / "previews" / f"{m['message_id']}.html").read_text())[:4000]
                except Exception:
                    pass
            flow["flags"] = {tf: flow_flags(flow, tf) for tf in PERIODS}
            for m in _iter_emails(flow["steps"]):
                code = CODE_RE.search(" ".join(filter(None, [m.get("subject"), m.get("preview_text"), m.get("_text")])))
                m["flags"] = {tf: [x for x in snapshot.message_flags(m, flow, tf) if "Smart sending" not in x["text"]
                                   and (code or not x["text"].startswith("Offers a discount"))] for tf in PERIODS}
            flows.append(flow)
        snap = {"generated_at": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"), "flows": flows,
                "engine_only": sorted(k for k in listed if k not in man["flows"])}
        config.DATA_DIR.mkdir(parents=True, exist_ok=True)
        tmp = CACHE.with_suffix(".tmp")
        tmp.write_text(json.dumps(snap, ensure_ascii=False))
        tmp.replace(CACHE)
        status.update(step="Done", finished_at=snap["generated_at"])
    except Exception as e:
        status.update(error=str(e)[:300], step="Failed")
        log.exception("Evoflows refresh failed")
    finally:
        status["running"] = False
        _lock.release()


def load():
    try:
        snap = json.loads(CACHE.read_text())
    except Exception:
        return None
    for flow in snap.get("flows", []):  # flow checks are cheap: always in today's wording, with their actions
        try:
            flow["flags"] = {tf: flow_flags(flow, tf) for tf in PERIODS}
        except Exception:
            pass
    return snap


def loop():
    """Keep the Evoflows part fresh: the engine's API is cheap, unlike Klaviyo's reporting."""
    while True:
        try:
            build()
        except Exception:
            log.exception("Evoflows refresh loop")
        time.sleep(900)
