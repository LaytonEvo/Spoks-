"""F9 After delivery in the website design pack (Layton, 9 Dec 2026: "go ahead with f9"). Same flow, paths and timings as
build_f9.py (evoflows f9_flow): Hardware (set-up, care, review) and Everything else (thanks, review); non-members with a recent order
get the Annual plan store-credit offer (join within 14 days of ordering, 10% of the order back as store credit) and a reminder.

Copy: the published F9 emails (Layton-approved set-up steps, Motocaddy warranty, care tips, Alex's review letters, the credit offer),
with the out-of-date claims corrected to the plans page (9 Dec 2026): Free = 5% off member portal deals (not "5% off everything"),
one giveaway entry a month (not "prize draw"; and no "you're in this month's draw"), no "cancel any time", no early access/daily deals.
Battery advice only for electric trolleys (Layton, 18 Nov); Motocaddy warranty only for Motocaddy trolleys. No course artwork or photo
spots (Layton, 9 Dec); the customer's own product photo stays.

Writes klaviyo/design/f9web/<key>.html (Klaviyo-style tags, translated by klaviyo/evoflows.py) and <key>.preview.html.
Run: python3 klaviyo/design/build_f9_web.py
"""
import pathlib

import build_f1 as f1
import build_f2_web as w
import build_f3 as f3
import build_f3_web as f3web
import build_f9 as f9
from build_f2_web import GREEN, INK, TEXT, BORDER, SURF, S, D, JOIN, PORTAL, row, head, para, h2, band, pill, steps, Ctx, name, END

OUT = pathlib.Path(__file__).parent / "f9web"
URL = f1.URL
REASON = "You're receiving this because you placed an order with Evolution Golf."
PHONE = f'<a href="tel:03301227089" style="color:{GREEN};white-space:nowrap;">0330 122 7089</a>'
ELECTRIC, MOTO, SHOES = f3web.ELECTRIC, f9.MOTO_TROLLEYS, f9.SHOES
TROLLEYS, CLUBS_ALL = f3.TROLLEYS, f3.CLUBS + f3.USED
has = f3.has
COL = f9.COL


def shell(ctx, body, pre, top=True):
    return w.shell(ctx, body, pre, right=("Shop", URL["shop"]), line=REASON, extra=None, top=top, delivery=False)


def link(label, href):
    return f'<a href="{href}" style="color:{GREEN};font-weight:700;">{label}</a>'


def when(ctx, names, html, label):
    if ctx.live:
        return "{% if " + has(names) + " %}" + html + "{% endif %}"
    return row(f'<span style="display:inline-block;border:1px dashed {TEXT};border-radius:999px;padding:1px 10px;font:700 11px/18px {S};'
               f'color:{TEXT};">Only if {label}</span>', "20px 40px 0") + html


def tier(ctx, annual, free, none):
    """Annual members see `annual`, Free members `free`, everyone else `none` (previews show all three, labelled)."""
    if ctx.live:
        return ("{% if person|lookup:'MemberTier' == 'AnnualMember' %}" + annual
                + "{% elif person|lookup:'MemberTier' == 'Free' %}" + free + "{% else %}" + none + "{% endif %}")
    lab = lambda t: row(f'<span style="display:inline-block;border:1px dashed {TEXT};border-radius:999px;padding:1px 10px;font:700 11px/18px {S};'
                        f'color:{TEXT};">{t}</span>', "24px 40px 0")
    return lab("Not a member") + none + lab("Free members see this instead") + free + lab("Annual plan members see this instead") + annual


def order_total(ctx):
    return "£{{ event|lookup:'$value'|floatformat:2 }}" if ctx.live else "£799.00"


