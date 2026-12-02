#!/usr/bin/env python3
"""Bouwt de Nederlandstalige inhoudspagina's (SEO) uit de teksten van Main.dc.html.

Gebruik: python3 ontwerp/seo.py ontwerp/Main.dc.html .

De cijfers en teksten komen rechtstreeks uit het ontwerpbestand, zodat de pagina's
altijd gelijk lopen met de homepage. Alleen de inleidingen, tussentitels en de
veelgestelde vragen staan hieronder.
"""
import json
import re
import subprocess
import sys
import tempfile
from html import escape
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from site_pages import PAGES, UPDATED_ISO  # noqa: E402

src_path, out_dir = Path(sys.argv[1]), Path(sys.argv[2])
SITE = "https://valtora-alliance.com"
ORG_ID = SITE + "/#organisatie"

# ---------- Teksten uit het ontwerp halen ----------
src = src_path.read_text(encoding="utf-8")
logic = re.search(r'<script type="text/x-dc"[^>]*>([\s\S]*?)</script>', src).group(1)
js = ("class DCLogic{constructor(p){this.props=p||{};this.state={}}setState(){}}\n" + logic +
      "\nconst c=new Component({});c.state.lang='nl';"
      "process.stdout.write(JSON.stringify({t:c.texts().nl,v:c.renderVals()}));")
with tempfile.NamedTemporaryFile("w", suffix=".js", delete=False, encoding="utf-8") as f:
    f.write(js)
data = json.loads(subprocess.run(["node", f.name], capture_output=True, text=True, check=True).stdout)
Path(f.name).unlink()
t, v = data["t"], data["v"]

E = escape
BY_SLUG = {p["slug"]: p for p in PAGES}


# ---------- Opmaak ----------
CSS = """*{box-sizing:border-box}
body{margin:0;background:#F7F6F2;color:#0B2545;font-family:'Source Sans 3','Segoe UI',sans-serif;font-size:17px;line-height:1.65}
a{color:#0B2545;text-underline-offset:3px}a:hover{color:#123A67}
.wrap{max-width:1200px;margin:0 auto;padding:0 24px}
.text{max-width:820px}
header{position:sticky;top:0;z-index:50;background:#fff;border-bottom:1px solid #E3E1DA;box-shadow:0 2px 12px rgba(11,37,69,.06)}
.nav{display:flex;align-items:center;justify-content:space-between;gap:16px;padding:14px 24px;max-width:1200px;margin:0 auto}
.nav img{height:44px;width:auto;display:block}
.menu{display:flex;flex-wrap:wrap;align-items:center;gap:6px 20px;font-size:15.5px}
.menu a{text-decoration:none}.menu a[aria-current]{font-weight:600;border-bottom:2px solid #C9A227}
.cta{text-decoration:none;background:#0B2545;color:#fff!important;padding:11px 18px;border-radius:4px;font-weight:600;white-space:nowrap}
.hero{background:#0B2545;color:#fff}
.hero .wrap{padding:56px 24px 64px}
.crumbs{font-size:14px;color:#9FB3C8;margin:0 0 28px}.crumbs a{color:#D3DDE8}
.eyebrow{margin:0 0 12px;font-size:14px;letter-spacing:.18em;text-transform:uppercase;color:#E4C25C;font-weight:600}
h1,h2,h3{font-family:'EB Garamond',Georgia,serif;font-weight:500;line-height:1.15}
h1{margin:0 0 20px;font-size:52px;max-width:900px}
.lead{margin:0;font-size:20px;color:#D3DDE8;max-width:780px}
main section{padding:64px 0;border-bottom:1px solid #E3E1DA}
main section:last-child{border-bottom:0}
main section.alt{background:#fff}
h2{margin:0 0 16px;font-size:38px}
h3{margin:28px 0 8px;font-size:26px}
p{margin:0 0 14px}
.muted,li{color:#4A5C70}
ul,ol{padding-left:22px;margin:0 0 16px}li{margin:0 0 6px}
.facts{display:flex;flex-wrap:wrap;gap:16px;margin:24px 0}
.fact{flex:1 1 200px;background:#fff;border:1px solid #E3E1DA;border-top:3px solid #C9A227;border-radius:6px;padding:20px}
.alt .fact{background:#F7F6F2}
.fact b{display:block;font-family:'EB Garamond',Georgia,serif;font-weight:500;font-size:36px;line-height:1.1;margin-bottom:6px}
.fact span{font-size:15px;color:#4A5C70;line-height:1.45;display:block}
.cards{display:flex;flex-wrap:wrap;gap:20px;margin:24px 0}
.card{flex:1 1 300px;background:#fff;border:1px solid #E3E1DA;border-radius:6px;padding:24px}
.alt .card{background:#F7F6F2}
.card h3{margin-top:0}
.tag{font-size:13px;letter-spacing:.14em;text-transform:uppercase;font-weight:600;color:#9A7A14;margin:0 0 6px}
.table{overflow-x:auto;margin:20px 0}
table{border-collapse:collapse;width:100%;min-width:520px;background:#fff;font-size:16px}
th,td{text-align:left;padding:12px 14px;border-bottom:1px solid #E3E1DA;vertical-align:top}
th{background:#0B2545;color:#fff;font-weight:600}
tr.hl td{background:#FBF6E6;font-weight:600}
td.num,th.num{text-align:right;white-space:nowrap}
.note{background:#EEF3F8;border-left:3px solid #5B7290;padding:14px 18px;border-radius:4px;font-size:15.5px;color:#4A5C70;margin:20px 0}
.src{font-size:14px;color:#5B7290}.src a{color:#5B7290}
.steps{list-style:none;padding:0;counter-reset:s;margin:24px 0}
.steps li{counter-increment:s;position:relative;padding:0 0 18px 56px;color:#0B2545}
.steps li:before{content:counter(s);position:absolute;left:0;top:0;width:38px;height:38px;border-radius:50%;background:#0B2545;color:#fff;display:flex;align-items:center;justify-content:center;font-weight:600}
.steps li span{display:block;color:#4A5C70}
.person{display:flex;gap:24px;align-items:flex-start;margin:28px 0}
.person img{width:112px;height:112px;border-radius:50%;object-fit:cover;flex:none}
details{background:#fff;border:1px solid #E3E1DA;border-radius:6px;padding:0 20px;margin:0 0 12px}
summary{cursor:pointer;font-weight:600;padding:16px 0;font-size:18px}
details[open] summary{border-bottom:1px solid #E3E1DA;margin-bottom:12px}
.more{margin:28px 0 0;display:flex;flex-wrap:wrap;gap:12px}
.more a{display:inline-block;border:1px solid #B8C4D2;border-radius:4px;padding:10px 16px;text-decoration:none;font-weight:600;background:#fff}
.band{background:#0B2545;color:#fff}
.band .wrap{padding:64px 24px}
.band p{color:#D3DDE8;max-width:720px}
.band .btns{display:flex;flex-wrap:wrap;gap:14px;margin-top:24px}
.band a.gold{text-decoration:none;background:#C9A227;color:#0B2545;padding:15px 24px;border-radius:4px;font-weight:600}
.band a.line{text-decoration:none;color:#fff;padding:15px 24px;border-radius:4px;border:1px solid #5B7290;font-weight:600}
footer{background:#071A33;color:#9FB3C8;font-size:14px}
footer .wrap{padding:40px 24px;display:flex;flex-wrap:wrap;gap:24px 48px;justify-content:space-between}
footer a{color:#D3DDE8}
footer ul{list-style:none;padding:0;margin:0;columns:2;column-gap:32px}footer li{color:#9FB3C8}
@media (max-width:900px){.menu a:not(.cta){display:none}.nav{padding:10px 16px}.nav img{height:38px}h1{font-size:38px}h2{font-size:31px}.hero .wrap{padding:40px 20px 48px}main section{padding:48px 0}.person{flex-direction:column}}
.mnav{display:none}
@media (max-width:900px){.mnav{display:flex;gap:8px;overflow-x:auto;padding:0 16px 10px;font-size:14.5px;white-space:nowrap}.mnav a{text-decoration:none;border:1px solid #D3DDE8;border-radius:20px;padding:5px 12px}.mnav a[aria-current]{background:#0B2545;color:#fff;border-color:#0B2545}}"""


