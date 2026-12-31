# Qore (qore.hr), pregled

Platforma koja pomaže odlučiti što kupiti, nadograditi ili popraviti: vodiči, cijene hardvera, testiranja i usluge. Servis pokriva samo računala, laptope i njihove dijelove. Obični HTML, CSS i JavaScript, bez builda.
Vercel projekt: `qore-servis` (korijenska mapa `qore`). Na tehneo.hr se `/qore` preusmjerava na početnu (`vercel.json` u korijenu).

Prije objave:
- `uvjeti.html`, `privatnost.html` i `impressum.html` prije objave mora pregledati pravnik ili knjigovođa (rok čuvanja upita, garancija, odustanak od ugovora)
- na Vercelu postaviti varijable za slanje obrazaca (vidi dolje)
- dodati cjenik
- zamijeniti nacrt karte na `kontakt.html`
- ukloniti `noindex` iz svih stranica

Vodiče (`vodic-*.html`) prije objave mora pregledati serviser. Cijene servisa označene su s `[UPISATI cijenu]`.
Cijene su ručno upisane iz baze Chipodexa: stanje 26. i 28. 12. 2026. Prije objave treba ih povezati s bazom i svaki dan potvrditi izbor.
Adrese su bez `.html` (`cleanUrls` u `vercel.json`). Za lokalni pregled treba poslužitelj koji to podržava. Novu stranicu dodati i u `sitemap.xml`.
Obrasce šalje `api/upit.mjs` preko Breva. Na Vercelu trebaju varijable `BREVO_API_KEY`, `UPITI_FROM` i `UPITI_TO`.
