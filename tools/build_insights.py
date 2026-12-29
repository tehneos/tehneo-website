"""Tehneo Insights — static generator for /insights/ and /insights/<slug>/.

Articles are Markdown files with front matter in content/insights/<slug>.md.
Usage (from the repo root):

    python3 -I tools/build_insights.py .            # public build: published articles only
    python3 -I tools/build_insights.py . --drafts   # private preview incl. drafts -> _preview/

The public build owns these outputs and rewrites them on every run:
    insights/            (and en/insights/ once English articles exist)
    404.html
    the <!-- insights:start --> … <!-- insights:end --> block in sitemap.xml

No third-party packages: the Markdown subset below is parsed here. Pillow is
used if installed (only to read image sizes); without it images get no size.
"""
import json, math, os, re, shutil, sys
from datetime import date
from html import escape

ROOT = sys.argv[1] if len(sys.argv) > 1 else "."

# Cache-busting: CSS/JS URLs carry a short hash of the file, so a visitor's cached
# stylesheet never pairs with newer HTML.
import hashlib as _hl, os as _os
def _ver(rel):
    with open(_os.path.join(ROOT, rel), "rb") as fh:
        return _hl.sha1(fh.read()).hexdigest()[:8]
CSS_V, JS_V = _ver("css/tehneo.css"), _ver("js/site.js")
PREVIEW = "--drafts" in sys.argv
SITE = "https://www.tehneo.hr"
CONTENT = os.path.join(ROOT, "content", "insights")
OUT = os.path.join(ROOT, "_preview") if PREVIEW else ROOT
BASE = "/_preview" if PREVIEW else ""          # URL prefix of generated insights pages
QUL = "https://qul.hr/"

# Category filter appears on the index only from this many published articles on.
FILTER_MIN = 6

CATEGORIES = {   # front-matter value -> display name (same in HR and EN)
    "hardware": "Hardware",
    "private-cloud": "Private Cloud",
    "diagnostics": "Diagnostics",
    "homelab": "Homelab",
    "research": "Research & Development",
    "guides": "Guides",
}

T = {
 "hr": dict(
    locale="hr_HR", home="/", skip="Preskoči na sadržaj", menu="Izbornik", nav_main="Glavna navigacija",
    nav=[("/#podrucja", "Područja poslovanja"), ("/#brendovi", "QUL"), ("/#nit", "O nama")], contact="Kontakt",
    title="Tehneo Insights",
    subtitle="Tehnološke analize, praktična istraživanja i znanje iz stvarnog svijeta hardvera, softvera i IT infrastrukture.",
    index_title="Tehneo Insights — tehnološke analize i istraživanja",
    featured="Istaknuto", latest="Najnoviji članci", all="Sve", filter="Filtriraj po kategoriji",
    empty="Prvi članci su u pripremi.", read="Pročitajte članak", min_read="min čitanja",
    author="Autor", published="Objavljeno", updated="Ažurirano", toc="Sadržaj", related="Povezani članci",
    gallery="Galerija", crumbs="Putanja", ecosystem="Povezano s radom tvrtke Tehneo",
    callout={"NOTE": "Napomena", "TIP": "Savjet", "WARNING": "Upozorenje", "RESULT": "Rezultat", "TODO": "Za dopuniti"},
    months=["siječnja", "veljače", "ožujka", "travnja", "svibnja", "lipnja", "srpnja", "kolovoza", "rujna", "listopada", "studenoga", "prosinca"],
    nf_title="Stranica nije pronađena", nf_text="Adresa koju ste otvorili ne postoji ili je premještena.",
    nf_home="Naslovnica", draft="Skica · nije objavljeno",
    legal=[("/#nit", "O nama"), ("/insights/", "Insights"), ("/#kontakt", "Kontakt"), ("/pravni-podaci/", "Pravni podaci"),
           ("/privatnost/", "Politika privatnosti"), ("/privatnost/#kolacici", "Kolačići")],
    legal_nav="Pravne poveznice", foot_line="Neovisna tehnološka tvrtka iz Hrvatske.", slogan="Tehnologija sa svrhom.",
 ),
 "en": dict(
    locale="en_GB", home="/en/", skip="Skip to content", menu="Menu", nav_main="Main navigation",
    nav=[("/en/#podrucja", "Business areas"), ("/en/#brendovi", "QUL"), ("/en/#nit", "About us")], contact="Contact",
    title="Tehneo Insights",
    subtitle="Technology analysis, hands-on research and real-world knowledge of hardware, software and IT infrastructure.",
    index_title="Tehneo Insights — technology analysis and research",
    featured="Featured", latest="Latest articles", all="All", filter="Filter by category",
    empty="The first articles are in preparation.", read="Read the article", min_read="min read",
    author="Author", published="Published", updated="Updated", toc="Contents", related="Related articles",
    gallery="Gallery", crumbs="Breadcrumb", ecosystem="Related Tehneo work",
    callout={"NOTE": "Note", "TIP": "Tip", "WARNING": "Warning", "RESULT": "Result", "TODO": "To do"},
    months=["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"],
    nf_title="Page not found", nf_text="The address you opened does not exist or has moved.",
    nf_home="Home", draft="Draft · not published",
    legal=[("/en/#nit", "About us"), ("/en/insights/", "Insights"), ("/en/#kontakt", "Contact"), ("/pravni-podaci/", "Company information (HR)"),
           ("/privatnost/", "Privacy policy (HR)"), ("/privatnost/#kolacici", "Cookies (HR)")],
    legal_nav="Legal links", foot_line="An independent technology company from Croatia.", slogan="Technology with purpose.",
 ),
}