def nav_links(current, cls=""):
    return "\n".join(
        f'<a href="{p["slug"]}"{" aria-current=\"page\"" if p["slug"] == current else ""}>{E(p["menu"])}</a>'
        for p in PAGES)


def page(slug, eyebrow, h1, lead, sections, extra_ld=(), related=()):
    meta = BY_SLUG[slug]
    url = SITE + slug
    ld = [
        {"@context": "https://schema.org", "@type": "WebPage", "@id": url + "#pagina", "url": url,
         "name": meta["title"], "description": meta["desc"], "inLanguage": "nl",
         "dateModified": UPDATED_ISO, "isPartOf": {"@id": SITE + "/#website"},
         "publisher": {"@id": ORG_ID}, "about": {"@id": ORG_ID}},
        {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Home", "item": SITE + "/"},
            {"@type": "ListItem", "position": 2, "name": h1, "item": url}]},
        *extra_ld,
    ]
    ld_html = "\n".join(
        '<script type="application/ld+json">' + json.dumps(x, ensure_ascii=False).replace("<", "\\u003c") + "</script>"
        for x in ld)
    rel = ""
    if related:
        rel = ('<div class="more">' + "".join(
            f'<a href="{s}">{E(label)} &rarr;</a>' for s, label in related) + "</div>")
    body_sections = "\n".join(sections)
    footer_links = "\n".join(f'<li><a href="{p["slug"]}">{E(p["menu"] if p["menu"] != "FAQ" else "Veelgestelde vragen")}</a></li>' for p in PAGES)
    return f"""<!doctype html>
<html lang="nl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{E(meta["title"])}</title>
<meta name="description" content="{E(meta["desc"])}">
<link rel="canonical" href="{url}">
<link rel="icon" type="image/png" href="/img/favicon.png">
<link rel="apple-touch-icon" href="/img/apple-touch-icon.png">
<meta property="og:type" content="article">
<meta property="og:site_name" content="Valtora Alliance">
<meta property="og:locale" content="nl_BE">
<meta property="og:title" content="{E(meta["title"])}">
<meta property="og:description" content="{E(meta["desc"])}">
<meta property="og:image" content="{SITE}/img/og.jpg">
<meta property="og:url" content="{url}">
<link rel="preload" href="/fonts/eb-garamond-latin-500-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/fonts/fonts.css">
<style>
{CSS}
</style>
{ld_html}
</head>
<body>
<header>
<nav class="nav" aria-label="Hoofdmenu">
<a href="/"><img src="/img/logo.webp" alt="Valtora Alliance" width="126" height="44"></a>
<div class="menu">
{nav_links(slug)}
<a class="cta" href="/#contact">Plan een kennismaking</a>
</div>
</nav>
<nav class="mnav" aria-label="Onderwerpen">
{nav_links(slug)}
</nav>
</header>
<div class="hero"><div class="wrap">
<p class="crumbs"><a href="/">Home</a> &rsaquo; {E(h1)}</p>
<p class="eyebrow">{E(eyebrow)}</p>
<h1>{E(h1)}</h1>
<p class="lead">{lead}</p>
</div></div>
<main>
{body_sections}
<section><div class="wrap"><div class="text">{rel}</div></div></section>
</main>
<div class="band"><div class="wrap">
<h2>{E(t["ctTitle"])}</h2>
<p>{E(t["ctText"])}</p>
<div class="btns"><a class="gold" href="/#contact">{E(t["heroCta1"])}</a><a class="line" href="/#zelftest">Doe de zelftest: {E(t["qzTitle"].lower())}</a></div>
<p style="margin-top:24px;font-size:15px">Andy Schuurmans: <a style="color:#fff" href="tel:+32499117598">{E(t["phoneAndy"])}</a> · Marion Sterckx: <a style="color:#fff" href="tel:+32474582685">{E(t["phoneMarion"])}</a> · <a style="color:#fff" href="mailto:info@valtora-alliance.com">info@valtora-alliance.com</a></p>
</div></div>
<footer><div class="wrap">
<div style="max-width:560px"><p style="margin:0 0 12px">{E(t["legal"])}</p><p style="margin:0">© 2026 Valtora Alliance · <a href="/privacy/">{E(t["privacy"])}</a></p></div>
<nav aria-label="Meer lezen"><ul>
<li><a href="/">Home</a></li>
{footer_links}
</ul></nav>
</div></footer>
</body>
</html>
"""


