"""Email builder for Evoflows templates: edit an approved email's text, move/remove/duplicate its blocks, add brand blocks
from a library, preview it as different customers, then draft -> approve -> publish (PUT /templates/{key}).

Blocks are the rows of the email's 600px card, cut losslessly from the template, so the design can't drift: you edit
words, not layout. Personalisation and conditions ({{ ... }}) are locked: a saved block must carry exactly the same
template tokens as the block it came from. Every version is kept with who saved, approved and published it; restoring is
publishing an earlier version. Nothing here switches a flow on or sends to customers (tests go to staff addresses only).
"""
import datetime as dt
import html as htmllib
import json
import re
import threading

from . import config, design, evoflows

STORE = config.DATA_DIR / "builder"
OUT = evoflows.OUT
_lock = threading.Lock()

TOK = re.compile(r"\{\{.*?\}\}", re.S)
SPLIT = re.compile(r"(<table\b|</table>|</tr>|\{\{-?\s*(?:if|range|with)\b.*?\}\}|\{\{-?\s*end\s*-?\}\})", re.S)
SEG = re.compile(r"(<[^>]+>|\{\{.*?\}\})", re.S)
BUTTON_SIG = "display:inline-block;padding:15px 30px"
PANEL_SIG = 'bgcolor="[[c:stone]]"'  # emails are stored tokenised (see design.py)
IMG_SRC = re.compile(r'<img[^>]+src="([^"]*)"', re.I)
CODE_RE = re.compile(r"coupon_code|discount_code|/discount/|\bcode\s+[A-Z0-9]{4,}\b")
# Luke, 12 Dec 2026: a free join's own 5% code (single use, that customer only) arrives on the membership event; F2 Free E1 shows it.
PERSONAL_CODE = ("f2_fe1",)
PERSONAL_CODE_TOKENS = ("{{ if .discount_code }}", "{{ .discount_code }}")
URGENCY_RE = re.compile(r"ends tonight|expires? (in|tomorrow|today|soon)|last chance|only \d+ (left|hours)|hurry|don't miss out", re.I)
ALLOWED_IMG = ("https://cdn.shopify.com/", "https://evolutiongolf.co.uk/")
SENDERS = ["⛳ Evolution Golf", "Alex at Evolution Golf"]


def _now():
    return dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")


# ---------------- splitting ----------------
def split(html):
    """(head, blocks, tail): blocks are the card's top-level rows; a top-level {{ if }}…{{ end }} stays with its rows."""
    i = html.find('class="card"')
    if i < 0:
        raise ValueError("not an editorial email (no card)")
    start = html.find(">", i) + 1
    depth, tpl, inline, cur, end, blocks = 1, 0, 0, start, None, []
    for m in SPLIT.finditer(html, start):
        t = m.group(0)
        if t.startswith("<table"):
            depth += 1
        elif t == "</table>":
            depth -= 1
            if depth == 0:
                end = m.start()
                break
        elif depth == 1 and t == "</tr>" and tpl == 0:
            blocks.append(html[cur:m.end()])
            cur = m.end()
        elif depth == 1 and t.startswith("{{"):
            is_end = re.match(r"\{\{-?\s*end", t)
            if tpl == 0 and (inline or html[cur:m.start()].strip()):
                # a condition inside a row (e.g. "Welcome{{ if first_name }}, Sam{{ end }}."): part of that row, not a block edge
                inline += -1 if is_end else 1
            elif is_end:
                tpl -= 1
                if tpl == 0:
                    blocks.append(html[cur:m.end()])
                    cur = m.end()
            else:
                tpl += 1
    if end is None:
        raise ValueError("card not closed")
    if html[cur:end].strip():
        blocks.append(html[cur:end])
        cur = end
    return html[:start], blocks, html[cur:]


def tokens(s):
    return sorted(TOK.findall(s))


# ---------------- block settings and audience (the full editor) ----------------
# A block's settings and "only show to" condition are a wrapper row around its original rows, so the rows inside stay
# exactly as approved and the server rebuilds the wrapper itself (the editor never sends wrapper HTML).
COND = {  # key -> (Go condition, label)
    "members": (".Tx.Data.is_member", "Members (Free or annual)"), "non_members": ("not .Tx.Data.is_member", "Not members"),
    "annual": (".Tx.Data.is_annual", "Annual members"), "free": (".Tx.Data.is_free_member", "Free members"),
    "not_annual": ("not .Tx.Data.is_annual", "Everyone except annual members"),
    "trolley": (".Tx.Data.has_trolley", "Basket or order has a trolley"),
    "motocaddy": (".Tx.Data.has_motocaddy_trolley", "Basket or order has a Motocaddy trolley"),
    "clubs": ("(or .Tx.Data.has_clubs .Tx.Data.has_used_clubs)", "Basket or order has clubs or used clubs"),
    "hardware": (".Tx.Data.has_hardware", "Basket or order has a trolley, clubs or used clubs"),
    "no_hardware": ("not .Tx.Data.has_hardware", "No trolley or clubs in the basket or order"),
    "shoes": (".Tx.Data.has_shoes", "Basket or order has shoes"),
    "named": (".Tx.Data.first_name", "We know their first name"),
}
SPACES = (0, 8, 16, 24, 32, 48)
DEFAULT_SET = {"pt": 0, "pb": 0, "al": "l", "bg": "w"}
WRAP_RE = re.compile(r'^(\{\{ if (.+?) \}\})?<tr class="egb pt(\d+) pb(\d+) al([lc]) bg([ws])"><td[^>]*><table role="presentation" '
                     r'width="100%" cellpadding="0" cellspacing="0" border="0">(.*)</table></td></tr>(\{\{ end \}\})?$', re.S)
GO_COND = {v[0]: k for k, v in COND.items()}


def clean_settings(s):
    s = s or {}
    out = dict(DEFAULT_SET)
    for k in ("pt", "pb"):
        try:
            v = int(s.get(k, 0))
        except (TypeError, ValueError):
            v = 0
        out[k] = v if v in SPACES else 0
    out["al"] = "c" if s.get("al") == "c" else "l"
    out["bg"] = "s" if s.get("bg") == "s" else "w"
    return out


