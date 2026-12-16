"""Test a flow as one customer: which emails they'd get (walking the flow's own steps and conditions), and send just those to a
staff inbox, rendered with that customer's details (membership, basket, name).

Evoflows' own test send only knows its fixed example customer, so each email is rendered here (builder.render, the same Go
subset the previews use) and uploaded under the separate `draft_<key>` template, then test-sent from there. Live templates
and flows are never touched; only @evolutiongolf.co.uk addresses can receive tests.
"""
from . import abtest, builder, design, evoflows

MEMBERSHIP = {"non": "Not a member", "free": "Free member", "annual": "Annual member"}
CONTENTS = {"electric": "Electric trolley", "push": "Push trolley", "clubs": "New clubs", "used": "Used clubs", "shoes": "Shoes",
            "other": "Something else"}


def _customer(c):
    c = c or {}
    m = c.get("membership") if c.get("membership") in MEMBERSHIP else "non"
    has = set(x for x in (c.get("contents") or []) if x in CONTENTS) or {"electric"}
    try:
        value = max(0.0, min(100000.0, float(c.get("value", 129))))
    except (TypeError, ValueError):
        value = 129.0
    try:
        age = max(0, min(365, int(c.get("order_age_days", 1))))
    except (TypeError, ValueError):
        age = 1
    return {"membership": m, "contents": sorted(has), "value": value, "first_name": bool(c.get("first_name", True)),
            "order_age_days": age, "ordered_before": bool(c.get("ordered_before", False)), "auto_renew": bool(c.get("auto_renew", True))}


def _flags(c):
    has = set(c["contents"])
    trolley = bool(has & {"electric", "push"})
    return {"is_member": c["membership"] != "non", "is_annual": c["membership"] == "annual", "is_free_member": c["membership"] == "free",
            "has_trolley": trolley, "has_electric_trolley": "electric" in has, "has_motocaddy_trolley": trolley,
            "has_clubs": "clubs" in has, "has_used_clubs": "used" in has, "has_shoes": "shoes" in has,
            "has_hardware": trolley or bool(has & {"clubs", "used"})}


def _ctx(c, elapsed_days):
    f = _flags(c)
    return {**{f"flags.{k}": v for k, v in f.items()},
            "checkout.total": c["value"], "order.total": c["value"], "order.source": "web",
            "order.age_days": c["order_age_days"] + int(elapsed_days), "customer.orders_count": 1 if c["ordered_before"] else 0,
            "customer.member": f["is_member"], "contact.bucket": 99,  # an A/B test's control side
            "event.data.tier": {"free": "free", "annual": "annual"}.get(c["membership"], "")}


def _when(cond, ctx):
    if not cond:
        return True
    if "all" in cond:
        return all(_when(x, ctx) for x in cond["all"])
    if "any" in cond:
        return any(_when(x, ctx) for x in cond["any"])
    if "not" in cond:
        return not _when(cond["not"], ctx)
    v = ctx.get(cond.get("field"))
    for op, want in cond.items():
        if op == "field":
            continue
        try:
            if op == "eq":
                return v == want
            if op == "ne":
                return v != want
            if op == "in":
                return v in want
            if op == "contains":
                return want in (v or [])
            if v is None:
                return False
            return {"gt": v > want, "gte": v >= want, "lt": v < want, "lte": v <= want}[op]
        except (KeyError, TypeError):
            return False
    return True


def path(flow, customer):
    """The emails this customer gets, in order, with roughly when (days after they enter)."""
    c = _customer(customer)
    d = abtest.definition(flow)
    out, elapsed = [], 0.0

    def walk(steps, route):
        nonlocal elapsed
        for s in steps:
            t = s.get("type")
            if t == "wait":
                ok = _when(s.get("when"), _ctx(c, elapsed))
                f = s.get("for") if ok else (s.get("else_for") or s.get("for"))
                elapsed += (f or {}).get("days", 0) + (f or {}).get("hours", 0) / 24
            elif t == "email":
                ctx = _ctx(c, elapsed)
                if _when(s.get("when"), ctx):
                    out.append({"step": s["id"], "template": s["template"], "day": round(elapsed, 1), "route": " › ".join(route)})
                elif s.get("else_template"):
                    out.append({"step": s["id"], "template": s["else_template"], "day": round(elapsed, 1), "route": " › ".join(route)})
            elif t == "split":
                ctx = _ctx(c, elapsed)
                b = next((b for b in s["branches"] if _when(b.get("when"), ctx)), None)
                if b:
                    walk(b["steps"], route + [b["id"]])

    enters = _when((d.get("trigger") or {}).get("when"), _ctx(c, 0))
    if enters:
        walk(d.get("steps", []), [])
    names = evoflows.manifest()["templates"]
    for e in out:
        e["name"] = (names.get(e["template"]) or {}).get("name", e["template"])
    return {"customer": c, "enters": enters, "emails": out, "label": label(c)}


