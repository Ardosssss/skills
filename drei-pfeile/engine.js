/* Drei Pfeile – Spiel-Logik ohne Oberfläche.
 * Ein Match ist eine Konfiguration plus eine Liste von Ereignissen. Der Spielstand entsteht immer
 * durch Abspielen dieser Liste, darum ist Rückgängig einfach "letztes Ereignis weg, neu abspielen".
 *
 * Ereignisse: ['d', code]              ein Dart (code = Segment*4 + Multiplikator, 0 = daneben)
 *             ['v', punkte, darts, dbl] ganze Aufnahme als Summe
 *             ['h', treffer]           Bob's 27: Anzahl getroffener Doppel
 *             ['e']                    Spiel von Hand beenden
 */
(function (root, make) {
  const api = make();
  if (typeof module === 'object' && module.exports) module.exports = api;
  else root.Engine = api;
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';

  /* ---------- Darts und Scheibe ---------- */
  const RING = [20, 1, 18, 4, 13, 6, 10, 15, 2, 17, 3, 19, 7, 16, 8, 11, 14, 9, 12, 5];
  const R = { bull: 6.35, outer: 15.9, t0: 99, t1: 107, d0: 162, d1: 170 };
  const dart = (s, m) => (s ? s * 4 + m : 0);
  const seg = c => c >> 2;
  const mul = c => c & 3;
  const val = c => seg(c) * mul(c);
  const label = c => {
    if (!c) return '0';
    const s = seg(c), m = mul(c);
    if (s === 25) return m === 2 ? 'Bull' : '25';
    return (m === 3 ? 'T' : m === 2 ? 'D' : '') + s;
  };
  function hitAt(x, y) { // Millimeter ab Mitte, y nach oben
    const r = Math.hypot(x, y);
    if (r <= R.bull) return dart(25, 2);
    if (r <= R.outer) return dart(25, 1);
    if (r > R.d1) return 0;
    const a = (Math.atan2(x, y) * 180 / Math.PI + 360 + 9) % 360;
    const s = RING[Math.floor(a / 18)];
    return dart(s, r >= R.d0 ? 2 : r >= R.t0 && r <= R.t1 ? 3 : 1);
  }
  function aimAt(c) {
    const s = seg(c), m = mul(c);
    if (s === 25) return [0, m === 2 ? 0 : 11];
    const a = RING.indexOf(s) * 18 * Math.PI / 180;
    const r = m === 3 ? 103 : m === 2 ? 166 : 134;
    return [Math.sin(a) * r, Math.cos(a) * r];
  }

  const ALL = [];
  for (let n = 20; n; n--) ALL.push(dart(n, 3));
  for (let n = 20; n; n--) ALL.push(dart(n, 1));
  ALL.push(dart(25, 1), dart(25, 2));
  for (let n = 20; n; n--) ALL.push(dart(n, 2));

  // Mit n Darts erreichbare Summen
  const SUMS = [new Set([0])];
  for (let n = 1; n < 4; n++) {
    const next = new Set();
    for (const a of SUMS[n - 1]) { next.add(a); for (const c of ALL) next.add(a + val(c)); }
    SUMS.push(next);
  }

  /* ---------- Checkout-Wege ---------- */
  const okOut = (c, out) => c > 0 && (out === 's' || mul(c) === 2 || (out === 'm' && mul(c) === 3));
  const DBL_COST = { 20: 0, 16: 0, 8: .1, 18: .15, 12: .2, 10: .2, 4: .3, 14: .4, 2: .5, 6: .5, 25: 2.5 };
  function costThrow(c) {
    const s = seg(c), m = mul(c);
    if (s === 25) return m === 2 ? 2.2 : 1.4;
    return m === 3 ? 1 + (20 - s) * .06 : m === 2 ? 2 : .2 + (20 - s) * .005;
  }
  const costLast = c => mul(c) === 2 ? DBL_COST[seg(c)] ?? .9 + (20 - seg(c)) * .02 : costThrow(c);
  const memo = new Map();
  function route(rest, n, out) {
    if (rest < 1 || n < 1 || rest > n * 60) return null;
    const key = rest * 100 + n * 10 + 'sdm'.indexOf(out);
    if (memo.has(key)) return memo.get(key);
    let best = null, cost = Infinity;
    for (const c of ALL) {
      const left = rest - val(c);
      if (left === 0 && okOut(c, out)) {
        const k = 1 + costLast(c);
        if (k < cost) { cost = k; best = [c]; }
      } else if (left > 0 && n > 1) {
        const sub = route(left, n - 1, out);
        if (sub) {
          const k = 1 + costThrow(c) + sub.cost;
          if (k < cost) { cost = k; best = [c, ...sub.darts]; }
        }
      }
    }
    const res = best && { darts: best, cost };
    memo.set(key, res);
    return res;
  }
  const checkout = (rest, n, out) => route(rest, n, out)?.darts || null;
  const minDarts = (rest, out) => [1, 2, 3].find(n => route(rest, n, out)) || 0;
  const oneDart = (rest, out) => rest > 0 && !!route(rest, 1, out);
  // Wie viele Darts einer Aufnahme können höchstens auf ein Finish-Feld gegangen sein?
  function maxAttempts(rest, pts, darts, out, bust) {
    for (let k = 0; k < darts; k++)
      for (const p of SUMS[k]) if ((bust || p <= pts) && oneDart(rest - p, out)) return darts - k;
    return 0;
  }

  /* ---------- Modi ---------- */
  const CRICKET = [20, 19, 18, 17, 16, 15, 25];
  const MODES = {
    x01: { name: 'X01', group: 'match', legs: true, teams: true, sum: true, max: 8,
      cfg: { start: 501, in: 's', out: 'd', legs: 3, sets: 1, playOut: false } },
    cricket: { name: 'Cricket', group: 'match', legs: true, teams: true, max: 8,
      cfg: { variant: 'std', legs: 1, sets: 1 } },
    cutthroat: { name: 'Cut Throat', group: 'match', legs: true, teams: true, max: 8, engine: 'cricket',
      cfg: { variant: 'cut', legs: 1, sets: 1 } },
    elim: { name: 'Elimination', group: 'party', teams: true, sum: true, max: 8,
      cfg: { start: 301, out: 's', playOut: false } },
    killer: { name: 'Killer', group: 'party', max: 8, min: 2, cfg: { lives: 3, field: 'd', self: true } },
    shanghai: { name: 'Shanghai', group: 'party', teams: true, max: 8, cfg: { rounds: 7 } },
    atc: { name: 'Around the Clock', group: 'party', teams: true, max: 8,
      cfg: { rule: 'any', bull: true, order: 'asc', playOut: false } },
    bobs: { name: 'Bob’s 27', group: 'training', teams: true, max: 8, cfg: { negative: false } },
    catch40: { name: 'Catch 40', group: 'training', teams: true, sum: true, max: 8, cfg: { count: 40 } },
    c121: { name: '121', group: 'training', teams: true, sum: true, max: 8, cfg: { fail: 'back', tries: 10 } },
  };
  const kind = cfg => MODES[cfg.mode].engine || cfg.mode;

  function shuffle(a, rng = Math.random) {
    a = a.slice();
    for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(rng() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; }
    return a;
  }

  /* sides: [{ids:[spielerId], start?, num?}]   bots: {spielerId: level} */
  function makeCfg(mode, opts, sides, bots, rng = Math.random) {
    const cfg = { mode, ...MODES[mode].cfg, ...opts, sides: sides.map(s => ({ ...s })), bots: bots || {} };
    if (mode === 'atc') {
      let seq = Array.from({ length: 20 }, (_, i) => i + 1);
      if (cfg.order === 'desc') seq.reverse();
      if (cfg.order === 'rnd') seq = shuffle(seq, rng);
      if (cfg.bull) seq.push(25);
      cfg.seq = seq;
    }
    if (mode === 'killer') {
      const taken = new Set(cfg.sides.map(s => s.num).filter(Boolean));
      const free = shuffle(Array.from({ length: 20 }, (_, i) => i + 1).filter(n => !taken.has(n)), rng);
      cfg.sides.forEach(s => { if (!s.num) s.num = free.pop(); });
    }
    return cfg;
  }

  /* ---------- Ablauf ---------- */
  const STAT = () => ({ darts: 0, pts: 0, f9d: 0, f9p: 0, vis: 0, s60: 0, s100: 0, s140: 0, s180: 0, hi: 0, da: 0, dh: 0,
    hf: 0, f100: 0, legs: 0, legsP: 0, sets: 0, best: 0, marks: 0, hits: 0, kills: 0, resets: 0, tries: 0, score: 0 });

  function start(cfg) {
    const k = kind(cfg);
    const st = { cfg, kind: k, cur: 0, turn: 0, leg: 1, set: 1, starter: 0, setStarter: 0, over: false, ranking: [], log: [], st: {},
      ev: null, sides: cfg.sides.map((s, i) => ({ i, ids: s.ids, mem: 0, legs: 0, sets: 0, place: 0, vis: 0 })) };
    cfg.sides.forEach(s => s.ids.forEach(id => { st.st[id] = STAT(); }));
    st.sides.forEach(s => initLeg(st, s));
    st.sides.forEach(s => s.ids.forEach(id => { st.st[id].legsP = 1; }));
    openVisit(st);
    return st;
  }

  function initLeg(st, s) {
    const c = st.cfg, own = c.sides[s.i];
    s.legDarts = 0; s.vis = 0;
    switch (st.kind) {
      case 'x01': s.score = own.start || c.start; s.in = c.in === 's'; break;
      case 'elim': s.score = own.start || 0; break;
      case 'cricket': s.marks = {}; CRICKET.forEach(n => { s.marks[n] = 0; }); s.score = 0; break;
      case 'atc': s.pos = 0; s.score = 0; break;
      case 'shanghai': s.score = 0; s.round = 0; break;
      case 'bobs': s.score = 27; s.round = 0; s.out = false; break;
      case 'catch40': s.score = 0; s.idx = 0; s.rest = 61; s.used = 0; s.done = false; break;
      case 'c121': s.target = 121; s.rest = 121; s.used = 0; s.tries = 0; s.hits = 0; s.best = 0; s.score = 121; s.done = false; break;
      case 'killer': s.num = own.num; s.lives = c.lives; s.killer = false; s.score = c.lives; s.out = false; break;
    }
  }

  const side = st => st.sides[st.cur];
  const who = st => { const s = side(st); return s.ids[s.mem % s.ids.length]; };
  const stat = st => st.st[who(st)];
  const restOf = (st, s) => st.kind === 'elim' ? st.cfg.start - s.score : st.kind === 'x01' ? s.score : s.rest;
  const outOf = st => st.cfg.out || 'd';
  const isBot = st => !st.over && st.cfg.bots[who(st)] || 0;

  function openVisit(st) {
    const s = side(st);
    st.v = { darts: [], pts: 0, marks: 0, hits: 0, da: 0, rest: restOf(st, s), score: s.score, in: s.in };
  }
  const active = s => !s.place && !s.out && !s.done;

  function closeVisit(st, info = {}) {
    const s = side(st), v = st.v, x = stat(st), n = info.n ?? v.darts.length;
    x.vis++; x.darts += n; s.legDarts += n; s.vis++;
    st.log.push({ side: st.cur, id: who(st), darts: v.darts.slice(), n, pts: info.pts ?? v.pts, marks: v.marks, hits: v.hits,
      bust: !!info.bust, fin: !!info.fin, rest: restOf(st, s), score: s.score, leg: st.leg, set: st.set, sum: !v.darts.length });
    s.mem++;
    st.turn++;
    if (st.over || info.stay) return;
    advance(st);
  }
  function advance(st) {
    for (let i = 1; i <= st.sides.length; i++) {
      const j = (st.cur + i) % st.sides.length;
      if (active(st.sides[j])) { st.cur = j; openVisit(st); return; }
    }
    finish(st);
  }
  // Rangliste nach Kennzahlen, Gleichstand teilt sich den Platz
  function finish(st, keys) {
    st.over = true;
    const k = keys || (s => [s.score]);
    const open = st.sides.filter(s => !s.place).sort((a, b) => cmp(k(b), k(a)));
    const base = st.sides.length - open.length;
    open.forEach((s, i) => { s.place = i && !cmp(k(s), k(open[i - 1])) ? open[i - 1].place : base + i + 1; });
    st.sides.forEach(s => s.ids.forEach(id => { if (!['x01', 'cricket'].includes(st.kind)) st.st[id].score = s.best || s.score; }));
    st.ranking = st.sides.slice().sort((a, b) => a.place - b.place).map(s => s.i);
    const top = st.sides.filter(s => s.place === 1);
    st.winner = top.length === 1 ? top[0].i : -1;
  }
  function cmp(a, b) { for (let i = 0; i < a.length; i++) if (a[i] !== b[i]) return a[i] < b[i] ? -1 : 1; return 0; }

  function winLeg(st) {
    const s = side(st), c = st.cfg;
    s.ids.forEach(id => {
      const x = st.st[id]; x.legs++;
      if (s.ids.length === 1 && (!x.best || s.legDarts < x.best)) x.best = s.legDarts;
    });
    s.legs++;
    st.ev = { t: 'leg', side: s.i, leg: st.leg, darts: s.legDarts };
    const needLegs = c.legs || 1, needSets = c.sets || 1;
    let newSet = false;
    if (s.legs >= needLegs) {
      s.sets++; newSet = true;
      s.ids.forEach(id => { st.st[id].sets++; });
      if (needSets > 1) st.ev = { t: 'set', side: s.i, set: st.set };
      if (s.sets >= needSets) {
        s.place = 1;
        finish(st, o => [o.sets, o.legs, st.kind === 'x01' ? -o.score : o.score]);
        st.ev = { t: 'match', side: s.i };
        return;
      }
    }
    const n = st.sides.length;
    if (newSet) {
      st.sides.forEach(o => { o.legs = 0; });
      st.set++; st.leg = 1; st.setStarter = (st.setStarter + 1) % n; st.starter = st.setStarter;
    } else { st.leg++; st.starter = (st.starter + 1) % n; }
    st.sides.forEach(o => { initLeg(st, o); o.ids.forEach(id => { st.st[id].legsP++; }); });
    st.cur = st.starter;
    openVisit(st);
  }
  // Ein Spieler ist fertig (Modi ohne Legs): sofort Ende oder Plätze ausspielen
  function sideDone(st) {
    const s = side(st);
    s.place = st.sides.filter(o => o.place).length + 1;
    st.ev = { t: s.place === 1 ? 'match' : 'place', side: s.i, place: s.place };
    const left = st.sides.filter(o => !o.place);
    if (!st.cfg.playOut || left.length <= 1) {
      const c = st.cfg;
      finish(st, o => st.kind === 'x01' ? [-o.score] : st.kind === 'atc' ? [o.pos] : [o.score]);
      if (c.playOut && left.length === 1) st.ev = { t: 'match', side: st.winner };
    } else advance(st);
  }

  /* ---------- Punkte sammeln: X01 und Elimination ---------- */
  function bookScore(st, pts, n, bust) {
    const x = stat(st), s = side(st);
    x.pts += pts;
    if (st.kind === 'x01' && s.legDarts < 9) { x.f9p += pts; x.f9d += Math.min(n, 9 - s.legDarts); }
    if (pts > x.hi) x.hi = pts;
    if (pts === 180) x.s180++; else if (pts >= 140) x.s140++; else if (pts >= 100) x.s100++; else if (pts >= 60) x.s60++;
    st.ev = bust ? { t: 'bust', side: s.i } : pts === 180 ? { t: '180', side: s.i } : { t: 'visit', side: s.i, pts };
  }
  function setRest(st, s, rest) { if (st.kind === 'elim') s.score = st.cfg.start - rest; else if (st.kind === 'x01') s.score = rest; else s.rest = rest; }

  function endCount(st, { pts, n, bust, fin, da }) {
    const s = side(st), x = stat(st), v = st.v;
    if (bust) { setRest(st, s, v.rest); s.in = v.in; pts = 0; n = 3; }
    if (outOf(st) !== 's') x.da += da;
    if (fin) {
      if (outOf(st) !== 's') x.dh++;
      if (v.rest > x.hf) x.hf = v.rest;
      if (v.rest >= 100) x.f100++;
    }
    if (st.kind === 'x01' || st.kind === 'elim') {
      bookScore(st, pts, n, bust);
      if (st.kind === 'elim' && !fin && !bust && s.score > 0)
        st.sides.forEach(o => {
          if (o !== s && !o.place && o.score === s.score) { o.score = 0; x.resets++; st.ev = { t: 'reset', side: s.i, hit: o.i }; }
        });
      if (!fin) return closeVisit(st, { pts, n, bust });
      closeVisit(st, { pts, n, fin, stay: true });
      if (st.kind === 'x01' && !(st.cfg.playOut && st.cfg.legs === 1 && (st.cfg.sets || 1) === 1 && st.sides.length > 2)) {
        s.mem--; winLeg(st); s.mem++;
      } else {
        s.ids.forEach(id => { st.st[id].legs++; if (s.ids.length === 1) st.st[id].best = s.legDarts; });
        sideDone(st);
      }
      return;
    }
    // Catch 40 und 121
    x.pts += pts;
    s.used += n;
    const limit = st.kind === 'catch40' ? 6 : 9;
    st.ev = bust ? { t: 'bust', side: s.i } : { t: 'visit', side: s.i, pts };
    closeVisit(st, { pts, n, bust, fin, stay: true });
    if (fin || s.used >= limit) {
      x.tries++;
      if (fin) x.hits++;
      if (st.kind === 'catch40') {
        const got = fin ? (s.used <= 2 ? 3 : s.used === 3 ? 2 : 1) : 0;
        s.score += got; s.idx++;
        st.ev = { t: fin ? 'got' : 'miss', side: s.i, pts: got, target: 60 + s.idx };
        if (s.idx >= st.cfg.count) s.done = true;
        s.rest = 61 + s.idx;
      } else {
        const was = s.target;
        if (fin) { s.hits++; s.best = Math.max(s.best, s.target); s.target = Math.min(170, s.target + 1); }
        else if (st.cfg.fail === 'reset') s.target = 121;
        else if (st.cfg.fail === 'back') s.target = Math.max(121, s.target - 1);
        s.tries++; s.rest = s.target; s.score = s.target;
        st.ev = { t: fin ? 'got' : 'miss', side: s.i, target: was, next: s.target };
        if (st.cfg.tries && s.tries >= st.cfg.tries) s.done = true;
      }
      s.used = 0;
    }
    if (st.sides.every(o => o.done)) finish(st, st.kind === 'c121' ? o => [o.best, o.hits] : undefined);
    else advance(st);
    if (st.over) st.ev = { t: 'match', side: st.winner };
  }

  function countDart(st, c) {
    const s = side(st), v = st.v, out = outOf(st), r = restOf(st, s);
    v.darts.push(c);
    let gain = val(c);
    if (st.kind === 'x01' && !s.in) {
      if (c && (mul(c) === 2 || (st.cfg.in === 'm' && mul(c) === 3))) s.in = true; else gain = 0;
    }
    const live = st.kind !== 'x01' || s.in;
    if (live && oneDart(r, out)) v.da++;
    const left = r - gain;
    const fin = left === 0 && okOut(c, out);
    const bust = left < 0 || (left === 0 && !fin) || (left === 1 && out !== 's');
    if (bust) return endCount(st, { pts: 0, n: 3, bust: true, da: v.da });
    setRest(st, s, left);
    v.pts += gain;
    if (fin || v.darts.length === 3) endCount(st, { pts: v.pts, n: v.darts.length, fin, da: v.da });
  }
  function countSum(st, pts, n, da) {
    const s = side(st), out = outOf(st), r = restOf(st, s);
    const left = r - pts, bust = left < 0 || (left === 1 && out !== 's');
    if (bust) return endCount(st, { pts: 0, n: 3, bust: true, da: da || 0 });
    if (pts && st.kind === 'x01') s.in = true;
    setRest(st, s, left);
    const fin = left === 0;
    st.v.pts = pts;
    endCount(st, { pts, n: fin ? n || 3 : 3, fin, da: fin && out !== 's' ? Math.max(1, da || 1) : da || 0 });
  }
  /* Prüft eine Summe vor dem Verbuchen. Liefert null, wenn alles passt, sonst den Grund. */
  function checkSum(st, pts) {
    if (!Number.isInteger(pts) || pts < 0 || pts > 180) return 'Eine Aufnahme zählt 0 bis 180.';
    if (!SUMS[3].has(pts)) return pts + ' ist mit drei Darts nicht möglich.';
    const s = side(st), r = restOf(st, s);
    if (st.kind === 'x01' && !s.in && pts > 170) return 'Mit Eröffnungs-Doppel sind höchstens 170 möglich.';
    if (pts === r && !route(r, 3, outOf(st))) return r + ' lässt sich nicht in einer Aufnahme checken.';
    return null;
  }

  /* ---------- Übrige Modi, Dart für Dart ---------- */
  const PLAY = {
    x01: countDart, elim: countDart, catch40: countDart, c121: countDart,
    cricket(st, c) {
      const s = side(st), v = st.v, x = stat(st), n = seg(c), how = st.cfg.variant;
      v.darts.push(c);
      if (CRICKET.includes(n)) {
        const open = Math.max(0, 3 - s.marks[n]), use = Math.min(open, mul(c)), extra = mul(c) - use;
        s.marks[n] += use;
        let counted = use;
        const others = st.sides.filter(o => o !== s && o.marks[n] < 3);
        if (extra && others.length && how !== 'no') {
          counted += extra;
          if (how === 'cut') others.forEach(o => { o.score += extra * n; });
          else { s.score += extra * n; v.pts += extra * n; }
        }
        x.marks += counted; v.marks += counted;
      }
      const closed = CRICKET.every(k => s.marks[k] >= 3);
      const lead = st.sides.every(o => o === s || how === 'no' || (how === 'cut' ? s.score <= o.score : s.score >= o.score));
      if (closed && lead) {
        closeVisit(st, { fin: true, stay: true });
        s.mem--; winLeg(st); s.mem++;
      } else if (v.darts.length === 3) { st.ev = { t: 'visit', side: s.i, marks: v.marks }; closeVisit(st); }
    },
    atc(st, c) {
      const s = side(st), v = st.v, seq = st.cfg.seq, target = seq[s.pos], rule = st.cfg.rule, m = mul(c);
      v.darts.push(c);
      const ok = seg(c) === target && (rule === 'any' || rule === 'multi' || (target === 25 ? rule === 't' || m === 2 : m === (rule === 'd' ? 2 : 3)));
      if (ok) {
        const last = seq.length - 1;
        s.pos = s.pos === last ? seq.length : Math.min(last, s.pos + (rule === 'multi' ? m : 1));
        s.score = s.pos; v.hits++; stat(st).hits++;
      }
      if (s.pos >= seq.length) {
        closeVisit(st, { fin: true, stay: true });
        s.ids.forEach(id => { if (s.ids.length === 1) st.st[id].best = s.legDarts; });
        sideDone(st);
      } else if (v.darts.length === 3) { st.ev = { t: 'visit', side: s.i, hits: v.hits }; closeVisit(st); }
    },
    shanghai(st, c) {
      const s = side(st), v = st.v, target = s.round + 1;
      v.darts.push(c);
      if (seg(c) === target) { s.score += val(c); v.pts += val(c); v.hits++; stat(st).hits++; stat(st).pts += val(c); }
      if (v.darts.length < 3) return;
      const all = [1, 2, 3].every(m => v.darts.includes(dart(target, m)));
      closeVisit(st, { stay: true, fin: all });
      s.round++;
      if (all) { s.place = 1; finish(st); st.ev = { t: 'shanghai', side: s.i }; return; }
      if (s.round >= st.cfg.rounds) s.done = true;
      st.ev = { t: 'visit', side: s.i, pts: v.pts };
      if (st.sides.every(o => o.done)) { finish(st); st.ev = { t: 'match', side: st.winner }; } else advance(st);
    },
    bobs(st, c) {
      const v = st.v, target = side(st).round === 20 ? 25 : side(st).round + 1;
      v.darts.push(c);
      if (c === dart(target, 2)) v.hits++;
      if (v.darts.length === 3) bobsEnd(st, v.hits);
    },
    killer(st, c) {
      const s = side(st), v = st.v, x = stat(st), f = st.cfg.field;
      v.darts.push(c);
      const counts = c && (f === 'any' || mul(c) === (f === 'd' ? 2 : 3));
      const o = counts && st.sides.find(p => p.num === seg(c) && !p.out);
      if (o) {
        if (o === s) {
          if (!s.killer) { s.killer = true; st.ev = { t: 'killer', side: s.i }; }
          else if (st.cfg.self) hurt(st, s, s);
        } else if (s.killer) { hurt(st, o, s); x.kills++; v.hits++; }
      }
      const alive = st.sides.filter(p => !p.out);
      if (alive.length === 1) {
        closeVisit(st, { stay: true, fin: alive[0] === s });
        alive[0].place = 1; finish(st); st.ev = { t: 'match', side: alive[0].i };
      } else if (v.darts.length === 3 || s.out) closeVisit(st);
    },
  };
  function hurt(st, o, by) {
    o.lives--; o.score = o.lives;
    st.ev = { t: 'life', side: by.i, hit: o.i };
    if (o.lives <= 0) { o.out = true; o.place = st.sides.filter(p => !p.out).length + 1; st.ev = { t: 'out', side: by.i, hit: o.i }; }
  }
  function bobsEnd(st, hits) {
    const s = side(st), x = stat(st), v = st.v, target = s.round === 20 ? 25 : s.round + 1;
    const pts = hits ? hits * target * 2 : -target * 2;
    s.score += pts; v.pts = pts; v.hits = hits; x.hits += hits; x.da += 3; x.dh += hits;
    closeVisit(st, { n: 3, stay: true });
    s.round++;
    st.ev = { t: 'visit', side: s.i, pts };
    if (s.score <= 0 && !st.cfg.negative) { s.out = true; st.ev = { t: 'out', side: s.i, hit: s.i }; }
    else if (s.round > 20) s.done = true;
    if (st.sides.every(o => o.out || o.done)) { finish(st, o => [o.out ? 0 : 1, o.score, o.round]); st.ev = { t: 'match', side: st.winner }; }
    else advance(st);
  }

  function apply(st, e) {
    if (st.over) return st;
    st.ev = null;
    if (e[0] === 'd') PLAY[st.kind](st, e[1]);
    else if (e[0] === 'v') countSum(st, e[1], e[2], e[3]);
    else if (e[0] === 'h') bobsEnd(st, e[1]);
    else if (e[0] === 'e') { finish(st, st.kind === 'c121' ? o => [o.best, o.hits] : undefined); st.ev = { t: 'match', side: st.winner }; }
    return st;
  }
  const replay = (cfg, events) => events.reduce(apply, start(cfg));
  // Nimmt den letzten eigenen Schritt zurück und überspringt dabei alles, was Bots geworfen haben.
  function undo(cfg, events) {
    const ev = events.slice();
    if (!ev.length) return ev;
    const botOnly = cfg.sides.every(s => s.ids.every(id => cfg.bots[id]));
    do ev.pop(); while (!botOnly && ev.length && isBot(replay(cfg, ev)));
    return ev;
  }
  // Entfernt die letzte Bot-Aufnahme, damit sie von Hand eingetragen werden kann.
  function takeBackBot(cfg, events) {
    const ev = events.slice();
    let seen = false;
    while (ev.length) {
      ev.pop();
      const st = replay(cfg, ev);
      if (isBot(st)) { seen = true; if (!st.v.darts.length) return ev; }
      else if (seen) break;
    }
    return null;
  }

  /* ---------- Bot: zielt auf ein Feld, die Streuung hängt von der Stufe ab ---------- */
  const SIGMA = [0, 36, 29.5, 25, 21, 18.2, 15.9, 13.8, 12, 10.6, 9.4, 8.2, 7.2];
  const BOT_AVG = [0, 20, 26, 32, 38, 43, 49, 57, 64, 72, 78, 86, 95]; // gemessen über je 300 Legs 501 Double Out
  const LEVELS = SIGMA.length - 1;
  const gauss = rng => Math.sqrt(-2 * Math.log(1 - rng())) * Math.cos(2 * Math.PI * rng());
  function throwAt(target, sigma, rng = Math.random) {
    const [x, y] = aimAt(target);
    return hitAt(x + gauss(rng) * sigma, y + gauss(rng) * sigma);
  }
  function botAim(st, rng = Math.random) {
    const s = side(st), v = st.v, left = 3 - v.darts.length, T = n => dart(n, 3);
    switch (st.kind) {
      case 'x01': case 'elim': case 'catch40': case 'c121': {
        if (st.kind === 'x01' && !s.in) return dart(20, 2);
        const r = restOf(st, s), out = outOf(st), way = route(r, left, out);
        if (way) return way.darts[0];
        if (out === 's') return r > 60 ? T(20) : dart(Math.min(20, r - 1) || 1, 1);
        if (r > 180) return T(20);
        // Kein Finish mehr möglich: auf ein gutes Doppel stellen
        let best = T(20), score = -Infinity;
        for (const c of [T(20), T(19), T(18), T(17), ...Array.from({ length: 20 }, (_, i) => dart(20 - i, 1))]) {
          const l = r - val(c);
          if (l < 2) continue;
          const next = route(l, 3, out);
          const k = (next ? 10 - next.cost : 0) + val(c) / 100 - (r - seg(c) * 3 < 2 && mul(c) === 3 ? 5 : 0);
          if (k > score) { score = k; best = c; }
        }
        return best;
      }
      case 'cricket': {
        const cut = st.cfg.variant === 'cut', others = st.sides.filter(o => o !== s);
        const mine = CRICKET.filter(n => s.marks[n] >= 3 && others.some(o => o.marks[n] < 3));
        const todo = CRICKET.filter(n => s.marks[n] < 3);
        const behind = st.cfg.variant !== 'no' && others.some(o => cut ? o.score < s.score : o.score > s.score);
        const n = (behind || !todo.length) && mine.length ? mine[0] : todo[0] ?? 20;
        return n === 25 ? dart(25, 2) : T(n);
      }
      case 'atc': {
        const n = st.cfg.seq[s.pos], r = st.cfg.rule;
        return n === 25 ? dart(25, 2) : dart(n, r === 'any' ? 1 : r === 'd' ? 2 : 3);
      }
      case 'shanghai': {
        const n = s.round + 1, open = [3, 1, 2].filter(m => !v.darts.includes(dart(n, m)));
        return dart(n, open.length <= left ? open[0] : 3);
      }
      case 'bobs': return dart(s.round === 20 ? 25 : s.round + 1, 2);
      case 'killer': {
        const m = st.cfg.field === 'd' ? 2 : st.cfg.field === 't' ? 3 : 1;
        if (!s.killer) return dart(s.num, m);
        const foes = st.sides.filter(o => o !== s && !o.out);
        const danger = foes.filter(o => o.killer), pool = danger.length ? danger : foes;
        return dart(pool[Math.floor(rng() * pool.length)].num, m);
      }
    }
  }
  function botDart(st, level, rng = Math.random) {
    const form = .88 + rng() * .24;
    return throwAt(botAim(st, rng), SIGMA[Math.max(1, Math.min(LEVELS, level))] * form, rng);
  }

  /* ---------- Turniere ---------- */
  const BYE = '-';
  function seeds(size) { let a = [1]; while (a.length < size) { const n = a.length * 2 + 1; a = a.flatMap(s => [s, n - s]); } return a; }
  function makeTour(type, ids, opt = {}) {
    const m = [], add = (part, round, a, b, extra) => { m.push({ part, round, a, b, res: null, ...extra }); return m.length - 1; };
    if (type === 'rr') {
      const list = ids.length % 2 ? [...ids, BYE] : ids.slice(), n = list.length;
      for (let r = 0; r < n - 1; r++) {
        for (let i = 0; i < n / 2; i++) {
          const x = list[i], y = list[n - 1 - i];
          if (x !== BYE && y !== BYE) add('rr', r + 1, { p: r % 2 ? y : x }, { p: r % 2 ? x : y });
        }
        list.splice(1, 0, list.pop());
      }
      if (opt.double) m.slice().forEach(g => add('rr', g.round + n - 1, g.b, g.a));
      return m;
    }
    let size = 2; while (size < ids.length) size *= 2;
    const slots = seeds(size).map(s => ({ p: ids[s - 1] ?? BYE }));
    let cur = [], round = 1;
    for (let i = 0; i < size; i += 2) cur.push(add('w', 1, slots[i], slots[i + 1]));
    const wb = [cur];
    while (cur.length > 1) {
      round++;
      const next = [];
      for (let i = 0; i < cur.length; i += 2) next.push(add('w', round, { w: cur[i] }, { w: cur[i + 1] }));
      wb.push(cur = next);
    }
    const final = cur[0];
    if (type === 'ko') {
      if (opt.third && wb.length > 1) { const [x, y] = wb[wb.length - 2]; add('third', round, { l: x }, { l: y }); }
      return m;
    }
    let lb = wb[0].map(i => ({ l: i })), lr = 0;
    for (let r = 1; r < wb.length; r++) {
      const inner = []; lr++;
      for (let i = 0; i < lb.length; i += 2) inner.push({ w: add('l', lr, lb[i], lb[i + 1]) });
      const drop = wb[r].map(i => ({ l: i })); if (r % 2) drop.reverse(); lr++;
      lb = inner.map((x, i) => ({ w: add('l', lr, x, drop[i]) }));
    }
    const g1 = add('gf', 1, { w: final }, lb[0]);
    add('gf', 2, { w: g1 }, { l: g1 }, { onlyIfB: g1 });
    return m;
  }
  /* Löst jede Paarung auf. pa/pb: Spieler, BYE oder undefined (noch offen). */
  function viewTour(t) {
    const out = [];
    t.matches.forEach((g, i) => {
      const get = s => s.p !== undefined ? s.p : s.w !== undefined ? out[s.w].win : out[s.l].lose;
      const v = { i, part: g.part, round: g.round, res: g.res, pa: get(g.a), pb: get(g.b) };
      if (g.onlyIfB !== undefined) {
        const f = out[g.onlyIfB];
        if (f.win === undefined || f.win === f.pa) { v.skip = f.win !== undefined; v.pa = v.pb = undefined; if (v.skip) v.win = f.win; out.push(v); return; }
      }
      if (v.pa === BYE || v.pb === BYE) {
        if (v.pa !== undefined && v.pb !== undefined) { v.bye = true; v.win = v.pa === BYE ? v.pb : v.pa; v.lose = BYE; }
      } else if (v.pa !== undefined && v.pb !== undefined) {
        v.ready = !g.res;
        if (g.res) { v.win = g.res.w ? v.pb : v.pa; v.lose = g.res.w ? v.pa : v.pb; }
      }
      out.push(v);
    });
    const done = out.every(v => v.bye || v.skip || v.res);
    const res = { matches: out, done, champion: null };
    if (t.type === 'rr') {
      const row = {}; t.players.forEach(p => { row[p] = { p, played: 0, won: 0, lf: 0, la: 0, pts: 0 }; });
      out.filter(v => v.res).forEach(v => {
        [[v.pa, 0], [v.pb, 1]].forEach(([p, k]) => {
          const r = row[p]; r.played++; r.lf += v.res.s[k]; r.la += v.res.s[1 - k];
          if (v.res.w === k) { r.won++; r.pts += 2; }
        });
      });
      const duel = (a, b) => out.filter(v => v.res && [v.pa, v.pb].includes(a.p) && [v.pa, v.pb].includes(b.p)).reduce((n, v) => n + (v.win === a.p ? -1 : 1), 0);
      res.table = Object.values(row).sort((a, b) => b.pts - a.pts || (b.lf - b.la) - (a.lf - a.la) || b.lf - a.lf || duel(a, b));
      if (done && out.length) res.champion = res.table[0].p;
    } else if (done) {
      const f = out.filter(v => v.part === (t.type === 'ko' ? 'w' : 'gf'));
      res.champion = f[f.length - 1].win;
    }
    return res;
  }

  /* ---------- Gesprochene Zahlen (Deutsch) ---------- */
  const ONES = { null: 0, ein: 1, eins: 1, eine: 1, zwei: 2, zwo: 2, drei: 3, vier: 4, fuenf: 5, sechs: 6, sieben: 7, acht: 8, neun: 9,
    zehn: 10, elf: 11, zwoelf: 12, dreizehn: 13, vierzehn: 14, fuenfzehn: 15, sechzehn: 16, siebzehn: 17, achtzehn: 18, neunzehn: 19 };
  const TENS = { zwanzig: 20, dreissig: 30, vierzig: 40, fuenfzig: 50, sechzig: 60, siebzig: 70, achtzig: 80, neunzig: 90 };
  function spoken(text) {
    const t = String(text).toLowerCase().replace(/ä/g, 'ae').replace(/ö/g, 'oe').replace(/ü/g, 'ue').replace(/ß/g, 'ss');
    const d = t.match(/\d+/g);
    if (d) return +d[d.length - 1];
    if (/ueberworfen|bust|nichts|daneben/.test(t)) return 0;
    let w = t.replace(/[^a-z]/g, ''), n = 0;
    const h = w.match(/^(ein)?hundert(und)?/);
    if (h) { n = 100; w = w.slice(h[0].length); if (!w) return n; }
    if (w in ONES) return n + ONES[w];
    if (w in TENS) return n + TENS[w];
    const p = w.match(/^(.+?)und(.+)$/);
    if (p && p[1] in ONES && p[2] in TENS) return n + ONES[p[1]] + TENS[p[2]];
    return null;
  }

  return { RING, R, CRICKET, MODES, LEVELS, SIGMA, BOT_AVG, BYE, SUMS, dart, seg, mul, val, label, hitAt, aimAt, throwAt, checkout, minDarts, oneDart, maxAttempts,
    makeCfg, start, apply, replay, undo, takeBackBot, who, side, restOf, outOf, isBot, checkSum, botAim, botDart, shuffle, makeTour, viewTour, spoken };
});
