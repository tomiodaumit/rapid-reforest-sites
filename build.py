#!/usr/bin/env python3
"""Builds the Rapid Reforest static sites (EN + PT) from content dicts.
Usage: python3 build.py en|pt"""
import sys, pathlib, json

LANG = sys.argv[1] if len(sys.argv) > 1 else "en"
ROOT = pathlib.Path(__file__).parent
C = json.loads((ROOT / f"content_{LANG}.json").read_text(encoding="utf-8"))
OUT = ROOT / LANG
OUT.mkdir(exist_ok=True)
GTM = C["gtm"]
OTHER = "pt" if LANG == "en" else "en"
C_ALT = json.loads((ROOT / f"content_{OTHER}.json").read_text(encoding="utf-8"))
BLOG_FILE = ROOT / f"blog_{LANG}.json"
BLOG = json.loads(BLOG_FILE.read_text(encoding="utf-8")) if BLOG_FILE.exists() else None
if BLOG:
    _bi = BLOG["index"]["slug"] + ".html"
    _pos = next((i for i, (h, _) in enumerate(C["nav"]) if h.startswith(C.get("slugs", {}).get("contact", "contact"))), len(C["nav"]))
    C["nav"].insert(_pos, [_bi, BLOG["nav_label"]])
NOINDEX = {"thanks", "gift-thanks", "calculator-thanks", "teacher-thanks", "404"}
LOCALE = {"en": "en_US", "pt-BR": "pt_BR"}

def url_for(content, key):
    if key == "index":
        return content["domain"] + "/"
    return content["domain"] + "/" + content.get("slugs", {}).get(key, key)

def img_src(name, absolute=False):
    """Local image name -> img/name (or absolute URL); full http(s) URLs pass through."""
    if str(name).startswith(("http://", "https://")):
        return name
    return (C["domain"] + "/img/" if absolute else "img/") + name

def first_image(body):
    import re
    m = re.search(r'<img[^>]*src="img/([^"]+\.jpg)"', body)
    return m.group(1) if m else "stock-forest-sunset.jpg"

ORG_LD = {
    "@context": "https://schema.org",
    "@type": "NGO",
    "name": "Rapid Reforest",
    "legalName": "Rapid Reforest Campaign Inc.",
    "url": C["domain"] + "/",
    "logo": C["domain"] + "/img/logo.png",
    "email": "contact@rapidreforest.com",
    "description": None,
    "taxID": "88-2019053",
    "nonprofitStatus": "Nonprofit501c3",
    "areaServed": "BR",
    "sameAs": [
        "https://www.instagram.com/rapidreforest/",
        "https://www.linkedin.com/company/rapid-reforest",
        "https://www.facebook.com/rapidreforest",
        C_ALT["domain"] + "/",
    ],
}

def head(title, desc, slug, key, image, canon_url=None, extra_ld="", alt_url=None):
    canon = canon_url or url_for(C, key)
    alt = alt_url or url_for(C_ALT, key)
    en_url = canon if LANG == "en" else alt
    robots = '<meta name="robots" content="noindex">\n' if key in NOINDEX else ""
    ld = ""
    if key == "index":
        org = dict(ORG_LD, description=desc)
        ld = '<script type="application/ld+json">' + json.dumps(org, ensure_ascii=False) + "</script>\n"
    return f"""<!doctype html>
<html lang="{C['html_lang']}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="{canon}">
{"" if (canon_url and not alt_url) else f"""<link rel="alternate" hreflang="{C['html_lang']}" href="{canon}">
<link rel="alternate" hreflang="{C['alt_lang']}" href="{alt}">
<link rel="alternate" hreflang="x-default" href="{en_url}">
"""}{robots}<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:image" content="{img_src(image, True)}">
<meta property="og:url" content="{canon}">
<meta property="og:site_name" content="Rapid Reforest">
<meta property="og:locale" content="{LOCALE[C['html_lang']]}">
<meta property="og:locale:alternate" content="{LOCALE[C['alt_lang']]}">
<meta property="og:type" content="{'article' if extra_ld else 'website'}">
<meta name="twitter:card" content="summary_large_image">
{ld}{extra_ld}<link rel="icon" href="img/favicon.png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Figtree:wght@400;500;600&family=Young+Serif&display=swap" rel="stylesheet">
<link rel="stylesheet" href="assets/style.css">
<!-- Google Tag Manager -->
<script>(function(w,d,s,l,i){{w[l]=w[l]||[];w[l].push({{'gtm.start':new Date().getTime(),event:'gtm.js'}});var f=d.getElementsByTagName(s)[0],j=d.createElement(s),dl=l!='dataLayer'?'&l='+l:'';j.async=true;j.src='https://www.googletagmanager.com/gtm.js?id='+i+dl;f.parentNode.insertBefore(j,f);}})(window,document,'script','dataLayer','{GTM}');</script>
</head>
<body>
<noscript><iframe src="https://www.googletagmanager.com/ns.html?id={GTM}" height="0" width="0" style="display:none;visibility:hidden"></iframe></noscript>
<a class="skip" href="#main">{C['skip']}</a>
"""

