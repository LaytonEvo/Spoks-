"""F4 Cart abandonment in the website design pack (Layton, 10 Dec 2026: "Start with f4"). Same flow as build_f4.py / evoflows
f4_flow (cart worth £30+ that doesn't reach checkout; E1 after 3 hours for hardware or 1 hour otherwise; E2 next day 09:30;
leaves on starting a checkout, when F3 takes over, or ordering).

Built from F3's approved parts (build_f3_web.py): basket card with "Back to my basket" as the one main button, the green band per
audience, "Good to know", trolley/club advice only when the basket has them, Trustpilot 4.8.
  E1 by audience and basket value, as F3 (Layton, 10 Dec 2026): E1hi the Annual plan band, E1lo the free-membership band, E1m the
  member band (the pack's plain-reminder E1 replaced on Layton's call).
  E2m (Annual): questions + the member band.  E2hi (£300+, not Annual): the Annual plan band (join, or upgrade for Free members).
  E2lo (under £300, not Annual): the free-membership band (5% off member portal deals; points on this basket).
Corrected from the old F4: Free's 5% is off member portal deals, never "off everything" or "this basket"; no "Codes section".

Writes klaviyo/design/f4web/<key>.html (Klaviyo-style tags, translated by klaviyo/evoflows.py) and <key>.preview.html.
Run: python3 klaviyo/design/build_f4_web.py
"""
import pathlib

import build_f2_web as w
import build_f3 as f3
import build_f3_web as f3web
import build_f9_web as f9web
from build_f2_web import PORTAL, JOIN, INK, S, row, head, band, END

OUT = pathlib.Path(__file__).parent / "f4web"
REASON = "You're receiving this because you added something to your basket at evolutiongolf.co.uk."
Ctx = f3web.Ctx


def shell(ctx, body, pre, members=False):
    return w.shell(ctx, body, pre, right=("Member portal", PORTAL) if members else ("Shop", "https://evolutiongolf.co.uk/"),
                   line=REASON, extra=None, delivery=False)


def name(ctx):
    return f3web.name(ctx)


# QA 10 Dec: F4's own pieces, so F4 doesn't read as a copy of F3 (someone can get both) and sells the plan with its full list
def checks(ctx):
    """F3's trolley/club advice, without its 'tell us how you play' line (meaningless for gloves or a bag); a plain ask instead."""
    ask = row(f'<p style="margin:0;font:16px/24px {S};color:{INK};">Not sure about size or which one to pick? Reply to this email and a golfer '
              f'on our team will help.</p>', "28px 40px 0")
    other = ("{% if " + f3.has_none(f3.TROLLEYS + f3.CLUBS) + " %}" + ask + "{% endif %}") if ctx.live else ask
    return f3web.checks(ctx, neither=False) + other


def annual_band(ctx):
    """Join (or, for Free members, upgrade to) the Annual plan before checking out: everything it includes, price first (as F9)."""
    note = "Members log in to our member portal for member deals and their loyalty points. " + f9web.RENEW
    join = band("Join the Annual plan first and get", "10%", f"off this {f3web.value(ctx)} basket", f9web.ANNUAL_ROWS,
                "Join the Annual plan first", JOIN, note=note, outline=True)
    up = band("Upgrade to the Annual plan first and get", "10%", f"off this {f3web.value(ctx)} basket", f9web.ANNUAL_ROWS,
              "Upgrade to the Annual plan first", JOIN, note=f9web.RENEW, outline=True)
    return f3web.is_free(ctx, up, join)


# ---------------- E1 (Layton, 10 Dec 2026: "follow the checkout abandonment" — promote membership from the first email, as F3) ----------------
def e1hi(ctx):
    body = (head(f"Left something behind{name(ctx)}?", "Your basket's saved. And if you join the Annual plan before you check out, 10% comes off it.")
            + f3web.basket_button(ctx) + annual_band(ctx) + f3web.good_to_know(ctx=ctx) + f3web.trust() + END)
    return shell(ctx, body, "Your basket's saved. On the £36 Annual plan, 10% comes off this order.")


