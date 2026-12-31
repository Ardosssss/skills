/* Drei Pfeile – Oberfläche */
{
'use strict';
const E = window.Engine, S = window.Store, $ = s => document.querySelector(s);
const esc = v => String(v ?? '').replace(/[&<>"']/g, c => `&#${c.charCodeAt(0)};`);
const f1 = n => (Math.round(n * 10) / 10).toFixed(1);
const pct = (a, b) => b ? Math.round(a / b * 100) + ' %' : '–';
const svg = d => `<svg viewBox="0 0 24 24" aria-hidden="true"><path d="${d}"/></svg>`;
const I = {
  play: svg('M12 3v18M3 12h18M12 7a5 5 0 1 0 0 10 5 5 0 0 0 0-10z'), stat: svg('M4 20V10M10 20V4M16 20v-7M21 20H3'),
  cup: svg('M7 4h10v5a5 5 0 0 1-10 0zM7 6H4c0 3 1 4 3 4M17 6h3c0 3-1 4-3 4M12 14v6M8 20h8'), ppl: svg('M9 11a3.5 3.5 0 1 0 0-7 3.5 3.5 0 0 0 0 7zM2.5 20a6.5 6.5 0 0 1 13 0M16 4.5a3.5 3.5 0 0 1 0 6M18 14a6.5 6.5 0 0 1 3.500 6'),
  set: svg('M4 7h10M18 7h2M4 17h2M10 17h10M16 4.500v5M8 14.500v5'), go: svg('M9 5l7 7-7 7'), undo: svg('M9 7L4 12l5 5M4 12h10a6 6 0 0 1 6 6'),
  menu: svg('M4 7h16M4 12h16M4 17h16'), back: svg('M15 5l-7 7 7 7'), up: svg('M12 19V5M6 11l6-6 6 6'), x: svg('M6 6l12 12M18 6L6 18'),
  mic: svg('M12 3a3 3 0 0 0-3 3v5a3 3 0 0 0 6 0V6a3 3 0 0 0-3-3zM5 11a7 7 0 0 0 14 0M12 18v3'),
};
const TABS = [['spielen', 'Spielen', I.play], ['statistik', 'Statistik', I.stat], ['turniere', 'Turniere', I.cup], ['spieler', 'Spieler', I.ppl], ['optionen', 'Optionen', I.set]];

/* ---------- Modi: Beschreibung, Regeln, Einstellungen ---------- */
const OUT = [['s', 'Straight'], ['d', 'Double'], ['m', 'Master']];
const legOpts = [{ k: 'legs', l: 'Legs zum Satz- oder Matchgewinn', min: 1, max: 21 }, { k: 'sets', l: 'Sätze zum Matchgewinn', min: 1, max: 13 }];
const playOut = { k: 'playOut', l: 'Plätze ausspielen, bis alle fertig sind', bool: 1 };
const INFO = {
  x01: { d: 'Von 501 oder jeder anderen Zahl auf null',
    r: 'Jeder startet mit derselben Zahl und zieht seine Treffer ab. Wer zuerst genau auf null kommt, gewinnt das Leg. Bei Double Out muss der letzte Dart ein Doppel oder das Bull treffen, bei Master Out auch ein Triple. Wer zu viel wirft, hat überworfen: Die Aufnahme zählt nicht.',
    o: [{ k: 'start', l: 'Startpunkte', v: [101, 170, 201, 301, 401, 501, 701, 1001], free: [2, 9999] }, { k: 'in', l: 'Beginnen mit', v: OUT }, { k: 'out', l: 'Beenden mit', v: OUT }, ...legOpts, { ...playOut, if: d => d.opts.legs === 1 && d.opts.sets === 1 && d.ids.length > 2 }] },
  cricket: { d: '15 bis 20 und Bull schliessen und punkten',
    r: 'Es zählen nur 15 bis 20 und das Bull. Drei Treffer schliessen ein Feld, ein Triple zählt dreifach. Wer ein Feld geschlossen hat, sammelt dort Punkte, bis alle anderen es auch geschlossen haben. Gewonnen hat, wer alles geschlossen hat und nicht zurückliegt.',
    o: [{ k: 'variant', l: 'Wertung', v: [['std', 'Mit Punkten'], ['no', 'Ohne Punkte']] }, ...legOpts] },
  cutthroat: { d: 'Cricket, bei dem die Punkte die Gegner treffen',
    r: 'Wie Cricket, aber überzählige Treffer schreiben den Gegnern Punkte auf, die das Feld noch offen haben. Gewonnen hat, wer alles geschlossen und die wenigsten Punkte hat.', o: legOpts },
  elim: { d: 'Hochzählen und andere auf null werfen',
    r: 'Alle zählen von null hoch, das Ziel muss genau erreicht werden. Steht am Ende deiner Aufnahme dieselbe Zahl wie bei einem Gegner, fällt dieser auf null zurück. Wer über das Ziel wirft, hat überworfen.',
    o: [{ k: 'start', l: 'Zielzahl', v: [101, 201, 301, 501], free: [20, 9999] }, { k: 'out', l: 'Beenden mit', v: OUT }, { ...playOut, if: d => d.ids.length > 2 }] },
  killer: { d: 'Eigenes Doppel treffen, dann Leben nehmen',
    r: 'Jeder bekommt eine Zahl. Triff zuerst dein eigenes Feld, dann bist du Killer. Als Killer nimmt jeder Treffer auf das Feld eines Gegners ihm ein Leben. Wer zuletzt übrig ist, gewinnt.',
    o: [{ k: 'lives', l: 'Leben', min: 1, max: 9 }, { k: 'field', l: 'Zählendes Feld', v: [['d', 'Doppel'], ['t', 'Triple'], ['any', 'Ganze Zahl']] }, { k: 'self', l: 'Eigentreffer kosten ein Leben', bool: 1 }] },
  shanghai: { d: 'Jede Runde zählt nur eine Zahl',
    r: 'In Runde 1 zählt nur die 1, in Runde 2 nur die 2 und so weiter. Am Ende gewinnt die höchste Summe. Wer in einer Aufnahme Single, Doppel und Triple der Zahl trifft, gewinnt sofort.',
    o: [{ k: 'rounds', l: 'Runden', v: [7, 10, 15, 20] }] },
  atc: { d: 'Alle Zahlen der Reihe nach treffen',
    r: 'Triff die Zahlen der Reihe nach. Weiter geht es erst nach einem Treffer. Wer zuerst durch ist, gewinnt.',
    o: [{ k: 'rule', l: 'Was zählt', v: [['any', 'Ganze Zahl'], ['d', 'Nur Doppel'], ['t', 'Nur Triple'], ['multi', 'Doppel 2, Triple 3 Schritte']] }, { k: 'order', l: 'Reihenfolge', v: [['asc', '1 bis 20'], ['desc', '20 bis 1'], ['rnd', 'Zufällig']] }, { k: 'bull', l: 'Zum Schluss das Bull', bool: 1 }, { ...playOut, if: d => d.ids.length > 2 }] },
  bobs: { d: 'Doppel-Training mit 27 Startpunkten',
    r: 'Du startest mit 27 Punkten und wirfst je drei Darts auf Doppel 1 bis 20 und das Bull. Jeder Treffer bringt den Wert des Doppels. Triffst du keines, verlierst du den Wert einmal. Bei null oder darunter ist Schluss.',
    o: [{ k: 'negative', l: 'Auch unter null weiterspielen', bool: 1 }] },
  catch40: { d: 'Vierzig Checkouts von 61 bis 100',
    r: 'Checke alle Zahlen von 61 bis 100 mit Double Out. Für jede hast du sechs Darts. Mit zwei Darts gibt es 3 Punkte, mit drei Darts 2 Punkte, mit vier bis sechs Darts 1 Punkt.',
    o: [{ k: 'count', l: 'Anzahl Checkouts', v: [10, 20, 40] }] },
  c121: { d: 'Checkout-Leiter ab 121 mit neun Darts',
    r: 'Du hast neun Darts, um 121 mit Double Out zu checken. Schaffst du es, kommt 122 und so weiter bis 170. Es zählt die höchste geschaffte Zahl.',
    o: [{ k: 'fail', l: 'Wenn es nicht klappt', v: [['back', 'Eins zurück'], ['reset', 'Zurück auf 121'], ['stay', 'Nochmal']] }, { k: 'tries', l: 'Versuche', v: [[5, '5'], [10, '10'], [20, '20'], [0, 'Endlos']] }] },
};
const GROUPS = [['match', 'Match'], ['party', 'Runde'], ['training', 'Training']];
const modeName = c => c.mode === 'x01' ? String(c.start) : E.MODES[c.mode].name;
const isCount = m => ['x01', 'elim', 'catch40', 'c121'].includes(m);

/* ---------- Hilfen ---------- */
const botLevel = id => /^bot:(\d+)/.test(id) ? +id.split(':')[1] : 0;
const names = {};
const botName = id => { const [, l, n] = id.split(':'); return 'Bot ' + l + (n > 1 ? ' ' + String.fromCharCode(64 + +n) : ''); };
const count = (n, one, many) => `${n} ${n === 1 ? one : many}`;
const name = id => botLevel(id) ? botName(id) : S.players.find(p => p.id === id)?.name || names[id] || 'Gelöscht';
const sideName = ids => ids.map(name).join(' & ');
const day = (t, o = { day: 'numeric', month: 'short' }) => new Date(t).toLocaleDateString('de-CH', o);
let toastT, flashT;
function toast(t) { $('#toast').innerHTML = `<span>${esc(t)}</span>`; clearTimeout(toastT); toastT = setTimeout(() => { $('#toast').innerHTML = ''; }, 3200); }
function flash(t, bad) { $('#flash').innerHTML = `<b class="${bad ? 'bad' : ''}">${esc(t)}</b>`; clearTimeout(flashT); flashT = setTimeout(() => { $('#flash').innerHTML = ''; }, 1300); }
let sheetDone = null;
function sheet(html) { // liefert den data-v-Wert des gedrückten Knopfs, null bei Abbruch
  const d = $('#sheet'); d.innerHTML = `<div class="in">${html}</div>`; if (!d.open) d.showModal();
  return new Promise(r => { sheetDone = r; });
}
function closeSheet(v) { const r = sheetDone; sheetDone = null; if ($('#sheet').open) $('#sheet').close(); r?.(v); }
// Das Ereignis kommt verzögert: Ist inzwischen schon der nächste Dialog offen, gehört es nicht zu ihm
$('#sheet').addEventListener('close', () => { if (!$('#sheet').open) closeSheet(null); });
$('#sheet').addEventListener('click', e => { if (e.target === $('#sheet')) closeSheet(null); const b = e.target.closest('[data-ok]'); if (b) closeSheet(b.dataset.ok); });
const ask = (t, p, yes, warn) => sheet(`<h2>${esc(t)}</h2>${p ? `<p>${esc(p)}</p>` : ''}<button class="btn ${warn ? 'main' : 'go'}" data-ok="1">${esc(yes)}</button><button class="btn" data-ok="">Abbrechen</button>`);

const seg = (act, list, cur) => `<div class="seg">${list.map(x => { const [v, l] = Array.isArray(x) ? x : [x, x]; return `<button data-a="${act}" data-v="${esc(v)}" aria-pressed="${v === cur}">${esc(l)}</button>`; }).join('')}</div>`;
const toggle = (act, l, on, sub) => `<button class="check" role="switch" aria-checked="${!!on}" data-a="${act}"><span>${esc(l)}${sub ? `<br><small>${esc(sub)}</small>` : ''}</span><i></i></button>`;

/* ---------- Scheibe ---------- */
function board(tap, darts = []) {
  const pt = (r, a) => { const t = a * Math.PI / 180; return `${(Math.sin(t) * r).toFixed(1)} ${(-Math.cos(t) * r).toFixed(1)}`; };
  const ringSeg = (r1, r2, a) => `M${pt(r1, a - 9)}A${r1} ${r1} 0 0 1 ${pt(r1, a + 9)}L${pt(r2, a + 9)}A${r2} ${r2} 0 0 0 ${pt(r2, a - 9)}Z`;
  const T = c => tap ? ` data-a="dart" data-v="${c}" aria-label="${E.label(c)}"` : '';
  let h = '<circle r="222" fill="#0d0a09"/><circle r="221" fill="none" stroke="#3a312d" stroke-width="2"/>';
  E.RING.forEach((n, i) => {
    const a = i * 18, odd = i % 2, base = odd ? '#ead8ae' : '#1b1614', ring = odd ? '#12814f' : '#cf2338';
    h += `<path d="${ringSeg(107, 162, a)}" fill="${base}"${T(E.dart(n, 1))}/><path d="${ringSeg(15.9, 99, a)}" fill="${base}"${T(E.dart(n, 1))}/>` +
      `<path d="${ringSeg(tap ? 94 : 99, tap ? 112 : 107, a)}" fill="${ring}"${T(E.dart(n, 3))}/><path d="${ringSeg(tap ? 157 : 162, tap ? 175 : 170, a)}" fill="${ring}"${T(E.dart(n, 2))}/>`;
    const [x, y] = pt(196, a).split(' '); h += `<text x="${x}" y="${y}" dy=".36em" text-anchor="middle" font-size="31" font-weight="600" fill="#f3ece2" font-family="Barlow Condensed,Arial Narrow,sans-serif">${n}</text>`;
  });
  const k = tap ? 1.35 : 1;
  h += `<path d="M0 ${-15.9 * k}A${15.9 * k} ${15.9 * k} 0 1 1 -.01 ${-15.9 * k}Z" fill="#12814f"${T(E.dart(25, 1))}/><path d="M0 ${-6.35 * k * 1.2}A${6.35 * k * 1.2} ${6.35 * k * 1.2} 0 1 1 -.01 ${-6.35 * k * 1.2}Z" fill="#cf2338"${T(E.dart(25, 2))}/>`;
  if (!tap) h += `<g fill="none" stroke="#c9c4bc" stroke-width="1.100"><circle r="170"/><circle r="162"/><circle r="107"/><circle r="99"/><circle r="15.900"/><circle r="6.350"/>${E.RING.map((_, i) => `<path d="M${pt(15.9, i * 18 + 9)}L${pt(170, i * 18 + 9)}"/>`).join('')}</g>`;
  darts.forEach(([x, y, r]) => { // gezeichnete Pfeile mit Schatten
    h += `<g transform="translate(${x} ${y}) rotate(${r})"><path d="M0 0l10 62 8 34" stroke="#0006" stroke-width="7" fill="none" transform="rotate(-16)"/><path d="M0 0v22" stroke="#d9d6d0" stroke-width="2.500"/><path d="M-4 20h8l1 40h-10z" fill="#b9b3aa"/><path d="M0 20h4l1 40h-5z" fill="#8d867d"/><path d="M-2 60h4v26h-4z" fill="#17120f"/><path d="M0 80l-15 14v26l15-9 15 9V94z" fill="#fff"/><path d="M0 80l15 14v26l-15-9z" fill="#d8d2ca"/></g>`;
  });
  return `<svg class="board" viewBox="-224 -224 448 448" ${tap ? 'role="group" aria-label="Dartscheibe"' : 'aria-hidden="true"'}>${h}</svg>`;
}

/* ---------- Navigation ---------- */
let view = 'spielen', arg = null, st = null, typed = '', mult = 1, botT, liveSt = null, liveKey = '';
const go = (v, a = null) => { view = v; arg = a; if (location.hash.slice(1) !== v) history.replaceState(null, '', '#' + v); $('#flash').innerHTML = ''; render(true); };
addEventListener('hashchange', () => { const h = location.hash.slice(1); if (h !== view && VIEWS[h] && !['setup', 'detail', 'turnier', 'neues-turnier'].includes(h)) go(h); });

function render(top) {
  clearTimeout(botT);
  const full = ['match', 'live'].includes(view), el = document.activeElement;
  const key = el?.dataset?.a ? `[data-a="${CSS.escape(el.dataset.a)}"]` + (el.dataset.v !== undefined ? `[data-v="${CSS.escape(el.dataset.v)}"]` : '') : el?.id && el.id !== 'view' ? '#' + CSS.escape(el.id) : null;
  const pos = $('#view').scrollTop;
  $('#view').innerHTML = (VIEWS[view] || VIEWS.spielen)();
  $('#tabs').hidden = full;
  const tab = { setup: 'spielen', detail: 'statistik', turnier: 'turniere', 'neues-turnier': 'turniere' }[view] || view;
  $('#tabs').innerHTML = TABS.map(([v, l, i]) => `<a href="#${v}" ${v === tab ? 'aria-current="page"' : ''}>${i}${l}</a>`).join('');
  $('#view').scrollTop = top ? 0 : pos;
  if (key && !top) try { $('#view').querySelector(key)?.focus({ preventScroll: true }); } catch (e) { /* egal */ }
  AFTER[view]?.();
}
$('#tabs').addEventListener('click', e => { const a = e.target.closest('a'); if (a) { e.preventDefault(); go(a.getAttribute('href').slice(1)); } });

const VIEWS = {}, AFTER = {}, ACT = {};
document.addEventListener('click', e => {
  const b = e.target.closest('[data-a]'); if (!b || b.closest('dialog') && !b.dataset.a) return;
  const v = b.dataset.v; ACT[b.dataset.a]?.(v !== undefined && v !== '' && !isNaN(v) ? +v : v, b);
});
document.addEventListener('change', e => { const f = e.target.dataset?.c; if (f) ACT[f]?.(e.target.value, e.target); });

/* ---------- Start ---------- */
VIEWS.spielen = () => {
  const c = S.cur, last = S.draft.mode && S.draft.ids?.length;
  let cta = '';
  if (c) cta = `<button class="btn dark big" data-a="resume">Weiterspielen: ${esc(modeName(c.cfg))}<small>${esc(c.cfg.sides.map(s => sideName(s.ids)).join(', '))}</small></button>`;
  else if (last) cta = `<button class="btn dark big" data-a="again">Nochmal ${esc(modeName({ mode: S.draft.mode, ...S.draft.opts }))}<small>${esc(S.draft.ids.map(name).join(', '))}</small></button>`;
  else cta = '<button class="btn dark big" data-a="mode" data-v="x01">501 starten</button>';
  const live = S.live ? `<button class="btn" style="background:#fff;color:#17120f" data-a="watch">Auf anderem Gerät läuft ${esc(modeName(S.live.cur.cfg))}: zuschauen</button>` : '';
  return `<section class="hero">${board(false, [[-3, -101, 8], [5, -104, -7], [-1, -105, 1]])}<div class="in"><h1>Drei Pfeile</h1><div class="stack2">${cta}${live}</div></div></section>
  <div class="wrap modes cols3">${GROUPS.map(([g, l]) => `<section><h2>${l}</h2>${Object.keys(E.MODES).filter(m => E.MODES[m].group === g).map(m =>
    `<button data-a="mode" data-v="${m}"><b>${E.MODES[m].name}</b>${I.go}<small>${INFO[m].d}</small></button>`).join('')}</section>`).join('')}</div>`;
};
ACT.resume = () => { st = null; go('match'); };
ACT.watch = () => go('live');
ACT.again = () => startDraft();
ACT.mode = m => {
  const d = S.draft, saved = S.settings.last?.[m];
  const ids = (d.ids || []).filter(id => botLevel(id) || S.players.some(p => p.id === id));
  S.draft = { mode: m, opts: { ...E.MODES[m].cfg, ...saved }, ids, team: d.team || {}, teams: !!d.teams && !!E.MODES[m].teams, hc: {}, nums: {} };
  S.save('draft'); go('setup');
};

/* ---------- Setup ---------- */
function optHtml(d, o) {
  if (o.if && !o.if(d)) return '';
  const v = d.opts[o.k];
  if (o.bool) return toggle('opt:' + o.k, o.l, v);
  if (o.min) return `<div class="opt"><span>${o.l}</span><div><span class="step"><button data-a="step:${o.k}" data-v="-1" aria-label="Weniger">−</button><output>${v}</output><button data-a="step:${o.k}" data-v="1" aria-label="Mehr">+</button></span></div></div>`;
  const known = o.v.some(x => (Array.isArray(x) ? x[0] : x) === v);
  return `<div class="opt"><span>${o.l}</span>${seg('opt:' + o.k, o.v, v)}${o.free ? `<input type="number" inputmode="numeric" id="free-${o.k}" data-c="free:${o.k}" min="${o.free[0]}" max="${o.free[1]}" placeholder="Andere Zahl" aria-label="${o.l}, andere Zahl" value="${known ? '' : v}">` : ''}</div>`;
}
VIEWS.setup = () => {
  const d = S.draft, m = E.MODES[d.mode], info = INFO[d.mode], free = S.players.filter(p => !d.ids.includes(p.id));
  const hc = ['x01', 'elim'].includes(d.mode) && !d.teams && d.ids.length > 1;
  return `<div class="wrap"><div class="head"><button class="icon" data-a="home" aria-label="Zurück">${I.back}</button><h1 style="flex:1">${m.name}</h1></div>
  <div class="grid cols2"><section class="grid" style="align-content:start"><div>
    <div class="head"><h2>Wer spielt</h2>${d.ids.length > 1 ? '<button class="btn" data-a="mix">Mischen</button>' : ''}</div>
    <div class="plist">${d.ids.map((id, i) => `<div><b>${esc(name(id))}</b>
      ${botLevel(id) ? `<select data-c="botlv" data-i="${i}" id="bot-${i}" aria-label="Stärke von Bot">${Array.from({ length: E.LEVELS }, (_, k) => `<option value="${k + 1}" ${botLevel(id) === k + 1 ? 'selected' : ''}>Stufe ${k + 1}, Ø ${E.BOT_AVG[k + 1]}</option>`).join('')}</select>` : ''}
      ${d.teams ? `<select data-c="team" data-i="${i}" id="team-${i}" aria-label="Team">${[0, 1, 2, 3].map(t => `<option value="${t}" ${(d.team[id] ?? i % 2) === t ? 'selected' : ''}>Team ${'ABCD'[t]}</option>`).join('')}</select>` : ''}
      ${hc ? `<input type="number" inputmode="numeric" data-c="hc" data-i="${i}" id="hc-${i}" placeholder="${d.mode === 'elim' ? 'Vorsprung' : 'Start ' + d.opts.start}" aria-label="${d.mode === 'elim' ? 'Vorsprung' : 'Eigene Startpunkte'}" value="${d.hc[id] || ''}">` : ''}
      ${d.mode === 'killer' ? `<select data-c="num" data-i="${i}" id="num-${i}" aria-label="Zahl"><option value="0">Zufall</option>${Array.from({ length: 20 }, (_, k) => `<option ${d.nums[id] === k + 1 ? 'selected' : ''}>${k + 1}</option>`).join('')}</select>` : ''}
      ${i ? `<button class="icon" data-a="up" data-v="${i}" aria-label="${esc(name(id))} nach oben">${I.up}</button>` : ''}<button class="icon" data-a="rm" data-v="${i}" aria-label="${esc(name(id))} entfernen">${I.x}</button></div>`).join('') || '<p class="soft" style="padding:10px 0">Noch niemand ausgewählt. Tippe unten auf einen Namen oder lege einen Spieler an.</p>'}</div>
    ${d.ids.length < m.max ? `<div class="grid" style="gap:10px;padding-top:12px">${free.length ? `<div class="seg">${free.map(p => `<button data-a="add" data-v="${esc(p.id)}">${esc(p.name)}</button>`).join('')}</div>` : ''}
      <form class="row" data-f="newp" style="flex-wrap:nowrap"><input type="text" id="newp" maxlength="20" placeholder="Neuer Spieler" aria-label="Neuer Spieler" autocomplete="off"><button class="btn">Anlegen</button></form>
      <button class="btn" data-a="addbot">Bot hinzufügen</button></div>` : ''}
    ${m.teams && d.ids.length > 2 ? toggle('teams', 'Im Team spielen', d.teams, 'Mitglieder eines Teams werfen abwechselnd') : ''}
  </div><details><summary>So geht ${m.name}</summary><p>${info.r}</p></details></section>
  <section class="grid" style="align-content:start;gap:20px"><h2>Einstellungen</h2>${info.o.map(o => optHtml(d, o)).join('')}</section></div>
  <div class="go-bar"><button class="btn go big" data-a="start">Spiel starten</button></div></div>`;
};
const keep = () => { S.save('draft'); render(); };
ACT.home = () => go('spielen');
ACT.add = id => { S.draft.ids.push(String(id)); keep(); };
ACT.addbot = () => { let n = 1, id; do id = 'bot:5:' + n++; while (S.draft.ids.includes(id)); S.draft.ids.push(id); keep(); };
ACT.botlv = (v, el) => { let n = 1, id; const i = +el.dataset.i; do id = `bot:${v}:${n++}`; while (S.draft.ids.includes(id)); S.draft.ids[i] = id; keep(); };
ACT.rm = i => { S.draft.ids.splice(i, 1); if (S.draft.ids.length < 3) S.draft.teams = false; keep(); };
ACT.up = i => { const a = S.draft.ids; [a[i - 1], a[i]] = [a[i], a[i - 1]]; keep(); };
ACT.mix = () => { S.draft.ids = E.shuffle(S.draft.ids); keep(); };
ACT.teams = () => { S.draft.teams = !S.draft.teams; keep(); };
ACT.team = (v, el) => { S.draft.team[S.draft.ids[el.dataset.i]] = +v; keep(); };
ACT.num = (v, el) => { S.draft.nums[S.draft.ids[el.dataset.i]] = +v; keep(); };
ACT.hc = (v, el) => { const n = Math.round(+v); S.draft.hc[S.draft.ids[el.dataset.i]] = n > 1 && n < 10000 ? n : 0; keep(); };
function addPlayer(n) {
  n = n.trim().slice(0, 20); if (!n) return null;
  if (S.players.some(p => p.name.toLowerCase() === n.toLowerCase())) { toast(`${n} gibt es schon.`); return null; }
  const p = { id: S.id(), name: n, at: Date.now() }; S.put('p', p); return p;
}
document.addEventListener('submit', e => {
  e.preventDefault(); const f = e.target.dataset.f;
  if (f === 'newp') { const p = addPlayer($('#newp').value); if (!p) return; if (view === 'setup') S.draft.ids.push(p.id); if (view === 'neues-turnier') tDraft.ids.push(p.id); S.save('draft'); render(); $('#newp')?.focus(); }
});
const dynamic = (a, v, el) => { // Aktionen mit Optionsnamen, z. B. "opt:legs"
  const [k, o] = a.split(':'), d = view === 'neues-turnier' ? tDraft : S.draft;
  if (k === 'opt') d.opts[o] = v === undefined ? !d.opts[o] : v;
  else if (k === 'step') { const s = optsOf(d).find(x => x.k === o); d.opts[o] = Math.max(s.min, Math.min(s.max, d.opts[o] + v)); }
  else if (k === 'free') { const s = optsOf(d).find(x => x.k === o), n = Math.round(+v); if (!v) return; if (n < s.free[0] || n > s.free[1]) return toast(`Bitte eine Zahl von ${s.free[0]} bis ${s.free[1]}.`); d.opts[o] = n; }
  if (d === S.draft) S.save('draft'); render();
};
const optsOf = d => INFO[d.mode].o;
for (const o of Object.values(INFO)) for (const x of o.o) for (const k of ['opt', 'step', 'free']) ACT[`${k}:${x.k}`] = (v, el) => dynamic(`${k}:${x.k}`, v, el);

ACT.start = () => startDraft();
function startDraft() {
  const d = S.draft, m = E.MODES[d.mode];
  d.ids = d.ids.filter(id => botLevel(id) || S.players.some(p => p.id === id));
  if (!d.ids.length) { toast('Wähle mindestens einen Spieler.'); if (view !== 'setup') go('setup'); return; }
  if (d.ids.length < (m.min || 1)) return toast(`${m.name} braucht mindestens ${m.min} Spieler.`);
  let sides;
  if (d.teams && d.ids.length > 2) {
    const t = [[], [], [], []]; d.ids.forEach((id, i) => t[d.team[id] ?? i % 2].push(id));
    sides = t.filter(x => x.length).map(ids => ({ ids }));
    if (sides.length < 2) return toast('Verteile die Spieler auf mindestens zwei Teams.');
  } else sides = d.ids.map(id => ({ ids: [id], ...(d.hc[id] ? { start: d.mode === 'elim' ? Math.min(d.hc[id], d.opts.start - 2) : d.hc[id] } : {}), ...(d.mode === 'killer' && d.nums[id] ? { num: d.nums[id] } : {}) }));
  if (d.mode === 'killer') { const n = sides.map(s => s.num).filter(Boolean); if (new Set(n).size < n.length) return toast('Jede Zahl darf nur einmal vergeben sein.'); }
  (S.settings.last ||= {})[d.mode] = d.opts; S.save('settings'); S.save('draft');
  launch(d.mode, d.opts, sides);
}
async function launch(mode, opts, sides, tour) {
  if (S.cur && S.cur.ev.length && !await ask('Laufendes Spiel verwerfen?', `${modeName(S.cur.cfg)} ist noch nicht fertig und wird nicht gespeichert.`, 'Neues Spiel starten', 1)) return;
  const bots = {}; sides.forEach(s => s.ids.forEach(id => { if (botLevel(id)) bots[id] = botLevel(id); }));
  S.cur = { id: S.id(), at: Date.now(), cfg: E.makeCfg(mode, opts, sides, bots), ev: [], ...(tour ? { tour } : {}) };
  st = null; typed = ''; mult = 1; saveCur(); go('match'); wake();
  if (S.settings.voice) say(name(E.who(st)) + ' beginnt');
}
function saveCur() {
  S.save('cur');
  if (S.cur) { const n = {}; S.cur.cfg.sides.forEach(s => s.ids.forEach(id => { n[id] = name(id); })); S.pushLive({ id: S.cur.id, cfg: S.cur.cfg, ev: S.cur.ev, names: n }); } else S.pushLive(null);
}

/* ---------- Match: Anzeige ---------- */
const lastOf = (x, i) => { for (let k = x.log.length - 1; k >= 0; k--) if (x.log[k].side === i) return x.log[k]; return null; };
function subline(x, s) {
  const a = x.st[s.ids[0]], sum = s.ids.reduce((t, id) => [t[0] + x.st[id].pts, t[1] + x.st[id].darts, t[2] + x.st[id].marks, t[3] + x.st[id].hits], [0, 0, 0, 0]), l = lastOf(x, s.i);
  const last = l ? l.bust ? 'überworfen' : l.sum || isCount(x.cfg.mode) ? 'zuletzt ' + l.pts : '' : '';
  switch (x.kind) {
    case 'x01': return [`Ø ${sum[1] ? f1(sum[0] / sum[1] * 3) : '–'}, ${s.legDarts} Darts`, !s.in ? 'braucht noch die Eröffnung' : last];
    case 'elim': return [`noch ${x.cfg.start - s.score} bis ${x.cfg.start}`, last];
    case 'cricket': return [`${sum[1] ? (sum[2] / sum[1] * 3).toFixed(2) : '–'} Treffer pro Runde`];
    case 'atc': return [`${s.pos} von ${x.cfg.seq.length} geschafft, ${s.legDarts} Darts`];
    case 'shanghai': return [`Runde ${Math.min(s.round + 1, x.cfg.rounds)} von ${x.cfg.rounds}`];
    case 'bobs': return [s.out ? 'ausgeschieden' : s.done ? 'fertig' : `Runde ${s.round + 1} von 21, ${sum[3]} Doppel`];
    case 'catch40': return [s.done ? 'fertig' : `${s.score} Punkte, noch ${6 - s.used} Darts`, `Checkout ${Math.min(s.idx + 1, x.cfg.count)} von ${x.cfg.count}`];
    case 'c121': return [s.done ? 'fertig' : `Ziel ${s.target}, noch ${9 - s.used} Darts`, `${s.best ? 'Bestwert ' + s.best : 'noch kein Checkout'}${x.cfg.tries ? `, Versuch ${Math.min(s.tries + 1, x.cfg.tries)} von ${x.cfg.tries}` : ''}`];
    case 'killer': return [s.out ? 'ausgeschieden' : s.killer ? 'ist Killer' : 'trifft erst die eigene Zahl'];
  }
}
const mainNum = (x, s) => x.kind === 'atc' ? (s.pos >= x.cfg.seq.length ? '✓' : x.cfg.seq[s.pos] === 25 ? 'Bull' : x.cfg.seq[s.pos]) : ['catch40', 'c121'].includes(x.kind) ? s.rest : x.kind === 'killer' ? s.num : s.score;
const lives = (x, s) => x.kind === 'killer' ? `<div class="lives" aria-label="${s.lives} Leben">${Array.from({ length: x.cfg.lives }, (_, i) => `<i class="${i < s.lives ? 'y' : ''}"></i>`).join('')}</div>` : '';
const legsOf = (x, s) => (x.cfg.sets > 1 ? s.sets + ' : ' : '') + s.legs;
const hasLegs = x => (x.cfg.legs || 1) > 1 || (x.cfg.sets || 1) > 1;
function scoreHtml(x) {
  if (x.kind === 'cricket') {
    const mark = n => n >= 3 ? 'M12 4a8 8 0 1 0 0 16 8 8 0 0 0 0-16zM7 7l10 10M17 7L7 17' : n === 2 ? 'M6 6l12 12M18 6L6 18' : n ? 'M18 5L6 19' : '';
    return `<table class="ck"><thead><tr><th></th>${x.sides.map(s => `<th scope="col" class="${s.i === x.cur && !x.over ? 'on' : ''}">${esc(sideName(s.ids))}${hasLegs(x) ? `<br><small>Legs ${legsOf(x, s)}</small>` : ''}<b>${x.cfg.variant === 'no' ? E.CRICKET.filter(n => s.marks[n] > 2).length + '/7' : s.score}</b></th>`).join('')}</tr></thead>
    <tbody>${E.CRICKET.map(n => `<tr class="${x.sides.every(s => s.marks[n] > 2) ? 'dead' : ''}"><th scope="row">${n === 25 ? 'Bull' : n}</th>${x.sides.map(s => `<td class="${s.i === x.cur && !x.over ? 'on' : ''}" aria-label="${s.marks[n]} Treffer">${svg(mark(s.marks[n]))}</td>`).join('')}</tr>`).join('')}</tbody></table>`;
  }
  const panel = s => { const sub = subline(x, s), me = s.i === x.cur && !x.over; return `<div class="pl ${me ? 'on' : ''} ${s.out ? 'gone' : ''}"><div class="nm"><span>${esc(s.ids.length > 1 ? (me ? name(E.who(x)) + ' (' + sideName(s.ids) + ')' : sideName(s.ids)) : name(s.ids[0]))}</span>${hasLegs(x) ? `<em>${x.cfg.sets > 1 ? legsOf(x, s) : 'Legs ' + s.legs}</em>` : ''}</div><div class="big ${String(mainNum(x, s)).length > 3 ? 'l' : ''}">${mainNum(x, s)}</div>${lives(x, s)}<p>${sub.filter(Boolean).map(esc).join('<br>')}</p></div>`; };
  if (x.sides.length <= 2) return `<div class="duo" style="--n:${x.sides.length}">${x.sides.map(panel).join('')}</div>`;
  const rest = x.sides.map((_, i) => x.sides[(x.cur + i + 1) % x.sides.length]).slice(0, -1);
  return `${panel(x.sides[x.cur])}<div class="others">${rest.map(s => `<div class="${s.out || s.place ? 'gone' : ''}"><span>${s.place && !s.out ? s.place + '. ' : ''}${esc(sideName(s.ids))}</span><small>${x.kind === 'killer' ? `${s.lives} Leben${s.killer ? ', Killer' : ''}` : hasLegs(x) ? 'Legs ' + legsOf(x, s) : esc(subline(x, s)[0])}</small><b>${mainNum(x, s)}</b></div>`).join('')}</div>`;
}
function hintHtml(x) {
  const s = E.side(x), v = x.v.darts, left = 3 - v.length; let way = '';
  if (isCount(x.cfg.mode) && (s.in !== false)) {
    const r = E.restOf(x, s), w = E.checkout(r, left, E.outOf(x));
    if (w) way = w.map(c => `<i>${E.label(c)}</i>`).join('');
    else way = `<small>${r <= 170 && r > 1 && left === 3 && E.outOf(x) !== 's' ? 'Kein Checkout mit drei Darts' : r > 180 ? '' : 'Stell dir ein Finish'}</small>`;
  } else if (x.kind === 'x01') way = `<small>Zuerst ${x.cfg.in === 'd' ? 'ein Doppel' : 'Doppel oder Triple'}</small>`;
  else if (x.kind === 'atc') way = `<small>Ziel ${{ any: '', multi: '', d: 'Doppel ', t: 'Triple ' }[x.cfg.rule]}${mainNum(x, s)}</small>`;
  else if (x.kind === 'shanghai') way = `<small>Nur die ${s.round + 1} zählt</small>`;
  else if (x.kind === 'bobs') way = `<small>Drei Darts auf ${s.round === 20 ? 'das Bull' : 'Doppel ' + (s.round + 1)}</small>`;
  else if (x.kind === 'killer') way = `<small>${s.killer ? 'Nimm den anderen Leben' : 'Triff zuerst die ' + s.num}</small>`;
  const slots = `<div class="slots" aria-label="Darts dieser Aufnahme">${[0, 1, 2].map(i => v[i] !== undefined ? `<i class="f">${E.label(v[i])}</i>` : '<i></i>').join('')}</div>`;
  return `<div class="hint"><div class="way">${way}</div>${slots}</div>`;
}

/* ---------- Match: Eingabe ---------- */
const SR = window.SpeechRecognition || window.webkitSpeechRecognition;
let micOff = false;
function padHtml(x) {
  if (E.isBot(x) && !S.cur.manual) return `<div class="pad"><div class="botbar"><p>${esc(name(E.who(x)))} wirft …</p><button class="k" style="padding:0 20px" data-a="skipbot">Sofort fertig werfen</button></div></div>`;
  const s = E.side(x), k = x.kind, canSum = E.MODES[x.cfg.mode].sum;
  let how = S.settings.input; if (how === 'sum' && !canSum) how = 'darts';
  const tabs = `<div class="how">${canSum ? `<button data-a="how" data-v="sum" aria-pressed="${how === 'sum'}">Summe</button>` : ''}<button data-a="how" data-v="darts" aria-pressed="${how === 'darts'}">Einzeln</button><button data-a="how" data-v="board" aria-pressed="${how === 'board'}">Scheibe</button></div>`;
  if (how === 'board') return `<div class="pad">${tabs}${board(true)}<button data-a="dart" data-v="0">Daneben</button></div>`;
  if (how === 'sum') {
    const started = x.v.darts.length;
    if (started) return `<div class="pad">${tabs}<div class="botbar"><p>Diese Aufnahme hast du Dart für Dart begonnen.</p><button class="k" style="padding:0 20px" data-a="how" data-v="darts">Einzeln weiterschreiben</button></div></div>`;
    const key = n => `<button data-a="key" data-v="${n}">${n}</button>`, q = n => `<button class="q" data-a="quick" data-v="${n}">${n}</button>`;
    const shown = typed ? `<div class="typed"><span>${typed}</span>` : `<div class="typed blank"><span>Punkte der Aufnahme</span>`;
    return `<div class="pad">${tabs}${shown}${typed ? `<button class="k" data-a="key" data-v="del" aria-label="Löschen">Löschen</button>` : SR && !micOff ? `<button class="k" data-a="mic" aria-label="Punkte einsprechen">${I.mic.replace('<svg', '<svg width="22" height="22" fill="none" stroke="currentColor" stroke-width="2"')}</button>` : ''}</div>
    <div class="sum">${q(26)}${[1, 2, 3].map(key).join('')}${q(100)}${q(41)}${[4, 5, 6].map(key).join('')}${q(140)}${q(45)}${[7, 8, 9].map(key).join('')}${q(180)}${q(60)}<button class="r" style="font-size:19px" data-a="bust">Bust</button>${key(0)}<button class="g" data-a="ok" style="grid-column:span 2">OK</button></div></div>`;
  }
  const miss = '<button class="k" data-a="dart" data-v="0">Daneben</button>', b = (c, cls = '', sub = '') => `<button class="${cls}" data-a="dart" data-v="${c}">${E.label(c)}${sub ? `<small>${esc(sub)}</small>` : ''}</button>`;
  if (k === 'bobs') return `<div class="pad">${tabs}${x.v.darts.length ? `<div class="trio">${b(E.dart(s.round === 20 ? 25 : s.round + 1, 2), 'r', 'getroffen')}<button class="k" data-a="dart" data-v="0" style="grid-column:span 2">Daneben</button></div>` : `<p class="soft" style="color:#cdbfb5;text-align:center">Wie viele Doppel hast du getroffen?</p><div class="quad">${[0, 1, 2, 3].map(n => `<button class="${n ? 'g' : 'r'}" data-a="hits" data-v="${n}">${n}</button>`).join('')}</div>`}</div>`;
  if (k === 'cricket') return `<div class="pad">${tabs}<div class="tgt" style="--c:7">${[3, 2, 1].map(m => E.CRICKET.map(n => n === 25 && m === 3 ? '<span></span>' : b(E.dart(n, m), m === 3 ? 'g' : m === 2 ? 'r' : '')).join('')).join('')}</div>${miss}</div>`;
  if (k === 'atc' || k === 'shanghai') {
    const n = k === 'atc' ? x.cfg.seq[s.pos] : s.round + 1, r = x.cfg.rule;
    const list = n === 25 ? (r === 'd' ? [2] : [1, 2]) : k === 'atc' && r === 'd' ? [2] : k === 'atc' && r === 't' ? [3] : [1, 2, 3];
    return `<div class="pad">${tabs}<div class="quad" style="grid-template-columns:repeat(${list.length},1fr)">${list.map(m => b(E.dart(n, m), m === 3 ? 'g' : m === 2 ? 'r' : 'k')).join('')}</div>${miss}</div>`;
  }
  if (k === 'killer') {
    const m = { d: 2, t: 3, any: 1 }[x.cfg.field];
    return `<div class="pad">${tabs}<div class="quad" style="grid-template-columns:repeat(${Math.min(4, Math.max(2, x.sides.filter(o => !o.out).length))},1fr)">${x.sides.filter(o => !o.out).map(o => b(E.dart(o.num, m), o === s ? 'k' : 'r', sideName(o.ids))).join('')}</div>${miss}</div>`;
  }
  const M = [[1, 'Single', ''], [2, 'Doppel', 'r'], [3, 'Triple', 'g']];
  return `<div class="pad">${tabs}<div class="trio">${M.map(([m, l, c]) => `<button class="${mult === m ? c || 'k' : ''}" style="${mult === m ? 'box-shadow:inset 0 0 0 2px #fff' : ''};font-size:20px" data-a="mult" data-v="${m}" aria-pressed="${mult === m}">${l}</button>`).join('')}</div>
    <div class="nums">${Array.from({ length: 20 }, (_, i) => `<button data-a="num20" data-v="${i + 1}" class="${mult === 2 ? 'r' : mult === 3 ? 'g' : ''}">${i + 1}</button>`).join('')}<button data-a="num20" data-v="25" ${mult === 3 ? 'disabled' : ''} class="${mult === 2 ? 'r' : ''}">${mult === 2 ? 'Bull' : 25}</button></div>${miss}</div>`;
}
ACT.how = v => { S.settings.input = v; S.save('settings'); typed = ''; render(); };
ACT.mult = v => { mult = mult === v ? 1 : v; render(); };
ACT.num20 = n => { const m = mult; mult = 1; if (n !== 25 || m < 3) push(['d', E.dart(n, m)]); };
ACT.dart = c => push(['d', c]);
ACT.hits = n => push(['h', n]);
ACT.key = v => { typed = v === 'del' ? typed.slice(0, -1) : (typed + v).replace(/^0+(?=\d)/, '').slice(0, 3); render(); };
ACT.quick = n => submitSum(n);
ACT.ok = () => typed ? submitSum(+typed) : toast('Tippe zuerst die Punkte ein. Für null: 0 und OK.');
ACT.bust = () => { typed = ''; submitSum(999); };

VIEWS.match = () => {
  if (!S.cur) { view = 'spielen'; return VIEWS.spielen(); }
  if (!st) st = E.replay(S.cur.cfg, S.cur.ev);
  const c = S.cur.cfg, x = st;
  if (x.over) return overHtml(x);
  const sub = hasLegs(x) ? (c.sets > 1 ? `Satz ${x.set}, ` : '') + `Leg ${x.leg}, bis ${c.sets > 1 ? c.sets + ' Sätze' : c.legs + ' Legs'}` : ['x01', 'elim'].includes(x.kind) ? { s: 'Straight', d: 'Double', m: 'Master' }[c.out] + ' Out' : '';
  return `<div class="match"><div class="bar"><button class="icon" data-a="menu" aria-label="Menü">${I.menu}</button><div>${esc(modeName(c))}<small>${sub}</small></div><button class="icon" data-a="undo" aria-label="Rückgängig" ${S.cur.ev.length ? '' : 'disabled style="opacity:.3"'}>${I.undo}</button></div>
    <div class="score ${x.sides.length > 2 && x.kind !== 'cricket' ? 'many' : ''}">${scoreHtml(x)}</div><div class="low">${hintHtml(x)}${padHtml(x)}</div></div>`;
};
AFTER.match = () => {
  if (!st || st.over || !E.isBot(st) || S.cur.manual || $('#sheet').open) return;
  const lv = E.isBot(st);
  botT = setTimeout(() => push(['d', E.botDart(st, lv)]), st.v.darts.length ? S.settings.botMs : S.settings.botMs * 1.3);
};
function push(e, quiet) {
  const c = S.cur; if (!c || !st || st.over) return;
  const turn = st.turn;
  c.ev.push(e); E.apply(st, e);
  if (st.turn !== turn || st.over) delete c.manual;
  typed = '';
  if (st.turn !== turn || st.over) saveCur(); else S.save('cur');
  if (!quiet) react(turn);
  if (st.over) finishMatch();
  if (!quiet || st.over) render();
}
function react(turn) {
  const e = st.ev; if (!e || st.turn === turn && !['killer', 'life', 'out', 'match', 'shanghai'].includes(e.t)) return;
  const l = st.log[st.log.length - 1], n = i => i >= 0 ? sideName(st.cfg.sides[i].ids) : '';
  const bot = botLevel(l?.id || '');
  const T = { 180: ['180'], bust: ['Überworfen', 1], leg: [`Leg für ${n(e.side)}`], set: [`Satz für ${n(e.side)}`], reset: [`${n(e.hit)} zurück auf 0`, 1], killer: [`${n(e.side)} ist Killer`],
    life: [`${n(e.hit)} verliert ein Leben`, 1], out: [`${n(e.hit)} ist raus`, 1], got: [st.kind === 'catch40' ? `+${e.pts}` : `${e.target} geschafft`], miss: ['Verpasst', 1], shanghai: ['Shanghai'], place: [`Platz ${e.place}: ${n(e.side)}`] }[e.t];
  if (T) flash(...T);
  if (!S.settings.voice) return;
  if (e.t === 'visit' && e.pts !== undefined && st.kind !== 'bobs') {
    const r = isCount(st.cfg.mode) && !st.over ? E.restOf(st, E.side(st)) : 0;
    say(String(e.pts) + (r > 1 && r <= 170 && E.checkout(r, 3, E.outOf(st)) && !E.isBot(st) ? `. ${name(E.who(st))}, du brauchst ${r}` : ''));
  } else if (e.t === 'match') say(e.side >= 0 ? n(e.side) + ' gewinnt' : 'Unentschieden'); else if (T) say(T[0]);
}
async function submitSum(pts) {
  const x = st, out = E.outOf(x), s = E.side(x), r = E.restOf(x, s);
  if (pts !== 999) { const err = E.checkSum(x, pts); if (err) { toast(err); typed = ''; return render(); } }
  const left = r - pts, fin = left === 0, bust = left < 0 || (left === 1 && out !== 's');
  let n = 3, da = 0;
  if (fin) {
    const min = E.minDarts(r, out);
    if (min < 3) { const a = await sheet(`<h2>${r} gecheckt</h2><p>Mit wie vielen Darts?</p><div class="seg">${[1, 2, 3].filter(k => k >= min).map(k => `<button data-ok="${k}">${k}</button>`).join('')}</div>`); if (!a) return; n = +a; }
  }
  if (S.settings.askDbl && out !== 's' && s.in !== false) {
    const max = E.maxAttempts(r, fin ? r : bust ? 0 : pts, n, out, bust);
    if (max && !(fin && max === 1)) { const a = await sheet(`<h2>Darts auf ein Doppel</h2><p>Wie viele Darts dieser Aufnahme gingen auf ein Finish-Feld?</p><div class="seg">${Array.from({ length: max + 1 }, (_, k) => k).filter(k => !fin || k).map(k => `<button data-ok="${k}">${k}</button>`).join('')}</div>`); if (a === null) return; da = +a; }
    else if (fin) da = 1;
  }
  push(['v', pts, n, da]);
}
ACT.undo = () => {
  const c = S.cur; if (!c || !c.ev.length) return;
  if (st?.over) unfinish();
  c.ev = E.undo(c.cfg, c.ev); delete c.manual; st = null; typed = ''; mult = 1; saveCur(); render();
};
ACT.skipbot = () => { clearTimeout(botT); const t = st.turn; while (!st.over && st.turn === t) push(['d', E.botDart(st, E.isBot(st))], true); if (!st.over) { react(t); render(); } };
ACT.menu = async () => {
  clearTimeout(botT);
  const c = S.cur, canBot = E.takeBackBot(c.cfg, c.ev), train = c.cfg.mode === 'c121' || c.cfg.mode === 'catch40';
  const a = await sheet(`<h2>${esc(modeName(c.cfg))}</h2>${canBot ? '<button class="btn" data-ok="bot">Letzte Bot-Aufnahme selbst eintragen</button>' : ''}<button class="btn" data-ok="log">Aufnahmen ansehen</button><button class="btn" data-ok="rules">Regeln</button>
    <button class="btn" data-ok="voice">Ansage ${S.settings.voice ? 'ausschalten' : 'einschalten'}</button><button class="btn" data-ok="leave">Pausieren und zur Startseite</button>${train ? '<button class="btn" data-ok="end">Training beenden und speichern</button>' : ''}<button class="btn warn" data-ok="quit">Spiel abbrechen</button><button class="btn main" data-ok="">Weiterspielen</button>`);
  if (a === 'bot') { c.ev = canBot; c.manual = true; st = null; if (S.settings.input === 'sum' && !E.MODES[c.cfg.mode].sum) S.settings.input = 'darts'; saveCur(); }
  else if (a === 'log') { await sheet(`<h2>Aufnahmen</h2><div class="scroll" style="max-height:55vh;overflow-y:auto">${logHtml(st)}</div><button class="btn" data-ok="">Schliessen</button>`); }
  else if (a === 'rules') await sheet(`<h2>${E.MODES[c.cfg.mode].name}</h2><p>${INFO[c.cfg.mode].r}</p><button class="btn" data-ok="">Schliessen</button>`);
  else if (a === 'voice') { S.settings.voice = !S.settings.voice; S.save('settings'); if (S.settings.voice) say('Ansage ist an'); }
  else if (a === 'leave') return go('spielen');
  else if (a === 'end') return push(['e']);
  else if (a === 'quit' && await ask('Spiel abbrechen?', 'Dieses Spiel wird nicht gespeichert.', 'Spiel abbrechen', 1)) { const t = c.tour; S.cur = null; st = null; saveCur(); return t ? go('turnier', t.id) : go('spielen'); }
  render();
};
addEventListener('keydown', e => {
  if (view !== 'match' || !st || st.over || $('#sheet').open || e.ctrlKey && e.key !== 'z' || e.metaKey && e.key !== 'z') return;
  if ((e.ctrlKey || e.metaKey) && e.key === 'z') { e.preventDefault(); return ACT.undo(); }
  if (S.settings.input !== 'sum' || !E.MODES[st.cfg.mode].sum || E.isBot(st) && !S.cur.manual || st.v.darts.length) return;
  if (/^\d$/.test(e.key)) ACT.key(e.key); else if (e.key === 'Backspace') ACT.key('del');
  else if (e.key === 'Enter' && typed) { e.preventDefault(); ACT.ok(); }
});

/* ---------- Ende, Speichern ---------- */
const slim = o => Object.fromEntries(Object.entries(o).filter(([, v]) => v));
function finishMatch() {
  const c = S.cur;
  const rec = { id: c.id, at: c.at, end: Date.now(), mode: c.cfg.mode, cfg: c.cfg, ev: c.ev.map(e => e[0] === 'd' ? e[1] : e), ...(c.tour ? { tour: c.tour } : {}), win: st.winner, rank: st.ranking,
    sides: st.sides.map(s => ({ ids: s.ids, place: s.place, legs: s.legs, sets: s.sets, score: s.best || s.score })), st: Object.fromEntries(Object.entries(st.st).map(([k, v]) => [k, slim(v)])) };
  if (!S.put('m', rec)) toast('Der Browser-Speicher ist voll oder gesperrt. Das Match ist nur bis zum Schliessen da.');
  if (c.tour) { const t = S.tours.find(x => x.id === c.tour.id); if (t) { t.matches[c.tour.i].res = tourRes(st, c); S.put('t', t); } }
}
function tourRes(x, c) {
  const flip = c.tour.flip ? 1 : 0, w = x.winner ^ flip, sc = x.sides.map(s => c.cfg.sets > 1 ? s.sets : s.legs || (s.sets ? c.cfg.legs : 0));
  return { w, s: flip ? [sc[1], sc[0]] : sc, mid: c.id };
}
function unfinish() {
  const c = S.cur; S.drop('m', c.id);
  if (c.tour) { const t = S.tours.find(x => x.id === c.tour.id); if (t) { t.matches[c.tour.i].res = null; S.put('t', t); } }
}
function overHtml(x) {
  const w = x.winner, c = x.cfg, solo = x.sides.length === 1;
  const res = s => x.kind === 'x01' || x.kind === 'cricket' ? (c.sets > 1 ? s.sets + (s.sets === 1 ? ' Satz' : ' Sätze') : (c.legs > 1 ? s.legs + ' Legs' : x.kind === 'x01' ? (s.score ? 'Rest ' + s.score : 'gecheckt') : s.score + ' Punkte')) : x.kind === 'c121' ? (s.best || '–') : x.kind === 'atc' ? s.pos + ' Zahlen' : x.kind === 'killer' ? s.lives + ' Leben' : s.score + ' Punkte';
  return `<div class="wrap"><section class="champ"><p>${solo ? 'Fertig' : w >= 0 ? 'Gewonnen hat' : 'Unentschieden'}</p><h1>${esc(solo ? { x01: `${x.sides[0].legDarts || x.st[x.sides[0].ids[0]].best} Darts`, atc: `${x.sides[0].legDarts} Darts` }[x.kind] || res(x.sides[0]) : w >= 0 ? sideName(x.sides[w].ids) : x.sides.filter(s => s.place === 1).map(s => sideName(s.ids)).join(', '))}</h1></section>
  ${solo ? '' : `<table class="t"><thead><tr><th>Platz</th><th>Ergebnis</th></tr></thead><tbody>${x.ranking.map(i => `<tr class="${x.sides[i].place === 1 ? 'me' : ''}"><td>${x.sides[i].place}. ${esc(sideName(x.sides[i].ids))}</td><td>${res(x.sides[i])}</td></tr>`).join('')}</tbody></table>`}
  ${statTable(c.mode, x.st)}
  <div class="grid" style="gap:10px">${S.cur?.tour ? '<button class="btn go big" data-a="toTour">Zurück zum Turnier</button>' : '<button class="btn go big" data-a="rematch">Nochmal, Anwurf wechselt</button>'}<button class="btn" data-a="done">Fertig</button><button class="btn" data-a="undo">Letzten Eintrag zurücknehmen</button></div></div>`;
}
const endMatch = () => { S.cur = null; st = null; saveCur(); };
ACT.done = () => { endMatch(); go('spielen'); };
ACT.toTour = () => { const t = S.cur.tour.id; endMatch(); go('turnier', t); };
ACT.rematch = () => {
  const c = S.cur.cfg, { mode, sides, bots, seq, ...o } = c, r = [...sides.slice(1), sides[0]].map(s => ({ ...s }));
  if (mode === 'killer') r.forEach(s => delete s.num);
  endMatch(); launch(mode, o, r);
};

/* ---------- Tabellen ---------- */
const sum = (list, k) => list.reduce((t, x) => t + (x[k] || 0), 0), maxi = (list, k) => list.reduce((t, x) => Math.max(t, x[k] || 0), 0), mini = (list, k) => list.reduce((t, x) => x[k] && (!t || x[k] < t) ? x[k] : t, 0);
const COLS = {
  x01: [['Average', l => sum(l, 'darts') ? f1(sum(l, 'pts') / sum(l, 'darts') * 3) : '–'], ['First 9', l => sum(l, 'f9d') ? f1(sum(l, 'f9p') / sum(l, 'f9d') * 3) : '–'], ['Checkout-Quote', l => pct(sum(l, 'dh'), sum(l, 'da'))], ['Höchstes Finish', l => maxi(l, 'hf') || '–'],
    ['Bestes Leg', l => mini(l, 'best') ? mini(l, 'best') + ' Darts' : '–'], ['Höchste Aufnahme', l => maxi(l, 'hi')], ['180er', l => sum(l, 's180')], ['140 und mehr', l => sum(l, 's140')], ['100 und mehr', l => sum(l, 's100')], ['60 und mehr', l => sum(l, 's60')], ['Finishes ab 100', l => sum(l, 'f100')], ['Legs gewonnen', l => `${sum(l, 'legs')} von ${sum(l, 'legsP')}`]],
  cricket: [['Treffer pro Runde', l => sum(l, 'darts') ? (sum(l, 'marks') / sum(l, 'darts') * 3).toFixed(2) : '–'], ['Treffer', l => sum(l, 'marks')], ['Bestes Leg', l => mini(l, 'best') ? mini(l, 'best') + ' Darts' : '–'], ['Legs gewonnen', l => `${sum(l, 'legs')} von ${sum(l, 'legsP')}`]],
  elim: [['Average', l => sum(l, 'darts') ? f1(sum(l, 'pts') / sum(l, 'darts') * 3) : '–'], ['Höchste Aufnahme', l => maxi(l, 'hi')], ['Zurückgeworfen', l => sum(l, 'resets')], ['Darts', l => sum(l, 'darts')]],
  killer: [['Leben genommen', l => sum(l, 'kills')], ['Darts', l => sum(l, 'darts')]],
  shanghai: [['Beste Punktzahl', l => maxi(l, 'score')], ['Trefferquote', l => pct(sum(l, 'hits'), sum(l, 'darts'))]],
  atc: [['Trefferquote', l => pct(sum(l, 'hits'), sum(l, 'darts'))], ['Schnellste Runde', l => mini(l, 'best') ? mini(l, 'best') + ' Darts' : '–'], ['Darts', l => sum(l, 'darts')]],
  bobs: [['Beste Punktzahl', l => l.length ? Math.max(...l.map(x => x.score || 0)) : '–'], ['Doppelquote', l => pct(sum(l, 'dh'), sum(l, 'da'))]],
  catch40: [['Beste Punktzahl', l => maxi(l, 'score')], ['Geschafft', l => `${sum(l, 'hits')} von ${sum(l, 'tries')}`], ['Checkout-Quote', l => pct(sum(l, 'dh'), sum(l, 'da'))]],
  c121: [['Höchstes Ziel', l => maxi(l, 'hf') || '–'], ['Geschafft', l => `${sum(l, 'hits')} von ${sum(l, 'tries')}`], ['Checkout-Quote', l => pct(sum(l, 'dh'), sum(l, 'da'))]],
};
COLS.cutthroat = COLS.cricket; COLS.c121[0] = ['Höchstes Ziel', l => Math.max(0, ...l.map(x => x.score || 0)) || '–'];
const statTable = (mode, s) => `<div class="scroll"><table class="t"><thead><tr><th>Werte</th>${Object.keys(s).map(id => `<th>${esc(name(id))}</th>`).join('')}</tr></thead><tbody>${COLS[mode].map(([l, f]) => `<tr><td>${l}</td>${Object.values(s).map(x => `<td>${f([x])}</td>`).join('')}</tr>`).join('')}</tbody></table></div>`;
function logHtml(x) {
  if (!x.log.length) return '<p>Noch keine Aufnahme.</p>';
  const cnt = isCount(x.cfg.mode);
  return `<table class="t"><thead><tr><th>Wer</th><th>Darts</th><th>Punkte</th>${cnt ? '<th>Rest</th>' : ''}</tr></thead><tbody>${x.log.slice().reverse().map(l => `<tr class="${l.fin ? 'me' : ''}"><td>${esc(name(l.id))}${hasLegs(x) ? ` <small>L${l.leg}</small>` : ''}</td><td>${l.darts.map(E.label).join(' ') || '–'}</td><td>${l.bust ? 'überworfen' : x.kind === 'cricket' ? l.marks + ' Tr.' : cnt || l.pts ? l.pts : l.hits + ' Tr.'}</td>${cnt ? `<td>${l.rest}</td>` : ''}</tr>`).join('')}</tbody></table>`;
}

/* ---------- Statistik ---------- */
const F = { pid: null, mode: 'x01', range: 'all', vs: '', from: '', to: '' };
const RANGES = [['7', '7 Tage'], ['30', '30 Tage'], ['365', '1 Jahr'], ['all', 'Alles'], ['own', 'Zeitraum']];
function statMatches(pid) {
  const d0 = F.range === 'own' ? (F.from ? new Date(F.from + 'T00:00') : 0) : F.range === 'all' ? 0 : Date.now() - F.range * 864e5, d1 = F.range === 'own' && F.to ? +new Date(F.to + 'T23:59:59') : Infinity;
  return S.matches.filter(m => m.mode === F.mode && m.st[pid] && m.at >= d0 && m.at <= d1).sort((a, b) => a.at - b.at);
}
const METRIC = { x01: ['Average pro Match', x => x.darts ? (x.pts || 0) / x.darts * 3 : null], cricket: ['Treffer pro Runde', x => x.darts ? (x.marks || 0) / x.darts * 3 : null], elim: ['Average pro Match', x => x.darts ? (x.pts || 0) / x.darts * 3 : null], killer: ['Genommene Leben', x => x.kills || 0],
  atc: ['Trefferquote in Prozent', x => x.darts ? (x.hits || 0) / x.darts * 100 : null], c121: ['Höchstes Ziel', x => x.score || null] };
METRIC.cutthroat = METRIC.cricket;
const metric = m => METRIC[m] || ['Punkte pro Spiel', x => x.score || 0];
const wins = (l, pid) => l.filter(m => m.sides.length > 1 && m.win >= 0 && m.sides[m.win].ids.includes(pid)).length;
VIEWS.statistik = () => {
  if (!S.players.length) return '<div class="wrap"><h1>Statistik</h1><div class="empty"><h2>Noch keine Werte</h2><p>Leg einen Spieler an und spiel ein Match. Danach stehen hier Average, Checkout-Quote und Verlauf.</p><button class="btn main" data-a="mode" data-v="x01">Erstes Match starten</button></div></div>';
  if (!S.players.some(p => p.id === F.pid)) F.pid = S.players.slice().sort((a, b) => S.matches.filter(m => m.st[b.id]).length - S.matches.filter(m => m.st[a.id]).length)[0].id;
  if (F.vs === F.pid || !S.players.some(p => p.id === F.vs)) F.vs = '';
  const l = statMatches(F.pid), own = l.map(m => m.st[F.pid]), cols = COLS[F.mode], duel = l.filter(m => m.sides.length > 1), v = F.vs && statMatches(F.vs);
  const sel = (id, act, list, cur, lab) => `<select id="${id}" data-c="${act}" aria-label="${lab}">${list.map(([a, b]) => `<option value="${esc(a)}" ${a === cur ? 'selected' : ''}>${esc(b)}</option>`).join('')}</select>`;
  const meet = v ? l.filter(m => m.st[F.vs] && !m.sides.some(s => s.ids.includes(F.pid) && s.ids.includes(F.vs))) : [];
  return `<div class="wrap"><h1>Statistik</h1><div class="grid cols2" style="gap:10px">${sel('s-p', 'f:pid', S.players.map(p => [p.id, p.name]), F.pid, 'Spieler')}${sel('s-m', 'f:mode', Object.entries(E.MODES).map(([k, m]) => [k, m.name]), F.mode, 'Spiel')}</div>
  ${seg('range', RANGES, F.range)}${F.range === 'own' ? `<div class="row" style="flex-wrap:nowrap"><input type="date" id="s-from" data-c="f:from" value="${F.from}" aria-label="Von"><input type="date" id="s-to" data-c="f:to" value="${F.to}" aria-label="Bis"></div>` : ''}
  ${!l.length ? `<div class="empty"><h2>Keine Spiele in diesem Zeitraum</h2><p>${esc(name(F.pid))} hat hier noch kein ${E.MODES[F.mode].name} zu Ende gespielt.</p></div>` : `
  <section class="kpis"><div><b>${duel.length ? `${wins(l, F.pid)} / ${duel.length}` : l.length}</b>${duel.length ? 'Matches gewonnen' : 'Spiele'}</div>${cols.map(([t, f]) => `<div><b>${f(own)}</b>${t}</div>`).join('')}</section>
  ${l.length > 1 ? `<section><h2>${metric(F.mode)[0]}</h2><div class="chart" id="chart"></div></section>` : ''}`}
  ${S.players.length > 1 ? `<section class="grid" style="gap:12px"><h2>Vergleich</h2>${sel('s-v', 'f:vs', [['', 'Mit wem vergleichen?'], ...S.players.filter(p => p.id !== F.pid).map(p => [p.id, p.name])], F.vs, 'Vergleichen mit')}
    ${v ? `<div class="scroll"><table class="t"><thead><tr><th>Werte</th><th>${esc(name(F.pid))}</th><th>${esc(name(F.vs))}</th></tr></thead><tbody><tr><td>Direkte Siege</td><td>${wins(meet, F.pid)}</td><td>${wins(meet, F.vs)}</td></tr>${cols.map(([t, f]) => `<tr><td>${t}</td><td>${f(own)}</td><td>${f(v.map(m => m.st[F.vs]))}</td></tr>`).join('')}</tbody></table></div>` : ''}</section>` : ''}
  ${l.length ? `<section><h2>Spiele</h2><div class="list">${l.slice().reverse().slice(0, 60).map(m => matchRow(m)).join('')}</div></section>` : ''}</div>`;
};
function matchRow(m) {
  const me = m.sides.findIndex(s => s.ids.includes(F.pid)), foes = m.sides.filter((_, i) => i !== me);
  const res = foes.length ? (m.win === me ? 'Sieg' : m.win < 0 ? 'Remis' : foes.length > 1 ? 'Platz ' + m.sides[me].place : 'Niederlage') : metric(m.mode)[1](m.st[F.pid]);
  const val = metric(m.mode)[1](m.st[F.pid]);
  return `<button data-a="open" data-v="${esc(m.id)}"><b>${foes.length ? 'gegen ' + esc(foes.map(s => sideName(s.ids)).join(', ')) : 'allein'}</b><strong>${typeof res === 'number' ? f1(res) : res}</strong><small>${day(m.at, { day: 'numeric', month: 'short', year: 'numeric' })}${foes.length && val !== null ? ', ' + metric(m.mode)[0] + ' ' + f1(val) : ''}</small></button>`;
}
ACT.range = v => { F.range = String(v); render(); };
for (const k of ['pid', 'mode', 'vs', 'from', 'to']) ACT['f:' + k] = v => { F[k] = v; render(); };
const chartRO = new ResizeObserver(() => drawChart());
let chartW = 0;
AFTER.statistik = () => { chartRO.disconnect(); chartW = 0; const c = $('#chart'); if (c) chartRO.observe(c); };
function drawChart() {
  const box = $('#chart'); if (!box || box.clientWidth === chartW) return;
  const W = chartW = box.clientWidth, H = 240, f = metric(F.mode)[1];
  const data = statMatches(F.pid).map(m => ({ t: m.at, v: f(m.st[F.pid]) })).filter(d => d.v !== null).slice(-120); if (data.length < 2) { box.innerHTML = ''; return; }
  let lo = Math.min(...data.map(d => d.v)), hi = Math.max(...data.map(d => d.v)); const span = hi - lo || Math.max(1, Math.abs(hi) * .2);
  const step = [.1, .2, .5, 1, 2, 5, 10, 20, 50, 100, 200, 500].find(s => span / s <= 4) || 1000;
  lo = Math.floor((lo - span * .08) / step) * step; hi = Math.ceil((hi + span * .08) / step) * step; if (lo < 0 && data.every(d => d.v >= 0)) lo = 0;
  const L = 40, R = 14, X = i => L + i / (data.length - 1) * (W - L - R), Y = v => H - 28 - (v - lo) / (hi - lo) * (H - 44);
  const ticks = []; for (let v = lo; v <= hi + step / 2; v += step) ticks.push(v);
  const fmt = v => step < 1 ? v.toFixed(1) : Math.round(v), last = data[data.length - 1];
  box.innerHTML = `<svg viewBox="0 0 ${W} ${H}" role="img" aria-label="Verlauf über ${data.length} Spiele, zuletzt ${f1(last.v)}"><g font-size="13" fill="var(--soft)" font-family="Barlow,sans-serif">${ticks.map(v => `<path d="M${L} ${Y(v)}H${W - R}" stroke="var(--line)"/><text x="${L - 8}" y="${Y(v) + 4}" text-anchor="end">${fmt(v)}</text>`).join('')}<text x="${L}" y="${H - 6}">${day(data[0].t)}</text><text x="${W - R}" y="${H - 6}" text-anchor="end">${day(last.t)}</text></g>
    <path d="M${data.map((d, i) => X(i).toFixed(1) + ' ' + Y(d.v).toFixed(1)).join('L')}" fill="none" stroke="var(--accent)" stroke-width="2" stroke-linejoin="round" stroke-linecap="round"/><circle cx="${X(data.length - 1)}" cy="${Y(last.v)}" r="5" fill="var(--accent)" stroke="var(--bg)" stroke-width="2"/><g class="cur" hidden><path stroke="var(--soft)" d=""/><circle r="5" fill="var(--accent)" stroke="var(--bg)" stroke-width="2"/></g></svg><div class="tip" hidden></div>`;
  const g = box.querySelector('.cur'), tip = box.querySelector('.tip');
  const show = e => { const x = e.clientX - box.getBoundingClientRect().left, i = Math.max(0, Math.min(data.length - 1, Math.round((x - L) / (W - L - R) * (data.length - 1)))), d = data[i]; g.removeAttribute('hidden'); tip.hidden = false;
    g.firstChild.setAttribute('d', `M${X(i)} 8V${H - 28}`); g.lastChild.setAttribute('cx', X(i)); g.lastChild.setAttribute('cy', Y(d.v)); tip.innerHTML = `<b>${f1(d.v)}</b>${day(d.t)}`; tip.style.left = Math.max(0, Math.min(W - tip.offsetWidth, X(i) - tip.offsetWidth / 2)) + 'px'; };
  box.onpointermove = show; box.onpointerdown = show; box.onpointerleave = () => { g.setAttribute('hidden', ''); tip.hidden = true; };
}
let from = 'statistik', fromArg = null;
ACT.open = id => { from = view; fromArg = arg; go('detail', String(id)); };
VIEWS.detail = () => {
  const m = S.matches.find(x => x.id === arg); if (!m) { view = 'statistik'; return VIEWS.statistik(); }
  const x = E.replay(m.cfg, m.ev.map(e => typeof e === 'number' ? ['d', e] : e));
  return `<div class="wrap"><div class="head"><button class="icon" data-a="backTo" aria-label="Zurück">${I.back}</button><div style="flex:1"><h1>${esc(modeName(m.cfg))}</h1><p class="soft">${new Date(m.at).toLocaleString('de-CH', { dateStyle: 'long', timeStyle: 'short' })}</p></div></div>
  <table class="t"><thead><tr><th>Platz</th><th>${m.cfg.sets > 1 ? 'Sätze' : m.cfg.legs > 1 ? 'Legs' : 'Punkte'}</th></tr></thead><tbody>${m.rank.map(i => m.sides[i]).map(s => `<tr class="${s.place === 1 ? 'me' : ''}"><td>${s.place}. ${esc(sideName(s.ids))}</td><td>${m.cfg.sets > 1 ? s.sets : m.cfg.legs > 1 ? s.legs : s.score}</td></tr>`).join('')}</tbody></table>
  ${statTable(m.mode, x.st)}<section><h2>Aufnahmen</h2><div class="scroll">${logHtml(x)}</div></section><button class="btn warn" data-a="delMatch">Spiel löschen</button></div>`;
};
ACT.backTo = () => go(from, fromArg);
ACT.delMatch = async () => { if (await ask('Spiel löschen?', 'Es verschwindet auch aus der Statistik.', 'Löschen', 1)) { S.drop('m', arg); go(from, fromArg); } };

/* ---------- Turniere ---------- */
const TT = [['ko', 'K.-o.'], ['dko', 'Doppel-K.-o.'], ['rr', 'Jeder gegen jeden']];
let tDraft = null;
VIEWS.turniere = () => `<div class="wrap"><div class="head"><h1>Turniere</h1><button class="btn main" data-a="newTour">Neues Turnier</button></div>${S.tours.length ? `<div class="list">${S.tours.slice().sort((a, b) => b.at - a.at).map(t => { const v = E.viewTour(t), left = v.matches.filter(m => m.ready).length; return `<button data-a="tour" data-v="${esc(t.id)}"><b>${esc(t.name)}</b><strong>${v.done ? esc(name(v.champion)) : left + ' offen'}</strong><small>${TT.find(x => x[0] === t.type)[1]}, ${t.players.length} Spieler, ${day(t.at)}</small></button>`; }).join('')}</div>` : '<div class="empty"><h2>Noch kein Turnier</h2><p>K.-o., Doppel-K.-o. oder jeder gegen jeden, mit X01 oder Cricket. Auslosung, Freilose und Tabelle rechnet die App.</p></div>'}</div>`;
ACT.newTour = () => { tDraft = { mode: 'x01', type: 'ko', ids: S.players.map(p => p.id).slice(0, 16), name: 'Turnier ' + day(Date.now(), { day: 'numeric', month: 'long' }), opts: { ...E.MODES.x01.cfg }, third: true, double: false }; go('neues-turnier'); };
ACT.tour = id => go('turnier', String(id));
VIEWS['neues-turnier'] = () => {
  const d = tDraft; if (!d) { view = 'turniere'; return VIEWS.turniere(); }
  return `<div class="wrap"><div class="head"><button class="icon" data-a="toTours" aria-label="Zurück">${I.back}</button><h1 style="flex:1">Neues Turnier</h1></div><div class="grid cols2"><section class="grid" style="gap:20px;align-content:start">
    <div class="opt"><span>Name</span><input type="text" id="t-name" data-c="tName" maxlength="40" value="${esc(d.name)}"></div><div class="opt"><span>Modus</span>${seg('tType', TT, d.type)}</div>
    ${d.type === 'ko' ? toggle('tFlag:third', 'Spiel um Platz 3', d.third) : d.type === 'rr' ? toggle('tFlag:double', 'Hin- und Rückrunde', d.double) : '<p class="soft">Wer zweimal verliert, ist draussen. Gewinnt im Final der Sieger der Verliererrunde, gibt es ein Entscheidungsspiel.</p>'}
    <div class="opt"><span>Spieler (${d.ids.length} von höchstens 16)</span><div class="seg">${S.players.map(p => `<button data-a="tPl" data-v="${esc(p.id)}" aria-pressed="${d.ids.includes(p.id)}">${esc(p.name)}</button>`).join('')}</div>
    <form class="row" data-f="newp" style="flex-wrap:nowrap"><input type="text" id="newp" maxlength="20" placeholder="Neuer Spieler" aria-label="Neuer Spieler" autocomplete="off"><button class="btn">Anlegen</button></form></div></section>
  <section class="grid" style="gap:20px;align-content:start"><div class="opt"><span>Spiel</span>${seg('tMode', [['x01', 'X01'], ['cricket', 'Cricket']], d.mode)}</div>${INFO[d.mode].o.filter(o => o.k !== 'playOut').map(o => optHtml(d, o)).join('')}</section></div>
  <div class="go-bar"><button class="btn go big" data-a="tCreate">Auslosen und starten</button></div></div>`;
};
ACT.toTours = () => go('turniere');
ACT.tName = v => { tDraft.name = v; };
ACT.tType = v => { tDraft.type = v; render(); };
ACT['tFlag:third'] = () => { tDraft.third = !tDraft.third; render(); }; ACT['tFlag:double'] = () => { tDraft.double = !tDraft.double; render(); };
ACT.tMode = v => { tDraft.mode = v; tDraft.opts = { ...E.MODES[v].cfg }; render(); };
ACT.tPl = id => { id = String(id); const a = tDraft.ids, i = a.indexOf(id); if (i >= 0) a.splice(i, 1); else if (a.length < 16) a.push(id); render(); };
ACT.tCreate = () => {
  const d = tDraft; if (d.ids.length < 2) return toast('Ein Turnier braucht mindestens zwei Spieler.');
  if (d.ids.length > 16) return toast('Höchstens 16 Spieler.');
  const players = E.shuffle(d.ids), t = { id: S.id(), at: Date.now(), name: d.name.trim() || 'Turnier', type: d.type, players, mode: d.mode, opts: { ...d.opts, playOut: false }, matches: E.makeTour(d.type, players, d) };
  S.put('t', t); go('turnier', t.id);
};
VIEWS.turnier = () => {
  const t = S.tours.find(x => x.id === arg); if (!t) { view = 'turniere'; return VIEWS.turniere(); }
  const v = E.viewTour(t), nm = p => p === undefined ? 'offen' : p === E.BYE ? 'Freilos' : esc(name(p));
  const box = m => `<button class="duel ${m.ready ? 'ready' : ''}" data-a="duel" data-v="${m.i}" ${m.ready || m.res ? '' : 'disabled'}>${[m.pa, m.pb].map((p, k) => `<span class="${m.res ? (m.res.w === k ? 'w' : 'l') : p === undefined || p === E.BYE ? 'l' : ''}">${nm(p)}<b>${m.res ? m.res.s[k] : ''}</b></span>`).join('')}</button>`;
  const parts = { w: t.type === 'dko' ? 'Gewinnerrunde' : '', l: 'Verliererrunde', gf: 'Final', third: 'Spiel um Platz 3', rr: '' };
  const cols = p => { const l = v.matches.filter(m => m.part === p && !m.skip && !(p === 'gf' && m.round === 2 && m.pa === undefined)), rounds = [...new Set(l.map(m => m.round))], n = rounds.length;
    return !l.length ? '' : `<section>${parts[p] ? `<h2 style="padding-bottom:10px">${parts[p]}</h2>` : ''}<div class="tree">${rounds.map((r, i) => `<div><h3>${p === 'w' && t.type === 'ko' ? (['Final', 'Halbfinal', 'Viertelfinal'][n - 1 - i] || `Runde ${r}`) : p === 'gf' ? (r === 2 ? 'Entscheidungsspiel' : 'Finalspiel') : p === 'third' ? '' : `Runde ${r}`}</h3>${l.filter(m => m.round === r).map(box).join('')}</div>`).join('')}</div></section>`; };
  return `<div class="wrap"><div class="head"><button class="icon" data-a="toTours" aria-label="Zurück">${I.back}</button><div style="flex:1"><h1>${esc(t.name)}</h1><p class="soft">${TT.find(x => x[0] === t.type)[1]}, ${esc(modeName({ mode: t.mode, ...t.opts }))}</p></div></div>
  ${v.done ? `<section class="champ"><p>Turniersieg</p><h2>${esc(name(v.champion))}</h2></section>` : `<p>Rot umrandete Spiele sind bereit. Tippe eines an, um es zu spielen oder das Ergebnis einzutragen.</p>`}
  ${v.table ? `<div class="scroll"><table class="t"><thead><tr><th>Tabelle</th><th>Spiele</th><th>Siege</th><th>${t.opts.sets > 1 ? 'Sätze' : 'Legs'}</th><th>Punkte</th></tr></thead><tbody>${v.table.map((r, i) => `<tr class="${i ? '' : 'me'}"><td>${i + 1}. ${esc(name(r.p))}</td><td>${r.played}</td><td>${r.won}</td><td>${r.lf}:${r.la}</td><td>${r.pts}</td></tr>`).join('')}</tbody></table></div>` : ''}
  ${['w', 'l', 'gf', 'third', 'rr'].map(cols).join('')}<button class="btn warn" data-a="delTour">Turnier löschen</button></div>`;
};
ACT.delTour = async () => { if (await ask('Turnier löschen?', 'Die gespielten Matches bleiben in der Statistik.', 'Löschen', 1)) { S.drop('t', arg); go('turniere'); } };
// Spiele, die auf dem Ergebnis von Spiel i aufbauen und schon gespielt sind
const depends = (t, i) => t.matches.some((m, k) => k !== i && m.res && [m.a, m.b].some(s => s.w === i || s.l === i));
ACT.duel = async i => {
  const t = S.tours.find(x => x.id === arg), m = E.viewTour(t).matches[i], g = t.matches[i], need = t.opts.sets > 1 ? t.opts.sets : t.opts.legs;
  if (m.res) {
    const mid = m.res.mid && S.matches.some(x => x.id === m.res.mid), lock = depends(t, i);
    const a = await sheet(`<h2>${esc(name(m.pa))} ${m.res.s[0]} : ${m.res.s[1]} ${esc(name(m.pb))}</h2>${mid ? '<button class="btn" data-ok="see">Spiel ansehen</button>' : ''}${lock ? '<p class="soft">Das Ergebnis lässt sich nicht mehr ändern, weil ein späteres Spiel darauf aufbaut.</p>' : '<button class="btn warn" data-ok="reset">Ergebnis zurücksetzen</button>'}<button class="btn" data-ok="">Schliessen</button>`);
    if (a === 'see') { from = 'turnier'; fromArg = arg; go('detail', m.res.mid); }
    if (a === 'reset') { if (m.res.mid) S.drop('m', m.res.mid); g.res = null; S.put('t', t); render(); }
    return;
  }
  const a = await sheet(`<h2>${esc(name(m.pa))} gegen ${esc(name(m.pb))}</h2><p>Wer hat den ersten Anwurf?</p><button class="btn go" data-ok="0">${esc(name(m.pa))} beginnt</button><button class="btn go" data-ok="1">${esc(name(m.pb))} beginnt</button><button class="btn" data-ok="man">Nur Ergebnis eintragen</button><button class="btn" data-ok="">Schliessen</button>`);
  if (a === '0' || a === '1') { const s = [{ ids: [m.pa] }, { ids: [m.pb] }]; return launch(t.mode, t.opts, a === '1' ? s.reverse() : s, { id: t.id, i, flip: a === '1' }); }
  if (a === 'man') {
    const w = await sheet(`<h2>Wer hat gewonnen?</h2><button class="btn go" data-ok="0">${esc(name(m.pa))}</button><button class="btn go" data-ok="1">${esc(name(m.pb))}</button><button class="btn" data-ok="">Abbrechen</button>`); if (!w) return;
    const l = need > 1 ? await sheet(`<h2>${t.opts.sets > 1 ? 'Sätze' : 'Legs'} von ${esc(name(+w ? m.pa : m.pb))}</h2><div class="seg">${Array.from({ length: need }, (_, k) => `<button data-ok="${k}">${k}</button>`).join('')}</div>`) : '0'; if (l === null) return;
    g.res = { w: +w, s: +w ? [+l, need] : [need, +l] }; S.put('t', t); render();
  }
};

/* ---------- Spieler ---------- */
VIEWS.spieler = () => `<div class="wrap"><h1>Spieler</h1><form class="row" data-f="newp" style="flex-wrap:nowrap;max-width:520px"><input type="text" id="newp" maxlength="20" placeholder="Name" aria-label="Neuer Spieler" autocomplete="off"><button class="btn main">Anlegen</button></form>
  ${S.players.length ? `<div class="list">${S.players.slice().sort((a, b) => a.name.localeCompare(b.name, 'de')).map(p => { const l = S.matches.filter(m => m.st[p.id]), x = l.filter(m => m.mode === 'x01').map(m => m.st[p.id]); return `<button data-a="player" data-v="${esc(p.id)}"><b>${esc(p.name)}</b><strong>${x.length ? 'Ø ' + COLS.x01[0][1](x) : '–'}</strong><small>${count(l.length, 'Spiel', 'Spiele')}, ${wins(l, p.id)} gewonnen</small></button>`; }).join('')}</div>` : '<div class="empty"><h2>Wer steht an der Linie?</h2><p>Leg dich und deine Mitspieler an. Danach merkt sich die App alle Werte pro Person.</p></div>'}</div>`;
ACT.player = async id => {
  id = String(id); const p = S.players.find(x => x.id === id);
  const a = await sheet(`<h2>${esc(p.name)}</h2><button class="btn main" data-ok="stat">Statistik ansehen</button><div class="opt"><span>Name</span><input type="text" id="ren" maxlength="20" value="${esc(p.name)}"></div><button class="btn" data-ok="ren">Namen speichern</button><button class="btn warn" data-ok="del">Spieler löschen</button><button class="btn" data-ok="">Schliessen</button>`);
  if (a === 'stat') { F.pid = id; go('statistik'); }
  if (a === 'ren') { const n = $('#ren').value.trim(); if (n && n !== p.name) { if (S.players.some(x => x.id !== id && x.name.toLowerCase() === n.toLowerCase())) return toast(`${n} gibt es schon.`); p.name = n; S.put('p', p); render(); } }
  if (a === 'del' && await ask(`${p.name} löschen?`, 'Gespielte Matches bleiben erhalten, der Name darin geht verloren.', 'Löschen', 1)) { S.drop('p', id); render(); }
};

/* ---------- Optionen ---------- */
VIEWS.optionen = () => {
  const s = S.settings, sync = { an: 'Spieler, Spiele und Turniere sind mit deinem Konto abgeglichen und erscheinen auf all deinen Geräten.', verbindet: 'Abgleich wird aufgebaut …', gestört: 'Der Abgleich ist gerade unterbrochen. Neues bleibt auf diesem Gerät und wird später übertragen.', voll: 'Der Kontospeicher ist voll. Neues bleibt nur auf diesem Gerät.', lokal: 'Alles liegt nur in diesem Browser. Für ein anderes Gerät nimm die Sicherung unten.' }[S.sync];
  return `<div class="wrap"><h1>Optionen</h1><div class="grid cols2"><section><h2>Spiel</h2>
    ${'speechSynthesis' in window ? toggle('set:voice', 'Punkte ansagen', s.voice, 'Eine Stimme ruft jede Aufnahme und das Restfinish') : ''}
    ${toggle('set:askDbl', 'Nach Doppel-Darts fragen', s.askDbl, 'Nötig für die Checkout-Quote, wenn du Summen eingibst')}
    ${toggle('set:wake', 'Bildschirm im Spiel anlassen', s.wake, 'Wo der Browser es erlaubt')}
    <div class="opt" style="padding:14px 0"><span>Tempo des Bots</span>${seg('botMs', [[1500, 'Ruhig'], [900, 'Normal'], [350, 'Schnell']], s.botMs)}</div></section>
  <section class="grid" style="gap:14px;align-content:start"><h2>Daten</h2><p>${sync}</p><p class="soft">${count(S.matches.length, 'Spiel', 'Spiele')}, ${S.players.length} Spieler, ${count(S.tours.length, 'Turnier', 'Turniere')}</p>
    <button class="btn" data-a="copy">Sicherung kopieren</button><div class="opt"><span>Sicherung einspielen</span><textarea id="restore" placeholder="Kopierte Sicherung hier einfügen"></textarea><button class="btn" data-a="restore">Einspielen</button></div><button class="btn warn" data-a="wipe">Alle Spiele löschen</button></section></div></div>`;
};
for (const k of ['voice', 'askDbl', 'wake']) ACT['set:' + k] = () => { S.settings[k] = !S.settings[k]; S.save('settings'); if (k === 'voice' && S.settings.voice) say('Ansage ist an'); render(); };
ACT.botMs = v => { S.settings.botMs = v; S.save('settings'); render(); };
ACT.copy = async () => { const t = S.backup(); try { await navigator.clipboard.writeText(t); toast('Sicherung kopiert. Füg sie in eine Notiz ein.'); } catch (e) { const a = $('#restore'); a.value = t; a.select(); toast('Markiert. Kopiere den Text jetzt von Hand.'); } };
ACT.restore = () => { try { const n = S.restore($('#restore').value); toast(n ? `${n} Einträge übernommen.` : 'Alles war schon vorhanden.'); render(); } catch (e) { toast('Das ist keine gültige Sicherung.'); } };
ACT.wipe = async () => { if (S.matches.length && await ask('Alle Spiele löschen?', `${S.matches.length} Spiele und ihre Statistik verschwinden, auch auf anderen Geräten. Spieler bleiben.`, 'Alles löschen', 1)) { S.matches.slice().forEach(m => S.drop('m', m.id)); render(); } };

/* ---------- Zuschauen auf zweitem Gerät ---------- */
VIEWS.live = () => {
  const l = S.live; if (!l) return `<div class="wrap"><div class="empty"><h2>Das Spiel ist zu Ende</h2><button class="btn main" data-a="home">Zur Startseite</button></div></div>`;
  Object.assign(names, l.cur.names); liveSt = E.replay(l.cur.cfg, l.cur.ev); const x = liveSt;
  return `<div class="match live"><div class="bar"><button class="icon" data-a="home" aria-label="Zurück">${I.back}</button><div>${esc(modeName(l.cur.cfg))}<small>${x.over ? (x.winner >= 0 ? esc(sideName(x.sides[x.winner].ids)) + ' gewinnt' : 'Unentschieden') : hasLegs(x) ? `Leg ${x.leg}` : 'Live vom anderen Gerät'}</small></div><span class="icon"></span></div><div class="score ${x.sides.length > 2 && x.kind !== 'cricket' ? 'many' : ''}">${scoreHtml(x)}</div>${x.over ? '' : hintHtml(x)}</div>`;
};

/* ---------- Stimme, Mikrofon, Bildschirm ---------- */
function say(t) { try { const u = new SpeechSynthesisUtterance(t); u.lang = 'de-DE'; const v = speechSynthesis.getVoices().find(x => x.lang.startsWith('de')); if (v) u.voice = v; u.rate = 1.05; speechSynthesis.cancel(); speechSynthesis.speak(u); } catch (e) { /* ohne Ton weiter */ } }
ACT.mic = () => {
  let r; try { r = new SR(); } catch (e) { micOff = true; return render(); }
  r.lang = 'de-DE'; r.maxAlternatives = 5; toast('Sag die Punkte, zum Beispiel "sechzig".');
  r.onresult = e => { const n = [...e.results[0]].map(a => E.spoken(a.transcript)).find(x => x !== null && x <= 180); if (n === undefined) return toast('Nicht verstanden. Versuch es nochmal.'); typed = String(n); render(); toast(`${n} verstanden. Mit OK eintragen.`); };
  r.onerror = e => { if (['not-allowed', 'service-not-allowed', 'audio-capture'].includes(e.error)) { micOff = true; render(); toast('Spracheingabe ist hier nicht verfügbar.'); } else if (e.error !== 'aborted') toast('Nichts gehört.'); };
  try { r.start(); } catch (e) { /* läuft schon */ }
};
let lock;
async function wake() { try { if (S.settings.wake && S.cur && !document.hidden) { lock = await navigator.wakeLock?.request('screen'); } } catch (e) { /* nicht erlaubt */ } }
document.addEventListener('visibilitychange', wake);

/* ---------- Los ---------- */
S.onchange = () => {
  if (view === 'live') return render();
  if (view === 'match' || $('#sheet').open || ['INPUT', 'TEXTAREA', 'SELECT'].includes(document.activeElement?.tagName)) return;
  render();
};
const h0 = location.hash.slice(1);
view = S.cur && !E.replay(S.cur.cfg, S.cur.ev).over && (h0 === 'match' || !h0) && S.cur.ev.length ? 'match' : TABS.some(t => t[0] === h0) ? h0 : 'spielen';
render(true);
// Eigenständig gehostet: als App installierbar und offline nutzbar
if (window.top === window && location.protocol === 'https:' && !window.claude) {
  const l = document.createElement('link'); l.rel = 'manifest'; l.href = 'manifest.webmanifest'; document.head.append(l);
  navigator.serviceWorker?.register('sw.js').catch(() => {});
}
}
