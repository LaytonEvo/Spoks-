"""Writes the draft packs the dashboard's Drafts page creates in Klaviyo after Layton approves them.

Each pack: dashboard/app/drafts/<id>.json plus its emails in dashboard/app/drafts/html/<id>/<key>.html.
Flows are written in Klaviyo's API format (actions with "data"), so they can carry what the Windsor tool couldn't:
preview text, message names, send times, UTM tracking and SMS settings.

Run: python3 klaviyo/build_packs.py   (after build_f1.py / build_f2.py have written the live emails)
A pack that has been created in Klaviyo is frozen: give changes a new pack id and flow name (v2, v3 …).
"""
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "design"))
import build_f1 as f1  # noqa: E402
import build_f2_web as f2  # noqa: E402  (F2 in the website design pack, 9 Dec 2026)
import build_f3 as f3  # noqa: E402
import build_f4 as f4  # noqa: E402
import build_f3_web as f3web  # noqa: E402  (F3 in the website design pack, 9 Dec 2026)
import build_f1_web as f1web  # noqa: E402  (F1 in the website design pack, 9 Dec 2026)
import build_f9_web as f9web  # noqa: E402  (F9 in the website design pack, 9 Dec 2026)
import build_f8_web as f8web  # noqa: E402  (F8 in the website design pack, 9 Dec 2026)
import build_f4_web as f4web  # noqa: E402  (F4 in the website design pack, 10 Dec 2026)
import build_f8 as f8  # noqa: E402
import build_f9 as f9  # noqa: E402
import build_f12 as f12  # noqa: E402
import build_f13 as f13  # noqa: E402
import build_f6 as f6  # noqa: E402

OUT = ROOT.parent / "dashboard" / "app" / "drafts"
FROM = "info@evolutiongolf.co.uk"
BRAND, ALEX = "⛳ Evolution Golf", "Alex at Evolution Golf"

# ---------------- conditions ----------------
FS, ALL = {"type": "date", "operator": "flow-start"}, {"type": "date", "operator": "alltime"}


def last(n, unit="day"):
    return {"type": "date", "operator": "in-the-last", "unit": unit, "quantity": n}


def metric(mid, op, val, tf, filters=None):
    return {"type": "profile-metric", "metric_id": mid, "measurement": "count",
            "measurement_filter": {"type": "numeric", "operator": op, "value": val}, "timeframe_filter": tf, "metric_filters": filters}


def tier(op, value):
    return {"type": "profile-property", "property": "properties['MemberTier']", "filter": {"type": "string", "operator": op, "value": value}}


def all_of(*conds):
    return {"condition_groups": [{"conditions": [c]} for c in conds]}


def any_of(*conds):
    return {"condition_groups": [{"conditions": list(conds)}]}


NO_BOUNCE = metric("Y2WUPe", "equals", 0, last(30))

# ---------------- steps (Klaviyo API format) ----------------
def email(tid, key, name, subject, preview, nxt, sender=BRAND, smart=True):
    return {"temporary_id": tid, "type": "send-email", "links": {"next": nxt}, "data": {"status": "draft", "message": {
        "from_email": FROM, "from_label": sender, "reply_to_email": FROM, "subject_line": subject, "preview_text": preview,
        "template_ref": key, "smart_sending_enabled": smart, "transactional": False, "add_tracking_params": True, "name": name}}}


def sms(tid, name, body, nxt):
    return {"temporary_id": tid, "type": "send-sms", "links": {"next": nxt}, "data": {"status": "draft", "message": {
        "body": body, "name": name, "smart_sending_enabled": True, "transactional": False, "shorten_links": True,
        "add_org_prefix": False, "add_info_link": False, "add_opt_out_language": True, "sms_quiet_hours_enabled": True,
        "add_tracking_params": True}}}


def wait(tid, value, unit, nxt, at=None):
    data = {"unit": unit, "value": value, "secondary_value": 0, "timezone": "profile"}
    if at:
        data["delay_until_time"] = at
    return {"temporary_id": tid, "type": "time-delay", "links": {"next": nxt}, "data": data}


def split(tid, profile_filter, yes, no):
    return {"temporary_id": tid, "type": "conditional-split", "data": {"profile_filter": profile_filter},
            "links": {"next_if_true": yes, "next_if_false": no}}


# ---------------- packs ----------------
def templates(pid, emails, prefix, html_dir):
    out = []
    for e in emails:
        src = html_dir / f"{e['key']}.html"
        dest = OUT / "html" / pid / f"{e['key']}.html"
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(src.read_text())
        t = {"key": e["key"], "file": f"{pid}/{e['key']}.html", "template_name": f"{prefix} · {e['name']}",
             "name": e["name"], "subject": e["subject"], "preview": e["preview"], "when": e["timing"], "sender": e["sender"]}
        prev = html_dir / f"{e['key']}.preview.html"  # an example-basket version for the dashboard (never sent)
        if prev.exists():
            (OUT / "html" / pid / prev.name).write_text(prev.read_text())
            t["preview_file"] = f"{pid}/{prev.name}"
        out.append(t)
    return out