def sec(inner, alt=False, sid=None):
    return (f'<section{" id=" + chr(34) + sid + chr(34) if sid else ""}{" class=" + chr(34) + "alt" + chr(34) if alt else ""}>'
            f'<div class="wrap"><div class="text">\n{inner}\n</div></div></section>')


def facts(items, key_v="v", key_l="label"):
    return '<div class="facts">' + "".join(
        f'<div class="fact"><b>{E(i[key_v])}</b><span>{E(i[key_l])}</span></div>' for i in items) + "</div>"


def sources(pairs):
    return '<p class="src">Bronnen: ' + " · ".join(
        f'<a href="{u}" rel="noopener" target="_blank">{E(l)}</a>' for l, u in pairs) + "</p>"


def ul(items):
    return "<ul>" + "".join(f"<li>{E(i)}</li>" for i in items) + "</ul>"


def write(slug, html):
    p = out_dir / slug.strip("/") / "index.html"
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(html, encoding="utf-8")
    print(p, len(html), "tekens")


# =====================================================================
# 1. Vermogen spreiden buiten Europa
# =====================================================================
s = "/vermogen-spreiden-buiten-europa/"
cards = []
for c in t["spCards"]:
    cards.append(
        f'<div class="card"><p class="tag">{E(c["tag"])}</p><h3>{E(c["title"])}</h3>'
        f'<div class="fact" style="margin:12px 0"><b>{E(c["stat"])}</b><span>{E(c["statLabel"])}</span></div>'
        f'{ul(c["items"])}{sources([(x["label"], x["url"]) for x in c["src"]])}</div>')
write(s, page(
    s, "Vermogensspreiding", "Vermogen spreiden buiten Europa",
    "Spreiding van vermogen is meer dan een andere bank of een extra fonds. Wie zijn woning, inkomen, vennootschap, spaargeld en pensioen in één land heeft, hangt af van één munt en één overheid. Zo bouwt u bewust een tweede basis op, ook buiten Europa.",
    [
        sec(f"""<h2>{E(t["spTitle"])}</h2>
<p>{E(t["spIntro"])}</p>
{ul(t["sp1Items"])}
<p><strong>{E(t["sp1Flag"])}.</strong> Diversificatie binnen uw beleggingsportefeuille verandert daar weinig aan: zolang alles onder dezelfde regels valt, raakt één beslissing alles tegelijk.</p>"""),
        sec(f"""<h2>{E(t["sp2Title"])}</h2>
<p>{E(t["sp2Intro"])}</p>
<p>{E(t["sp2Uncertain"])}</p>
<p><strong>{E(t["sp2Close"])}</strong></p>""", alt=True),
        f'<section><div class="wrap"><div class="text"><h2>Wat er nu verandert in België, Nederland en Europa</h2>'
        f'<p>Vier ontwikkelingen die ondernemers vandaag doen nadenken over vermogensspreiding buiten Europa.</p></div>'
        f'<div class="cards">{"".join(cards)}</div></div></section>',
        sec(f"""<h2>Wat is veilige vermogensspreiding buiten Europa?</h2>
<p>Veilig spreiden betekent niet: zo hoog mogelijk rendement, of belastingen ontwijken. Het betekent dat u uw afhankelijkheid van één land verkleint, op een manier die legaal, transparant en goed gedocumenteerd is.</p>
<ul>
<li><strong>Spreiden over landen, munten en rechtssystemen</strong>, niet alleen over producten.</li>
<li><strong>Vertrekken vanuit uw volledige situatie</strong>: gezin, inkomen, vennootschap, vermogen en pensioen. Daarom begint elk traject bij een <a href="/financiele-scan/">financiële scan</a>.</li>
<li><strong>Werken met erkende partners</strong> ter plaatse: advocaat, bank, notaris en beheerder.</li>
<li><strong>Alles aangeven</strong> waar het moet: wie in België of Nederland woont, blijft daar belastbaar en meldt buitenlandse rekeningen.</li>
</ul>
<div class="note">{E(t["spNote"])}</div>""", alt=True),
        sec(f"""<h2>Waar spreidt u naartoe?</h2>
<p>Buiten Europa zijn er verschillende <a href="/investeren-in-groeieconomieen/">groeieconomieën</a> die ondernemers aantrekken, zoals Paraguay, Panama, Thailand, Dubai en Uruguay. Wij vergeleken ze op verblijfsrecht, belastingen en kosten van levensonderhoud. Onze voorkeur gaat naar <a href="/investeren-in-paraguay/">Paraguay</a>, maar welke bestemming bij u past, hangt af van uw situatie.</p>
<h3>{E(t["qzTitle"])}</h3>
<p>{E(t["qzIntro"])} <a href="/#zelftest">Doe de zelftest</a>.</p>"""),
    ],
    related=[("/investeren-in-groeieconomieen/", "Bestemmingen vergeleken"), ("/financiele-scan/", "De financiële scan"), ("/veelgestelde-vragen/", "Veelgestelde vragen")],
))

