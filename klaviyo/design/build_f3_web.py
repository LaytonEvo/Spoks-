"""F3 Checkout abandonment in the website design pack (Layton, 9 Dec 2026: "Lets redo f3 now"), after F2.

Same flow and paths as build_f3.py (annual members · non-members £300+ · non-members under £300) and the same approved
clarity rules (4 Dec): "Back to my basket" is the one primary button (a green pill under the basket); membership sits in the
email's one green band with a secondary fern-outline button. Trolley and club advice only when the basket has them, battery
range only for electric trolleys. Facts from the plans page (9 Dec): joining the Annual plan first takes 10% off this basket
(10% off the first order); Free membership = free shipping over £30, 5% off member portal deals, loyalty points.
Klaviyo-style tags (translated by klaviyo/evoflows.py), like every builder.

Writes klaviyo/design/f3web/<key>.html and <key>.preview.html.  Run: python3 klaviyo/design/build_f3_web.py
"""
import pathlib

import build_f2_web as w
import build_f3 as f3
from build_f2_web import GREEN, INK, TEXT, BORDER, SURF, D, S, JOIN, PORTAL, row, head, para, h2, band, pill

OUT = pathlib.Path(__file__).parent / "f3web"
BASKET = "{{ event.extra.checkout_url }}"
REASON = "You're receiving this because you started a checkout at evolutiongolf.co.uk."
PHONE = f'<a href="tel:03301227089" style="color:{GREEN};">0330 122 7089</a>'
# Klaviyo collection titles of electric trolleys (translated to .Tx.Data.has_electric_trolley; push trolleys have no battery)
ELECTRIC = ["Electric Trolleys", "GPS Electric Trolleys", "Remote Electric Trolleys", "Motocaddy Electric Trolleys",
            "Motocaddy Electric Golf Trolleys", "PowaKaddy Electric Trolleys"]
SAMPLE = f3.SAMPLE


class Ctx(w.Ctx):
    def when(self, cond, html, label):
        if self.live:
            return "{% if " + cond + " %}" + html + "{% endif %}"
        note = row(f'<span style="display:inline-block;border:1px dashed {TEXT};border-radius:999px;padding:1px 10px;font:700 11px/18px {S};'
                   f'color:{TEXT};">Only if {label}</span>', "20px 40px 0")
        return note + html


def name(ctx):
    return w.name(ctx)


def value(ctx):
    return "£{{ event|lookup:'$value'|floatformat:2 }}" if ctx.live else "£799.00"


def shell(ctx, body, pre, members=False):
    return w.shell(ctx, body, pre, right=("Member portal", PORTAL) if members else ("Shop", "https://evolutiongolf.co.uk/"),
                   line=REASON, extra=None, delivery=False)


def is_free(ctx, yes, no):
    if ctx.live:
        return "{% if person|lookup:'MemberTier' == 'Free' %}" + yes + "{% else %}" + no + "{% endif %}"
    return no + row(f'<span style="display:inline-block;border:1px dashed {TEXT};border-radius:999px;padding:1px 10px;font:700 11px/18px {S};'
                    f'color:{TEXT};">Free members see this instead</span>', "20px 40px 0") + yes


def free_line(ctx, text):
    return ("{% if person|lookup:'MemberTier' == 'Free' %}" + text + "{% endif %}") if ctx.live else ""


