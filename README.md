# Website Valtora Alliance

Homepage in drie talen (NL, EN, DE) plus Nederlandstalige inhoudspagina's voor SEO, online gezet via Netlify.

- `index.html` – de website (gebouwd uit `ontwerp/Main.dc.html`, niet rechtstreeks bewerken)
- `bedankt.html` – pagina na het versturen van het contactformulier
- `img/` – logo, foto's, favicon
- `netlify.toml` – instellingen voor Netlify
- `ontwerp/` – het ontwerpbestand en het bouwscript

- `ontwerp/seo.py` – bouwt de Nederlandstalige inhoudspagina's (spreiden, groeieconomieën, Paraguay, residentie, financiële scan, over ons, FAQ) met de teksten en cijfers uit het ontwerp
- `ontwerp/site_pages.py` – titels, beschrijvingen en adressen van die pagina's

Opnieuw bouwen na een wijziging in het ontwerp (alle drie, in deze volgorde):

    python3 ontwerp/build.py ontwerp/Main.dc.html .
    python3 ontwerp/seo.py ontwerp/Main.dc.html .
    python3 ontwerp/pages.py .

Het contactformulier gebruikt Netlify Forms: inzendingen verschijnen in Netlify onder Forms → contact.

Live op https://valtora-alliance.com
