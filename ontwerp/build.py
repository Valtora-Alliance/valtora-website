#!/usr/bin/env python3
"""Bouwt de losse website uit het ontwerpbestand Main.dc.html.

Gebruik: python3 ontwerp/build.py ontwerp/Main.dc.html .

Resultaat: index.html (NL), en/index.html, de/index.html. Elke taal heeft een
eigen adres, eigen titel en beschrijving, hreflang-verwijzingen en vooraf
opgebouwde HTML (zodat zoekmachines de tekst zien zonder JavaScript).
"""
import sys as _sys, pathlib as _pl
_sys.path.insert(0, str(_pl.Path(__file__).parent))
from ebook_widget import WIDGET  # noqa: E402
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

src_path, out_dir = Path(sys.argv[1]), Path(sys.argv[2])
src = src_path.read_text(encoding="utf-8")
SITE = "https://valtora-alliance.com"

# Afbeeldingen uit de ontwerpomgeving vervangen door lokale bestanden
BLOBS = {
    "c7b00c059ce74998870b404607067b8e": "/img/logo.webp",
    "c5487935c9b179be327a7d9d63a6f5e6": "/img/hero.webp",
    "b032db994bfff244aad689652c38ed21": "/img/andy.webp",
    "a5f2dc03d7c3fd033239a8ffaa925a52": "/img/marion.webp",
}
for blob, path in BLOBS.items():
    src = src.replace("/_blob/" + blob, path)
assert "/_blob/" not in src, "onbekende afbeelding in ontwerp"

# Snelheid: afmetingen, voorrang voor de hero-foto, de rest pas laden als nodig
for _a, _b in (
    ('<img src="/img/logo.webp" alt="Valtora Alliance" style="',
     '<img src="/img/logo.webp" alt="Valtora Alliance" width="149" height="52" style="'),
    ('<img src="/img/hero.webp" alt=',
     '<img src="/img/hero.webp" srcset="/img/hero-700.webp 700w, /img/hero.webp 1100w" '
     'sizes="(max-width: 760px) 100vw, 560px" width="1100" height="1511" fetchpriority="high" decoding="async" alt='),
    ('<img src="/img/andy.webp" alt="Andy Schuurmans" style="',
     '<img src="/img/andy.webp" alt="Andy Schuurmans" width="112" height="112" loading="lazy" style="'),
    ('<img src="/img/marion.webp" alt="Marion Sterckx" style="',
     '<img src="/img/marion.webp" alt="Marion Sterckx" width="112" height="112" loading="lazy" style="'),
):
    assert src.count(_a) == 1, _a
    src = src.replace(_a, _b)

body = src[src.index("<x-dc>") + len("<x-dc>"): src.index("</x-dc>")]
helmet = re.search(r"<helmet>([\s\S]*?)</helmet>", body).group(1)
tpl = re.sub(r"<helmet>[\s\S]*?</helmet>", "", body).strip()
logic = re.search(r'<script type="text/x-dc"[^>]*>([\s\S]*?)</script>', src).group(1)

# SEO: kernwoord boven de kernzin, binnen de H1 (oogt als het label erboven)
for _title, _kick in (("heroTitle: 'Uw volgende stap ligt buiten Europa.',", "Vermogensspreiding buiten Europa"),
                      ("heroTitle: 'Your next step lies beyond Europe.',", "Diversifying wealth beyond Europe"),
                      ("heroTitle: 'Ihr nächster Schritt liegt außerhalb Europas.',", "Vermögensstreuung außerhalb Europas")):
    assert logic.count(_title) == 1, _title
    logic = logic.replace(_title, _title + " heroKicker: '" + _kick + "',")
_h1 = 'font-size: 60px; line-height: 1.08">{{ t.heroTitle }}</h1>'
assert tpl.count(_h1) == 1, "H1 niet gevonden"
tpl = tpl.replace(_h1, 'font-size: 60px; line-height: 1.08"><span style="display: block; margin: 0 0 16px; '
                  'font-family: \'Source Sans 3\', \'Segoe UI\', sans-serif; font-size: 14px; line-height: 1.4; '
                  'letter-spacing: 0.18em; text-transform: uppercase; color: #E4C25C; font-weight: 600">'
                  '{{ t.heroKicker }}</span>{{ t.heroTitle }}</h1>')