def add_photos(pack, emails, slots, rules):
    """Photo spots: a version of each email with the photo positions drawn in, plus the briefs for the dashboard."""
    hosted = json.loads(f1.HOSTED.read_text())
    live = {"logo": f1.b.LIVE["logo"], "roundel": f1.b.LIVE["roundel"], **f1.PHOTOS}
    by_key = {e["key"]: e for e in emails}
    used = []
    for t in pack["templates"]:
        e = by_key.get(t["key"], {})
        if not e.get("slots"):
            continue
        rel = f"{pack['id']}/{t['key']}.photos.html"
        (OUT / "html" / rel).write_text(e["fn"](f3.Ctx(live, "slots", True, hosted, live=True)))  # f3.Ctx: f1's plus conditional sections
        t["photos_file"], t["photos"] = rel, list(e["slots"])
        used += [k for k in e["slots"] if k not in used]
    pack["photo_briefs"] = [dict(key=k, **slots[k]) for k in used]
    pack["photo_rules"] = rules
    return pack


def meta(emails):
    return {e["key"]: e for e in emails}


def f1_pack():
    pid, m = "f1-welcome-v3", meta(f1web.EMAILS)
    hw = any_of(*[metric("WDFj3H", "greater-than-or-equal", 1, last(7),
                         [{"property": "Categories", "filter": {"type": "string", "operator": "contains", "value": c}}])
                  for c in ["Electric Trolleys", "GPS Electric Trolleys", "Remote Electric Trolleys", "Motocaddy Electric Golf Trolleys",
                            "Push Golf Trolleys", "Push & Electric Golf Trolleys", "Golf Trolleys", "Golf Clubs", "Drivers", "Fairway Woods",
                            "Hybrids & Utility Irons", "Wedges", "Putters", "All Approved Used Golf Clubs", "Approved Used Golf Clubs"]])
    E = lambda tid, key, nxt, sender=BRAND: email(tid, key, f"F1 {m[key]['name']}", m[key]["subject"], m[key]["preview"], nxt, sender)
    actions = [split("member", any_of({"type": "profile-property", "property": "properties['MemberTier']",
                                       "filter": {"type": "existence", "operator": "is-set"}}), None, "e1"),
               E("e1", "e1", "w1h"), wait("w1h", 1, "hours", "sms1"),
               sms("sms1", "F1 SMS 1 · Welcome", f1.SMS1, "w1d"), wait("w1d", 1, "days", "hw", at="09:30"),
               split("hw", hw, "e2h", "e2e")]
    for g in ("h", "e"):
        actions += [E("e2" + g, "e2" + g, "w2" + g), wait("w2" + g, 2, "days", "e3" + g, at="09:30"),
                    E("e3" + g, "e3", "w3" + g, ALEX), wait("w3" + g, 3, "days", "m4" + g, at="17:30"),
                    # E4 sells membership: skip anyone who joined during the flow
                    split("m4" + g, any_of({"type": "profile-property", "property": "properties['MemberTier']",
                                            "filter": {"type": "existence", "operator": "is-set"}}), None, "e4" + g),
                    E("e4" + g, "e4", None)]
    return pid, {
        "id": pid, "title": "F1 Welcome (v3, new look)",
        "summary": "New subscribers who haven't bought. Same flow as v2, in the new look "
                   "(editorial design, 7 Oct): serif headlines, thin rules, benefits tables, one button per email.",
        "replaces": "Once this is created, delete the earlier drafts “EG · F1 Welcome” (TQe2j4) and “EG · F1 Welcome v2” (STnrqk).",
        "outline": ["Starts: someone joins “1.0 Main Mailing List”. Leaves if they buy or start a checkout.",
                    "Members are skipped (they get F2).", "Email 1 straight away · text 1 an hour later",
                    "Next day 09:30: E2 Hardware if they looked at trolleys or clubs, otherwise E2 Everything else",
                    "2 days later 09:30: E3 from Alex · 3 days later 17:30: E4 Two ways to pay less"],
        "after": ["Set up the button test on Email 1 (Klaviyo can't add tests through its API): open Email 1 in the flow, choose "
                  "“Create A/B test”, set the new variation's content to the saved template “EG · F1 v3 · E1 · Welcome · Test B (brighter button)”, "
                  "split 50/50, pick the winner by click rate, and let it run until Klaviyo marks a winner.",
                  "Check the used-clubs line in E2 Hardware (“every set is checked before it goes on sale”) and edit if needed.",
                  "Send yourself a test of each email from the Klaviyo editor.",
                  "When happy, switch it on in Klaviyo and switch off “1. SM: Welcome Sequence”."],
        "split_labels": {"member": {"label": "Already a member?", "yes": "Member: leaves (gets F2)", "no": "Not a member"},
                         "hw": {"label": "Looked at trolleys, clubs or used clubs in the last 7 days", "yes": "Hardware", "no": "Everything else"},
                         "m4h": {"label": "Joined membership during the flow?", "yes": "Member: skips E4", "no": "Not a member"},
                         "m4e": {"label": "Joined membership during the flow?", "yes": "Member: skips E4", "no": "Not a member"}},
        "templates": templates(pid, f1web.EMAILS, "EG · F1 v3", ROOT / "design" / "f1web"),  # website design pack (9 Dec 2026)
        "flow": {"name": "EG · F1 Welcome v3", "definition": {
            "triggers": [{"type": "list", "id": "Tzck9t"}],
            "profile_filter": all_of(metric("T9sNn9", "equals", 0, ALL), metric("T9sNn9", "equals", 0, FS), NO_BOUNCE,
                                     metric("SwrKKw", "equals", 0, FS)),
            "entry_action_id": "member", "actions": actions}},
    }


