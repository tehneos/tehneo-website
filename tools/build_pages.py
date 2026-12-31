"""Generate index.html (HR) and en/index.html (EN) from one template.
Usage (from the repo root): python3 -I tools/build_pages.py .
"""
import json, sys
from html import escape
from urllib.parse import quote

ROOT = sys.argv[1]

# Cache-busting: CSS/JS URLs carry a short hash of the file, so a visitor's cached
# stylesheet never pairs with newer HTML.
import hashlib as _hl, os as _os
def _ver(rel):
    with open(_os.path.join(ROOT, rel), "rb") as fh:
        return _hl.sha1(fh.read()).hexdigest()[:8]
CSS_V, JS_V = _ver("css/tehneo.css"), _ver("js/site.js")

# Partner programmes: one entry per logo, shown in order. Logos are shown as supplied
# (no recolouring, cropping, effects or links), each on a white tile with clear space.
PARTNERS = [
    dict(src="/assets/partners/intel-partner-builder-square-800.png", w=260, h=260,
         alt="Intel Partner – Builder",
         hr="Tehneo je član programa Intel® Partner Alliance.",
         en="Tehneo is a member of the Intel® Partner Alliance program."),
]

QUL = "https://qul.hr/"
QORE = "https://qore.hr/"

XMAS_SNOW = '<div class="hero__snow" aria-hidden="true"><i class="f" style="left:11.9%;width:11.3px;height:11.3px;opacity:0.40;animation-duration:13.5s;animation-delay:-9.2s;--dx:29px"></i><i class="d" style="left:60.1%;width:4.4px;height:4.4px;opacity:0.72;animation-duration:14.0s;animation-delay:-14.1s;--dx:4px"></i><i class="d" style="left:75.1%;width:4.5px;height:4.5px;opacity:0.41;animation-duration:14.3s;animation-delay:-4.3s;--dx:9px"></i><i class="d" style="left:45.0%;width:3.1px;height:3.1px;opacity:0.46;animation-duration:16.3s;animation-delay:-12.3s;--dx:14px"></i><i class="f" style="left:98.0%;width:10.5px;height:10.5px;opacity:0.61;animation-duration:17.4s;animation-delay:-14.5s;--dx:40px"></i><i class="d" style="left:34.0%;width:4.3px;height:4.3px;opacity:0.79;animation-duration:14.0s;animation-delay:-5.3s;--dx:-3px"></i><i class="d" style="left:57.7%;width:3.5px;height:3.5px;opacity:0.56;animation-duration:9.2s;animation-delay:-12.8s;--dx:-11px"></i><i class="d" style="left:58.6%;width:4.0px;height:4.0px;opacity:0.73;animation-duration:13.5s;animation-delay:-2.1s;--dx:1px"></i><i class="f" style="left:49.1%;width:12.9px;height:12.9px;opacity:0.81;animation-duration:17.3s;animation-delay:-4.7s;--dx:-6px"></i><i class="d" style="left:51.8%;width:4.3px;height:4.3px;opacity:0.37;animation-duration:9.2s;animation-delay:-4.0s;--dx:-30px"></i><i class="d" style="left:88.7%;width:3.1px;height:3.1px;opacity:0.59;animation-duration:9.9s;animation-delay:-11.2s;--dx:-2px"></i><i class="d" style="left:88.6%;width:5.0px;height:5.0px;opacity:0.81;animation-duration:14.6s;animation-delay:-8.2s;--dx:-2px"></i><i class="f" style="left:54.6%;width:13.0px;height:13.0px;opacity:0.75;animation-duration:14.0s;animation-delay:-12.1s;--dx:-15px"></i><i class="d" style="left:47.9%;width:2.6px;height:2.6px;opacity:0.48;animation-duration:17.0s;animation-delay:-7.8s;--dx:-16px"></i><i class="d" style="left:65.6%;width:4.8px;height:4.8px;opacity:0.59;animation-duration:14.4s;animation-delay:-8.2s;--dx:2px"></i><i class="d" style="left:26.0%;width:3.9px;height:3.9px;opacity:0.75;animation-duration:13.4s;animation-delay:-9.2s;--dx:26px"></i><i class="f" style="left:90.7%;width:14.1px;height:14.1px;opacity:0.40;animation-duration:16.5s;animation-delay:-5.7s;--dx:33px"></i><i class="d" style="left:78.5%;width:4.6px;height:4.6px;opacity:0.83;animation-duration:13.6s;animation-delay:-8.2s;--dx:37px"></i><i class="d" style="left:47.9%;width:4.4px;height:4.4px;opacity:0.40;animation-duration:9.6s;animation-delay:-4.8s;--dx:-0px"></i><i class="d" style="left:41.1%;width:4.8px;height:4.8px;opacity:0.64;animation-duration:13.0s;animation-delay:-0.3s;--dx:-40px"></i><i class="f" style="left:8.3%;width:15.7px;height:15.7px;opacity:0.73;animation-duration:16.1s;animation-delay:-4.5s;--dx:10px"></i><i class="d" style="left:66.8%;width:4.4px;height:4.4px;opacity:0.64;animation-duration:14.7s;animation-delay:-2.8s;--dx:-15px"></i><i class="d" style="left:95.0%;width:4.0px;height:4.0px;opacity:0.46;animation-duration:13.4s;animation-delay:-13.0s;--dx:-29px"></i><i class="d" style="left:95.8%;width:4.8px;height:4.8px;opacity:0.68;animation-duration:16.9s;animation-delay:-9.1s;--dx:-33px"></i><i class="f" style="left:78.3%;width:13.1px;height:13.1px;opacity:0.75;animation-duration:17.2s;animation-delay:-5.5s;--dx:-7px"></i><i class="d" style="left:19.7%;width:3.4px;height:3.4px;opacity:0.38;animation-duration:9.1s;animation-delay:-1.9s;--dx:31px"></i><i class="d" style="left:35.3%;width:3.3px;height:3.3px;opacity:0.51;animation-duration:15.9s;animation-delay:-0.5s;--dx:1px"></i><i class="d" style="left:32.6%;width:2.9px;height:2.9px;opacity:0.75;animation-duration:10.1s;animation-delay:-17.1s;--dx:6px"></i><i class="f" style="left:52.0%;width:10.4px;height:10.4px;opacity:0.69;animation-duration:12.9s;animation-delay:-6.1s;--dx:8px"></i><i class="d" style="left:39.9%;width:4.6px;height:4.6px;opacity:0.62;animation-duration:10.8s;animation-delay:-16.6s;--dx:-36px"></i><i class="d" style="left:45.2%;width:2.8px;height:2.8px;opacity:0.79;animation-duration:15.8s;animation-delay:-3.4s;--dx:17px"></i><i class="d" style="left:53.0%;width:4.6px;height:4.6px;opacity:0.43;animation-duration:16.1s;animation-delay:-9.3s;--dx:37px"></i><i class="f" style="left:39.0%;width:12.1px;height:12.1px;opacity:0.50;animation-duration:12.8s;animation-delay:-7.5s;--dx:-34px"></i><i class="d" style="left:26.3%;width:3.3px;height:3.3px;opacity:0.58;animation-duration:13.5s;animation-delay:-14.0s;--dx:-7px"></i><i class="d" style="left:48.2%;width:4.6px;height:4.6px;opacity:0.76;animation-duration:10.1s;animation-delay:-14.3s;--dx:24px"></i><i class="d" style="left:23.1%;width:4.5px;height:4.5px;opacity:0.55;animation-duration:17.6s;animation-delay:-15.8s;--dx:12px"></i><i class="f" style="left:84.9%;width:13.4px;height:13.4px;opacity:0.43;animation-duration:15.0s;animation-delay:-17.3s;--dx:-12px"></i><i class="d" style="left:57.2%;width:3.9px;height:3.9px;opacity:0.63;animation-duration:13.8s;animation-delay:-2.0s;--dx:17px"></i><i class="d" style="left:21.4%;width:3.2px;height:3.2px;opacity:0.40;animation-duration:11.7s;animation-delay:-4.8s;--dx:4px"></i><i class="d" style="left:95.5%;width:3.0px;height:3.0px;opacity:0.71;animation-duration:10.5s;animation-delay:-12.3s;--dx:21px"></i><i class="f" style="left:63.0%;width:11.9px;height:11.9px;opacity:0.50;animation-duration:13.6s;animation-delay:-5.0s;--dx:27px"></i><i class="d" style="left:26.1%;width:3.5px;height:3.5px;opacity:0.74;animation-duration:9.6s;animation-delay:-7.4s;--dx:32px"></i></div>'
# Christmas decoration: shown 24 Dec – 6 Jan (visitor's local date), or with ?xmas=1
XMAS_JS = "(function(){var d=new Date(),m=d.getMonth(),n=d.getDate();if(!((m===11&&n>=24)||(m===0&&n<=6)||/[?&]xmas=1/.test(location.search)))return;document.documentElement.classList.add('xmas');var f={'image/svg+xml':'favicon.svg'};document.querySelectorAll('link[rel~=icon],link[rel=apple-touch-icon]').forEach(function(l){l.href='/assets/xmas/'+(l.rel==='apple-touch-icon'?'apple-touch-icon.png':(f[l.type]||'favicon.ico'))})})();"
XMAS_SVG = """        <svg viewBox="50 50 320 395" class="circuit tree" aria-hidden="true">
          <path class="trace" d="M210 84 V430" />
          <path class="trace" d="M210 140 L180 170 H150" />
          <path class="trace" d="M210 140 L240 170 H270" />
          <path class="trace" d="M210 205 L170 245 H110" />
          <path class="trace" d="M210 205 L250 245 H310" />
          <path class="trace" d="M210 270 L160 320 H70" />
          <path class="trace" d="M210 270 L260 320 H350" />
          <path class="trace" d="M210 335 L150 395 H30" />
          <path class="trace" d="M210 335 L270 395 H390" />
          <path class="trace" d="M150 430 H270" />
          <circle class="dot" cx="150" cy="430" r="5" /><circle class="dot" cx="270" cy="430" r="5" />
          <circle class="led" cx="150" cy="170" r="7" style="animation-delay:2.00s" />
          <circle class="led" cx="270" cy="170" r="7" style="animation-delay:2.37s" />
          <circle class="led" cx="110" cy="245" r="7" style="animation-delay:2.74s" />
          <circle class="led" cx="140" cy="245" r="7" style="animation-delay:3.11s" />
          <circle class="led" cx="310" cy="245" r="7" style="animation-delay:3.48s" />
          <circle class="led" cx="280" cy="245" r="7" style="animation-delay:3.85s" />
          <circle class="led" cx="70" cy="320" r="7" style="animation-delay:4.22s" />
          <circle class="led" cx="115" cy="320" r="7" style="animation-delay:2.19s" />
          <circle class="led" cx="350" cy="320" r="7" style="animation-delay:2.56s" />
          <circle class="led" cx="305" cy="320" r="7" style="animation-delay:2.93s" />
          <circle class="led" cx="30" cy="395" r="7" style="animation-delay:3.30s" />
          <circle class="led" cx="90" cy="395" r="7" style="animation-delay:3.67s" />
          <circle class="led" cx="390" cy="395" r="7" style="animation-delay:4.04s" />
          <circle class="led" cx="330" cy="395" r="7" style="animation-delay:2.01s" />
          <circle class="dot dot--origin" cx="210" cy="70" r="13.6" />
        </svg>"""