def e1lo(ctx):
    body = (head(f"Left something behind{name(ctx)}?", "Your basket's still here when you're ready.")
            + f3web.basket_button(ctx) + f3web.free_band(ctx) + f3web.good_to_know(ctx=ctx) + f3web.trust() + END)
    return shell(ctx, body, "Your basket's saved. Free membership costs nothing and gets you 5% off member portal deals.")


def e1m(ctx):
    body = (head(f"Left something behind{name(ctx)}?", "Your basket's still here when you're ready.")
            + f3web.basket_button(ctx) + f3web.member_band(ctx) + f3web.good_to_know(member=True) + END)
    return shell(ctx, body, "It's all still there. If this month's 10% is unused, it can go on this order.", members=True)


# ---------------- E2: help choosing, and the membership route ----------------
def e2m(ctx):
    body = (head(f"Still thinking it over{name(ctx)}?", "Your basket's saved below. Ask us anything before you decide: just reply to this email.")
            + f3web.basket_button(ctx, big=False) + checks(ctx) + f3web.member_band(ctx) + f3web.good_to_know(member=True, lead=False) + END)
    return shell(ctx, body, "Your basket's saved, and we're here if you have a question.", members=True)


def e2hi(ctx):
    body = (head(f"Still deciding{name(ctx)}?", "Ask us anything before you decide. And if you're buying, the Annual plan takes 10% off this order.")
            + f3web.basket_button(ctx, big=False) + checks(ctx) + annual_band(ctx) + f3web.good_to_know(ctx=ctx, lead=False)
            + f3web.trust() + END)
    return shell(ctx, body, "Happy to help you choose. On the £36 Annual plan, 10% comes off this order.")


def e2lo(ctx):
    body = (head(f"Still deciding{name(ctx)}?", "Your basket's saved below. If something's holding you back, reply and ask.")
            + f3web.basket_button(ctx, big=False) + checks(ctx) + f3web.free_band(ctx) + f3web.good_to_know(ctx=ctx, lead=False)
            + f3web.trust() + END)
    return shell(ctx, body, "Your basket's saved. Reply with any question and we'll help you choose.")


BR = "⛳ Evolution Golf"
EMAILS = [
    dict(key="e1hi", fn=e1hi, name="E1 £300+ · Left something behind?", timing="Not Annual members, basket £300+ · 3 hours (hardware) or 1 hour after",
         sender=BR, subject="Left something behind?", preview="Your basket's saved. On the £36 Annual plan, 10% comes off this order.", slots=[]),
    dict(key="e1lo", fn=e1lo, name="E1 Under £300 · Left something behind?", timing="Not Annual members, under £300 · 3 hours (hardware) or 1 hour after",
         sender=BR, subject="Left something behind?", preview="Your basket's saved. Free membership costs nothing and gets you 5% off member portal deals.", slots=[]),
    dict(key="e1m", fn=e1m, name="E1 Members · Left something behind?", timing="Annual members · 3 hours (hardware) or 1 hour after",
         sender=BR, subject="Left something behind?", preview="It's all still there. If this month's 10% is unused, it can go on this order.", slots=[]),
    dict(key="e2m", fn=e2m, name="E2 Members · Still thinking it over?", timing="Annual members · next day 09:30", sender=BR,
         subject="Still thinking it over?", preview="Your basket's saved, and we're here if you have a question.", slots=[]),
    dict(key="e2hi", fn=e2hi, name="E2 £300+ · Still deciding?", timing="Not Annual members, basket £300+ · next day 09:30", sender=BR,
         subject="Still deciding on your basket?", preview="Happy to help you choose. On the £36 Annual plan, 10% comes off this order.", slots=[]),
    dict(key="e2lo", fn=e2lo, name="E2 Under £300 · Still deciding?", timing="Not Annual members, under £300 · next day 09:30", sender=BR,
         subject="Still deciding on your basket?", preview="Your basket's saved. Reply with any question and we'll help you choose.", slots=[]),
]


def build():
    OUT.mkdir(exist_ok=True)
    for e in EMAILS:
        (OUT / f"{e['key']}.html").write_text(e["fn"](Ctx(True)))
        (OUT / f"{e['key']}.preview.html").write_text(e["fn"](Ctx(False)))
    print("f4 (website design):", len(EMAILS), "emails")


if __name__ == "__main__":
    build()
