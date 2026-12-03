#!/usr/bin/env python3
"""Builds the Forest Detectives lesson plan PDFs (EN + PT) from lesson_{lang}.json.
Usage: python3 build_lesson.py  (writes ../files/{en,pt}/...pdf)"""
import json, pathlib, subprocess, base64

HERE = pathlib.Path(__file__).parent
SITE = HERE.parent
IMG = SITE / "img"

def img64(name, w=None):
    from PIL import Image
    import io
    im = Image.open(IMG / name).convert("RGB")
    if w and im.width > w:
        im = im.resize((w, round(im.height * w / im.width)))
    buf = io.BytesIO(); im.save(buf, "JPEG", quality=82)
    return "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode()

def logo64():
    return "data:image/png;base64," + base64.b64encode((IMG / "logo.png").read_bytes()).decode()

CSS = """
@page{size:PAGESIZE;margin:16mm 16mm 18mm}
*{box-sizing:border-box}
body{font:10.5pt/1.5 'Figtree',system-ui,sans-serif;color:#16211B;margin:0}
h1,h2,h3{font-family:'Young Serif',Georgia,serif;font-weight:400;color:#173A2B;line-height:1.2;margin:0 0 .4em}
h1{font-size:30pt}h2{font-size:18pt;margin-top:0}h3{font-size:12.5pt;margin-top:1.1em}
p{margin:0 0 .7em}
.page{page-break-after:always;position:relative}
.page:last-child{page-break-after:auto}
.cover{height:232mm;display:flex;flex-direction:column}
.cover img.hero{width:100%;height:108mm;object-fit:cover;object-position:center 20%;border-radius:6px}
.cover .logo{height:11mm;width:auto;align-self:flex-start;margin-bottom:8mm}
.cover .sub{font-size:13pt;color:#4F5E55;max-width:150mm}
.meta{display:grid;grid-template-columns:repeat(3,1fr);gap:6mm;margin-top:auto;border-top:2px solid #D4A23C;padding-top:5mm}
.meta b{display:block;color:#173A2B}
.box{background:#E4ECE3;border-radius:6px;padding:4mm 5mm;margin:3mm 0 4mm}
.gold{border-left:3px solid #D4A23C;padding-left:4mm}
.two{display:grid;grid-template-columns:1fr 1fr;gap:8mm}
ol,ul{margin:0 0 .7em;padding-left:5mm}
li{margin-bottom:.25em}
.step{display:grid;grid-template-columns:22mm 1fr;gap:4mm;margin-bottom:3mm}
.step .t{font-weight:600;color:#7A5712}
.say{font-style:italic;color:#21503B}
.ws-head{display:flex;justify-content:space-between;border-bottom:1.5px solid #CBD6CC;padding-bottom:2mm;margin-bottom:5mm;font-size:9.5pt;color:#4F5E55}
.grid10{display:grid;grid-template-columns:repeat(10,9mm);gap:1mm;margin:3mm 0}
.grid10 span{height:9mm;border:1px solid #9FB3A5;border-radius:1.5mm}
.cards{display:grid;grid-template-columns:repeat(3,1fr);gap:4mm}
.card{border:1.5px dashed #9FB3A5;border-radius:3mm;padding:4mm;height:38mm;display:flex;flex-direction:column}
.card b{font-family:'Young Serif',Georgia,serif;font-weight:400;font-size:13pt;color:#173A2B}
.card small{color:#4F5E55;margin-top:auto;font-size:8.5pt;line-height:1.35}
.lines{border-bottom:1px solid #9FB3A5;height:8mm}
table{border-collapse:collapse;width:100%;margin:2mm 0 4mm}
td,th{border:1px solid #9FB3A5;padding:2.2mm 3mm;text-align:left;vertical-align:top}
th{background:#E4ECE3;font-weight:600}
td.blank{height:10mm}
.map{display:grid;grid-template-columns:repeat(14,9.5mm);gap:0;margin:4mm 0;border:1.5px solid #173A2B;width:max-content}
.map span{width:9.5mm;height:9.5mm;border:.5px solid #CBD6CC}
.map .f{background:#2E6B4C}
.map .r{background:#9CC6E4}
.map .v{background:#F3E2B3}
.legend{display:flex;gap:6mm;font-size:9pt}
.legend i{display:inline-block;width:4mm;height:4mm;vertical-align:-0.6mm;margin-right:1.5mm;border:.5px solid #9FB3A5}
img.photo{width:100%;border-radius:4px;height:52mm;object-fit:cover}
.cap{font-size:8.5pt;color:#4F5E55;margin-top:1mm}
"""

