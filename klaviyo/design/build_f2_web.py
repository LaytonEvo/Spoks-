"""F2 Membership in the website design pack (Layton, 9 Dec 2026: "all emails need to switch"; F2 first).

Source of truth for the look: docs/source/website-design-pack/ (README.md, email.md, tokens.json): white body on a mist
page, Schibsted Grotesk 800 headlines, Atkinson Hyperlegible text, pill buttons, 20px corners, one full-width green band per
email with a fern figure (GreenBand; Layton chose option 4 for the member card, 9 Dec), dark green footer. No course artwork
(Layton: "doesn't add any value"). Header: the live emails' white logo on a green bar (Layton, 9 Dec: the pack's EG mark is a placeholder).
Facts: the site's plans page (Layton, 9 Dec): Free = portal access, free shipping over £30, 5% off member portal deals,
1x points. Annual £36/yr = 10% off the first order then one order a month, 15% off portal deals, free shipping over £10,
four free returns a year, one giveaway entry a month, 1.25x points, partner perks, +5% trade-in valuation after 60 days.
Copy: the 9 Dec copy review ("save your 10% for the big one"; £360 against full price, labelled as an example).
pe5 keeps the exact sentences klaviyo/evoflows.py RENEWAL swaps for the renew/ends versions.

Writes klaviyo/design/f2/<key>.html (Klaviyo-style tags, translated by klaviyo/evoflows.py) and <key>.preview.html.
Run: python3 klaviyo/design/build_f2_web.py
"""
import pathlib

import build_f1 as f1

OUT = pathlib.Path(__file__).parent / "f2"
GREEN, DARK, FERN, INK, TEXT, BORDER, SURF = "#0a3a28", "#072a1d", "#a7e3c3", "#16201b", "#56605b", "#e3e8e5", "#f3f5f4"
ON_LINE, ON_MUTED = "rgba(255,255,255,.18)", "#cfd9d3"
D = "'Schibsted Grotesk',Arial,Helvetica,sans-serif"
S = "'Atkinson Hyperlegible',Arial,Helvetica,sans-serif"
PORTAL = "https://members.evolutiongolf.co.uk"
JOIN = f1.URL["join"]
TRADE_IN = f1.URL["trade_in"]
SOCIAL = {"Facebook": "https://www.facebook.com/evolutiongolfuk", "Instagram": "https://www.instagram.com/evolutiongolfuk",
          "YouTube": "https://www.youtube.com/channel/UCOSu5EGjVft1wzRxCIXBwVw"}


class Ctx:
    def __init__(self, live):
        self.live = live


def name(ctx, lead=", "):
    return ("{% if person.first_name %}" + lead + "{{ person.first_name }}{% endif %}") if ctx.live else lead + "Sam"


def unsub(ctx):
    if ctx.live:
        return "{% unsubscribe 'Unsubscribe' %} · {% manage_preferences 'Manage preferences' %}"
    return '<a href="#" style="color:#ffffff;">Unsubscribe</a> · <a href="#" style="color:#ffffff;">Manage preferences</a>'


def shell(ctx, body, pre, right=("Member portal", PORTAL), line="You're receiving this as an Evolution Golf member.",
          extra=("Manage my membership", PORTAL), top=True, delivery=False):
    return f"""<!DOCTYPE html><html lang="en-GB"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><meta name="color-scheme" content="light only"><meta name="supported-color-schemes" content="light only">
<title>Evolution Golf</title>
<style>@import url('https://fonts.googleapis.com/css2?family=Atkinson+Hyperlegible:wght@400;700&family=Schibsted+Grotesk:wght@700;800&display=swap');</style>
<style>
body{{margin:0;padding:0;background:{SURF};-webkit-text-size-adjust:100%}} img{{border:0;display:block}} a{{color:{GREEN}}}
.foot a{{color:#ffffff!important}}
@media (max-width:620px){{
 .card{{width:100%!important}} .px{{padding-left:24px!important;padding-right:24px!important}}
 .h1{{font-size:32px!important;line-height:34px!important}} .big{{font-size:64px!important;line-height:64px!important}}
 .stack{{display:block!important;width:100%!important;padding-left:0!important}}
}}
</style></head><body style="margin:0;padding:0;background:{SURF};">
<div style="display:none;max-height:0;overflow:hidden;opacity:0;">{pre}</div>
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" bgcolor="{SURF}" style="background:{SURF};"><tr><td align="center" style="padding:24px 0;">
<table role="presentation" class="card" width="600" cellpadding="0" cellspacing="0" bgcolor="#ffffff" style="width:600px;background:#ffffff;">
{header(right) if top else ""}{body}{footer(ctx, line, extra, delivery)}
</table></td></tr></table></body></html>"""


