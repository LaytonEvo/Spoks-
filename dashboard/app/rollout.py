"""Layton-approved design roll-outs to existing emails, as drafts (never published here).

A roll-out is a file in rollouts/: {email key: [[old block, new block], ...]}, cut from the approved builds before and after
the design change (tokenised). Each email gets a new draft built on its open draft (else what is live), so pending
fixes are kept: every old block must appear exactly once, else that email is skipped and reported. The drafts appear with the
agents' fixes, where Layton publishes them.
"""
import json
import pathlib
import re

from . import evoflows, builder, design

DIR = pathlib.Path(__file__).resolve().parent / "rollouts"
ROLLOUTS = {"members_b": "Members section Option B (Layton, 23 Nov 2026): small card badge, button after the lede, benefits grid",
            "f3_electric": "Trolley checks: the battery 'Range' check only for electric trolleys; push trolleys see Boot and Hills as 1-2 (Layton, 23 Nov 2026)"}


def _start(key):
    """What the next draft builds on: the open (draft/approved) version if there is one, since it carries changes waiting to be
    published (a theme publish republishes the live version but leaves open drafts open), else what's live."""
    rec = builder._load(key)
    open_ = [v for v in rec["versions"] if v["status"] in ("draft", "approved")]
    if not open_:
        return builder.live(key)
    d = max(open_, key=lambda v: v["n"])
    # a real publish after the draft (not a theme republish, which copies the live version) makes the draft out of date
    later = [v for v in rec["versions"] if v["n"] > d["n"] and v.get("published_by") and not (v.get("note") or "").startswith("brand theme")]
    return builder.live(key) if later else d


SEG = re.compile(r"(<[^>]+>|\{\{.*?\}\})", re.S)


def _carry(ht, old, new):
    """The email's block that has old's exact layout (words may differ), and new with the same word edits applied.
    Returns (block now in the email, new block with edits, [(was, now)], [edits that couldn't be placed]) or None."""
    if ht.count(old) == 1:
        return old, new, [], []
    cands = [b for b in builder.split(ht)[1] if builder._tags(builder.unwrap(b)[0]) == builder._tags(old)
             and builder.tokens(builder.unwrap(b)[0]) == builder.tokens(old)]
    if len(cands) != 1:
        return None
    cur = builder.unwrap(cands[0])[0]
    a, b = SEG.split(old), SEG.split(cur)
    if len(a) != len(b):
        return None
    edits = [(x, y) for x, y in zip(a, b) if x != y]
    out, lost = new, []
    for was, now in edits:
        if out.count(was) == 1:
            out = out.replace(was, now, 1)
        else:
            lost.append((was, now))
    return cur, out, edits, lost


def plan(name):
    if name not in ROLLOUTS:
        raise KeyError(name)
    pairs = json.loads((DIR / f"{name}.json").read_text())
    out = []
    for key, ps in pairs.items():
        v = _start(key)
        ht = builder._ht(v)
        done = all(ht.count(new) == 1 for _, new in ps)
        res = [_carry(ht, old, new) for old, new in ps]
        ok = not done and all(r and not r[3] for r in res)
        out.append({"key": key, "based_on": v.get("n", 0), "based_status": v.get("status"), "already": done, "ok": ok,
                    "carried": [e for r in res if r for e in r[2]], "not_placed": [e for r in res if r for e in r[3]],
                    "unmatched": sum(1 for r in res if not r)})
    return out