# SEO: links naar de inhoudspagina's, in de taal van de pagina
sys.path.insert(0, str(Path(__file__).parent))
from site_pages import PAGES, LANGS, footer_label  # noqa: E402
SEO = {l: {"list": [{"slug": p[l]["slug"], "label": footer_label(p, l)} for p in PAGES],
           **{p["id"]: {"slug": p[l]["slug"], "more": p[l]["more"]} for p in PAGES}} for l in LANGS}
SEO_NAV = {"nl": "Meer lezen", "en": "Read more", "de": "Weiterlesen"}
for l in LANGS:
    SEO[l]["nav"] = SEO_NAV[l]
    SEO[l]["menu"] = [{"slug": p[l]["slug"], "label": p[l]["menu"]} for p in PAGES if p["id"] != "residentie"]
    SEO[l]["topics"] = {"nl": "Onderwerpen", "en": "Topics", "de": "Themen"}[l]

# Menu bovenaan: naar de aparte pagina's in plaats van naar stukken van de homepage
_old_nav = "".join(f'<a href="#{a}" class="vt-link" style="text-decoration: none">{{{{ t.{k} }}}}</a>\n' for a, k in (
    ("spreiden", "navSpread"), ("aanpak", "navApproach"), ("traject", "navJourney"), ("pakketten", "navPackages"), ("over", "navAbout")))
assert tpl.count(_old_nav) == 1, "menu niet gevonden"
tpl = tpl.replace(_old_nav, '<sc-for list="{{ seo.menu }}" as="m" hint-placeholder-count="6">'
                  '<a href="{{ m.slug }}" class="vt-link" style="text-decoration: none">{{ m.label }}</a></sc-for>\n')
tpl = tpl.replace('gap: 24px; font-size: 16px">', 'gap: 20px; font-size: 15.5px">', 1)
_hdr_end = "</nav>\n</header>"
assert tpl.count(_hdr_end) == 1, "einde kop niet gevonden"
tpl = tpl.replace(_hdr_end, '</nav>\n<nav class="vt-mnav" aria-label="{{ seo.topics }}"><sc-for list="{{ seo.menu }}" as="m" hint-placeholder-count="6">'
                  '<a href="{{ m.slug }}">{{ m.label }}</a></sc-for></nav>\n</header>')
_css = "a{color:#0B2545}a:hover{color:#123A67}"
assert helmet.count(_css) == 1
helmet = helmet.replace(_css, _css + "\n.vt-mnav{display:none}@media (max-width: 760px){.vt-mnav{display:flex;gap:8px;overflow-x:auto;padding:0 16px 10px;font-size:14.5px;white-space:nowrap}.vt-mnav a{text-decoration:none;border:1px solid #D3DDE8;border-radius:20px;padding:5px 12px}}")
_ret = "return {\n      lang, t, langs,"
assert logic.count(_ret) == 1, "return van renderVals niet gevonden"
logic = logic.replace(_ret, "return {\n      seo: " + json.dumps(SEO, ensure_ascii=False) + "[lang], lang, t, langs,")


def _more(ids):
    a = "".join(f'<a href="{{{{ seo.{i}.slug }}}}" style="display: inline-block; margin: 0 12px 12px 0; padding: 10px 16px; border: 1px solid #B8C4D2; '
                f'border-radius: 4px; background: #FFFFFF; color: #0B2545; text-decoration: none; font-weight: 600">{{{{ seo.{i}.more }}}} &rarr;</a>'
                for i in ids)
    return f'<div style="margin: 40px 0 0">{a}</div>\n'


def _before_section_end(marker, ids):
    global tpl
    i = tpl.index(marker)
    j = tpl.rindex("</section>", 0, i)
    k = tpl.rindex("</div>", 0, j) if tpl[j - 7:j].strip() == "</div>" else j
    tpl = tpl[:k] + _more(ids) + tpl[k:]