# =====================================================================
# 2. Investeren in groeieconomieën
# =====================================================================
s = "/investeren-in-groeieconomieen/"
cmp_src = [("Migraciones, Investor Pass", "https://www.migraciones.gov.py/paraguay-investor-pass-nueva-herramienta-para-facilitar-la-inversion-extranjera-en-el-pais/"),
           ("IMI Daily, Panama", "https://www.imidaily.com/program-updates/panama-raises-investor-visa-property-minimum-to-us500000-with-a-us300000-carve-out/"),
           ("PwC Tax Summaries, Panama", "https://taxsummaries.pwc.com/Panama/Corporate/Taxes-on-corporate-income"),
           ("Emerhub, Thailand LTR", "https://emerhub.com/thailand/visas/ltr/wealthy-global-citizen/"),
           ("PwC Tax Summaries, Thailand", "https://taxsummaries.pwc.com/thailand/corporate/taxes-on-corporate-income"),
           ("Gulf News, Dubai Golden Visa", "https://gulfnews.com/living-in-uae/visa-immigration/dubai-residency-by-investment-guide-1.500523250"),
           ("UAE, corporate tax", "https://u.ae/information-and-services/finance-and-investment/taxation/corporate-tax"),
           ("Golden Harbors, Uruguay", "https://goldenharbors.com/articles/uruguay-tax-residence"),
           ("PwC Tax Summaries, Uruguay", "https://taxsummaries.pwc.com/Uruguay/Corporate/Taxes-on-corporate-income"),
           ("Numbeo, Cost of Living Index 2026", "https://www.numbeo.com/cost-of-living/rankings.jsp?title=2026"),
           ("ECB, EUR/USD", "https://www.ecb.europa.eu/stats/policy_and_exchange_rates/euro_reference_exchange_rates/html/eurofxref-graph-usd.en.html")]
rows = "".join(
    f'<tr{" class=hl" if i == 0 else ""}><td>{E(d[0])}</td><td>{E(d[7])}<br><span class="muted" style="font-size:14px;font-weight:400">{E(d[8])}</span></td>'
    f'<td class="num">{E(d[2])}<br><span class="muted" style="font-size:14px;font-weight:400">{E(d[3])}</span></td>'
    f'<td class="num">{E(d[5])}{("<br><span class=muted style=font-size:14px;font-weight:400>" + E(d[6]) + "</span>") if d[6] else ""}</td></tr>'
    for i, d in enumerate(t["cmpData"]))
cost_rows = "".join(
    f'<tr{" class=hl" if i == 0 else ""}><td>{E(n)}{" (ter vergelijking)" if ref else ""}</td><td class="num">{str(val).replace(".", ",")}</td></tr>'
    for i, (n, val, ref) in enumerate(t["cmpCost"]))
write(s, page(
    s, "Bestemmingen vergeleken", "Investeren in groeieconomieën buiten Europa",
    "Wie zijn vermogen buiten Europa wil spreiden, kijkt naar landen met groei, een jonge bevolking en een eenvoudig fiscaal kader. Hier vergelijken we vijf bekende bestemmingen op wat voor ondernemers telt.",
    [
        sec(f"""<h2>Waarom groeieconomieën?</h2>
<p>{E(t["sp2Intro"])} Groeieconomieën buiten Europa bewegen vaak in een andere richting: lagere belastingen, een jongere bevolking en een economie die sneller groeit. Dat maakt ze interessant om te spreiden, maar elk land heeft ook eigen risico's, zoals de wisselkoers, de afstand en een ander rechtssysteem.</p>
<p>{E(t["cmpIntro"])}</p>"""),
        f"""<section class="alt"><div class="wrap"><div class="text"><h2>{E(t["cmpTitle"])}</h2></div>
<div class="table"><table>
<caption class="muted" style="caption-side:bottom;text-align:left;padding-top:10px;font-size:14px">{E(t["cmpNote"])}</caption>
<thead><tr><th>Bestemming</th><th>Verblijfsprogramma</th><th class="num">Minimale investering</th><th class="num">Vennootschapsbelasting</th></tr></thead>
<tbody>{rows}</tbody></table></div>
<div class="text"><h3>{E(t["cmpCostTitle"])}</h3><p class="muted">{E(t["cmpCostSub"])}</p></div>
<div class="table" style="max-width:520px"><table style="min-width:0"><thead><tr><th>Stad</th><th class="num">Index</th></tr></thead><tbody>{cost_rows}</tbody></table></div>
<div class="text"><p>{E(t["cmpClose"])}</p>{sources(cmp_src)}</div></div></section>""",
        sec(f"""<h2>Paraguay: groei met een stabiele basis</h2>
<p>{E(t["why1Text"])} De economie groeide gemiddeld 3,2% per jaar sinds 2015, en in 2025 met 7,1%. De helft van de bevolking is jonger dan 28 jaar, tegenover ongeveer 43 jaar in België en Nederland.</p>
<p>Lees meer over <a href="/investeren-in-paraguay/">investeren in Paraguay</a> en over <a href="/residentie-paraguay/">residentie via de Investor Pass</a>.</p>
<div class="note">De cijfers in deze vergelijking zijn een momentopname. Voorwaarden van verblijfsprogramma's en belastingtarieven kunnen snel wijzigen. Deze informatie is geen beleggingsadvies.</div>"""),
    ],
    related=[("/investeren-in-paraguay/", "Investeren in Paraguay"), ("/vermogen-spreiden-buiten-europa/", "Waarom spreiden buiten Europa"), ("/financiele-scan/", "De financiële scan")],
))

# =====================================================================
# 3. Investeren in Paraguay
# =====================================================================
s = "/investeren-in-paraguay/"
growth_rows = "".join(
    f'<tr{" class=hl" if g["year"] == "2025" else ""}><td>{g["year"]}</td><td class="num">{E(g["top"] or g["bottom"])}%</td></tr>' for g in v["growth"])