def f2_packs():
    m = meta(f2.EMAILS)
    E = lambda tid, key, nxt, smart=True: email(tid, key, f"F2 {m[key]['name']}", m[key]["subject"], m[key]["preview"], nxt, smart=smart)
    still_free = any_of(tier("contains", "Free"))
    free = {
        "id": "f2-free", "title": "F2 Membership · Free",
        "summary": "New Free members: what Free gives them, then two honest emails about the £36 plan. If they upgrade, "
                   "they leave this flow and the Annual one picks them up.",
        "replaces": "Replaces “FLOW: Welcome - Evolution Free”. Switch that off when you switch this on (same starting segment).",
        "outline": ["Starts: someone joins your “Free TIer Members” segment.", "Day 0: You're in",
                    "Day 4, 09:30: the honest maths on £36 (only if still on Free)", "Day 12, 09:30: the plan in use (only if still on Free)"],
        "after": ["Send yourself a test of each email.", "Switch on in Klaviyo, and switch off “FLOW: Welcome - Evolution Free”."],
        "split_labels": {k: {"label": "Still on Free?", "yes": "Still Free", "no": "Upgraded: leaves (Annual flow takes over)"} for k in ("free1", "free2")},
        "templates": templates("f2-free", [m["fe1"], m["fe2"], m["fe3"]], "EG · F2 Free", ROOT / "design" / "f2"),
        "flow": {"name": "EG · F2 Membership · Free", "definition": {
            "triggers": [{"type": "segment", "id": "W3N8WF"}], "profile_filter": all_of(NO_BOUNCE), "entry_action_id": "fe1",
            "actions": [E("fe1", "fe1", "w4"), wait("w4", 4, "days", "free1", at="09:30"), split("free1", still_free, "fe2", None),
                        E("fe2", "fe2", "w8"), wait("w8", 8, "days", "free2", at="09:30"), split("free2", still_free, "fe3", None),
                        E("fe3", "fe3", None)]}},
    }
    annual = {
        "id": "f2-annual", "title": "F2 Membership · Annual (£36)",
        "summary": "New £36 annual members (tagged AnnualMember): welcome, member deals, first month, two months in, "
                   "a short monthly reminder that their 10% is ready, and the renewal reminder we promise in the welcome emails.",
        "replaces": "Replaces the old Club Access, Pro and Annual welcomes for new joiners (those old tiers aren't sold any more).",
        "outline": ["Starts: someone is tagged MemberTier = AnnualMember (a new segment, “EG · Members · Annual”, is created for this).",
                    "Leaves if they stop being an annual member.", "Day 0: welcome (always sends)", "Day 3, 09:30: member deals",
                    "Day 30, 09:30: first month", "Day 60, 09:30: two months in (this month's 10%, prize draw, daily deals)",
                    "Days 90 to 300, every 30 days: \"your 10% for this month is ready\"", "Day 335, 09:30: renewal reminder"],
        "after": ["Send yourself a test of each email.", "Switch on in Klaviyo."],
        "segments": [{"key": "annual", "name": "EG · Members · Annual", "definition": any_of(tier("equals", "AnnualMember"))}],
        "templates": templates("f2-annual", [m[k] for k in ("pe1", "pe2", "pe3", "pe4", "pem", "pe5")], "EG · F2 Annual", ROOT / "design" / "f2"),
        "flow": {"name": "EG · F2 Membership · Annual", "definition": {
            "triggers": [{"type": "segment", "ref": "annual"}], "profile_filter": all_of(NO_BOUNCE, tier("equals", "AnnualMember")),
            "entry_action_id": "pe1",
            "actions": [E("pe1", "pe1", "w3", smart=False), wait("w3", 3, "days", "pe2", at="09:30"), E("pe2", "pe2", "w27"),
                        wait("w27", 27, "days", "pe3", at="09:30"), E("pe3", "pe3", "w30"), wait("w30", 30, "days", "pe4", at="09:30"),
                        E("pe4", "pe4", "wm1")]
            # Months 3 to 10: the monthly 10% reminder every 30 days (days 90 to 300), then the renewal reminder at day 335.
            + [x for i in range(1, 9) for x in (
                wait(f"wm{i}", 30, "days", f"pm{i}", at="09:30"),
                email(f"pm{i}", "pem", f"F2 Annual · Monthly 10% reminder · month {i + 2}", m["pem"]["subject"], m["pem"]["preview"],
                      f"wm{i + 1}" if i < 8 else "w35"))]
            + [wait("w35", 35, "days", "pe5", at="09:30"), E("pe5", "pe5", None)]}},
    }
    return [("f2-free", free), ("f2-annual", annual)]