_before_section_end('<section id="zelftest"', ["spreiden"])
_before_section_end('<section aria-labelledby="waarom-titel"', ["groei"])
_before_section_end('<section id="aanpak"', ["paraguay", "residentie"])
_before_section_end('<section id="traject"', ["scan"])
_before_section_end('<section id="contact"', ["over", "faq"])

_foot = '<p style="margin: 0">© 2026 Valtora Alliance'
assert tpl.count(_foot) == 1
tpl = tpl.replace(_foot, '<nav aria-label="{{ seo.nav }}" style="flex: 1 1 100%; display: flex; flex-wrap: wrap; gap: 8px 24px">'
                  '<sc-for list="{{ seo.list }}" as="sp" hint-placeholder-count="7"><a href="{{ sp.slug }}" style="color: #D3DDE8">{{ sp.label }}</a></sc-for>'
                  '</nav>\n' + _foot)

# Lettertypes van de eigen server in plaats van Google (privacy)
helmet = re.sub(r'<link rel="preconnect" href="https://fonts\.googleapis\.com">\s*', "", helmet)
helmet, n = re.subn(r'<link rel="stylesheet" href="https://fonts\.googleapis\.com/[^"]*">',
                    '<link rel="stylesheet" href="/fonts/fonts.css">', helmet)
assert n == 1, "Google Fonts-link niet gevonden"

for _a, _b in (("fSend: 'Verstuur',", "fSend: 'Verstuur', formAction: '/bedankt.html',"),
               ("fSend: 'Send',", "fSend: 'Send', formAction: '/thank-you.html',"),
               ("fSend: 'Senden',", "fSend: 'Senden', formAction: '/danke.html',")):
    assert logic.count(_a) == 1, _a
    logic = logic.replace(_a, _b)

# Taalknoppen gaan naar het adres van die taal
_pick = "pick: () => this.setState({ lang: code })"
assert logic.count(_pick) == 1, "taalknop niet gevonden"
logic = logic.replace(_pick, "pick: () => window.__dcLang(code)")

# Contactformulier laten werken via Netlify Forms
assert '<form aria-label="{{ t.formLabel }}" style="' in tpl
tpl = tpl.replace(
    '<form aria-label="{{ t.formLabel }}" style="',
    '<form name="contact-{{ lang }}" method="POST" action="{{ t.formAction }}" '
    'aria-label="{{ t.formLabel }}" style="', 1)
assert 'gap: 16px">\n<label for="naam"' in tpl
tpl = tpl.replace(
    'gap: 16px">\n<label for="naam"',
    'gap: 16px">\n<input type="hidden" name="form-name" value="contact-{{ lang }}"><input type="hidden" name="taal" value="{{ lang }}">'
    '<p hidden><label>Laat leeg: <input name="bot-field"></label></p>\n<label for="naam"', 1)
for field in ('id="naam" name="naam" type="text"', 'id="email" name="email" type="email"'):
    assert field in tpl, field
    tpl = tpl.replace(field, field + " required", 1)
tpl = tpl.replace('id="vraag" name="vraag" rows="4"', 'id="vraag" name="vraag" rows="4" required', 1)
btn = '<button type="button" style="font: inherit; font-weight: 600; background: #C9A227'
assert btn in tpl
tpl = tpl.replace(btn, btn.replace('type="button"', 'type="submit"'), 1)
assert "</script" not in tpl.lower()

