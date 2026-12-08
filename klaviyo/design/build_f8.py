"""F8 Order confirmation (transactional), in the editorial design. Built 8 Dec 2026 for Evoflows (Layton: "build our own
confirmation email"; Klaviyo ends Dec 2026). Replaces Klaviyo's "Order Confirmation - Standard" (T2FKw4).

Pack §3.8: confirm the order, set delivery expectations, cut "where's my order" contacts. Transactional: sent for every web
order whatever the marketing consent, so no unsubscribe link, no UTMs, no offers beyond one "join free" line for non-members.
Everything Klaviyo's version had (order number, items with customisations, subtotal, delivery, total, both addresses, a link to
the order) plus VAT, payment, what happens next and returns, all from the store's own policies (read 8 Dec 2026):
  dispatch: in-stock items ordered before 1pm go the same day; tracking emailed on dispatch (Shipping policy)
  custom-built clubs 7-14 working days, confirmed by email (Shipping policy); Click & Collect: email when ready, Mon-Fri 9-5
  returns: 30 days from delivery, unused, original packaging; custom/personalised/special orders not returnable unless faulty
Written in Evoflows' Go template tags directly (the order fields Klaviyo's builders never used): see ORDER_FIELDS, to agree with Luke.
Writes klaviyo/design/f8/<key>.html (live) and <key>.preview.html (an example order).

Run: python3 klaviyo/design/build_f8.py
"""
import pathlib

import build_f3_b as b
import build_f1 as f1
from build_f1 import G, INK, HEAD, MUTED, LINE, WHITE, SANS, SERIF, intro, p, text_row, button, PHOTOS
from build_f3_b import ON_DARK, SOCIAL

OUT = pathlib.Path(__file__).parent / "f8"
SITE = "https://evolutiongolf.co.uk"
PHONE = f'<a href="tel:03301227089" style="color:{G};">0330 122 7089</a>'
SHOP = "Unit 3, Parvenah Business Park, Embankment Way, Ringwood BH24 1WL"

# What the email reads from Evoflows (.Tx.Data). Money as plain numbers ("12.50"); the email adds the £.
ORDER_FIELDS = {
    "order.name": "order number as the customer sees it, e.g. #1234",
    "order.items[]": "title, variant, qty, line_total, image, properties[] (name, value) for customisations",
    "order.subtotal / discount / shipping / tax / total": "money; discount and tax optional",
    "order.shipping_method": "e.g. Next Working Day Delivery",
    "order.pickup": "true for Click & Collect",
    "order.shipping_address / billing_address": "name, address1, address2, city, zip, country",
    "order.payment": "optional, e.g. Visa ending 4242 or Klarna",
    "order.status_url": "Shopify's order status page",
    "has_custom_clubs": "flag: custom / fitted clubs collections",
    "is_member": "flag (already sent)",
}

SAMPLE = dict(name="#10482", items=[("Motocaddy 2026 M1 DHC Standard Lithium Electric Golf Trolley", "Black / 18 Hole", "1", "799.00",
                                     "https://cdn.shopify.com/s/files/1/0499/9014/0061/files/2026M1DHCThumbnail.png", [])],
              subtotal="799.00", shipping="0.00", tax="133.17", total="799.00", method="Free Standard Delivery", payment="Visa ending 4242",
              addr=["Sam Golfer", "12 Fairway Close", "Ringwood", "BH24 1AA", "United Kingdom"])


def v(ctx, go, sample):
    return go if ctx.live else sample


def name_suffix(ctx):
    return "{{ if .Tx.Data.first_name }}, {{ .Tx.Data.first_name }}{{ end }}" if ctx.live else ", Sam"


def items(ctx):
    cell = f"padding:16px 0;border-bottom:1px solid {LINE};font:15px/23px {SANS};color:{INK};"
    if ctx.live:
        o, c = "{{ range .Tx.Data.order.items }}", "{{ end }}"
        img = ('{{ if .image }}<img src="{{ .image }}" width="88" height="88" alt="{{ .title }}" style="width:88px;height:88px;display:block;">{{ end }}')
        t = ('<strong style="font-weight:600;color:%s;">{{ .title }}</strong>{{ if .variant }}<br><span style="color:%s;">{{ .variant }}</span>{{ end }}'
             '{{ range .properties }}{{ if .value }}<br><span style="color:%s;">{{ .name }}: {{ .value }}</span>{{ end }}{{ end }}'
             '<br><span style="color:%s;">Qty {{ .qty }}</span>') % (HEAD, MUTED, MUTED, MUTED)
        price = "£{{ .line_total }}"
    else:
        title, var, qty, price_, image, _ = SAMPLE["items"][0]
        o = c = ""
        img = f'<img src="{image}" width="88" height="88" alt="" style="width:88px;height:88px;display:block;">'
        t = f'<strong style="font-weight:600;color:{HEAD};">{title}</strong><br><span style="color:{MUTED};">{var}</span><br><span style="color:{MUTED};">Qty {qty}</span>'
        price = f"£{price_}"
    rows = (f'{o}<tr><td width="108" valign="top" style="width:108px;padding:16px 20px 16px 0;border-bottom:1px solid {LINE};">{img}</td>'
            f'<td valign="top" style="{cell}">{t}</td>'
            f'<td valign="top" align="right" style="{cell}padding-left:12px;white-space:nowrap;font-weight:600;color:{HEAD};">{price}</td></tr>{c}')
    return text_row(f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="border-top:1px solid {LINE};">{rows}</table>',
                    "28px 48px 0")


