"""Generate /privatnost/ and /pravni-podaci/ in the TEHNEO brand layout.
Usage (from the repo root): python3 -I tools/build_docs.py .
"""
import sys

ROOT = sys.argv[1]

# Cache-busting: CSS/JS URLs carry a short hash of the file, so a visitor's cached
# stylesheet never pairs with newer HTML.
import hashlib as _hl, os as _os
def _ver(rel):
    with open(_os.path.join(ROOT, rel), "rb") as fh:
        return _hl.sha1(fh.read()).hexdigest()[:8]
CSS_V, JS_V = _ver("css/tehneo.css"), _ver("js/site.js")
TODO = '<mark class="todo">[upisati]</mark>'

def page(slug, title, desc, label, h1, body):
    return f"""<!doctype html>
<html lang="hr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{title} — TEHNEO</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="https://www.tehneo.hr/{slug}/">
<link rel="icon" href="/favicon.ico" sizes="any">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<link rel="manifest" href="/site.webmanifest">
<meta name="theme-color" content="#1C2023">
<link rel="preload" href="/assets/fonts/manrope.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/css/tehneo.css?v={CSS_V}">
<script src="/js/site.js?v={JS_V}" defer></script>
<script>window.va = window.va || function () {{ (window.vaq = window.vaq || []).push(arguments); }};</script>
</head>
<body>

<a class="skip" href="#sadrzaj">Preskoči na sadržaj</a>

<header class="top">
  <div class="wrap top__in">
    <a class="top__brand" href="/" aria-label="TEHNEO — naslovnica">
      <img src="/assets/logo/tehneo-horizontal-notagline-color-on-dark.svg" alt="TEHNEO" width="177" height="50">
    </a>
    <a class="doc__back label" href="/">← Naslovnica</a>
  </div>
</header>

<main id="sadrzaj" class="doc paper">
  <div class="wrap doc__wrap">
    <p class="label">{label}</p>
    <h1>{h1}</h1>
{body}
  </div>
</main>

<footer class="legal dark">
  <div class="wrap legal__bar">
    <span class="label">© <span data-year>2026</span> Tehneo d.o.o.</span>
    <nav class="legal__links" aria-label="Pravne poveznice"><a href="/#nit">O nama</a><a href="/#kontakt">Kontakt</a><a href="/pravni-podaci/"{' aria-current="page"' if slug == 'pravni-podaci' else ''}>Pravni podaci</a><a href="/privatnost/"{' aria-current="page"' if slug == 'privatnost' else ''}>Politika privatnosti</a><a href="/privatnost/#kolacici">Kolačići</a></nav>
    <span class="lang label"><a href="/" lang="hr" hreflang="hr">HR</a> / <a href="/en/" lang="en" hreflang="en">EN</a></span>
  </div>
</footer>

<script defer src="https://static.cloudflareinsights.com/beacon.min.js" data-cf-beacon='{{"token": "85d238399a8543c2a6f981bb74c738b8"}}'></script>
</body>
</html>
"""

def rows(items):
    return "\n".join(f"        <div><dt>{k}</dt><dd>{v}</dd></div>" for k, v in items)

legal_body = f"""    <p class="doc__lead">Podaci o društvu objavljeni u skladu s člankom 21. Zakona o trgovačkim društvima.</p>

    <h2>Podaci o društvu</h2>
    <dl class="doc__table">
{rows([
    ("Naziv društva", "Tehneo d.o.o. za proizvodnju i usluge"),
    ("Sjedište", "Ulica Ivana Mažuranića 25, 31220 Višnjevac, Hrvatska"),
    ("Sudski registar", "Upisano u sudski registar Trgovačkog suda u Osijeku"),
    ("MBS", "030268230"),
    ("OIB", "84386741609"),
    ("PDV identifikacijski broj", "HR84386741609"),
    ("Temeljni kapital", "2.654,46 €, uplaćen u cijelosti"),
    ("Direktorica", "Marina Balikić Dulić"),
    ("Prokurist", "Marko-Stjepan Balikić"),
])}
    </dl>

    <h2>Bankovni podaci</h2>
    <dl class="doc__table">
{rows([
    ("Banka", "Privredna banka Zagreb d.d."),
    ("Sjedište banke", "Radnička cesta 50, 10000 Zagreb"),
    ("IBAN", "HR16 2340 0091 1112 0972 8"),
])}
    </dl>

    <h2>Kontakt</h2>
    <dl class="doc__table">
{rows([
    ("E-pošta", '<a href="mailto:info@tehneo.hr">info@tehneo.hr</a>'),
    ("Web", '<a href="/">www.tehneo.hr</a>'),
])}
    </dl>

    <h2>Brendovi</h2>
    <p>QUL (<a href="https://qul.hr/" rel="noopener">qul.hr</a>) je brend društva Tehneo d.o.o. i nije zasebna pravna osoba. Za QUL vrijede podaci o društvu navedeni na ovoj stranici.</p>
"""

