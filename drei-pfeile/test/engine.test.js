// Start: node --test drei-pfeile/test/engine.test.js
const test = require('node:test');
const eq = require('node:assert/strict').deepEqual;
const ok = require('node:assert/strict').ok;
const E = require('../engine.js');

const D = n => ['d', E.dart(n, 2)], T = n => ['d', E.dart(n, 3)], S = n => ['d', E.dart(n, 1)], X = ['d', 0], BULL = ['d', E.dart(25, 2)];
const V = (p, n, d) => ['v', p, n, d];
const two = (mode, opt) => E.makeCfg(mode, opt, [{ ids: ['a'] }, { ids: ['b'] }]);
const one = (mode, opt) => E.makeCfg(mode, opt, [{ ids: ['a'] }]);
// Kleiner Zufallsgenerator mit Startwert, damit Läufe wiederholbar sind
const rnd = s => () => { s |= 0; s = s + 0x6D2B79F5 | 0; let t = Math.imul(s ^ s >>> 15, 1 | s); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };

test('Scheibe: jedes Feld trifft sich selbst', () => {
  for (let n = 1; n <= 20; n++) for (const m of [1, 2, 3]) eq(E.hitAt(...E.aimAt(E.dart(n, m))), E.dart(n, m));
  eq(E.hitAt(0, 0), E.dart(25, 2)); eq(E.hitAt(0, 11), E.dart(25, 1)); eq(E.hitAt(0, 171), 0);
});

test('Checkouts: genau die bekannten Zahlen sind mit Double Out unmöglich', () => {
  const no = []; for (let r = 2; r <= 170; r++) if (!E.checkout(r, 3, 'd')) no.push(r);
  eq(no, [159, 162, 163, 165, 166, 168, 169]);
  for (let r = 2; r <= 180; r++) for (const o of ['s', 'd', 'm']) {
    const w = E.checkout(r, 3, o); if (!w) continue;
    eq(w.reduce((a, c) => a + E.val(c), 0), r);
    if (o === 'd') eq(E.mul(w.at(-1)), 2);
  }
  eq(E.minDarts(40, 'd'), 1); eq(E.minDarts(170, 'd'), 3); eq(E.minDarts(180, 's'), 3);
});

test('X01: 9-Darter gewinnt das Leg und wechselt den Anwurf', () => {
  const st = E.replay(two('x01', { legs: 2 }), [V(180), V(60), V(180), V(60), V(141, 3, 1)]);
  eq(st.sides[0].legs, 1); eq(st.cur, 1); eq(st.sides.map(s => s.score), [501, 501]);
  eq(st.st.a.best, 9); eq(st.st.a.hf, 141); eq([st.st.a.da, st.st.a.dh], [1, 1]); eq(st.st.a.s180, 2); eq(st.ev.t, 'leg');
  eq([st.st.a.f9p, st.st.a.f9d], [501, 9]);
});

test('X01: überworfen, Rest 1 und falsches Finish', () => {
  const c = one('x01', { start: 40, legs: 1 });
  for (const ev of [[T(20)], [S(20), S(19)], [S(20), S(20)]]) {
    const st = E.replay(c, ev); eq(st.sides[0].score, 40); eq(st.log[0].bust, true); eq(st.st.a.darts, 3); eq(st.over, false);
  }
  const st = E.replay(c, [S(20), X, D(10)]); ok(st.over); eq(st.st.a.darts, 3); eq(st.st.a.da, 3);
  ok(E.replay(one('x01', { start: 40, legs: 1, out: 's' }), [S(20), S(20)]).over);
  ok(E.replay(one('x01', { start: 60, legs: 1, out: 'm' }), [T(20)]).over);
});

test('X01: Double In zählt erst ab dem ersten Doppel', () => {
  const c = one('x01', { start: 301, in: 'd' });
  eq(E.replay(c, [T(20), D(20), T(20)]).sides[0].score, 201);
  // Eröffnung in einer überworfenen Aufnahme gilt nicht
  const st = E.replay(one('x01', { start: 41, in: 'd', legs: 1 }), [D(20)]); eq(st.sides[0].score, 41); eq(st.sides[0].in, false);
});

test('X01: Sätze, Handicap und Rangliste', () => {
  const c = E.makeCfg('x01', { start: 100, legs: 1, sets: 2 }, [{ ids: ['a'] }, { ids: ['b'], start: 60 }]);
  const st = E.replay(c, [V(0), V(60, 2, 1), V(60, 2, 1)]);
  ok(st.over); eq(st.winner, 1); eq(st.sides[1].sets, 2);
  const d = E.makeCfg('x01', { start: 40, legs: 1, playOut: true }, ['a', 'b', 'c'].map(i => ({ ids: [i] })));
  const p = E.replay(d, [V(0), V(40, 1, 1), V(0), V(0), V(40, 1, 1)]);
  ok(p.over); eq(p.ranking, [1, 2, 0]);
});

