"""F1 Welcome in the website design pack (Layton, 9 Dec 2026: "all emails need to switch"; F1 next after F3 because E1 had
2 unsubscribes from 9 sends). Same flow as build_f1.py (E1 straight away, E2 next day, E3 from Alex, E4 for non-members).

What changed in the copy (Layton, 9 Dec: "Worth pitching free membership in it for discounts?" - yes):
- E1 leads with free membership as the no-cost way to pay less (5% off member portal deals, free shipping over £30, points),
  not "Membership · £36 a year" and "We don't send a stream of codes". The Annual plan is second, named, not led by its price.
- E4 becomes the two plans side by side (Free and the Annual plan), like F2 Free E2.
- Facts only from the plans page (9 Dec 2026); nothing about codes, early access, daily deals or starting returns from the portal.
F1 only goes to people who haven't ordered and aren't members (evoflows f1_flow trigger), so every reader is a non-member.

Writes klaviyo/design/f1web/<key>.html (Klaviyo-style tags, translated by klaviyo/evoflows.py) and <key>.preview.html.
Run: python3 klaviyo/design/build_f1_web.py
"""
import pathlib

import build_f1 as f1
import build_f2_web as w
import build_f3 as f3
import build_f3_web as f3web
from build_f2_web import GREEN, INK, TEXT, BORDER, S, D, JOIN, row, head, para, h2, band, pill, compare, Ctx, name, END, QUESTIONS

OUT = pathlib.Path(__file__).parent / "f1web"
URL = f1.URL
REASON = "You're receiving this because you joined the Evolution Golf mailing list."
PHONE = f'<a href="tel:03301227089" style="color:{GREEN};white-space:nowrap;">0330 122 7089</a>'


def shell(ctx, body, pre, top=True):
    return w.shell(ctx, body, pre, right=("Shop", URL["shop"]), line=REASON, extra=None, top=top, delivery=False)


def link(label, href):
    return f'<a href="{href}" style="color:{GREEN};font-weight:700;">{label}</a>'


