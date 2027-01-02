// Prima upite iz kalkulatora i šalje ih e-poštom. Ostalo Cloudflare poslužuje izravno iz public/.
// Primatelj je tajna UPITI_TO i mora biti potvrđen u Email Routingu.
const odgovor = (status, poruka) => Response.json({ ok: status === 200, poruka }, { status });

async function primiUpit(request, env) {
  const origin = request.headers.get('origin');
  if (origin && URL.parse(origin)?.host !== request.headers.get('host')) return odgovor(403, 'Zahtjev nije dopušten.');
  if (Number(request.headers.get('content-length')) > 50_000) return odgovor(413, 'Poruka je predugačka.');
  const { success } = await env.OGRANICENJE.limit({ key: request.headers.get('cf-connecting-ip') ?? '' });
  if (!success) return odgovor(429, 'Previše pokušaja. Pokušajte ponovno za minutu.');

  let f;
  try { f = await request.formData(); } catch { return odgovor(400, 'Obrazac nije ispravan.'); }
  const polje = (ime, max = 200) => { const v = f.get(ime); return typeof v === 'string' ? v.trim().slice(0, max) : ''; };
  const red = (ime) => polje(ime).replace(/\s+/g, ' ');
  if (polje('website')) return odgovor(200, 'Poslano.'); // skriveno polje popunjavaju samo roboti

  const ime = red('name'), email = red('email');
  if (!ime || !/^[^\s@<>,;]+@[^\s@<>,;]+\.[^\s@<>,;]+$/.test(email)) return odgovor(400, 'Provjerite ime i e-mail adresu.');
  if (polje('consent') !== 'da') return odgovor(400, 'Za slanje je potrebna suglasnost.');
  if (!env.UPITI_TO) { console.error({ upit: 'nedostaje UPITI_TO' }); return odgovor(503, 'Slanje trenutačno ne radi.'); }

  const redovi = [['Ime', ime], ['E-mail', email], ['Telefon', red('phone')], ['Snaga elektrane (kW)', red('power')], ['Mjesto', red('place')]];
  const dijelovi = [redovi.filter(([, v]) => v).map(([k, v]) => `${k}: ${v}`).join('\n'), polje('message', 5000), polje('result', 3000),
    `Suglasnost za prosljeđivanje tvrtki PVI Project 2 d.o.o.: da, ${new Date().toISOString()}`];
  try {
    await env.EMAIL.send({
      from: { name: 'Kalkulator baterije', email: env.UPITI_FROM }, to: env.UPITI_TO, replyTo: email,
      subject: `Upit za bateriju: ${ime}${red('power') ? ', ' + red('power') + ' kW' : ''}`, text: dijelovi.filter(Boolean).join('\n\n') + '\n',
    });
  } catch (e) { console.error({ upit: 'slanje nije uspjelo', code: e.code }); return odgovor(502, 'Slanje trenutačno ne radi.'); }
  return odgovor(200, 'Poslano.');
}

export default {
  async fetch(request, env) {
    if (new URL(request.url).pathname !== '/api/upit') return env.ASSETS.fetch(request);
    if (request.method !== 'POST') return new Response(null, { status: 405, headers: { Allow: 'POST' } });
    return primiUpit(request, env);
  },
};
