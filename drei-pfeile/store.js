/* Drei Pfeile – Speicher.
 * Alles liegt im Browser (localStorage). Läuft die Seite als Artifact mit Datenbank, werden Spieler,
 * Matches und Turniere zusätzlich im privaten Bereich des Benutzers abgeglichen, damit sie auf jedem
 * seiner Geräte erscheinen. Der neuere Eintrag gewinnt. */
(function () {
  'use strict';
  const KINDS = { p: 'players', m: 'matches', t: 'tours' };
  const mem = {};
  function read(key, fallback) {
    try { const v = localStorage.getItem('dp.' + key); if (v !== null) return JSON.parse(v); } catch (e) { /* gesperrt oder defekt */ }
    return mem[key] ?? fallback;
  }
  function write(key, v) {
    mem[key] = v;
    try { localStorage.setItem('dp.' + key, JSON.stringify(v)); return true; } catch (e) { return false; }
  }
  const id = () => Date.now().toString(36) + Math.random().toString(36).slice(2, 7);

  const S = {
    players: read('players', []), matches: read('matches', []), tours: read('tours', []),
    settings: { input: 'sum', askDbl: true, voice: false, wake: true, botMs: 900, ...read('settings', {}) },
    cur: read('cur', null), draft: read('draft', {}),
    gone: read('gone', {}), dirty: read('dirty', {}), dev: read('dev', '') || id(),
    live: null, sync: 'lokal', onchange: null, id,
  };
  write('dev', S.dev);

  S.save = key => write(key, S[key]);
  S.put = (k, item) => {
    item.upd = Date.now();
    const list = S[KINDS[k]], i = list.findIndex(x => x.id === item.id);
    if (i < 0) list.push(item); else list[i] = item;
    delete S.gone[k + '_' + item.id];
    const ok = write(KINDS[k], list);
    mark(k + '_' + item.id);
    return ok;
  };
  S.drop = (k, itemId) => {
    S[KINDS[k]] = S[KINDS[k]].filter(x => x.id !== itemId);
    write(KINDS[k], S[KINDS[k]]);
    S.gone[k + '_' + itemId] = Date.now(); write('gone', S.gone);
    mark(k + '_' + itemId);
  };
  function mark(key) { S.dirty[key] = 1; write('dirty', S.dirty); push(); }

  /* ---- Abgleich ---- */
  let col = null, seen = false, busy = false, liveNext;
  async function push() {
    if (!col || !seen || busy) return;
    busy = true;
    try {
      for (let key; (key = Object.keys(S.dirty)[0]);) {
        const k = key[0], itemId = key.slice(2), item = S[KINDS[k]]?.find(x => x.id === itemId);
        const at = item ? item.upd : S.gone[key];
        if (at) await col.doc(key).set(item ? { k, upd: at, v: item } : { k, upd: at, del: true });
        const now = S[KINDS[k]]?.find(x => x.id === itemId);
        if ((now ? now.upd : S.gone[key]) === at) { delete S.dirty[key]; write('dirty', S.dirty); }
      }
      S.sync = 'an';
    } catch (e) {
      S.sync = e?.code === 'quota_exceeded' ? 'voll' : 'gestört';
      if (['unavailable', 'resource_exhausted'].includes(e?.code)) setTimeout(push, 15000 + Math.random() * 5000);
    }
    busy = false;
  }
  // Laufendes Match für die Anzeige auf einem zweiten Gerät; immer nur ein Schreibvorgang gleichzeitig
  let liveBusy = false;
  S.pushLive = async cur => {
    liveNext = cur; if (!col || !seen || liveBusy) return;
    liveBusy = true;
    while (liveNext !== undefined) {
      const c = liveNext; liveNext = undefined;
      try { await col.doc('live').set({ k: 'live', dev: S.dev, upd: Date.now(), cur: c ? JSON.parse(JSON.stringify(c)) : null }); } catch (e) { /* nur Anzeige */ }
    }
    liveBusy = false;
  };

  function take(snap) {
    let changed = false;
    const remote = {};
    snap.docs.forEach(d => {
      const x = d.data(); if (!x) return;
      if (x.k === 'live') {
        const l = x.dev !== S.dev && x.cur && Date.now() - x.upd < 6 * 3600e3 ? x : null;
        if (JSON.stringify(l) !== JSON.stringify(S.live)) { S.live = l && JSON.parse(JSON.stringify(l)); changed = true; }
        return;
      }
      remote[d.id] = 1;
      const kind = KINDS[x.k], itemId = d.id.slice(2); if (!kind) return;
      const mine = S[kind].find(i => i.id === itemId), at = Math.max(mine?.upd || 0, S.gone[d.id] || 0);
      if (x.upd <= at) return;
      S[kind] = S[kind].filter(i => i.id !== itemId);
      if (x.del) S.gone[d.id] = x.upd; else { S[kind].push(JSON.parse(JSON.stringify(x.v))); delete S.gone[d.id]; }
      changed = kind;
      write(kind, S[kind]); write('gone', S.gone);
    });
    if (!snap.metadata?.fromCache) {
      if (!seen) for (const [k, kind] of Object.entries(KINDS)) S[kind].forEach(i => { if (!remote[k + '_' + i.id]) S.dirty[k + '_' + i.id] = 1; });
      seen = true; S.sync = 'an'; push();
      if (liveNext !== undefined) S.pushLive(liveNext);
    }
    if (changed) S.onchange?.();
  }
  (async () => {
    try {
      if (!window.claude?.use) return;
      const [db, user] = await Promise.all([window.claude.use('db'), window.claude.use('user')]);
      const uid = db && user && await user.id();
      if (!uid) return;
      col = db.collection('data/users/' + uid);
      S.sync = 'verbindet';
      col.onSnapshot(take, () => { col = null; S.sync = 'gestört'; S.onchange?.(); });
    } catch (e) { col = null; }
  })();

  S.backup = () => JSON.stringify({ app: 'drei-pfeile', v: 1, players: S.players, matches: S.matches, tours: S.tours });
  S.restore = text => {
    const d = JSON.parse(text);
    if (d?.app !== 'drei-pfeile') throw new Error('fremd');
    let n = 0;
    for (const [k, kind] of Object.entries(KINDS)) (d[kind] || []).forEach(i => {
      if (!i || !i.id) return;
      const mine = S[kind].find(x => x.id === i.id);
      if (!mine || (i.upd || 0) > (mine.upd || 0)) { S.put(k, i); n++; }
    });
    return n;
  };
  window.Store = S;
})();