def mail(subject):
    return "mailto:info@tehneo.hr?subject=" + quote(subject)

L = {
 "hr": dict(
  lang="hr", path="/", other="/en/", locale="hr_HR",
  title="TEHNEO | Računalni sustavi, infrastruktura i softver", locale_alt="en_GB",
  og_alt="Logotip TEHNEO s natpisom Technology & Engineering",
  qul_desc="QUL je tehnološki brend tvrtke TEHNEO posvećen razvoju privatne računalne infrastrukture.",
  desc="TEHNEO je neovisna hrvatska tehnološka tvrtka iz Osijeka koja razvija vlastite proizvode, računalne sustave, privatne servere i softverska rješenja.",
  og_desc="Računalni sustavi, privatna infrastruktura i softver. Upoznajte TEHNEO, neovisnu tehnološku tvrtku iz Hrvatske.",
  slogan="Tehnologija sa svrhom.",
  skip="Preskoči na sadržaj", home="TEHNEO — naslovnica", menu="Izbornik",
  nav_main="Glavna navigacija", nav_foot="Navigacija u podnožju",
  nav=["Područja poslovanja", "QUL", "O nama", "Kontakt"],
  xmas="Sretan Božić<br>i sretna<br>nova 2027.",
  hero_lead="Računalni sustavi, privatna infrastruktura i softver projektirani za pouzdanost, prilagodljivost i dugoročnu održivost.",
  hero_btn=["Razgovarajmo o suradnji ↗", "Istražite naša područja ↘"], hero_subject="Poslovna suradnja",
  outcomes=["Dijagnostika, testiranje i popravak računala i elektronike, sastavljanje računala po mjeri te nabava i konfiguracija opreme.",
            "Kućni i poslovni serveri, pohrana i sigurnosne kopije podataka, kroz vlastiti brend QUL.",
            "Razvoj softvera, povezivanje sustava i automatizacija poslovnih procesa."],
  projects_label="Projekti i razvoj", projects_h="Od ideje do funkcionalnog sustava.",
  projects_lead="Prototipovi i vlastiti razvojni projekti na kojima gradimo i provjeravamo svoje znanje.",
  photo_soon="Fotografija · uskoro",
  projects=[("QUL Home Server", "Prototip", "Prototip kućnog poslužitelja za pohranu, sigurnosne kopije i lokalnu umjetnu inteligenciju, razvijen za brend QUL."),
            ("Dijagnostika hardvera", "Radionica", "Vlastita radna stanica za dijagnostiku elektronike i testiranje računalnih komponenti prije ugradnje."),
            ("Nadzor sunčane elektrane", "Vlastiti sustav", "Vlastiti sustav za praćenje proizvodnje i automatizaciju sunčane elektrane.")],
  values_label="Na čemu gradimo",
  areas_idx="Područja poslovanja", areas_h="Područja poslovanja",
  areas_lead="Hardver, privatna infrastruktura i softver po mjeri.",
  areas=[
   ("Računalstvo i elektronika",
    "Projektiramo i sastavljamo računalne sustave, dijagnosticiramo kvarove i popravljamo elektroniku na razini komponenti. Naše iskustvo s hardverom omogućuje nam razumijevanje uređaja tijekom cijelog njihova životnog ciklusa.",
    ["Dijagnostika i popravak računala i elektronike",
     "Projektiranje i sastavljanje specijaliziranih računala", "Radne stanice i računalni sustavi po mjeri",
     "Obnova opreme i distribucija komponenti"]),
   ("Privatna infrastruktura",
    "Kroz vlastiti brend QUL razvijamo rješenja koja kućanstvima i tvrtkama omogućuju upravljanje vlastitim podacima, aplikacijama i računalnim resursima.",
    ["Privatni računalni oblaci", "Kućni i poslovni poslužitelji", "Sustavi za pohranu i sigurnosne kopije podataka",
     "Lokalna AI infrastruktura"]),
   ("Digitalne tehnologije",
    "Razvijamo softver, podatkovne platforme i aplikacijska sučelja koja povezuju uređaje, podatke i poslovne sustave.",
    ["Razvoj softvera i integracija sustava", "Automatizacija poslovnih i tehničkih procesa",
     "Podatkovne platforme i analitika", "Umjetna inteligencija"]),
  ],
  service=("Servis računala i elektronike", "Upit za servis"),
  cta_qul="Upoznajte QUL", cta_project=("Razgovarajmo o projektu", "Tehnološki projekti"),
  brands_label="Vlastiti brendovi", qore_tag="Tehnološka platforma za računala, hardver i gaming.", soon="Uskoro", qul_tag="Vaši podaci. Vaša infrastruktura. Vaša pravila.",
  qul_p=["QUL je tehnološki brend tvrtke TEHNEO posvećen razvoju privatne računalne infrastrukture.",
         "Razvijamo uređaje i aplikacije za pohranu podataka, sigurnosne kopije, privatni oblak i lokalnu umjetnu inteligenciju. Cilj nam je omogućiti korisnicima veću kontrolu nad vlastitim digitalnim okruženjem i smanjiti ovisnost o vanjskim cloud servisima."],
  qul_alt="QUL kućni poslužitelj, konceptualni prikaz", qul_caption="Koncept proizvoda · U razvoju", qul_note="Prva generacija QUL uređaja trenutačno je u razvoju. Otvoreni smo za tehničke upite i razgovore s potencijalnim korisnicima i poslovnim partnerima.", qul_btn="Istražite QUL", qul_ask=("Pošaljite tehnički upit", "QUL – tehnički upit"),
  about_idx="O tvrtki TEHNEO", about_h="O tvrtki TEHNEO",
  about_p=["Tehneo je tehnološka tvrtka osnovana 2022. godine u Osijeku, usmjerena na računalni hardver, elektroniku i razvoj softverskih rješenja.",
           "Naš rad obuhvaća dijagnostiku i testiranje hardvera, razvoj privatne računalne infrastrukture te vlastite tehnološke projekte, među kojima je i brend QUL."],
  place="Osijek, Hrvatska",
  values_idx="03 — Temeljne vrijednosti", values_h="Na čemu gradimo.",
  values=[("Tehnološka neovisnost", "Razvijamo vlastita znanja, proizvode i kompetencije kako bismo zadržali slobodu izbora tehnologija i smjera razvoja."),
          ("Inženjerska preciznost", "Tehničke odluke temeljimo na mjerenjima, testiranju i provjerljivim rezultatima. Jednaku pažnju posvećujemo pojedinačnoj komponenti i cjelovitom sustavu."),
          ("Kontrola nad podacima", "Vjerujemo da korisnici trebaju imati mogućnost odlučivati gdje se njihovi podaci pohranjuju, kako se obrađuju i tko im može pristupiti."),
          ("Dugoročna održivost", "Projektiramo sustave koje je moguće održavati, popravljati i nadograđivati. Razmišljamo o njihovoj uporabnoj vrijednosti tijekom cijelog životnog ciklusa.")],
  partners_h="Partnerski programi",
  partners_tm="Intel i Intelov logotip žigovi su tvrtke Intel Corporation ili njezinih podružnica.",
  contact_idx="Kontakt", contact_h="Razgovarajmo o tehnologiji.",
  contact_lead="Javite nam se za poslovnu suradnju, razvoj proizvoda, distribuciju ili zajednički tehnološki projekt.",
  copy="Kopiraj adresu e-pošte", copied="Adresa je kopirana",
  topics_hint="Odaberite temu upita:", contact_btn="Razgovarajmo o suradnji",
  topics=["Poslovna partnerstva", "Tehnološki projekti", "Nabava opreme", "Distribucija i dobavljači", "Infrastrukturna rješenja", "Opći upiti"],
  foot_line="Neovisna tehnološka tvrtka iz Hrvatske.",
  cols=["Poslovanje", "Tvrtka", "Kontakt"],
  col_company=["O nama", "Temeljne vrijednosti", "Naši brendovi", "Kontakt"],
  privacy_h="Pravila privatnosti",
  privacy=["Ova stranica ne koristi analitičke ni oglasne kolačiće.",
           "Poveznice za kontakt otvaraju aplikaciju za e-poštu. Ako nam pošaljete upit, Tehneo d.o.o. koristi vašu adresu e-pošte i sadržaj poruke radi obrade upita i odgovora na njega.",
           "Za pitanja o obradi osobnih podataka te zahtjeve za pristup, ispravak ili brisanje podataka obratite nam se na info@tehneo.hr."],
  privacy_link="Cijela politika privatnosti ↗",
  legal_h="Pravne informacije",
  legal=[("Naziv društva", "Tehneo d.o.o. za proizvodnju i usluge"),
         ("Registrirano sjedište", "Ulica Ivana Mažuranića 25, 31220 Višnjevac, Hrvatska"),
         ("OIB", "84386741609"), ("MBS", "030268230"),
         ("Nadležni sud", "Trgovački sud u Osijeku"),
         ("Temeljni kapital", "2.654,46 € (uplaćen u cijelosti)"),
         ("E-pošta", "info@tehneo.hr")],
  rights="Tehneo d.o.o. Sva prava pridržana.",
  legal_nav="Pravne poveznice",
  legal_links=[("#nit","O nama"),("/insights/","Insights"),("#kontakt","Kontakt"),("/pravni-podaci/","Pravni podaci"),("/privatnost/","Politika privatnosti"),("/privatnost/#kolacici","Kolačići")],
 ),
 "en": dict(
  lang="en", path="/en/", other="/", locale="en_GB",
  title="TEHNEO | Computing, IT Infrastructure & Software", locale_alt="hr_HR",
  og_alt="TEHNEO logo with the tagline Technology & Engineering",
  qul_desc="QUL is a TEHNEO technology brand dedicated to private computing infrastructure.",
  desc="TEHNEO is an independent Croatian technology company from Osijek that develops its own products, computer systems, private servers and software solutions.",
  og_desc="Computer systems, private infrastructure and software. Meet TEHNEO, an independent technology company from Croatia.",
  slogan="Technology with purpose.",
  skip="Skip to content", home="TEHNEO — home", menu="Menu",
  nav_main="Main navigation", nav_foot="Footer navigation",
  nav=["Business areas", "QUL", "About us", "Contact"],
  xmas="Merry Christmas<br>and a happy<br>2027.",
  hero_lead="Computer systems, private infrastructure and software engineered for reliability, adaptability and long-term sustainability.",
  hero_btn=["Let’s work together ↗", "Explore our areas ↘"], hero_subject="Business partnership",
  outcomes=["Diagnostics, testing and repair of computers and electronics, custom-built PCs, and equipment sourcing and configuration.",
            "Home and business servers, data storage and backups, through our own brand QUL.",
            "Software development, systems integration and business process automation."],
  projects_label="Projects and development", projects_h="From idea to working system.",
  projects_lead="Prototypes and in-house development projects where we build and test our expertise.",
  photo_soon="Photo · coming soon",
  projects=[("QUL Home Server", "Prototype", "A prototype home server for storage, backup and local artificial intelligence, developed for the QUL brand."),
            ("Hardware diagnostics", "Workshop", "Our own workstation for diagnosing electronics and testing computer components before they are installed."),
            ("Solar plant monitoring", "In-house system", "Our own system for monitoring production and automating a solar power plant.")],
  values_label="What we build on",
  areas_idx="Business areas", areas_h="Business areas",
  areas_lead="Hardware, private infrastructure and custom software.",
  areas=[
   ("Computing and electronics",
    "We design and build computer systems, diagnose faults and repair electronics down to component level. Our hardware experience lets us understand devices across their entire life cycle.",
    ["Diagnostics and repair of computers and electronics",
     "Design and assembly of specialised computers", "Custom workstations and computer systems",
     "Equipment refurbishment and component distribution"]),
   ("Private infrastructure",
    "Through our own brand QUL, we develop solutions that let households and businesses manage their own data, applications and computing resources.",
    ["Private computing clouds", "Home and business servers", "Data storage and backup systems",
     "Local AI infrastructure"]),
   ("Digital technologies",
    "We develop software, data platforms and application interfaces that connect devices, data and business systems.",
    ["Software development and systems integration", "Business and technical process automation",
     "Data platforms and analytics", "Artificial intelligence"]),
  ],
  service=("Computer and electronics service", "Service enquiry"),
  cta_qul="Meet QUL", cta_project=("Let’s talk about your project", "Technology projects"),
  brands_label="Our own brands", qore_tag="Technology platform for computers, hardware and gaming.", soon="Coming soon", qul_tag="Your data. Your infrastructure. Your rules.",
  qul_p=["QUL is a TEHNEO technology brand dedicated to private computing infrastructure.",
         "We develop devices and applications for data storage, backup, private cloud and local artificial intelligence. Our goal is to give users more control over their own digital environment and to reduce their dependence on external cloud services."],
  qul_alt="QUL home server, concept render", qul_caption="Product concept · In development", qul_note="The first generation of QUL devices is currently in development. We welcome technical enquiries and conversations with prospective users and business partners.", qul_btn="Explore QUL", qul_ask=("Send a technical enquiry", "QUL – technical enquiry"),
  about_idx="About TEHNEO", about_h="About TEHNEO",
  about_p=["Tehneo is a technology company founded in Osijek, Croatia, in 2022, focused on computer hardware, electronics and software development.",
           "Our work covers hardware diagnostics and testing, private computing infrastructure and our own technology projects, including the QUL brand."],
  place="Osijek, Croatia",
  values_idx="03 — Core values", values_h="What we build on.",
  values=[("Technological independence", "We develop our own knowledge, products and capabilities to keep the freedom to choose our technologies and the direction of our development."),
          ("Engineering precision", "We base technical decisions on measurements, testing and verifiable results. We give the same attention to a single component as to the complete system."),
          ("Control over data", "We believe users should be able to decide where their data is stored, how it is processed and who can access it."),
          ("Long-term sustainability", "We design systems that can be maintained, repaired and upgraded, and we consider their practical value across their entire life cycle.")],
  partners_h="Partner programmes",
  partners_tm="Intel and the Intel logo are trademarks of Intel Corporation or its subsidiaries.",
  contact_idx="Contact", contact_h="Let’s talk technology.",
  contact_lead="Get in touch about business partnerships, product development, distribution or joint technology projects.",
  copy="Copy email address", copied="Address copied",
  topics_hint="Choose a topic:", contact_btn="Let’s work together",
  topics=["Business partnerships", "Technology projects", "Equipment procurement", "Distribution and suppliers", "Infrastructure solutions", "General enquiries"],
  foot_line="An independent technology company from Croatia.",
  cols=["Business", "Company", "Contact"],
  col_company=["About us", "Core values", "Our brands", "Contact"],
  privacy_h="Privacy policy",
  privacy=["This website does not use analytics or advertising cookies.",
           "Contact links open your email application. If you send us an enquiry, Tehneo d.o.o. uses your email address and the content of your message to process and answer it.",
           "For questions about the processing of personal data, or requests for access, correction or deletion, contact us at info@tehneo.hr."],
  privacy_link="Full privacy policy (in Croatian) ↗",
  legal_h="Legal information",
  legal=[("Company name", "Tehneo d.o.o. za proizvodnju i usluge"),
         ("Registered office", "Ulica Ivana Mažuranića 25, 31220 Višnjevac, Croatia"),
         ("OIB (tax number)", "84386741609"), ("MBS (registration number)", "030268230"),
         ("Court of registration", "Commercial Court in Osijek"),
         ("Share capital", "€2,654.46 (fully paid up)"),
         ("Email", "info@tehneo.hr")],
  rights="Tehneo d.o.o. All rights reserved.",
  legal_nav="Legal links",
  legal_links=[("#nit","About us"),("/insights/","Insights (HR)"),("#kontakt","Contact"),("/pravni-podaci/","Company information (HR)"),("/privatnost/","Privacy policy (HR)"),("/privatnost/#kolacici","Cookies (HR)")],
 ),
}

