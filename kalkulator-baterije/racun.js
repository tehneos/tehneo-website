// Isplativost baterije iz ENNA-inih obračuna: čitanje .xlsx datoteke i izračun. Bez vanjskih biblioteka.
// Radi u pregledniku (window.Racun) i u Nodeu (require), pa se može testirati: tools/test_kalkulator.js
(function (root) {
  'use strict';

  // ---- Čitanje .xlsx (zip + xml) ----
  async function unzip(buf) {
    const v = new DataView(buf), u8 = new Uint8Array(buf), dec = new TextDecoder();
    let e = buf.byteLength - 22;
    while (e >= 0 && v.getUint32(e, true) !== 0x06054b50) e--;
    if (e < 0) throw new Error('Datoteka nije .xlsx');
    const dir = new Map();
    let p = v.getUint32(e + 16, true);
    for (let n = v.getUint16(e + 10, true); n > 0; n--) {
      const nl = v.getUint16(p + 28, true);
      dir.set(dec.decode(u8.subarray(p + 46, p + 46 + nl)).replace(/^\//, ''),
        { m: v.getUint16(p + 10, true), size: v.getUint32(p + 20, true), at: v.getUint32(p + 42, true) });
      p += 46 + nl + v.getUint16(p + 30, true) + v.getUint16(p + 32, true);
    }
    return async (name) => {
      const f = dir.get(name);
      if (!f) return null;
      const s = f.at + 30 + v.getUint16(f.at + 26, true) + v.getUint16(f.at + 28, true);
      const raw = u8.subarray(s, s + f.size);
      if (f.m === 0) return dec.decode(raw);
      return new Response(new Blob([raw]).stream().pipeThrough(new DecompressionStream('deflate-raw'))).text();
    };
  }
  const unesc = (s) => s.replace(/&#(x?)([0-9a-f]+);/gi, (_, x, d) => String.fromCodePoint(parseInt(d, x ? 16 : 10)))
    .replace(/&lt;/g, '<').replace(/&gt;/g, '>').replace(/&quot;/g, '"').replace(/&apos;/g, "'").replace(/&amp;/g, '&');
  const texts = (x) => [...x.matchAll(/<(?:\w+:)?t(?:\s[^>]*)?>([^<]*)<\/(?:\w+:)?t>/g)].map((m) => unesc(m[1])).join('');
  const attr = (s, a) => (s.match(new RegExp('(?:^|\\s)' + a + '="([^"]*)"')) || [])[1];

  async function readSheet(buf, want) {
    const get = await unzip(buf);
    const wb = await get('xl/workbook.xml'), rels = await get('xl/_rels/workbook.xml.rels');
    if (!wb || !rels) throw new Error('Datoteka nije .xlsx tablica');
    const sheet = [...wb.matchAll(/<(?:\w+:)?sheet\s([^>]*)>/g)].map((m) => m[1]).find((a) => want.test(unesc(attr(a, 'name') || '')));
    if (!sheet) throw new Error('U datoteci nema lista „Specifikacija”');
    const rel = [...rels.matchAll(/<(?:\w+:)?Relationship\s([^>]*)>/g)].map((m) => m[1]).find((a) => attr(a, 'Id') === attr(sheet, 'r:id'));
    const target = attr(rel, 'Target');
    const xml = await get(target[0] === '/' ? target.slice(1) : 'xl/' + target);
    const sst = [...((await get('xl/sharedStrings.xml')) || '').matchAll(/<(?:\w+:)?si>([\s\S]*?)<\/(?:\w+:)?si>/g)].map((m) => texts(m[1]));
    const rows = [];
    for (const r of xml.matchAll(/<(?:\w+:)?row\s[^>]*?>([\s\S]*?)<\/(?:\w+:)?row>/g)) {
      const row = {};
      for (const c of r[1].matchAll(/<(?:\w+:)?c\s([^>]*?)(?:\/>|>([\s\S]*?)<\/(?:\w+:)?c>)/g)) {
        if (!c[2]) continue;
        const col = (attr(c[1], 'r') || '').replace(/\d/g, ''), t = attr(c[1], 't');
        if (t === 'inlineStr') { row[col] = texts(c[2]); continue; }
        const val = (c[2].match(/<(?:\w+:)?v(?:\s[^>]*)?>([^<]*)</) || [])[1];
        if (val === undefined) continue;
        row[col] = t === 's' ? sst[+val] : t === 'str' || t === 'd' ? unesc(val) : +val;
      }
      rows.push(row);
    }
    return rows;
  }

  // Vraća { ym, rows:[{day,h,dt,kwh,p}], kwh, eur, checked }. p je EUR/kWh koji ENNA stvarno plaća.
  async function readBill(buf) {
    const rows = await readSheet(buf, /specifikacija/i);
    const txt = (v) => typeof v === 'string' ? v.toLowerCase() : '';
    const hi = rows.findIndex((r) => Object.values(r).some((v) => /^datum/.test(txt(v))) && Object.values(r).some((v) => /jedini.na cijena/.test(txt(v))));
    if (hi < 0) throw new Error('Nema stupaca „Datum” i „Jedinična cijena”');
    const col = (re) => Object.keys(rows[hi]).find((k) => re.test(txt(rows[hi][k])));
    const cD = col(/^datum/), cT = col(/^(sat|vrijeme)/), cP = col(/jedini.na cijena \(eur\/kwh/), cM = col(/jedini.na cijena \(eur\/mwh/),
      cK = col(/^(potro.nja|koli.ina|proizvodnja).*kwh/);
    if (!cD || !cT || !cK || !(cP || cM)) throw new Error('Nedostaje stupac s vremenom, količinom ili cijenom');
    const out = [], sum = {};
    let maxT = 0;
    for (const r of rows.slice(hi + 1)) {
      const ks = Object.keys(r);
      ks.forEach((k, i) => { if (/^ukupno \((kwh|eur)\)/.test(txt(r[k])) && typeof r[ks[i + 1]] === 'number') sum[/kwh/.test(txt(r[k])) ? 'kwh' : 'eur'] = r[ks[i + 1]]; });
      const k = r[cK], p = cM ? r[cM] / 1000 : r[cP];
      if (typeof k !== 'number' || !isFinite(p) || r[cD] === undefined) continue;
      const day = typeof r[cD] === 'number' ? new Date(Math.round((Math.floor(r[cD]) - 25569) * 864e5)).toISOString().slice(0, 10) : String(r[cD]).slice(0, 10);
      if (!/^\d{4}-\d\d-\d\d$/.test(day)) continue;
      const t = typeof r[cT] === 'number' ? r[cT] : NaN;
      if (t > maxT) maxT = t;
      out.push({ day, t, kwh: k, p });
    }
    if (out.length < 24) throw new Error('U listu „Specifikacija” nema podataka po satima');
    const n = {};
    out.forEach((r) => { n[r.day] = (n[r.day] || 0) + 1; });
    const seen = {};
    out.forEach((r) => {
      r.dt = n[r.day] > 30 ? 0.25 : 1;                       // stariji obračuni su satni
      const i = seen[r.day] = (seen[r.day] ?? -1) + 1;
      r.h = isNaN(r.t) ? i * r.dt : maxT > 1 ? r.t - 1 : Math.round(r.t * 96) / 4; // sat 1–24 ili dio dana
      delete r.t;
    });
    const kwh = out.reduce((a, r) => a + r.kwh, 0), eur = out.reduce((a, r) => a + r.kwh * r.p, 0);
    const near = (a, b) => b === undefined || Math.abs(a - b) <= Math.max(1, Math.abs(b) * 0.005);
    return { ym: out[out.length >> 1].day.slice(0, 7), rows: out, kwh, eur, billKwh: sum.kwh, billEur: sum.eur, ok: near(kwh, sum.kwh) && near(eur, sum.eur), checked: sum.kwh !== undefined && sum.eur !== undefined };
  }

  // ---- Rad baterije ----
  // Puni se samo iz vlastite elektrane. Cijene se znaju dan unaprijed: u 13 h objavljene su cijene za sutra,
  // pa se plan radi od 13 h do kraja idućeg dana i svaki dan u 13 h ponovno. Proizvodnja se u planu uzima kao poznata.
  // Povratna vrijednost: dobitak po mjesecima i prodaja po intervalima.
  const PLAN_HOUR = 13, GRID = 40, WEAR = 0.01; // WEAR: bez ciklusa koji donose manje od 1 centa po kWh
  function simulate(rows, o) {
    const n = rows.length, cap = o.kwh, eta = Math.sqrt(o.eff), lim = o.limitKw;
    const chg = new Float64Array(n), dis = new Float64Array(n);
    const gain = {};
    let soc = 0, thru = 0;
    const V = [];
    const ds = cap / GRID;
    const act = (i, s, v) => { // v: vrijednost energije u bateriji nakon ovog intervala
      const r = rows[i], pw = o.kw * r.dt;
      let g = Math.min(GRID, Math.floor(s / ds + 1e-9));
      // ciljna napunjenost: puni dok idući kWh kasnije vrijedi više od današnje prodaje, prazni dok vrijedi manje
      const up = r.p / eta, down = (r.p - WEAR) * eta;
      let a = 0; while (a < GRID && (v[a + 1] - v[a]) / ds > up + 1e-12) a++;
      let b = GRID; while (b > 0 && (v[b] - v[b - 1]) / ds < down - 1e-12) b--;
      if (s < a * ds && r.kwh > 0) return Math.min(r.kwh, pw, (a * ds - s) / eta);
      if (s > b * ds) return -Math.max(0, Math.min(pw, (s - b * ds) * eta, lim * r.dt - r.kwh));
      return 0;
    };
    const next = (s, x) => Math.max(0, Math.min(cap, x > 0 ? s + x * eta : s + x / eta));
    const at = (v, s) => { const f = Math.min(GRID, s / ds), g = Math.min(GRID - 1, Math.floor(f)); return v[g] + (v[g + 1] - v[g]) * (f - g); };
    const gapAfter = (i) => i + 1 >= n || Date.parse(rows[i + 1].day) - Date.parse(rows[i].day) > 864e5;
    let i = 0;
    while (i < n) {
      // kraj poznatih cijena: kraj ovog dana, ili idućeg ako je prošlo 13 h
      let days = rows[i].h >= PLAN_HOUR ? 2 : 1, end = i, stop = -1;
      for (;; end++) {
        const last = gapAfter(end);
        if (last || rows[end + 1].day !== rows[end].day) { if (--days === 0 || last) break; }
      }
      for (let j = i + 1; j <= end; j++) if (rows[j].h >= PLAN_HOUR && rows[j - 1].h < PLAN_HOUR) { stop = j; break; }
      if (stop < 0) stop = end + 1;
      let v = new Float64Array(GRID + 1);
      V[end - i] = v;
      for (let t = end; t > i; t--) {
        const w = new Float64Array(GRID + 1);
        for (let g = 0; g <= GRID; g++) {
          const x = act(t, g * ds, v);
          w[g] = -x * rows[t].p + (x < 0 ? x * WEAR : 0) + at(v, next(g * ds, x));
        }
        V[t - 1 - i] = v = w;
      }
      for (let t = i; t < stop; t++) {
        const x = act(t, soc, V[t - i]);
        soc = next(soc, x);
        if (x > 0) chg[t] = x; else if (x < 0) { dis[t] = -x; thru -= x; }
        const m = rows[t].day.slice(0, 7);
        gain[m] = (gain[m] || 0) - x * rows[t].p;
      }
      if (gapAfter(stop - 1)) soc = 0;
      i = stop;
    }
    return { gain, chg, dis, thru };
  }

  // Tipičan udio pojedinog mjeseca u godišnjoj proizvodnji solara u Hrvatskoj (približno), za mjesece bez obračuna.
  const SHARE = [0.035, 0.05, 0.085, 0.105, 0.12, 0.125, 0.132, 0.12, 0.093, 0.067, 0.038, 0.03];
  // Zimi baterija po proizvedenom kWh donese otprilike upola manje (provjereno na stvarnim obračunima).
  const GAIN_SHARE = SHARE.map((x, m) => (m < 2 || m > 9 ? x / 2 : x));
  // Za svaki kalendarski mjesec uzima se najnoviji obračun; mjeseci koji nedostaju procjenjuju se iz ostalih.
  function annual(byMonth, share = GAIN_SHARE) {
    const val = Array(12).fill(null), src = Array(12).fill(null);
    Object.keys(byMonth).sort().forEach((ym) => { const m = +ym.slice(5) - 1; val[m] = byMonth[ym]; src[m] = ym; });
    let s = 0, w = 0;
    val.forEach((x, m) => { if (x !== null) { s += x; w += share[m]; } });
    const months = val.map((x, m) => ({ m, ym: src[m], v: x !== null ? x : w ? s / w * share[m] : 0, est: x === null }));
    return { total: months.reduce((a, x) => a + x.v, 0), months };
  }

  // ---- Novac ----
  function finance(firstYear, kwh, f) {
    const cost = kwh * f.perKwh + f.fixed, r = f.rate / 100, d = f.drop / 100;
    let npv = -cost, cum = -cost, payback = null, pvGain = 0, pvCare = 0;
    for (let y = 1; y <= f.years; y++) {
      const g = firstYear * (1 - d) ** (y - 1), net = g - cost * f.care / 100;
      if (payback === null && cum + net >= 0 && net > 0) payback = y - 1 + -cum / net;
      cum += net; npv += net / (1 + r) ** y;
      pvGain += g / (1 + r) ** y; pvCare += f.care / 100 / (1 + r) ** y;
    }
    return { cost, npv, payback, total: cum, maxPerKwh: (pvGain / (1 + pvCare) - f.fixed) / kwh };
  }

  const api = { readBill, simulate, annual, finance, SHARE };
  if (typeof module !== 'undefined' && module.exports) module.exports = api; else root.Racun = api;
})(this);