RUNTIME = r"""
(function () {
  var TPL = window.__dcTPL || document.getElementById('dc-template').textContent;
  var root = document.getElementById('app');
  var fns = [];
  function get(path, ctx) {
    return path.trim().split('.').reduce(function (o, k) { return o == null ? undefined : o[k]; }, ctx);
  }
  function esc(s) {
    return String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
  }
  function findClose(str, tag, from) {
    var depth = 1, re = new RegExp('<(/?)' + tag + '\\b[^>]*>', 'g'), m;
    re.lastIndex = from;
    while ((m = re.exec(str))) { depth += m[1] ? -1 : 1; if (!depth) return [m.index, re.lastIndex]; }
    throw new Error('unclosed ' + tag);
  }
  function render(str, ctx) {
    var out = '', i = 0, re = /<sc-(for|if)\b([^>]*)>/g, m;
    while ((m = re.exec(str))) {
      out += str.slice(i, m.index);
      var tag = 'sc-' + m[1], close = findClose(str, tag, re.lastIndex);
      var inner = str.slice(re.lastIndex, close[0]), attrs = m[2];
      if (m[1] === 'for') {
        var list = get(attrs.match(/list="\{\{([^}]*)\}\}"/)[1], ctx) || [];
        var as = attrs.match(/as="([^"]*)"/)[1];
        list.forEach(function (it, ix) {
          var c = Object.assign({}, ctx); c[as] = it; c.index = ix; out += render(inner, c);
        });
      } else if (get(attrs.match(/value="\{\{([^}]*)\}\}"/)[1], ctx)) {
        out += render(inner, ctx);
      }
      i = close[1]; re.lastIndex = close[1];
    }
    out += str.slice(i);
    out = out.replace(/\s(on[A-Z]\w*)="\{\{([^}]*)\}\}"/g, function (_, ev, p) {
      var fn = get(p, ctx);
      if (typeof fn !== 'function') return '';
      return ' data-dc-' + ev.slice(2).toLowerCase() + '="' + (fns.push(fn) - 1) + '"';
    });
    return out.replace(/\{\{([^}]*)\}\}/g, function (_, p) { var x = get(p, ctx); return x == null ? '' : esc(x); });
  }
  var pending = false;
  function DCLogic(props) { this.props = props || {}; this.state = {}; }
  DCLogic.prototype.setState = function (p) {
    Object.assign(this.state, p);
    if (!pending) { pending = true; requestAnimationFrame(draw); }
  };
  window.DCLogic = DCLogic;
  var comp;
  function draw() {
    pending = false;
    var saved = {};
    root.querySelectorAll('input[id], textarea[id], select[id]').forEach(function (el) { saved[el.id] = el.value; });
    fns = [];
    var v = comp.renderVals();
    root.innerHTML = render(TPL, v);
    Object.keys(saved).forEach(function (id) { var el = document.getElementById(id); if (el && saved[id]) el.value = saved[id]; });
  }
  var PATHS = { nl: '/', en: '/en/', de: '/de/' };
  window.__dcLang = function (code) {
    if (code === comp.state.lang) return;
    location.href = PATHS[code] + location.hash;
  };
  root.addEventListener('click', function (e) {
    var el = e.target.closest('[data-dc-click]');
    if (el) { fns[+el.getAttribute('data-dc-click')](e); }
  });
  root.addEventListener('submit', function (e) {
    var f = e.target;
    if (!/^contact-/.test(f.getAttribute('name') || '')) return;
    e.preventDefault();
    var btn = f.querySelector('button[type=submit]'); if (btn) btn.disabled = true;
    fetch('/', { method: 'POST', headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
      body: new URLSearchParams(new FormData(f)).toString() })
      .then(function (r) { if (!r.ok) throw new Error(r.status); location.href = f.getAttribute('action'); })
      .catch(function () { if (btn) btn.disabled = false; alert(document.documentElement.lang === 'de' ? 'Senden fehlgeschlagen. Bitte mailen Sie an info@valtora-alliance.com.' : document.documentElement.lang === 'en' ? 'Sending failed. Please email info@valtora-alliance.com.' : 'Verzenden mislukt. Mail ons gerust op info@valtora-alliance.com.'); });
  });
  window.__dcStart = function (Component, lang) {
    comp = new Component({});
    comp.state.lang = lang;
    if (root.getAttribute && root.getAttribute('data-prerendered') === lang) {
      // De pagina staat al klaar (vooraf opgebouwd): alleen de knoppen koppelen, niets opnieuw tekenen.
      fns = []; render(TPL, comp.renderVals());
    } else { draw(); }
    if (location.hash) { var t = document.getElementById(location.hash.slice(1)); if (t) t.scrollIntoView(); }
  };
})();
"""