# Quiet contextual links to Tehneo's own work. Set in front matter: ecosystem: [qul, servis]
ECOSYSTEM = {
 "hr": {
    "qul": ("QUL", "Privatna računalna infrastruktura: pohrana, sigurnosne kopije i lokalna umjetna inteligencija. Vlastiti brend tvrtke Tehneo.", QUL),
    "servis": ("Računalstvo i elektronika", "Tehneo se bavi dijagnostikom i popravkom računala i elektronike te obnovom opreme.", "/#podrucja"),
 },
 "en": {
    "qul": ("QUL", "Private computing infrastructure: storage, backups and local AI. Tehneo's own brand.", QUL),
    "servis": ("Computing and electronics", "Tehneo diagnoses and repairs computers and electronics and refurbishes equipment.", "/en/#podrucja"),
 },
}

REQUIRED = ["title", "slug", "description", "category", "publishedAt", "language", "draft"]

HL, NUM, CUR = ' class="is-hl"', ' class="num"', ' aria-current="page"'

def e(s): return escape(str(s), quote=True)

def fail(msg):
    sys.exit(f"build_insights: {msg}")

# ---------------------------------------------------------------- front matter
def parse_value(v):
    v = v.strip()
    if v in ("true", "false"): return v == "true"
    if v.startswith("[") and v.endswith("]"):
        return [parse_value(x) for x in v[1:-1].split(",") if x.strip()]
    if len(v) >= 2 and v[0] == v[-1] and v[0] in "\"'": return v[1:-1]
    return v

def read_article(path):
    text = open(path, encoding="utf-8").read()
    m = re.match(r"---\n(.*?)\n---\n(.*)", text, re.S)
    if not m: fail(f"{path}: missing front matter (--- … ---)")
    meta = {}
    for line in m.group(1).splitlines():
        if not line.strip() or line.lstrip().startswith("#"): continue
        k, sep, v = line.partition(":")
        if not sep: fail(f"{path}: bad front-matter line: {line!r}")
        meta[k.strip()] = parse_value(v)
    for k in REQUIRED:
        if meta.get(k) in (None, ""): fail(f"{path}: '{k}' is required")
    name = os.path.splitext(os.path.basename(path))[0]
    if meta["slug"] != name: fail(f"{path}: slug '{meta['slug']}' must match the file name")
    if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", meta["slug"]): fail(f"{path}: slug may use a-z, 0-9 and hyphens")
    if meta["category"] not in CATEGORIES: fail(f"{path}: category must be one of {', '.join(CATEGORIES)}")
    if meta["language"] not in T: fail(f"{path}: language must be hr or en")
    for k in ("publishedAt", "updatedAt"):
        if meta.get(k):
            try: date.fromisoformat(meta[k])
            except ValueError: fail(f"{path}: {k} must be YYYY-MM-DD")
    if meta.get("coverImage") and not meta.get("coverImageAlt"): fail(f"{path}: coverImageAlt is required with coverImage")
    for k in ("coverImage", "ogImage"):
        if meta.get(k) and not os.path.exists(os.path.join(ROOT, meta[k].lstrip("/"))): fail(f"{path}: {k} not found: {meta[k]}")
    for key in meta.get("ecosystem") or []:
        if key not in ECOSYSTEM["hr"]: fail(f"{path}: ecosystem must be from {', '.join(ECOSYSTEM['hr'])}")
    meta.setdefault("tags", []); meta.setdefault("featured", False)
    meta["body"] = m.group(2)
    if not meta["draft"] and re.search(r"^> \[!TODO\]", meta["body"], re.M):
        fail(f"{path}: has [!TODO] blocks — finish them or keep draft: true")
    return meta

# ---------------------------------------------------------------- images
try:
    from PIL import Image
except Exception:
    Image = None

def img_size(src):
    if not Image or not src.startswith("/"): return None
    try:
        with Image.open(os.path.join(ROOT, src.lstrip("/"))) as im: return im.size
    except Exception:
        return None

