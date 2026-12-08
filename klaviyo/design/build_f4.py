"""F4 Cart abandonment, in the editorial design (built 8 Dec 2026 for Evoflows; Layton: "Yes, start on F4").

Pack §3.4 Flow 4, with the F3 clarity patterns (Layton, 4 Dec 2026) and the two-group rule (Layton, 1 Oct 2026):
  Trigger: a cart worth £30+ that doesn't reach checkout. Hardware carts (trolleys, clubs, used clubs) get E1 after 3 hours,
  everything else after 1 hour; E2 next day 09:30. Leaves on starting a checkout (F3 takes over) or ordering.
  E1 is a plain reminder: the basket and one button, no offer. E2 is the membership route, as in F3:
    annual members: their monthly 10% can go on it; non-members £300+: join first and 10% comes off this basket;
    under £300: Free membership's 5% (Free members: "your 5% works on this basket").
  Trolley and club advice shows only when the cart has them. No codes (the pack's coded FALLBACK path isn't built: Layton chose
  member pricing). The pack's "free delivery over £30" is out of date: £50, or £10 for members.
Writes klaviyo/design/f4/<key>.html (Klaviyo-style tags, translated by klaviyo/evoflows.py) and <key>.preview.html.

Run: python3 klaviyo/design/build_f4.py
"""
import pathlib

import build_f3_b as b
import build_f1 as f1
import build_f2 as f2
from build_f1 import intro, p, text_row, member_note, PHOTOS
from build_f3 import Ctx, name_suffix, basket_button, basket_facts, checks, annual_panel, free_panel

OUT = pathlib.Path(__file__).parent / "f4"
REASON = "you added something to your basket at evolutiongolf.co.uk"


def footer(ctx):
    return f1.footer(ctx, REASON)


def close(ctx):
    return b.trust() + footer(ctx)


# ---------------- Email 1: a reminder, no offer ----------------
def e1(ctx):
    body = (intro("Your basket", f"Left something behind{name_suffix(ctx)}?", "We've kept your basket for you.")
            + basket_button(ctx) + basket_facts(ctx) + close(ctx))
    return f1.shell(ctx, body, "We've kept your basket. Pick up where you left off.")


def e1m(ctx):
    body = (f2.intro("Your basket", f"Left something behind{name_suffix(ctx)}?",
                     "We've kept your basket. If this month's 10% is unused, it can go on it.", card=True)
            + basket_button(ctx)
            + text_row(p("Your code is in the Codes section of your member portal. " + f1.link("Open my member portal", f2.PORTAL), 15,
                         margin="0"), "20px 48px 0")
            + basket_facts(ctx, member=True) + text_row("", "0 0 40px") + footer(ctx))
    return f1.shell(ctx, body, "We've kept your basket. If this month's 10% is unused, it can go on it.", members=True)


# ---------------- Email 2: the membership route ----------------
def e2m(ctx):
    body = (f2.intro("Before you buy", "A few quick checks", "", card=True)
            + basket_button(ctx, big=False)
            + member_note(ctx, "Your monthly 10%", "If this month's 10% is unused, it can go on this order. Your code is in your member portal.",
                          "Open my member portal", f2.PORTAL)
            + checks(ctx) + text_row("", "0 0 40px") + footer(ctx))
    return f1.shell(ctx, body, "A few quick checks before you buy, and your 10% if it's unused.", members=True)


def e2hi(ctx):
    body = (intro("Still thinking it over?", f"Your basket's saved{name_suffix(ctx)}")
            + basket_button(ctx, big=False) + annual_panel(ctx) + checks(ctx) + close(ctx))
    return f1.shell(ctx, body, "Join first and 10% comes off your basket. Then 10% off one order every month.")


def e2lo(ctx):
    body = (intro("Still thinking it over?", f"Your basket's saved{name_suffix(ctx)}")
            + basket_button(ctx, big=False) + free_panel(ctx) + checks(ctx) + close(ctx))
    return f1.shell(ctx, body, "5% off everything with free membership, this basket included.")


BR = "⛳ Evolution Golf"
EMAILS = [
    dict(key="e1", fn=e1, name="E1 · Left something behind?", timing="Not annual members · 3 hours (hardware) or 1 hour after adding to basket",
         sender=BR, subject="Left something behind?", preview="We've kept your basket. Pick up where you left off.", slots=[]),
    dict(key="e1m", fn=e1m, name="E1 Members · Left something behind?", timing="Annual members · 3 hours (hardware) or 1 hour after",
         sender=BR, subject="Left something behind?", preview="We've kept your basket. If this month's 10% is unused, it can go on it.", slots=[]),
    dict(key="e2m", fn=e2m, name="E2 Members · Quick checks", timing="Annual members · next day 09:30", sender=BR,
         subject="A few quick checks before you buy", preview="A few quick checks before you buy, and your 10% if it's unused.", slots=[]),
    dict(key="e2hi", fn=e2hi, name="E2 £300+ · Save 10% on this basket", timing="Non-members, basket £300+ · next day 09:30", sender=BR,
         subject="Save 10% on your basket", preview="Join first and 10% comes off your basket. Then 10% off one order every month.", slots=[]),
    dict(key="e2lo", fn=e2lo, name="E2 Under £300 · 5% off, free", timing="Non-members, under £300 · next day 09:30", sender=BR,
         subject="5% off your basket", preview="5% off everything with free membership, this basket included.", slots=[]),
]


def build():
    OUT.mkdir(exist_ok=True)
    for f in OUT.glob("*.html"):
        f.unlink()
    live = {"logo": b.LIVE["logo"], "roundel": b.LIVE["roundel"], **PHOTOS}
    for e in EMAILS:
        (OUT / f"{e['key']}.html").write_text(e["fn"](Ctx(live, "now", True, {}, live=True)))
        (OUT / f"{e['key']}.preview.html").write_text(e["fn"](Ctx(live, "now", True, {}, live=False)))
    print("f4:", len(EMAILS), "emails")


if __name__ == "__main__":
    build()