META = {
    "nl": {
        "path": "/", "locale": "nl_BE",
        "title": "Vermogen spreiden buiten Europa | Valtora Alliance",
        "desc": "Spreid uw vermogen bewust buiten Europa. Wij brengen uw volledige financiële situatie in kaart en begeleiden u naar residentie, bank en investeren in Paraguay.",
        "ogdesc": "Spreid uw vermogen bewust buiten Europa. Wij brengen uw volledige financiële situatie in kaart en begeleiden u naar residentie, bank en investeren in Paraguay.",
        "noscript": "Deze website werkt het best met JavaScript. Contact:",
    },
    "en": {
        "path": "/en/", "locale": "en_GB",
        "title": "Diversifying your wealth beyond Europe | Valtora Alliance",
        "desc": "Diversify your wealth deliberately beyond Europe. We map your full financial situation and guide you to residency, banking and investing in Paraguay.",
        "ogdesc": "Diversify your wealth deliberately beyond Europe. We map your full financial situation and guide you to residency, banking and investing in Paraguay.",
        "noscript": "This website works best with JavaScript. Contact:",
    },
    "de": {
        "path": "/de/", "locale": "de_DE",
        "title": "Vermögen außerhalb Europas streuen | Valtora Alliance",
        "desc": "Streuen Sie Ihr Vermögen bewusst außerhalb Europas. Wir erfassen Ihre gesamte finanzielle Lage und begleiten Sie zu Aufenthalt, Bank und Investitionen in Paraguay.",
        "ogdesc": "Streuen Sie Ihr Vermögen bewusst außerhalb Europas. Wir erfassen Ihre gesamte finanzielle Lage und begleiten Sie zu Aufenthalt, Bank und Investitionen in Paraguay.",
        "noscript": "Diese Website funktioniert am besten mit JavaScript. Kontakt:",
    },
}

ORG = {
    "@context": "https://schema.org",
    "@type": "ProfessionalService",
    "@id": SITE + "/#organisatie",
    "name": "Valtora Alliance",
    "legalName": "a&a-mmvp BV",
    "url": SITE + "/",
    "logo": SITE + "/img/logo.png",
    "description": "Begeleiding voor ondernemers uit België en Nederland die hun vermogen willen spreiden buiten Europa: financiële scan, residentie, bank en investeren in Paraguay.",
    "knowsAbout": ["vermogensspreiding", "diversificatie buiten Europa", "investeren in groeieconomieën", "investeren in Paraguay", "residentie in Paraguay"],
    "image": SITE + "/img/og.jpg",
    "email": "info@valtora-alliance.com",
    "telephone": "+32 499 11 75 98",
    "taxID": "BE0840525883",
    "address": {"@type": "PostalAddress", "streetAddress": "Trekschurenstraat 92", "postalCode": "3500",
                "addressLocality": "Hasselt", "addressCountry": "BE"},
    "areaServed": [{"@type": "Country", "name": n} for n in ("Belgium", "Netherlands", "Paraguay")],
    "knowsLanguage": ["nl", "en", "de", "es"],
    "founder": [
        {"@type": "Person", "name": "Andy Schuurmans", "telephone": "+32 499 11 75 98"},
        {"@type": "Person", "name": "Marion Sterckx", "telephone": "+32 474 58 26 85"},
    ],
}


def prerender(lang):
    """Rendert de pagina in Node met dezelfde runtime als in de browser."""
    js = (
        "var TPL=" + json.dumps(tpl) + ";\n"
        "var root={innerHTML:'',querySelectorAll:function(){return[]},addEventListener:function(){}};\n"
        "global.window=global;global.document={getElementById:function(id){return id==='dc-template'?{textContent:TPL}:id==='app'?root:null},documentElement:{}};\n"
        "global.location={hash:'',search:''};global.requestAnimationFrame=function(){};\n"
        + RUNTIME + "\n" + logic + "\nwindow.__dcStart(Component," + json.dumps(lang) + ");\n"
        "process.stdout.write(root.innerHTML);\n"
    )
    with tempfile.NamedTemporaryFile("w", suffix=".js", delete=False, encoding="utf-8") as f:
        f.write(js)
    out = subprocess.run(["node", f.name], capture_output=True, text=True, check=True).stdout
    Path(f.name).unlink()
    assert len(out) > 20000, "prerender te kort"
    return out