def wrap(inner, settings=None, cond=""):
    s = clean_settings(settings)
    if cond and cond not in COND:
        raise ValueError("Unknown audience for a block.")
    if s == DEFAULT_SET and not cond:
        return inner
    style = f"padding:{s['pt']}px 0 {s['pb']}px 0;" + ("text-align:center;" if s["al"] == "c" else "")
    bg = ' bgcolor="[[c:stone]]"' if s["bg"] == "s" else ""
    row = (f'<tr class="egb pt{s["pt"]} pb{s["pb"]} al{s["al"]} bg{s["bg"]}"><td{bg} style="{style}"><table role="presentation" '
           f'width="100%" cellpadding="0" cellspacing="0" border="0">{inner}</table></td></tr>')
    return "{{ if " + COND[cond][0] + " }}" + row + "{{ end }}" if cond else row


def unwrap(block):
    """(inner rows, settings, audience key) for a block; plain blocks have default settings and no audience."""
    m = WRAP_RE.match(block.strip())
    if not m or bool(m.group(1)) != bool(m.group(8)) or (m.group(2) and m.group(2) not in GO_COND):
        return block, dict(DEFAULT_SET), ""
    return m.group(7), {"pt": int(m.group(3)), "pb": int(m.group(4)), "al": m.group(5), "bg": m.group(6)}, GO_COND.get(m.group(2) or "", "")


# ---------------- labels ----------------
GO_FIELD = {"is_annual": "annual member", "is_free_member": "Free member", "is_member": "member (Free or annual)",
            "has_trolley": "has a trolley", "has_motocaddy_trolley": "has a Motocaddy trolley", "has_electric_trolley": "has an electric trolley", "has_clubs": "has clubs",
            "has_used_clubs": "has used clubs", "has_hardware": "has a trolley, clubs or used clubs", "has_shoes": "has shoes",
            "first_name": "we have their first name", "auto_renew": "it renews automatically", "renews_on": "we know the date",
            "discount_code": "they have a code", "items": "the basket has items", "preferences_url": "a preferences page exists"}


def ctl_label(word, rest, stack):
    """Editor label for one control token; `stack` tracks the open if/with/range blocks of the segment list.
    `with` is a data check: hidden, its else reads "If the details are missing:". An `end` reads "Everyone again:" when it
    closes the last visible choice, else names the choice it closes (UX review, 14 Dec 2026)."""
    if word in ("if", "with", "range"):
        stack.append({"w": word, "what": go_label(rest) if word == "if" else "", "else": False})
        return f"If {go_label(rest)}:" if word == "if" else ("For each item:" if word == "range" else "")
    top = stack[-1] if stack else {"w": "if", "what": "", "else": False}
    if word == "else":
        top["else"] = True
        if rest.startswith("if "):
            return f"Otherwise, if {go_label(rest[3:])}:"
        if top["w"] == "with":  # nested data checks: the inner fallback and the outer one each get their own wording
            return "If some details are missing:" if any(x["w"] == "with" for x in stack[:-1]) else "If the details are missing:"
        return "Otherwise:"
    if stack:
        stack.pop()
    outer = [x for x in stack if x["w"] != "with" or x["else"]]
    if top["w"] == "with" and not top["else"]:
        return ""
    if any(x["w"] == "with" and not x["else"] for x in stack) and not outer:
        return ""  # a with's fallback may still follow: its own end says "Everyone again"
    if top["w"] == "range":
        return "End of the item list"
    return "Everyone again:" if not outer else (f"End of \u201cif {top['what']}\u201d" if top["what"] else "End")


def go_label(expr):
    e = expr.strip()
    if e.startswith("not "):
        rest = e[4:].strip()
        m = re.fullmatch(r"\((or|and) (.+)\)", rest)
        if m:  # "not (or a b)" = neither a nor b; "not (and a b)" = not both
            parts = [go_label(p) for p in re.findall(r"\.[\w.]+|\([^)]*\)", m.group(2))]
            return ("neither " + " nor ".join(parts)) if m.group(1) == "or" else ("not both " + " and ".join(parts))
        return "not " + go_label(rest)
    m = re.fullmatch(r"\(?(or|and) (.+?)\)?", e)
    if m and m.group(0).startswith(("(or", "(and", "or ", "and ")):
        parts = re.findall(r"\.[\w.]+|\([^)]*\)", m.group(2))
        return f" {m.group(1)} ".join(go_label(p) for p in parts)
    name = e.split(".")[-1].strip("()")
    return GO_FIELD.get(name, name.replace("_", " "))


def _whole_block_if(rest):
    """True if the `if` just before `rest` has no top-level else and its end closes the block."""
    depth = 1
    for m in re.finditer(r"\{\{-?\s*(if|with|range|else|end)\b.*?-?\}\}", rest, re.S):
        w = m.group(1)
        if w in ("if", "with", "range"):
            depth += 1
        elif w == "else" and depth == 1:
            return False
        elif w == "end":
            depth -= 1
            if depth == 0:
                return not re.sub(r"<[^>]+>", "", rest[m.end():]).strip()
    return False


def block_meta(b):
    s = b.lstrip()
    conds = []
    while True:
        m = re.match(r"\{\{-?\s*if (.+?)\s*-?\}\}", s, re.S)
        if not m or not _whole_block_if(s[m.end():]):  # an if with an else isn't a condition on the whole block (UX review, 14 Dec)
            break
        conds.append(go_label(m.group(1)))
        s = s[m.end():].lstrip()
    text = re.sub(r"\s+", " ", htmllib.unescape(re.sub(r"<[^>]+>|\{\{.*?\}\}", " ", b))).strip()
    kind = ("Footer" if ".Tx.Data.unsubscribe_url" in b else "Header" if "eg-email-logo" in b else
            "Product from the basket" if "range .Tx.Data.items" in b or ".Tx.Data.order.first_item" in b else
            "Membership offer" if "Evolution Golf Membership" in text else
            "Button" if BUTTON_SIG in b and len(text) < 40 else "Panel" if PANEL_SIG in b else
            "Photo" if "<img" in b and len(text) < 40 else "Benefits table" if "width=\"44%\"" in b else
            "Text" if text else "Spacing")
    return {"only_if": " and ".join(conds), "kind": kind, "summary": text[:90], "buttons": b.count(BUTTON_SIG),
            "panels": b.count(PANEL_SIG)}