def product_photo(ctx):
    """Their own product's main photo on a white tile (skipped if the product has no photo)."""
    src = "{{ event.extra.line_items.0.product.images.0.src }}" if ctx.live else "https://cdn.shopify.com/s/files/1/0499/9014/0061/files/2026M1DHCThumbnail.png"
    alt = "{{ event.extra.line_items.0.title }}" if ctx.live else f9.SAMPLE_PRODUCT
    img = row(f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0"><tr><td align="center" bgcolor="#ffffff" '
              f'style="background:#ffffff;border:1px solid {BORDER};border-radius:20px;padding:24px;"><img src="{src}" width="220" height="220" alt="{alt}" '
              f'style="width:220px;height:220px;display:block;margin:0 auto;"></td></tr></table>', "28px 40px 0")
    return ("{% if event.extra.line_items.0.product.images.0.src %}" + img + "{% endif %}") if ctx.live else img


def bullets(items, pad="12px 40px 0"):
    lis = "".join(f'<tr><td width="20" valign="top" style="width:20px;padding:7px 0;font:16px/24px {S};color:{GREEN};">&#8226;</td>'
                  f'<td valign="top" style="padding:7px 0;font:16px/24px {S};color:{INK};">{t}</td></tr>' for t in items)
    return row(f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0">{lis}</table>', pad)


RENEW = "The Annual plan is £36 a year and renews yearly. Cancel from your member portal."
# Matches the published F9 wording (Layton-approved): any order placed in the 14 days before joining earns the credit.
CREDIT = ("Store credit is 10% of the order total, for any order placed in the 14 days before you join. Our team adds it to your "
          "account after you join. " + RENEW)
PORTAL_LINE = "Members log in to our member portal for member deals and their loyalty points."
# QA 9 Dec: when selling the plan, show everything it includes, price first
ANNUAL_ROWS = [("Price", "£36 a year"), ("Then every month", "10% off one order"), ("Member portal deals", "Exclusive, improved"),
               ("Free shipping", "Over £10"), ("Free returns", "Four a year"), ("Giveaway", "Entered every month"),
               ("Loyalty points", "1.25x points"), ("Partner perks", "Included"), ("Trade-in bonus", "+5% after 60 days")]


def membership(ctx, offer):
    """The email's one green band, by who they are. offer=False: the order is too old for the store-credit offer."""
    if offer:
        none = (band("Join the Annual plan within 14 days and get", "10%", "of this order back as store credit",
                     ANNUAL_ROWS, "Join the Annual plan", JOIN, note=PORTAL_LINE + " " + CREDIT)
                + para(f"Or start free: free membership costs nothing, with 5% off your first order as a member, exclusive deals in your member portal, free shipping over £30 and loyalty "
                       f"points (no store credit on Free). {link('Join free', JOIN)}", "20px 40px 0", TEXT, 15))
    else:
        none = (band("Become a free member and get", "5%", "off your first order as a member.",
                     [("Joining fee", "Free"), ("Member deals", "Exclusive, in your portal"), ("Free shipping", "Over £30"), ("Loyalty points", "On every order")], "Join free", JOIN,
                     note=PORTAL_LINE + " Without membership, free UK shipping starts at £50.")
                + para(f"Buying more? The Annual plan (£36 a year) takes 10% off your first order on the plan, then 10% off one order every month. "
                       f"{link('See both plans', JOIN)}", "20px 40px 0", TEXT, 15))
    free = band("Upgrade to the Annual plan and get", "10%", "off your first order on the plan, then one order every month",
                [r for r in ANNUAL_ROWS if r[0] != "Then every month"], "Upgrade to the Annual plan", JOIN, note=RENEW)
    annual = band("As an Annual plan member, you get", "10%", "off one order this month, if you haven't used it yet. It's in your member portal.",
                  [("Member portal deals", "Exclusive, improved"), ("Giveaway", "Entered every month")], "Open my member portal", PORTAL)
    return tier(ctx, annual, free, none)


def help_line(ctx):
    return para(f"Questions? Call us on {PHONE} or {link('get in touch', URL['contact'])}. A real golfer will answer.", "24px 40px 0")


# ---------------- Hardware ----------------
def e1h(ctx, offer=True):
    moto_reg = ("Your trolley and charger have a 2-year warranty. Register your lithium battery with Motocaddy within 45 days of buying it "
                "and its warranty goes up to 5 years. " + link("Register with Motocaddy", f9.MOTOCADDY_REG))
    reg = (("{% if " + has(MOTO) + " %}" + moto_reg + "{% else %}Check your manual for how to register with the maker.{% endif %}")
           if ctx.live else moto_reg)
    setup = ("Pair and set up.", "If your model has a remote, app or GPS, the manual walks you through it. Stuck? Ring us and "
             "we'll talk you through it.")
    electric = (h2("New trolley?", "32px 40px 0")
                + steps([("Charge it after every round.", "Get into the habit of charging the battery after each round, ideally the same day, "
                          "however many holes you played."), setup, ("Register the warranty.", reg)]))
    # push trolleys (no battery): set-up and the maker's warranty only (Layton, 18 Nov 2026)
    push = (h2("New trolley?", "32px 40px 0")
            + para("Set it up at home before your first round, using the manual, and check the manual for how to register the warranty "
                   "with the maker. Stuck with anything? Ring us and we'll talk you through it.", "12px 40px 0"))
    if ctx.live:
        trolley = "{% if " + has(ELECTRIC) + " %}" + electric + "{% elif " + has(TROLLEYS) + " %}" + push + "{% endif %}"
    else:
        trolley = when(ctx, ELECTRIC, electric, "the order has an electric trolley") + when(ctx, TROLLEYS, push, "a push trolley (no electric)")
    clubs = (h2("New clubs?", "32px 40px 0")
             + para("Give them three or four rounds before judging them. If something doesn't feel right (length, lie, grip size), get in "
                    "touch and our team will help you sort it.", "12px 40px 0"))
    body = (head(f"Your order should be with you{name(ctx)}", "A few things that make the first round go better. If anything's unclear, "
                 "our team is a phone call away.")
            + product_photo(ctx)
            + trolley
            + when(ctx, CLUBS_ALL, clubs, "the order has clubs")
            + help_line(ctx) + membership(ctx, offer) + f3web.trust() + END)
    return shell(ctx, body, "Getting set up, and who to call if anything's not right.")


# Layton, 9 Dec 2026: "shouldn't we list some of the accessories in the email rather than just a link?" In-stock picks from Shopify
# (9 Dec: active, stock > 0). No prices (they change). Re-check these products are still in stock before each re-publish.
SHOP = "https://evolutiongolf.co.uk/products/"
CDN = "https://cdn.shopify.com/s/files/1/0499/9014/0061/"
PICKS_MOTO = [("Umbrella holder", "motocaddy-umbrella-holder", CDN + "products/Motocaddy-Umbrella-Holder-Evolution-Golf-972.jpg?v=1776676988"),
              ("Device cradle", "mc-gps-smartphone-holder", CDN + "products/Motocaddy-Golf-Trolley-Device-Cradle-Evolution-Golf-359.jpg?v=1776676988"),
              ("Scorecard holder", "motocaddy-scorecard-holder", CDN + "products/Motocaddy-Scorecard-Holder-Evolution-Golf-272.jpg?v=1776676988")]
PICKS_BALLS = [("Srixon Soft Feel", "srixon-soft-feel-dozen-pack-white", CDN + "files/SF14_Package_SoftWhite.png?v=1776676926"),
               ("Srixon Distance", "distance-dozen-pack-white", CDN + "products/SrixonDistanceGolfBall.jpg?v=1776676926")]


def tiles(items, pad="16px 40px 0"):
    """Product tiles: photo on a white tile, name, 'Shop' link. Three (or two) across; stacks on a phone."""
    w_ = 100 // len(items)
    cells = "".join(
        f'<td width="{w_}%" valign="top" style="width:{w_}%;padding:0 {6 if i < len(items) - 1 else 0}px 16px {6 if i else 0}px;">'
        f'<a href="{SHOP}{h}" style="text-decoration:none;"><table role="presentation" width="100%" cellpadding="0" cellspacing="0"><tr>'
        f'<td align="center" bgcolor="#ffffff" style="background:#ffffff;border:1px solid {BORDER};border-radius:16px;padding:10px;"><img src="{img}" width="84" height="84" '
        f'alt="{t}" style="width:84px;height:84px;display:block;margin:0 auto;"></td></tr></table>'
        f'<p style="margin:10px 0 2px;height:36px;font:800 14px/18px {D};color:{INK};">{t}</p>'
        f'<p style="margin:0;font:700 14px/20px {S};color:{GREEN};text-decoration:underline;">Shop →</p></a></td>'
        for i, (t, h, img) in enumerate(items))
    return row(f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0"><tr>{cells}</tr></table>', pad)


def e2h(ctx):
    """Sent only if the order has an electric trolley or clubs (evoflows f9_flow `care`)."""
    moto = (para("Made for your Motocaddy trolley:", "12px 40px 0") + tiles(PICKS_MOTO)
            + para(link("See all Motocaddy trolley accessories →", COL("motocaddy-golf-trolley-accessories")), "0 40px 0", TEXT, 15))
    other_t = para("Accessories for your trolley: " + link("trolley accessories →", COL("golf-trolley-accessories")), "12px 40px 0")
    acc_trolley = ("{% if " + has(MOTO) + " %}" + moto + "{% else %}" + other_t + "{% endif %}") if ctx.live else moto
    acc_clubs = (para("A box of balls to try your new clubs with:", "12px 40px 0") + tiles(PICKS_BALLS)
                 + para("And headcovers to protect them: " + link("headcovers →", COL("headcovers")), "0 40px 0", TEXT, 15))
    body = (head("Looking after your new kit", "A few minutes now keeps it going for years.")
            + when(ctx, ELECTRIC, h2("Your trolley's battery", "32px 40px 0") + bullets(f9.CARE_TROLLEY), "the order has an electric trolley")
            + when(ctx, CLUBS_ALL, h2("Your clubs", "32px 40px 0") + bullets(f9.CARE_CLUBS), "the order has clubs")
            + h2("Goes well with it", "36px 40px 0")
            + when(ctx, TROLLEYS, acc_trolley, "the order has a trolley")
            + when(ctx, CLUBS_ALL, acc_clubs, "the order has clubs")
            + band("Rated by golfers", f3web.TP_SCORE, f"out of 5 from {f3web.TP_COUNT} reviews on Trustpilot. Questions about your kit? Ask us.",
                   [("Call us", '<span style="white-space:nowrap;">0330 122 7089</span>'), ("Email us", "Reply to this email")],
                   "Get in touch", URL["contact"]))
    return shell(ctx, body, "Care tips for your new kit, and a few things that go with it.")


# ---------------- Everything else ----------------
def e1e(ctx, offer=True):
    body = (head(f"Thanks for your order{name(ctx)}",
                 f"Your order should be with you by now. We're a golf shop run by people who play, so if anything's not right, or you've a "
                 f"question about what you bought, reply to this email or call us on {PHONE}.")
            + product_photo(ctx)
            + when(ctx, SHOES, h2("New shoes?", "32px 40px 0") + bullets(f9.CARE_SHOES), "the order has golf shoes")
            + membership(ctx, offer) + f3web.trust() + END)
    return shell(ctx, body, "Thanks for shopping with us. Here's how to reach us if you need anything.")


# ---------------- Reminder (non-members, order still inside 14 days) ----------------
def rem(ctx):
    body = (head("Get 10% of your order back", "Join the Annual plan within 14 days of ordering and our team adds 10% of your order to your "
                 "account as store credit. Here's everything else the plan includes.")
            + band("Join the Annual plan and get", "10%", "off your first order on the plan, then one order every month",
                   [r for r in ANNUAL_ROWS if r[0] != "Then every month"], "Join the Annual plan", JOIN, note=PORTAL_LINE + " " + CREDIT)
            + para(f"Not for you? Free membership costs nothing: 5% off your first order as a member, exclusive deals in your member portal and free shipping over £30. "
                   f"{link('Join free', JOIN)}", "24px 40px 0", TEXT, 15)
            + f3web.trust() + END)
    return shell(ctx, body, "Join the Annual plan within 14 days of your order and we'll credit the 10% you'd have saved.")


# ---------------- Reviews, from Alex (plain letters: no header, no band) ----------------
def letter(ctx, paras, preheader):
    pp = f'margin:0 0 16px;font:16px/26px {S};color:{INK};'
    hi = "{{ person.first_name|default:'there' }}" if ctx.live else "Sam"
    photo = (f'<td width="88" style="padding-right:16px;vertical-align:top;"><img src="{f3.PHOTOS["A1"]}" width="72" height="72" alt="Alex" '
             f'style="width:72px;height:72px;border-radius:50%;display:block;"></td>')
    body = row(f'<p style="{pp}">Hi {hi},</p>' + "".join(f'<p style="{pp}">{x}</p>' for x in paras)
               + f'<div style="margin:8px 0 28px;">{pill("Leave a review", f9.TRUSTPILOT)}</div>'
               f'<table role="presentation" cellpadding="0" cellspacing="0"><tr>{photo}<td style="vertical-align:top;font:16px/24px {S};color:{INK};">'
               f'Alex<br><span style="color:{TEXT};">Head of Ecommerce<br>Evolution Golf</span></td></tr></table>', "40px 40px 32px")
    return shell(ctx, body, preheader, top=False)


def rvh(ctx):
    kit = (("{% if " + has(TROLLEYS) + " %}new trolley for a little while now, so hopefully you've had a round or two with it"
            "{% else %}new clubs for a little while now, so hopefully you've had a round or two with them{% endif %}")
           if ctx.live else "new trolley for a little while now, so hopefully you've had a round or two with it")
    return letter(ctx, [f"Alex here. You've had your {kit}.",
                        "Would you leave a short, honest review on Trustpilot? Good or bad, it helps the next golfer who's choosing, and we read every one.",
                        "And if anything isn't right, just reply to this email. I'll sort it, whatever you write in your review.",
                        "Thanks for buying from a shop run by golfers."],
                  "A quick, honest review would help the next golfer choosing.")


def rve(ctx):
    return letter(ctx, ["Alex here. Your order should have been with you for a week or so now.",
                        "If you've a minute, would you leave a short, honest review on Trustpilot? A sentence is plenty, and it helps other golfers "
                        "decide where to shop.",
                        "If anything wasn't right, reply to this email and I'll sort it."],
                  "A sentence on Trustpilot is plenty.")


BR, ALEX = "⛳ Evolution Golf", "Alex at Evolution Golf"
_E = {e["key"]: e for e in f9.EMAILS}
EMAILS = [
    {**_E["e1h"], "fn": lambda c: e1h(c, True), "slots": []},
    {**_E["e1hn"], "fn": lambda c: e1h(c, False), "slots": []},
    {**_E["e2h"], "fn": e2h, "slots": [], "preview": "Care tips for your new kit, and a few things that go with it."},
    {**_E["e1e"], "fn": lambda c: e1e(c, True), "slots": []},
    {**_E["e1en"], "fn": lambda c: e1e(c, False), "slots": []},
    {**_E["rem"], "fn": rem, "slots": [], "subject": "Get 10% of your order back as store credit"},
    {**_E["rvh"], "fn": rvh, "slots": []},
    {**_E["rve"], "fn": rve, "slots": []},
]


def build():
    OUT.mkdir(exist_ok=True)
    for e in EMAILS:
        (OUT / f"{e['key']}.html").write_text(e["fn"](Ctx(True)))
        (OUT / f"{e['key']}.preview.html").write_text(e["fn"](Ctx(False)))
    print("f9 (website design):", len(EMAILS), "emails")


if __name__ == "__main__":
    build()
