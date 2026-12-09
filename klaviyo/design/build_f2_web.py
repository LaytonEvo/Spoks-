"""F2 Membership in the website design pack (Layton, 9 Dec 2026: "all emails need to switch"; F2 first).

Source of truth for the look: docs/source/website-design-pack/ (README.md, email.md, tokens.json): white body on a mist
page, Schibsted Grotesk 800 headlines, Atkinson Hyperlegible text, pill buttons, 20px corners, one full-width green band per
email with a fern figure (GreenBand; Layton chose option 4 for the member card, 9 Dec), dark green footer. No course artwork
(Layton: "doesn't add any value"). Compact header: the EG mark beside "Evolution Golf" (the pack's option), so no logo image.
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


def shell(ctx, body, pre):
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
{header()}{body}{footer(ctx)}
</table></td></tr></table></body></html>"""


def header():
    return (f'<tr><td class="px" style="padding:22px 40px;border-bottom:1px solid {BORDER};"><table role="presentation" width="100%" cellpadding="0" cellspacing="0"><tr>'
            f'<td><a href="https://evolutiongolf.co.uk/" style="text-decoration:none;"><table role="presentation" cellpadding="0" cellspacing="0"><tr>'
            f'<td width="34" height="34" align="center" bgcolor="{GREEN}" style="width:34px;height:34px;border-radius:9px;background:{GREEN};font:800 15px/34px {D};color:#ffffff;letter-spacing:-.02em;">EG</td>'
            f'<td style="padding-left:10px;font:800 19px/24px {D};letter-spacing:-.02em;color:{INK};">Evolution Golf</td></tr></table></a></td>'
            f'<td align="right" style="font:700 14px/20px {S};"><a href="{PORTAL}" style="color:{GREEN};text-decoration:none;">Member portal</a></td>'
            f'</tr></table></td></tr>')


def footer(ctx):
    social = " · ".join(f'<a href="{u}" style="color:#ffffff;">{n}</a>' for n, u in SOCIAL.items())
    return (f'<tr><td class="px foot" bgcolor="{DARK}" style="background:{DARK};padding:28px 40px;font:14px/22px {S};color:#ffffff;">'
            f'<p style="margin:0 0 6px;font:800 16px/22px {D};color:#ffffff;">Evolution Golf</p>'
            f'<p style="margin:0 0 10px;">Free UK delivery over £50<br>0330 122 7089 · <a href="mailto:help@evolutiongolf.co.uk" style="color:#ffffff;">help@evolutiongolf.co.uk</a><br>{social}</p>'
            f'<p style="margin:0;color:{ON_MUTED};">Unit 3, Parvaneh Park, Embankment Way, Ringwood, Hampshire BH24 1WL<br>'
            f'You\'re receiving this as an Evolution Golf member.<br><a href="{PORTAL}" style="color:#ffffff;">Manage my membership</a> · {unsub(ctx)}</p></td></tr>')