def f3_pack():
    pid, m = "f3-checkout", meta(f3web.EMAILS)
    E = lambda tid, key, nxt, sender=BRAND: email(tid, key, f"F3 {m[key]['name']}", m[key]["subject"], m[key]["preview"], nxt, sender)
    annual = all_of(tier("equals", "AnnualMember"))
    big = all_of(metric("SwrKKw", "greater-than-or-equal", 1, last(1),
                        [{"property": "$value", "filter": {"type": "numeric", "operator": "greater-than-or-equal", "value": 300}}]))
    S = lambda tid, nxt: sms(tid, "F3 SMS 1 · Basket still saved", f3.SMS1, nxt)
    actions = [wait("w1h", 1, "hours", "mem"), split("mem", annual, "e1m", "big"),
               # Annual members
               E("e1m", "e1m", "m1"), wait("m1", 1, "days", "e2m", at="09:30"), E("e2m", "e2m", "m2"),
               wait("m2", 1, "days", "smsm", at="18:00"), S("smsm", None),
               # Non-members by basket value
               split("big", big, "e1hi", "e1lo"),
               E("e1hi", "e1hi", "h1"), wait("h1", 1, "days", "e2hi", at="09:30"), E("e2hi", "e2hi", "h2"),
               wait("h2", 1, "days", "smsh", at="18:00"), S("smsh", "h3"), wait("h3", 1, "days", "e3h", at="09:30"),
               E("e3h", "e3h", None, ALEX),
               E("e1lo", "e1lo", "l1"), wait("l1", 1, "days", "e2lo", at="09:30"), E("e2lo", "e2lo", "l2"),
               wait("l2", 1, "days", "smsl", at="18:00"), S("smsl", "l3"), wait("l3", 1, "days", "e3lo", at="17:30"),
               E("e3lo", "e3lo", None)]
    return pid, {
        "id": pid, "title": "F3 Checkout abandonment",
        "summary": "Anyone who starts a checkout worth £30 or more and doesn't order. Annual members are reminded their 10% can go on it; "
                   "non-members with £300+ baskets are offered 10% off this order through membership; under £300, the Free membership's "
                   "5% off everything. Trolley and club advice shows only when the basket has them. No discount codes.",
        "replaces": "Replaces the live checkout flow and the September test draft “EG · F3 Checkout abandonment · Trolleys” (UXsJ3d), "
                    "which you can delete once this is created.",
        "outline": ["Starts: Checkout Started worth £30 or more. Leaves the moment they order.",
                    "1 hour later, three paths: annual members · non-members with a £300+ basket · non-members under £300",
                    "Each path: E1 at 1 hour · E2 next day 09:30 · text day 2 18:00",
                    "Then E3 on day 3: from Alex for £300+ baskets (09:30), a last nudge under £300 (17:30). Members stop after the text."],
        "after": ["Set re-entry to 7 days in the flow settings (the API can't), so someone who abandons twice in a week isn't emailed twice.",
                  "Send yourself tests with a trolley basket, a clubs basket and a small basket, to see the right sections show.",
                  "When happy, switch it on and switch off the live checkout flow."],
        "split_labels": {"mem": {"label": "Annual member?", "yes": "Annual member", "no": "Not an annual member"},
                         "big": {"label": "Basket £300 or more?", "yes": "£300+", "no": "Under £300"}},
        "templates": templates(pid, f3web.EMAILS, "EG · F3", ROOT / "design" / "f3web"),
        "flow": {"name": "EG · F3 Checkout abandonment", "definition": {
            "triggers": [{"type": "metric", "id": "SwrKKw", "trigger_filter": {"condition_groups": [{"conditions": [
                {"type": "metric-property", "metric_id": "SwrKKw", "field": "$value",
                 "filter": {"type": "numeric", "operator": "greater-than-or-equal", "value": 30}}]}]}}],
            "profile_filter": all_of(metric("T9sNn9", "equals", 0, FS), NO_BOUNCE),
            "entry_action_id": "w1h", "actions": actions}},
    }


def f4_pack():
    """F4 Cart abandonment (8 Dec 2026). Built for Evoflows only (Klaviyo ends Dec 2026): the Klaviyo-shaped definition below is the
    record of the logic for the Drafts page; the engine's flow is klaviyo/evoflows.py f4_flow()."""
    pid, m = "f4-cart", meta(f4web.EMAILS)
    E = lambda tid, key, nxt: email(tid, key, f"F4 {m[key]['name']}", m[key]["subject"], m[key]["preview"], nxt)
    annual = all_of(tier("equals", "AnnualMember"))
    big = {"condition_groups": [{"conditions": [{"type": "profile-property", "property": "event.$value",
                                                  "filter": {"type": "numeric", "operator": "greater-than-or-equal", "value": 300}}]}]}
    actions = [split("mem", annual, "w1m", "w1"),
               wait("w1m", 1, "hours", "e1m"), E("e1m", "e1m", "m1"), wait("m1", 1, "days", "e2m", at="09:30"), E("e2m", "e2m", None),
               wait("w1", 1, "hours", "big"), split("big", big, "e1hi", "e1lo"),
               E("e1hi", "e1hi", "d1b"), wait("d1b", 1, "days", "e2hi", at="09:30"), E("e2hi", "e2hi", None),
               E("e1lo", "e1lo", "d1s"), wait("d1s", 1, "days", "e2lo", at="09:30"), E("e2lo", "e2lo", None)]
    return pid, {
        "id": pid, "title": "F4 Cart abandonment", "evoflows_only": True,
        "summary": "Anyone who adds £30 or more to their basket and doesn't start a checkout. Email 1 is a plain reminder (3 hours for "
                   "trolleys and clubs, 1 hour for everything else). Email 2 next morning is the membership route, as in F3: annual "
                   "members' 10%, join-and-save 10% on £300+ baskets, the Free membership's 5% under £300. Trolley and club advice "
                   "shows only when the basket has them. No discount codes.",
        "replaces": "Replaces nothing that's live: Klaviyo's cart flows are off. Needs Evoflows' cart tracking (phase 2), which waits "
                    "on the cookie pop-up fix.",
        "outline": ["Starts: something worth £30 or more added to the basket, no checkout started. Leaves on starting a checkout "
                    "(F3 takes over) or ordering.",
                    "Email 1: 3 hours later for trolleys, clubs and used clubs; 1 hour for everything else",
                    "Email 2: next day 09:30, three versions: annual members · £300+ basket · under £300"],
        "after": ["Luke: cart events on Evoflows (cart_updated) with the basket items, total and a link that rebuilds the basket.",
                  "Send yourself tests with a trolley basket, a clubs basket and a small basket.",
                  "Agree the hour with Luke; he switches it on."],
        "split_labels": {"mem": {"label": "Annual member?", "yes": "Annual member", "no": "Not an annual member"},
                         "big": {"label": "Basket £300 or more?", "yes": "£300+", "no": "Under £300"}},
        "templates": templates(pid, f4web.EMAILS, "EG · F4", ROOT / "design" / "f4web"),  # website design pack (10 Dec 2026)
        "flow": {"name": "EG · F4 Cart abandonment", "definition": {
            "triggers": [{"type": "metric", "id": "ADDED_TO_CART", "trigger_filter": None}],
            "profile_filter": all_of(NO_BOUNCE), "entry_action_id": "mem", "actions": actions}},
    }


