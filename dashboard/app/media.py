"""Brand and media library: the brand rules, every image our emails use (with where), and checked uploads to Shopify Files.

Uploads are checked before anything leaves the app: JPG or PNG, size, dimensions, alt text, and the white-background rule
(cut-outs with a transparent background are flattened onto pure white; a cut-out on a coloured background is refused).
Uploading needs SHOPIFY_STORE (xxx.myshopify.com) and SHOPIFY_ADMIN_TOKEN (Admin API, write_files) in Railway; without
them the checks still run and nothing is uploaded.
"""
import base64
import datetime as dt
import io
import json
import os
import re
import time

import httpx

from . import config, evoflows

STORE = config.DATA_DIR / "media.json"
SHOPIFY_STORE = os.getenv("SHOPIFY_STORE", "")
SHOPIFY_TOKEN = os.getenv("SHOPIFY_ADMIN_TOKEN", "")
SHOPIFY_API = "2025-10"
IMG = re.compile(r"<img\b[^>]*>", re.I)
ATTR = lambda tag, a: (re.search(rf'\b{a}="([^"]*)"', tag) or [None, ""])[1]

BRAND = {  # the website design pack (docs/source/website-design-pack), as Layton adopted it for every email on 9 Dec 2026
    "colours": [("Evo green", "#0a3a28", "The header bar, buttons, links and the one green band per email"),
                ("Evo green dark", "#072a1d", "The footer"),
                ("Fern", "#a7e3c3", "Accent on green only: the band's kicker and big figure. Never on white"),
                ("Ink", "#16201b", "Headlines and body text"), ("Text grey", "#56605b", "Secondary text and small print"),
                ("Border", "#e3e8e5", "Hairlines and table rules"), ("Mist", "#f3f5f4", "The page around the email; product tiles"),
                ("White", "#ffffff", "The email body; text on green")],
    "fonts": [("Schibsted Grotesk 700/800", "Arial", "Headlines, figures and prices"), ("Atkinson Hyperlegible 400/700", "Arial", "Everything else")],
    "rules": ["The logo from the live emails: white, on the green header bar (the pack's EG mark is a placeholder).",
              "One green band per email: kicker and big figure in fern, an on-green panel of rows, a white pill button.",
              "One primary button per email. Buttons are pills (Outlook shows square corners, which is fine).",
              "Corners: 20px on panels and tiles, pills on buttons. No shadows, no gradients.",
              "Sentence case everywhere. No all-caps and no tracked capitals.",
              "No course artwork or decoration: photos only where they show the product or the game.",
              "White email body on a mist page. Product shots and cut-outs sit on pure white or a mist tile.",
              "Every image needs alt text describing it. Photos: JPG, 1200 px wide, under 250 KB, no text on photos.",
              "Plan facts as on the plans page: Free = free shipping over £30, 5% off member portal deals; Annual £36 = 10% off the "
              "first order then one order a month, 15% off portal deals, free shipping over £10, four free returns, a monthly giveaway entry.",
              "Address: Unit 3, Parvaneh Park, Embankment Way, Ringwood BH24 1WL.",
              "No discount codes, no false urgency or deadlines (DMCC Act 2024), no invented reviews or figures."],
}


def _now():
    return dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")


def _uploads():
    try:
        return json.loads(STORE.read_text())
    except Exception:
        return []


def catalog():
    """Every image in our Evoflows emails (repo builds + builder versions) and every upload, with where it's used."""
    from . import builder
    used = {}
    man = evoflows.manifest()
    for key in builder.all_keys():
        htmls = [builder.live(key)["html"]]
        for h in htmls:
            for tag in IMG.findall(h):
                src = ATTR(tag, "src")
                if not src.startswith("http"):
                    continue
                e = used.setdefault(src, {"url": src, "name": src.split("/")[-1].split("?")[0], "alts": {}, "used_in": set(),
                                          "width": ATTR(tag, "width")})
                alt = ATTR(tag, "alt")
                if alt:
                    e["alts"][alt] = e["alts"].get(alt, 0) + 1
                e["used_in"].add(key)
    for u in _uploads():
        e = used.setdefault(u["url"], {"url": u["url"], "name": u["name"], "alts": {}, "used_in": set(), "width": u.get("width")})
        e["alts"][u.get("alt", "")] = 99
        e["uploaded"] = {k: u.get(k) for k in ("by", "at", "kind", "bytes", "width", "height", "source", "credit", "credit_url", "licence",
                                               "licence_url", "needs_credit", "ai", "prompt")}
    out = []
    for e in used.values():
        alt = max(e["alts"], key=e["alts"].get) if e["alts"] else ""
        kind = "logo" if "logo" in e["name"] else "icon" if "icon" in e["name"] else "photo"
        out.append({"url": e["url"], "name": e["name"], "alt": alt, "kind": (e.get("uploaded") or {}).get("kind") or kind,
                    "used_in": sorted(e["used_in"]), "uploaded": e.get("uploaded")})
    order = {"logo": 0, "photo": 1, "cutout": 2, "icon": 3}
    return sorted(out, key=lambda x: (order.get(x["kind"], 4), -len(x["used_in"]), x["name"]))