def e(s): return escape(s, quote=True)

def arrow_split(s):
    """'Text ↗' -> ('Text', '↗')"""
    if s[-1] in "↗↘" and s[-2] == " ":
        return s[:-2], s[-1]
    return s, ""

def page(t):
    hr = t["lang"] == "hr"
    partners_html = "\n".join(
        '        <li class="partner">\n'
        f'          <div class="partner__logo"><img src="{p["src"]}" alt="{e(p["alt"])}" width="{p["w"]}" height="{p["h"]}" loading="lazy" decoding="async"></div>\n'
        f'          <p class="partner__text">{e(p["hr" if hr else "en"])}</p>\n'
        '        </li>' for p in PARTNERS)
    site = "https://www.tehneo.hr"
    ld = {"@context": "https://schema.org", "@graph": [
        {"@type": "Organization", "@id": f"{site}/#organization",
         "name": "TEHNEO", "legalName": "Tehneo d.o.o. za proizvodnju i usluge", "url": f"{site}/", "foundingDate": "2022",
         "logo": {"@type": "ImageObject", "@id": f"{site}/#logo", "url": f"{site}/android-chrome-512.png", "width": 512, "height": 512},
         "slogan": t["slogan"], "email": "info@tehneo.hr", "taxID": "84386741609", "vatID": "HR84386741609",
         "address": {"@type": "PostalAddress", "addressLocality": "Osijek", "addressRegion": "Osječko-baranjska županija", "addressCountry": "HR"},
         "brand": [{"@id": f"{site}/#qul"}, {"@id": f"{site}/#qore"}],
         "knowsAbout": [a[0] for a in t["areas"]]},
        {"@type": "Brand", "@id": f"{site}/#qul", "name": "QUL", "url": QUL, "slogan": "Keep it QUL.", "description": t["qul_desc"]},
        {"@type": "Brand", "@id": f"{site}/#qore", "name": "QORE", "url": QORE, "description": t["qore_tag"]},
        {"@type": "WebSite", "@id": f"{site}/#website", "url": f"{site}/", "name": "TEHNEO", "inLanguage": ["hr", "en"],
         "publisher": {"@id": f"{site}/#organization"}},
        {"@type": "WebPage", "@id": f"{site}{t['path']}#webpage", "url": f"{site}{t['path']}", "name": t["title"], "description": t["desc"],
         "inLanguage": t["lang"], "isPartOf": {"@id": f"{site}/#website"}, "about": {"@id": f"{site}/#organization"},
         "primaryImageOfPage": {"@type": "ImageObject", "url": f"{site}/assets/og-image.png", "width": 1200, "height": 630}},
    ]}
    nav = t["nav"]
    links = ["#podrucja", "#nit", "#vrijednosti", "#kontakt"]
    cur = ' aria-current="page"'
    c_hr, c_en = (cur, "") if hr else ("", cur)
    lang_sw = (f'<span class="lang label"><a href="/" lang="hr" hreflang="hr"{c_hr}>HR</a> / '
               f'<a href="/en/" lang="en" hreflang="en"{c_en}>EN</a></span>')
    photos = ["hardware", "servers", "software"]

    areas = []
    for i, ((h, lead, items), outcome) in enumerate(zip(t["areas"], t["outcomes"])):
        no = f"0{i+1}"
        brand = ' <span class="area__brand">QUL</span>' if i == 1 else ""
        lis = "\n".join(f"            <li>{e(x)}</li>" for x in items)
        if i == 0:
            cta = (f'<a class="service" href="{e(mail(t["service"][1]))}">\n'
                   f'            <img src="/assets/logo/tehneo-mark-servis.svg" alt="" width="28" height="28">\n'
                   f'            <span>{e(t["service"][0])}</span><span aria-hidden="true">↗</span>\n          </a>')
        elif i == 1:
            cta = (f'<a class="service service--plain service--qul" href="{QUL}" target="_blank" rel="noopener">'
                   f'<span>{e(t["cta_qul"])}</span><span aria-hidden="true">↗</span></a>')
        else:
            cta = (f'<a class="service service--plain" href="{e(mail(t["cta_project"][1]))}">'
                   f'<span>{e(t["cta_project"][0])}</span><span aria-hidden="true">↗</span></a>')
        areas.append(f"""        <article class="area reveal">
          <div class="area__photo"><img src="/assets/img/{photos[i]}.webp" srcset="/assets/img/{photos[i]}-400.webp 400w, /assets/img/{photos[i]}.webp 618w" sizes="(max-width: 960px) 100vw, 380px" alt="" width="618" height="618" loading="lazy" decoding="async"></div>
          {('<p class="label area__no">' + brand.strip() + '</p>') if brand else ''}
          <h3>{e(h)}</h3>
          <p class="area__lead area__value">{e(outcome)}</p>
          {cta}
        </article>""")

    values_list = "".join(f"<li>{e(h)}</li>" for h, _ in t["values"])
    projects = "\n".join(
        f'''        <article class="project reveal">
          <div class="project__photo"><span class="todo">{e(t["photo_soon"])}</span></div>
          <p class="label project__tag">{e(tag)}</p>
          <h3>{e(h)}</h3>
          <p>{e(d)}</p>
        </article>''' for h, tag, d in t["projects"])
    values = "\n".join(
        f'        <div class="value reveal"><p class="label value__no">0{i+1}</p><h3>{e(h)}</h3><p>{e(p)}</p></div>'
        for i, (h, p) in enumerate(t["values"]))
    topics = "\n".join(
        f'          <li><a href="{e(mail(x))}">{e(x)}<span aria-hidden="true">↗</span></a></li>' for x in t["topics"])
    about = "\n".join(f"          <p>{e(p)}</p>" for p in t["about_p"])
    qul_p = "\n".join(f"          <p>{e(p)}</p>" for p in t["qul_p"])
    privacy = "\n".join(f"        <p>{e(p)}</p>" for p in t["privacy"])
    legal = "\n".join(f"          <div><dt>{e(k)}</dt><dd>{e(v)}</dd></div>" for k, v in t["legal"])
    col_bus = "".join(f'<li><a href="#podrucja">{e(a[0])}</a></li>' for a in t["areas"]) + \
        f'<li><a href="{QUL}" target="_blank" rel="noopener">QUL ↗</a></li>' + \
        f'<li>QORE <span class="soon">{e(t["soon"])}</span></li>'
    col_co = "".join(f'<li><a href="{h}">{e(x)}</a></li>' for h, x in zip(["#nit", "#vrijednosti", "#brendovi", "#kontakt"], t["col_company"]))
    legal_links = ''.join(f'<a href="{h}"' + (' hreflang="hr"' if h.startswith('/') and not hr else '') + f'>{e(x)}</a>' for h, x in t['legal_links'])
    b1, a1 = arrow_split(t["hero_btn"][0]); b2, a2 = arrow_split(t["hero_btn"][1])

    return f"""<!doctype html>
<html lang="{t['lang']}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{e(t['title'])}</title>
<meta name="description" content="{e(t['desc'])}">
<link rel="canonical" href="https://www.tehneo.hr{t['path']}">
<link rel="alternate" hreflang="hr" href="https://www.tehneo.hr/">
<link rel="alternate" hreflang="en" href="https://www.tehneo.hr/en/">
<link rel="alternate" hreflang="x-default" href="https://www.tehneo.hr/">

<link rel="icon" href="/favicon.ico" sizes="any">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<link rel="manifest" href="/site.webmanifest">
<meta name="theme-color" content="#1C2023">

<meta property="og:type" content="website">
<meta property="og:locale" content="{t['locale']}">
<meta property="og:locale:alternate" content="{t['locale_alt']}">
<meta property="og:site_name" content="TEHNEO">
<meta property="og:url" content="https://www.tehneo.hr{t['path']}">
<meta property="og:title" content="{e(t['title'])}">
<meta property="og:description" content="{e(t['og_desc'])}">
<meta property="og:image" content="https://www.tehneo.hr/assets/og-image.png">
<meta property="og:image:type" content="image/png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{e(t['og_alt'])}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{e(t['title'])}">
<meta name="twitter:description" content="{e(t['og_desc'])}">
<meta name="twitter:image" content="https://www.tehneo.hr/assets/og-image.png">
<meta name="twitter:image:alt" content="{e(t['og_alt'])}">

<link rel="preload" href="/assets/img/hero.webp" as="image" type="image/webp">
<link rel="preload" href="/assets/fonts/manrope.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/css/tehneo.css?v={CSS_V}">
<script src="/js/site.js?v={JS_V}" defer></script>
<script>window.va = window.va || function () {{ (window.vaq = window.vaq || []).push(arguments); }};</script>
<script defer src="/_vercel/insights/script.js"></script>
<script>{XMAS_JS}</script>

<script type="application/ld+json">
{json.dumps(ld, ensure_ascii=False, indent=2)}
</script>
</head>
<body>

<a class="skip" href="#sadrzaj">{e(t['skip'])}</a>

<header class="top" id="top">
  <div class="wrap top__in">
    <a class="top__brand" href="{t['path']}" aria-label="{e(t['home'])}">
      <img class="logo-std" src="/assets/logo/tehneo-horizontal-notagline-color-on-dark.svg" alt="TEHNEO" width="177" height="50">
      <img class="logo-xmas" src="/assets/xmas/logo-on-dark.svg" alt="TEHNEO" width="177" height="50">
    </a>
    <button class="top__toggle" aria-expanded="false" aria-controls="nav" aria-label="{e(t['menu'])}"><i></i><i></i></button>
    <nav class="top__nav" id="nav" aria-label="{e(t['nav_main'])}">
      <a href="#podrucja">{e(nav[0])}</a>
      <a href="#brendovi">{e(nav[1])}</a>
      <a href="#nit">{e(nav[2])}</a>
      <a href="/insights/"{' hreflang="hr"' if not hr else ''}>Insights</a>
      <a href="#kontakt" class="top__cta">{e(nav[3])}</a>
      {lang_sw}
    </nav>
  </div>
</header>

<main id="sadrzaj">

  <!-- Hero -->
  <section class="hero dark">
    {XMAS_SNOW}
    <div class="wrap hero__grid">
      <div class="hero__copy">
        <h1 class="hero__logo"><img src="/assets/logo/tehneo-horizontal-notagline-color-on-dark.svg" alt="TEHNEO" width="177" height="50" fetchpriority="high"></h1>
        <p class="hero__lead">{e(t['hero_lead'])}</p>
        <div class="hero__actions">
          <a class="btn btn--ghost" href="#podrucja">{e(b2)} <span aria-hidden="true">{a2}</span></a>
        </div>
      </div>

      <!-- The T mark's stem continues as a bus that feeds the three areas -->
      <div class="hero__diagram hero__xmas">
{XMAS_SVG}
        <p class="hero__greet">{t['xmas']}</p>
      </div>
      <figure class="hero__diagram hero__plain" aria-hidden="true">
        <svg viewBox="0 0 420 520" class="circuit">
          <g class="circuit__mark">
            <path d="M111 266 V77 H10 V10 H280 V77 H178 V248" transform="translate(70 0) scale(.62)" />
          </g>
          <path class="trace" d="M180 165 V300" />
          <path class="trace" d="M180 300 H60 V380" />
          <path class="trace" d="M180 300 V440" />
          <path class="trace" d="M180 300 H300 V380" />
          <circle class="dot dot--origin" cx="180" cy="165" r="13.6" />
          <circle class="dot" cx="180" cy="300" r="5" />
          <g class="node-l"><circle cx="60" cy="380" r="9"/><text x="60" y="412">01 HW</text></g>
          <g class="node-l"><circle cx="180" cy="440" r="9"/><text x="180" y="472">02 QUL</text></g>
          <g class="node-l"><circle cx="300" cy="380" r="9"/><text x="300" y="412">03 DIGITAL</text></g>
        </svg>
      </figure>
    </div>
  </section>

  <!-- Areas -->
  <section class="areas paper" id="podrucja">
    <div class="wrap">
      <header class="head">
        <h2>{e(t['areas_h'])}</h2>
        <p class="head__lead">{e(t['areas_lead'])}</p>
      </header>

      <div class="areas__grid">
{chr(10).join(areas)}
      </div>

    </div>
  </section>

  <!-- QUL -->
  <section class="brands paper" id="brendovi-sekcija">
    <div class="wrap">
      <aside class="brand brand--qul reveal" id="brendovi" aria-labelledby="qul-title">
        <figure class="brand__media"><img src="/assets/qul/qul-night.webp" srcset="/assets/qul/qul-night-560.webp 560w, /assets/qul/qul-night.webp 800w" sizes="(max-width: 960px) 100vw, 545px" alt="{e(t['qul_alt'])}" width="800" height="1080" loading="lazy" decoding="async"><figcaption class="label">{e(t['qul_caption'])}</figcaption></figure>
        <div class="brand__copy">
          <p class="label brand__label">{e(t['brands_label'])}</p>
          <img class="brand__logo" src="/assets/qul/qul-logo-white.svg" alt="QUL" width="216" height="83">
          <h2 class="brand__title" id="qul-title">Keep it QUL.</h2>
          <p class="brand__tag">{e(t['qul_tag'])}</p>
{qul_p}
          <p class="brand__note"><span class="node"></span>{e(t['qul_note'])}</p>
          <div class="brand__actions">
            <a class="btn btn--qul" href="{QUL}" target="_blank" rel="noopener">{e(t['qul_btn'])} <span aria-hidden="true">↗</span></a>
            <a class="btn btn--ghost" href="{e(mail(t['qul_ask'][1]))}">{e(t['qul_ask'][0])} <span aria-hidden="true">↗</span></a>
          </div>
        </div>
      </aside>
      <aside class="brand-mini reveal" aria-labelledby="qore-title">
        <p class="brand-mini__name" id="qore-title"><img src="/assets/qore/qore-wordmark-primary.svg" alt="QORE" width="124" height="56" loading="lazy" decoding="async"></p>
        <p class="brand-mini__tag">{e(t['qore_tag'])}</p>
        <span class="brand-mini__url">qore.hr</span>
        <span class="soon">{e(t['soon'])}</span>
      </aside>
    </div>
  </section>

  <!-- About -->
  <section class="thread dark" id="nit">
    <div class="wrap">
      <header class="head">
        <h2>{e(t['about_h'])}</h2>
      </header>
      <div class="about">
        <div class="about__body">
{about}
        </div>
        <div class="about__side">
          <p class="label">{e(t['values_label'])}</p>
          <ul class="about__values">{values_list}</ul>
          <p class="label about__place"><span class="node"></span>{e(t['place'])}</p>
        </div>
      </div>
    </div>
  </section>

  <!-- Contact -->
  <section class="contact paper" id="kontakt">
    <div class="wrap contact__grid">
      <div>
        <p class="label head__idx">{e(t['contact_idx'])}</p>
        <h2>{e(t['contact_h'])}</h2>
        <p class="head__lead">{e(t['contact_lead'])}</p>
        <div class="mailrow">
          <a class="contact__mail" href="mailto:info@tehneo.hr">info@tehneo.hr</a>
          <button class="copy" type="button" data-copy="info@tehneo.hr" data-done="{e(t['copied'])}" hidden>
            <span aria-hidden="true">⧉</span><span class="copy__text">{e(t['copy'])}</span>
          </button>
        </div>
        <p class="label topics__hint">{e(t['topics_hint'])}</p>
        <ul class="topics topics--chips">
{topics}
        </ul>
      </div>
    </div>
  </section>

  <!-- Partner programmes -->
  <section class="partners paper" id="partneri" aria-labelledby="partneri-h">
    <div class="wrap">
      <header class="head">
        <h2 id="partneri-h">{e(t['partners_h'])}</h2>
      </header>
      <ul class="partners__list">
{partners_html}
      </ul>
      <p class="partners__tm">{e(t['partners_tm'])}</p>
    </div>
  </section>

</main>

<footer class="legal dark">
  <div class="wrap legal__top">
    <div class="legal__id">
      <a href="{t['path']}" aria-label="TEHNEO"><img src="/assets/logo/tehneo-horizontal-notagline-color-on-dark.svg" alt="TEHNEO" width="177" height="50" class="legal__logo"></a>
      <p class="label">Technology &amp; Engineering</p>
      <p>{e(t['foot_line'])}</p>
      <p class="legal__slogan">{e(t['slogan'])}</p>
    </div>
    <nav class="legal__cols" aria-label="{e(t['nav_foot'])}">
      <div><p class="label">{e(t['cols'][0])}</p><ul>{col_bus}</ul></div>
      <div><p class="label">{e(t['cols'][2])}</p><ul><li>Tehneo d.o.o.</li><li>{e(t['place'])}</li><li><a href="mailto:info@tehneo.hr">info@tehneo.hr</a></li><li>{lang_sw}</li></ul></div>
    </nav>
  </div>
  <div class="wrap legal__bar">
    <span class="label">© <span data-year>2026</span> Tehneo d.o.o.</span>
    <nav class="legal__links" aria-label="{e(t['legal_nav'])}">{legal_links}</nav>
    {lang_sw}
  </div>
</footer>

</body>
</html>
"""

for k, out in [("hr", "index.html"), ("en", "en/index.html")]:
    with open(f"{ROOT}/{out}", "w") as f:
        f.write(page(L[k]))
print("ok")