WEBSITE = {"@context": "https://schema.org", "@type": "WebSite", "@id": SITE + "/#website", "url": SITE + "/",
           "name": "Valtora Alliance", "inLanguage": ["nl", "en", "de"], "publisher": {"@id": SITE + "/#organisatie"}}
# Sjabloon als JS-tekst (niet als HTML), zodat het niet als tweede kopie van de pagina gelezen wordt
tpl_js = json.dumps(tpl, ensure_ascii=False).replace("<", "\\u003c").replace("\u2028", "\\u2028").replace("\u2029", "\\u2029")

hreflang = "\n".join(
    f'<link rel="alternate" hreflang="{l}" href="{SITE}{m["path"]}">' for l, m in META.items()
) + f'\n<link rel="alternate" hreflang="x-default" href="{SITE}/">'

# Eén verborgen formulier (alleen op de NL-pagina) registreert het formulier bij Netlify,
# met vaste Nederlandse veldnamen voor de meldingsmail, in welke taal de bezoeker ook invult.
LABELS = {
    "nl": ("Naam", "E-mail", "Land", "Waar kunnen we u mee helpen?", "Taal van de website", "Laat leeg", "Zelftest"),
    "en": ("Name", "Email", "Country", "How can we help you?", "Website language", "Leave empty", "Self-test"),
    "de": ("Name", "E-Mail", "Land", "Wie können wir Ihnen helfen?", "Sprache der Website", "Leer lassen", "Selbsttest"),
}


def detect(lang):
    """Verborgen formulier waarmee Netlify het formulier van deze taal registreert,
    met veldnamen in die taal voor de meldingsmail."""
    l = LABELS[lang]
    return (f'<form name="contact-{lang}" data-netlify="true" netlify-honeypot="bot-field" hidden>\n'
            f'<label>{l[0]} <input name="naam"></label>\n<label>{l[1]} <input name="email"></label>\n'
            f'<label>{l[2]} <input name="land"></label>\n<label>{l[3]} <textarea name="vraag"></textarea></label>\n'
            f'<label>{l[4]} <input name="taal"></label>\n<label>{l[6]} <input name="zelftest"></label>\n<label>{l[5]} <input name="bot-field"></label>\n</form>\n')


for lang, m in META.items():
    html = f"""<!doctype html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{m["title"]}</title>
<meta name="description" content="{m["desc"]}">
<meta name="google-site-verification" content="RVH2YFo_LV_PZ-emKlEPSpBJ7jKwr_ZCcS6HXIPwRhE">
<link rel="canonical" href="{SITE}{m["path"]}">
{hreflang}
<link rel="icon" type="image/png" href="/img/favicon.png">
<link rel="apple-touch-icon" href="/img/apple-touch-icon.png">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Valtora Alliance">
<meta property="og:locale" content="{m["locale"]}">
<meta property="og:title" content="{m["title"]}">
<meta property="og:description" content="{m["ogdesc"]}">
<meta property="og:image" content="{SITE}/img/og.jpg">
<meta property="og:url" content="{SITE}{m["path"]}">
<script type="application/ld+json">{json.dumps(ORG, ensure_ascii=False)}</script>
<script type="application/ld+json">{json.dumps(WEBSITE, ensure_ascii=False)}</script>
<link rel="preload" as="image" href="/img/hero.webp" imagesrcset="/img/hero-700.webp 700w, /img/hero.webp 1100w" imagesizes="(max-width: 760px) 100vw, 560px" fetchpriority="high">
{helmet.strip()}
</head>
<body>
<div id="app" data-prerendered="{lang}">{prerender(lang)}</div>
<noscript><p style="padding:24px;font-family:sans-serif">{m["noscript"]} <a href="mailto:info@valtora-alliance.com">info@valtora-alliance.com</a></p></noscript>
{detect(lang)}<script>window.__dcTPL={tpl_js};</script>
<script>{RUNTIME}</script>
<script>
{logic.strip()}
window.__dcStart(Component, {json.dumps(lang)});
</script>
{WIDGET if lang == "nl" else ""}
</body>
</html>
"""
    target = out_dir / m["path"].strip("/") / "index.html" if m["path"] != "/" else out_dir / "index.html"
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(html, encoding="utf-8")
    print(target, len(html), "tekens")