def header(slug, key, alt_href=None):
    def link(href, label):
        cur = ' aria-current="page"' if href.replace(".html", "") == slug else ""
        return f'<a href="{href}"{cur}>{label}</a>'
    projects, rest = C["nav"][:2], C["nav"][2:]
    in_proj = any(h.replace(".html", "") == slug for h, _ in projects)
    drop = "".join(link(h, l) for h, l in projects)
    others = "".join(link(h, l) for h, l in rest)
    return f"""<header class="site-head">
  <div class="wrap">
    <a class="logo" href="index.html"><img src="img/logo.png" alt="Rapid Reforest" width="164" height="38"></a>
    <button class="menu-btn" aria-expanded="false" aria-controls="nav">{C['menu']}</button>
    <nav class="nav" id="nav" aria-label="{C['nav_label']}">
      <div class="drop{' active' if in_proj else ''}">
        <button class="drop-btn" aria-expanded="false" aria-controls="drop-menu">{C['projects_label']}<span class="caret" aria-hidden="true"></span></button>
        <div class="drop-menu" id="drop-menu">{drop}</div>
      </div>
      {others}
      <a class="lang" href="{alt_href or url_for(C_ALT, key)}" hreflang="{C['alt_lang']}" lang="{C['alt_lang']}">{C['alt_label']}</a>
    </nav>
  </div>
</header>
<main id="main">
"""

def footer():
    f = C["footer"]
    nav = "".join(f'<li><a href="{h}">{l}</a></li>' for h, l in C["nav"] + C.get("nav_extra", []))
    return f"""</main>
<footer class="site-foot">
  <div class="wrap">
    <div class="cols">
      <div>
        <img class="logo-foot" src="img/logo-white.png" alt="" width="147" height="34">
        <p>{f['about']}</p>
      </div>
      <div><h4>{f['pages']}</h4><ul>{nav}</ul></div>
      <div><h4>{f['follow']}</h4><ul>
        <li><a href="mailto:contact@rapidreforest.com">contact@rapidreforest.com</a></li>
        <li><a href="https://www.instagram.com/rapidreforest/">Instagram</a></li>
        <li><a href="https://www.linkedin.com/company/rapid-reforest">LinkedIn</a></li>
        <li><a href="https://www.facebook.com/rapidreforest">Facebook</a></li>
      </ul></div>
    </div>
    <div class="legal">{f['legal']}</div>
  </div>
</footer>
<script>
const b=document.querySelector('.menu-btn'),n=document.getElementById('nav');
b.addEventListener('click',()=>{{const o=n.classList.toggle('open');b.setAttribute('aria-expanded',o)}});
const d=document.querySelector('.drop'),db=d.querySelector('.drop-btn');
const setD=o=>{{d.classList.toggle('open',o);db.setAttribute('aria-expanded',o)}};
db.addEventListener('click',e=>{{e.stopPropagation();setD(!d.classList.contains('open'))}});
document.addEventListener('click',e=>{{if(!d.contains(e.target))setD(false)}});
document.addEventListener('keydown',e=>{{if(e.key==='Escape'){{setD(false);db.focus()}}}});
</script>
</body>
</html>
"""

SLUGS = C.get("slugs", {})
_DIMS = {}
def add_dims(body):
    """Give content images width/height so the layout doesn't jump while loading."""
    import re
    from PIL import Image
    def fix(m):
        tag, src = m.group(0), m.group(1)
        if "width=" in tag:
            return tag
        if src not in _DIMS:
            _DIMS[src] = Image.open(ROOT / "img" / src).size
        w, h = _DIMS[src]
        return tag[:-1] + f' width="{w}" height="{h}">'
    return re.sub(r'<img[^>]*src="img/([^"]+)"[^>]*>', fix, body)