def f8_pack():
    """F8 Order confirmation (8 Dec 2026), Evoflows only. Transactional: every web order, no consent filter, no unsubscribe link."""
    pid, m = "f8-order-confirmation", meta(f8.EMAILS)
    return pid, {
        "id": pid, "title": "F8 Order confirmation", "evoflows_only": True,
        "summary": "Every web order gets this straight away: the order number, what they bought (with customisations), subtotal, "
                   "delivery, total and VAT, a View your order button, addresses and payment, then what happens next and returns, "
                   "taken from the shop's own shipping and returns policies. Transactional, so it goes whatever their marketing consent; "
                   "the only marketing is one Join free line for non-members.",
        "replaces": "Replaces Klaviyo's live “Order Confirmation - Standard”. Switch that off in the same hour this goes on, so nobody gets two.",
        "outline": ["Starts: an order placed on the website. Every order, no waits, no filters.",
                    "One email: Order #… confirmed"],
        "after": ["Luke: the order fields this email reads, and a transactional send (no consent check, no unsubscribe link, no quiet hours).",
                  "Check whether Shopify's own order confirmation is on. If it is, customers already get two; decide which to keep.",
                  "Place a test order and check one confirmation arrives with the right items, totals and address."],
        "templates": templates(pid, f8web.EMAILS, "EG · F8", ROOT / "design" / "f8web"),  # website design pack (9 Dec 2026)
        "flow": {"name": "EG · F8 Order confirmation", "definition": {
            "triggers": [{"type": "metric", "id": "PLACED_ORDER", "trigger_filter": None}],
            "profile_filter": None, "entry_action_id": "e1",
            "actions": [email("e1", "e1", "F8 Order confirmation", m["e1"]["subject"], m["e1"]["preview"], None, smart=False)]}},
    }