def segments(b):
    """The block as [kind, value] parts: "tag" and control tokens are locked; "text" is editable; "tok" shows as a chip.
    Control tokens carry a third item, a plain label for the editor (Layton, 14 Dec 2026: the renewal email's branches ran
    together into one sentence). `with` (a data check) and its `end` get "" (hidden); its `else` is the missing-data fallback."""
    out, stack = [], []
    for part in SEG.split(b):
        if not part:
            continue
        if part.startswith("<"):
            out.append(["tag", part])
        elif part.startswith("{{"):
            ctl = re.match(r"\{\{-?\s*(if|else|end|range|with)\b\s*(.*?)\s*-?\}\}", part, re.S)
            out.append(["ctl", part, ctl_label(ctl.group(1), ctl.group(2), stack)] if ctl else ["tok", part])
        elif part.strip():
            out.append(["text", part])
        else:
            out.append(["tag", part])
    return out


TOK_LABEL = {".discount_code": "their 5% code", ".renews_on": "renewal date", ".Tx.Data.first_name": "first name", ".title": "product name", ".qty": "quantity", ".line_total": "line price",
             ".price": "price", ".Tx.Data.total": "basket total", ".Tx.Data.order.first_item.title": "product name",
             ".image": "product photo", ".Tx.Data.recovery_url": "basket link", ".Tx.Data.unsubscribe_url": "unsubscribe link"}


def tok_label(t):
    inner = t.strip("{} ").strip()
    if "(index .Tx.Data.items 0).title" in inner:
        return "product name"
    return TOK_LABEL.get(inner, inner.replace(".Tx.Data.", "").replace("_", " "))


# ---------------- preview: a small renderer for the Go-template subset our emails use ----------------
SAMPLE_ITEM = {"title": "Motocaddy 2026 M1 DHC Standard Lithium Electric Golf Trolley", "qty": "1", "price": "799.00",
               "line_total": "799.00", "url": "https://evolutiongolf.co.uk/",
               "image": "https://cdn.shopify.com/s/files/1/0499/9014/0061/files/2026M1DHCThumbnail.png"}


SAMPLE_ADDRESS = {"name": "Sam Golfer", "address": "12 Fairway Close", "address2": None, "province": None, "city": "Ringwood", "zip": "BH24 1AA",
                  "country": "United Kingdom"}


# Example baskets for previews (flow pages' Basket switch). Only the electric trolley is a real product; the others are labelled
# examples, with no photo.
BASKETS = {"electric": (SAMPLE_ITEM, {"has_trolley": True, "has_electric_trolley": True, "has_motocaddy_trolley": True, "has_hardware": True}),
           "push": ({"title": "Example push trolley", "qty": "1", "price": "149.00", "line_total": "149.00", "url": "#", "image": ""},
                    {"has_trolley": True, "has_hardware": True}),
           "clubs": ({"title": "Example driver", "qty": "1", "price": "349.00", "line_total": "349.00", "url": "#", "image": ""},
                     {"has_clubs": True, "has_hardware": True}),
           "other": ({"title": "Example golf glove", "qty": "2", "price": "24.00", "line_total": "48.00", "url": "#", "image": ""}, {}),
           # F8 made to order (Layton, 9 Dec 2026): sent to the manufacturer
           "custom": ({"title": "Example custom-built irons", "qty": "1", "price": "999.00", "line_total": "999.00", "url": "#", "image": ""},
                      {"has_clubs": True, "has_hardware": True, "has_custom_clubs": True, "is_made_to_order": True})}


# Under-£300 paths (F3/F4 "lo" emails) preview baskets under £300; £300+ paths ("hi", Alex's E3) baskets of £300 or more.
_ex = lambda t, q, p: {"title": t, "qty": q, "price": p, "line_total": f"{float(p) * int(q):.2f}", "url": "#", "image": ""}
BASKETS_BY = {
    "lo": {"electric": _ex("Example electric trolley", "1", "279.00"), "push": _ex("Example push trolley", "1", "149.00"),
           "clubs": _ex("Example wedge", "1", "129.00"), "other": _ex("Example golf glove", "2", "24.00")},
    "hi": {"push": _ex("Example push trolley and bag", "1", "329.00"), "clubs": _ex("Example driver", "1", "349.00"),
           "other": _ex("Example golf bag", "1", "319.00")}}


def path_of(key):
    k = key or ""
    return "lo" if k.endswith("lo") else "hi" if k.endswith(("hi", "_e3h")) else None


def sample(audience="non", name=True, basket="electric", path=None):
    item, flags = BASKETS.get(basket, BASKETS["electric"])
    item = (BASKETS_BY.get(path) or {}).get(basket, item)
    d = _sample(audience, name)
    d.update({"items": [item], "total": item["line_total"], "has_trolley": False, "has_electric_trolley": False,
              "has_motocaddy_trolley": False, "has_hardware": False, "has_clubs": False, "has_used_clubs": False, **flags})
    d["order"]["first_item"] = {"title": item["title"], "image": item["image"], "url": "#"}
    return d


def money(total, shipping=0, discount=0):
    """order.money as Evoflows sends it: 2-dp strings. Subtotal is after discounts (Shopify); VAT is the 20% inside the total."""
    return {"subtotal": f"{total - shipping:.2f}", "discount": f"{discount:.2f}", "shipping": f"{shipping:.2f}",
            "tax": f"{total / 6:.2f}", "total": f"{total:.2f}"}