def picture(src, alt, eager=False, sizes="100vw", cls=""):
    """<img>, or <picture> with an AVIF source when a same-named .avif sits next to a .webp/.jpg/.png."""
    wh = img_size(src)
    dims = f' width="{wh[0]}" height="{wh[1]}"' if wh else ""
    load = ' fetchpriority="high"' if eager else ' loading="lazy"'
    c = f' class="{cls}"' if cls else ""
    img = f'<img src="{e(src)}" alt="{e(alt)}"{dims}{load} decoding="async"{c}>'
    stem, ext = os.path.splitext(src)
    if ext.lower() != ".avif" and src.startswith("/") and os.path.exists(os.path.join(ROOT, stem.lstrip("/") + ".avif")):
        return f'<picture><source srcset="{e(stem)}.avif" type="image/avif" sizes="{sizes}">{img}</picture>'
    return img

# ---------------------------------------------------------------- markdown
def inline(s):
    s = e(s).replace("&#x27;", "'")
    codes = []
    s = re.sub(r"`([^`]+)`", lambda m: codes.append(m.group(1)) or f"\x00{len(codes)-1}\x00", s)
    def link(m):
        text, url = m.group(1), m.group(2).replace("&amp;", "&")
        ext = url.startswith("http") and "tehneo.hr" not in url
        return f'<a href="{e(url)}"' + (' rel="noopener"' if ext else "") + f">{text}</a>"
    s = re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)", link, s)
    s = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", s)
    s = re.sub(r"(?<![\w*])\*(?!\s)(.+?)(?<!\s)\*(?![\w*])", r"<em>\1</em>", s)
    return re.sub("\x00(\\d+)\x00", lambda m: f"<code>{codes[int(m.group(1))]}</code>", s)

def slugify(s):
    tr = str.maketrans("čćžšđČĆŽŠĐ", "cczsdCCZSD")
    return re.sub(r"[^a-z0-9]+", "-", s.translate(tr).lower()).strip("-")

def num(x):
    return float(x.replace(",", "."))

def fmt(v):
    return (f"{v:.1f}".rstrip("0").rstrip(".")).replace(".", ",")

def chart(lines, lang):
    """```chart — key: value lines, then 'Name | v1 | v2 … [| highlight]' rows."""
    opts, rows = {}, []
    for ln in lines:
        if not ln.strip(): continue
        if "|" in ln:
            parts = [p.strip() for p in ln.split("|")]
            hl = parts[-1] == "highlight"
            if hl: parts = parts[:-1]
            rows.append((parts[0], [num(p) for p in parts[1:]], hl))
        else:
            k, _, v = ln.partition(":"); opts[k.strip()] = v.strip()
    if not rows: fail("chart block without data rows")
    series = [s.strip() for s in opts.get("series", "").split(",") if s.strip()] or [opts.get("unit", "")]
    unit = opts.get("unit", "")
    top = max(max(v) for _, v, _ in rows) or 1
    lower = opts.get("better", "higher") == "lower"
    hint = {"hr": ("Više je bolje", "Manje je bolje"), "en": ("Higher is better", "Lower is better")}[lang][lower]
    head = "".join(f'<li><i class="s{i}"></i>{e(s)}</li>' for i, s in enumerate(series)) if len(series) > 1 else ""
    trs = []
    for name, vals, hl in rows:
        bars = "".join(
            f'<span class="bench__bar s{i}" style="--w:{v / top * 100:.1f}%"><b>{fmt(v)}</b></span>' for i, v in enumerate(vals))
        sr = ", ".join(f"{series[i] if i < len(series) else ''} {fmt(v)} {unit}".strip() for i, v in enumerate(vals))
        trs.append(f'<tr{HL if hl else ""}><th scope="row">{e(name)}</th>'
                   f'<td><span class="sr">{e(sr)}</span><span class="bench__bars" aria-hidden="true">{bars}</span></td></tr>')
    note = f'<p class="bench__note">{inline(opts["note"])}</p>' if opts.get("note") else ""
    return (f'<figure class="bench wide"><figcaption><span class="bench__title">{inline(opts.get("title", ""))}</span>'
            f'<span class="label">{e(unit)} · {hint}</span></figcaption>'
            + (f'<ul class="bench__legend">{head}</ul>' if head else "")
            + f'<table><tbody>{"".join(trs)}</tbody></table>{note}</figure>')

def gallery(lines, lang):
    items = []
    for ln in lines:
        if not ln.strip(): continue
        parts = [p.strip() for p in ln.split("|")] + ["", ""]
        src, alt, cap = parts[0], parts[1], parts[2]
        if not alt: fail(f"gallery image without alt text: {src}")
        items.append(f'<figure>{picture(src, alt, sizes="(min-width: 960px) 33vw, 100vw")}'
                     + (f"<figcaption>{inline(cap)}</figcaption>" if cap else "") + "</figure>")
    return f'<div class="gallery wide" role="group" aria-label="{e(T[lang]["gallery"])}">{"".join(items)}</div>'

def specs(lines):
    rows = []
    for ln in lines:
        if "|" not in ln: continue
        k, v = [p.strip() for p in ln.split("|", 1)]
        rows.append(f"<div><dt>{inline(k)}</dt><dd>{inline(v)}</dd></div>")
    return f'<dl class="specs">{"".join(rows)}</dl>'

