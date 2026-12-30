# Qore (qore.hr), pregled

Platforma koja pomaže odlučiti što kupiti, nadograditi ili popraviti: vodiči, cijene hardvera, testiranja i usluge. Servis pokriva samo računala, laptope i njihove dijelove. Obični HTML, CSS i JavaScript, bez builda.
Vercel projekt: `qore-servis` (korijenska mapa `qore`). Na tehneo.hr se `/qore` preusmjerava na početnu (`vercel.json` u korijenu).

Prije objave:
- upisati sve što je označeno s `[UPISATI`, telefon i WhatsApp te vratiti `tel:` i `wa.me` poveznice
- na Vercelu postaviti varijable za slanje obrazaca (vidi dolje)
- dodati cjenik
- zamijeniti nacrt karte na `kontakt.html`
- ukloniti `noindex` iz svih stranica

Vodiče (`vodic-*.html`) prije objave mora pregledati serviser. Cijene servisa označene su s `[UPISATI cijenu]`.
Cijene su ručno upisane iz baze Chipodexa: stanje 26. i 28. 12. 2026. Prije objave treba ih povezati s bazom i svaki dan potvrditi izbor.
Adrese su bez `.html` (`cleanUrls` u `vercel.json`). Za lokalni pregled treba poslužitelj koji to podržava. Novu stranicu dodati i u `sitemap.xml`.
Obrasce šalje `api/upit.mjs` preko Resenda. Na Vercelu trebaju varijable `RESEND_API_KEY`, `UPITI_FROM` i `UPITI_TO`.