def f9_pack():
    pid, m = "f9-after-delivery-v3", meta(f9web.EMAILS)
    E = lambda tid, key, nxt, sender=BRAND: email(tid, key, f"F9 {m[key]['name']}", m[key]["subject"], m[key]["preview"], nxt, sender)
    col = lambda names, days: any_of(*[metric("WJizp7", "greater-than-or-equal", 1, last(days),
                                              [{"property": "Collections", "filter": {"type": "string", "operator": "contains", "value": c}}]) for c in names])
    hardware, trolley = col(f3.HARDWARE, 4), col(f3.TROLLEYS, 14)
    member = any_of({"type": "profile-property", "property": "properties['MemberTier']", "filter": {"type": "existence", "operator": "is-set"}})
    ordered = lambda days: all_of(metric("T9sNn9", "greater-than-or-equal", 1, last(days)))
    A = []

    def review_h(tag, base_trolley, base_clubs):
        """Split trolley / clubs for the Hardware review: waits are from where the branch stands."""
        A.extend([split(f"t{tag}", trolley, f"wt{tag}", f"wc{tag}"),
                  wait(f"wt{tag}", base_trolley, "days", f"rt{tag}", at="09:30"), E(f"rt{tag}", "rvh", None, ALEX),
                  wait(f"wc{tag}", base_clubs, "days", f"rc{tag}", at="09:30"), E(f"rc{tag}", "rvh", None, ALEX)])
        return f"t{tag}"

    A += [wait("w3", 3, "days", "hw", at="09:30"), split("hw", hardware, "hm", "em")]
    # Hardware: members / non-members with a recent order (credit offer) / non-members with an older order
    A += [split("hm", member, "h1m", "hr"), split("hr", ordered(10), "h1o", "h1n")]
    for tag, key in (("m", "e1hn"), ("n", "e1hn")):
        A += [E(f"h1{tag}", key, f"h4{tag}"), wait(f"h4{tag}", 4, "days", f"h2{tag}", at="17:30"),
              E(f"h2{tag}", "e2h", f"th{tag}")]
        review_h(f"h{tag}", 10, 24)
    A += [E("h1o", "e1h", "h4o"), wait("h4o", 4, "days", "h2o", at="17:30"), E("h2o", "e2h", "h3o"),
          wait("h3o", 3, "days", "hro", at="09:30"), split("hro", ordered(12), "hrm", "tho"),
          # v2: someone who joined since Email 1 skips the reminder (branches can't rejoin, so their review steps are repeated)
          split("hrm", member, "thm2", "remh"), E("remh", "rem", "thr2")]
    review_h("ho", 7, 21)
    review_h("hm2", 7, 21)
    review_h("hr2", 7, 21)
    # Everything else
    A += [split("em", member, "e1m", "er"), split("er", ordered(10), "e1o", "e1n"),
          E("e1m", "e1en", "ewm"), wait("ewm", 10, "days", "rvm", at="09:30"), E("rvm", "rve", None, ALEX),
          E("e1n", "e1en", "ewn"), wait("ewn", 10, "days", "rvn", at="09:30"), E("rvn", "rve", None, ALEX),
          E("e1o", "e1e", "ew7"), wait("ew7", 7, "days", "ero", at="09:30"), split("ero", ordered(12), "erm", "ew3"),
          split("erm", member, "ew3m", "reme"), wait("ew3m", 3, "days", "rvm2", at="09:30"), E("rvm2", "rve", None, ALEX),
          E("reme", "rem", "ew3r"), wait("ew3r", 3, "days", "rvr", at="09:30"), E("rvr", "rve", None, ALEX),
          wait("ew3", 3, "days", "rvo", at="09:30"), E("rvo", "rve", None, ALEX)]
    return pid, {
        "id": pid, "title": "F9 After delivery + review v3",
        "summary": "Online orders, 3 days after dispatch: setting up and looking after what they bought (trolley and club sections switch on "
                   "per order), the membership credit offer for non-members (10% of the order back as store credit if they join within 14 days), "
                   "then an honest review request from Alex. No codes.",
        "replaces": "Replaces the F9 v2 draft “EG · F9 After delivery + review v2” (WaPWdB): delete that once this is created. Also replaces “NEW: Post-Fulfillment”: set that to Manual when you switch this on.",
        "outline": ["Starts: Fulfilled Order, online only (till sales left out). 3 days later, 09:30.",
                    "Hardware (trolley, club or used club) or Everything else, by what was ordered",
                    "Members · non-members who ordered in the last 10 days (credit offer) · non-members with older orders (no offer)",
                    "Hardware: E1 set-up · 4 days later E2 care + accessories · reminder at day 10 (offer path, order still inside 14 days) · "
                    "review about 2 weeks after delivery for trolleys, about 4 weeks for clubs",
                    "Everything else: E1 thanks · reminder at day 10 (offer path) · review about 10 days after delivery"],
        "after": ["Set re-entry to 30 days in the flow settings (the API can't), so a customer with two orders in a month gets one set.",
                  "Delete the F9 v2 draft “EG · F9 After delivery + review v2” (WaPWdB).",
                  "Remember the credit: when a non-member joins within 14 days of an order, your team adds 10% of that order as store credit.",
                  "Send yourself tests with a Motocaddy order, a PowaKaddy order and a clubs order, to check the right sections and links show.",
                  "When happy, switch it on and set “NEW: Post-Fulfillment” to Manual."],
        "split_labels": {"hw": {"label": "Order has a trolley, club or used club", "yes": "Hardware", "no": "Everything else"},
                         **{k: {"label": "Member (Free or annual)?", "yes": "Member", "no": "Not a member"} for k in ("hm", "em")},
                         **{k: {"label": "Ordered in the last 10 days?", "yes": "Credit offer", "no": "Older order: no offer"} for k in ("hr", "er")},
                         **{k: {"label": "Order still inside the 14 days?", "yes": "Check they haven't joined", "no": "Skip it"} for k in ("hro", "ero")},
                         **{k: {"label": "Joined since Email 1?", "yes": "Member now: skip the reminder", "no": "Send the reminder"} for k in ("hrm", "erm")},
                         **{f"t{t}": {"label": "Order has a trolley?", "yes": "Trolley: review at ~2 weeks", "no": "Clubs: review at ~4 weeks"}
                            for t in ("hm", "hn", "ho", "hm2", "hr2")}},
        "templates": templates(pid, f9web.EMAILS, "EG · F9 v3", ROOT / "design" / "f9web"),
        "flow": {"name": "EG · F9 After delivery + review v3", "definition": {
            "triggers": [{"type": "metric", "id": "WJizp7", "trigger_filter": {"condition_groups": [{"conditions": [
                {"type": "metric-property", "metric_id": "WJizp7", "field": "Source Name",
                 "filter": {"type": "string", "operator": "not-equals", "value": "pos"}}]}]}}],
            "profile_filter": all_of(NO_BOUNCE), "entry_action_id": "w3", "actions": A}},
    }