def pill(label, href, bg=GREEN, fg="#ffffff", h=48):
    return (f'<table role="presentation" cellpadding="0" cellspacing="0"><tr><td bgcolor="{bg}" style="background:{bg};border-radius:999px;">'
            f'<a href="{href}" style="display:inline-block;padding:0 26px;font:700 16px/{h}px {S};color:{fg};text-decoration:none;border-radius:999px;">{label}</a>'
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


def table(items, on_green=False):
    out = ""
    for i, (a, b) in enumerate(items):
        top = "" if i == 0 else f"border-top:1px solid {ON_LINE if on_green else BORDER};"
        ca, cb = ("#ffffff", FERN) if on_green else (INK, GREEN)
        out += (f'<tr><td style="padding:11px 0;{top}font:16px/22px {S};color:{ca};">{a}</td>'
                f'<td align="right" style="padding:11px 0 11px 12px;{top}font:800 17px/22px {D};color:{cb};">{b}</td></tr>')
    return f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0">{out}</table>'


def facts(items, pad="14px 40px 0"):
    return row(table(items), pad)


def band(kicker, big, side, items, label, href, note=None, pad="32px 0 0"):
    """The pack's GreenBand, full width (Layton's option 4): fern kicker and big figure, an on-green panel of rows, a white pill."""
    panel = (f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="margin-top:20px;border-radius:20px;'
             f'background:rgba(255,255,255,.07);box-shadow:inset 0 0 0 1.5px rgba(167,227,195,.45);"><tr><td style="padding:6px 20px;">'
             f'{table(items, True)}</td></tr></table>') if items else ""
    n = f'<p style="margin:14px 0 0;font:14px/20px {S};color:{ON_MUTED};">{note}</p>' if note else ""
    return (f'<tr><td style="padding:{pad};"><table role="presentation" width="100%" cellpadding="0" cellspacing="0" bgcolor="{GREEN}" style="background:{GREEN};">'
            f'<tr><td class="px" style="padding:34px 40px 36px;">'
            f'<p style="margin:0 0 6px;font:700 15px/20px {S};color:{FERN};">{kicker}</p>'
            f'<p class="big" style="margin:0;font:800 96px/96px {D};letter-spacing:-.04em;color:{FERN};">{big}</p>'
            f'<p style="margin:6px 0 0;font:800 22px/28px {D};letter-spacing:-.02em;color:#ffffff;">{side}</p>'
            f'{panel}{n}<div style="height:24px;line-height:24px;">&nbsp;</div>{pill(label, href, "#ffffff", GREEN, 52)}'
            f'</td></tr></table></td></tr>')


def steps(items, pad="8px 40px 0"):
    out = "".join(f'<tr><td width="40" valign="top" style="width:40px;padding:14px 0 0;font:800 26px/28px {D};color:{GREEN};">{n}</td>'
                  f'<td valign="top" style="padding:14px 0 0;font:16px/24px {S};color:{INK};">'
                  f'<strong style="font:800 18px/24px {D};letter-spacing:-.015em;color:{INK};">{t}</strong><br>{b}</td></tr>'
                  for n, (t, b) in enumerate(items, 1))
    return row(f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0">{out}</table>', pad)


END = row("", "0 0 40px")
QUESTIONS = para('Questions? Reply to this email or call <a href="tel:03301227089" style="color:' + GREEN + ';">0330 122 7089</a>.', "28px 40px 0", TEXT)


# ---------------- Free ----------------
def fe1(ctx):
    body = (head(f"You're in{name(ctx)}.", "Your free membership is live. Here's what it gives you, from today.")
            + facts([("Free shipping", "Over £30"), ("Member portal deals", "5% off"), ("Loyalty points", "On every order")], "24px 40px 0")
            + para("Free shipping is normally over £50, so smaller orders get there sooner.", "12px 40px 0", TEXT, 15)
            + row(pill("Open my member portal", PORTAL), "28px 40px 0")
            + para(f'Got a bigger buy coming? The £36 plan takes 10% off your first order, then one order every month. '
                   f'<a href="{JOIN}" style="color:{GREEN};font-weight:700;">Compare the plans</a>', "28px 40px 0", TEXT, 15)
            + END)
    return shell(ctx, body, "Free shipping over £30, 5% off member portal deals and loyalty points. All live now.")


def fe2(ctx):
    body = (head("Got a bigger buy coming up?", "The £36 plan takes 10% off one order a month. Save it for the big one and it pays its way.")
            + band("Example sum, against full price", "£360", "at 10% off is £36 off. The year's paid for.",
                   [("At full price", "£360"), ("With the £36 plan", "£324"), ("You save", "£36")], "Join for £36 a year", JOIN,
                   note="Free doesn't take money off normal orders, so this sum holds if you're on Free. Example amounts.")
            + h2("What else the plan adds")
            + facts([("Free shipping", "Over £10"), ("Member portal deals", "15% off"), ("Free returns", "Four a year"),
                     ("Giveaway", "One entry a month"), ("Loyalty points", "1.25x"), ("Trade-in bonus", "+5% after 60 days")])
            + para("Only buy small bits now and then? Stay on Free: free shipping over £30 and 5% off member portal deals.", "24px 40px 0", TEXT)
            + END)
    return shell(ctx, body, "One bigger order at 10% off covers the £36. The sum inside.")


def fe3(ctx):
    body = (head("Save your 10% for the big one",
                 "The 10% works on one order a month, so hold it for the bigger buy: the trolley, the new wedges, the bag before the season.")
            + steps([("Your first order gets 10% off", "Join, then check out. The welcome code is waiting in your portal."),
                     ("Then one order every month", "A new 10% code each month. Smaller orders still get free shipping from £10."),
                     ("Four free returns a year", "Order two sizes, keep the one that fits and send the other back free.")], "16px 40px 0")
            + band("Annual membership", "£36", "a year. 10% off your first order, then one order every month.",
                   [("Member portal deals", "15% off"), ("Shipping", "Free over £10"), ("Giveaway", "One entry a month")],
                   "Upgrade for £36 a year", JOIN)
            + para("Happy on Free? That's fine. You keep free shipping over £30 and your portal deals either way, and we won't keep asking.",
                   "28px 40px 0", TEXT)
            + END)
    return shell(ctx, body, "How the £36 plan gets used: one order a month at 10% off, kept for the kit that matters.")


# ---------------- Annual ----------------
def pe1(ctx):
    body = (head(f"Good call{name(ctx)}. You're a member.", "Your £36 annual membership is live. Everything below works from today.")
            + band("Your annual membership", "10%", "off your first order, then one order every month",
                   [("Member portal deals", "15% off"), ("Shipping", "Free over £10"), ("Returns", "4 free a year")],
                   "Open my member portal", PORTAL)
            + h2("Make the most of it")
            + steps([("Save your first 10% for something big",
                      "On a £360 order that's £36 off: the year's fee back on day one. The code's in the Codes section of your portal."),
                     ("Then one order every month", "A new code each month. It goes furthest on a bigger order."),
                     ("The rest is yours too", "1.25x loyalty points, one giveaway entry a month, partner perks, and +5% on trade-ins after 60 days.")])
            + QUESTIONS + END)
    return shell(ctx, body, "Your first order gets 10% off. So does one order every month after.")


def pe2(ctx):
    body = (head("The deals only members see", "Your portal has member deals at 15% off, and partner perks. Worth a look before you buy anywhere else.")
            + band("Member portal deals", "15%", "off for annual members. Free members get 5%.",
                   [("Where", "Your member portal"), ("Also there", "Partner perks"), ("Shipping", "Free over £10")],
                   "See the member deals", PORTAL)
            + para("Your monthly 10% is separate from the deals, so keep it for a bigger order.", "28px 40px 0")
            + para("Need to send something back? You get four free returns a year. Start one from your portal.", "12px 40px 0", TEXT)
            + END)
    return shell(ctx, body, "15% off member portal deals, plus partner perks. Only in your portal.")


def pe3(ctx):
    body = (head("A month in", "If there's something bigger on your list this season, this month's 10% is a good place for it. If not, next month brings a new one.")
            + band("This month", "10%", "off one order. The code's in your portal.",
                   [("Giveaway", "One entry this month"), ("Member portal deals", "15% off")], "Open my member portal", PORTAL)
            + QUESTIONS + END)
    return shell(ctx, body, "This month's 10% is ready. If a bigger buy is coming, this is what it's for.")


def pe4(ctx):
    body = (head("Two months in: trade-ins are worth more",
                 "From 60 days as a member, we add 5% to your trade-in valuation. Trade in old clubs and put this month's 10% on the new ones.")
            + band("Trade-in bonus", "+5%", "on trade-in valuations, now you've been a member for 60 days.",
                   [("This month's 10%", "One order"), ("Member portal deals", "15% off"), ("Giveaway", "One entry a month")],
                   "Value my trade-in", TRADE_IN)
            + QUESTIONS + END)
    return shell(ctx, body, "After 60 days, trade-ins are valued 5% higher. Plus this month's 10%.")


def pem(ctx):
    body = (head("This month's 10% is ready", "One order this month gets 10% off. A new month brings a new one.")
            + band("This month", "10%", "off one order. 10% of a £360 order is £36, a year's membership.",
                   [("Your code", "In your portal"), ("Giveaway", "You're in this month"), ("Member portal deals", "15% off")],
                   "Open my member portal", PORTAL)
            + QUESTIONS + END)
    return shell(ctx, body, "One order, 10% off. Kept for something big, it goes furthest.")


def pe5(ctx):
    # exact sentences: klaviyo/evoflows.py RENEWAL swaps them for the renew / ends versions
    body = (head("Your membership renews in about a month", "We said we'd remind you before your £36 annual membership renews, so here it is.")
            + para("Happy with it? You don't need to do anything. Want to stop? You can cancel any time from your member portal before it renews.",
                   "16px 40px 0")
            + band("What you keep", "10%", "off one order every month",
                   [("Member portal deals", "15% off"), ("Shipping", "Free over £10"), ("Returns", "4 free a year"), ("Loyalty points", "1.25x")],
                   "Manage my membership", PORTAL)
            + QUESTIONS + END)
    return shell(ctx, body, "A reminder before your £36 annual membership renews. Nothing to do if you're staying.")


BR = "⛳ Evolution Golf"
EMAILS = [
    dict(key="fe1", fn=fe1, name="Free E1 · You're in", timing="Free · straight away", sender=BR,
         subject="You're in: your free Evolution Golf membership", preview="Free shipping over £30, 5% off member portal deals and loyalty points. All live now.", slots=[]),
    dict(key="fe2", fn=fe2, name="Free E2 · Got a bigger buy coming?", timing="Free · day 4 · still on Free", sender=BR,
         subject="Is the £36 plan worth it? The honest maths", preview="One bigger order at 10% off covers the £36. The sum inside.", slots=[]),
    dict(key="fe3", fn=fe3, name="Free E3 · Save your 10% for the big one", timing="Free · day 12 · still on Free", sender=BR,
         subject="Save your 10% for the big one", preview="How the £36 plan gets used: one order a month at 10% off, kept for the kit that matters.", slots=[]),
    dict(key="pe1", fn=pe1, name="Annual E1 · Welcome", timing="Annual · straight away · smart sending off", sender=BR,
         subject="Welcome to Evolution Golf membership", preview="Your first order gets 10% off. So does one order every month after.", slots=[]),
    dict(key="pe2", fn=pe2, name="Annual E2 · The deals only members see", timing="Annual · day 3", sender=BR,
         subject="The deals only members see", preview="15% off member portal deals, plus partner perks. Only in your portal.", slots=[]),
    dict(key="pe3", fn=pe3, name="Annual E3 · A month in", timing="Annual · day 30", sender=BR,
         subject="A month in: anything big on the list?", preview="This month's 10% is ready. If a bigger buy is coming, this is what it's for.", slots=[]),
    dict(key="pe4", fn=pe4, name="Annual E4 · Trade-ins are worth more", timing="Annual · day 60", sender=BR,
         subject="Two months in: your trade-in bonus", preview="After 60 days, trade-ins are valued 5% higher. Plus this month's 10%.", slots=[]),
    dict(key="pem", fn=pem, name="Annual · Monthly 10% reminder", timing="Annual · months 3 to 10, every 30 days", sender=BR,
         subject="This month's 10% is ready", preview="One order, 10% off. Kept for something big, it goes furthest.", slots=[]),
    dict(key="pe5", fn=pe5, name="Annual E5 · Renewal reminder", timing="Annual · day 335", sender=BR,
         subject="Your membership renews in about a month", preview="A reminder before your £36 annual membership renews. Nothing to do if you're staying.", slots=[]),
]


def build():
    OUT.mkdir(exist_ok=True)
    for e in EMAILS:
        (OUT / f"{e['key']}.html").write_text(e["fn"](Ctx(True)))
        (OUT / f"{e['key']}.preview.html").write_text(e["fn"](Ctx(False)))
    print("f2 (website design):", len(EMAILS), "emails")


if __name__ == "__main__":
    build()