def totals(ctx):
    row = lambda label, val, bold=False: (
        f'<tr><td style="padding:6px 0;font:{"600 " if bold else ""}{16 if bold else 15}px/24px {SANS};color:{HEAD if bold else INK};">{label}</td>'
        f'<td align="right" style="padding:6px 0;font:{"600 " if bold else ""}{16 if bold else 15}px/24px {SANS};color:{HEAD if bold else INK};">{val}</td></tr>')
    D = ".Tx.Data.order"
    if ctx.live:
        ship = ('{{ if eq %s.shipping "0.00" }}Free{{ else }}£{{ %s.shipping }}{{ end }}' % (D, D))
        out = (row("Subtotal", "£{{ %s.subtotal }}" % D)
               + "{{ if %s.discount }}" % D + row("Discount", "−£{{ %s.discount }}" % D) + "{{ end }}"
               + row("Delivery{{ if %s.shipping_method }} <span style=\"color:%s;\">({{ %s.shipping_method }})</span>{{ end }}" % (D, MUTED, D), ship)
               + f'<tr><td colspan="2" style="padding:6px 0 0;border-top:1px solid {LINE};font-size:0;line-height:0;">&nbsp;</td></tr>'
               + row("Total", "£{{ %s.total }}" % D, True)
               + "{{ if %s.tax }}" % D + f'<tr><td colspan="2" align="right" style="padding:0;font:13px/20px {SANS};color:{MUTED};">'
               "Includes VAT of £{{ %s.tax }}</td></tr>{{ end }}" % D)
    else:
        out = (row("Subtotal", f"£{SAMPLE['subtotal']}") + row(f'Delivery <span style="color:{MUTED};">({SAMPLE["method"]})</span>', "Free")
               + f'<tr><td colspan="2" style="padding:6px 0 0;border-top:1px solid {LINE};font-size:0;line-height:0;">&nbsp;</td></tr>'
               + row("Total", f"£{SAMPLE['total']}", True)
               + f'<tr><td colspan="2" align="right" style="padding:0;font:13px/20px {SANS};color:{MUTED};">Includes VAT of £{SAMPLE["tax"]}</td></tr>')
    return text_row(f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0">{out}</table>', "16px 48px 0")


def address(ctx, which):
    if not ctx.live:
        return "<br>".join(SAMPLE["addr"])
    a = f".Tx.Data.order.{which}"
    return ("{{ %s.name }}<br>{{ %s.address1 }}<br>{{ if %s.address2 }}{{ %s.address2 }}<br>{{ end }}{{ %s.city }}<br>{{ %s.zip }}<br>{{ %s.country }}"
            % (a, a, a, a, a, a, a))


def facts(heading, rows, pad="40px 48px 0"):
    """label | text rows, the F3 'Good to know' pattern. rows: (label, text, go_condition or None)."""
    out = ""
    for i, (label, text, cond) in enumerate(rows):
        top = f"border-top:1px solid {LINE};" if i == 0 else ""
        row = (f'<tr><td class="stack lbl" width="34%" valign="top" style="width:34%;padding:14px 16px 14px 0;{top}border-bottom:1px solid {LINE};'
               f'font:600 14.5px/21px {SANS};color:{HEAD};">{label}</td>'
               f'<td class="stack nb" valign="top" style="padding:14px 0;{top}border-bottom:1px solid {LINE};font:14.5px/22px {SANS};color:{INK};">{text}</td></tr>')
        out += ("{{ if %s }}" % cond + row + "{{ end }}") if cond else row
    return text_row(f'<h3 style="margin:0 0 16px;font:400 24px/30px {SERIF};color:{HEAD};">{heading}</h3>'
                    f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0">{out}</table>', pad)


def details(ctx):
    D = ".Tx.Data.order"
    if ctx.live:
        to = ("{{ if %s.pickup }}Click &amp; Collect from our Ringwood shop:<br>%s<br>Mon–Fri, 9am–5pm{{ else }}%s{{ end }}"
              % (D, SHOP, address(ctx, "shipping_address")))
        label = "{{ if %s.pickup }}Collecting from{{ else }}Delivering to{{ end }}" % D
        rows = [(label, to, f"or {D}.pickup {D}.shipping_address"), ("Billing address", address(ctx, "billing_address"), f"{D}.billing_address"),
                ("Payment", "{{ %s.payment }}" % D, f"{D}.payment")]
    else:
        rows = [("Delivering to", address(ctx, "shipping_address"), None), ("Billing address", address(ctx, "billing_address"), None),
                ("Payment", SAMPLE["payment"], None)]
    return facts("Your details", rows)


RETURNS = f"{SITE}/policies/refund-policy"


def next_steps(ctx):
    D = ".Tx.Data.order"
    dispatch = "In-stock items ordered before 1pm on a working day go out the same day. We'll email your tracking number when it's dispatched."
    collect = "In-stock items are usually ready within 24 hours. We'll email you when it's ready to collect."
    rows = [("What happens next", ("{{ if %s.pickup }}%s{{ else }}%s{{ end }}" % (D, collect, dispatch)) if ctx.live else dispatch, None),
            ("Custom-built clubs", "These take 7 to 14 working days. We'll email you to confirm the date.",
             ".Tx.Data.has_custom_clubs" if ctx.live else None),
            ("Returns", f'You have 30 days from delivery to ask for a return, unused and in its original packaging. Custom-fitted, '
                        f'personalised and special-order items can\'t be returned unless faulty. '
                        f'<a href="{RETURNS}" style="color:{G};">Our returns policy</a>', None),
            ("Questions?", f"Reply to this email or call us on {PHONE}, Monday to Friday, 9am to 5pm.", None)]
    if not ctx.live:
        rows[1] = ("Custom-built clubs", rows[1][1] + f' <span style="color:{MUTED};">(only shown for custom clubs)</span>', None)
    return facts("Good to know", rows)


def join_line(ctx):
    """The one non-transactional line the pack allows: non-members only."""
    line = text_row(p(f'Not a member yet? Free membership gives you 5% off everything next time. '
                      f'<a href="{f1.URL["join"]}" style="color:{G};font-weight:600;">Join free</a>', 14.5, MUTED, "0"), "32px 48px 0")
    return ("{{ if not .Tx.Data.is_member }}" + line + "{{ end }}") if ctx.live else line


def footer(ctx):
    a = f'style="color:{WHITE};text-decoration:none;"'
    small = f'style="color:{ON_DARK};"'
    return (f'<tr><td align="center" bgcolor="{G}" style="background:{G};padding:32px 48px;text-align:center;">'
            f'<img src="{ctx.img["logo"]}" width="130" alt="Evolution Golf" style="width:130px;height:auto;margin:0 auto 14px;">'
            f'<p style="margin:0;font:12px/20px {SANS};color:{ON_DARK};">Evolution Golf, Unit 3, Parvenah Park, Embankment Way, Ringwood, BH24 1WL</p>'
            f'<p style="margin:8px 0;font:500 12px/20px {SANS};color:{WHITE};">' + " · ".join(f'<a href="{u}" {a}>{n}</a>' for n, u in SOCIAL.items()) + '</p>'
            f'<p class="foot" style="margin:0;font:12px/20px {SANS};color:{ON_DARK};">You\'re receiving this because you placed an order at evolutiongolf.co.uk.<br>'
            f'<a href="{SITE}/policies/terms-of-service" {small}>Terms</a> · <a href="{SITE}/policies/privacy-policy" {small}>Privacy</a> · '
            f'<a href="{RETURNS}" {small}>Returns</a></p></td></tr>')


def e1(ctx):
    status = v(ctx, '{{ if .Tx.Data.order.status_url }}{{ .Tx.Data.order.status_url }}{{ else }}' + SITE + '/account{{ end }}', "#")
    body = (intro("Order " + v(ctx, "{{ .Tx.Data.order.name }}", SAMPLE["name"]), f"Thanks for your order{name_suffix(ctx)}",
                  "We've got it. Here's everything in one place.")
            + items(ctx) + totals(ctx)
            + text_row(button("View your order", status), "28px 48px 0")
            + details(ctx) + next_steps(ctx) + join_line(ctx) + text_row("", "0 0 40px") + footer(ctx))
    return f1.shell(ctx, body, "Thanks for your order. Here's what you bought and what happens next.")


EMAILS = [dict(key="e1", fn=e1, name="Order confirmation", timing="Every web order · straight away", sender="⛳ Evolution Golf",
               subject="Order {{ .Tx.Data.order.name }} confirmed", preview="Thanks for your order. Here's what you bought and what happens next.",
               slots=[])]


def build():
    OUT.mkdir(exist_ok=True)
    for f in OUT.glob("*.html"):
        f.unlink()
    live = {"logo": b.LIVE["logo"], "roundel": b.LIVE["roundel"], **PHOTOS}
    for e in EMAILS:
        (OUT / f"{e['key']}.html").write_text(e["fn"](f1.Ctx(live, "now", True, {}, live=True)))
        (OUT / f"{e['key']}.preview.html").write_text(e["fn"](f1.Ctx(live, "now", True, {}, live=False)))
    print("f8:", len(EMAILS), "email")


if __name__ == "__main__":
    build()