# ---------------- the basket (the pack's ProductCard: cut-out on a mist tile, name, quantity, price) ----------------
def basket(ctx, big=True):
    if ctx.live:
        t, q, pr, img = "{{ item.product.title }}", "{{ item.quantity }}", "£{{ item.line_price|floatformat:2 }}", "{{ item.product.images.0.src }}"
        o, c = "{% for item in event.extra.line_items %}", "{% endfor %}"
    else:
        t, q, pr, img, o, c = SAMPLE["title"], SAMPLE["qty"], SAMPLE["price"], SAMPLE["img"], "", ""
    size = 80
    rows = (f'{o}<tr><td width="{size + 16}" valign="middle" style="width:{size + 16}px;padding:12px 16px 12px 0;border-bottom:1px solid {BORDER};">'
            + ("{% if item.product.images.0.src %}" if ctx.live else "") + (f'<table role="presentation" cellpadding="0" cellspacing="0"><tr><td bgcolor="#ffffff" style="background:#ffffff;border:1px solid {BORDER};border-radius:16px;padding:6px;">'
            f'<img src="{img}" width="{size - 14}" height="{size - 14}" alt="{t}" style="width:{size - 14}px;height:{size - 14}px;display:block;"></td></tr></table>' if (ctx.live or img) else "")
            + (f'{{% else %}}<table role="presentation" cellpadding="0" cellspacing="0"><tr><td bgcolor="{SURF}" width="{size}" height="{size}" '
               f'style="background:{SURF};border-radius:16px;width:{size}px;height:{size}px;font-size:0;line-height:0;">&nbsp;</td></tr></table>{{% endif %}}'
               if ctx.live else "") + '</td>'
            f'<td valign="middle" style="padding:12px 0;border-bottom:1px solid {BORDER};font:15px/22px {S};color:{INK};">'
            f'<span style="font:800 16px/21px {D};letter-spacing:-.01em;color:{INK};">{t}</span><br><span style="color:{TEXT};">Qty {q}</span></td>'
            f'<td align="right" valign="middle" style="padding:12px 0 12px 12px;border-bottom:1px solid {BORDER};font:800 17px/22px {D};color:{INK};white-space:nowrap;">{pr}</td></tr>{c}')
    return row(f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="border-top:1px solid {BORDER};">{rows}</table>', "24px 40px 0")


def basket_button(ctx, big=True):
    return basket(ctx, big) + row(pill("Back to my basket", BASKET), "22px 40px 0")


def facts(rows, heading="Good to know before you check out", pad="36px 40px 0"):
    out = ""
    for i, (label, text) in enumerate(rows):
        top = f"border-top:1px solid {BORDER};"
        out += (f'<tr><td width="34%" valign="top" style="width:34%;padding:12px 12px 12px 0;{top}font:700 15px/21px {S};color:{INK};">{label}</td>'
                f'<td valign="top" style="padding:12px 0;{top}font:15px/22px {S};color:{INK};">{text}</td></tr>')
    return h2(heading, pad) + row(f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0">{out}</table>', "14px 40px 0")


def good_to_know(member=False, ctx=None, lead=True):
    plain = "Free UK delivery on orders over £50."
    if not member and ctx is not None and ctx.live:
        plain = "{% if person|lookup:'MemberTier' == 'Free' %}Free on orders over £30, as a free member.{% else %}" + plain + "{% endif %}"
    rows = [("Delivery", "Free on orders over £10, as an Annual plan member." if member else plain)]
    if member:
        rows.append(("Returns", "Four free returns a year."))
    rows += [("Paying for it", "Pay in 3 interest-free instalments with Klarna at checkout."),
             ("Questions?", (f"Not sure it's the right one, or seen it cheaper? " if lead else "") + f"Reply to this email or call us on {PHONE}. "
                            "We'll help you choose, and see if we can match a lower price.")]
    return facts(rows)


# Trustpilot profile as Layton showed it on 9 Dec 2026: 4.8 from 636 reviews. Update both if the profile moves; the score is
# always printed beside the stars (stars alone would read as a 5.0 rating). Five full stars is how Trustpilot itself shows 4.8.
TP_SCORE, TP_COUNT, TP_URL = "4.8", "636", "https://uk.trustpilot.com/review/evolutiongolf.co.uk"


def trust():
    star = ('<td width="22" height="22" bgcolor="#00b67a" align="center" valign="middle" style="width:22px;height:22px;background:#00b67a;'
            'color:#ffffff;font:16px/22px Arial,sans-serif;text-align:center;">&#9733;</td><td width="2" style="width:2px;font-size:0;">&nbsp;</td>')
    stars = f'<table role="presentation" cellpadding="0" cellspacing="0"><tr>{star * 5}</tr></table>'
    return row(f'<table role="presentation" cellpadding="0" cellspacing="0"><tr><td valign="middle" style="padding:0 12px 0 0;">'
               f'<a href="{TP_URL}" style="text-decoration:none;">{stars}</a></td>'
               f'<td valign="middle" style="font:15px/22px {S};color:{INK};"><b>{TP_SCORE} out of 5</b> from {TP_COUNT} reviews on '
               f'<a href="{TP_URL}" style="color:{GREEN};font-weight:700;">Trustpilot</a></td></tr></table>', "28px 40px 0")


def checks(ctx, neither=True):
    """Trolley checks (battery range for electric trolleys only) and club advice, each only when the basket has them."""
    def step(label, text):
        return (f'<tr><td width="22%" valign="top" style="width:22%;padding:12px 12px 12px 0;border-top:1px solid {BORDER};font:800 16px/22px {D};color:{GREEN};">{label}</td>'
                f'<td valign="top" style="padding:12px 0;border-top:1px solid {BORDER};font:15px/22px {S};color:{INK};">{text}</td></tr>')
    rng = step("Range", "Does the battery cover your usual round with margin? 18-hole lithium suits most; go for a 36-hole battery "
                        "if you play twice on a Saturday.")
    rng = ("{% if " + f3.has(ELECTRIC) + " %}" + rng + "{% endif %}") if ctx.live else rng
    trolley = (h2("Buying a trolley?", "36px 40px 0")
               + row(f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0">{rng}'
                     + step("Boot", "Fold it in your head: will it go in with your bag?")
                     + step("Hills", "If your course has them, downhill control matters more than any gadget.") + '</table>', "14px 40px 0")
               )
    clubs = (h2("Buying clubs?", "36px 40px 0")
             + para("Shaft, length, lie and grip all make a difference, and we'll help you get the right spec. Near Ringwood? A fitting on "
                    "our launch monitor sorts it out before you commit.", "12px 40px 0"))
    out = ctx.when(f3.has(f3.TROLLEYS), trolley, "the basket has a trolley") + ctx.when(f3.has(f3.CLUBS), clubs, "the basket has new clubs")
    if neither and ctx.live:
        out += ("{% if " + f3.has_none(f3.TROLLEYS + f3.CLUBS) + " %}"
                + para("Not sure about size or which one to pick? Reply to this email and a golfer on our team will help.", "28px 40px 0")
                + "{% endif %}")
    return out


# ---------------- the membership band for each path ----------------
def annual_band(ctx):
    """£300+: join (or, for Free members, upgrade to) the Annual plan first and 10% comes off this basket (the first order on the plan)."""
    note = ("The Annual plan is £36 a year and renews yearly. Cancel from your member portal. "
            "Member discounts can't be combined with other offers.")
    rows = [("Then every month", "10% off one order"), ("Free shipping", "Orders over £10"), ("Free returns", "Four a year")]
    join = band("Join the Annual plan first and get", "10%", f"off this {value(ctx)} basket", rows,
                "Join the Annual plan first", JOIN, note=note, outline=True)
    up = band("Upgrade to the Annual plan first and get", "10%", f"off this {value(ctx)} basket", rows,
              "Upgrade to the Annual plan first", JOIN, note=note, outline=True)
    return is_free(ctx, up, join)


def member_band(ctx):
    return band("As an Annual plan member, you get", "10%", "off one order this month, if you haven't used it yet. It's in your member portal.",
                [("Member portal deals", "15% off"), ("Giveaway", "One entry a month")], "Open my member portal", PORTAL, outline=True)


CODE_NOTE = "Your code shows on screen when you join, and stays in your member portal under Codes. One use; it can't be combined with other discounts."


def free_band(ctx):
    """Non-members: join free; Free members see their own benefits (no upsell here: the £36 would be hidden)."""
    # Luke, 12 Dec 2026: a free join gets a one-use 5% code for the first order as a member, shown on screen and kept in the portal
    # under Codes (Layton, 14 Dec: no expiry; later: Free gets exclusive portal deals, no 5% on them). 9 Dec QA: no claim about this basket's shipping.
    join = band("Become a free member and get", "5%", "off your first order as a member. It can go on this basket.",
                [("Costs", "Nothing to join"), ("Member deals", "Exclusive, in your portal"), ("Member shipping", "Free over £30")],
                "Join free, then check out", JOIN, outline=True, note=CODE_NOTE)
    # QA 14 Dec: lead with the code (it can go on the basket); portal deals second. Members who joined before 12 Dec have no code.
    # Layton, 14 Dec: no "5% off portal deals" (Free gets exclusive deals in the portal). Members who joined before 12 Dec may have no
    # code, so the band only says it can go on this basket if it's in their portal.
    mine = band("As a free member, you get", "5%", "off your first order as a member. If your code is in your member portal, under Codes, it can go on this basket.",
                [("Free shipping", "Over £30"), ("Member deals", "Exclusive, in your portal"), ("This basket", "Earns loyalty points")],
                "Open my member portal", PORTAL, outline=True)
    return is_free(ctx, mine, join)


def soft_band(ctx, kicker="It's free to join. Become a member and get"):
    """Layton, 10 Dec 2026: "softer: 5% off if you join as a member and you don't need to pay to join; when they join, the member flow
    (F2 Free) convinces them to go Annual." Every non-Annual basket, any value (F3 and F4). Free members see free_band's own version.
    14 Dec 2026: the 5% is now the new member's first-order code (Luke, 12 Dec), so it can go on the basket they left."""
    join = band(kicker, "5%", "off your first order as a member. It can go on this basket.",
                [("Joining fee", "None"), ("Member deals", "Exclusive, in your portal"), ("Member shipping", "Free over £30")],
                "Join free, then check out", JOIN, outline=True, note=CODE_NOTE)
    return is_free(ctx, free_band(ctx), join)


# ---------------- Annual members ----------------
def e1m(ctx):
    body = (head(f"Your basket's saved{name(ctx)}", "It's ready when you are.")
            + basket_button(ctx) + member_band(ctx) + good_to_know(member=True) + w.END)
    return shell(ctx, body, "It's ready when you are. If this month's 10% is unused, it can go on it.", members=True)


def e2m(ctx):
    body = (head(f"Any questions{name(ctx)}?", "Your basket's below, and we're happy to help you choose.")
            + basket_button(ctx, big=False) + checks(ctx) + member_band(ctx) + good_to_know(member=True, lead=False) + w.END)
    return shell(ctx, body, "We're happy to help you choose. And if this month's 10% is unused, it can go on it.", members=True)


# ---------------- Non-members, £300+ ----------------
def e1hi(ctx):
    body = (head(f"Your basket's saved{name(ctx)}", "It's ready when you are.")
            + basket_button(ctx) + soft_band(ctx) + good_to_know(ctx=ctx) + trust() + w.END)
    return shell(ctx, body, "It's ready when you are, and here's what membership gets you.")


def e2hi(ctx):
    body = (head(f"Any questions{name(ctx)}?", "We're happy to help you choose. Your basket's below.")
            + basket_button(ctx, big=False) + checks(ctx) + soft_band(ctx, "While you decide: it's free to join, and you get")
            + good_to_know(ctx=ctx, lead=False) + trust() + w.END)
    return shell(ctx, body, "We're happy to help you choose. Your basket's below.")


def e3h(ctx):
    """From Alex (£300+ non-members): a plain letter, no header or band; the basket is a text link."""
    pp = f'margin:0 0 16px;font:16px/26px {S};color:{INK};'
    hi = "{{ person.first_name|default:'there' }}" if ctx.live else "Sam"
    prod = (('{% if event.extra.line_items.0.product.title %}the ' + "{{ event.extra.line_items.0.product.title }}" + '{% else %}something in your basket{% endif %}')
            if ctx.live else "the " + SAMPLE["title"])
    photo = (f'<td width="88" style="padding-right:16px;vertical-align:top;"><img src="{f3.PHOTOS["A1"]}" width="72" height="72" alt="Alex" '
             f'style="width:72px;height:72px;border-radius:50%;display:block;"></td>')
    body = row(f'<p style="{pp}">Hi {hi},</p>'
               f'<p style="{pp}">It\'s Alex from Evolution Golf. I can see you were looking at {prod}.</p>'
               f'<p style="{pp}">If you\'re not sure it\'s the right choice for you, just reply to this email with your course and how you play, '
               f'and I\'ll give you a straight answer. If something cheaper would do the job, I\'ll say so. And if you\'ve seen it cheaper '
               f'elsewhere, tell me and I\'ll see if we can match it.</p>'
               f'<p style="{pp}">Prefer to talk? Call us on {PHONE}.</p>'
               f'<p style="{pp}">If you\'ve already bought elsewhere, no problem at all. Ignore this one.</p>'
               f'<p style="{pp}">Your basket\'s still saved: <a href="{BASKET if ctx.live else "#"}" style="color:{GREEN};font-weight:700;">Back to my basket</a></p>'
               f'<table role="presentation" cellpadding="0" cellspacing="0"><tr>{photo}<td style="vertical-align:top;font:16px/24px {S};color:{INK};">'
               f'Alex<br><span style="color:{TEXT};">Head of Ecommerce<br>Evolution Golf</span></td></tr></table>', "40px 40px 32px")
    return w.shell(ctx, body, "Tell me your course and how you play and I'll tell you if it's the right one.", line=REASON, extra=None, top=False)


# ---------------- Non-members, under £300 ----------------
def e1lo(ctx):
    body = (head(f"Your basket's saved{name(ctx)}", "It's ready when you are.")
            + basket_button(ctx) + soft_band(ctx) + good_to_know(ctx=ctx) + trust() + w.END)
    return shell(ctx, body, "It's ready when you are, and here's what membership gets you.")


def e2lo(ctx):
    body = (head(f"Any questions{name(ctx)}?", "We're happy to help you choose. Your basket's below.")
            + basket_button(ctx, big=False) + checks(ctx) + soft_band(ctx, "While you decide: it's free to join, and you get")
            + good_to_know(ctx=ctx, lead=False) + trust() + w.END)
    return shell(ctx, body, "We're happy to help you choose. Your basket's below.")


def e3lo(ctx):
    body = (head("Your basket's still here", "Pick up where you left off. We'll stop reminding you after this one.")
            + basket_button(ctx, big=False) + soft_band(ctx, "Still thinking? Join free and get") + good_to_know(ctx=ctx) + trust() + w.END)
    return shell(ctx, body, "Your basket's still saved. Pick up where you left off.")


BR, ALEX = "⛳ Evolution Golf", "Alex at Evolution Golf"
SAVED = "Your basket's saved{% if person.first_name %}, {{ person.first_name }}{% endif %}"
EMAILS = [
    dict(key="e1m", fn=e1m, name="E1 Members · Your basket's saved", timing="Annual members · 1 hour after checkout", sender=BR,
         subject="Your basket's saved", preview="It's ready when you are. If this month's 10% is unused, it can go on it.", slots=[]),
    dict(key="e2m", fn=e2m, name="E2 Members · Any questions?", timing="Annual members · next day 09:30", sender=BR,
         subject="Any questions about your basket?", preview="We're happy to help you choose. And if this month's 10% is unused, it can go on it.", slots=[]),
    dict(key="e1hi", fn=e1hi, name="E1 £300+ · Your basket's saved", timing="Non-members, basket £300+ · 1 hour after checkout", sender=BR,
         subject=SAVED, preview="It's ready when you are, and here's what membership gets you.", slots=[]),
    dict(key="e2hi", fn=e2hi, name="E2 £300+ · Any questions?", timing="Non-members, basket £300+ · next day 09:30", sender=BR,
         subject="Any questions before you buy?", preview="We're happy to help you choose. Your basket's below.", slots=[]),
    dict(key="e3h", fn=e3h, name="E3 £300+ · From Alex", timing="Non-members, basket £300+ · day 3, 09:30", sender=ALEX,
         subject="Want a second opinion on that?", preview="Tell me your course and how you play and I'll tell you if it's the right one.", slots=[]),
    dict(key="e1lo", fn=e1lo, name="E1 Under £300 · Your basket's saved", timing="Non-members, under £300 · 1 hour after checkout", sender=BR,
         subject=SAVED, preview="It's ready when you are, and here's what membership gets you.", slots=[]),
    dict(key="e2lo", fn=e2lo, name="E2 Under £300 · Any questions?", timing="Non-members, under £300 · next day 09:30", sender=BR,
         subject="Any questions before you check out?", preview="We're happy to help you choose. Your basket's below.", slots=[]),
    dict(key="e3lo", fn=e3lo, name="E3 Under £300 · Last nudge", timing="Non-members, under £300 · day 3, 17:30", sender=BR,
         subject="Still in your basket", preview="Your basket's still saved. Pick up where you left off.", slots=[]),
]


def build():
    OUT.mkdir(exist_ok=True)
    for e in EMAILS:
        (OUT / f"{e['key']}.html").write_text(e["fn"](Ctx(True)))
        (OUT / f"{e['key']}.preview.html").write_text(e["fn"](Ctx(False)))
    print("f3 (website design):", len(EMAILS), "emails")


if __name__ == "__main__":
    build()