LOGO = "https://cdn.shopify.com/s/files/1/0499/9014/0061/files/eg-email-logo-white.png?v=1791803434"  # the live emails' logo


def header(right=("Member portal", PORTAL)):
    """The logo from the live emails (Layton, 9 Dec 2026: the pack's EG mark is a placeholder): white logo on a green bar."""
    return (f'<tr><td class="px" bgcolor="{GREEN}" style="background:{GREEN};padding:22px 40px;"><table role="presentation" width="100%" cellpadding="0" cellspacing="0"><tr>'
            f'<td valign="middle"><a href="https://evolutiongolf.co.uk/" style="display:inline-block;"><img src="{LOGO}" width="170" alt="Evolution Golf" '
            f'style="width:170px;height:auto;display:block;"></a></td>'
            f'<td align="right" valign="middle" style="font:700 14px/20px {S};"><a href="{right[1]}" style="color:#ffffff;text-decoration:none;">{right[0]}</a></td>'
            f'</tr></table></td></tr>')


def footer(ctx, line="You're receiving this as an Evolution Golf member.", extra=("Manage my membership", PORTAL), delivery=False):
    social = " · ".join(f'<a href="{u}" style="color:#ffffff;">{n}</a>' for n, u in SOCIAL.items())
    return (f'<tr><td class="px foot" bgcolor="{DARK}" style="background:{DARK};padding:28px 40px;font:14px/22px {S};color:#ffffff;">'
            f'<p style="margin:0 0 6px;font:800 16px/22px {D};color:#ffffff;">Evolution Golf</p>'
            f'<p style="margin:0 0 10px;">' + ("Free UK delivery over £50<br>" if delivery else "") + f'<span style="white-space:nowrap;">0330 122 7089</span> · <a href="mailto:help@evolutiongolf.co.uk" style="color:#ffffff;">help@evolutiongolf.co.uk</a><br>{social}</p>'
            f'<p style="margin:0;color:{ON_MUTED};">Unit 3, Parvaneh Park, Embankment Way, Ringwood, Hampshire BH24 1WL<br>'
            f'{line}<br>' + (f'<a href="{extra[1]}" style="color:#ffffff;">{extra[0]}</a> · ' if extra else "") + f'{unsub(ctx)}</p></td></tr>')


def pill(label, href, bg=GREEN, fg="#ffffff", h=48):
    return (f'<table role="presentation" cellpadding="0" cellspacing="0"><tr><td bgcolor="{bg}" style="background:{bg};border-radius:999px;">'
            f'<a href="{href}" style="display:inline-block;padding:0 26px;font:700 16px/{h}px {S};color:{fg};text-decoration:none;border-radius:999px;">{label}</a>'
            f'</td></tr></table>')


def outline_pill(label, href):
    """The pack's secondary button on green: a fern outline with white text (the email's main button is elsewhere)."""
    return (f'<table role="presentation" cellpadding="0" cellspacing="0"><tr><td style="border:1.5px solid {FERN};border-radius:999px;">'
            f'<a href="{href}" style="display:inline-block;padding:0 24px;font:700 16px/46px {S};color:#ffffff;text-decoration:none;border-radius:999px;">{label}</a>'
            f'</td></tr></table>')