def check(data, filename, alt, kind):
    """Run the brand checks; returns (errors, warnings, info, bytes_to_upload, mime)."""
    from PIL import Image
    errors, warnings = [], []
    if not alt.strip():
        errors.append("Add alt text: a short description of what the image shows.")
    if len(data) > 3_000_000:
        errors.append(f"{len(data) / 1e6:.1f} MB is too big for email: keep it under 1 MB (ideally under 250 KB).")
    elif len(data) > 400_000:
        warnings.append(f"{len(data) / 1e3:.0f} KB is heavy for email; under 250 KB loads faster.")
    try:
        im = Image.open(io.BytesIO(data))
        im.load()
    except Exception:
        return ["Not an image we can read. Use JPG or PNG."], warnings, {}, None, None
    fmt = (im.format or "").upper()
    if fmt not in ("JPEG", "PNG"):
        errors.append(f"{fmt or 'This format'} isn't safe in email (Outlook). Use JPG or PNG.")
    w, h = im.size
    info = {"width": w, "height": h, "format": fmt}
    if kind == "photo" and w < 1200:
        warnings.append(f"{w} px wide: full-width photos look soft below 1200 px (they show at 600 on retina screens).")
    out, mime = data, "image/jpeg" if fmt == "JPEG" else "image/png"
    has_alpha = im.mode in ("RGBA", "LA") or (im.mode == "P" and "transparency" in im.info)
    if kind in ("cutout", "product"):
        rgba = im.convert("RGBA")
        corners = [rgba.getpixel(p) for p in ((0, 0), (w - 1, 0), (0, h - 1), (w - 1, h - 1))]
        transparent = all(c[3] < 20 for c in corners)
        white = all(c[3] > 200 and min(c[:3]) >= 245 for c in corners)
        if transparent or has_alpha:
            bg = Image.new("RGB", rgba.size, (255, 255, 255))
            bg.paste(rgba, mask=rgba.split()[3])
            buf = io.BytesIO()
            bg.save(buf, "PNG", optimize=True)
            out, mime = buf.getvalue(), "image/png"
            warnings.append("Transparent background flattened onto pure white (brand rule).")
        elif not white:
            errors.append("Product shots and cut-outs must sit on pure white: this one's corners aren't white.")
    elif has_alpha and kind == "photo":
        warnings.append("This photo has transparency; it will show on white.")
    return errors, warnings, info, out, mime


def _gql(query, variables):
    r = httpx.post(f"https://{SHOPIFY_STORE}/admin/api/{SHOPIFY_API}/graphql.json", json={"query": query, "variables": variables},
                   headers={"X-Shopify-Access-Token": SHOPIFY_TOKEN}, timeout=60)
    r.raise_for_status()
    d = r.json()
    if d.get("errors"):
        raise RuntimeError(str(d["errors"])[:300])
    return d["data"]


