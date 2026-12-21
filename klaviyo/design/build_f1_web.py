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


CODE_NOTE = "Your code shows on screen when you join, and stays in your member portal under Codes. One use; it can't be combined with other discounts."


def free_band(pad="32px 0 0"):
    # Layton (9 Dec, F3): "5% off will be the converter". QA (9 Dec): say plainly it's off member-only deals, not off their order.
    # Luke, 12 Dec 2026: a free join gets a one-use 5% code for the first order as a member (Layton, 14 Dec: no expiry)
    return band("Become a free member and get", "5%", "off your first order as a member.",
                [("Joining fee", "Free"), ("Member deals", "Exclusive, in your portal"), ("Free shipping", "Over £30 (usually £50)"),
                 ("Loyalty points", "On every order")],
                "Join free", JOIN, pad=pad, note=CODE_NOTE)


def trust_band(pad="32px 0 0"):
    """E2 (QA 9 Dec): don't repeat E1's free-membership band the next day; reassure instead. Trustpilot figures as of 9 Dec 2026."""
    return band("Shop with confidence", f3web.TP_SCORE, f"out of 5 from {f3web.TP_COUNT} reviews on Trustpilot.",
                [("Reviews", f'<a href="{f3web.TP_URL}" style="color:#a7e3c3;">Read them</a>'), ("Free UK shipping", "Over £50 (£30 Free, £10 Annual)")], "Shop now", URL["shop"], pad=pad)


# ---------------- E1 · Welcome (straight away) ----------------
# Layton (9 Dec): "welcome then 'join' appears contradicting without context that we have a members portal ... The full list of
# benefits should be promoted too." So: say what membership is first, then both ways in, each with its full list (plans page facts).
ANNUAL_ROWS = [("Off your first order on the plan", "10%"), ("Then one order every month", "10% off"), ("Member portal deals", "Exclusive, improved"),
               ("Free shipping", "Over £10"), ("Free returns", "Four a year"), ("Giveaway", "One entry a month"), ("Loyalty points", "1.25x points"),
               ("Partner perks", "Included"), ("Trade-in bonus", "+5% after 60 days"), ("Price", "£36 a year")]


def start_band():
    """Layton, 21 Dec 2026: drop the 5% membership band from E1 ("the customer is aware of this whilst they signed up": the
    sign-up form promises it and shows the code). The one green band now says where to start, led by our core category."""
    return band("New here? Start with what we know best", "Trolleys", "Electric trolleys are our speciality.",
                [("Electric trolleys", f'<a href="{URL["electric"]}" style="color:#a7e3c3;">Shop the range</a>'),
                 ("Custom fitting", f'<a href="{URL["fitting"]}" style="color:#a7e3c3;">Book a fitting</a>'),
                 ("Approved used clubs", f'<a href="{URL["used"]}" style="color:#a7e3c3;">See what\'s in</a>'),
                 ("Trade-in", f'<a href="{URL["trade_in"]}" style="color:#a7e3c3;">Your old clubs towards new</a>')],
                "Shop electric trolleys", URL["electric"])


def old_e1_offer():
    """Non-members: where to start, then the Annual plan in plain text (no free-join pitch: they've just signed up)."""
    return (para("You're on our mailing list now, so you'll hear from us about new kit and golf advice.", "20px 40px 0")
            + start_band()
            + h2("Want more? The Annual plan")
            + para("Our full membership, for when you're buying more. Your first order on the plan gets 10% off, then one order every month.", "10px 40px 0")
            + w.facts(ANNUAL_ROWS)
            + para("The Annual plan renews yearly. Cancel from your member portal.", "12px 40px 0", TEXT, 15)
            + para(link("Join the Annual plan →", JOIN), "12px 40px 0"))


def free_member_e1():
    """Free members (footer, blog and pop-up sign-ups join free, 14 Dec 2026): where to start, a one-line pointer to their code,
    and the Annual plan as the next step."""
    return (para("You're on our mailing list now, so you'll hear from us about new kit and golf advice. You're also a free "
                 f"<b>Evolution Golf member</b>: your 5% first-order code is in your {link('member portal', w.PORTAL)}, under Codes.", "20px 40px 0")
            + start_band()
            + h2("Want more? The Annual plan")
            + para("Our full membership, for when you're buying more. Everything in Free, plus the list below. Upgrade and your 5% code "
                   "becomes 10% off your first order on the plan.", "10px 40px 0")
            + w.facts(ANNUAL_ROWS)
            + para("The Annual plan renews yearly. Cancel from your member portal.", "12px 40px 0", TEXT, 15)
            + para(link("Upgrade to the Annual plan →", JOIN), "12px 40px 0"))