def table(lines):
    cells = lambda ln: [c.strip() for c in ln.strip().strip("|").split("|")]
    head, body = cells(lines[0]), [cells(l) for l in lines[2:]]
    aligns = ["right" if c.strip().endswith(":") and not c.strip().startswith(":") else "" for c in cells(lines[1])]
    th = "".join(f'<th scope="col"{NUM if aligns[i] else ""}>{inline(c)}</th>' for i, c in enumerate(head))
    trs = "".join("<tr>" + "".join(
        f'<td{NUM if i < len(aligns) and aligns[i] else ""}>{inline(c)}</td>' for i, c in enumerate(r)) + "</tr>" for r in body)
    wide = " wide" if len(head) > 3 else ""
    return f'<div class="table{wide}" tabindex="0"><table><thead><tr>{th}</tr></thead><tbody>{trs}</tbody></table></div>'

def markdown(src, lang):
    """Markdown subset. Returns (html, [(id, h2 text)], word_count)."""
    lines = src.strip("\n").split("\n")
    out, toc, i, words = [], [], 0, 0
    ids = set()
    def para_end(ln):
        return (not ln.strip() or ln.startswith(("#", ">", "```", "|", "- ", "* ", "!["))
                or re.match(r"\d+\. ", ln) or ln.strip() == "---")
    while i < len(lines):
        ln = lines[i]
        if not ln.strip(): i += 1; continue
        words += len(re.findall(r"\w+", ln))
        if ln.startswith("```"):
            kind = ln[3:].strip()
            j = i + 1
            while j < len(lines) and not lines[j].startswith("```"): j += 1
            block = lines[i + 1:j]; i = j + 1
            if kind == "chart": out.append(chart(block, lang))
            elif kind == "gallery": out.append(gallery(block, lang))
            elif kind == "specs": out.append(specs(block))
            else: out.append(f'<pre class="code"><code>{e(chr(10).join(block))}</code></pre>')
            continue
        m = re.match(r"(#{1,3}) (.+)", ln)
        if m:
            level = len(m.group(1))
            if level == 1: fail("use ## and ### inside an article; the title is the only H1")
            text = m.group(2).strip()
            hid = slugify(text) or f"h{i}"
            while hid in ids: hid += "-2"
            ids.add(hid)
            if level == 2: toc.append((hid, text))
            out.append(f'<h{level} id="{hid}">{inline(text)}</h{level}>'); i += 1; continue
        if ln.strip() == "---": out.append("<hr>"); i += 1; continue
        if ln.startswith(">"):
            block = []
            while i < len(lines) and lines[i].startswith(">"):
                block.append(lines[i][1:].lstrip()); i += 1
            cm = re.match(r"\[!(NOTE|TIP|WARNING|RESULT|TODO)\]\s*(.*)", block[0])
            if cm:
                kind = cm.group(1)
                title = cm.group(2) or T[lang]["callout"][kind]
                inner, _, w = markdown("\n".join(block[1:]), lang)
                words += w
                out.append(f'<aside class="callout callout--{kind.lower()}"><p class="callout__title">{inline(title)}</p>{inner}</aside>')
            else:
                inner, _, w = markdown("\n".join(block), lang)
                words += w
                out.append(f"<blockquote>{inner}</blockquote>")
            continue
        if ln.startswith("|"):
            block = []
            while i < len(lines) and lines[i].startswith("|"): block.append(lines[i]); i += 1
            out.append(table(block)); continue
        m = re.match(r'!\[([^\]]*)\]\(([^)\s]+)(?:\s+"([^"]*)")?\)(\{\.(wide|full)\})?\s*$', ln)
        if m:
            alt, url, cap, size = m.group(1), m.group(2), m.group(3), m.group(5)
            if not alt: fail(f"image without alt text: {url}")
            cls = f' class="{size}"' if size else ""
            out.append(f"<figure{cls}>{picture(url, alt)}" + (f"<figcaption>{inline(cap)}</figcaption>" if cap else "") + "</figure>")
            i += 1; continue
        if re.match(r"([-*]|\d+\.) ", ln):
            ordered = bool(re.match(r"\d+\.", ln))
            items = []
            while i < len(lines) and re.match(r"([-*]|\d+\.) ", lines[i]):
                items.append(re.sub(r"^([-*]|\d+\.) ", "", lines[i])); i += 1
                while i < len(lines) and lines[i].startswith("  ") and lines[i].strip():
                    items[-1] += " " + lines[i].strip(); i += 1
            tag = "ol" if ordered else "ul"
            out.append(f"<{tag}>" + "".join(f"<li>{inline(x)}</li>" for x in items) + f"</{tag}>"); continue
        block = [ln]; i += 1
        while i < len(lines) and not para_end(lines[i]): block.append(lines[i]); words += len(re.findall(r"\w+", lines[i])); i += 1
        out.append(f"<p>{inline(' '.join(x.strip() for x in block))}</p>")
    return "\n".join(out), toc, words