def qa(items, pad="8px 40px 0"):
    """Question-and-answer rows: a bold question, the answer, and a text link (one primary button per email stays in the band)."""
    out = ""
    for i, (q, a, lab, href) in enumerate(items):
        top = "" if i == 0 else f"border-top:1px solid {BORDER};"
        out += (f'<tr><td style="padding:18px 0;{top}">'
                f'<p style="margin:0 0 6px;font:800 19px/24px {D};letter-spacing:-.015em;color:{INK};">{q}</p>'
                f'<p style="margin:0 0 8px;font:16px/24px {S};color:{INK};">{a}</p>'
                f'<p style="margin:0;font:15px/22px {S};">{link(lab + " →", href)}</p></td></tr>')
    return row(f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0">{out}</table>', pad)


def free_band(pad="32px 0 0"):
    # Layton (9 Dec, F3): "5% off will be the converter". QA (9 Dec): say plainly it's off member-only deals, not off their order.
    return band("Free membership: nothing to join", "5%", "off member-only deals in our member portal.",
                [("Costs", "Nothing to join"), ("Free shipping", "Over £30 (usually £50)"), ("Loyalty points", "On every order")],
                "Join free", JOIN, pad=pad)


def trust_band(pad="32px 0 0"):
    """E2 (QA 9 Dec): don't repeat E1's free-membership band the next day; reassure instead. Trustpilot figures as of 9 Dec 2026."""
    return band("Still deciding?", f3web.TP_SCORE, f"out of 5 from {f3web.TP_COUNT} reviews on Trustpilot.",
                [("Ask us", "Reply to this email"), ("Call", '<span style="white-space:nowrap;">0330 122 7089</span>'), ("Membership", "Free to join")],
                "Shop now", URL["shop"], pad=pad)


# ---------------- E1 · Welcome (straight away) ----------------
def e1(ctx):
    body = (head(f"Welcome to Evolution Golf{name(ctx)}.",
                 "We're a golf shop run by people who play, and we'd rather help you into the right trolley than the expensive one.")
            + free_band()
            + h2("Buying something bigger?")
            + para(f"Our <b>Annual plan</b> is the full membership: 10% off your first order on the plan, then 10% off one order every month, "
                   f"15% off member portal deals and free shipping over £10. {link('See both plans', JOIN)}", "12px 40px 0")
            + para(f"Not ready yet? Have a look round first: {link('see what&#39;s new', URL['new_in'])}.", "20px 40px 0", TEXT)
            + f3web.trust() + QUESTIONS + END)
    return shell(ctx, body, "Free membership: 5% off member-only deals, free shipping over £30 and points on every order.")


# ---------------- E2 · next day (everyone gets E2 Everything else; E2 Hardware is kept in the builder) ----------------
def e2h(ctx):
    body = (head("The big buys, without the guesswork", "No single product pushed at you. Just how we'd help a mate choose.")
            + qa([("Choosing an electric trolley",
                   "Range: 18-hole lithium suits most golfers; go 36 if you play twice on a Saturday. Boot: will it fold in next to your bag? "
                   "Hills: downhill control matters more than any gadget.", "Browse electric trolleys", URL["electric"]),
                  ("Clubs: get fitted first",
                   "A fitting on a launch monitor sorts out lie, shaft, length and grip before you spend anything.", "Book a fitting", URL["fitting"]),
                  ("Approved used clubs", "The sensible way into better clubs for less.", "See approved used clubs", URL["used"]),
                  ("Spread the cost", "Big buy? Pay in 3 interest-free instalments with Klarna at checkout.", "How Klarna works", URL["klarna"])])
            + trust_band()
            + para("Not sure which way to go? Reply to this email and tell us how you play. A real golfer will answer.", "28px 40px 0")
            + END)
    return shell(ctx, body, "How to choose a trolley, why we fit clubs first, and the used route in.")


def e2e(ctx):
    body = (head("Shoes, jackets and balls, answered", "The three things golfers ask us most, with straight answers from people who play.")
            + qa([("Spiked or spikeless?",
                   "Spiked shoes grip better on wet, hilly winter courses. Spikeless are comfier and work off the course too. "
                   "Plenty of UK golfers keep a pair of each.", "Shop golf shoes", URL["shoes"]),
                  ("Staying dry",
                   "Look for a fully waterproof jacket with taped seams, not just \"water resistant\". Layer underneath so you can swing freely.",
                   "Shop golf clothing", URL["clothing"]),
                  ("Which ball?",
                   "Match the ball to your swing speed. Slower swings usually suit a softer ball; faster swings get more from a firmer tour ball. "
                   "Not sure? Ask us.", "Shop golf balls", URL["balls"])])
            + trust_band()
            + END)
    return shell(ctx, body, "Spiked or spikeless, staying dry, and which ball. Answered straight.")


# ---------------- E3 · From Alex (a plain letter: no header, no band) ----------------
def e3(ctx):
    pp = f'margin:0 0 16px;font:16px/26px {S};color:{INK};'
    hi = "{{ person.first_name|default:'there' }}" if ctx.live else "Sam"
    photo = (f'<td width="88" style="padding-right:16px;vertical-align:top;"><img src="{f3.PHOTOS["A1"]}" width="72" height="72" alt="Alex" '
             f'style="width:72px;height:72px;border-radius:50%;display:block;"></td>')
    body = row(f'<p style="{pp}">Hi {hi},</p>'
               f'<p style="{pp}">Alex here, I run the online side at Evolution Golf. Quick one: if you\'re weighing up a trolley, some clubs or '
               f'anything else, reply to this email and tell me what you play and what you\'re trying to fix. I\'ll give you an honest answer, '
               f'even if it\'s "don\'t buy that".</p>'
               f'<p style="{pp}">No product list in this one. Just the offer of a proper conversation.</p>'
               f'<p style="{pp}">Rather talk? Call us on {PHONE}.</p>'
               f'<table role="presentation" cellpadding="0" cellspacing="0"><tr>{photo}<td style="vertical-align:top;font:16px/24px {S};color:{INK};">'
               f'Alex<br><span style="color:{TEXT};">Head of Ecommerce<br>Evolution Golf</span></td></tr></table>', "40px 40px 32px")
    return shell(ctx, body, "Tell me what you play and what you're trying to fix. I'll give you an honest answer.", top=False)


# ---------------- E4 · Two ways to pay less (non-members only) ----------------
def e4(ctx):
    body = (head("Two ways to pay less at Evolution Golf", "Both are memberships. One's free. The other gives you more off, especially on a bigger order.")
            + h2("Free and the Annual plan, side by side", "32px 40px 0")
            + compare([(a, '<span style="color:#56605b;">No</span>' if f == "Not included" else f, b) for a, f, b in w.COMPARE])
            + band("The Annual plan", "10%", "off your first order on the plan, then off one order every month",
                   [("Example: a £360 first order", "£36 off"), ("Price", "£36 a year")],
                   "Join the Annual plan", JOIN, note="On that example, the year's membership comes back in one order.")
            + para("The Annual plan renews yearly. Cancel from your member portal.", "24px 40px 0", TEXT, 15)
            + para(f"Rather start free? Free membership costs nothing: 5% off member-only deals in the portal and free shipping over £30. "
                   f"{link('Join free', JOIN)}", "16px 40px 0")
            + QUESTIONS + END)
    return shell(ctx, body, "Free membership, or the Annual plan for 10% off one order every month. Here's how they compare.")


BR = "⛳ Evolution Golf"
EMAILS = [
    dict(key="e1", fn=e1, name="E1 · Welcome", timing="Straight away", sender=BR,
         subject="Welcome to Evolution Golf, plus a free way to pay less",
         preview="Free membership: 5% off member-only deals, free shipping over £30 and points on every order.", slots=[]),
    dict(key="e2h", fn=e2h, name="E2 Hardware · Trolleys and clubs", timing="Day 1 · looked at trolleys or clubs", sender=BR,
         subject="Trolleys and clubs: how we'd help you choose", preview="How to choose a trolley, why we fit clubs first, and the used route in.",
         slots=[]),
    dict(key="e2e", fn=e2e, name="E2 Everything else · Most asked", timing="Day 1 · everyone else", sender=BR,
         subject="Three things golfers ask us most", preview="Spiked or spikeless, staying dry, and which ball. Answered straight.", slots=[]),
    dict(key="e3", fn=e3, name="E3 · From Alex", timing="Day 3", sender="Alex at Evolution Golf",
         subject="Got a golf question? Ask me", preview="Tell me what you play and what you're trying to fix. I'll give you an honest answer.", slots=[]),
    dict(key="e4", fn=e4, name="E4 · Two ways to pay less", timing="Day 6 · not a member yet", sender=BR,
         subject="Free or the Annual plan: which suits you?",
         preview="Free membership, or the Annual plan for 10% off one order every month. Here's how they compare.", slots=[]),
]


def build():
    OUT.mkdir(exist_ok=True)
    for e in EMAILS:
        (OUT / f"{e['key']}.html").write_text(e["fn"](Ctx(True)))
        (OUT / f"{e['key']}.preview.html").write_text(e["fn"](Ctx(False)))
    print("f1 (website design):", len(EMAILS), "emails")


if __name__ == "__main__":
    build()
