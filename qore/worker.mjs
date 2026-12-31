// Cloudflare Worker: prima obrasce s /servis i /kontakt i šalje ih e-poštom.
// Ostale adrese Cloudflare poslužuje izravno iz ove mape (postavke su u wrangler.jsonc).
// Adresa primatelja je tajna UPITI_TO i mora biti potvrđena u Email Routingu.
const UREDAJI = {
  racunala: "Računalo", laptopi: "Laptop", "graficke-kartice": "Grafička kartica",
  "maticne-ploce": "Matična ploča", periferija: "Monitor i oprema",
  nadogradnje: "Nadogradnja", obnova: "Obnova računala", drugo: "Nešto drugo",
};
const PREDAJA = { paket: "Šalje paketom", dolazak: "Dolazak po uređaj", dogovor: "Po dogovoru" };
const TEME = {
  kupnja: "Savjet pri kupnji", "po-mjeri": "Računalo po mjeri",
  savjetovanje: "IT savjetovanje", drugo: "Nešto drugo",
};
const SLIKE = { "image/jpeg": "jpg", "image/png": "png" };
const NAJVISE = 4 * 1024 * 1024;

const naziv = (popis, kljuc) => (Object.hasOwn(popis, kljuc) ? popis[kljuc] : "");
const odgovor = (status, poruka) => Response.json({ ok: status === 200, poruka }, { status });

async function primiUpit(request, env) {
  const origin = request.headers.get("origin");
  if (origin && URL.parse(origin)?.host !== request.headers.get("host")) return odgovor(403, "Zahtjev nije dopušten.");
  if (Number(request.headers.get("content-length")) > NAJVISE + 100_000) return odgovor(413, "Slika je prevelika.");

  const { success } = await env.OGRANICENJE.limit({ key: request.headers.get("cf-connecting-ip") ?? "" });
  if (!success) return odgovor(429, "Previše pokušaja. Pokušajte ponovno za minutu.");

  let f;
  try { f = await request.formData(); } catch { return odgovor(400, "Obrazac nije ispravan."); }
  const polje = (ime, max = 200) => {
    const v = f.get(ime);
    return typeof v === "string" ? v.trim().slice(0, max) : "";
  };
  const red = (ime) => polje(ime).replace(/\s+/g, " ");

  // Skriveno polje popunjavaju samo roboti.
  if (polje("website")) return odgovor(200, "Poslano.");

  const servis = polje("type") === "servis";
  const ime = red("name"), email = red("email"), telefon = red("phone"), poruka = polje("message", 5000);
  if (!ime || !poruka || !/^[^\s@<>,;]+@[^\s@<>,;]+\.[^\s@<>,;]+$/.test(email) || (servis && !telefon) || !polje("consent"))
    return odgovor(400, "Provjerite obavezna polja i e-mail adresu.");

  if (!env.UPITI_TO) {
    console.error({ upit: "nedostaje UPITI_TO" });
    return odgovor(503, "Slanje trenutačno ne radi.");
  }

  const uredaj = naziv(UREDAJI, polje("deviceType"));
  const redovi = [["Ime", ime], ["E-mail", email], ["Telefon", telefon]];
  if (servis) redovi.push(["Uređaj", uredaj], ["Model", red("model")], ["Predaja", naziv(PREDAJA, polje("predaja"))]);
  const tema = servis ? "" : naziv(TEME, polje("tema"));
  if (tema) redovi.push(["Tema", tema]);
  const mail = {
    from: { name: "Qore", email: env.UPITI_FROM }, to: env.UPITI_TO, replyTo: email,
    subject: servis ? `Zahtjev za servis: ${uredaj || "uređaj"}, ${ime}` : `${tema || "Poruka s Qorea"}: ${ime}`,
    text: redovi.filter(([, v]) => v).map(([k, v]) => `${k}: ${v}`).join("\n") + `\n\n${poruka}\n`,
  };

  const slika = f.get("photo");
  if (slika && typeof slika !== "string" && slika.size) {
    if (!SLIKE[slika.type]) return odgovor(400, "Priložite fotografiju u formatu JPG ili PNG.");
    if (slika.size > NAJVISE) return odgovor(413, "Slika je prevelika.");
    mail.attachments = [{
      filename: `fotografija.${SLIKE[slika.type]}`, type: slika.type, disposition: "attachment",
      content: await slika.arrayBuffer(),
    }];
  }

  try {
    await env.EMAIL.send(mail);
  } catch (e) {
    console.error({ upit: "slanje nije uspjelo", code: e.code });
    return odgovor(502, "Slanje trenutačno ne radi.");
  }
  return odgovor(200, "Poslano.");
}

export default {
  async fetch(request, env) {
    if (new URL(request.url).pathname !== "/api/upit") return env.ASSETS.fetch(request);
    if (request.method !== "POST") return new Response(null, { status: 405, headers: { Allow: "POST" } });
    return primiUpit(request, env);
  },
};