# ---------------------------------------------------------------- layout
def human_date(iso, lang):
    d = date.fromisoformat(iso)
    return f"{d.day}. {T[lang]['months'][d.month - 1]} {d.year}." if lang == "hr" else f"{d.day} {T[lang]['months'][d.month - 1]} {d.year}"

def ipath(lang, slug=""):
    pre = "" if lang == "hr" else "/en"
    return f"{BASE}{pre}/insights/" + (f"{slug}/" if slug else "")

def canon(lang, slug=""):
    pre = "" if lang == "hr" else "/en"
    return f"{SITE}{pre}/insights/" + (f"{slug}/" if slug else "")

def head(lang, title, desc, url, og_image, og_type, ld, extra="", noindex=False):
    t = T[lang]
    img = og_image or "/assets/og-image.png"
    wh = img_size(img) if og_image else (1200, 630)
    ogwh = f'\n<meta property="og:image:width" content="{wh[0]}">\n<meta property="og:image:height" content="{wh[1]}">' if wh else ""
    robots = '\n<meta name="robots" content="noindex, nofollow">' if noindex or PREVIEW else ""
    can = f'\n<link rel="canonical" href="{url}">' if url else ""
    return f"""<!doctype html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">{robots}{can}{extra}

<link rel="icon" href="/favicon.ico" sizes="any">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<link rel="manifest" href="/site.webmanifest">
<meta name="theme-color" content="#1C2023">

<meta property="og:type" content="{og_type}">
<meta property="og:locale" content="{t['locale']}">
<meta property="og:site_name" content="TEHNEO">{f'{chr(10)}<meta property="og:url" content="{url}">' if url else ''}
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:image" content="{SITE}{e(img)}">{ogwh}
<meta name="twitter:card" content="summary_large_image">

<link rel="preload" href="/assets/fonts/manrope.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/css/tehneo.css?v={CSS_V}">
<script src="/js/site.js?v={JS_V}" defer></script>
<script>window.va = window.va || function () {{ (window.vaq = window.vaq || []).push(arguments); }};</script>
<script defer src="/_vercel/insights/script.js"></script>
{''.join(f'{chr(10)}<script type="application/ld+json">{chr(10)}{json.dumps(x, ensure_ascii=False, indent=2)}{chr(10)}</script>' for x in ld)}
</head>
<body>

<a class="skip" href="#sadrzaj">{e(t['skip'])}</a>
"""

def header(lang, current_insights=True):
    t = T[lang]
    hr = lang == "hr"
    nav = "\n".join(f'      <a href="{h}">{e(x)}</a>' for h, x in t["nav"])
    cur = ' aria-current="page"' if current_insights else ""
    # HR-only Insights: the EN switch leads to the English home page.
    lang_sw = (f'<span class="lang label"><a href="/" lang="hr" hreflang="hr"{CUR if hr else ""}>HR</a> / '
               f'<a href="/en/" lang="en" hreflang="en"{"" if hr else CUR}>EN</a></span>')
    return f"""<header class="top" id="top">
  <div class="wrap top__in">
    <a class="top__brand" href="{t['home']}" aria-label="TEHNEO">
      <img src="/assets/logo/tehneo-horizontal-notagline-color-on-dark.svg" alt="TEHNEO" width="177" height="50">
    </a>
    <button class="top__toggle" aria-expanded="false" aria-controls="nav" aria-label="{e(t['menu'])}"><i></i><i></i></button>
    <nav class="top__nav" id="nav" aria-label="{e(t['nav_main'])}">
{nav}
      <a href="{ipath(lang)}"{cur}>Insights</a>
      <a href="{t['home']}#kontakt" class="top__cta">{e(t['contact'])}</a>
      {lang_sw}
    </nav>
  </div>
</header>
"""

def footer(lang):
    t = T[lang]
    links = "".join(f'<a href="{BASE + h if h.endswith("/insights/") else h}">{e(x)}</a>' for h, x in t["legal"])
    return f"""<footer class="legal legal--bar dark">
  <div class="wrap legal__bar">
    <span class="label">© <span data-year>{date.today().year}</span> Tehneo d.o.o.</span>
    <nav class="legal__links" aria-label="{e(t['legal_nav'])}">{links}</nav>
    <span class="lang label"><a href="/" lang="hr" hreflang="hr">HR</a> / <a href="/en/" lang="en" hreflang="en">EN</a></span>
  </div>
</footer>

</body>
</html>
"""

def crumbs_ld(items):
    return {"@context": "https://schema.org", "@type": "BreadcrumbList",
            "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": n, "item": u} for i, (n, u) in enumerate(items)]}

PUBLISHER = {"@type": "Organization", "name": "Tehneo d.o.o.", "url": SITE + "/",
             "logo": {"@type": "ImageObject", "url": SITE + "/android-chrome-512.png", "width": 512, "height": 512}}