age_rows = "".join(f'<tr><td>{E(a["label"])}</td><td class="num">{E(a["value"])} jaar</td></tr>' for a in v["ages"])
fx_rows = "".join(f'<tr><td>{E(x["label"])}</td><td class="num">{E(x["value"])} ₲</td></tr>' for x in v["fx"])
re_rows = "".join(f'<tr><td>{E(r["label"])}</td><td class="num">{E(r["value"])}</td></tr>' for r in v["rePrices"])
rent_rows = "".join(f'<tr><td>{E(r["label"])}</td><td class="num">{E(r["value"])}</td></tr>' for r in t["rents"])
tax_rows = "".join(
    f'<tr{" class=hl" if r["fw"] == "600" else ""}><td>{E(r["label"])}</td><td class="num">{E(r["py"])}</td><td class="num">{E(r["be"])}</td></tr>' for r in t["taxEx"])
flow = "".join(f'<div class="card"><p class="tag">{E(f_["k"])}</p><h3>{E(f_["title"])}</h3><p class="muted">{E(f_["text"])}</p></div>' for f_ in t["merFlow"])
staff = "".join(
    f'<div class="card"><p class="tag">{E(c["country"])}</p><div class="fact" style="margin:8px 0 12px"><b>{E(c["cost"])}</b><span>{E(c["costLabel"])}</span></div>{ul(c["items"])}</div>'
    for c in t["psCards"])
write(s, page(
    s, "Waarom Paraguay", "Investeren in Paraguay",
    "Een groeiende economie in het hart van Zuid-Amerika, met een sterke munt, toegang tot Mercosur, betaalbaar vastgoed en een van de eenvoudigste belastingstelsels van de regio. Hieronder de cijfers, met bronnen.",
    [
        sec(f"""<h2>Een groeiende economie</h2>
<p>{E(t["why1Text"])}</p>
<div class="cards" style="margin-top:8px">
<div style="flex:1 1 260px"><h3 style="margin-top:0">{E(t["gTitle"])}</h3><p class="muted">{E(t["gSub"])}</p>
<div class="table"><table style="min-width:0"><thead><tr><th>Jaar</th><th class="num">Groei bbp</th></tr></thead><tbody>{growth_rows}</tbody></table></div></div>
<div style="flex:1 1 260px"><h3 style="margin-top:0">{E(t["aTitle"])}</h3><p class="muted">{E(t["aSub"])}</p>
<div class="table"><table style="min-width:0"><thead><tr><th>Land</th><th class="num">Mediane leeftijd</th></tr></thead><tbody>{age_rows}</tbody></table></div>
<h3>{E(t["fTitle"])}</h3><p class="muted">{E(t["fSub"])}</p>
<div class="table"><table style="min-width:0"><thead><tr><th>Datum</th><th class="num">Guaraní per dollar</th></tr></thead><tbody>{fx_rows}</tbody></table></div></div>
</div>
<h3>{E(t["xTitle"])}</h3>
<p>{" en ".join(E(x["label"]) + " " + E(x["value"]) for x in v["exports"])} van de totale export van US$ 11,1 miljard. {E(t["xNote"])}</p>
{sources([(t["src1"], "https://data.worldbank.org/indicator/NY.GDP.MKTP.KD.ZG?locations=PY"), ("Infobae (BCP), 01/12/2026", "https://www.infobae.com/america/america-latina/2026/12/01/el-banco-central-reviso-al-alza-el-crecimiento-del-pbi-de-paraguay-de-2025-hasta-el-71/"), (t["src2"], "https://georank.org/demographics/belgium/paraguay"), (t["src3"], "https://www.ratioparaguay.com.py/dolar-sigue-debajo-de-g-6-000-y-el-guarani-acumula-una-mejora-de-1104-en-el-ano-frente-a-la-moneda-estadounidense/"), ("BCP via calcularya (30/11/2026)", "https://calcularya.com/py/cotizacion-dolar"), (t["src4"], "https://www.forbes.com.py/macroeconomia/exportaciones-paraguay-superaron-us-11-mil-millones-2025-n87360")])}
<p class="src">{E(t["srcDate"])}</p>"""),
        f"""<section class="alt"><div class="wrap"><div class="text"><h2>{E(t["merTitle"])}</h2>
<p>{E(t["merText"])}</p><p>{E(t["merSummary"])}</p></div>
<div class="cards">{flow}</div>
<div class="text">{facts(t["merFacts"])}<p class="muted">{E(t["merNote"])}</p>
{sources([("Wikipedia, Mercosur", "https://en.wikipedia.org/wiki/Mercosur"), (t["merSrcEc"], "https://policy.trade.ec.europa.eu/news/eu-mercosur-interim-trade-agreement-starts-provisionally-apply-2026-04-30_en"), ("PwC Tax Summaries", "https://taxsummaries.pwc.com/paraguay/corporate/tax-credits-and-incentives"), ("TMF Group", "https://www.tmf-group.com/en/news-insights/articles/company-formation-administration/paraguays-tax-environment/"), ("Última Hora", "https://www.ultimahora.com/medio-brasileno-se-hace-eco-de-la-expansion-de-empresas-brasilenas-a-paraguay-en-ultimas-decadas")])}</div></div></section>""",
        sec(f"""<h2>{E(t["reTitle"])}</h2>
<p>{E(t["reSummary"])}</p>
<h3>{E(t["reChartTitle"])}</h3><p class="muted">{E(t["reChartSub"])}</p>
<div class="table"><table style="min-width:0"><thead><tr><th>Wijk</th><th class="num">Prijs per m²</th></tr></thead><tbody>{re_rows}</tbody></table></div>
<h3>{E(t["rentTitle"])}</h3><p class="muted">{E(t["rentSub"])}</p>
<div class="table"><table style="min-width:0"><thead><tr><th>Type</th><th class="num">Maandhuur</th></tr></thead><tbody>{rent_rows}</tbody></table></div>
{facts(t["yields"])}
<div class="note">{E(t["reNote"])}</div>
{sources([("Guaravia, " + t["reSrc1"], "https://www.guaravia.com/es/blog/asuncion-real-estate-prices-2026"), ("International Investment, " + t["reSrc2"], "https://internationalinvestment.biz/en/real-estate/7549-paraguays-real-estate-market-in-2026-low-entry-rising-rents-and-the-emergence-of-new-segments.html")])}"""),
        sec(f"""<h2>{E(t["taxTitle"])}</h2>
<p>{E(t["taxIntro"])}</p>
{facts(t["taxFacts"])}
<h3>{E(t["taxExTitle"])}</h3>
<div class="table"><table style="min-width:0"><thead><tr><th></th><th class="num">{E(t["taxColPy"])}</th><th class="num">{E(t["taxColBe"])}</th></tr></thead><tbody>{tax_rows}</tbody></table></div>
<p class="muted" style="font-size:15.5px">{E(t["taxBeNote"])}</p>
<h3>{E(t["dedTitle"])}</h3><p>{E(t["dedIntro"])}</p>
<div class="cards"><div class="card"><p class="tag">{E(t["dedPyTitle"])}</p>{ul(t["dedPy"])}</div><div class="card"><p class="tag">{E(t["dedBeTitle"])}</p>{ul(t["dedBe"])}</div></div>
<p class="src">{E(t["dedNote"])}</p>
<div class="note">{E(t["taxNote"])}</div>
{sources([("Última Hora (MEF/DNIT), 24/04/2026", "https://www.ultimahora.com/paraguay-ofrece-5-ventajas-impositivas-a-inversionistas"), ("PwC Tax Summaries", "https://taxsummaries.pwc.com/paraguay/individual/taxes-on-personal-income"), ("Global Property Guide", "https://www.globalpropertyguide.com/Latin-America/Paraguay/Inheritance")])}""", alt=True),
        f"""<section><div class="wrap"><div class="text"><h2>{E(t["psTitle"])}</h2><p>{E(t["psIntro"])}</p></div>
<div class="cards">{staff}</div><div class="text"><p class="src">{E(t["psNote"])}</p></div></div></section>""",
        sec(f"""<h2>Hoe begint u?</h2>
<p>Wie in Paraguay wil investeren of er een tweede basis wil opbouwen, heeft meestal ook <a href="/residentie-paraguay/">residentie</a>, een cédula en een lokale bankrekening nodig. Wij begeleiden dat traject van A tot Z, in het Nederlands, met erkende lokale partners. Alles begint bij een <a href="/financiele-scan/">financiële scan</a> van uw volledige situatie.</p>
<ul>{"".join(f"<li>{E(x)}</li>" for x in t["notItems"])}</ul>""", alt=True),
    ],
    related=[("/residentie-paraguay/", "Residentie in Paraguay"), ("/investeren-in-groeieconomieen/", "Paraguay naast andere bestemmingen"), ("/veelgestelde-vragen/", "Veelgestelde vragen")],
))