def _sample(audience="non", name=True):
    return {"first_name": "Sam" if name else "", "items": [SAMPLE_ITEM], "total": "799.00", "recovery_url": "#",
            "unsubscribe_url": "#", "preferences_url": "", "is_annual": audience == "annual",
            "is_free_member": audience == "free", "is_member": audience != "non", "has_trolley": True,
            "has_motocaddy_trolley": True, "has_electric_trolley": True, "has_hardware": True, "has_clubs": False, "has_used_clubs": False, "has_shoes": False,
            "has_custom_clubs": False, "is_made_to_order": False,
            "order": {"first_item": {"title": SAMPLE_ITEM["title"], "image": SAMPLE_ITEM["image"], "url": "#"}, "total": "799.00",
                      "age_days": 4, "source": "web", "name": "#10482", "status_url": "#",
                      "items": [{**SAMPLE_ITEM, "variant": "Black / 18 Hole", "properties": []}], "subtotal": 799, "shipping": 0, "discount": 0,
                      "tax": 133.17, "money": money(799),  # Evoflows (Luke, 16 Dec 2026): plain amounts are numbers, money.* the 2-dp strings "shipping_method": "Free Standard Delivery", "payment": "Visa ending 4242", "pickup": False,
                      "shipping_address": SAMPLE_ADDRESS, "billing_address": SAMPLE_ADDRESS}}


def _lookup(path, data, dot):
    if path == ".":
        return dot
    base, parts = (data, path[len(".Tx.Data."):].split(".")) if path.startswith(".Tx.Data.") else (dot, path[1:].split("."))
    v = base
    for p in parts:
        v = v.get(p) if isinstance(v, dict) else None
    return v


def _eval(expr, data, dot):
    e = expr.strip()
    if e.startswith("(") and e.endswith(")") and e.count("(") == 1:
        e = e[1:-1].strip()
    m = re.fullmatch(r"\(index (\.[\w.]+) (\d+)\)\.(\w+)", e)
    if m:
        lst = _lookup(m.group(1), data, dot) or []
        i = int(m.group(2))
        return (lst[i] if i < len(lst) else {}).get(m.group(3))
    if e.startswith("not "):
        return not _eval(e[4:], data, dot)
    m = re.fullmatch(r'eq (\.[\w.]+) "([^"]*)"', e)
    if m:
        return str(_lookup(m.group(1), data, dot)) == m.group(2)
    m = re.fullmatch(r"(or|and) (.+)", e)
    if m:
        # Go semantics: or = the first true value (else the last), and = the first false value (else the last); "…" literals allowed
        vals = [p[1:-1] if p.startswith('"') else _eval(p, data, dot) for p in re.findall(r'\([^()]*\)|\.[\w.]+|"[^"]*"', m.group(2))]
        for v in vals:
            if bool(v) == (m.group(1) == "or"):
                return v
        return vals[-1] if vals else None
    return _lookup(e, data, dot)


def render(tpl, data):
    """Render our templates' Go subset: values, if / else if / else / end, range, with, (index …), not, or, and."""
    parts = re.split(r"(\{\{.*?\}\})", tpl, flags=re.S)
    pos = 0

    def block(dot, stop=("end",)):
        nonlocal pos
        out = []
        while pos < len(parts):
            p = parts[pos]
            pos += 1
            if not p.startswith("{{"):
                out.append(p)
                continue
            inner = p[2:-2].strip().strip("-").strip()
            word = inner.split(" ", 1)[0]
            if word in ("end", "else") and word in stop or inner.startswith("else") and "else" in stop:
                return "".join(out), inner
            if word == "if":
                cond = inner[3:]
                branches, chosen = [], None
                while True:
                    body, ended = block(dot, ("end", "else"))
                    if chosen is None and (cond is None or _eval(cond, data, dot)):
                        chosen = body
                    if ended == "end":
                        break
                    cond = ended[8:] if ended.startswith("else if") else None
                out.append(chosen or "")
            elif word == "range":
                lst = _eval(inner[6:], data, dot) or []
                start, body = pos, ""
                if not lst:
                    block(None, ("end",))  # skip the body
                for item in lst:
                    pos = start
                    piece, _ = block(item, ("end",))
                    body += piece
                out.append(body)
            elif word == "with":  # with … (else …) end
                v = _eval(inner[5:], data, dot)
                body, ended = block(v, ("end", "else"))
                other = block(dot, ("end",))[0] if ended == "else" else ""
                out.append(body if v else other)
            else:
                v = _eval(inner, data, dot)
                out.append(htmllib.escape(str(v)) if v not in (None, False) else "")
        return "".join(out), None

    return block(None, ())[0]


# ---------------- versions ----------------
def _path(key):
    return STORE / f"{key}.json"


def _load(key):
    try:
        return json.loads(_path(key).read_text())
    except Exception:
        return {"versions": [], "published": None}


def _save(key, rec):
    STORE.mkdir(parents=True, exist_ok=True)
    tmp = _path(key).with_suffix(".tmp")
    tmp.write_text(json.dumps(rec, ensure_ascii=False))
    tmp.replace(_path(key))


def variants():
    try:
        return json.loads((STORE / "_variants.json").read_text())
    except Exception:
        return {}


def is_template(key):
    return key in evoflows.manifest()["templates"] or key in variants() or key in customs()


def customs():
    """Emails composed from scratch in the editor: {key: {name, html_t, subject, preview_text, from_name, by, at}}."""
    try:
        return json.loads((STORE / "_custom.json").read_text())
    except Exception:
        return {}


