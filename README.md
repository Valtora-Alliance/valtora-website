# Website Valtora Alliance

Homepage en zeven inhoudspagina's (SEO), elk in drie talen (NL, EN, DE), online gezet via Netlify.

- `index.html` – de website (gebouwd uit `ontwerp/Main.dc.html`, niet rechtstreeks bewerken)
- `bedankt.html` – pagina na het versturen van het contactformulier
- `img/` – logo, foto's, favicon
- `netlify.toml` – instellingen voor Netlify
- `ontwerp/` – het ontwerpbestand en het bouwscript

- `ontwerp/seo.py` – bouwt de inhoudspagina's (spreiden, groeieconomieën, Paraguay, residentie, financiële scan, over ons, FAQ) in NL, EN en DE, met de teksten en cijfers uit het ontwerp
- `ontwerp/seo_texts.py` – de eigen teksten van die pagina's per taal (inleidingen, tussentitels, FAQ)
- `ontwerp/site_pages.py` – adressen, titels en beschrijvingen per taal
- `ontwerp/seo.css` – opmaak van de inhoudspagina's

Opnieuw bouwen na een wijziging in het ontwerp (alle drie, in deze volgorde):

    python3 ontwerp/build.py ontwerp/Main.dc.html .
    python3 ontwerp/seo.py ontwerp/Main.dc.html .
    python3 ontwerp/pages.py .

Het contactformulier gebruikt Netlify Forms: inzendingen verschijnen in Netlify onder Forms → contact.

Live op https://valtora-alliance.com