# =====================================================================
# 4. Residentie in Paraguay
# =====================================================================
s = "/residentie-paraguay/"
ip_steps = "".join(f'<li><strong>{E(x["title"])}</strong><span>{E(x["text"])}</span></li>' for x in t["ipSteps"])
write(s, page(
    s, "Residentie en bank", "Permanente residentie in Paraguay met de Investor Pass",
    E(t["ipSummary"]),
    [
        sec(f"""<h2>Wat is de Investor Pass?</h2>
<p>{E(t["ipSummary"])}</p>
{facts(t["ipFacts"])}"""),
        sec(f"""<h2>Zo verloopt de aanvraag</h2>
<ol class="steps">{ip_steps}</ol>
<div class="note">{E(t["ipNote"])}</div>
{sources([("Migraciones, Investor Pass", "https://migraciones.gov.py/paraguay-investor-pass-nueva-herramienta-para-facilitar-la-inversion-extranjera-en-el-pais/"), ("La Nación, 09/08/2026 (" + t["micRes"] + ")", "https://www.lanacion.com.py/negocios/2026/08/09/con-el-investor-pass-paraguay-busca-atraer-capital-extranjero-con-inversiones-desde-usd-70000/"), ("ABC Color, 21/05/2026", "https://www.abc.com.py/economia/2026/05/21/investor-pass-residencia-permanente-en-paraguay-para-inversores-extranjeros/")])}""", alt=True),
        sec(f"""<h2>Cédula, fiscaal nummer en bankrekening</h2>
<p>Met uw permanente residentie vraagt u de cédula aan, de Paraguayaanse identiteitskaart. Daarna volgen uw fiscaal nummer (RUC) en een rekening bij een lokale bank. Met die bankrelatie plant u ook de betalingen tijdens de bouw van een vastgoedproject.</p>
<div class="cards">{"".join(f'<div class="card"><p class="tag">{E(p["n"])}</p><h3>{E(p["title"])}</h3><p class="muted">{E(p["text"])}</p></div>' for p in t["pillars"][1:3])}</div>
<p>Wij zorgen dat uw dossier volledig is vóór u vertrekt, en begeleiden u ter plaatse bij advocaat, Migraciones en bank.</p>"""),
        sec(f"""<h2>Blijft u belastbaar in België of Nederland?</h2>
<p>Residentie in Paraguay is niet hetzelfde als fiscale woonplaats. {E(t["taxNote"])}</p>
<p>Meer over belastingen en kosten leest u op <a href="/investeren-in-paraguay/">investeren in Paraguay</a>.</p>""", alt=True),
    ],
    related=[("/investeren-in-paraguay/", "Investeren in Paraguay"), ("/financiele-scan/", "Het traject en de financiële scan"), ("/veelgestelde-vragen/", "Veelgestelde vragen")],
))