def f12_pack():
    pid, m = "f12-winback", meta(f12.EMAILS)
    E = lambda tid, key, nxt, sender=BRAND: email(tid, key, f"F12 {m[key]['name']}", m[key]["subject"], m[key]["preview"], nxt, sender)
    engaged = any_of(metric("ULCbbQ", "greater-than-or-equal", 1, last(180)), metric("URfrxe", "greater-than-or-equal", 1, last(180)))
    # Batch 1 of 3 (last order 120 to 180 days ago). Layton widens the 180 to 270, then 365, in Klaviyo a week apart.
    lapsed = {"condition_groups": [{"conditions": [metric("T9sNn9", "greater-than-or-equal", 1, last(180))]},
                                   {"conditions": [metric("T9sNn9", "equals", 0, last(120))]},
                                   engaged["condition_groups"][0], {"conditions": [NO_BOUNCE]}]}
    member = any_of({"type": "profile-property", "property": "properties['MemberTier']", "filter": {"type": "existence", "operator": "is-set"}})
    hardware = any_of(*[metric("T9sNn9", "greater-than-or-equal", 1, ALL,
                               [{"property": "Collections", "filter": {"type": "string", "operator": "contains", "value": c}}]) for c in f3.HARDWARE])
    A = [split("mem", member, None, "hw"), split("hw", hardware, "e1h", "e1")]
    for k in ("e1h", "e1"):
        A += [E(k, k, f"w10{k}"), wait(f"w10{k}", 10, "days", f"e2{k}", at="17:30"), E(f"e2{k}", "e2", f"w14{k}", ALEX),
              wait(f"w14{k}", 14, "days", f"e3{k}", at="09:30"), E(f"e3{k}", "e3", None)]
    return pid, {
        "id": pid, "title": "F12 Winback",
        "summary": "Customers whose last order was 120+ days ago and who still read our emails, but aren't members (Free or annual). "
                   "The sale, membership and daily deals; a friendly note from Alex; a short last email. Past trolley and club buyers "
                   "also get a 'still going strong?' line. No codes.",
        "replaces": "Replaces the old winback flow if one is live: switch it off when you switch this on.",
        "outline": ["Starts: someone joins the new segment “EG · Winback · lapsed customers” (created for this). Leaves the moment they order.",
                    "Members (Free or annual) leave at the first step.",
                    "Day 0: E1 what's changed (past trolley or club buyers get the version with the 'still going strong?' line)",
                    "Day 10, 17:30: E2 a note from Alex", "Day 24, 09:30: E3 the last one for a while"],
        "after": ["Send yourself a test of each email.",
                  "Week 1: switch the flow on, then use “Add past profiles” in the flow's trigger so people already in the segment (last order 120 "
                  "to 180 days ago) get it too. From then on, people join daily as they reach 120 days.",
                  "Week 2: edit the segment in Klaviyo and change “in the last 180 days” to 270. The newly included people start the flow automatically.",
                  "Week 3: change it to 365.",
                  "Don't start a batch in December or January.",
                  "Note: Klaviyo only lets someone through a segment-triggered flow once, so nobody gets this twice."],
        "segments": [{"key": "lapsed", "name": "EG · Winback · lapsed customers", "definition": lapsed}],
        "split_labels": {"mem": {"label": "Member (Free or annual)?", "yes": "Member: leaves", "no": "Not a member"},
                         "hw": {"label": "Ever bought a trolley, club or used club?", "yes": "Hardware version", "no": "Everyone else"}},
        "templates": templates(pid, f12.EMAILS, "EG · F12", ROOT / "design" / "f12"),
        "flow": {"name": "EG · F12 Winback", "definition": {
            "triggers": [{"type": "segment", "ref": "lapsed"}], "profile_filter": all_of(metric("T9sNn9", "equals", 0, FS), NO_BOUNCE),
            "entry_action_id": "mem", "actions": A}},
    }


def f13_pack():
    pid, m = "f13-sunset", meta(f13.EMAILS)
    E = lambda tid, key, nxt, sender=BRAND: email(tid, key, f"F13 {m[key]['name']}", m[key]["subject"], m[key]["preview"], nxt, sender)
    candidates = all_of(metric("Wz44Gj", "greater-than-or-equal", 8, ALL), metric("ULCbbQ", "equals", 0, last(150)),
                        metric("URfrxe", "equals", 0, last(150)), metric("T9sNn9", "equals", 0, last(180)))
    member = any_of({"type": "profile-property", "property": "properties['MemberTier']", "filter": {"type": "existence", "operator": "is-set"}})
    # Same shape as the update-profile steps in the account's live flows (read 8 Oct 2026). A property no profile has yet needs
    # "create" ("update" was refused: "Invalid profile operation"), as in the live welcome flow's InWelcomeSequence step.
    mark = {"temporary_id": "mark", "type": "update-profile", "links": {"next": None}, "data": {"profile_operations": [
        {"operator": "create", "property_type": "string", "property_key": "properties['sunset_status']", "property_value": "suppress"}]}}
    A = [split("mem", member, None, "e1"), E("e1", "e1", "w10"), wait("w10", 10, "days", "e2", at="17:30"), E("e2", "e2", "w7", ALEX),
         wait("w7", 7, "days", "mark", at="09:30"), mark]
    return pid, {
        "id": pid, "title": "F13 Sunset",
        "summary": "People who've had 8+ emails but haven't opened or clicked in 150 days or ordered in 180 (members never). One polite "
                   "'still want these?', one last note from Alex; no click and they're marked to stop getting marketing emails. "
                   "Protects where all our other emails land. No offers.",
        "replaces": "New: nothing to switch off.",
        "outline": ["Starts: someone joins the new segment “EG · Sunset · candidates” (created for this). Any click or order and they leave.",
                    "Members (Free or annual) leave at the first step.",
                    "Day 0: E1 still want to hear from us?", "Day 10, 17:30: E2 the last one, from Alex",
                    "Day 17, 09:30: marked sunset_status = suppress (the “to suppress” segment is made from this; see after-steps)"],
        "after": ["Check the size of “EG · Sunset · candidates” and look at 20 profiles by hand: no members, no recent buyers.",
                  "About 17 days after switching on (once the first people have been marked), create the segment “EG · Sunset · to suppress”: "
                  "Properties about someone → sunset_status equals suppress. Klaviyo won't allow it before anyone has that property. Or ask me and I'll add it to the app.",
                  "Then exclude that segment from campaigns (“Don't send to”, or your usual campaign segment) and add “not in EG · Sunset · to suppress” "
                  "to the flow filters of your live marketing flows.",
                  "Send yourself a test of each email.",
                  "Switch on, then use “Add past profiles” for the backlog. If the segment is over about 2,000 people, ask me for steps to add it in chunks.",
                  "Don't start it in the two weeks before Black Friday or Christmas.",
                  "Optional, to lower your Klaviyo bill: every few months, export “EG · Sunset · to suppress” and bulk-suppress it (Manage → Suppress)."],
        # "EG · Sunset · to suppress" (sunset_status equals suppress) can't be created yet: Klaviyo refuses a segment on a property
        # no profile has (400, 8 Oct 2026). It's made once the first people reach day 17 (after-steps).
        "segments": [{"key": "candidates", "name": "EG · Sunset · candidates", "definition": candidates}],
        "split_labels": {"mem": {"label": "Member (Free or annual)?", "yes": "Member: leaves", "no": "Not a member"}},
        "templates": templates(pid, f13.EMAILS, "EG · F13", ROOT / "design" / "f13"),
        "flow": {"name": "EG · F13 Sunset", "definition": {
            "triggers": [{"type": "segment", "ref": "candidates"}],
            "profile_filter": all_of(metric("T9sNn9", "equals", 0, FS), metric("URfrxe", "equals", 0, FS)),
            "entry_action_id": "mem", "actions": A}},
    }


