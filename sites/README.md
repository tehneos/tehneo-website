# Druge stranice na Cloudflare Workers

- `qul/` – qul.hr (stranica „uskoro”), Worker `qul-hr`
- `qore/` – qore.hr (stranica „uskoro”, `noindex`), Worker `qore-hr`

Svaka mapa se gradi i objavljuje sama nakon pusha na `main` (Cloudflare Workers Builds, korijenska mapa `sites/<ime>`).
Mapa `sites/` nije dio stranice tehneo.hr (isključena u `.vercelignore`).
