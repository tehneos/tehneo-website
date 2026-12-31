// Prima obrasce s /servis i /kontakt i šalje ih e-poštom preko Breva.
// Varijable na Vercelu: BREVO_API_KEY, UPITI_FROM (adresa s domene potvrđene u Brevu), UPITI_TO.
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

export async function POST(request) {
  const origin = request.headers.get("origin");
  if (origin && URL.parse(origin)?.host !== request.headers.get("host")) return odgovor(403, "Zahtjev nije dopušten.");
  if (Number(request.headers.get("content-length")) > NAJVISE + 100_000) return odgovor(413, "Slika je prevelika.");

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

  const { BREVO_API_KEY, UPITI_FROM, UPITI_TO } = process.env;
  if (!BREVO_API_KEY || !UPITI_FROM || !UPITI_TO) {
    console.error("upit: nedostaju varijable za slanje");
    return odgovor(503, "Slanje trenutačno ne radi.");
  }

  const uredaj = naziv(UREDAJI, polje("deviceType"));
  const redovi = [["Ime", ime], ["E-mail", email], ["Telefon", telefon]];
  if (servis) redovi.push(["Uređaj", uredaj], ["Model", red("model")], ["Predaja", naziv(PREDAJA, polje("predaja"))]);
  const tema = servis ? "" : naziv(TEME, polje("tema"));
  if (tema) redovi.push(["Tema", tema]);
  const mail = {
    sender: { name: "Qore", email: UPITI_FROM }, to: [{ email: UPITI_TO }], replyTo: { email },
    subject: servis ? `Zahtjev za servis: ${uredaj || "uređaj"}, ${ime}` : `${tema || "Poruka s Qorea"}: ${ime}`,
    textContent: redovi.filter(([, v]) => v).map(([k, v]) => `${k}: ${v}`).join("\n") + `\n\n${poruka}\n`,
  };

  const slika = f.get("photo");
  if (slika && typeof slika !== "string" && slika.size) {
    if (!SLIKE[slika.type]) return odgovor(400, "Priložite fotografiju u formatu JPG ili PNG.");
    if (slika.size > NAJVISE) return odgovor(413, "Slika je prevelika.");
    mail.attachment = [{ name: `fotografija.${SLIKE[slika.type]}`, content: Buffer.from(await slika.arrayBuffer()).toString("base64") }];
  }

  try {
    const r = await fetch("https://api.brevo.com/v3/smtp/email", {
      method: "POST",
      headers: { "api-key": BREVO_API_KEY, "Content-Type": "application/json" },
      body: JSON.stringify(mail),
      signal: AbortSignal.timeout(8000),
    });
    if (!r.ok) throw new Error(`Brevo ${r.status}`);
  } catch (e) {
    console.error("upit:", e.message);
    return odgovor(502, "Slanje trenutačno ne radi.");
  }
  return odgovor(200, "Poslano.");
}
