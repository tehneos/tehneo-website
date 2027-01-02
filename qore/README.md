# Qore (qore.hr), pregled

Platforma koja pomaže odlučiti što kupiti, nadograditi ili popraviti: vodiči, cijene hardvera, testiranja i usluge. Servis pokriva samo računala, laptope i njihove dijelove. Obični HTML, CSS i JavaScript, bez builda.
Smještaj: Cloudflare Worker `qore` (postavke u `wrangler.jsonc`, zaglavlja u `_headers`). `vercel.json` služi samo za probni link na Vercelu, dok se ne ugasi.
Na tehneo.hr se `/qore` preusmjerava na početnu (`vercel.json` u korijenu).

Prije objave:
- `uvjeti.html`, `privatnost.html` i `impressum.html` mora pregledati pravnik ili knjigovođa (rok čuvanja upita, garancija, odustanak od ugovora)
- na Cloudflareu postaviti tajnu `UPITI_TO` i provjeriti slanje obrazaca (vidi dolje)
- osvježiti cijene (`index.html`, `vodic-koju-graficku-kupiti.html`, `vodic-racunalo-po-budzetu.html`) i datum uz njih
- domenu `qore.hr` prebaciti s Vercelova projekta `qore-uskoro` na Worker `qore`, `www` preusmjeriti na `qore.hr` i isključiti `workers_dev`

Stranice nemaju `noindex`. Probnu adresu `workers.dev` od tražilica čuva zaglavlje iz `_headers`, a link na Vercelu zaštita pristupa.
Cijene su ručno upisane iz baze Chipodexa: stanje od 28. 12. 2026. do 1. 1. 2027.
Adrese su bez `.html`. Novu stranicu dodati i u `sitemap.xml`. Datoteke koje ne smiju biti javne upisati u `.assetsignore`.
Lokalni pregled: `npx wrangler dev` u mapi `qore` (slanje pošte samo simulira).
Obrasce šalje `worker.mjs` preko Cloudflareova Email Servicea, s adrese `UPITI_FROM` na `UPITI_TO`. Primatelj mora biti potvrđen u Email Routingu.
