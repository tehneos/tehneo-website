# Qore (qore.hr), pregled

Platforma koja pomaže odlučiti što kupiti, nadograditi ili popraviti: vodiči, cijene hardvera, testiranja i usluge. Servis pokriva samo računala, laptope i njihove dijelove. Obični HTML, CSS i JavaScript, bez builda.
Vercel projekt: `qore-servis` (korijenska mapa `qore`). Na tehneo.hr se `/qore` preusmjerava na početnu (`vercel.json` u korijenu).

Prije objave:
- `uvjeti.html`, `privatnost.html` i `impressum.html` mora pregledati pravnik ili knjigovođa (rok čuvanja upita, garancija, odustanak od ugovora)
- na Vercelu postaviti `BREVO_API_KEY` i provjeriti slanje obrazaca (vidi dolje)
- osvježiti cijene (`index.html`, `vodic-koju-graficku-kupiti.html`, `vodic-racunalo-po-budzetu.html`) i datum uz njih
- domene `qore.hr` i `www.qore.hr` prebaciti s projekta `qore-uskoro` na `qore-servis` i objaviti u produkciju

Stranice više nemaju `noindex`. Do objave ih od tražilica čuva zaštita pristupa na Vercelu, pa je ne isključivati ranije.
Cijene su ručno upisane iz baze Chipodexa: stanje od 28. do 31. 12. 2026.
Adrese su bez `.html` (`cleanUrls` u `vercel.json`). Za lokalni pregled treba poslužitelj koji to podržava. Novu stranicu dodati i u `sitemap.xml`.
Obrasce šalje `api/upit.mjs` preko Breva. Na Vercelu trebaju varijable `BREVO_API_KEY`, `UPITI_FROM` i `UPITI_TO`.
