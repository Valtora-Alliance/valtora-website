#!/usr/bin/env python3
"""Bouwt de inhoudspagina's (SEO) in NL, EN en DE uit de teksten van Main.dc.html.

Gebruik: python3 ontwerp/seo.py ontwerp/Main.dc.html .

Cijfers en de meeste teksten komen rechtstreeks uit het ontwerp, zodat de pagina's
gelijk lopen met de homepage. De aanvullende teksten staan in seo_texts.py,
adressen en titels in site_pages.py, de opmaak in seo.css.
"""
import sys as _sys, pathlib as _pl
_sys.path.insert(0, str(_pl.Path(__file__).parent))
from ebook_widget import WIDGET  # noqa: E402
import json
import re
import subprocess
import sys
import tempfile
from html import escape as E
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from site_pages import PAGES, BY_ID, LANGS, HOME, UPDATED_ISO, footer_label  # noqa: E402
from seo_texts import T  # noqa: E402

src_path, out_dir = Path(sys.argv[1]), Path(sys.argv[2])
SITE = "https://valtora-alliance.com"
ORG_ID = SITE + "/#organisatie"

# ---------- Teksten en waarden uit het ontwerp halen ----------
src = src_path.read_text(encoding="utf-8")
logic = re.search(r'<script type="text/x-dc"[^>]*>([\s\S]*?)</script>', src).group(1)
js = ("class DCLogic{constructor(p){this.props=p||{};this.state={}}setState(){}}\n" + logic +
      "\nconst out={};for(const l of ['nl','en','de']){const c=new Component({});c.state.lang=l;"
      "out[l]={t:c.texts()[l],v:c.renderVals()}}process.stdout.write(JSON.stringify(out));")
with tempfile.NamedTemporaryFile("w", suffix=".js", delete=False, encoding="utf-8") as f:
    f.write(js)
DATA = json.loads(subprocess.run(["node", f.name], capture_output=True, text=True, check=True).stdout)
Path(f.name).unlink()

CSS = (Path(__file__).parent / "seo.css").read_text(encoding="utf-8")


class Lang:
    """Alles wat één taal nodig heeft om pagina's te bouwen."""

    def __init__(self, lang):
        self.lang = lang
        self.t = DATA[lang]["t"]
        self.v = DATA[lang]["v"]
        self.T = T[lang]
        self.ui = T[lang]["ui"]

    def slug(self, pid):
        return BY_ID[pid][self.lang]["slug"]

    def md(self, s):
        """Eigen opmaak omzetten: {t:..}, **vet**, [[id|link]]. Ontsnapt eerst alle HTML."""
        s = re.sub(r"\{t:(\w+)\}", lambda m: self.t[m.group(1)], s)
        s = E(s)
        s = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", s)

        def link(m):
            target, label = m.group(1), m.group(2)
            href = HOME[self.lang] + target if target.startswith("#") else self.slug(target)
            return f'<a href="{href}">{label}</a>'
        return re.sub(r"\[\[([#\w]+)\|(.+?)\]\]", link, s)

    def plain(self, s):
        """Zelfde als md, maar zonder HTML (voor JSON-LD)."""
        s = re.sub(r"\{t:(\w+)\}", lambda m: self.t[m.group(1)], s)
        s = re.sub(r"\*\*(.+?)\*\*", r"\1", s)
        return re.sub(r"\[\[[#\w]+\|(.+?)\]\]", r"\1", s)


def nav_links(L, pid):
    return "\n".join(
        f'<a href="{p[L.lang]["slug"]}"{" aria-current=" + chr(34) + "page" + chr(34) if p["id"] == pid else ""}>{E(p[L.lang]["menu"])}</a>'
        for p in PAGES)