def page(slug, title, desc, body):
    out = SLUGS.get(slug, slug)
    html = head(title, desc, out, slug, first_image(body)) + header(out, slug) + add_dims(body) + footer()
    for en, pt in SLUGS.items():
        html = html.replace(f'"{en}.html', f'"{pt}.html')
    # Relative links work both when double-clicked locally and on Netlify.
    # Only the 404 page (served at any nested URL) needs root-absolute paths.
    if slug == "404":
        import re
        html = html.replace('src="img/', 'src="/img/').replace('href="img/', 'href="/img/').replace('href="assets/', 'href="/assets/')
        html = html.replace('"index.html', '"/')
        html = re.sub(r'(href|action)="([a-z0-9-]+)\.html', r'\1="/\2', html)
    (OUT / f"{out}.html").write_text(html, encoding="utf-8")

for slug, p in C["pages"].items():
    body = (ROOT / "templates" / f"{slug}.html").read_text(encoding="utf-8")
    for k, v in p.get("t", {}).items():
        body = body.replace("{{" + k + "}}", v)
    leftover = [s for s in body.split("{{")[1:]]
    if leftover:
        raise SystemExit(f"{slug}: missing keys {[s.split('}}')[0] for s in leftover]}")
    page(slug, p["title"], p["desc"], body)
import shutil
shutil.copytree(ROOT/"img", OUT/"img", dirs_exist_ok=True)
shutil.copytree(ROOT/"assets", OUT/"assets", dirs_exist_ok=True)
if (ROOT/"files"/LANG).exists():
    shutil.copytree(ROOT/"files"/LANG, OUT/"files", dirs_exist_ok=True)
# robots.txt + sitemap with language alternates
(OUT / "robots.txt").write_text(f"User-agent: *\nAllow: /\n\nSitemap: {C['domain']}/sitemap.xml\n", encoding="utf-8")
import datetime
today = datetime.date.today().isoformat()
urls = []
for key in C["pages"]:
    if key in NOINDEX:
        continue
    me, other = url_for(C, key), url_for(C_ALT, key)
    en_url = me if LANG == "en" else other
    urls.append(f"""  <url>
    <loc>{me}</loc>
    <lastmod>{today}</lastmod>
    <xhtml:link rel="alternate" hreflang="{C['html_lang']}" href="{me}"/>
    <xhtml:link rel="alternate" hreflang="{C['alt_lang']}" href="{other}"/>
    <xhtml:link rel="alternate" hreflang="x-default" href="{en_url}"/>
  </url>""")

# ---------- Blog (single-language pages, no hreflang alternates) ----------
import html as _html, re as _re
blog_urls = []
def _blog_page(slug, title, desc, body, image, ld="", alt_slug=None):
    canon = C["domain"] + "/" + slug
    alt_url = (C_ALT["domain"] + "/" + alt_slug) if alt_slug else None
    html = head(title, desc, slug, "blog", image, canon_url=canon, extra_ld=ld, alt_url=alt_url) + header(slug, "blog", alt_url) + add_dims(body) + footer()
    for en, pt in SLUGS.items():
        html = html.replace(f'"{en}.html', f'"{pt}.html')
    (OUT / f"{slug}.html").write_text(html, encoding="utf-8")
    blog_urls.append((canon, alt_url))
def _reading_min(text):
    words = len(_re.sub(r"<[^>]+>", " ", text).split())
    return max(1, round(words / 200))
