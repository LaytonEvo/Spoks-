"""F8 Order confirmation (transactional) in the website design pack (Layton, 9 Dec 2026: "Lets do f8 first").
Same content and data as build_f8.py (order, items with customisations, totals with VAT, addresses, payment, what happens next,
returns; the store's policies read 8 Dec 2026), in the new look. Written in Evoflows' Go template tags directly (see build_f8.ORDER_FIELDS).
Transactional: no unsubscribe link, no UTMs; the only non-transactional line is "join free" for non-members (pack §3.8), now with the
plans-page facts (5% off member portal deals, free shipping over £30; not "5% off everything").
The email's one green band is "What happens next" (dispatch or collection), with "View your order" as the one button.

Writes klaviyo/design/f8web/e1.html (live) and e1.preview.html (an example order).  Run: python3 klaviyo/design/build_f8_web.py
"""
import pathlib

import build_f1 as f1
import build_f2_web as w
import build_f8 as f8
from build_f2_web import GREEN, INK, TEXT, BORDER, S, D, JOIN, row, head, para, h2, band, END

OUT = pathlib.Path(__file__).parent / "f8web"
SITE = "https://evolutiongolf.co.uk"
RETURNS = f"{SITE}/policies/refund-policy"
PHONE = f'<a href="tel:03301227089" style="color:{GREEN};white-space:nowrap;">0330 122 7089</a>'
SHOP = "Unit 3, Parvaneh Park, Embankment Way, Ringwood BH24 1WL"
SAMPLE = f8.SAMPLE
O = ".Tx.Data.order"


class Ctx:
    def __init__(self, live):
        self.live = live


def v(ctx, go, sample):
    return go if ctx.live else sample


def shell(ctx, body, pre):
    """The pack's shell and footer, with the unsubscribe line swapped for Terms, Privacy and Returns (transactional)."""
    html = w.shell(w.Ctx(ctx.live), body, pre, right=("Shop", SITE + "/"),
                   line="You're receiving this because you placed an order at evolutiongolf.co.uk.", extra=None, delivery=False)
    links = (f'<a href="{SITE}/policies/terms-of-service" style="color:#ffffff;">Terms</a> · '
             f'<a href="{SITE}/policies/privacy-policy" style="color:#ffffff;">Privacy</a> · <a href="{RETURNS}" style="color:#ffffff;">Returns</a>')
    old = w.unsub(w.Ctx(ctx.live))
    assert html.count(old) == 1
    return html.replace(old, links)