def upload(name, data_b64, alt, kind, who):
    data = base64.b64decode(data_b64.split(",")[-1])
    errors, warnings, info, out, mime = check(data, name, alt, kind)
    result = {"errors": errors, "warnings": warnings, "info": info, "uploaded": False}
    if errors:
        return result
    if not (SHOPIFY_STORE and SHOPIFY_TOKEN):
        result["errors"] = ["Checks passed, but the app can't upload yet: add SHOPIFY_STORE and SHOPIFY_ADMIN_TOKEN (write_files) in Railway Variables."]
        return result
    base = re.sub(r"[^a-z0-9-]+", "-", os.path.splitext(name)[0].lower()).strip("-")[:60] or "image"
    fname = f"eg-email-{base}.{'jpg' if mime == 'image/jpeg' else 'png'}"
    st = _gql("""mutation($input:[StagedUploadInput!]!){stagedUploadsCreate(input:$input){stagedTargets{url resourceUrl parameters{name value}} userErrors{message}}}""",
              {"input": [{"filename": fname, "mimeType": mime, "httpMethod": "POST", "resource": "FILE", "fileSize": str(len(out))}]})
    tgt = st["stagedUploadsCreate"]["stagedTargets"][0]
    httpx.post(tgt["url"], data={p["name"]: p["value"] for p in tgt["parameters"]}, files={"file": (fname, out, mime)}, timeout=120).raise_for_status()
    fc = _gql("""mutation($files:[FileCreateInput!]!){fileCreate(files:$files){files{id} userErrors{message}}}""",
              {"files": [{"originalSource": tgt["resourceUrl"], "contentType": "IMAGE", "alt": alt, "filename": fname}]})
    errs = fc["fileCreate"]["userErrors"]
    if errs:
        result["errors"] = [e["message"] for e in errs]
        return result
    fid, url = fc["fileCreate"]["files"][0]["id"], None
    for _ in range(20):
        n = _gql("""query($id:ID!){node(id:$id){... on MediaImage{fileStatus image{url}}}}""", {"id": fid})["node"]
        if n and n.get("fileStatus") == "READY" and n.get("image"):
            url = n["image"]["url"]
            break
        time.sleep(1.5)
    if not url:
        result["errors"] = ["Uploaded to Shopify, but it's still processing. Refresh the library in a minute."]
        return result
    rec = _uploads()
    rec.append({"url": url, "name": fname, "alt": alt, "kind": kind, "by": who, "at": _now(), "bytes": len(out), **info})
    config.DATA_DIR.mkdir(parents=True, exist_ok=True)
    STORE.write_text(json.dumps(rec, ensure_ascii=False, indent=1))
    evoflows._log({"at": _now(), "by": who, "push": f"upload image {fname}", "status": 200})
    result.update(uploaded=True, url=url, name=fname)
    return result


CDN_RE = re.compile(r"^https://cdn\.shopify\.com/s/files/[\w./%-]+\.(?:jpe?g|png)(?:\?v=\d+)?$", re.I)


def add_url(url, alt, kind, who, extra=None):
    """Add an image that's already in Shopify Files (uploaded in Shopify admin > Content > Files) by its CDN link.
    Until Evoflows' upload route exists this is how new images get in; the same brand checks run on the file."""
    url = url.strip()
    if not CDN_RE.match(url):
        return {"errors": ["Paste the image's Shopify Files link: it starts https://cdn.shopify.com/s/files/ and ends .jpg or .png."],
                "warnings": [], "info": {}, "uploaded": False}
    if url in known_urls():
        return {"errors": ["That image is already in the library."], "warnings": [], "info": {}, "uploaded": False}
    try:
        r = httpx.get(url, timeout=30, follow_redirects=False)
        r.raise_for_status()
        data = r.content
    except Exception as e:
        return {"errors": [f"Couldn't fetch that link ({str(e)[:120]})."], "warnings": [], "info": {}, "uploaded": False}
    errors, warnings, info, out, mime = check(data, url, alt, kind)
    if out is not None and out is not data and not errors:  # the checks had to change it (flattened onto white)
        errors = ["This image has a transparent background. Flatten it onto pure white and upload it to Shopify Files again "
                  "(or use 'Check and upload' once uploads are on)."]
    result = {"errors": errors, "warnings": [w for w in warnings if "flattened" not in w], "info": info, "uploaded": False}
    if errors:
        return result
    name = url.split("?")[0].rsplit("/", 1)[-1]
    rec = _uploads()
    rec.append({"url": url, "name": name, "alt": alt, "kind": kind, "by": who, "at": _now(), "bytes": len(data), "source": "shopify admin", **info,
                **(extra or {})})
    config.DATA_DIR.mkdir(parents=True, exist_ok=True)
    STORE.write_text(json.dumps(rec, ensure_ascii=False, indent=1))
    evoflows._log({"at": _now(), "by": who, "push": f"add image {name} from Shopify Files", "status": 200})
    result.update(uploaded=True, url=url, name=name)
    return result


def known_urls():
    return {x["url"] for x in catalog()}