def annual_member_e1():
    """Layton, 15 Dec 2026: F1 opens to all members, so an Annual member who subscribes gets their own version: no join pitch."""
    return (para("You're on our mailing list now, so you'll hear from us about new kit and golf advice. You're also on our "
                 "<b>Annual plan</b>, so your member portal is ready.", "20px 40px 0")
            + band("As an Annual plan member, you get", "10%", "off one order every month. It's in your member portal.",
                   [("Member portal deals", "Exclusive, improved"), ("Free shipping", "Over £10"), ("Free returns", "Four a year"),
                    ("Giveaway", "One entry a month")],
                   "Open my member portal", w.PORTAL))


def tier(ctx, annual, free, none):
    """Annual members see `annual`, Free members `free`, everyone else `none` (previews show all three, labelled)."""
    if ctx.live:
        return ("{% if person|lookup:'MemberTier' == 'AnnualMember' %}" + annual
                + "{% elif person|lookup:'MemberTier' == 'Free' %}" + free + "{% else %}" + none + "{% endif %}")
    lab = lambda t: row(f'<span style="display:inline-block;border:1px dashed {TEXT};border-radius:999px;padding:1px 10px;font:700 11px/18px {S};'
                        f'color:{TEXT};">{t}</span>', "24px 40px 0")
    return lab("Not a member") + none + lab("Free members see this instead") + free + lab("Annual plan members see this instead") + annual


def e1(ctx):
    body = (head(f"Welcome to Evolution Golf{name(ctx)}.",
                 "We're a golf shop run by people who play, and we'd rather help you into the right trolley than the expensive one.")
            + tier(ctx, annual_member_e1(), free_member_e1(), old_e1_offer())
            + f3web.trust() + QUESTIONS + END)
    return shell(ctx, body, "Welcome to Evolution Golf: what to expect from us, and where to start.")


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
    """Layton, 21 Dec 2026: "I don't think this email is useful. Can we change it to highlight the members portal. Maybe shows a
    few of the instant deals and giveaways." A version per tier: in Luke's portal instant deals and giveaways open from the paid
    tiers, so Annual members get the full tour, Free members their part plus what the Annual plan adds, and non-members what's
    inside and how to get in. Live deals can't be listed yet: Evoflows has no portal data (Luke could add it)."""
    look = lambda label, href: f'<a href="{href}" style="color:{GREEN};font-weight:700;">{label} →</a>'
    P = w.PORTAL
    annual = (band("Your member portal", "Deals", "Instant deals and the monthly giveaway are open to you.",
                   [("Instant deals", "Limited numbers, for a short time"), ("Giveaway", "One entry a month"),
                    ("Member deals", "Exclusive, improved"), ("Your 10%", "First order, then one a month")],
                   "Open my member portal", P)
              + h2("Have a look around")
              + w.facts([(look("Instant deals", P + "/instant-deals"), "A set number at a lower price, for a short time."),
                         (look("Giveaway", P + "/giveaway"), "This month's prize, and the winners so far."),
                         (look("Member deals", P + "/member-deals"), "Prices you only see when you're signed in."),
                         (look("Your codes", P + "/account/codes"), "Your 10% codes are kept here.")], plain=True))
    free = (band("Your member portal", "Deals", "Exclusive member prices, waiting when you sign in.",
                 [("Member deals", "Exclusive, in your portal"), ("Your 5% code", "Under Codes"), ("Free shipping", "Over £30")],
                 "Open my member portal", P)
            + h2("Have a look around")
            + w.facts([(look("Member deals", P + "/member-deals"), "Prices you only see when you're signed in."),
                       (look("Your codes", P + "/account/codes"), "Your 5% first-order code stays here until you use it."),
                       (look("Instant deals and giveaways", JOIN), "Part of the Annual plan: limited-number deals for a short time, "
                                                                   "and an entry into the giveaway every month.")], plain=True))
    none = (band("Inside the member portal", "Deals", "Members sign in to prices you won't see on the site.",
                 [("Member deals", "Exclusive, in the portal"), ("Instant deals", "On the Annual plan"), ("Giveaway", "On the Annual plan"),
                  ("Joining fee", "Free")],
                 "Join free", JOIN, note="Free membership also gives you 5% off your first order as a member and free shipping over £30.")
            + h2("Want more? The Annual plan")
            + para("Instant deals (a set number at a lower price, for a short time), an entry into the giveaway every month, and 10% off "
                   "one order every month. £36 a year.", "10px 40px 0")
            + para(link("See the Annual plan →", JOIN), "12px 40px 0"))
    body = (head("What's in the member portal", "Here's what members find when they sign in.")
            + tier(ctx, annual, free, none)
            + QUESTIONS + END)
    return shell(ctx, body, "Member deals, your codes and more: here's what's in the member portal.")