def create_custom(name, start, who):
    """A new email. start: "blank" (brand header, a heading, a paragraph, a button, footer) or an email key to copy."""
    name = re.sub(r"\s+", " ", str(name or "")).strip()[:80]
    if not name:
        raise ValueError("Give the new email a name.")
    slug = re.sub(r"[^a-z0-9]+", "_", name.lower()).strip("_")[:24] or "email"
    if start and start != "blank":
        if not is_template(start):
            raise ValueError("Unknown email to copy.")
        src = live(start)
        html_t, subject, pre, frm = src["html_t"], src["subject"], src["preview_text"], src["from_name"]
    else:
        b = base("f1_e1")  # the general (non-member) header and footer
        head, blocks, tail = split(b["html_t"])
        lib = {x["name"]: x["html"] for x in library()}
        kinds = [block_meta(x)["kind"] for x in blocks]
        foot = kinds.index("Footer")
        keep = [blocks[kinds.index("Header")], lib.get("Heading and intro", ""), lib.get("Plain paragraph", ""), lib.get("Button", "")] + blocks[foot:]
        html_t, subject, pre, frm = head + "".join(x for x in keep if x) + tail, "", "", SENDERS[0]
    with _lock:
        c = customs()
        key, i = f"new_{slug}", 2
        while key in c or key in evoflows.manifest()["templates"]:
            key, i = f"new_{slug}_{i}", i + 1
        c[key] = {"name": name, "html_t": html_t, "subject": subject, "preview_text": pre, "from_name": frm, "by": who, "at": _now(),
                  "copied_from": None if start in (None, "", "blank") else start}
        STORE.mkdir(parents=True, exist_ok=True)
        (STORE / "_custom.json").write_text(json.dumps(c, ensure_ascii=False))
    return {"key": key}


def emails():
    """Every email the editor can open, for the Emails page."""
    man = evoflows.manifest()
    flow_of = {t: f for f, m in man["flows"].items() for t in m["templates"]}
    out = []
    for key in all_keys():
        rec = _load(key)
        cur = live(key)
        latest = rec["versions"][-1] if rec["versions"] else None
        out.append({"key": key, "name": cur["name"], "subject": cur["subject"], "flow": flow_of.get(key) or flow_of.get(variants().get(key, "")),
                    "custom": key in customs(), "variant": key in variants(), "published_n": rec.get("published"),
                    "pending": latest["status"] if latest and latest["status"] in ("draft", "approved") else None,
                    "pending_n": latest["n"] if latest and latest["status"] in ("draft", "approved") else None,
                    "pending_subject": latest.get("subject") if latest and latest["status"] in ("draft", "approved") else None,
                    "edited_at": latest["at"] if latest else None, "comments": sum(1 for c in comments(key) if not c.get("resolved"))})
    return out


# ---------------- comments ----------------
def comments(key):
    try:
        return json.loads((STORE / "_comments" / f"{key}.json").read_text())
    except Exception:
        return []


def add_comment(key, text, block, who, reply_to=None):
    text = str(text or "").strip()[:2000]
    if not text:
        raise ValueError("Write a comment first.")
    with _lock:
        cs = comments(key)
        cid = max([c["id"] for c in cs] + [0]) + 1
        cs.append({"id": cid, "text": text, "block": str(block or "")[:120], "by": who, "at": _now(), "resolved": False,
                   "reply_to": int(reply_to) if reply_to else None})
        (STORE / "_comments").mkdir(parents=True, exist_ok=True)
        (STORE / "_comments" / f"{key}.json").write_text(json.dumps(cs, ensure_ascii=False))
    return cs


def resolve_comment(key, cid, who, resolved=True):
    with _lock:
        cs = comments(key)
        for c in cs:
            if c["id"] == cid or c.get("reply_to") == cid:
                c.update(resolved=resolved, resolved_by=who if resolved else None)
        (STORE / "_comments" / f"{key}.json").write_text(json.dumps(cs, ensure_ascii=False))
    return cs


def create_variant(key):
    """A/B test version B of an email: starts as a copy of what customers get now, edited like any email."""
    vkey = f"{key}_b"
    with _lock:
        v = variants()
        v[vkey] = key
        STORE.mkdir(parents=True, exist_ok=True)
        (STORE / "_variants.json").write_text(json.dumps(v, indent=1))
    return vkey


def adopt_variant(key, vkey, who):
    """B won: publish B's content under the original email as a new version."""
    b = live(vkey)
    with _lock:
        rec = _load(key)
        n = max([v["n"] for v in rec["versions"]] + [0]) + 1
        rec["versions"].append({"n": n, "status": "approved", "subject": b["subject"], "preview_text": b["preview_text"], "from_name": b["from_name"],
                                "html_t": b["html_t"], "overrides": b["overrides"], "html": b["html"], "by": who, "at": _now(), "note": f"A/B test winner (from {vkey})",
                                "approved_by": who, "approved_at": _now()})
        _save(key, rec)
    return publish(key, n, who)


def _ht(v):
    return v.get("html_t") or design.tokenize(v["html"])


def _theme(v):
    return design.merge(design.brand(), v.get("overrides") or {})


def _final(v):
    """The email as customers get it: tokens filled from the brand theme plus this version's own overrides."""
    return design.render(_ht(v), _theme(v))


def all_keys():
    return sorted(set(evoflows.manifest()["templates"]) | set(variants()) | set(customs()))


def base(key):
    parent = variants().get(key)
    if parent:  # a test version starts from what customers get now
        p = live(parent)
        return {**p, "n": 0, "status": "approved build", "name": f"{p['name']} (test version B)", "by": "copy of the live email", "at": None}
    c = customs().get(key)
    if c:  # composed in the editor: its starting point is what it was created from
        return {"n": 0, "status": "approved build", "subject": c["subject"], "preview_text": c["preview_text"], "from_name": c["from_name"],
                "name": c["name"], "html_t": c["html_t"], "overrides": {}, "html": design.render(c["html_t"], design.brand()),
                "by": f"started by {c['by']}", "at": c["at"]}
    body = json.loads((OUT / "templates" / f"{key}.json").read_text())
    ht = design.tokenize(body["html"])
    return {"n": 0, "status": "approved build", "subject": body["subject"], "preview_text": body["preview_text"],
            "from_name": body.get("from_name") or SENDERS[0], "name": body.get("name", key), "html_t": ht, "overrides": {},
            "html": design.render(ht, design.brand()), "by": "approved build (repo)", "at": None}


def live(key):
    """What's on Evoflows (or will be pushed): the last published builder version, else the approved build."""
    rec = _load(key)
    if rec.get("published"):
        v = next(x for x in rec["versions"] if x["n"] == rec["published"])
        return {**base(key), **{k: v[k] for k in ("n", "subject", "preview_text", "from_name", "by", "at")}, "status": "published",
                "html_t": _ht(v), "overrides": v.get("overrides") or {}, "html": _final(v)}
    return base(key)