def page(inner, cls="page"):
    return f'<section class="{cls}">{inner}</section>'

def ws_head(L, title):
    return f'<div class="ws-head"><span>{title}</span><span>{L["name_line"]}</span></div>'

def build(lang):
    L = json.loads((HERE / f"lesson_{lang}.json").read_text(encoding="utf-8"))
    parts = []
    # Cover
    parts.append(page(f"""<div class="cover">
<img class="logo" src="{logo64()}" alt="Rapid Reforest">
<img class="hero" src="{img64('capuchin-branch.jpg', 1600)}" alt="">
<p style="margin-top:9mm;color:#7A5712;font-weight:600">{L['kicker']}</p>
<h1>{L['title']}</h1>
<p class="sub">{L['subtitle']}</p>
<div class="meta">{''.join(f'<div><b>{k}</b>{v}</div>' for k, v in L['meta'])}</div>
</div>"""))
    # Overview
    parts.append(page(f"""<h2>{L['ov_h']}</h2>
<div class="box gold"><p style="margin:0"><b>{L['big_idea_k']}</b> {L['big_idea']}</p></div>
<h3>{L['goals_h']}</h3><ol>{''.join(f'<li>{g}</li>' for g in L['goals'])}</ol>
<div class="two"><div>
<h3>{L['std_h']}</h3><ul>{''.join(f'<li>{s}</li>' for s in L['standards'])}</ul>
<h3>{L['mat_h']}</h3><ul>{''.join(f'<li>{s}</li>' for s in L['materials'])}</ul>
</div><div>
<h3>{L['vocab_h']}</h3><ul>{''.join(f'<li><b>{k}</b>: {v}</li>' for k, v in L['vocab'])}</ul>
</div></div>"""))
    # Lessons
    for les in L["lessons"]:
        steps = "".join(f'<div class="step"><div class="t">{s["time"]}</div><div><b>{s["h"]}</b><br>{s["body"]}</div></div>' for s in les["steps"])
        parts.append(page(f'<h2>{les["h"]}</h2><p style="color:#4F5E55">{les["intro"]}</p>{steps}'))
    # Worksheet 1: grid
    grid = "<span></span>" * 100
    parts.append(page(f"""{ws_head(L, L['ws1_title'])}<h2>{L['ws1_h']}</h2>
<p>{L['ws1_p1']}</p><div class="grid10">{grid}</div>
<p>{L['ws1_p2']}</p>
{''.join(f'<p><b>{i+1}.</b> {q}</p><div class="lines"></div><div class="lines"></div>' for i, q in enumerate(L['ws1_q']))}"""))
    # Worksheet 2: cards
    cards = "".join(f'<div class="card"><b>{n}</b><small>{d}</small></div>' for n, d in L["cards"])
    parts.append(page(f"""{ws_head(L, L['ws2_title'])}<h2>{L['ws2_h']}</h2><p>{L['ws2_p']}</p><div class="cards">{cards}</div>"""))
    # Worksheet 3: tree math
    rows = "".join(f'<tr><td>{a}</td><td class="blank">{b}</td></tr>' for a, b in L["ws3_rows"])
    parts.append(page(f"""{ws_head(L, L['ws3_title'])}<h2>{L['ws3_h']}</h2>
<div class="box"><p style="margin:0">{L['ws3_fact']}</p></div>
<p>{L['ws3_p']}</p>
<table><tr><th style="width:60%">{L['ws3_col1']}</th><th>{L['ws3_col2']}</th></tr>{rows}</table>
{''.join(f'<p><b>{i+1}.</b> {q}</p><div class="lines"></div><div class="lines"></div>' for i, q in enumerate(L['ws3_q']))}"""))
    # Worksheet 4: corridor map 14x10. f=forest r=river v=village, others farmland
    layout = [
        "ffff..........",
        "fffff.........",
        "ffff.....r....",
        "fff......r....",
        "ff.......r....",
        "........rr..ff",
        "...vv...r..fff",
        "...vv...r.ffff",
        "........r.ffff",
        "........r..fff",
    ]
    cells = "".join(f'<span class="{c if c in "frv" else ""}"></span>' for row in layout for c in row)
    parts.append(page(f"""{ws_head(L, L['ws4_title'])}<h2>{L['ws4_h']}</h2>
<p>{L['ws4_p']}</p>
<div class="map">{cells}</div>
<div class="legend"><span><i style="background:#2E6B4C"></i>{L['lg_forest']}</span><span><i style="background:#9CC6E4"></i>{L['lg_river']}</span><span><i style="background:#F3E2B3"></i>{L['lg_village']}</span><span><i></i>{L['lg_farm']}</span></div>
<div style="margin-top:5mm">{''.join(f'<p><b>{i+1}.</b> {q}</p><div class="lines"></div>' for i, q in enumerate(L['ws4_q']))}</div>"""))
    # Answer key + facts
    parts.append(page(f"""<h2>{L['key_h']}</h2>{''.join(f'<h3>{h}</h3><p>{p}</p>' for h, p in L['key'])}"""))
    parts.append(page(f"""<h2>{L['facts_h']}</h2>
<div class="two"><div><img class="photo" src="{img64('area-deforested.jpg', 1000)}" alt=""><p class="cap">{L['cap1']}</p></div>
<div><img class="photo" src="{img64('capuchin-fruit.jpg', 1000)}" alt=""><p class="cap">{L['cap2']}</p></div></div>
{''.join(f'<h3>{h}</h3><p>{p}</p>' for h, p in L['facts'])}
<div class="box" style="margin-top:6mm"><p style="margin:0">{L['outro']}</p></div>"""))
    foot_tpl = f'<div style="font:7.5pt Helvetica,Arial,sans-serif;color:#7A8A80;width:100%;padding:0 16mm;display:flex;justify-content:space-between"><span>{L["footer"]}</span><span>rapidreforest.{"com" if lang=="en" else "com.br"} · <span class="pageNumber"></span></span></div>'
    html = f"""<!doctype html><html lang="{L['html_lang']}"><head><meta charset="utf-8">
<link href="https://fonts.googleapis.com/css2?family=Figtree:wght@400;600&family=Young+Serif&display=swap" rel="stylesheet">
<style>{CSS.replace('PAGESIZE', L['page_size'])}</style></head><body>{''.join(parts)}</body></html>"""
    src = HERE / f"lesson_{lang}.html"
    src.write_text(html, encoding="utf-8")
    out = SITE / "files" / lang / L["pdf_name"]
    out.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(["node", "-e", f"""
const {{chromium}}=require('playwright');
(async()=>{{const b=await chromium.launch();const p=await b.newPage();
await p.goto('file://{src}',{{waitUntil:'networkidle'}});
await p.pdf({{path:'{out}',preferCSSPageSize:true,printBackground:true,displayHeaderFooter:true,headerTemplate:'<span></span>',footerTemplate:{json.dumps(foot_tpl)}}});await b.close();}})();"""], check=True)
    print("wrote", out)

for lang in ("en", "pt"):
    build(lang)