def row(html, pad="0 40px"):
    return f'<tr><td class="px" style="padding:{pad};">{html}</td></tr>'


def head(h1, lead):
    return row(f'<h1 class="h1" style="margin:0;font:800 38px/40px {D};letter-spacing:-.03em;color:{INK};">{h1}</h1>'
               f'<p style="margin:12px 0 0;font:18px/26px {S};color:{INK};">{lead}</p>', "36px 40px 0")


def para(text, pad="20px 40px 0", color=INK, size=16):
    return row(f'<p style="margin:0;font:{size}px/24px {S};color:{color};">{text}</p>', pad)


def h2(text, pad="40px 40px 0"):
    return row(f'<h2 style="margin:0;font:800 26px/30px {D};letter-spacing:-.025em;color:{INK};">{text}</h2>', pad)


def table(items, on_green=False, plain=False):
    """plain: the right column in regular body text, for sentences rather than short values (Layton, 21 Dec 2026)."""
    out = ""
    for i, (a, b) in enumerate(items):
        top = "" if i == 0 else f"border-top:1px solid {ON_LINE if on_green else BORDER};"
        ca, cb = ("#ffffff", FERN) if on_green else (INK, GREEN)
        out += (f'<tr><td width="48%" style="width:48%;padding:11px 8px 11px 0;{top}font:16px/22px {S};color:{ca};">{a}</td>'
                + (f'<td align="right" style="padding:11px 0 11px 12px;{top}font:15px/22px {S};color:{TEXT};">{b}</td></tr>' if plain else
                f'<td align="right" style="padding:11px 0 11px 12px;{top}font:800 17px/22px {D};color:{cb};">{b}</td></tr>'))
    return f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0">{out}</table>'


def facts(items, pad="14px 40px 0", plain=False):
    return row(table(items, plain=plain), pad)


def band(kicker, big, side, items, label, href, note=None, pad="32px 0 0", outline=False, code=None):
    """The pack's GreenBand, full width (Layton's option 4): fern kicker and big figure, an on-green panel of rows, a white pill."""
    panel = (f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="margin-top:20px;border-radius:20px;'
             f'background:rgba(255,255,255,.07);box-shadow:inset 0 0 0 1.5px rgba(167,227,195,.45);"><tr><td style="padding:6px 20px;">'
             f'{table(items, True)}</td></tr></table>') if items else ""
    n = f'<p style="margin:14px 0 0;font:14px/20px {S};color:{ON_MUTED};">{note}</p>' if note else ""
    if side.startswith("off "):  # Layton, 9 Dec 2026: "the 'off' should be next to 5%" -> "5% off" in the big figure
        big, side = big + " off", side[4:]
    return (f'<tr><td style="padding:{pad};"><table role="presentation" width="100%" cellpadding="0" cellspacing="0" bgcolor="{GREEN}" style="background:{GREEN};">'
            f'<tr><td class="px" style="padding:34px 40px 36px;">'
            f'<p style="margin:0 0 6px;font:700 15px/20px {S};color:{FERN};">{kicker}</p>'
            f'<p class="big" style="margin:0;font:800 96px/96px {D};letter-spacing:-.04em;color:{FERN};">{big}</p>'
            f'<p style="margin:6px 0 0;font:800 22px/28px {D};letter-spacing:-.02em;color:#ffffff;">{side}</p>'
            + (code_box(code) if code else "") +
            f'{panel}{n}<div style="height:24px;line-height:24px;">&nbsp;</div>{outline_pill(label, href) if outline else pill(label, href, "#ffffff", GREEN, 52)}'
            f'</td></tr></table></td></tr>')