def reading_time(words):
    return max(1, math.ceil(words / 200))

# ---------------------------------------------------------------- cards
def meta_line(a, lang):
    parts = [human_date(a["publishedAt"], lang), f'{a["minutes"]} {T[lang]["min_read"]}']
    return " · ".join(parts)

def thumb(a, eager=False, sizes="100vw"):
    if a.get("coverImage"):
        return picture(a["coverImage"], a["coverImageAlt"], eager=eager, sizes=sizes)
    # No photo yet: a typographic panel with the board-trace motif, never an empty box.
    return f'<span class="card__panel" aria-hidden="true"><span class="label">{e(CATEGORIES[a["category"]])}</span></span>'

def card(a, lang, featured=False):
    t = T[lang]
    draft = f'<span class="card__draft label">{e(t["draft"])}</span>' if a["draft"] else ""
    if featured:
        return f"""      <article class="feature" data-category="{a['category']}">
        <a class="feature__media" href="{ipath(lang, a['slug'])}" tabindex="-1" aria-hidden="true">{thumb(a, eager=True, sizes="(min-width: 960px) 58vw, 100vw")}</a>
        <div class="feature__body">
          <p class="label"><span class="node"></span>{e(t['featured'])} · {e(CATEGORIES[a['category']])}</p>{draft}
          <h2><a href="{ipath(lang, a['slug'])}">{e(a['title'])}</a></h2>
          <p class="feature__desc">{e(a['description'])}</p>
          <p class="label feature__meta">{e(meta_line(a, lang))}</p>
          <a class="feature__more" href="{ipath(lang, a['slug'])}">{e(t['read'])} <span aria-hidden="true">→</span></a>
        </div>
      </article>"""
    return f"""        <article class="card" data-category="{a['category']}">
          <a class="card__media" href="{ipath(lang, a['slug'])}" tabindex="-1" aria-hidden="true">{thumb(a, sizes="(min-width: 960px) 33vw, 100vw")}</a>
          <p class="label">{e(CATEGORIES[a['category']])}</p>{draft}
          <h3><a href="{ipath(lang, a['slug'])}">{e(a['title'])}</a></h3>
          <p class="card__desc">{e(a['description'])}</p>
          <p class="label card__meta">{e(meta_line(a, lang))}</p>
        </article>"""

# ---------------------------------------------------------------- pages
def index_page(lang, arts):
    t = T[lang]
    arts = sorted(arts, key=lambda a: a["publishedAt"], reverse=True)
    feat = next((a for a in arts if a["featured"]), arts[0] if arts else None)
    rest = [a for a in arts if a is not feat]
    used = sorted({a["category"] for a in arts}, key=list(CATEGORIES).index)
    show_filter = len(arts) >= FILTER_MIN and len(used) >= 2
    url = canon(lang)
    ld = [crumbs_ld([("TEHNEO", SITE + T[lang]["home"]), ("Insights", url)])]
    if arts:
        ld.insert(0, {"@context": "https://schema.org", "@type": "CollectionPage", "name": t["title"], "description": t["subtitle"],
                      "url": url, "inLanguage": lang, "publisher": PUBLISHER,
                      "mainEntity": {"@type": "ItemList", "itemListElement": [
                          {"@type": "ListItem", "position": i + 1, "url": canon(lang, a["slug"]), "name": a["title"]} for i, a in enumerate(arts)]}})
    html = head(lang, t["index_title"], t["subtitle"], url, None, "website", ld, noindex=not arts)
    html += header(lang)
    filt = ""
    if show_filter:
        btns = "".join(f'<button type="button" data-filter="{c}" aria-pressed="false">{e(CATEGORIES[c])}</button>' for c in used)
        filt = (f'\n      <div class="filter" role="group" aria-label="{e(t["filter"])}" hidden>'
                f'<button type="button" data-filter="" aria-pressed="true">{e(t["all"])}</button>{btns}</div>')
    body = ""
    if feat:
        body += f'\n  <section class="ins-feature paper" aria-label="{e(t["featured"])}">\n    <div class="wrap">\n{card(feat, lang, True)}\n    </div>\n  </section>'
    if rest:
        cards = "\n".join(card(a, lang) for a in rest)
        body += f"""
  <section class="ins-latest paper" aria-labelledby="latest-h">
    <div class="wrap">
      <header class="ins-latest__head"><h2 id="latest-h">{e(t['latest'])}</h2>{filt}</header>
      <div class="cards">
{cards}
      </div>
    </div>
  </section>"""
    if not arts:
        body += f'\n  <section class="ins-empty paper"><div class="wrap"><p class="label"><span class="node"></span>{e(t["empty"])}</p></div></section>'
    html += f"""
<main id="sadrzaj">
  <section class="ins-hero dark">
    <div class="wrap">
      <nav class="crumbs label" aria-label="{e(t['crumbs'])}"><a href="{t['home']}">TEHNEO</a> <span aria-hidden="true">/</span> <span aria-current="page">Insights</span></nav>
      <h1>{e(t['title'])}</h1>
      <p class="ins-hero__lead">{e(t['subtitle'])}</p>
    </div>
  </section>{body}
</main>

"""
    return html + footer(lang)