def template_body(key):
    """PUT /templates body for a key: the published builder version if there is one (used by flow approvals too)."""
    v = live(key)
    return tx({"name": v["name"], "subject": v["subject"], "preview_text": v["preview_text"], "html": v["html"], "from_name": v["from_name"]}, key)


def library():
    """Brand blocks cut from approved emails (so they're on-brand by construction)."""
    picks = [("Heading and intro", "f3_e1hi", "A good basket to join on", None), ("Plain paragraph", "f2_pe1", "Questions? Reply", None),
             ("Button", "f2_pe1", "Open my member portal", None), ("Benefits table", "f2_pe1", "10% off monthly", None),
             ("Numbered steps", "f2_pe1", "Three things to do this week", None), ("Membership panel", "f3_e1hi", "Evolution Golf Membership", None),
             ("Good to know", "f3_e1hi", "Good to know before you check out", None), ("Trust line", "f3_e1hi", "Advice from golfers", None),
             ("Product from the basket", "f3_e1hi", "Qty", "checkout"), ("Photo", "f1_e1", 'alt="A golf course', None)]
    out = []
    for name, key, needle, context in picks:
        try:
            _, blocks, _ = split(base(key)["html_t"])
        except Exception:
            continue
        b = next((x for x in blocks if (needle in x if needle.startswith("alt=") else needle in htmllib.unescape(re.sub(r"<[^>]+>", " ", x)))), None)
        if b:
            out.append({"id": f"lib:{len(out)}", "name": name, "from": key, "context": context, "html": b, "meta": block_meta(b)})
    return out


def doc(key):
    rec = _load(key)
    cur = live(key)
    latest = rec["versions"][-1] if rec["versions"] else None
    start = latest if latest and latest["status"] in ("draft", "approved") else cur
    head, blocks, tail = split(_ht(start))
    br = design.brand()
    opts = design.theme_doc()["options"]
    return {"key": key, "name": cur["name"], "senders": SENDERS, "published_n": rec.get("published"), "audiences": audiences(key),
            "design": {"brand": br, "overrides": start.get("overrides") or {}, "options": opts,
                       "stacks": design.stacks()},
            "editing": {"n": start["n"], "status": start["status"], "subject": start["subject"], "preview_text": start["preview_text"],
                        "from_name": start["from_name"],
                        "blocks": [_doc_block(start["n"], i, b) for i, b in enumerate(blocks)]},
            "ai": bool(config.ANTHROPIC_API_KEY),
            "testable": key in evoflows.manifest()["templates"] and any(key in m["templates"] for m in evoflows.manifest()["flows"].values()),
            "conds": [{"key": k, "label": v[1]} for k, v in COND.items()], "conds_go": {k: v[0] for k, v in COND.items()}, "spaces": list(SPACES), "custom": key in customs(),
            "versions": [{k: v.get(k) for k in ("n", "status", "subject", "by", "at", "note", "approved_by", "approved_at", "published_by", "published_at")}
                         for v in rec["versions"]][::-1],
            "library": [{**x, "segments": segments(x["html"])} for x in library()],
            "checks": checks(_final(start), start["subject"], key)}


def _doc_block(n, i, b):
    inner, s, cond = unwrap(b)
    meta = block_meta(inner)
    return {"src": f"v{n}:{i}", "html": inner, "meta": meta, "segments": segments(inner), "settings": s, "cond": cond}


def _source_block(key, src):
    """The approved rows a block came from (a wrapper's settings and audience removed)."""
    b = _source_raw(key, src)
    return None if b is None else unwrap(b)[0]


def _source_raw(key, src):
    if src.startswith("lib:"):
        lib = library()
        i = int(src[4:])
        return lib[i]["html"] if i < len(lib) else None
    m = re.fullmatch(r"v(\d+):(\d+)", src or "")
    if not m:
        return None
    n, i = int(m.group(1)), int(m.group(2))
    v = base(key) if n == 0 else next((x for x in _load(key)["versions"] if x["n"] == n), None)
    if not v:
        return None
    _, blocks, _ = split(_ht(v))
    return blocks[i] if i < len(blocks) else None


# Transactional emails (F8 order confirmation, 8 Dec 2026): sent for every order whatever the marketing consent, so they carry
# no unsubscribe link (pack §3.8). Only these keys skip the unsubscribe check.
TRANSACTIONAL = ("f8_",)


def transactional(key):
    return bool(key) and key.startswith(TRANSACTIONAL)


def tx(body, key):
    """Luke, 16 Dec 2026 (FLOW_API §20): a transactional template is pushed with "transactional": true, which skips Evoflows'
    unsubscribe-link check. Such a template can only be used by a transactional flow."""
    return {**body, "transactional": True} if transactional(key) else body


def checks(html, subject, key=None):
    errors, warnings = [], []
    if not (subject or "").strip():
        errors.append("The subject line is empty.")
    if transactional(key):
        if "unsubscribe" in html.lower():
            errors.append("A transactional email mustn't carry an unsubscribe link.")
    elif "{{ .Tx.Data.unsubscribe_url }}" not in html:
        errors.append("The unsubscribe link is missing (the footer block can't be removed).")
    opens = len(re.findall(r"\{\{-?\s*(?:if|range|with)\b", html))
    ends = len(re.findall(r"\{\{-?\s*end\s*-?\}\}", html))
    if opens != ends:
        errors.append("A condition was broken (an if/end pair doesn't match).")
    for src in IMG_SRC.findall(html):
        if not src.startswith(ALLOWED_IMG) and not src.startswith("{{"):
            errors.append(f"Image not on Shopify Files: {src[:80]}")
    text = htmllib.unescape(re.sub(r"<[^>]+>", " ", html)) + " " + (subject or "")
    if key in PERSONAL_CODE:  # the member's own one-use code from the portal (not a public code): only this exact token is allowed
        for t in PERSONAL_CODE_TOKENS:
            text = text.replace(t, " ")
    if CODE_RE.search(text):
        errors.append("Looks like a discount code: codes aren't allowed in flows.")
    if URGENCY_RE.search(text):
        errors.append("Deadline or urgency wording: only allowed with a real expiry (DMCC Act).")
    if "[CONFIRM" in text.upper():
        errors.append("A [CONFIRM: …] placeholder is still in the email: replace it with the confirmed wording first.")
    ht = design.tokenize(html)
    if ht.count(PANEL_SIG) > 1:
        warnings.append(f"{ht.count(PANEL_SIG)} stone panels: the design allows at most one.")
    if html.count(BUTTON_SIG) > 1:
        warnings.append(f"{html.count(BUTTON_SIG)} buttons: the design allows one primary button per email.")
    return {"errors": errors, "warnings": warnings}