# =====================================================================
# 5. Financiële scan
# =====================================================================
s = "/financiele-scan/"
pill = "".join(f'<div class="card"><p class="tag">{E(p["n"])}</p><h3>{E(p["title"])}</h3><p class="muted">{E(p["text"])}</p></div>' for p in t["pillars"])
trj = "".join(f'<li><strong>{E(x["title"])}</strong><span>{E(x["label"].replace("Stap ", "").split(" · ")[1])}: {E(x["text"])}</span></li>' for x in v["steps"])
pks = "".join(f'<div class="card"><h3>{E(n)}</h3>{ul(items)}</div>' for n, items in t["pk"])
write(s, page(
    s, "Onze aanpak", "De financiële scan: uw vermogen volledig in kaart",
    E(t["apText"]),
    [
        sec(f"""<h2>Waarom eerst een financiële scan?</h2>
<p>Spreiden zonder volledig beeld is gokken. Wat voor de ene ondernemer de juiste stap is, kan voor de andere fiscaal of familiaal nadelig zijn. Daarom brengen we eerst alles in kaart: uw gezin, uw inkomstenbronnen, uw vennootschap, uw vermogen, uw pensioen en uw plannen. Ook uw risicoprofiel en hoe u vandaag gespreid bent, komen aan bod.</p>
<p>Omdat we uw volledige situatie kennen, kunnen we iedereen rond u gericht aansturen: notaris, bank en boekhouder in België of Nederland, en advocaat, bank en projectontwikkelaar ter plaatse. U houdt één aanspreekpunt, in uw eigen taal.</p>"""),
        f"""<section class="alt"><div class="wrap"><div class="text"><h2>Wat we voor u doen</h2></div><div class="cards">{pill}</div></div></section>""",
        sec(f"""<h2>{E(t["trTitle"])}</h2><ol class="steps">{trj}</ol>"""),
        f"""<section class="alt"><div class="wrap"><div class="text"><h2>{E(t["pkTitle"])}</h2><p>{E(t["pkText"])}</p></div>
<div class="cards">{pks}</div><div class="text"><p class="muted">{E(t["pkFoot"])}</p></div></div></section>""",
        sec(f"""<h2>{E(t["notTitle"])}</h2>{ul(t["notItems"])}
<p>{E(t["legal"])}</p>"""),
    ],
    related=[("/vermogen-spreiden-buiten-europa/", "Waarom spreiden buiten Europa"), ("/over-ons/", "Over ons"), ("/veelgestelde-vragen/", "Veelgestelde vragen")],
))

# =====================================================================
# 6. Over ons
# =====================================================================
s = "/over-ons/"
person_ld = [{"@context": "https://schema.org", "@type": "Person", "name": n, "jobTitle": "Medeoprichter",
              "worksFor": {"@id": ORG_ID}, "image": SITE + img} for n, img in
             (("Andy Schuurmans", "/img/andy.webp"), ("Marion Sterckx", "/img/marion.webp"))]
write(s, page(
    s, "Over ons", "Twee ondernemers die de weg zelf gingen",
    E(t["abText"]),
    [
        sec(f"""<h2>Wie zijn wij?</h2>
<div class="person"><img src="/img/andy.webp" alt="Andy Schuurmans" width="112" height="112" loading="lazy"><div><h3 style="margin-top:0">Andy Schuurmans</h3><p class="tag">Medeoprichter</p><p>{E(t["andyBio"])}</p><p class="muted">Telefoon: <a href="tel:+32499117598">{E(t["phoneAndy"])}</a></p></div></div>
<div class="person"><img src="/img/marion.webp" alt="Marion Sterckx" width="112" height="112" loading="lazy"><div><h3 style="margin-top:0">Marion Sterckx</h3><p class="tag">Medeoprichter</p><p>{E(t["marionBio"])}</p><p class="muted">Telefoon: <a href="tel:+32474582685">{E(t["phoneMarion"])}</a></p></div></div>"""),
        sec(f"""<h2>{E(t["notTitle"])}</h2>{ul(t["notItems"])}
<p>Valtora Alliance is een handelsnaam van a&amp;a-mmvp BV, Trekschurenstraat 92, 3500 Hasselt (ondernemingsnummer 0840.525.883). We begeleiden Nederlandstalige ondernemers uit België en Nederland, en ook in het Engels en Duits.</p>""", alt=True),
    ],
    extra_ld=person_ld,
    related=[("/financiele-scan/", "Onze aanpak"), ("/investeren-in-paraguay/", "Waarom Paraguay"), ("/veelgestelde-vragen/", "Veelgestelde vragen")],
))