if BLOG:
    L, IX = BLOG["labels"], BLOG["index"]
    posts = BLOG["posts"]
    for p in posts:
        p["body"] = (ROOT / "blog" / LANG / f"{p['slug']}.html").read_text(encoding="utf-8")
        p["min"] = _reading_min(p["body"])
    for p in posts:
        faqs = _re.findall(r"<details><summary>(.*?)</summary><p>(.*?)</p></details>", p["body"], _re.S)
        strip = lambda t: _re.sub(r"<[^>]+>", "", t).strip()
        art = {"@context": "https://schema.org", "@type": "Article", "headline": p["h1"], "description": p["desc"],
               "image": img_src(p["hero"], True), "datePublished": p["date"], "dateModified": p["date"],
               "inLanguage": C["html_lang"], "mainEntityOfPage": C["domain"] + "/" + p["slug"],
               "author": {"@type": "Organization", "name": "Rapid Reforest", "url": C["domain"] + "/"},
               "publisher": {"@type": "Organization", "name": "Rapid Reforest", "logo": {"@type": "ImageObject", "url": C["domain"] + "/img/logo.png"}}}
        bc = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Rapid Reforest", "item": C["domain"] + "/"},
            {"@type": "ListItem", "position": 2, "name": BLOG["nav_label"], "item": C["domain"] + "/" + IX["slug"]},
            {"@type": "ListItem", "position": 3, "name": p["h1"], "item": C["domain"] + "/" + p["slug"]}]}
        ld = '<script type="application/ld+json">' + json.dumps(art, ensure_ascii=False) + "</script>\n"
        ld += '<script type="application/ld+json">' + json.dumps(bc, ensure_ascii=False) + "</script>\n"
        if faqs:
            fq = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
                {"@type": "Question", "name": strip(q), "acceptedAnswer": {"@type": "Answer", "text": strip(a)}} for q, a in faqs]}
            ld += '<script type="application/ld+json">' + json.dumps(fq, ensure_ascii=False).replace("</", "<\\/") + "</script>\n"
        srcs = "".join(f'<li><a href="{u}" rel="noopener">{_html.escape(t)}</a></li>' for t, u in p.get("sources", []))
        cr = p.get("credits", [])
        credits = (f'<h2>{L.get("photos", "Photos")}</h2><ul>' + "".join(
            f'<li>{_html.escape(c["what"])}: <a href="{c["url"]}" rel="noopener">{_html.escape(c["author"])}</a>, {_html.escape(c["license"])}, via Wikimedia Commons</li>' for c in cr) + "</ul>") if cr else ""
        others = [o for o in posts if o["slug"] != p["slug"]][:3]
        rel = "".join(f'<a class="post-card" href="{o["slug"]}.html"><img src="{img_src(o["hero"])}" alt="" loading="lazy"><span><strong>{o["h1"]}</strong><small>{o["min"]} {L["reading"]}</small></span></a>' for o in others)
        body = f"""<article class="post">
<section class="hero short post-hero">
  <img class="bg" src="{img_src(p['hero'])}" alt="{p['hero_alt']}">
  <div class="wrap">
    <p class="post-crumb"><a href="{IX['slug']}.html">{BLOG['nav_label']}</a></p>
    <h1>{p['h1']}</h1>
    <p class="lede">{p['lede']}</p>
    <p class="post-meta">{L['published']} <time datetime="{p['date']}">{p['date_label']}</time> · {p['min']} {L['reading']}</p>
  </div>
</section>
<div class="section"><div class="wrap post-body">
{p['body']}
<section class="sources"><h2>{L['sources']}</h2><ul>{srcs}</ul>{credits}</section>
</div></div>
</article>
<section class="section tint"><div class="wrap"><h2>{L['related']}</h2><div class="post-cards">{rel}</div>
<p class="mt"><a href="{IX['slug']}.html">{L['back']}</a></p></div></section>
"""
        _blog_page(p["slug"], p["title"], p["desc"], body, p["hero"], ld, p.get("alt"))
    cards = "".join(f'<a class="post-card" href="{p["slug"]}.html"><img src="{img_src(p["hero"])}" alt="" loading="lazy"><span><strong>{p["h1"]}</strong><em>{p["excerpt"]}</em><small>{p["min"]} {L["reading"]}</small></span></a>' for p in posts)
    ibody = f"""<section class="hero short">
  <img class="bg" src="{img_src(IX['hero'])}" alt="">
  <div class="wrap"><h1>{IX['h1']}</h1><p class="lede">{IX['lede']}</p></div>
</section>
<section class="section"><div class="wrap"><div class="post-cards">{cards}</div></div></section>
"""
    _blog_page(IX["slug"], IX["title"], IX["desc"], ibody, IX["hero"], alt_slug=IX.get("alt"))
    print("blog", len(posts), "posts")
for u, a in blog_urls:
    alts = ""
    if a:
        en_u = u if LANG == "en" else a
        alts = (f'\n    <xhtml:link rel="alternate" hreflang="{C['html_lang']}" href="{u}"/>'
                f'\n    <xhtml:link rel="alternate" hreflang="{C['alt_lang']}" href="{a}"/>'
                f'\n    <xhtml:link rel="alternate" hreflang="x-default" href="{en_u}"/>')
    urls.append(f"  <url>\n    <loc>{u}</loc>\n    <lastmod>{today}</lastmod>{alts}\n  </url>")
(OUT / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">\n' + "\n".join(urls) + "\n</urlset>\n", encoding="utf-8")
print("built", LANG, len(C["pages"]), "pages")
