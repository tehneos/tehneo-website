// Prima obrasce s /servis i /kontakt i šalje ih e-poštom preko Resenda.
// Varijable na Vercelu: RESEND_API_KEY, UPITI_FROM (adresa s potvrđene domene), UPITI_TO.
const UREDAJI = {
  racunala: "Računalo", laptopi: "Laptop", "graficke-kartice": "Grafička kartica",
  "maticne-ploce": "Matična ploča", periferija: "Računalna periferija",
  nadogradnje: "Nadogradnja", obnova: "Obnova računala",
};
const SLIKE = { "image/jpeg": "jpg", "image/png": "png", "image/webp": "webp", "image/heic": "heic", "image/heif": "heif" };
const NAJVISE = 4 * 1024 * 1024;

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

  const { RESEND_API_KEY, UPITI_FROM, UPITI_TO } = process.env;
  if (!RESEND_API_KEY || !UPITI_FROM || !UPITI_TO) {
    console.error("upit: nedostaju varijable za slanje");
    return odgovor(503, "Slanje trenutačno ne radi.");
  }

  const uredaj = UREDAJI[polje("deviceType")] || "";
  const redovi = [["Ime", ime], ["E-mail", email], ["Telefon", telefon]];
  if (servis) redovi.push(["Uređaj", uredaj], ["Proizvođač", red("brand")], ["Model", red("model")]);
  const mail = {
    from: UPITI_FROM, to: [UPITI_TO], reply_to: email,
    subject: servis ? `Zahtjev za servis: ${uredaj || "uređaj"}, ${ime}` : `Poruka s Qorea: ${ime}`,
    text: redovi.filter(([, v]) => v).map(([k, v]) => `${k}: ${v}`).join("\n") + `\n\n${poruka}\n`,
  };

  const slika = f.get("photo");
  if (slika && typeof slika !== "string" && slika.size) {
    if (!SLIKE[slika.type]) return odgovor(400, "Priložite fotografiju u formatu JPG, PNG, WebP ili HEIC.");
    if (slika.size > NAJVISE) return odgovor(413, "Slika je prevelika.");
    mail.attachments = [{ filename: `fotografija.${SLIKE[slika.type]}`, content: Buffer.from(await slika.arrayBuffer()).toString("base64") }];
  }

  try {
    const r = await fetch("https://api.resend.com/emails", {
      method: "POST",
      headers: { Authorization: `Bearer ${RESEND_API_KEY}`, "Content-Type": "application/json" },
      body: JSON.stringify(mail),
      signal: AbortSignal.timeout(8000),
    });
    if (!r.ok) throw new Error(`Resend ${r.status}`);
  } catch (e) {
    console.error("upit:", e.message);
    return odgovor(502, "Slanje trenutačno ne radi.");
  }
  return odgovor(200, "Poslano.");
}
