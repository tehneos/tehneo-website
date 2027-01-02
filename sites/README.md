# Druge stranice na Cloudflare Workers

- `qul/` – qul.hr (stranica „uskoro”), Worker `qul-hr`
- `qore/` – qore.hr (stranica „uskoro”, `noindex`), Worker `qore-hr`
- `baterija/` – stranica za prikupljanje upita za baterije uz solarne elektrane, Worker `baterija`. Još nije objavljen, čeka domenu.

Svaka mapa se gradi i objavljuje sama nakon pusha na `main` (Cloudflare Workers Builds, korijenska mapa `sites/<ime>`).
Mapa `sites/` nije dio stranice tehneo.hr (isključena u `.vercelignore`).

## Objava kalkulatora baterije

1. Domenu dodati u Cloudflare, uključiti Email Routing i `info@` na toj domeni preusmjeriti u sandučić koji se čita.
2. Zamijeniti `DOMENA` stvarnom domenom: `grep -rl DOMENA sites/baterija | xargs sed -i "s/DOMENA/stvarna-domena.hr/g"`.
3. Workers Builds: korijenska mapa `sites/baterija`, pa domenu spojiti na Worker `baterija`.
4. Tajna `UPITI_TO` (`wrangler secret put UPITI_TO`): adresa primatelja potvrđena u Email Routingu.
5. Nositelj je Tehneo d.o.o. i navodi se samo u `impressum.html` i `privatnost.html`, ne na naslovnici. Ime i kontakt kupca šalju se izvođaču tek kad kupac pisano potvrdi koja je to tvrtka; do tada samo podaci iz kojih se kupac ne može prepoznati.
6. Poslati probni upit sa stranice.

Test: `node sites/baterija/test.js [mapa s ENNA obračunima]`

Procjena na naslovnici je 50–65 € godišnje po kW priključka (baterija 1,5–2 kWh po kW, 85 % ostvarenja), izračunata s `racun.js` na obračunima jedne elektrane, 12/2025.–11/2026. bez ožujka.
Cijene po satu su prosjek istih obračuna za travanj–rujan 2026. Provjeriti ih barem jednom godišnje.
`tocan-izracun.html` je interni alat za obradu upita iz ENNA obračuna: nije povezan s naslovnice i ima `noindex`.
