"""Go-live checks (read-only), for Luke's handshake (8 Dec 2026). This module never enables or disables anything:
switching a flow on or off stays with Luke (or Layton) in the Evoflows admin.

Gate item a, read back from Evoflows (not the dashboard's own copy): every template the flow uses matches what the dashboard
has published, no draft is waiting for any of them, and the flow definition on Evoflows matches the approved build.
Items b (Layton has seen the staff tests), c (Luke's same-day suppression "clear") and d (the Klaviyo flow switched off that
hour) are people's confirmations, recorded in the build log.
"""
import datetime as dt
import hashlib

from . import abtest, builder, evoflows

FLOW_KEYS = ("trigger", "entry", "steps", "consent", "exit", "send_window", "utm")


def _h(html):
    return hashlib.sha256(evoflows.comparable(html).encode()).hexdigest()


def gate(flow):
    man = evoflows.manifest()["flows"]
    if flow not in man:
        raise KeyError(flow)
    problems, emails = [], []
    for key in man[flow]["templates"]:
        rec = builder._load(key)
        waiting = [v["n"] for v in rec["versions"] if v["status"] in ("draft", "approved")]
        st, res = evoflows._call("GET", f"/templates/{key}")
        live = builder.template_body(key)
        same = st < 400 and bool(res) and _h(res.get("html")) == _h(live["html"]) and (res.get("subject") or "") == live["subject"]
        emails.append({"key": key, "on_evoflows": st < 400, "matches_published": same, "drafts_waiting": waiting,
                       "evoflows_updated_at": (res or {}).get("updated_at")})
        if st >= 400:
            problems.append(f"{key} isn't on Evoflows ({st}).")
        elif not same:
            problems.append(f"{key} on Evoflows differs from the published version.")
        if waiting:
            problems.append(f"{key} has a draft waiting (v{waiting[-1]}).")
    st, res = evoflows._call("GET", f"/flows/{flow}")
    built = abtest.definition(flow)
    flow_same = st < 400 and all((res or {}).get(k) == built.get(k) for k in FLOW_KEYS)
    if not flow_same:
        problems.append("The flow on Evoflows differs from the approved build: approve it again on New flows.")
    return {"flow": flow, "ok": not problems, "problems": problems, "emails": emails, "flow_matches": flow_same,
            "enabled": bool((res or {}).get("enabled")), "version": (res or {}).get("version"),
            "checked_at": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")}


def watch(flow):
    """First-day watch after Luke switches a flow on: its runs and per-email metrics (read-only)."""
    return {"runs": evoflows._get(f"/runs?flow={flow}&limit=100", fresh=True),
            "metrics": evoflows._get(f"/metrics?flow={flow}&period=30d&by=step", fresh=True)}