test('X01 im Team: Mitglieder werfen abwechselnd', () => {
  const c = E.makeCfg('x01', { start: 501 }, [{ ids: ['a', 'b'] }, { ids: ['c'] }]);
  const st = E.replay(c, [V(60), V(1), V(100), V(1)]);
  eq(st.sides[0].score, 341); eq(st.st.a.pts, 60); eq(st.st.b.pts, 100); eq(E.who(st), 'a');
});

test('Summen-Prüfung', () => {
  const st = E.start(one('x01', { start: 169 }));
  ok(E.checkSum(st, 179)); ok(E.checkSum(st, 181)); ok(E.checkSum(st, 169)); eq(E.checkSum(st, 140), null);
  eq(E.maxAttempts(40, 0, 3, 'd', false), 3); eq(E.maxAttempts(100, 60, 3, 'd', false), 2); eq(E.maxAttempts(170, 60, 3, 'd', false), 0);
  eq(E.maxAttempts(501, 180, 3, 'd', false), 0);
});

test('Cricket: schliessen, punkten, gewinnen', () => {
  const st = E.replay(two('cricket'), [T(20), T(20), S(19)]);
  eq(st.sides[0].score, 60); eq(st.st.a.marks, 7);
  const all = [T(20), T(19), T(18), X, X, X, T(17), T(16), T(15), X, X, X, BULL, ['d', E.dart(25, 1)]];
  const w = E.replay(two('cricket'), all); ok(w.over); eq(w.winner, 0);
  // Alles zu, aber Rückstand: Spiel läuft weiter
  const l = E.replay(two('cricket'), [T(20), T(19), T(18), T(15), S(15), X, T(17), T(16), S(15), X, X, X, BULL, S(25), D(15)]);
  eq(l.over, false); eq(l.sides[1].score, 15);
});

test('Cut Throat: Punkte gehen an die Gegner', () => {
  const c = E.makeCfg('cutthroat', {}, ['a', 'b', 'c'].map(i => ({ ids: [i] })));
  const st = E.replay(c, [T(20), S(20), X, T(20), X, X, X, X, X, S(20)]);
  eq(st.sides.map(s => s.score), [0, 20, 40]);
});

test('Elimination: exakter Gleichstand wirft den Gegner zurück', () => {
  const st = E.replay(two('elim'), [V(60), V(60)]);
  eq(st.sides.map(s => s.score), [0, 60]); eq(st.st.b.resets, 1); eq(st.ev.t, 'reset');
  const o = E.replay(one('elim', { start: 100 }), [V(60), V(60), V(40, 1)]); ok(o.over); eq(o.log[1].bust, true);
});

test('Killer: erst eigenes Doppel, dann Leben nehmen', () => {
  const c = E.makeCfg('killer', { lives: 2 }, [{ ids: ['a'], num: 20 }, { ids: ['b'], num: 5 }, { ids: ['c'], num: 7 }]);
  const st = E.replay(c, [D(5), D(20), D(5), X, X, X, X, X, X, D(20), D(5), D(7)]);
  eq(st.sides.map(s => s.lives), [1, 0, 1]);
  const w = E.replay(c, [D(5), D(20), D(5), X, X, X, X, X, X, D(5), D(7), D(7)]); ok(w.over); eq(w.ranking, [0, 2, 1]); eq(w.st.a.kills, 4);
});

test('Shanghai, Around the Clock, Bob’s 27', () => {
  const sh = E.replay(two('shanghai'), [S(1), T(1), D(1)]); ok(sh.over); eq(sh.winner, 0); eq(sh.ev.t, 'shanghai');
  const tie = E.replay(two('shanghai', { rounds: 1 }), [S(1), X, X, S(1), X, X]); ok(tie.over); eq(tie.winner, -1);
  const c = one('atc', { rule: 'multi' }); eq(E.replay(c, [T(1), D(4)]).sides[0].pos, 5);
  const seq = Array.from({ length: 20 }, (_, i) => S(i + 1)); ok(!E.replay(one('atc'), seq).over); ok(E.replay(one('atc'), [...seq, S(25)]).over);
  eq(E.replay(one('atc', { rule: 'd' }), [S(1), D(1), D(3)]).sides[0].pos, 1);
  const b = E.replay(one('bobs'), [['h', 1], ['h', 0]]); eq(b.sides[0].score, 27 + 2 - 4);
  const max = E.replay(one('bobs'), Array(21).fill(['h', 3])); ok(max.over); eq(max.sides[0].score, 1437);
  ok(E.replay(one('bobs'), Array(6).fill(['h', 0])).over);
});