def steps(items, pad="8px 40px 0"):
    out = "".join(f'<tr><td width="40" valign="top" style="width:40px;padding:14px 0 0;font:800 26px/28px {D};color:{GREEN};">{n}</td>'
                  f'<td valign="top" style="padding:14px 0 0;font:16px/24px {S};color:{INK};">'
                  f'<strong style="font:800 18px/24px {D};letter-spacing:-.015em;color:{INK};">{t}</strong><br>{b}</td></tr>'
                  for n, (t, b) in enumerate(items, 1))
    return row(f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0">{out}</table>', pad)


END = row("", "0 0 40px")
QUESTIONS = para('Questions? Reply to this email or call <a href="tel:03301227089" style="color:' + GREEN + ';white-space:nowrap;">0330 122 7089</a>.', "28px 40px 0", TEXT)


# ---------------- Free ----------------
def compare(rows, pad="14px 40px 0"):
    """Free vs the Annual plan, side by side (the plans page, 9 Dec 2026)."""
    th = f"padding:0 0 10px;font:700 14px/20px {S};color:{TEXT};text-align:right;"
    out = (f'<tr><td style="{th}text-align:left;"></td><td width="26%" style="{th}width:26%;">Free</td>'
           f'<td width="30%" style="{th}width:30%;color:{GREEN};">Annual plan</td></tr>')
    for i, (a, free, annual) in enumerate(rows):
        top = f"border-top:1px solid {BORDER};"
        out += (f'<tr><td style="padding:11px 8px 11px 0;{top}font:15px/21px {S};color:{INK};">{a}</td>'
                f'<td align="right" style="padding:11px 8px;{top}font:15px/21px {S};color:{TEXT};">{free}</td>'
                f'<td align="right" style="padding:11px 0 11px 8px;{top}font:800 15px/21px {D};color:{GREEN};">{annual}</td></tr>')
    return row(f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0">{out}</table>', pad)


# Luke, 12 Dec 2026: a free join gets a one-use 5% code for the first order as a member (Layton, 14 Dec: no expiry, kept in the
# portal under Codes; later: Free gets exclusive portal deals, no 5% on them). A paid join swaps an unused 5% code for the 10%.
COMPARE = [("Off your first order as a member", "5%", "10%"), ("Off one order every month", "Not included", "10%"), ("Member portal deals", "Exclusive", "Exclusive, improved"),
           ("Free shipping", "Over £30", "Over £10"), ("Free returns", "Not included", "Four a year"), ("Giveaway", "Not included", "One entry a month"),
           ("Loyalty points", "1x", "1.25x"), ("Partner perks", "Not included", "Included"), ("Trade-in bonus", "Not included", "+5% after 60 days"),
           ("Price", "Free", "£36 a year")]


FREE_ROWS = [("Member deals", "Exclusive, in your portal"), ("Free shipping", "Over £30"), ("Loyalty points", "On every order"), ("Upgrade", "Any time")]
CODE_NOTE = "Your code is in your member portal, under Codes. One use, on your first order as a member. It can't be combined with other discounts and it doesn't expire."
CODE_IF, CODE_END, CODE_VALUE = "<!--EVO_CODE_IF-->", "<!--EVO_CODE_END-->", "<!--EVO_CODE_VALUE-->"


def code_box(code):
    """The member's code under the 5%: only shown when the join event carries one (klaviyo/evoflows.py turns the markers into Go)."""
    box = (f'<p style="margin:18px 0 0;font:700 15px/20px {S};color:#ffffff;">Use this code at checkout:</p>'
           f'<table role="presentation" cellpadding="0" cellspacing="0" style="margin-top:10px;"><tr><td style="padding:14px 22px;'
           f'background:#ffffff;border-radius:14px;font:800 24px/28px {D};letter-spacing:.04em;color:{GREEN};">{code}</td></tr></table>')
    return CODE_IF + box + CODE_END if code == CODE_VALUE else box


def code_band(ctx):
    """F2 Free E1: the free join's 5% first-order code (Luke, 12 Dec 2026). Layton, 14 Dec: the code lives in the member portal,
    not in the email, so the band points there and shows no code."""
    return band("Your free membership gives you", "5%", "off your first order as a member. Your code is waiting in your member portal.",
                FREE_ROWS, "Open my member portal", PORTAL, note=CODE_NOTE)


# ---------------- Free (Layton, 9 Dec 2026: E1 a full breakdown; E2 and E3 clearly promote the Annual plan, assuming the
# reader doesn't know it exists or how much more it gives; call it "the Annual plan" and don't lead with the price) ----------------
def fe1(ctx):
    """Layton, 21 Dec 2026: "I don't think this email is useful. Change it to highlight the members portal": what's in there
    (member deals, instant deals, giveaways), each with a link straight to it. Live deals can't be listed yet: Evoflows only
    has what the portal sends in its membership event (Luke could add the current instant deals to it)."""
    look = lambda label, href: f'<a href="{href}" style="color:{GREEN};font-weight:700;">{label} →</a>'
    body = (head(f"You're in{name(ctx)}.", "Your free membership is live. Here's what's waiting for you in your member portal.")
            + band("In your member portal", "5%", "off your first order as a member. Your code is waiting there.",
                   [("Member deals", "Exclusive, in your portal"), ("Free shipping", "Over £30"), ("Loyalty points", "On every order")],
                   "Open my member portal", PORTAL, note=CODE_NOTE)
            + h2("Have a look around")
            + facts([(look("Member deals", PORTAL + "/member-deals"), "Prices you only see when you're signed in."),
                     (look("Your codes", PORTAL + "/account/codes"), "Your 5% first-order code stays here until you use it."),
                     (look("Instant deals and giveaways", JOIN), "Part of the Annual plan: limited-number deals for a short time, "
                                                                 "and an entry into the giveaway every month.")], plain=True)
            + para(f'The <b>Annual plan</b> also gives you 10% off your first order on the plan, then one order every month, and free shipping over £10. '
                   f'<a href="{JOIN}" style="color:{GREEN};font-weight:700;">See the Annual plan</a>',
                   "28px 40px 0", TEXT, 15)
            + QUESTIONS
            + END)
    return shell(ctx, body, "Your free membership is live. Here's what's in your member portal, and what the Annual plan adds.")


def fe2(ctx):
    body = (head("Meet the Annual plan", "As well as free membership, there's our Annual plan. It's the full membership, and it gives you a lot more.")
            + band("Upgrade to the Annual plan and get", "10%", "off your first order on the plan, then one order every month",
                   [("Member portal deals", "Exclusive, improved"), ("Free shipping", "Over £10"), ("Free returns", "Four a year")],
                   "Upgrade to the Annual plan", JOIN)
            + h2("Free and the Annual plan, side by side")
            + compare(COMPARE)
            + para("Got a bigger buy coming up? Upgrade first and your first order on the plan gets 10% off. For example, on a £360 order "
                   "that's £36 off: your plan paid for in one go. Haven't used your 5% first-order code yet? Upgrading swaps it for a 10% code. "
                   "The Annual plan is £36 a year and renews yearly. Cancel from your member portal.", "24px 40px 0")
            + QUESTIONS
            + END)
    return shell(ctx, body, "10% off your first order on the plan, then one order every month, plus better exclusive deals in your portal and four free returns a year.")


def fe3(ctx):
    body = (head("Upgrade to the Annual plan and get more", "Here's what you get when you upgrade.")
            + steps([("10% off your first order on the plan, then one order every month",
                      "Save it for the bigger buy, like a trolley or new irons, and it goes furthest."),
                     ("Free shipping over £10", "Down from £30 on Free, so smaller orders ship free too."),
                     ("Four free returns a year", "Order two sizes, keep the one that fits and send the other back free."),
                     ("Better member portal deals", "Free members get exclusive deals in the portal; on the Annual plan they're improved."),
                     ("More points, a monthly giveaway and partner perks",
                      "1.25x loyalty points, one giveaway entry every month, partner perks, and +5% on trade-ins once you've been a member for 60 days.")],
                    "16px 40px 0")
            + band("Upgrade to the Annual plan and get", "10%", "off your first order on the plan, then one order every month",
                   [("Free shipping", "Over £10"), ("Free returns", "Four a year"), ("Price", "£36 a year")],
                   "Upgrade to the Annual plan", JOIN)
            + para("The Annual plan is £36 a year and renews yearly. Cancel from your member portal.", "24px 40px 0", TEXT, 15)
            + QUESTIONS
            + END)
    return shell(ctx, body, "10% off one order every month, free shipping over £10, four free returns a year and more.")


# ---------------- Annual (9 Dec QA: "the Annual plan" throughout; no unconfirmed claims about codes, combining or entry) ----------------
def pe1(ctx):
    body = (head(f"Good call{name(ctx)}. Your Annual plan is live.", "Everything below works from today.")
            + band("As an Annual plan member, you get", "10%", "off your first order on the plan, then one order every month",
                   [("Member portal deals", "Exclusive, improved"), ("Free shipping", "Over £10"), ("Free returns", "Four a year")],
                   "Open my member portal", PORTAL)
            + h2("Make the most of it")
            + steps([("Save your first 10% for something big",
                      "For example, on a £360 order that's £36 off: your plan paid for in one go."),  # Layton, 14 Dec 2026 (replaces the 7 Oct "never claim it pays for itself")
                     ("Then one order every month", "Every month, one order gets 10% off. Your 10% is in your member portal."),
                     ("The rest is yours too", "1.25x loyalty points, one giveaway entry a month, partner perks, and +5% on trade-ins once "
                                              "you've been a member for 60 days.")])
            + QUESTIONS + END)
    return shell(ctx, body, "Your first order on the plan gets 10% off. So does one order every month after.")


def pe2(ctx):
    body = (head("The deals only members see", "Your portal has improved member deals and partner perks. Worth a look before you buy anywhere else.")
            + band("As an Annual plan member, you get", "Better", "exclusive deals in your member portal",
                   [("Where", "Your member portal"), ("Also there", "Partner perks"), ("Free shipping", "Over £10")],
                   "See the member deals", PORTAL)
            + para("Need to send something back? You get four free returns a year.", "28px 40px 0", TEXT)
            + QUESTIONS + END)
    return shell(ctx, body, "Improved member deals, plus partner perks. Only in your portal.")


def pe3(ctx):
    body = (head("A month in", "If there's something bigger on your list this season, this month's 10% is a good place for it. If not, next month brings a new one.")
            + band("This month, as an Annual plan member, you get", "10%", "off one order. It's in your member portal.",
                   [("Giveaway", "One entry a month"), ("Member portal deals", "Exclusive, improved")], "Open my member portal", PORTAL)
            + QUESTIONS + END)
    return shell(ctx, body, "This month's 10% is ready. If a bigger buy is coming, this is what it's for.")


def pe4(ctx):
    body = (head("Your trade-in bonus starts today", "Trade in your old clubs now and the valuation is 5% higher.")
            + band("After 60 days as a member, you get", "+5%", "on trade-in valuations",
                   [("This month's 10%", "One order"), ("Member portal deals", "Exclusive, improved"), ("Giveaway", "One entry a month")],
                   "Value my trade-in", TRADE_IN)
            + QUESTIONS + END)
    return shell(ctx, body, "After 60 days on the Annual plan, trade-ins are valued 5% higher.")


def pem(ctx):
    body = (head("This month's 10% is ready", "One order this month gets 10% off. A new month brings a new one.")
            + band("This month, as an Annual plan member, you get", "10%", "off one order. It's in your member portal.",
                   [("Giveaway", "One entry a month"), ("Member portal deals", "Exclusive, improved"), ("Free shipping", "Over £10")],
                   "Open my member portal", PORTAL)
            + QUESTIONS + END)
    return shell(ctx, body, "One order this month gets 10% off. Your 10% is in your member portal.")


def pe5(ctx):
    # exact sentences: klaviyo/evoflows.py RENEWAL swaps them for the renew / ends versions (keep them word for word)
    body = (head("Your membership renews in about a month", "We said we'd remind you before your £36 Annual plan renews, so here it is.")
            + para("Happy with it? You don't need to do anything. Want to stop? You can cancel from your member portal before it renews.",
                   "16px 40px 0")
            + band("Your Annual plan includes", "10%", "off one order every month",
                   [("Member portal deals", "Exclusive, improved"), ("Free shipping", "Over £10"), ("Free returns", "Four a year"), ("Loyalty points", "1.25x")],
                   "Manage my membership", PORTAL)
            + QUESTIONS + END)
    return shell(ctx, body, "A reminder before your £36 Annual plan renews. Nothing to do if you're staying.")


BR = "⛳ Evolution Golf"
EMAILS = [
    dict(key="fe1", fn=fe1, name="Free E1 · You're in", timing="Free · straight away", sender=BR,
         subject="You're in: here's your member portal", preview="Your free membership is live. Here's what's in your member portal, and what the Annual plan adds.", slots=[]),
    dict(key="fe2", fn=fe2, name="Free E2 · Meet the Annual plan", timing="Free · day 4 · still on Free", sender=BR,
         subject="Meet the Annual plan", preview="10% off your first order on the plan, then one order every month, plus better exclusive deals in your portal and four free returns a year.", slots=[]),
    dict(key="fe3", fn=fe3, name="Free E3 · Upgrade and get more", timing="Free · day 12 · still on Free", sender=BR,
         subject="Upgrade to the Annual plan and get more", preview="10% off one order every month, free shipping over £10, four free returns a year and more.", slots=[]),
    dict(key="pe1", fn=pe1, name="Annual E1 · Welcome", timing="Annual · straight away · smart sending off", sender=BR,
         subject="Welcome to the Annual plan", preview="Your first order on the plan gets 10% off. So does one order every month after.", slots=[]),
    dict(key="pe2", fn=pe2, name="Annual E2 · The deals only members see", timing="Annual · day 3", sender=BR,
         subject="The deals only members see", preview="Improved member deals, plus partner perks. Only in your portal.", slots=[]),
    dict(key="pe3", fn=pe3, name="Annual E3 · A month in", timing="Annual · day 30", sender=BR,
         subject="A month in: anything big on the list?", preview="This month's 10% is ready. If a bigger buy is coming, this is what it's for.", slots=[]),
    dict(key="pe4", fn=pe4, name="Annual E4 · Trade-ins are worth more", timing="Annual · day 60", sender=BR,
         subject="Your trade-in bonus starts today", preview="After 60 days on the Annual plan, trade-ins are valued 5% higher.", slots=[]),
    dict(key="pem", fn=pem, name="Annual · Monthly 10% reminder", timing="Annual · months 3 to 10, every 30 days", sender=BR,
         subject="This month's 10% is ready", preview="One order this month gets 10% off. Your 10% is in your member portal.", slots=[]),
    dict(key="pe5", fn=pe5, name="Annual E5 · Renewal reminder", timing="Annual · day 335", sender=BR,
         subject="Your membership renews in about a month", preview="A reminder before your £36 Annual plan renews. Nothing to do if you're staying.", slots=[]),
]


def build():
    OUT.mkdir(exist_ok=True)
    for e in EMAILS:
        (OUT / f"{e['key']}.html").write_text(e["fn"](Ctx(True)))
        (OUT / f"{e['key']}.preview.html").write_text(e["fn"](Ctx(False)))
    print("f2 (website design):", len(EMAILS), "emails")


if __name__ == "__main__":
    build()
