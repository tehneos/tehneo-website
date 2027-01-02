// node tools/test_kalkulator.js [mapa s ENNA .xlsx obračunima]
// Bez mape provjerava samo izračun; s mapom i da se zbrojevi poklapaju s obračunom.
const assert = require('assert'), fs = require('fs'), path = require('path');
const R = require('../kalkulator-baterije/racun.js');
const sum = (a) => a.reduce((x, y) => x + y, 0);
const day = (d, kwh, p) => Array.from({ length: 24 }, (_, h) => ({ day: d, h, dt: 1, kwh: kwh(h), p: p(h) }));
const sun = (h) => (h >= 10 && h < 14 ? 10 : 0);

// 1) 10 kWh u bateriji, podne 0,05 €, navečer 0,20 €, bez gubitaka: dobitak 10 × 0,15
const o = { kwh: 10, kw: 10, eff: 1, limitKw: 100 };
let s = R.simulate(day('2026-06-01', sun, (h) => (h === 20 ? 0.2 : 0.05)), o);
assert(Math.abs(sum(Object.values(s.gain)) - 1.5) < 1e-6);
// 2) ista cijena cijeli dan: baterija miruje
s = R.simulate(day('2026-06-01', sun, () => 0.1), o);
assert.strictEqual(sum([...s.chg]), 0);
// 3) dva dana s gubicima: ne puni više od proizvodnje, ne prelazi granicu predaje, energija se slaže
const two = [...day('2026-06-01', sun, (h) => 0.1 + 0.05 * Math.cos(h)), ...day('2026-06-02', sun, (h) => 0.1 - 0.06 * Math.sin(h))];
s = R.simulate(two, { kwh: 15, kw: 6, eff: 0.8, limitKw: 10 });
two.forEach((r, i) => { assert(s.chg[i] <= r.kwh + 1e-9); assert(r.kwh - s.chg[i] + s.dis[i] <= 10 + 1e-9); });
assert(sum([...s.chg]) > 0 && Math.abs(sum([...s.chg]) * 0.8 - sum([...s.dis])) < 1e-6);
// 4) pri najvišoj isplativoj cijeni neto sadašnja vrijednost je nula
const f = { perKwh: 200, fixed: 5000, rate: 6, drop: 4, years: 15, care: 1.5 };
const m = R.finance(3000, 100, f).maxPerKwh;
assert(Math.abs(R.finance(3000, 100, { ...f, perKwh: m }).npv) < 1e-6);
console.log('izračun: u redu');

(async () => {
  const dir = process.argv[2];
  if (!dir) return;
  for (const n of fs.readdirSync(dir).filter((x) => x.endsWith('.xlsx')).sort()) {
    const b = fs.readFileSync(path.join(dir, n)), x = await R.readBill(b.buffer.slice(b.byteOffset, b.byteOffset + b.length));
    assert(x.checked && x.ok, n);
    console.log(n, x.ym, x.kwh.toFixed(0) + ' kWh', x.eur.toFixed(2) + ' €', 'u redu');
  }
})().catch((e) => { console.error(e); process.exit(1); });