def save(key, body, who):
    """New draft from the editor. Each block must carry the same {{ }} tokens as the block it came from."""
    blocks = body.get("blocks") or []
    if not blocks:
        raise ValueError("An email needs at least one block.")
    for b in blocks:
        src = _source_block(key, b.get("src", ""))
        if src is None:
            raise ValueError("A block came from somewhere unknown; reload the editor.")
        if b.get("cond") and ".Tx.Data.unsubscribe_url" in src:
            raise ValueError("The footer goes to everyone (it carries the unsubscribe link).")
        if tokens(src) != tokens(b.get("html", "")):
            raise ValueError("Personalisation or a condition inside a block was changed; only words can be edited.")
        if _tags(src) != _tags(b["html"]):
            raise ValueError("A block's layout was changed; only words can be edited.")
        from . import media
        known = None
        for tag_new, tag_old in zip(re.findall(r"<img\b[^>]*>", b["html"]), re.findall(r"<img\b[^>]*>", src)):
            new_src = (re.search(r'src="([^"]*)"', tag_new) or [None, ""])[1]
            if tag_new != tag_old and new_src != (re.search(r'src="([^"]*)"', tag_old) or [None, ""])[1]:
                known = known or media.known_urls()
                if new_src not in known:
                    raise ValueError("Images can only be swapped for ones in the Brand & media library.")
                if not (re.search(r'alt="([^"]*)"', tag_new) or [None, ""])[1].strip():
                    raise ValueError("A swapped image needs alt text.")
    from_name = body.get("from_name") if body.get("from_name") in SENDERS else live(key)["from_name"]
    cur = live(key)
    head, _, tail = split(cur["html_t"])
    html_t = head + "".join(wrap(b["html"], b.get("settings"), b.get("cond") or "") for b in blocks) + tail
    br = design.brand()
    overrides = design.diff(design.merge(br, body.get("overrides") or {}), br)  # only what differs from the brand theme
    html = design.render(html_t, design.merge(br, overrides))
    subject = str(body.get("subject", "")).strip()[:200]
    preview = str(body.get("preview_text", "")).strip()[:250]
    if tokens(subject) and not set(tokens(subject)) <= set(tokens(cur["subject"])):
        raise ValueError("The subject line can only use the personalisation it already had.")
    with _lock:
        rec = _load(key)
        n = max([v["n"] for v in rec["versions"]] + [0]) + 1
        for v in rec["versions"]:
            if v["status"] in ("draft", "approved"):
                v["status"] = "replaced"
        rec["versions"].append({"n": n, "status": "draft", "subject": subject, "preview_text": preview, "from_name": from_name,
                                "html_t": html_t, "overrides": overrides, "html": html, "by": who, "at": _now(),
                                "note": str(body.get("note", ""))[:300]})
        _save(key, rec)
    return {"n": n, "checks": checks(html, subject, key)}


def _tags(s):
    """Tags with image src/alt blanked: swapping a picture from the library is allowed, other layout changes aren't."""
    return [re.sub(r'\b(src|alt)="[^"]*"', r'\1=""', t) if t[:4].lower() == "<img" else t for t in re.findall(r"<[^>]+>", s)]


def _version(rec, n):
    v = next((x for x in rec["versions"] if x["n"] == n), None)
    if not v:
        raise KeyError(n)
    return v


def approve(key, n, who):
    with _lock:
        rec = _load(key)
        v = _version(rec, n)
        c = checks(_final(v), v["subject"], key)
        if c["errors"]:
            raise ValueError("Fix these first: " + " ".join(c["errors"]))
        if v["status"] == "replaced":
            raise ValueError(f"Version {n} is an older draft that a newer one replaced. Open the newest draft instead.")
        if v["status"] not in ("draft", "superseded"):
            raise ValueError(f"Version {n} is {v['status']}.")
        v.update(status="approved", approved_by=who, approved_at=_now())
        _save(key, rec)
    return v


def publish(key, n, who):
    """Push an approved version to Evoflows (PUT /templates/{key}). Live flows use it from their next send."""
    with _lock:
        rec = _load(key)
        v = _version(rec, n)
        if v["status"] not in ("approved", "superseded"):
            raise ValueError("Approve this version first.")
        if v["status"] == "superseded" and not v.get("approved_by"):
            raise ValueError("Approve this version first.")
        v["html"] = _final(v)
        body = tx({"name": base(key)["name"], "subject": v["subject"], "preview_text": v["preview_text"], "html": v["html"], "from_name": v["from_name"]}, key)
        status, res = evoflows._call("PUT", f"/templates/{key}", body)
        if status >= 400:
            raise ValueError(f"Evoflows refused it ({status}): {json.dumps(res)[:300]}")
        for x in rec["versions"]:
            if x["status"] == "published":
                x["status"] = "superseded"
        v.update(status="published", published_by=who, published_at=_now(), evoflows=res)
        rec["published"] = n
        _save(key, rec)
    evoflows._log({"at": _now(), "by": who, "push": f"publish email {key} v{n}", "status": status})
    return {"status": status, "response": res}


