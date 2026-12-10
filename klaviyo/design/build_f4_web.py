"""F4 Cart abandonment in the website design pack (Layton, 10 Dec 2026: "Start with f4"). Same flow as build_f4.py / evoflows
f4_flow (cart worth £30+ that doesn't reach checkout; E1 after 3 hours for hardware or 1 hour otherwise; E2 next day 09:30;
leaves on starting a checkout, when F3 takes over, or ordering).

Built from F3's approved parts (build_f3_web.py): basket card with "Back to my basket" as the one main button, the green band per
audience, "Good to know", trolley/club advice only when the basket has them, Trustpilot 4.8.
  E1 (not Annual members): a plain reminder, no offer (pack §3.4).  E1m (Annual): their monthly 10% can go on it.
  E2m (Annual): questions + the member band.  E2hi (£300+, not Annual): the Annual plan band (join, or upgrade for Free members).
  E2lo (under £300, not Annual): the free-membership band (5% off member portal deals; points on this basket).
Corrected from the old F4: Free's 5% is off member portal deals, never "off everything" or "this basket"; no "Codes section".

Writes klaviyo/design/f4web/<key>.html (Klaviyo-style tags, translated by klaviyo/evoflows.py) and <key>.preview.html.
Run: python3 klaviyo/design/build_f4_web.py
"""
import pathlib

import build_f2_web as w
import build_f3_web as f3web
from build_f2_web import PORTAL, head, END

OUT = pathlib.Path(__file__).parent / "f4web"
REASON = "You're receiving this because you added something to your basket at evolutiongolf.co.uk."
Ctx = f3web.Ctx


def shell(ctx, body, pre, members=False):
    return w.shell(ctx, body, pre, right=("Member portal", PORTAL) if members else ("Shop", "https://evolutiongolf.co.uk/"),
                   line=REASON, extra=None, delivery=False)


def name(ctx):
    return f3web.name(ctx)


# ---------------- E1: a reminder, no offer ----------------
def e1(ctx):
    body = (head(f"Left something behind{name(ctx)}?", "Your basket's still here when you're ready.")
            + f3web.basket_button(ctx) + f3web.good_to_know(ctx=ctx) + f3web.trust() + END)
    return shell(ctx, body, "Your basket's still here when you're ready.")


def e1m(ctx):
    body = (head(f"Left something behind{name(ctx)}?", "Your basket's still here. If you haven't used this month's 10% yet, it can go on this order.")
            + f3web.basket_button(ctx) + f3web.member_band(ctx) + f3web.good_to_know(member=True) + END)
    return shell(ctx, body, "Your basket's still here. If this month's 10% is unused, it can go on this order.", members=True)


# ---------------- E2: help choosing, and the membership route ----------------
def e2m(ctx):
    body = (head(f"Any questions{name(ctx)}?", "Your basket's below, and we're happy to help you choose.")
            + f3web.basket_button(ctx, big=False) + f3web.checks(ctx) + f3web.member_band(ctx) + f3web.good_to_know(member=True) + END)
    return shell(ctx, body, "We're happy to help you choose. And if this month's 10% is unused, it can go on it.", members=True)


def e2hi(ctx):
    body = (head(f"Still deciding{name(ctx)}?", "We're happy to help you choose, and here's how to take 10% off.")
            + f3web.basket_button(ctx, big=False) + f3web.checks(ctx) + f3web.annual_band(ctx) + f3web.good_to_know(ctx=ctx)
            + f3web.trust() + END)
    return shell(ctx, body, "We're happy to help you choose, and here's how to take 10% off this basket.")


def e2lo(ctx):
    body = (head(f"Still deciding{name(ctx)}?", "We're happy to help you choose. Your basket's below.")
            + f3web.basket_button(ctx, big=False) + f3web.checks(ctx) + f3web.free_band(ctx) + f3web.good_to_know(ctx=ctx)
            + f3web.trust() + END)
    return shell(ctx, body, "We're happy to help you choose. Your basket's saved for you.")


BR = "⛳ Evolution Golf"
EMAILS = [
    dict(key="e1", fn=e1, name="E1 · Left something behind?", timing="Not Annual members · 3 hours (hardware) or 1 hour after adding to basket",
         sender=BR, subject="Left something behind?", preview="Your basket's still here when you're ready.", slots=[]),
    dict(key="e1m", fn=e1m, name="E1 Members · Left something behind?", timing="Annual members · 3 hours (hardware) or 1 hour after",
         sender=BR, subject="Left something behind?", preview="Your basket's still here. If this month's 10% is unused, it can go on this order.", slots=[]),
    dict(key="e2m", fn=e2m, name="E2 Members · Any questions?", timing="Annual members · next day 09:30", sender=BR,
         subject="Any questions about your basket?", preview="We're happy to help you choose. And if this month's 10% is unused, it can go on it.", slots=[]),
    dict(key="e2hi", fn=e2hi, name="E2 £300+ · Still deciding?", timing="Not Annual members, basket £300+ · next day 09:30", sender=BR,
         subject="Still deciding? Here's how to take 10% off", preview="We're happy to help you choose, and here's how to take 10% off this basket.", slots=[]),
    dict(key="e2lo", fn=e2lo, name="E2 Under £300 · Still deciding?", timing="Not Annual members, under £300 · next day 09:30", sender=BR,
         subject="Any questions about your basket?", preview="We're happy to help you choose. Your basket's saved for you.", slots=[]),
]


def build():
    OUT.mkdir(exist_ok=True)
    for e in EMAILS:
        (OUT / f"{e['key']}.html").write_text(e["fn"](Ctx(True)))
        (OUT / f"{e['key']}.preview.html").write_text(e["fn"](Ctx(False)))
    print("f4 (website design):", len(EMAILS), "emails")


if __name__ == "__main__":
    build()