def apply(name, who):
    from . import agents
    pairs = json.loads((DIR / f"{name}.json").read_text())
    res = []
    for row in plan(name):
        if not row["ok"]:
            res.append({**row, "result": "skipped: already done" if row["already"] else "skipped: couldn't place every edit, do it by hand"})
            continue
        key = row["key"]
        v = _start(key)
        ht = builder._ht(v)
        for old, new in pairs[key]:
            cur, new2, _, _ = _carry(ht, old, new)
            assert ht.count(cur) == 1
            ht = ht.replace(cur, new2, 1)
        overrides = v.get("overrides") or {}
        html = design.render(ht, design.merge(design.brand(), overrides))
        with builder._lock:
            rec = builder._load(key)
            n = max([x["n"] for x in rec["versions"]] + [0]) + 1
            for x in rec["versions"]:
                if x["status"] in ("draft", "approved"):
                    x["status"] = "replaced"
            rec["versions"].append({"n": n, "status": "draft", "subject": v["subject"], "preview_text": v["preview_text"],
                                    "from_name": v["from_name"], "html_t": ht, "overrides": overrides, "html": html, "by": who,
                                    "at": builder._now(), "note": ROLLOUTS[name][:300]})
            builder._save(key, rec)
        c = builder.checks(html, v["subject"], key)
        kept = f" Built on v{row['based_on']} ({row['based_status']}), so its changes are included." if row["based_on"] else ""
        agents._record(key, [{"id": f"rollout:{name}:{key}", "detail": ROLLOUTS[name]}], "drafted", who,
                       (f"Draft v{n} saved.{kept} " + " ".join(c["warnings"] + c["errors"]))[:500], n,
                       [{"before": "", "text": ROLLOUTS[name]}])
        res.append({**row, "result": f"drafted v{n}", "warnings": c["warnings"] + c["errors"]})
    agents.qa_soon(f"roll-out {name}")
    return res


def correct(key, pairs, note, who):
    """The reviewer's word corrections to an email's open draft (e.g. undoing a fixer edit that broke a ruling), as a new
    draft for Layton to publish. Each 'now' text must appear exactly once; personalisation and layout can't change."""
    import html as htmllib
    from . import agents
    v = _start(key)
    ht = builder._ht(v)
    before_tokens = builder.tokens(ht)
    done = []
    subject, preview = v["subject"], v["preview_text"]
    for pair in pairs:
        # (now, was) must match exactly once; (now, was, "all") replaces every occurrence (e.g. a benefit named in the
        # table and again in the icon row), still words only
        now, was, every = pair[0], pair[1], len(pair) > 2 and pair[2] == "all"
        # the inbox preview text also lives in the hidden preheader, so a pair may match in both
        in_meta = now in subject or now in preview
        subject, preview = subject.replace(now, was), preview.replace(now, was)
        hits = [x for x in dict.fromkeys([now, htmllib.escape(now, quote=False)]) if (ht.count(x) >= 1 if every else ht.count(x) == 1)]
        if not hits and not in_meta:
            raise ValueError(f"{key}: “{now[:60]}” isn't in the draft exactly once ({ht.count(now)} times).")
        if hits:
            ht = ht.replace(hits[0], htmllib.escape(was, quote=False) if hits[0] != now else was, -1 if every else 1)
        done.append({"before": now, "text": was})
    if builder.tokens(ht) != before_tokens or builder._tags(ht) != builder._tags(builder._ht(v)):
        raise ValueError(f"{key}: a correction touched layout or personalisation.")
    overrides = v.get("overrides") or {}
    html = design.render(ht, design.merge(design.brand(), overrides))
    with builder._lock:
        rec = builder._load(key)
        n = max([x["n"] for x in rec["versions"]] + [0]) + 1
        for x in rec["versions"]:
            if x["status"] in ("draft", "approved"):
                x["status"] = "replaced"
        rec["versions"].append({"n": n, "status": "draft", "subject": subject, "preview_text": preview,
                                "from_name": v["from_name"], "html_t": ht, "overrides": overrides, "html": html, "by": who,
                                "at": builder._now(), "note": f"Reviewer correction: {note}"[:300]})
        builder._save(key, rec)
    c = builder.checks(html, subject, key)
    agents._record(key, [{"id": f"correction:{key}:{n}", "detail": f"Reviewer correction: {note}"}], "drafted", who,
                   (f"Draft v{n} saved, built on v{v.get('n', 0)}. " + " ".join(c["errors"] + c["warnings"]))[:500], n, done)
    return {"key": key, "n": n, "based_on": v.get("n", 0), "edits": done, "errors": c["errors"], "warnings": c["warnings"]}