# ---------------- E3 · From Alex (a plain letter: no header, no band) ----------------
def e3(ctx):
    pp = f'margin:0 0 16px;font:16px/26px {S};color:{INK};'
    hi = "{{ person.first_name|default:'there' }}" if ctx.live else "Sam"
    photo = (f'<td width="88" style="padding-right:16px;vertical-align:top;"><img src="{f3.PHOTOS["A1"]}" width="72" height="72" alt="Alex" '
             f'style="width:72px;height:72px;border-radius:50%;display:block;"></td>')
    body = row(f'<p style="{pp}">Hi {hi},</p>'
               f'<p style="{pp}">Alex here. I run the online side at Evolution Golf. If you\'re thinking about a new trolley, some clubs or anything '
               f'else, reply to this email and tell me what you\'re looking at and how you\'ll use it: how often you play, what your course is like, '
               f'and what isn\'t working with what you\'ve got now. I\'ll give you an honest recommendation, even if it\'s "you don\'t need new kit".</p>'
               f'<p style="{pp}">Rather talk? Call us on {PHONE}.</p>'
               f'<table role="presentation" cellpadding="0" cellspacing="0"><tr>{photo}<td style="vertical-align:top;font:16px/24px {S};color:{INK};">'
               f'Alex<br><span style="color:{TEXT};">Head of Ecommerce<br>Evolution Golf</span></td></tr></table>', "40px 40px 32px")
    return shell(ctx, body, "Tell me what you're looking at and how you'll use it, and I'll give you an honest recommendation.", top=False)


# ---------------- E4 · Two ways to pay less (non-members only) ----------------
SHORT = {"Giveaway": "Giveaway entry", "+5% after 60 days": "+5%", "Trade-in bonus": "Trade-in bonus (after 60 days)"}
E4_COMPARE = [(SHORT.get(a, a), '<span style="color:#56605b;">Not included</span>' if f == "Not included" else f, SHORT.get(b, b)) for a, f, b in w.COMPARE]
def e4(ctx):
    body = (head("Two ways to pay less at Evolution Golf", "Both are memberships. One's free. If you've got a bigger buy in mind, the Annual plan takes more off it.")
            + band("Join the Annual plan and get", "10%", "off your first order on the plan, then one order every month",
                   [("A £360 first order", "£36 off: your plan paid for"), ("Price", "£36 a year")],
                   "Join the Annual plan", JOIN, note="The Annual plan renews yearly. Cancel from your member portal.")
            + h2("Free and the Annual plan, side by side")
            + compare(E4_COMPARE)
            + para(f"Rather start free? Free membership costs nothing: 5% off your first order as a member, exclusive deals in your member portal, "
                   f"free shipping over £30 and loyalty points. "
                   f"{link('Join free', JOIN)}", "16px 40px 0")
            + f3web.trust() + QUESTIONS + END)
    return shell(ctx, body, "Free membership, or the Annual plan for 10% off one order every month. Here's how they compare.")


BR = "⛳ Evolution Golf"
EMAILS = [
    dict(key="e1", fn=e1, name="E1 · Welcome", timing="Straight away", sender=BR,
         subject="Welcome to Evolution Golf: where to start",
         preview="Welcome to Evolution Golf: what to expect from us, and where to start.", slots=[]),
    dict(key="e2h", fn=e2h, name="E2 Hardware · Trolleys and clubs", timing="Day 1 · looked at trolleys or clubs", sender=BR,
         subject="Trolleys and clubs: how we'd help you choose", preview="How to choose a trolley, why we fit clubs first, and the used route in.",
         slots=[]),
    dict(key="e2e", fn=e2e, name="E2 · The member portal", timing="Day 1 · everyone else", sender=BR,
         subject="What's in the member portal", preview="Member deals, your codes and more: here's what's in the member portal.", slots=[]),
    dict(key="e3", fn=e3, name="E3 · From Alex", timing="Day 3", sender="Alex at Evolution Golf",
         subject="Buying something? Ask me first", preview="Tell me what you're looking at and how you'll use it, and I'll give you an honest recommendation.", slots=[]),
    dict(key="e4", fn=e4, name="E4 · Two ways to pay less", timing="Day 6 · not a member yet", sender=BR,
         subject="Free membership or the Annual plan: which suits you?",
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