def page(L, pid, eyebrow, h1, lead_html, sections, extra_ld=()):
    meta = BY_ID[pid][L.lang]
    url = SITE + meta["slug"]
    home = HOME[L.lang]
    ui, t = L.ui, L.t
    alts = {l: BY_ID[pid][l]["slug"] for l in LANGS}
    hreflang = "\n".join(f'<link rel="alternate" hreflang="{l}" href="{SITE}{h}">' for l, h in alts.items())
    hreflang += f'\n<link rel="alternate" hreflang="x-default" href="{SITE}{alts["nl"]}">'
    ld = [
        {"@context": "https://schema.org", "@type": "WebPage", "@id": url + "#pagina", "url": url,
         "name": meta["title"], "description": meta["desc"], "inLanguage": L.lang,
         "dateModified": UPDATED_ISO, "isPartOf": {"@id": SITE + "/#website"},
         "publisher": {"@id": ORG_ID}, "about": {"@id": ORG_ID}},
        {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": ui["home"], "item": SITE + home},
            {"@type": "ListItem", "position": 2, "name": h1, "item": url}]},
        *extra_ld,
    ]
    ld_html = "\n".join(
        '<script type="application/ld+json">' + json.dumps(x, ensure_ascii=False).replace("<", "\\u003c") + "</script>"
        for x in ld)
    rel = '<div class="more">' + "".join(
        f'<a href="{L.slug(r)}">{E(label)} &rarr;</a>' for r, label in L.T[pid]["related"]) + "</div>"
    cur = ' aria-current="true"'
    langsw = "".join(f'<a href="{alts[l]}" hreflang="{l}" lang="{l}"{cur if l == L.lang else ""}>{l.upper()}</a>' for l in LANGS)
    footer_links = "\n".join(f'<li><a href="{p[L.lang]["slug"]}">{E(footer_label(p, L.lang))}</a></li>' for p in PAGES)
    sects = "\n".join(sections)
    return f"""<!doctype html>
<html lang="{L.lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{E(meta["title"])}</title>
<meta name="description" content="{E(meta["desc"])}">
<link rel="canonical" href="{url}">
{hreflang}
<link rel="icon" type="image/png" href="/img/favicon.png">
<link rel="apple-touch-icon" href="/img/apple-touch-icon.png">
<meta property="og:type" content="article">
<meta property="og:site_name" content="Valtora Alliance">
<meta property="og:locale" content="{ui["locale"]}">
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
<nav class="nav" aria-label="{E(ui["menu"])}">
<a href="{home}"><img src="/img/logo.webp" alt="Valtora Alliance" width="126" height="44"></a>
<div class="menu">
{nav_links(L, pid)}
<a class="cta" href="{home}#contact">{E(ui["cta"])}</a>
<span class="langs">{langsw}</span>
</div>
</nav>
<nav class="mnav" aria-label="{E(ui["topics"])}">
{nav_links(L, pid)}
</nav>
</header>
<div class="hero"><div class="wrap">
<p class="crumbs"><a href="{home}">{E(ui["home"])}</a> &rsaquo; {E(h1)}</p>
<p class="eyebrow">{E(eyebrow)}</p>
<h1>{E(h1)}</h1>
<p class="lead">{lead_html}</p>
</div></div>
<main>
{sects}
<section><div class="wrap"><div class="text">{rel}</div></div></section>
</main>
<div class="band"><div class="wrap">
<h2>{E(t["ctTitle"])}</h2>
<p>{E(t["ctText"])}</p>
<div class="btns"><a class="gold" href="{home}#contact">{E(t["heroCta1"])}</a><a class="line" href="{home}#zelftest">{E(ui["quiz"])}: {E(t["qzTitle"])}</a>{'<a class="line" href="/e-book/">Gratis e-book: tien redenen om te spreiden</a>' if L.lang == "nl" else ""}</div>
<p style="margin-top:24px;font-size:15px">Andy Schuurmans: <a style="color:#fff" href="tel:+32499117598">{E(t["phoneAndy"])}</a> · Marion Sterckx: <a style="color:#fff" href="tel:+32474582685">{E(t["phoneMarion"])}</a> · <a style="color:#fff" href="mailto:info@valtora-alliance.com">info@valtora-alliance.com</a></p>
</div></div>
<footer><div class="wrap">
<div style="max-width:560px"><p style="margin:0 0 12px">{E(t["legal"])}</p><p style="margin:0">© 2026 Valtora Alliance · <a href="{t["privacyUrl"]}">{E(t["privacy"])}</a></p></div>
<nav aria-label="{E(ui["morelabel"])}"><ul>
<li><a href="{home}">{E(ui["home"])}</a></li>
{footer_links}
</ul></nav>
</div></footer>
{WIDGET if L.lang == "nl" else ""}
</body>
</html>
"""