privacy_body = """    <p class="doc__meta">Vrijedi od 31. prosinca 2026.</p>

    <h2>1. Voditelj obrade</h2>
    <p>Voditelj obrade osobnih podataka je <strong>Tehneo d.o.o. za proizvodnju i usluge</strong>, Ulica Ivana Mažuranića 25, 31220 Višnjevac, OIB 84386741609. Ostali podaci o društvu navedeni su na stranici <a href="/pravni-podaci/">Pravni podaci</a>. Za sva pitanja o zaštiti podataka pišite nam na <a href="mailto:info@tehneo.hr">info@tehneo.hr</a>.</p>

    <h2>2. Koje podatke obrađujemo</h2>
    <p>Osobne podatke obrađujemo u dva slučaja.</p>
    <p><strong>Kada nam se sami javite e-poštom</strong>, primjerice na info@tehneo.hr ili drugu adresu na domeni tehneo.hr. Tada obrađujemo:</p>
    <ul>
      <li>ime i prezime te adresu e-pošte,</li>
      <li>naziv tvrtke, telefon i druge podatke koje sami navedete,</li>
      <li>sadržaj poruke i našu međusobnu prepisku.</li>
    </ul>
    <p><strong>Kada posjetite stranicu.</strong> Pružatelj smještaja stranice (Cloudflare) pri svakom posjetu automatski bilježi tehničke zapise pristupa potrebne za rad i sigurnost stranice, poput IP adrese, vremena pristupa, tražene adrese i vrste preglednika. Te zapise ne koristimo za praćenje ni profiliranje posjetitelja.</p>
    <p><strong>Statistika posjeta.</strong> Za statistiku posjeta koristimo Cloudflare Web Analytics. Bilježi samo zbirne podatke o posjetima: koju ste stranicu otvorili, s koje stranice ste došli, zemlju te vrstu uređaja, preglednika i operacijskog sustava, kao i podatke o brzini učitavanja stranice. Ne postavlja kolačiće, ne sprema podatke u vaš preglednik i posjetitelja ne prati između različitih web stranica, a podatke ne koristimo za prepoznavanje ni profiliranje posjetitelja. Pravna osnova je naš legitimni interes da razumijemo kako se stranica koristi (čl. 6. st. 1. t. (f) Opće uredbe o zaštiti podataka).</p>
    <p>Stranica nema obrazac za prijavu ni korisničke račune. Poveznice za kontakt samo otvaraju aplikaciju za e-poštu na vašem uređaju. Gumb za kopiranje adrese e-pošte radi isključivo u vašem pregledniku.</p>

    <h2 id="kolacici">3. Kolačići</h2>
    <p>Ova stranica <strong>ne postavlja kolačiće</strong> i ne sprema podatke u vaš preglednik. Statistika posjeta radi bez kolačića, a ne koristimo ni oglasne ni društvene kolačiće, pa vas ne tražimo privolu za njih. Ako to promijenimo, prije toga ćemo ažurirati ovu politiku i zatražiti privolu gdje je ona potrebna.</p>

    <h2>4. Svrha i pravna osnova</h2>
    <p>Podatke koristimo isključivo kako bismo:</p>
    <ul>
      <li>odgovorili na vaš upit i dogovorili eventualnu suradnju (radnje prije sklapanja ugovora, čl. 6. st. 1. t. (b) Opće uredbe o zaštiti podataka),</li>
      <li>vodili poslovnu prepisku i zaštitili svoja prava u slučaju spora (legitimni interes, čl. 6. st. 1. t. (f) Opće uredbe),</li>
      <li>osigurali rad i sigurnost stranice putem tehničkih zapisa pristupa (legitimni interes, čl. 6. st. 1. t. (f) Opće uredbe).</li>
    </ul>
    <p>Podatke ne prodajemo i ne koristimo za marketing bez vašeg izričitog pristanka.</p>

    <h2>5. Rok čuvanja</h2>
    <p>Podatke iz upita poslanih e-poštom čuvamo <strong>2 godine</strong> od posljednje komunikacije, a zatim ih brišemo. Ako iz upita nastane ugovor, podatke potrebne za izvršenje ugovora i računovodstvo čuvamo onoliko dugo koliko to propisuju zakoni.</p>
    <p>Tehničke zapise pristupa čuva pružatelj smještaja stranice u skladu sa svojim pravilima čuvanja zapisa.</p>

    <h2>6. Primatelji i izvršitelji obrade</h2>
    <p>Za primanje i slanje e-pošte te smještaj stranice koristimo pružatelje usluga koji podatke obrađuju u naše ime: Cloudflare (smještaj web stranice, tehnički zapisi pristupa, uključujući IP adresu, statistika posjeta i prosljeđivanje e-pošte), Google (poštanski sandučić) i Brevo (slanje e-pošte). Neki od njih podatke mogu obrađivati i izvan Europskog gospodarskog prostora, uz odgovarajuće zaštitne mjere propisane Općom uredbom, primjerice standardne ugovorne klauzule ili okvir EU-SAD za privatnost podataka.</p>
    <p>Fontovi, slike i ostali dijelovi stranice učitavaju se s istog poslužitelja kao i stranica, a ne s vanjskih servisa. Iznimka je skripta za statistiku posjeta, koja se učitava s Cloudflareove adrese static.cloudflareinsights.com.</p>
    <p>Poveznice na druge stranice, primjerice qul.hr, vode na stranice s vlastitim pravilima privatnosti.</p>

    <h2>7. Vaša prava</h2>
    <p>U skladu s Općom uredbom o zaštiti podataka imate pravo:</p>
    <ul>
      <li>na pristup svojim podacima i dobivanje njihove kopije,</li>
      <li>na ispravak netočnih podataka,</li>
      <li>na brisanje podataka („pravo na zaborav”),</li>
      <li>na ograničenje obrade,</li>
      <li>na prenosivost podataka,</li>
      <li>na prigovor obradi koja se temelji na legitimnom interesu.</li>
    </ul>
    <p>Zahtjev pošaljite na <a href="mailto:info@tehneo.hr">info@tehneo.hr</a>. Odgovorit ćemo bez odgode, a najkasnije u roku od mjesec dana.</p>

    <h2>8. Pritužba nadzornom tijelu</h2>
    <p>Ako smatrate da obrada vaših podataka nije u skladu s propisima, možete podnijeti pritužbu <strong>Agenciji za zaštitu osobnih podataka (AZOP)</strong>. Važeći kontaktni podaci Agencije objavljeni su na <a href="https://azop.hr" rel="noopener">azop.hr</a>.</p>

    <h2>9. Izmjene</h2>
    <p>Ovu politiku možemo povremeno ažurirati. Važeća verzija uvijek je objavljena na ovoj stranici, s datumom od kojeg vrijedi.</p>
"""

import os
os.makedirs(f"{ROOT}/pravni-podaci", exist_ok=True)
with open(f"{ROOT}/pravni-podaci/index.html", "w") as f:
    f.write(page("pravni-podaci", "Pravni podaci",
                 "Podaci o društvu Tehneo d.o.o.: sjedište, sudski registar, OIB, MBS, temeljni kapital, uprava i bankovni podaci.",
                 "Pravne informacije", "Pravni podaci", legal_body))
with open(f"{ROOT}/privatnost/index.html", "w") as f:
    f.write(page("privatnost", "Politika privatnosti",
                 "Politika privatnosti društva Tehneo d.o.o.: koje osobne podatke obrađujemo, zašto, koliko dugo ih čuvamo, kolačići i vaša prava.",
                 "Pravne informacije", "Politika privatnosti", privacy_body))
print("ok")