# =====================================================================
# 7. Veelgestelde vragen
# =====================================================================
s = "/veelgestelde-vragen/"
FAQ = [
    ("Wat betekent vermogen spreiden buiten Europa?",
     "De meeste ondernemers hebben hun woning, inkomen, vennootschap, spaargeld en pensioen in één land: één munt en één overheid die over alles beslist. Vermogen spreiden buiten Europa betekent dat u een deel daarvan bewust onderbrengt in een ander land, met een andere munt en een ander rechtssysteem, zodat één beslissing niet langer alles tegelijk raakt.",
     '<a href="/vermogen-spreiden-buiten-europa/">Lees meer over vermogen spreiden buiten Europa</a>.'),
    ("Is vermogen spreiden buiten Europa legaal?",
     "Ja, zolang u het transparant doet. Spreiden betekent niet ontsnappen aan belastingen. Wie in België of Nederland woont, blijft daar belastbaar op zijn wereldwijde inkomen en meldt buitenlandse rekeningen aan de fiscus. Wij bouwen samen met u legaal en transparant een tweede basis op, met erkende lokale partners, en raden aan uw situatie te laten toetsen door een fiscalist in beide landen.", ""),
    ("Waarom buiten Europa en niet gewoon in een ander Europees land?",
     t["sp2Intro"] + " " + t["sp2Uncertain"], ""),
    ("Wat is veilige vermogensspreiding?",
     "Veilig spreiden betekent uw afhankelijkheid van één land verkleinen op een manier die legaal, transparant en goed gedocumenteerd is: vertrekken vanuit uw volledige financiële situatie, werken met erkende partners ter plaatse en alles aangeven waar het moet. Het betekent niet dat een investering zonder risico is: ook buiten Europa zijn er risico's, zoals de wisselkoers, de afstand en een ander rechtssysteem.", ""),
    ("Waarom kiezen jullie voor Paraguay?",
     t["cmpClose"],
     '<a href="/investeren-in-groeieconomieen/">Bekijk de vergelijking van bestemmingen</a>.'),
    ("Welke groeieconomieën hebben jullie vergeleken?",
     "Paraguay, Panama, Thailand, Dubai (Verenigde Arabische Emiraten) en Uruguay. We vergeleken hoe u er verblijfsrecht krijgt, wat dat minimaal kost, hoeveel belasting een vennootschap betaalt en wat het leven er kost.",
     '<a href="/investeren-in-groeieconomieen/">Investeren in groeieconomieën: de vergelijking</a>.'),
    ("Hoe krijg ik residentie in Paraguay?",
     "Sinds april 2026 krijgen buitenlandse investeerders via de Investor Pass rechtstreeks een permanente verblijfsvergunning, zonder eerst twee jaar tijdelijke residentie. Daarvoor investeert u minstens 200.000 US-dollar (± 183.000 euro) in vastgoed of in effecten via de beurs, of 150.000 US-dollar in een toeristisch project. Daarnaast bestaat er een productieve route vanaf 70.000 US-dollar in een eigen bedrijf met minstens vijf formele jobs. De voorwaarden kunnen wijzigen; we bevestigen ze altijd met een lokale advocaat.",
     '<a href="/residentie-paraguay/">Lees alles over residentie in Paraguay</a>.'),
    ("Moet ik naar Paraguay verhuizen?",
     "Nee. Spreiden betekent een tweede basis opbouwen, niet noodzakelijk verhuizen. Blijft u in België of Nederland wonen, dan blijft u daar fiscaal inwoner en wordt u daar belast op uw wereldwijde inkomen. Of en wanneer een verhuis zinvol is, hangt af van uw situatie en bekijken we in uw financiële scan.", ""),
    ("Wat is de financiële scan?",
     "Om u goed te begeleiden, brengen we eerst uw persoonlijke en financiële situatie volledig in kaart: uw gezin, inkomen, vermogen, pensioen en plannen. U krijgt concrete conclusies en een persoonlijk stappenplan. Omdat we het volledige beeld kennen, kunnen we iedereen rond u gericht aansturen: notaris, bank en boekhouder hier, en advocaat, bank en projectontwikkelaar ter plaatse.",
     '<a href="/financiele-scan/">Meer over de financiële scan</a>.'),
    ("Wat kost jullie begeleiding?",
     "We werken met twee pakketten aan een vaste prijs, die we graag in een persoonlijk gesprek toelichten. De verkenningsreis wordt apart geboekt via ons partner-reisbureau. Kosten van derden, zoals overheid, notaris, advocaat en vertalingen, zijn niet inbegrepen. Het eerste gesprek van een half uur is gratis en vrijblijvend.", ""),
    ("Geven jullie beleggingsadvies of verkopen jullie vastgoed?",
     "Nee. Wij geven geen beleggingsadvies: daarvoor werken we met erkende financiële partners. We zijn geen vastgoedmakelaar: aankopen lopen via erkende lokale makelaars en notarissen. We beheren uw geld niet: betalingen gaan rechtstreeks naar de begunstigde. U beslist altijd zelf.", ""),
    ("Welke risico's zijn er?",
     "Ook Paraguay heeft risico's, zoals de wisselkoers, de afstand en een ander rechtssysteem. Cijfers over vastgoedrendement en meerwaarde zijn marktgemiddelden en geen garantie; wat in het verleden behaald werd, biedt geen zekerheid voor de toekomst. Daarom beoordelen we elk project apart, samen met erkende lokale partners.", ""),
    ("In welke taal begeleiden jullie?",
     "In het Nederlands, voor ondernemers uit België en Nederland. We begeleiden ook in het Engels en het Duits. Ter plaatse werken we met lokale partners die Spaans spreken, zodat u één aanspreekpunt in uw eigen taal houdt.", ""),
    ("Hoe begin ik?",
     t["ctText"] + " U kunt ook eerst de zelftest doen om te zien hoe gespreid u vandaag bent.",
     '<a href="/#contact">Plan een gratis kennismaking</a> of <a href="/#zelftest">doe de zelftest</a>.'),
]
faq_ld = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
    {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a, _ in FAQ]}
faq_html = "".join(
    f'<details{" open" if i < 3 else ""}><summary>{E(q)}</summary><p>{E(a)}</p>{f"<p>{more}</p>" if more else ""}</details>'
    for i, (q, a, more) in enumerate(FAQ))
write(s, page(
    s, "Veelgestelde vragen", "Veelgestelde vragen over vermogen spreiden en Paraguay",
    "De vragen die ondernemers ons het vaakst stellen over spreiding van vermogen, investeren in groeieconomieën en Paraguay.",
    [sec(faq_html), sec(f'<div class="note">{E(t["spNote"])}</div>', alt=True)],
    extra_ld=[faq_ld],
    related=[("/vermogen-spreiden-buiten-europa/", "Vermogen spreiden"), ("/investeren-in-paraguay/", "Investeren in Paraguay"), ("/financiele-scan/", "De financiële scan")],
))