def related_for(a, pool):
    scored = []
    for b in pool:
        if b is a or b["language"] != a["language"]: continue
        s = (2 if b["category"] == a["category"] else 0) + len(set(b["tags"]) & set(a["tags"]))
        if s: scored.append((s, b["publishedAt"], b))
    return [b for _, _, b in sorted(scored, key=lambda x: (x[0], x[1]), reverse=True)[:3]]

def article_page(a, pool, translations):
    lang = a["language"]; t = T[lang]
    body, toc, _ = a["html"], a["toc"], None
    url = canon(lang, a["slug"])
    alt_links = ""
    if translations:
        alt_links = "".join(f'\n<link rel="alternate" hreflang="{x["language"]}" href="{canon(x["language"], x["slug"])}">' for x in translations)
    og_img = a.get("ogImage") or a.get("coverImage")
    author = ({"@type": "Person", "name": a["author"]} if a.get("author") else PUBLISHER)
    art_ld = {"@context": "https://schema.org", "@type": "TechArticle", "headline": a["title"], "description": a["description"],
              "url": url, "mainEntityOfPage": url, "inLanguage": lang, "datePublished": a["publishedAt"],
              "dateModified": a.get("updatedAt") or a["publishedAt"], "author": author, "publisher": PUBLISHER,
              "articleSection": CATEGORIES[a["category"]], "wordCount": a["words"]}
    if a["tags"]: art_ld["keywords"] = ", ".join(a["tags"])
    if og_img: art_ld["image"] = SITE + og_img
    ld = [art_ld, crumbs_ld([("TEHNEO", SITE + t["home"]), ("Insights", canon(lang)), (a["title"], url)])]
    extra = (f'\n<meta property="article:published_time" content="{a["publishedAt"]}">'
             + (f'\n<meta property="article:modified_time" content="{a["updatedAt"]}">' if a.get("updatedAt") else "")
             + f'\n<meta property="article:section" content="{e(CATEGORIES[a["category"]])}">'
             + "".join(f'\n<meta property="article:tag" content="{e(x)}">' for x in a["tags"]) + alt_links)
    html = head(lang, f'{a["title"]} — Tehneo Insights', a["description"], url, og_img, "article", ld, extra, noindex=a["draft"])
    html += header(lang)

    meta = []
    if a.get("author"): meta.append(f'<span>{e(t["author"])}: {e(a["author"])}</span>')
    meta.append(f'<span>{e(t["published"])} <time datetime="{a["publishedAt"]}">{human_date(a["publishedAt"], lang)}</time></span>')
    if a.get("updatedAt") and a["updatedAt"] != a["publishedAt"]:
        meta.append(f'<span>{e(t["updated"])} <time datetime="{a["updatedAt"]}">{human_date(a["updatedAt"], lang)}</time></span>')
    meta.append(f'<span>{a["minutes"]} {e(t["min_read"])}</span>')
    draft = f'<p class="art__draft label">{e(t["draft"])}</p>' if a["draft"] else ""
    sub = f'\n      <p class="art__sub">{e(a["subtitle"])}</p>' if a.get("subtitle") else f'\n      <p class="art__sub">{e(a["description"])}</p>'
    cover = ""
    if a.get("coverImage"):
        cap = f'<figcaption>{inline(a["coverCaption"])}</figcaption>' if a.get("coverCaption") else ""
        cover = f'\n    <figure class="art__cover wide">{picture(a["coverImage"], a["coverImageAlt"], eager=True)}{cap}</figure>'
    toc_html = ""
    if len(toc) >= 3:
        lis = "".join(f'<li><a href="#{h}">{inline(x)}</a></li>' for h, x in toc)
        toc_html = f'\n    <nav class="toc" aria-labelledby="toc-h"><details open><summary id="toc-h" class="label">{e(t["toc"])}</summary><ol>{lis}</ol></details></nav>'
    eco = ""
    if a.get("ecosystem"):
        items = "".join(f'<li><a href="{e(ECOSYSTEM[lang][k][2])}"' + (' rel="noopener"' if ECOSYSTEM[lang][k][2].startswith("http") else "")
                        + f'><strong>{e(ECOSYSTEM[lang][k][0])}</strong><span>{e(ECOSYSTEM[lang][k][1])}</span></a></li>' for k in a["ecosystem"])
        eco = f'\n    <aside class="eco" aria-labelledby="eco-h"><p class="label" id="eco-h">{e(t["ecosystem"])}</p><ul>{items}</ul></aside>'
    rel = related_for(a, pool)
    rel_html = ""
    if rel:
        rel_html = f"""
  <section class="ins-latest ins-related paper" aria-labelledby="rel-h">
    <div class="wrap">
      <header class="ins-latest__head"><h2 id="rel-h">{e(t['related'])}</h2></header>
      <div class="cards">
{chr(10).join(card(b, lang) for b in rel)}
      </div>
    </div>
  </section>"""
    html += f"""
<main id="sadrzaj">
  <article class="art paper">
    <header class="art__head prose">
      <nav class="crumbs label" aria-label="{e(t['crumbs'])}"><a href="{t['home']}">TEHNEO</a> <span aria-hidden="true">/</span> <a href="{ipath(lang)}">Insights</a> <span aria-hidden="true">/</span> <span>{e(CATEGORIES[a['category']])}</span></nav>{draft}
      <p class="label art__cat"><span class="node"></span>{e(CATEGORIES[a['category']])}</p>
      <h1>{e(a['title'])}</h1>{sub}
      <p class="label art__meta">{' <span aria-hidden="true">·</span> '.join(meta)}</p>
    </header>
    <div class="prose art__body">{cover}{toc_html}
{body}{eco}
    </div>
  </article>{rel_html}
</main>

"""
    return html + footer(lang)

