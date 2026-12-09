/* =========================================================
   RE|SKIN – Interaktionen, ohne Abhängigkeiten
   Ohne JavaScript bleibt alles nutzbar: Die Behandlungen stehen
   untereinander, das FAQ klappt nativ auf, alle Links funktionieren.
   Kein Tracking, keine externen Skripte.
   ========================================================= */
(() => {
  'use strict';

  const root = document.documentElement;
  // «js-ready» sagt der Notbremse im Kopf von index.html, dass dieses Skript läuft
  root.classList.add('js', 'js-ready');

  const $ = (sel, el = document) => el.querySelector(sel);
  const $$ = (sel, el = document) => Array.from(el.querySelectorAll(sel));
  const reduceMotion = matchMedia('(prefers-reduced-motion: reduce)');
  const EASE_OUT = 'cubic-bezier(.23, 1, .32, 1)';

  // iOS Safari zeigt :active nur mit Touch-Listener. So reagieren Buttons schon beim Antippen.
  document.addEventListener('touchstart', () => {}, { passive: true });

  $$('[data-year]').forEach(el => { el.textContent = String(new Date().getFullYear()); });

  initReveals();
  initHeader();
  initNav();
  $$('[data-tabs]').forEach(initTabs);
  $$('.faq-item').forEach(initDisclosure);
  $$('[data-compare]').forEach(initCompare);
  initFloatingCta();
  initScrollSpy();

  /* ---------- Einblendungen beim Scrollen ----------
     Titel steigen aus ihrer Grundlinie, der Ablauf zeichnet sich, Licht fällt auf die Bilder.
     Jedes Element nur einmal. Der Kopf von index.html setzt «reveal-on» nur ohne Wunsch nach
     reduzierter Bewegung. Ohne diese Klasse (oder beim Drucken) ist alles sofort sichtbar. */
  function initReveals() {
    if (!root.classList.contains('reveal-on')) return;
    const items = $$('[data-reveal]');
    const off = () => root.classList.remove('reveal-on');
    if (!items.length || !('IntersectionObserver' in window)) { off(); return; }
    $$('[data-reveal="words"]').forEach(splitWords);

    const io = new IntersectionObserver(entries => {
      entries.forEach(en => {
        if (!en.isIntersecting) return;
        en.target.classList.add('is-in');
        io.unobserve(en.target);
      });
    }, { rootMargin: '0px 0px -8% 0px' });
    items.forEach(el => io.observe(el));

    // Am Seitenende wartet nichts mehr, auch nicht ganz unten Liegendes
    const end = $('.ftr');
    if (end) {
      const endIo = new IntersectionObserver(entries => {
        if (!entries.some(en => en.isIntersecting)) return;
        items.forEach(el => el.classList.add('is-in'));
        io.disconnect();
        endIo.disconnect();
      });
      endIo.observe(end);
    }
    addEventListener('beforeprint', off);
    reduceMotion.addEventListener('change', e => { if (e.matches) off(); });
  }

  /* Titel in Wörter aufteilen: jedes Wort in einer Maske, Screenreader lesen den ganzen Titel.
     Angepasst nach «Masked Reveal» und «Staggered Word Reveal» aus github.com/MengTo/Skills,
     ohne GSAP. MIT License, Copyright (c) 2026 Meng To (Volltext in LIZENZEN.md).
     Nur für reinen Text ohne Links oder andere Auszeichnungen. */
  function splitWords(el) {
    if (el.classList.contains('is-split') || el.children.length) return;
    const text = el.textContent.replace(/\s+/g, ' ').trim();
    el.setAttribute('aria-label', text);
    el.textContent = '';
    text.split(' ').forEach((word, i) => {
      if (i) el.appendChild(document.createTextNode(' '));
      const mask = document.createElement('span');
      mask.className = 'w';
      mask.setAttribute('aria-hidden', 'true');
      const inner = document.createElement('span');
      inner.textContent = word;
      inner.style.setProperty('--i', String(i));
      mask.appendChild(inner);
      el.appendChild(mask);
    });
    el.classList.add('is-split');
  }

  /* ---------- Kopfzeile: feine Linie, sobald gescrollt wird ---------- */
  function initHeader() {
    const hdr = $('.hdr');
    if (!hdr) return;
    let queued = false;
    const update = () => { hdr.classList.toggle('is-scrolled', window.scrollY > 4); queued = false; };
    addEventListener('scroll', () => {
      if (!queued) { queued = true; requestAnimationFrame(update); }
    }, { passive: true });
    update();
  }

  /* ---------- Navigation: «Menü» auf Handy und Tablet ---------- */
  function initNav() {
    const nav = $('.nav');
    const btn = nav && $('.menu-btn', nav);
    if (!btn) return;
    const isOpen = () => btn.getAttribute('aria-expanded') === 'true';
    const set = open => {
      btn.setAttribute('aria-expanded', String(open));
      nav.classList.toggle('is-open', open);
      root.classList.toggle('menu-open', open);
    };
    btn.addEventListener('click', () => set(!isOpen()));
    nav.addEventListener('click', e => { if (e.target.closest('.nav-panel a')) set(false); });
    document.addEventListener('click', e => { if (isOpen() && !nav.contains(e.target)) set(false); });
    document.addEventListener('keydown', e => {
      if (e.key === 'Escape' && isOpen()) { set(false); btn.focus(); }
    });
    // Wer per Tab aus dem Menü hinausgeht, schliesst es
    nav.addEventListener('focusout', e => {
      if (isOpen() && e.relatedTarget && !nav.contains(e.relatedTarget)) set(false);
    });
    matchMedia('(min-width: 1080px)').addEventListener('change', () => set(false));
  }

  /* ---------- Behandlungswahl: Tabs nach dem ARIA-Muster ----------
     Pfeiltasten, Pos1 und Ende wechseln. Tastatur wechselt sofort,
     Klick und Touch mit kurzer Überblendung. */
  function initTabs(box) {
    const list = $('.tabs-list', box);
    const ind = $('.tabs-ind', box);
    const tabs = list ? $$('.tab', list) : [];
    const panels = tabs.map(tab => document.getElementById(tab.dataset.panel));
    if (!tabs.length || panels.some(p => !p)) return;

    list.setAttribute('role', 'tablist');
    list.setAttribute('aria-label', 'Behandlung wählen');
    tabs.forEach((tab, i) => {
      tab.setAttribute('role', 'tab');
      tab.setAttribute('aria-controls', panels[i].id);
      panels[i].setAttribute('role', 'tabpanel');
      panels[i].setAttribute('aria-labelledby', tab.id);
    });

    let active = -1;

    const instant = () => {
      box.classList.add('is-instant');
      box.getBoundingClientRect(); // Stil anwenden, bevor Übergänge wieder gelten
      requestAnimationFrame(() => box.classList.remove('is-instant'));
    };

    function placeIndicator() {
      if (!ind || active < 0) return;
      const label = tabs[active].firstElementChild || tabs[active];
      const l = list.getBoundingClientRect();
      const r = label.getBoundingClientRect();
      ind.style.transform = `translateX(${(r.left - l.left).toFixed(1)}px) scaleX(${(r.width / 100).toFixed(4)})`;
    }

    function select(i, { focus = false, now = false } = {}) {
      if (i === active) { if (focus) tabs[i].focus(); return; }
      const first = active < 0;
      if (now || first) box.classList.add('is-instant');
      active = i;
      tabs.forEach((tab, j) => {
        const on = j === i;
        tab.setAttribute('aria-selected', String(on));
        tab.tabIndex = on ? 0 : -1;
        panels[j].classList.toggle('is-hidden', !on);
        // Richtung für den Wechsel: links von der aktiven Behandlung wartet links, sonst rechts
        panels[j].classList.toggle('is-before', j < i);
        panels[j].classList.toggle('is-after', j > i);
        if (on) panels[j].tabIndex = 0; else panels[j].removeAttribute('tabindex');
      });
      placeIndicator();
      if (focus) tabs[i].focus();
      if (now || first) instant();
    }

    tabs.forEach((tab, i) => {
      // detail === 0: per Tastatur ausgelöst, also ohne Animation
      tab.addEventListener('click', e => select(i, { now: e.detail === 0 }));
    });
    list.addEventListener('keydown', e => {
      const i = tabs.indexOf(document.activeElement);
      if (i < 0) return;
      const last = tabs.length - 1;
      const next = { ArrowRight: i === last ? 0 : i + 1, ArrowLeft: i === 0 ? last : i - 1, Home: 0, End: last }[e.key];
      if (next === undefined) return;
      e.preventDefault();
      select(next, { focus: true, now: true });
    });

    // Direktlinks wie #tattooentfernung öffnen die passende Behandlung
    const fromHash = () => panels.findIndex(p => '#' + p.id === location.hash);
    select(Math.max(0, fromHash()), { now: true });
    addEventListener('hashchange', () => { const k = fromHash(); if (k >= 0) select(k); });

    const replace = () => { instant(); placeIndicator(); };
    if ('ResizeObserver' in window) new ResizeObserver(replace).observe(list);
    else addEventListener('resize', replace);
    if (document.fonts && document.fonts.ready) document.fonts.ready.then(replace);
  }

  /* ---------- FAQ: natives <details>, Höhe weich und unterbrechbar ----------
     Startet immer bei der aktuellen Höhe, auch mitten in einer Bewegung.
     Tastatur und reduzierte Bewegung: sofort, wie im Browser vorgesehen. */
  function initDisclosure(details) {
    const summary = $('summary', details);
    const body = $('.faq-a', details);
    if (!summary || !body || typeof details.animate !== 'function') return;
    let anim = null;
    let closing = false;

    const reset = () => {
      if (anim) anim.cancel();
      anim = null;
      closing = false;
      details.style.overflow = '';
    };

    summary.addEventListener('click', e => {
      if (reduceMotion.matches || e.detail === 0) { reset(); return; }
      e.preventDefault();
      const start = details.getBoundingClientRect().height;
      if (anim) anim.cancel();
      details.style.overflow = 'hidden';
      let end;
      if (!details.open || closing) {
        closing = false;
        details.open = true;
        end = details.getBoundingClientRect().height;
        body.animate({ opacity: [0, 1], transform: ['translateY(-4px)', 'none'] }, { duration: 220, easing: EASE_OUT });
        anim = details.animate({ height: [`${start}px`, `${end}px`] }, { duration: 260, easing: EASE_OUT });
      } else {
        closing = true;
        end = summary.getBoundingClientRect().height + (details.offsetHeight - details.clientHeight);
        anim = details.animate({ height: [`${start}px`, `${end}px`] }, { duration: 200, easing: EASE_OUT });
      }
      anim.onfinish = () => {
        if (closing) details.open = false;
        anim = null;
        closing = false;
        details.style.overflow = '';
      };
    });
  }

  /* ---------- Vorher/Nachher-Vergleich ----------
     Nur aktiv, wenn ein freigegebenes Fotopaar mit data-compare im Markup steht.
     Schieber per Tastatur (Pfeile), Touch und Maus, dazu Knöpfe «Vorher» und «Nachher». */
  function initCompare(fig) {
    const stage = $('.compare-stage', fig);
    const range = $('input[type="range"]', fig);
    const buttons = $$('[data-show]', fig);
    if (!stage || !range) return;

    const describe = v => (v >= 100 ? 'Nur Vorher sichtbar'
      : v <= 0 ? 'Nur Nachher sichtbar'
      : `Links Vorher, rechts Nachher, Trennlinie bei ${Math.round(v)} Prozent`);

    function set(value, animate) {
      const v = Math.max(0, Math.min(100, Number(value)));
      stage.classList.toggle('is-anim', Boolean(animate) && !reduceMotion.matches);
      stage.style.setProperty('--pos', `${v}%`);
      range.value = String(v);
      range.setAttribute('aria-valuetext', describe(v));
      buttons.forEach(b => b.setAttribute('aria-pressed', String(
        (b.dataset.show === 'before' && v >= 100) || (b.dataset.show === 'after' && v <= 0))));
    }

    range.addEventListener('input', () => set(range.value, false));
    buttons.forEach(b => b.addEventListener('click', () => set(b.dataset.show === 'before' ? 100 : 0, true)));

    // Ziehen direkt im Bild. Auf Touch erst ab 8 px seitlicher Bewegung, damit Scrollen frei bleibt.
    let pointer = null;
    const toValue = e => {
      const r = stage.getBoundingClientRect();
      return ((e.clientX - r.left) / r.width) * 100;
    };
    stage.addEventListener('pointerdown', e => {
      if (e.button !== 0) return;
      pointer = { id: e.pointerId, x: e.clientX, y: e.clientY, dragging: e.pointerType === 'mouse' };
      try { stage.setPointerCapture(e.pointerId); } catch (err) { /* Zeiger schon weg: Ziehen geht trotzdem */ }
      if (pointer.dragging) set(toValue(e), false);
    });
    stage.addEventListener('pointermove', e => {
      if (!pointer || e.pointerId !== pointer.id) return;
      if (!pointer.dragging) {
        const dx = Math.abs(e.clientX - pointer.x);
        const dy = Math.abs(e.clientY - pointer.y);
        if (dx > 8 && dx > dy) pointer.dragging = true; else return;
      }
      set(toValue(e), false);
    });
    stage.addEventListener('pointerup', e => {
      if (pointer && !pointer.dragging && Math.abs(e.clientX - pointer.x) < 8) set(toValue(e), true);
      pointer = null;
    });
    stage.addEventListener('pointercancel', () => { pointer = null; });

    set(range.value, false);
  }

  /* ---------- WhatsApp-Knopf (Handy und Tablet) ----------
     Erscheint nur, wenn kein anderer WhatsApp-Button im Bild ist: nie doppelt, nie über einem
     Button im Inhalt. Weg bei Einstieg, Behandlungsfeld, FAQ-Kopf, Kontakt und Fusszeile. */
  function initFloatingCta() {
    const fab = $('.wa-float');
    if (!fab) return;
    if (!('IntersectionObserver' in window)) { fab.classList.add('is-on'); return; }
    const watched = [$('.hero-actions'), ...$$('main a[href*="wa.me"]'), $('#kontakt'), $('.ftr')].filter(Boolean);
    const inView = new Map(watched.map(el => [el, true]));
    // Unten 30 % Vorlauf: Kommt bald ein Button, bleibt der Knopf gleich weg statt kurz aufzublitzen
    const io = new IntersectionObserver(entries => {
      entries.forEach(en => inView.set(en.target, en.isIntersecting));
      fab.classList.toggle('is-on', !Array.from(inView.values()).some(Boolean));
    }, { rootMargin: '0px 0px 30% 0px' });
    watched.forEach(el => io.observe(el));
  }

  /* ---------- Navigation zeigt, wo man gerade ist ---------- */
  function initScrollSpy() {
    const links = $$('.nav-list a[href^="#"]');
    if (!links.length || !('IntersectionObserver' in window)) return;
    const byId = new Map(links.map(a => [a.getAttribute('href').slice(1), a]));
    const targets = [$('.hero'), ...Array.from(byId.keys()).map(id => document.getElementById(id))].filter(Boolean);
    const io = new IntersectionObserver(entries => {
      entries.forEach(en => {
        if (!en.isIntersecting) return;
        links.forEach(a => a.removeAttribute('aria-current'));
        const link = byId.get(en.target.id);
        if (link) link.setAttribute('aria-current', 'true');
      });
    }, { rootMargin: '-45% 0px -50% 0px' });
    targets.forEach(t => io.observe(t));
  }
})();