REBUILDS = {"f2_renewal": (["f2_pe5"], "F2 Annual renewal reminder (Luke, 8 Dec 2026): the actual renewal date, and 'ends on … renew to "
                                       "keep it' for old one-off plans"),
            "f3_clarity": (["f3_e1m", "f3_e2m", "f3_e1hi", "f3_e2hi", "f3_e3h", "f3_e1lo", "f3_e2lo", "f3_e3lo"],
                           "F3 clarity rewrite (Layton, 4 Dec 2026): Back to my basket is the one button; membership as one panel under it"),
            "f2_web": (["f2_fe1", "f2_fe2", "f2_fe3", "f2_pe1", "f2_pe2", "f2_pe3", "f2_pe4", "f2_pem", "f2_pe5"],
                       "F2 in the website design pack (Layton, 9 Dec 2026): new look, full-width green band (option 4), plan facts "
                       "from the plans page, 'save your 10% for the big one' copy"),
            "f2_fe1_band": (["f2_fe1"], "F2 Free E1 gets the full-width green band too (Layton, 9 Dec 2026: every email matches option 4)"),
            "f2_logo": (["f2_fe1", "f2_fe2", "f2_fe3", "f2_pe1", "f2_pe2", "f2_pe3", "f2_pe4", "f2_pem", "f2_pe5"],
                        "F2: the logo from the live emails on a green header (Layton, 9 Dec 2026: the pack's EG mark is a placeholder)"),
            "f2_annual_plan": (["f2_fe1", "f2_fe2", "f2_fe3", "f2_pe1"],
                               "F2 Free emails promote the Annual plan clearly (Layton, 9 Dec 2026): E1 the full Free breakdown, E2 'Meet "
                               "the Annual plan' with Free vs Annual side by side, E3 'Upgrade and get more'; 'the Annual plan', not 'the £36 plan'"),
            "f3_web": (["f3_e1m", "f3_e2m", "f3_e1hi", "f3_e2hi", "f3_e3h", "f3_e1lo", "f3_e2lo", "f3_e3lo"],
                       "F3 in the website design pack (Layton, 9 Dec 2026): Back to my basket stays the one main button; membership in the "
                       "green band; plan facts from the plans page; trolley/club advice only when the basket has them"),
            "f2_qa": (["f2_fe1", "f2_fe2", "f2_fe3", "f2_pe1", "f2_pe2", "f2_pe3", "f2_pe4", "f2_pem", "f2_pe5"],
                      "F2 after agent QA of every email x audience (Layton, 9 Dec 2026: agents check before review): clearer delivery "
                      "thresholds, no wrong-audience copy, unconfirmed claims removed"),
            "f3_free_5": (["f3_e1lo", "f3_e2lo", "f3_e3lo"],
                          "F3 under £300: the band leads with 5% off member portal deals, not points (Layton, 9 Dec 2026: '5% off will be the converter')"),
            "f3_trustpilot": (["f3_e1hi", "f3_e2hi", "f3_e1lo", "f3_e2lo", "f3_e3lo"],
                              "F3: Trustpilot stars back with the real score beside them, 4.8 out of 5 from 636 reviews (Layton's profile, 9 Dec 2026)"),
            "f1_web": (["f1_e1", "f1_e2e", "f1_e3", "f1_e4"],
                       "F1 in the website design pack after agent QA (Layton, 9 Dec 2026): E1 leads with free membership (5% off member-only "
                       "deals, free shipping over £30) after 2 unsubscribes from 9; E2 a Trustpilot band; E4 Free and the Annual plan side by side"),
            "f1_reader": (["f1_e1", "f1_e2e", "f1_e3", "f1_e4"],
                          "F1 after Layton's review and a reader's-view QA (9 Dec 2026): E1 explains membership and lists both plans in full; "
                          "E2 six ways we help; E3 a clearer ask from Alex; E4 the worked example first, Trustpilot added; no 'pays for itself'"),
            "f2_no_payback": (["f2_fe2", "f2_pe1"],
                              "F2: '£360 order = £36 off' kept, 'the year's membership back' removed (Layton, 7 Oct: never claim it pays for itself)"),
            "f9_web": (["f9_e1h", "f9_e1hn", "f9_e2h", "f9_e1e", "f9_e1en", "f9_rem", "f9_rvh", "f9_rve"],
                       "F9 in the website design pack after two agent QA rounds (Layton, 9 Dec 2026): plan facts corrected (5% off member portal "
                       "deals, giveaway, no 'cancel any time'), full Annual plan list, battery advice electric-only"),
            "bands_context": (["f1_e1", "f1_e2e", "f1_e3", "f1_e4", "f2_fe1", "f2_fe2", "f2_fe3", "f2_pe1", "f2_pe2", "f2_pe3", "f2_pe4", "f2_pem",
                               "f2_pe5", "f3_e1m", "f3_e2m", "f3_e1hi", "f3_e2hi", "f3_e3h", "f3_e1lo", "f3_e2lo", "f3_e3lo", "f9_e1h", "f9_e1hn",
                               "f9_e2h", "f9_e1e", "f9_e1en", "f9_rem", "f9_rvh", "f9_rve"],
                              "Green bands (Layton, 9 Dec 2026): '5% off' together in the big figure, and a kicker that says what it is ('Become a "
                              "free member and get', 'Join the Annual plan and get'); F9 E2 shows in-stock accessories"),
            "f3_soft": (["f3_e1hi", "f3_e2hi", "f3_e1lo", "f3_e2lo", "f3_e3lo", "f3_e2m"],
                        "F3 softer (Layton, 10 Dec 2026): free membership for every non-Annual basket, nothing to pay to join (5% off member "
                        "portal deals); F2 Free then sells the Annual plan. No £36 pitch in checkout emails"),
            "free_5pct_code": (["f2_fe1", "f2_fe2", "f1_e1", "f1_e4", "f3_e1hi", "f3_e2hi", "f3_e1lo", "f3_e2lo", "f3_e3lo", "f4_e1", "f4_e2"],
                               "Free members' 5% first-order code (Luke, 12 Dec; Layton, 14 Dec 2026): F2 Free E1 shows the member's own code; "
                               "F1, F3 and F4 offer 5% off the first order as a member (plus 5% off portal deals); F2 E2 says upgrading swaps it for 10%"),
            "free_5pct_code_v2": (["f2_fe1"], "F2 Free welcome, one band (Layton, 14 Dec 2026): the editor showed the old fallback bands as two extra "
                                  "sections; now only the code box depends on the member having a code"),
            "free_5pct_code_v3": (["f2_fe1"], "F2 Free welcome, no code in the email (Layton, 14 Dec 2026): the code lives in the member "
                                  "portal under Codes, so the band points there"),
            "free_exclusive_deals": (["f1_e1", "f1_e4", "f2_fe1", "f2_fe2", "f2_fe3", "f3_e1hi", "f3_e1lo", "f3_e2hi", "f3_e2lo", "f3_e3lo",
                                      "f4_e1", "f4_e2", "f8_e1", "f9_e1e", "f9_e1en", "f9_e1h", "f9_e1hn", "f9_rem"],
                                     "Free members get exclusive deals in the portal, not 5% off them (Layton, 14 Dec 2026); the 5% is the "
                                     "first-order code"),
            "deals_and_bands_14dec": (["f3_e1hi", "f3_e1lo", "f3_e2hi", "f3_e2lo", "f3_e3lo", "f4_e1", "f4_e2",
                                       "f1_e1", "f1_e4", "f2_fe2", "f2_fe3", "f2_pe1", "f2_pe2", "f2_pe3", "f2_pe4", "f2_pe5", "f2_pem",
                                       "f3_e1m", "f3_e2m", "f4_e1m", "f4_e2m", "f9_e1e", "f9_e1en", "f9_e1h", "f9_e1hn", "f9_rem"],
                                      "Layton, 14 Dec 2026: F3/F4 drop the unreachable second 'Become a free member' band; the Annual plan's "
                                      "portal deals are 'exclusive, improved' (no 15%)"),
            "full_check_14dec": (None, "Full check (Layton, 14 Dec 2026): free members' 5% first-order code (kept in the portal), exclusive "
                                 "portal deals (no %), one offer band per customer, consistent labels; drafts only emails that changed"),
            "f1_free_member_14dec": (["f1_e1", "f1_e2e"], "F1 Welcome for someone who is already a Free member (Layton, 14 Dec 2026: "
                                     "footer and pop-up sign-ups join free): no 'join free' pitch; their code is in the portal"),
            "f1_all_members_15dec": (["f1_e1", "f1_e2e"], "F1 Welcome open to all members (Layton, 15 Dec 2026): E1 has a version for "
                                     "non-members, Free members and Annual members; E2 shipping row gives each tier's threshold"),
            "portal_and_start_21dec": (None, "Layton, 21 Dec 2026: F1 Welcome E1 swaps the 5% membership band for 'where to start' "
                                       "(trolleys, fitting, used, trade-in); F2 Free welcome becomes a tour of the member portal "
                                       "(member deals, instant deals, giveaways); drafts only emails that changed"),
            "f2_fe1_plain_21dec": (["f2_fe1"], "F2 Free welcome: the 'Have a look around' descriptions in regular text, not bold (Layton, 21 Dec 2026)"),
            "f1_generic_band_21dec": (["f1_e1"], "F1 Welcome E1: the green band's rows made generic (no brand names; 'Book a fitting') (Layton, 21 Dec 2026)"),
            "f1_e2_portal_21dec": (["f1_e2e"], "F1 Welcome E2 rewritten as a member-portal email (deals, instant deals, giveaway, codes per tier); E3 taken out of the flow (Layton, 21 Dec 2026)"),
            "copy_check_22dec": (None, "Copy check fixes: giveaway 'entered every month', where the 5% code shows, F3 Annual 10% line, '£30 as a member' (independent check, 22 Dec 2026)"),
            "plan_paid_for": (["f1_e4", "f2_fe2", "f2_pe1"], "£360 example: '£36 off: your plan paid for in one go' (Layton, 14 Dec 2026)")}