def _cls(alt):
    return ' class="alt"' if alt else ""


def sec(inner, alt=False):
    return f'<section{_cls(alt)}><div class="wrap"><div class="text">\n{inner}\n</div></div></section>'


def wide(inner, alt=False):
    return f'<section{_cls(alt)}><div class="wrap">\n{inner}\n</div></section>'


def facts(items):
    return '<div class="facts">' + "".join(
        f'<div class="fact"><b>{E(i["v"])}</b><span>{E(i["label"])}</span></div>' for i in items) + "</div>"


def ul(items):
    return "<ul>" + "".join(f"<li>{E(i)}</li>" for i in items) + "</ul>"


def table(head, rows, narrow=True, caption=""):
    th = "".join(f'<th{" class=num" if i else ""}>{E(h)}</th>' for i, h in enumerate(head))
    cap = (f'<caption class="muted" style="caption-side:bottom;text-align:left;padding-top:10px;font-size:14px">{E(caption)}</caption>'
           if caption else "")
    return (f'<div class="table"><table{" style=min-width:0" if narrow else ""}>{cap}<thead><tr>{th}</tr></thead>'
            f'<tbody>{"".join(rows)}</tbody></table></div>')


def hl(cond):
    return ' class="hl"' if cond else ""


def write(slug, html):
    p = out_dir / slug.strip("/") / "index.html"
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(html, encoding="utf-8")
    print(p, len(html), "tekens")