def label(c):
    bits = [MEMBERSHIP[c["membership"]], f"£{c['value']:,.0f}", "+".join(CONTENTS[x] for x in c["contents"])]
    if not c["first_name"]:
        bits.append("no name")
    return " · ".join(bits)


def _data(c):
    f = _flags(c)
    total = f"{c['value']:.2f}"
    d = builder.sample(c["membership"], c["first_name"])
    item = dict(builder.SAMPLE_ITEM, price=total, line_total=total)  # the template adds the £
    d.update(f, items=[item], total=total, recovery_url="https://evolutiongolf.co.uk/cart", link_qs="",
             unsubscribe_url="{{ .Tx.Data.unsubscribe_url }}",  # left for Evoflows: it requires the token in every template
             event={"data": {"tier": {"free": "free", "annual": "annual"}.get(c["membership"], ""), "auto_renew": c.get("auto_renew", True),
                             "renews_on": "8 December 2027", "renews_at": "2027-12-08", "billing": "shopify"}},  # F2: the portal's event
             order={**d["order"], "total": c["value"], "subtotal": c["value"], "tax": round(c["value"] / 6, 2),
                    "money": builder.money(c["value"]), "items": [dict(d["order"]["items"][0], price=total, line_total=total)],
                    "age_days": c["order_age_days"]})
    return d


def _version(key, drafts):
    """What to test: the email's open draft (waiting to be published) when asked and there is one, else what's live."""
    if drafts:
        open_ = [x for x in builder._load(key)["versions"] if x["status"] in ("draft", "approved")]
        if open_:
            v = max(open_, key=lambda x: x["n"])
            return {**builder.live(key), **{k: v[k] for k in ("subject", "preview_text", "from_name")}, "html_t": builder._ht(v),
                    "overrides": v.get("overrides") or {}, "draft_n": v["n"]}
    return builder.live(key)


def send(flow, customer, to, who, drafts=False):
    if not str(to).lower().endswith("@evolutiongolf.co.uk"):
        raise ValueError("Test sends go to @evolutiongolf.co.uk addresses only.")
    p = path(flow, customer)
    if not p["emails"]:
        raise ValueError("This customer wouldn't get any emails from this flow.")
    data = _data(p["customer"])
    res, seen = [], set()
    for e in p["emails"]:
        if e["template"] in seen:  # e.g. the monthly members' email repeats: one test of it is enough
            continue
        seen.add(e["template"])
        key = e["template"]
        v = _version(key, drafts)
        html = builder.render(design.render(v["html_t"], design.merge(design.brand(), v.get("overrides") or {})), data)
        subject = f"[Test · {p['label']}] " + builder.render(v["subject"], data)
        tkey = f"draft_{key}"
        st, r = evoflows._call("PUT", f"/templates/{tkey}", builder.tx({"name": f"TEST {v['name']}", "subject": subject[:250],
                                                                       "preview_text": builder.render(v["preview_text"], data), "html": html,
                                                                       "from_name": v["from_name"]}, key))
        if st < 400:
            st, r = evoflows._call("POST", f"/templates/{tkey}/test", {"to": to, "sample": evoflows.sample_for(key)})
        res.append({"template": key, "name": e["name"] + (f" (draft v{v['draft_n']})" if v.get("draft_n") else ""), "status": st,
                    "error": None if st < 400 else str(r)[:200]})
    evoflows._log({"at": builder._now(), "by": who, "push": f"journey test {flow} ({p['label']}) → {to}",
                   "status": max(x["status"] for x in res)})
    return {**p, "sent": res}