# Rebuilds Layton can turn into drafts himself from To do (no reviewer token needed). Each shows until it has been drafted once.
OFFERED = ("full_check_14dec", "f1_free_member_14dec", "f1_all_members_15dec", "portal_and_start_21dec", "f2_fe1_plain_21dec", "f1_generic_band_21dec", "f1_e2_portal_21dec", "copy_check_22dec")  # replaces the earlier 14 Dec buttons: one press drafts every email whose rebuilt version differs


def _done_path():
    from . import config
    return pathlib.Path(config.DATA_DIR) / "rebuilds_done.json"


def done():
    try:
        return json.loads(_done_path().read_text())
    except (OSError, ValueError):
        return {}


def offered():
    d = done()
    return [(n, REBUILDS[n][1]) for n in OFFERED if n not in d]


def from_build(name, who):
    """A restructured email can't be a word swap: draft each one from the rebuilt approved build (the repo), for Layton to publish.
    The rebuild already carries the published fixes; compare before publishing."""
    from . import agents
    keys, note = REBUILDS[name]
    if keys is None:  # every built email; unchanged ones are skipped below
        keys = sorted(evoflows.manifest()["templates"])
    out = []
    for key in keys:
        b = builder.base(key)
        cur = builder.live(key)
        rec0 = builder._load(key)
        open_ = [x for x in rec0["versions"] if x["status"] in ("draft", "approved")]
        same = lambda v: v.get("html_t") == b["html_t"] and v.get("subject") == b["subject"] and v.get("preview_text") == b["preview_text"]
        if same(cur) or (open_ and same(open_[-1])):  # already live or already drafted: don't make a duplicate draft (UX review, 14 Dec)
            continue
        overrides = cur.get("overrides") or {}
        html = design.render(b["html_t"], design.merge(design.brand(), overrides))
        with builder._lock:
            rec = builder._load(key)
            n = max([x["n"] for x in rec["versions"]] + [0]) + 1
            for x in rec["versions"]:
                if x["status"] in ("draft", "approved"):
                    x["status"] = "replaced"
            rec["versions"].append({"n": n, "status": "draft", "subject": b["subject"], "preview_text": b["preview_text"],
                                    "from_name": b["from_name"], "html_t": b["html_t"], "overrides": overrides, "html": html, "by": who,
                                    "at": builder._now(), "note": note[:300]})
            builder._save(key, rec)
        c = builder.checks(html, b["subject"], key)
        agents._record(key, [{"id": f"rebuild:{name}:{key}", "detail": note}], "drafted", who,
                       (f"Draft v{n} saved from the rebuilt email. " + " ".join(c["errors"] + c["warnings"]))[:500], n, [{"before": "", "text": note}])
        out.append({"key": key, "n": n, "errors": c["errors"], "warnings": c["warnings"]})
    d = done()
    d[name] = {"at": builder._now(), "by": who}
    path = _done_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(d))
    return out