def f6_pack():
    pid, m = "f6-back-in-stock", meta(f6.EMAILS)
    # Klaviyo's back-in-stock flows start from "Subscribed to Back in Stock" and wait with a back-in-stock delay step until that
    # variant is restocked (Klaviyo's own setting decides the threshold and how many people are told).
    A = [{"temporary_id": "bis", "type": "back-in-stock-delay", "links": {"next": "e1"}},  # takes no "data" (Klaviyo 400, 9 Oct)
         email("e1", "e1", f"F6 {m['e1']['name']}", m["e1"]["subject"], m["e1"]["preview"], "w4h", smart=False),
         wait("w4h", 4, "hours", "clk"),
         split("clk", all_of(metric("URfrxe", "equals", 0, FS)), "sms", None),
         sms("sms", "F6 SMS 1 · Back in stock", f6.SMS1, None)]
    return pid, {
        "id": pid, "title": "F6 Back in stock",
        "summary": "People who tap “Email me when it's back” on a sold-out product or size. The moment that exact variant is back: one "
                   "plain email with their product. A text 4 hours later only if they haven't clicked and have agreed to texts. No codes.",
        "replaces": "New. Replaces the Notify Me app (switch its theme embed off when the Klaviyo button goes live).",
        "outline": ["Starts: Subscribed to Back in Stock (Klaviyo's button on sold-out products).",
                    "Waits until that exact size or variant is back in stock.",
                    "Email 1 straight away (Smart Sending off: they asked for it)",
                    "4 hours later: a text, only if they haven't clicked and can receive texts"],
        "after": ["Only switch on once the back-in-stock button is live (section 8 of the checklist with Luke).",
                  "Test: set a test variant to 0 stock, sign up with a test email, restock to 1. Check the email arrives with the right "
                  "product name, size, photo, price and link, then tell Claude so the event fields can be checked.",
                  "Klaviyo back-in-stock settings: notify when stock is 1 or more; notify everyone waiting."],
        "split_labels": {"clk": {"label": "Haven't clicked Email 1?", "yes": "Send the text", "no": "Clicked: done"}},
        "templates": templates(pid, f6.EMAILS, "EG · F6", ROOT / "design" / "f6"),
        "flow": {"name": "EG · F6 Back in stock", "definition": {
            "triggers": [{"type": "metric", "id": "UiRDfZ"}], "profile_filter": all_of(NO_BOUNCE),
            "entry_action_id": "bis", "actions": A}},
    }


def check(pk):
    acts = {a["temporary_id"]: a for a in pk["flow"]["definition"]["actions"]}
    keys = {t["key"] for t in pk["templates"]}
    assert pk["flow"]["name"].startswith("EG ·")
    assert pk["flow"]["definition"]["entry_action_id"] in acts
    for a in acts.values():
        for nxt in (a.get("links") or {}).values():
            assert nxt is None or nxt in acts, (pk["id"], nxt)
        ref = ((a.get("data") or {}).get("message") or {}).get("template_ref")
        assert ref is None or ref in keys, (pk["id"], ref)


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    packs = [f1_pack(), *f2_packs(), f3_pack(), f9_pack(), f12_pack(), f13_pack(), f6_pack()]
    add_photos(packs[0][1], f1web.EMAILS, f1.SLOTS, f1.PHOTO_RULES)  # no photo spots in the new design
    for _, pk in packs[1:3]:
        add_photos(pk, f2.EMAILS, f1.SLOTS, f1.PHOTO_RULES)
    add_photos(packs[4][1], f9web.EMAILS, f1.SLOTS, f1.PHOTO_RULES)  # no photo spots in the new design
    packs += [f4_pack(), f8_pack()]
    for pid, pk in packs:
        check(pk)
        (OUT / f"{pid}.json").write_text(json.dumps(pk, indent=1, ensure_ascii=False))
        print(pid, len(pk["templates"]), "emails", len(pk["flow"]["definition"]["actions"]), "steps")