def not_found():
    lang = "hr"; t = T[lang]
    html = head(lang, f'{t["nf_title"]} — TEHNEO', t["nf_text"], None, None, "website", [], noindex=True)
    html += header(lang, current_insights=False)
    html += f"""
<main id="sadrzaj" class="doc paper nf">
  <div class="wrap doc__wrap">
    <p class="label">404</p>
    <h1>{e(t['nf_title'])}</h1>
    <p class="doc__lead">{e(t['nf_text'])} <span lang="en">{e(T['en']['nf_text'])}</span></p>
    <p class="nf__links"><a class="btn btn--lime" href="/">{e(t['nf_home'])} <span aria-hidden="true">→</span></a> <a class="btn btn--ink" href="/insights/">Tehneo Insights <span aria-hidden="true">→</span></a></p>
  </div>
</main>

"""
    return html + footer(lang)

# ---------------------------------------------------------------- sitemap
def update_sitemap(published, langs_with_index):
    path = os.path.join(ROOT, "sitemap.xml")
    xml = open(path, encoding="utf-8").read()
    start, end = "  <!-- insights:start -->", "  <!-- insights:end -->"
    if start not in xml:
        xml = xml.replace("</urlset>", f"{start}\n{end}\n</urlset>")
    urls = []
    for lang in langs_with_index:
        latest = max((a.get("updatedAt") or a["publishedAt"]) for a in published if a["language"] == lang)
        urls.append(f"  <url><loc>{canon(lang)}</loc><lastmod>{latest}</lastmod></url>")
    for a in sorted(published, key=lambda a: a["publishedAt"], reverse=True):
        urls.append(f'  <url><loc>{canon(a["language"], a["slug"])}</loc><lastmod>{a.get("updatedAt") or a["publishedAt"]}</lastmod></url>')
    block = start + "\n" + ("\n".join(urls) + "\n" if urls else "") + end
    xml = re.sub(re.escape(start) + r".*?" + re.escape(end), lambda _: block, xml, flags=re.S)
    open(path, "w", encoding="utf-8").write(xml)

# ---------------------------------------------------------------- main
def write(path, html):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, "w", encoding="utf-8").write(html)

def main():
    files = sorted(f for f in os.listdir(CONTENT) if f.endswith(".md")) if os.path.isdir(CONTENT) else []
    arts = [read_article(os.path.join(CONTENT, f)) for f in files]
    for a in arts:
        a["html"], a["toc"], a["words"] = markdown(a["body"], a["language"])
        a["minutes"] = reading_time(a["words"])
    pool = arts if PREVIEW else [a for a in arts if not a["draft"]]

    # Fresh output: nothing stale (e.g. an article switched back to draft) can survive.
    for d in ("insights", "en/insights"):
        shutil.rmtree(os.path.join(OUT, d), ignore_errors=True)

    langs_with_index = [l for l in T if any(a["language"] == l for a in pool)]
    for lang in ["hr"] + [l for l in langs_with_index if l != "hr"]:   # HR index always exists
        write(os.path.join(OUT, ipath(lang).replace(BASE, "", 1).lstrip("/"), "index.html"),
              index_page(lang, [a for a in pool if a["language"] == lang]))
    for a in pool:
        key = a.get("translationKey")
        trans = [b for b in pool if key and b.get("translationKey") == key] if key else []
        write(os.path.join(OUT, ipath(a["language"], a["slug"]).replace(BASE, "", 1).lstrip("/"), "index.html"),
              article_page(a, pool, trans if len(trans) > 1 else []))
    if not PREVIEW:
        write(os.path.join(ROOT, "404.html"), not_found())
        update_sitemap(pool, [l for l in langs_with_index])
    drafts = len([a for a in arts if a["draft"]])
    print(f"ok: {len([a for a in arts if not a['draft']])} published, {drafts} draft(s)"
          + (f" — preview in {OUT}" if PREVIEW else ""))

main()
