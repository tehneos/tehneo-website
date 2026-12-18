# Tehneo Insights — kako dodati članak

Članci su Markdown datoteke u `content/insights/`. Mapa `content/` se ne objavljuje: na web idu samo stranice koje generator napravi.

## 1. Nova datoteka

Napravi `content/insights/<slug>.md`. Naziv datoteke mora biti jednak `slug` vrijednosti (mala slova, brojke i crtice).

```
---
title: Naslov članka
slug: naziv-clanka
description: Jedna do dvije rečenice za Google i dijeljenje poveznice (do ~160 znakova).
subtitle: Podnaslov ispod naslova (neobavezno; inače se prikazuje description).
category: hardware          # hardware | private-cloud | diagnostics | homelab | research | guides
author: Ime Prezime         # neobavezno; prazno = ne prikazuje se
publishedAt: 2027-02-15
updatedAt: ""               # YYYY-MM-DD kad se članak bitno promijeni
coverImage: /assets/insights/naziv-clanka/naslovna.webp
coverImageAlt: Opis fotografije za čitače ekrana
coverCaption: Potpis ispod naslovne fotografije (neobavezno)
ogImage: ""                 # neobavezno; slika za dijeljenje (JPG/PNG 1200×630), inače coverImage
tags: [GPU, benchmark]
featured: false             # true = istaknuti članak na /insights/
draft: true                 # true = ne objavljuje se, nije u sitemapu
language: hr                # hr | en (engleski članci idu na /en/insights/)
translationKey: ""          # isti ključ u HR i EN verziji povezuje prijevode (hreflang)
ecosystem: []               # [qul] i/ili [servis] — diskretna poveznica na kraju članka
---
```

## 2. Fotografije

Spremi ih u `assets/insights/<slug>/` kao WebP (do ~1600 px širine). Ako uz `slika.webp` postoji i `slika.avif`, generator sam dodaje AVIF verziju. Svaka fotografija mora imati opis (alt).

## 3. Sadržaj (Markdown)

- `## Naslov` i `### Podnaslov` (naslov članka je jedini H1, ne pisati `#`)
- obični odlomci, **podebljano**, *kurziv*, `kod`, [poveznica](https://…)
- popisi s `- ` ili `1. `
- tablica: `| Stupac | Stupac |` s retkom `|---|---:|` (`---:` poravnava brojke udesno)
- fotografija: `![opis](/assets/insights/slug/a.webp "Potpis")`, šire od teksta: dodati `{.wide}` na kraj
- napomene: `> [!NOTE]`, `> [!TIP]`, `> [!WARNING]`, rezultat testa: `> [!RESULT]`
- `> [!TODO]` — bilješka za sebe; članak s takvim blokom generator ne objavljuje

Specifikacije:

    ```specs
    CUDA jezgre | 3584
    Memorija | 11 GB GDDR5X
    ```

Graf benchmarka (kartica koja se testira označava se s `highlight`):

    ```chart
    title: Igra · 1440p · visoki detalji
    unit: FPS
    series: Prosjek, 1 % low
    note: Prosjek tri prolaza od 60 s.
    GTX 1080 Ti | 61 | 47 | highlight
    Druga kartica | 74 | 55
    ```

Za potrošnju i temperature dodati `better: lower`.

Galerija (putanja | opis | potpis):

    ```gallery
    /assets/insights/slug/a.webp | Opis | Potpis
    /assets/insights/slug/b.webp | Opis | Potpis
    ```

## 4. Generiranje

```
python3 -I tools/build_insights.py .            # javne stranice (samo objavljeni članci) + sitemap + 404
python3 -I tools/build_insights.py . --drafts   # privatni pregled sa skicama u _preview/ (ne ide u git)
python3 -m http.server 8000                     # pa otvoriti http://localhost:8000/_preview/insights/
```

Za objavu članka postavi `draft: false`, pokreni prvu naredbu i commitaj promjene.