test('Catch 40 und 121', () => {
  let st = E.replay(one('catch40'), [V(61, 2, 1)]); eq([st.sides[0].score, st.sides[0].rest], [3, 62]);
  st = E.replay(one('catch40'), [V(0), V(61, 3, 1)]); eq(st.sides[0].score, 1);
  st = E.replay(one('catch40'), [V(0), V(0)]); eq([st.sides[0].score, st.sides[0].rest], [0, 62]);
  ok(E.replay(one('catch40', { count: 2 }), [V(61, 2, 1), V(62, 3, 1)]).over);
  st = E.replay(one('c121'), [V(121, 3, 1)]); eq([st.sides[0].target, st.sides[0].best], [122, 121]);
  st = E.replay(one('c121'), [V(121, 3, 1), V(0), V(0), V(0)]); eq(st.sides[0].target, 121);
  ok(E.replay(one('c121', { tries: 0 }), [V(121, 3, 1), ['e']]).over);
});

test('Rückgängig überspringt Bots, Bot-Aufnahme lässt sich ersetzen', () => {
  const c = E.makeCfg('x01', {}, [{ ids: ['a'] }, { ids: ['b'] }], { b: 5 });
  const ev = [V(60), S(20), S(5), S(1)];
  eq(E.undo(c, ev), []); eq(E.takeBackBot(c, ev), [V(60)]); eq(E.takeBackBot(c, [V(60)]), null);
});

test('Bots spielen jeden Modus zu Ende', () => {
  for (const mode of Object.keys(E.MODES)) for (let seed = 1; seed <= 25; seed++) {
    const r = rnd(seed), n = 2 + seed % 3, ids = ['a', 'b', 'c', 'd'].slice(0, n), lv = Object.fromEntries(ids.map((i, k) => [i, 1 + (seed + k * 3) % 12]));
    const cfg = E.makeCfg(mode, seed % 2 ? {} : { playOut: true }, ids.map(i => ({ ids: [i] })), lv, r), ev = [], st = E.start(cfg);
    while (!st.over && ev.length < 60000) { const e = ['d', E.botDart(st, E.isBot(st), r)]; ev.push(e); E.apply(st, e); }
    ok(st.over, mode + ' ' + seed); eq(st.ranking.length, n); eq(E.replay(cfg, ev), st);
  }
});

test('Turniere gehen in jeder Grösse auf', () => {
  for (const type of ['ko', 'dko', 'rr']) for (let n = 2; n <= 16; n++) for (const flag of [false, true]) {
    const r = rnd(n * 7 + flag), players = Array.from({ length: n }, (_, i) => 'p' + i);
    const t = { type, players, matches: E.makeTour(type, players, { third: flag, double: flag }) };
    let v = E.viewTour(t), played = 0, g;
    while ((g = v.matches.find(m => m.ready))) { ok(g.pa !== g.pb); const w = r() < .5 ? 0 : 1; t.matches[g.i].res = { w, s: w ? [1, 3] : [3, 1] }; played++; v = E.viewTour(t); }
    ok(v.done, type + n); ok(players.includes(v.champion));
    if (type === 'ko') eq(played, n - 1 + (flag && n > 3 ? 1 : 0));
    if (type === 'rr') eq(played, n * (n - 1) / 2 * (flag ? 2 : 1));
    if (type === 'dko') { // Jeder ausser dem Sieger verliert genau zweimal
      const lost = {}; v.matches.filter(m => m.res).forEach(m => { lost[m.lose] = (lost[m.lose] || 0) + 1; });
      players.filter(p => p !== v.champion).forEach(p => eq(lost[p], 2, `${type}${n} ${p}`)); ok((lost[v.champion] || 0) < 2);
    }
  }
});

test('Gesprochene Zahlen', () => {
  const o = ['', 'ein', 'zwei', 'drei', 'vier', 'fünf', 'sechs', 'sieben', 'acht', 'neun', 'zehn', 'elf', 'zwölf', 'dreizehn', 'vierzehn', 'fünfzehn', 'sechzehn', 'siebzehn', 'achtzehn', 'neunzehn'];
  const t = ['', '', 'zwanzig', 'dreissig', 'vierzig', 'fünfzig', 'sechzig', 'siebzig', 'achtzig', 'neunzig'];
  const w = n => n >= 100 ? 'hundert' + (n > 100 ? w(n - 100) : '') : n < 20 ? (n === 1 ? 'eins' : o[n]) : (n % 10 ? o[n % 10] + 'und' : '') + t[Math.floor(n / 10)];
  for (let n = 1; n <= 180; n++) { eq(E.spoken(w(n)), n); eq(E.spoken('Ein' + w(n)), n >= 100 ? n : E.spoken('Ein' + w(n))); }
  eq(E.spoken('140'), 140); eq(E.spoken('überworfen'), 0); eq(E.spoken('null'), 0); eq(E.spoken('hallo'), null);
});