def items(ctx):
    cell = f"padding:16px 0;border-bottom:1px solid {BORDER};font:15px/22px {S};color:{TEXT};"
    tile = (lambda img: f'<table role="presentation" cellpadding="0" cellspacing="0"><tr><td bgcolor="#ffffff" style="background:#ffffff;'
            f'border:1px solid {BORDER};border-radius:16px;padding:6px;">{img}</td></tr></table>')
    if ctx.live:
        o, c = "{{ range .Tx.Data.order.items }}", "{{ end }}"
        img = "{{ if .image }}" + tile('<img src="{{ .image }}" width="68" height="68" alt="{{ .title }}" style="width:68px;height:68px;display:block;">') + "{{ end }}"
        t = (f'<span style="font:800 16px/21px {D};letter-spacing:-.01em;color:{INK};">{{{{ .title }}}}</span>'
             '{{ if .variant }}<br>{{ .variant }}{{ end }}{{ range .properties }}{{ if .value }}<br>{{ .name }}: {{ .value }}{{ end }}{{ end }}<br>Qty {{ .qty }}')
        price = "£{{ .line_total }}"
    else:
        title, var, qty, price_, image, _ = SAMPLE["items"][0]
        o = c = ""
        img = tile(f'<img src="{image}" width="68" height="68" alt="" style="width:68px;height:68px;display:block;">')
        t = f'<span style="font:800 16px/21px {D};letter-spacing:-.01em;color:{INK};">{title}</span><br>{var}<br>Qty {qty}'
        price = f"£{price_}"
    rows = (f'{o}<tr><td width="96" valign="top" style="width:96px;padding:16px 16px 16px 0;border-bottom:1px solid {BORDER};">{img}</td>'
            f'<td valign="top" style="{cell}">{t}</td>'
            f'<td valign="top" align="right" style="{cell}padding-left:12px;white-space:nowrap;font:800 17px/22px {D};color:{INK};">{price}</td></tr>{c}')
    return row(f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="border-top:1px solid {BORDER};">{rows}</table>', "24px 40px 0")


def totals(ctx):
    line = lambda label, val, big=False: (
        f'<tr><td style="padding:6px 0;font:{("800 18px/26px " + D) if big else ("15px/24px " + S)};color:{INK if big else TEXT};">{label}</td>'
        f'<td align="right" style="padding:6px 0;font:{("800 18px/26px " + D) if big else ("15px/24px " + S)};color:{INK};">{val}</td></tr>')
    rule = f'<tr><td colspan="2" style="padding:6px 0 0;border-top:1px solid {BORDER};font-size:0;line-height:0;">&nbsp;</td></tr>'
    note = lambda x: f'<tr><td colspan="2" style="padding:0 0 6px;font:13px/20px {S};color:{TEXT};">{x}</td></tr>'
    vat = lambda x: f'<tr><td colspan="2" align="right" style="padding:0;font:13px/20px {S};color:{TEXT};">Includes VAT of £{x}</td></tr>'
    if ctx.live:
        # Luke, 16 Dec 2026: order.subtotal/discount/shipping/tax/total are numbers; order.money.* are the 2-dp strings to show
        m = O + ".money"
        ship = '{{ if eq %s.shipping "0.00" }}Free{{ else }}£{{ %s.shipping }}{{ end }}' % (m, m)
        out = (line("Subtotal", "£{{ %s.subtotal }}" % m)
               # Shopify's subtotal is already after discounts (order #31520, 16 Dec 2026: £149 item, −£20 code, total £149)
               + '{{ if %s.discount }}{{ if eq %s.discount "0.00" }}{{ else }}' % (m, m) + note("Includes your discount of £{{ %s.discount }}" % m) + "{{ end }}{{ end }}"
               + line("{{ if %s.pickup }}Collection{{ else }}Delivery{{ if %s.shipping_method }} ({{ %s.shipping_method }}){{ end }}{{ end }}" % (O, O, O), ship)
               + rule + line("Total", "£{{ %s.total }}" % m, True)
               + '{{ if %s.tax }}{{ if eq %s.tax "0.00" }}{{ else }}' % (m, m) + vat("{{ %s.tax }}" % m) + "{{ end }}{{ end }}")
    else:
        out = (line("Subtotal", f"£{SAMPLE['subtotal']}") + line(f"Delivery ({SAMPLE['method']})", "Free")
               + rule + line("Total", f"£{SAMPLE['total']}", True) + vat(SAMPLE["tax"]))
    return row(f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0">{out}</table>', "12px 40px 0")


def address(ctx, which):
    if not ctx.live:
        return "<br>".join(SAMPLE["addr"])
    # Luke, 16 Dec 2026: addresses are { name, address, address2, city, province, zip, country } and NULL when absent
    return ("{{ with %s.%s }}{{ if .name }}{{ .name }}<br>{{ end }}{{ .address }}<br>{{ if .address2 }}{{ .address2 }}<br>{{ end }}"
            "{{ .city }}<br>{{ .zip }}<br>{{ .country }}{{ end }}" % (O, which))


def facts(heading, rows, pad="36px 40px 0"):
    """Label | text rows. rows: (label, text, go_condition or None)."""
    out = ""
    for i, (label, text, cond) in enumerate(rows):
        top = f"border-top:1px solid {BORDER};"
        r = (f'<tr><td width="34%" valign="top" style="width:34%;padding:12px 12px 12px 0;{top}font:700 15px/21px {S};color:{INK};">{label}</td>'
             f'<td valign="top" style="padding:12px 0;{top}font:15px/22px {S};color:{INK};">{text}</td></tr>')
        out += ("{{ if %s }}" % cond + r + "{{ end }}") if cond else r
    return h2(heading, pad) + row(f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0">{out}</table>', "14px 40px 0")


def details(ctx):
    if ctx.live:
        to = ("{{ if %s.pickup }}Click &amp; Collect from our Ringwood shop:<br>%s{{ else }}%s{{ end }}"
              % (O, SHOP, address(ctx, "shipping_address")))
        label = "{{ if %s.pickup }}Collecting from{{ else }}Delivering to{{ end }}" % O
        rows = [(label, to, f"or {O}.pickup {O}.shipping_address"), ("Billing address", address(ctx, "billing_address"), f"{O}.billing_address"),
                ("Payment", "{{ %s.payment }}" % O, f"{O}.payment")]
    else:
        rows = [("Delivering to", address(ctx, "shipping_address"), None), ("Billing address", address(ctx, "billing_address"), None),
                ("Payment", SAMPLE["payment"], None)]
    return facts("Your details", rows)


def next_band(ctx):
    """The one green band: what happens next (dispatch, or collection), with "View your order" as the button."""
    status = v(ctx, "{{ if %s.status_url }}{{ %s.status_url }}{{ else }}%s/account{{ end }}" % (O, O, SITE), "#")
    dispatch = ("1pm", "In-stock items ordered before 1pm on a working day go out the same day.",
                [("Tracking", "Emailed when it's dispatched"), ("Returns", "30 days from delivery")])
    collect = ("24 hours", "In-stock items are usually ready to collect within 24 hours.",
               [("When it's ready", "We'll email you"), ("Opening hours", '<span style="white-space:nowrap;">Mon–Fri, 9am–5pm</span>')])
    # Made to order (Layton, 9 Dec 2026): sent to the manufacturer; we email when it's with us, then when it's out for delivery or ready to collect
    made = ("Step 1", "We've ordered your made-to-order items from the manufacturer.",
            [("Step 2", "We'll email you when it reaches us"), ("Step 3", "Sent out to you, with tracking")])
    clubs_note = "Custom-built clubs usually take 7 to 14 working days."
    # Layton, 9 Dec 2026: no set lead time for other made-to-order items ("most products in stock anyway")
    TIMING = "Want an idea of timing? Reply to this email and we'll check with the manufacturer."
    # Alex, 9 Dec 2026: in-stock add-ons normally wait and go out with the made-to-order items
    WAITS = "Anything else in your order waits and comes with them."
    if not ctx.live:
        return (band("What happens next", dispatch[0], dispatch[1], dispatch[2], "View your order", status)
                + row(f'<span style="display:inline-block;border:1px dashed {TEXT};border-radius:999px;padding:1px 10px;font:700 11px/18px {S};'
                      f'color:{TEXT};">Made-to-order orders see this instead</span>', "24px 40px 0")
                + band("Made to order", made[0], made[1], made[2], "View your order", status, note=clubs_note))
    pick = lambda i: "{{ if %s.pickup }}%s{{ else }}%s{{ end }}" % (O, collect[i], dispatch[i])
    rows = [(pick_row(collect[2][i][0], dispatch[2][i][0]), pick_row(collect[2][i][1], dispatch[2][i][1])) for i in range(2)]
    step3 = pick_row("Ready to collect from our Ringwood shop", "Sent out to you, with tracking")
    made_band = band("Made to order", made[0], made[1], [made[2][0], ("Step 3", step3)], "View your order", status,
                     note="{{ if .Tx.Data.has_custom_clubs }}" + clubs_note + "{{ else }}" + TIMING + "{{ end }} " + WAITS)
    normal = band("What happens next", pick(0), pick(1), rows, "View your order", status)
    return "{{ if (or .Tx.Data.is_made_to_order .Tx.Data.has_custom_clubs) }}" + made_band + "{{ else }}" + normal + "{{ end }}"


def pick_row(c, d):
    return "{{ if %s.pickup }}%s{{ else }}%s{{ end }}" % (O, c, d)


def good_to_know(ctx):
    standard = ("You have 30 days from delivery to ask for a return, unused and in its original packaging. Custom-fitted, "
                "personalised and special-order items can't be returned unless faulty. ")
    # Layton, 9 Dec 2026: items ordered in for the customer are special orders (not returnable unless faulty), so say it first
    made = ("Items we order in for you are special orders, so they can't be returned unless faulty. For anything else in your order, "
            "you have 30 days from delivery to ask for a return, unused and in its original packaging. ")
    text = ("{{ if (or .Tx.Data.is_made_to_order .Tx.Data.has_custom_clubs) }}" + made + "{{ else }}" + standard + "{{ end }}") if ctx.live else standard
    rows = [("Returns", text + f'<a href="{RETURNS}" style="color:{GREEN};font-weight:700;">Our returns policy</a>', None),
            ("Questions?", f"Reply to this email or call us on {PHONE}, Monday to Friday, 9am to 5pm.", None)]
    return facts("Good to know", rows)


def join_line(ctx):
    """The one non-transactional line the pack allows: non-members only."""
    line = para(f"Not a member yet? Membership is free: free shipping on orders over £30, 5% off your first order as a member and exclusive deals in our members-only portal. "
                f'<a href="{JOIN}" style="color:{GREEN};font-weight:700;">Join free</a>', "28px 40px 0", TEXT, 15)
    return ("{{ if not .Tx.Data.is_member }}" + line + "{{ end }}") if ctx.live else line


def e1(ctx):
    name = v(ctx, "{{ if .Tx.Data.first_name }}, {{ .Tx.Data.first_name }}{{ end }}", ", Sam")
    order = v(ctx, "{{ .Tx.Data.order.name }}", SAMPLE["name"])
    body = (row(f'<p style="margin:0;font:700 14px/20px {S};color:{TEXT};">Order {order}</p>', "36px 40px 0")
            + head(f"Thanks for your order{name}", "We've got it. Here's everything in one place.").replace("36px 40px 0", "8px 40px 0", 1)
            + items(ctx) + totals(ctx) + next_band(ctx) + details(ctx) + good_to_know(ctx) + join_line(ctx) + END)
    return shell(ctx, body, "Thanks for your order. Here's what you bought and what happens next.")


EMAILS = [{**f8.EMAILS[0], "fn": e1}]


def build():
    OUT.mkdir(exist_ok=True)
    for e in EMAILS:
        (OUT / f"{e['key']}.html").write_text(e["fn"](Ctx(True)))
        (OUT / f"{e['key']}.preview.html").write_text(e["fn"](Ctx(False)))
    print("f8 (website design):", len(EMAILS), "email")


if __name__ == "__main__":
    build()