def restore_build(key, who):
    """Go back to the approved build from the repo (publishes it)."""
    b = base(key)
    status, res = evoflows._call("PUT", f"/templates/{key}", tx({k: b[k] for k in ("name", "subject", "preview_text", "html", "from_name")}, key))
    if status >= 400:
        raise ValueError(f"Evoflows refused it ({status})")
    with _lock:
        rec = _load(key)
        for x in rec["versions"]:
            if x["status"] == "published":
                x["status"] = "superseded"
        rec["published"] = None
        _save(key, rec)
    evoflows._log({"at": _now(), "by": who, "push": f"restore email {key} to the approved build", "status": status})
    return {"status": status}


def test(key, n, to, who):
    """Send a version to a staff inbox: uploaded under a separate draft key, so live flows never see it."""
    if not to.lower().endswith("@evolutiongolf.co.uk"):
        raise ValueError("Test sends go to @evolutiongolf.co.uk addresses only.")
    rec = _load(key)
    v = base(key) if n == 0 else _version(rec, n)
    if n and v["status"] == "superseded":  # an old version (e.g. after "Go back to this"): test what customers get now (16 Dec 2026)
        v = live(key)
    tkey = f"draft_{key}"
    st, res = evoflows._call("PUT", f"/templates/{tkey}", tx({"name": f"DRAFT {base(key)['name']}", "subject": v["subject"],
                                                             "preview_text": v["preview_text"], "html": _final(v), "from_name": v["from_name"]}, key))
    if st >= 400:
        raise ValueError(f"Evoflows refused the draft ({st}): {json.dumps(res)[:200]}")
    st, res = evoflows._call("POST", f"/templates/{tkey}/test", evoflows.test_body(key, to))
    evoflows._log({"at": _now(), "by": who, "push": f"test email {key} v{n} → {to}", "status": st})
    return {"status": st, "response": res}


AUDIENCE_NAME = {"non": "Customers who aren't members", "free": "Free members", "annual": "Annual members"}


NOT_MEMBER = {"not": {"field": "flags.is_member", "eq": True}}


def audiences(key):
    """Which preview audiences can actually get this email, from the flow definitions: a split branch on flags.is_annual = true
    holds the Annual members' emails and its sibling branches go to everyone else; F2 Free/Annual go to their own tier.
    (Layton, 14 Dec 2026: previewing F3 E1 as an Annual member showed the non-member email, which they never get.)"""
    k = key.split("__")[0]
    if k.startswith("f2_fe"):
        return ["free"]
    if k.startswith("f2_p"):
        return ["annual"]

    def walk(steps):
        for st in steps or []:
            if st.get("type") == "split":
                brs = st.get("branches") or []
                annual = [b for b in brs if (b.get("when") or {}).get("field") == "flags.is_annual" and (b.get("when") or {}).get("eq") is True]
                for b in brs:
                    if any(t == k for t in _templates(b.get("steps"))):
                        if annual:
                            return ["annual"] if b in annual else ["non", "free"]
                        w = b.get("when") or {}
                        if NOT_MEMBER in [w] + list(w.get("all") or []):  # e.g. F9 reminder: non-members only (22 Dec: preview offered Annual/Free)
                            return ["non"]
                        return walk(b.get("steps"))
            elif st.get("type") == "email" and st.get("template") == k:
                w_ = st.get("when") or {}
                if w_ == NOT_MEMBER or NOT_MEMBER in (w_.get("all") or []):  # e.g. F1 E4: non-members only
                    return ["non"]
                return None
        return None

    for f in sorted((OUT / "flows").glob("*.json")):
        try:
            got = walk(json.loads(f.read_text()).get("steps"))
        except Exception:
            got = None
        if got:
            return got
    return ["non", "free", "annual"]


def _templates(steps):
    for st in steps or []:
        if st.get("type") == "email":
            yield st.get("template")
        for b in st.get("branches") or []:
            yield from _templates(b.get("steps"))


def _not_sent(key, audience):
    who = ", ".join(AUDIENCE_NAME[a] for a in audiences(key))
    return (f'<!doctype html><html><body style="margin:0;background:#f3f5f4;font:16px/24px Arial,Helvetica,sans-serif;color:#16201b;">'
            f'<div style="max-width:520px;margin:60px auto;padding:28px 32px;background:#fff;border-radius:16px;">'
            f'<p style="margin:0;font-weight:700;font-size:18px;">{AUDIENCE_NAME[audience]} don\'t get this email.</p>'
            f'<p style="margin:10px 0 0;">The flow sends it to: {htmllib.escape(who)}. Pick one of those to preview it.</p></div></body></html>')


def preview(key, n=None, audience="non", html_t=None, overrides=None, theme=None, basket="electric"):
    """html_t: tokenised blocks from the editor (with head/tail); theme: a whole theme (brand theme drafts)."""
    if html_t is None:
        rec = _load(key)
        v = live(key) if n is None else (base(key) if n == 0 else _version(rec, n))
        html_t, overrides = _ht(v), v.get("overrides") if overrides is None else overrides
    if audience in AUDIENCE_NAME and audience not in audiences(key):
        return _not_sent(key, audience)
    th = design.merge(theme if theme is not None else design.brand(), overrides or {})
    data = sample(audience, basket=basket, path=path_of(key))
    if key in PERSONAL_CODE:  # an example of the member's own code (a real one comes on the membership event)
        data["event"] = {"data": {"tier": "free", "discount_code": "EVO-SIGNUP-7Q2K", "discount_percent": "5"}}
    return render(design.render(html_t, th), data)


def republish_for_theme(key, who, note):
    """After a brand theme change: re-publish what customers get, re-rendered with the new theme (their own overrides kept)."""
    if key in customs() and not _load(key).get("published"):
        return {"status": 200, "skipped": "new email, never published"}
    cur = live(key)
    with _lock:
        rec = _load(key)
        n = max([v["n"] for v in rec["versions"]] + [0]) + 1
        v = {"n": n, "status": "approved", "subject": cur["subject"], "preview_text": cur["preview_text"], "from_name": cur["from_name"],
             "html_t": cur["html_t"], "overrides": cur.get("overrides") or {}, "by": who, "at": _now(), "note": note,
             "approved_by": who, "approved_at": _now()}
        v["html"] = _final(v)
        rec["versions"].append(v)
        _save(key, rec)
    return publish(key, n, who)