# Bronnen (zelfde in elke taal)
SRC_CMP = [("Migraciones, Investor Pass", "https://www.migraciones.gov.py/paraguay-investor-pass-nueva-herramienta-para-facilitar-la-inversion-extranjera-en-el-pais/"),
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


def build(L):
    t, v, ui, X, lang = L.t, L.v, L.ui, L.T, L.lang

    def sources(pairs):
        return f'<p class="src">{E(ui["sources"])}: ' + " · ".join(
            f'<a href="{u}" rel="noopener" target="_blank">{E(lbl)}</a>' for lbl, u in pairs) + "</p>"

    # ---------- 1. Spreiden ----------
    x = X["spreiden"]
    cards = "".join(
        f'<div class="card"><p class="tag">{E(c["tag"])}</p><h3>{E(c["title"])}</h3>'
        f'<div class="fact" style="margin:12px 0"><b>{E(c["stat"])}</b><span>{E(c["statLabel"])}</span></div>'
        f'{ul(c["items"])}{sources([(s["label"], s["url"]) for s in c["src"]])}</div>' for c in t["spCards"])
    safe = "".join(f"<li>{L.md(i)}</li>" for i in x["safe_items"])
    write(L.slug("spreiden"), page(L, "spreiden", x["eyebrow"], x["h1"], L.md(x["lead"]), [
        sec(f'<h2>{E(t["spTitle"])}</h2><p>{E(t["spIntro"])}</p>{ul(t["sp1Items"])}'
            f'<p><strong>{E(t["sp1Flag"])}.</strong> {L.md(x["flag_p"])}</p>'),
        sec(f'<h2>{E(t["sp2Title"])}</h2><p>{E(t["sp2Intro"])}</p><p>{E(t["sp2Uncertain"])}</p>'
            f'<p><strong>{E(t["sp2Close"])}</strong></p>', alt=True),
        wide(f'<div class="text"><h2>{E(x["changes_h"])}</h2><p>{E(x["changes_p"])}</p></div><div class="cards">{cards}</div>'),
        sec(f'<h2>{E(x["safe_h"])}</h2><p>{L.md(x["safe_p"])}</p><ul>{safe}</ul>'
            f'<div class="note">{E(t["spNote"])}</div>', alt=True),
        sec(f'<h2>{E(x["where_h"])}</h2><p>{L.md(x["where_p"])}</p><h3>{E(t["qzTitle"])}</h3>'
            f'<p>{E(t["qzIntro"])} <a href="{HOME[lang]}#zelftest">{E(ui["quiz"])}</a>.</p>'),
    ]))

    # ---------- 2. Groeieconomieën ----------
    x = X["groei"]
    small = 'class="muted" style="font-size:14px;font-weight:400"'
    rows = [f'<tr{hl(i == 0)}><td>{E(d[0])}</td><td>{E(d[7])}<br><span {small}>{E(d[8])}</span></td>'
            f'<td class="num">{E(d[2])}<br><span {small}>{E(d[3])}</span></td>'
            f'<td class="num">{E(d[5])}{("<br><span " + small + ">" + E(d[6]) + "</span>") if d[6] else ""}</td></tr>'
            for i, d in enumerate(t["cmpData"])]
    dec = "." if lang == "en" else ","
    cost = [f'<tr{hl(i == 0)}><td>{E(n)}{" (" + E(ui["ref"]) + ")" if ref else ""}</td>'
            f'<td class="num">{str(val).replace(".", dec)}</td></tr>' for i, (n, val, ref) in enumerate(t["cmpCost"])]
    write(L.slug("groei"), page(L, "groei", x["eyebrow"], x["h1"], L.md(x["lead"]), [
        sec(f'<h2>{E(x["why_h"])}</h2><p>{L.md(x["why_p"])}</p><p>{E(t["cmpIntro"])}</p>'),
        wide(f'<div class="text"><h2>{E(t["cmpTitle"])}</h2></div>'
             + table([ui["th_dest"], ui["th_prog"], ui["th_min"], ui["th_ctax"]], rows, narrow=False, caption=t["cmpNote"])
             + f'<div class="text"><h3>{E(t["cmpCostTitle"])}</h3><p class="muted">{E(t["cmpCostSub"])}</p></div>'
             + f'<div style="max-width:520px">{table([ui["th_city"], ui["th_index"]], cost)}</div>'
             + f'<div class="text"><p>{E(t["cmpClose"])}</p>{sources(SRC_CMP)}</div>', alt=True),
        sec(f'<h2>{E(x["py_h"])}</h2><p>{L.md(x["py_p"])}</p><p>{L.md(x["py_more"])}</p>'
            f'<div class="note">{E(x["disclaimer"])}</div>'),
    ]))

    # ---------- 3. Paraguay ----------
    x = X["paraguay"]
    growth = [f'<tr{hl(g["year"] == "2025")}><td>{g["year"]}</td><td class="num">{E(g["top"] or g["bottom"])}%</td></tr>'
              for g in v["growth"]]
    ages = [f'<tr><td>{E(a["label"])}</td><td class="num">{E(a["value"])} {E(ui["years"])}</td></tr>' for a in v["ages"]]
    fx = [f'<tr><td>{E(r["label"])}</td><td class="num">{E(r["value"])} ₲</td></tr>' for r in v["fx"]]
    prices = [f'<tr><td>{E(r["label"])}</td><td class="num">{E(r["value"])}</td></tr>' for r in v["rePrices"]]
    rents = [f'<tr><td>{E(r["label"])}</td><td class="num">{E(r["value"])}</td></tr>' for r in t["rents"]]
    taxrows = [f'<tr{hl(r["fw"] == "600")}><td>{E(r["label"])}</td><td class="num">{E(r["py"])}</td>'
               f'<td class="num">{E(r["be"])}</td></tr>' for r in t["taxEx"]]
    flow = "".join(f'<div class="card"><p class="tag">{E(f_["k"])}</p><h3>{E(f_["title"])}</h3>'
                   f'<p class="muted">{E(f_["text"])}</p></div>' for f_ in t["merFlow"])
    staff = "".join(f'<div class="card"><p class="tag">{E(c["country"])}</p><div class="fact" style="margin:8px 0 12px">'
                    f'<b>{E(c["cost"])}</b><span>{E(c["costLabel"])}</span></div>{ul(c["items"])}</div>' for c in t["psCards"])
    exports = f" {E(ui['and'])} ".join(f'{E(e["label"])}: {E(e["value"])}' for e in v["exports"])
    write(L.slug("paraguay"), page(L, "paraguay", x["eyebrow"], x["h1"], L.md(x["lead"]), [
        sec(f'<h2>{E(x["growth_h"])}</h2><p>{E(t["why1Text"])}</p>'
            f'<div class="cards" style="margin-top:8px"><div style="flex:1 1 260px"><h3 style="margin-top:0">{E(t["gTitle"])}</h3>'
            f'<p class="muted">{E(t["gSub"])}</p>' + table([ui["th_year"], ui["th_gdp"]], growth) + '</div><div style="flex:1 1 260px">'
            f'<h3 style="margin-top:0">{E(t["aTitle"])}</h3><p class="muted">{E(t["aSub"])}</p>' + table([ui["th_country"], ui["th_age"]], ages)
            + f'<h3>{E(t["fTitle"])}</h3><p class="muted">{E(t["fSub"])}</p>' + table([ui["th_date"], ui["th_fx"]], fx) + '</div></div>'
            f'<h3>{E(t["xTitle"])}</h3><p>{exports} {E(ui["export_tail"])} {E(t["xNote"])}</p>'
            + sources([(t["src1"], "https://data.worldbank.org/indicator/NY.GDP.MKTP.KD.ZG?locations=PY"),
                       ("Infobae (BCP), 01/12/2026", "https://www.infobae.com/america/america-latina/2026/12/01/el-banco-central-reviso-al-alza-el-crecimiento-del-pbi-de-paraguay-de-2025-hasta-el-71/"),
                       (t["src2"], "https://georank.org/demographics/belgium/paraguay"),
                       (t["src3"], "https://www.ratioparaguay.com.py/dolar-sigue-debajo-de-g-6-000-y-el-guarani-acumula-una-mejora-de-1104-en-el-ano-frente-a-la-moneda-estadounidense/"),
                       ("BCP via calcularya (30/11/2026)", "https://calcularya.com/py/cotizacion-dolar"),
                       (t["src4"], "https://www.forbes.com.py/macroeconomia/exportaciones-paraguay-superaron-us-11-mil-millones-2025-n87360")])
            + f'<p class="src">{E(t["srcDate"])}</p>'),
        wide(f'<div class="text"><h2>{E(t["merTitle"])}</h2><p>{E(t["merText"])}</p><p>{E(t["merSummary"])}</p></div>'
             f'<div class="cards">{flow}</div><div class="text">{facts(t["merFacts"])}<p class="muted">{E(t["merNote"])}</p>'
             + sources([("Wikipedia, Mercosur", "https://en.wikipedia.org/wiki/Mercosur"),
                        (t["merSrcEc"], "https://policy.trade.ec.europa.eu/news/eu-mercosur-interim-trade-agreement-starts-provisionally-apply-2026-04-30_en"),
                        ("PwC Tax Summaries", "https://taxsummaries.pwc.com/paraguay/corporate/tax-credits-and-incentives"),
                        ("TMF Group", "https://www.tmf-group.com/en/news-insights/articles/company-formation-administration/paraguays-tax-environment/"),
                        ("Última Hora", "https://www.ultimahora.com/medio-brasileno-se-hace-eco-de-la-expansion-de-empresas-brasilenas-a-paraguay-en-ultimas-decadas")])
             + '</div>', alt=True),
        sec(f'<h2>{E(t["reTitle"])}</h2><p>{E(t["reSummary"])}</p><h3>{E(t["reChartTitle"])}</h3><p class="muted">{E(t["reChartSub"])}</p>'
            + table([ui["th_area"], ui["th_m2"]], prices) + f'<h3>{E(t["rentTitle"])}</h3><p class="muted">{E(t["rentSub"])}</p>'
            + table([ui["th_type"], ui["th_rent"]], rents) + facts(t["yields"]) + f'<div class="note">{E(t["reNote"])}</div>'
            + sources([("Guaravia, " + t["reSrc1"], "https://www.guaravia.com/es/blog/asuncion-real-estate-prices-2026"),
                       ("International Investment, " + t["reSrc2"], "https://internationalinvestment.biz/en/real-estate/7549-paraguays-real-estate-market-in-2026-low-entry-rising-rents-and-the-emergence-of-new-segments.html")])),
        sec(f'<h2>{E(t["taxTitle"])}</h2><p>{E(t["taxIntro"])}</p>{facts(t["taxFacts"])}<h3>{E(t["taxExTitle"])}</h3>'
            + table(["", t["taxColPy"], t["taxColBe"]], taxrows)
            + f'<p class="muted" style="font-size:15.5px">{E(t["taxBeNote"])}</p><h3>{E(t["dedTitle"])}</h3><p>{E(t["dedIntro"])}</p>'
            f'<div class="cards"><div class="card"><p class="tag">{E(t["dedPyTitle"])}</p>{ul(t["dedPy"])}</div>'
            f'<div class="card"><p class="tag">{E(t["dedBeTitle"])}</p>{ul(t["dedBe"])}</div></div>'
            f'<p class="src">{E(t["dedNote"])}</p><div class="note">{E(t["taxNote"])}</div>'
            + sources([("Última Hora (MEF/DNIT), 24/04/2026", "https://www.ultimahora.com/paraguay-ofrece-5-ventajas-impositivas-a-inversionistas"),
                       ("PwC Tax Summaries", "https://taxsummaries.pwc.com/paraguay/individual/taxes-on-personal-income"),
                       ("Global Property Guide", "https://www.globalpropertyguide.com/Latin-America/Paraguay/Inheritance")]), alt=True),
        wide(f'<div class="text"><h2>{E(t["psTitle"])}</h2><p>{E(t["psIntro"])}</p></div><div class="cards">{staff}</div>'
             f'<div class="text"><p class="src">{E(t["psNote"])}</p></div>'),
        sec(f'<h2>{E(x["start_h"])}</h2><p>{L.md(x["start_p"])}</p>{ul(t["notItems"])}', alt=True),
    ]))

    # ---------- 4. Residentie ----------
    x = X["residentie"]
    steps = "".join(f'<li><strong>{E(s["title"])}</strong><span>{E(s["text"])}</span></li>' for s in t["ipSteps"])
    pillars = "".join(f'<div class="card"><p class="tag">{E(p["n"])}</p><h3>{E(p["title"])}</h3>'
                      f'<p class="muted">{E(p["text"])}</p></div>' for p in t["pillars"][1:3])
    write(L.slug("residentie"), page(L, "residentie", x["eyebrow"], x["h1"], E(t["ipSummary"]), [
        sec(f'<h2>{E(x["what_h"])}</h2><p>{E(t["ipSummary"])}</p>{facts(t["ipFacts"])}'),
        sec(f'<h2>{E(x["steps_h"])}</h2><ol class="steps">{steps}</ol><div class="note">{E(t["ipNote"])}</div>'
            + sources([("Migraciones, Investor Pass", "https://migraciones.gov.py/paraguay-investor-pass-nueva-herramienta-para-facilitar-la-inversion-extranjera-en-el-pais/"),
                       ("La Nación, 09/08/2026 (" + t["micRes"] + ")", "https://www.lanacion.com.py/negocios/2026/08/09/con-el-investor-pass-paraguay-busca-atraer-capital-extranjero-con-inversiones-desde-usd-70000/"),
                       ("ABC Color, 21/05/2026", "https://www.abc.com.py/economia/2026/05/21/investor-pass-residencia-permanente-en-paraguay-para-inversores-extranjeros/")]),
            alt=True),
        sec(f'<h2>{E(x["bank_h"])}</h2><p>{E(x["bank_p"])}</p><div class="cards">{pillars}</div><p>{E(x["bank_p2"])}</p>'),
        sec(f'<h2>{E(x["tax_h"])}</h2><p>{L.md(x["tax_p"])}</p><p>{L.md(x["tax_more"])}</p>', alt=True),
    ]))

    # ---------- 5. Financiële scan ----------
    x = X["scan"]
    pill = "".join(f'<div class="card"><p class="tag">{E(p["n"])}</p><h3>{E(p["title"])}</h3>'
                   f'<p class="muted">{E(p["text"])}</p></div>' for p in t["pillars"])
    trj = "".join(f'<li><strong>{E(s["title"])}</strong><span>{E(s["label"].split(" · ")[1])}: {E(s["text"])}</span></li>'
                  for s in v["steps"])
    pks = "".join(f'<div class="card"><h3>{E(n)}</h3>{ul(items)}</div>' for n, items in t["pk"])
    write(L.slug("scan"), page(L, "scan", x["eyebrow"], x["h1"], E(t["apText"]), [
        sec(f'<h2>{E(x["why_h"])}</h2><p>{E(x["why_p1"])}</p><p>{E(x["why_p2"])}</p>'),
        wide(f'<div class="text"><h2>{E(x["what_h"])}</h2></div><div class="cards">{pill}</div>', alt=True),
        sec(f'<h2>{E(t["trTitle"])}</h2><ol class="steps">{trj}</ol>'),
        wide(f'<div class="text"><h2>{E(t["pkTitle"])}</h2><p>{E(t["pkText"])}</p></div><div class="cards">{pks}</div>'
             f'<div class="text"><p class="muted">{E(t["pkFoot"])}</p></div>', alt=True),
        sec(f'<h2>{E(t["notTitle"])}</h2>{ul(t["notItems"])}<p>{E(t["legal"])}</p>'),
    ]))

    # ---------- 6. Over ons ----------
    x = X["over"]
    people = (("Andy Schuurmans", "/img/andy.webp", t["cofounder"], t["andyBio"], "tel:+32499117598", t["phoneAndy"]),
              ("Marion Sterckx", "/img/marion.webp", t["cofounderF"], t["marionBio"], "tel:+32474582685", t["phoneMarion"]))
    person_ld = [{"@context": "https://schema.org", "@type": "Person", "name": n, "jobTitle": role,
                  "worksFor": {"@id": ORG_ID}, "image": SITE + img} for n, img, role, *_ in people]
    persons = "".join(
        f'<div class="person"><img src="{img}" alt="{n}" width="112" height="112" loading="lazy"><div>'
        f'<h3 style="margin-top:0">{n}</h3><p class="tag">{E(role)}</p><p>{E(bio)}</p>'
        f'<p class="muted">{E(ui["phone"])}: <a href="{tel}">{E(ph)}</a></p></div></div>'
        for n, img, role, bio, tel, ph in people)
    write(L.slug("over"), page(L, "over", x["eyebrow"], x["h1"], E(t["abText"]), [
        sec(f'<h2>{E(x["who_h"])}</h2>{persons}'),
        sec(f'<h2>{E(t["notTitle"])}</h2>{ul(t["notItems"])}<p>{E(x["company_p"])}</p>', alt=True),
    ], extra_ld=person_ld))

    # ---------- 7. FAQ ----------
    x = X["faq"]
    faq_ld = {"@context": "https://schema.org", "@type": "FAQPage", "inLanguage": lang, "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": L.plain(a)}} for q, a, _ in x["items"]]}
    faq_html = "".join(
        f'<details{" open" if i < 3 else ""}><summary>{E(q)}</summary><p>{L.md(a)}</p>'
        + (f"<p>{L.md(more)}</p>" if more else "") + "</details>"
        for i, (q, a, more) in enumerate(x["items"]))
    write(L.slug("faq"), page(L, "faq", x["eyebrow"], x["h1"], L.md(x["lead"]), [
        sec(faq_html), sec(f'<div class="note">{E(t["spNote"])}</div>', alt=True),
    ], extra_ld=[faq_ld]))


for lang in LANGS:
    build(Lang(lang))
