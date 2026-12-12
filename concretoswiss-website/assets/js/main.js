/* =========================================================
   T&G ConcretoSwiss – Interaktionen
   1. Einstiegsanimation des Emblems (WAAPI, Bildmasken)
      Aufklappbare Leistungen im Einstieg (Unterkategorien)
   2. Leistungswahl mit Materialansicht
   3. Vorher-Nachher-Regler (Betonkosmetik)
   4. Projektanfrage als E-Mail-Entwurf
   ========================================================= */
(() => {
  'use strict';

  const root = document.documentElement;
  const reduceQuery = window.matchMedia('(prefers-reduced-motion: reduce)');
  const prefersReduced = () => reduceQuery.matches;
  const canAnimate = typeof Element.prototype.animate === 'function';

  const EASE_OUT = 'cubic-bezier(0.23, 1, 0.32, 1)';
  const EASE_IN_OUT = 'cubic-bezier(0.77, 0, 0.175, 1)';
  const EASE_DRAWER = 'cubic-bezier(0.32, 0.72, 0, 1)';
  const EMAIL = 'concretoswiss@gmail.com';

  const $ = (selector, context = document) => context.querySelector(selector);
  const $$ = (selector, context = document) => Array.from(context.querySelectorAll(selector));

  const animate = (el, keyframes, options) => el.animate(keyframes, { fill: 'both', ...options });

  const live = $('#live');
  const announce = (message) => {
    if (!live) return;
    live.textContent = '';
    window.setTimeout(() => { live.textContent = message; }, 60);
  };

  const whenVisible = (el, ratio, callback) => {
    if (!('IntersectionObserver' in window)) {
      callback();
      return;
    }
    const observer = new IntersectionObserver((entries) => {
      if (entries.some((entry) => entry.isIntersecting && entry.intersectionRatio >= ratio)) {
        observer.disconnect();
        callback();
      }
    }, { threshold: [0, ratio, Math.min(1, ratio + 0.25)] });
    observer.observe(el);
  };

  const imageReady = (img) => new Promise((resolve, reject) => {
    if (img.complete && img.naturalWidth) {
      resolve();
      return;
    }
    img.addEventListener('load', resolve, { once: true });
    img.addEventListener('error', reject, { once: true });
  }).then(() => (img.decode ? img.decode().catch(() => {}) : undefined));

  const preload = (src) => {
    const img = new Image();
    img.src = src;
    return imageReady(img);
  };

  /* -------------------------------------------------------
     1. Einstiegsanimation
     Reihenfolge: Ring dreht und bremst ab, G gleitet ein,
     Schnitt läuft von links unten nach rechts oben, T rastet ein
     (zweifaches Zittern, max. 2 px, 140 ms), danach Schriftzug,
     SWISS und Schweizerkreuz. Gesamtdauer rund 1,8 s.
     ------------------------------------------------------- */
  function initIntro() {
    const emblem = $('[data-emblem]');
    if (!emblem || !root.hasAttribute('data-intro')) return;

    const img = $('.emblem__img', emblem);
    const stage = $('.emblem__stage', emblem);
    const cutline = $('.hero__cutline', emblem);
    const part = (name) => $(`.emblem__${name}`, stage);
    const running = [];
    let finished = false;

    const finish = () => {
      if (finished) return;
      finished = true;
      root.setAttribute('data-intro', 'done');
      running.forEach((animation) => animation.cancel());
      running.length = 0;
    };

    // Falls die Bilder zu lange laden, erscheint direkt das fertige Logo.
    const loadTimeout = window.setTimeout(finish, 2500);

    Promise.all([
      imageReady(img),
      preload('assets/img/emblem-core.webp'),
      ...['g', 't', 'slash', 'word', 'swiss', 'cross'].map((key) => preload(`assets/img/mask-${key}.png`)),
    ]).then(() => {
      window.clearTimeout(loadTimeout);
      if (finished) return;
      stage.style.setProperty('--emblem', `url("${img.currentSrc || img.src}")`);
      whenVisible(emblem, 0.25, start);
    }, finish);

    function start() {
      if (finished) return;
      try {
        window.sessionStorage.setItem('cs-intro-played', '1');
      } catch (error) {
        /* Speicher nicht verfügbar: Animation läuft trotzdem einmal */
      }
      root.setAttribute('data-intro', 'run');

      const run = (el, keyframes, options) => {
        const animation = animate(el, keyframes, options);
        running.push(animation);
        return animation;
      };

      // 1. Metallring dreht im Uhrzeigersinn und bremst weich ab, Mitte zeigt dunklen Beton
      run(stage, [{ opacity: 0 }, { opacity: 1 }], { duration: 180, easing: 'linear' });
      run(part('ring'), [{ transform: 'rotate(-170deg)' }, { transform: 'rotate(0deg)' }], { duration: 780, easing: EASE_DRAWER });
      run(part('shade'), [{ opacity: 1 }, { opacity: 0 }], { delay: 520, duration: 860, easing: 'linear' });

      // 2. G erscheint und gleitet von links wenige Pixel an seinen Platz
      run(part('el--g'), [
        { opacity: 0, transform: 'translateX(-5.4%)' },
        { opacity: 1, offset: 0.55 },
        { opacity: 1, transform: 'translateX(0)' },
      ], { delay: 540, duration: 340, easing: EASE_OUT });

      // 3. Diagonaler Schnitt von links unten nach rechts oben
      run(part('el--slash'), [
        { clipPath: 'polygon(64.80% 345.26%, -69.02% -143.45%, -194.38% -20.45%, -60.56% 468.26%)' },
        { clipPath: 'polygon(169.18% 242.84%, 35.37% -245.87%, -194.38% -20.45%, -60.56% 468.26%)' },
      ], { delay: 840, duration: 300, easing: EASE_IN_OUT });
      run(part('glint'), [
        { opacity: 0, transform: 'translate(0%, 0%)' },
        { opacity: 1, offset: 0.12 },
        { opacity: 1, offset: 0.84 },
        { opacity: 0, transform: 'translate(759.12%, -393.48%)' },
      ], { delay: 840, duration: 300, easing: EASE_IN_OUT });
      if (cutline) {
        run(cutline, [
          { opacity: 0, transform: 'translate(-50%, -50%) rotate(-27.4deg) scaleX(0.2)' },
          { opacity: 1, transform: 'translate(-50%, -50%) rotate(-27.4deg) scaleX(1)' },
        ], { delay: 1100, duration: 650, easing: EASE_OUT });
      }

      // 4. T kommt von rechts und rastet ein, das Emblem zittert zweimal leicht
      run(part('el--t'), [
        { opacity: 0, transform: 'translateX(16%)' },
        { opacity: 1, offset: 0.4 },
        { opacity: 1, transform: 'translateX(0)' },
      ], { delay: 1080, duration: 200, easing: 'cubic-bezier(0.5, 0, 0.9, 0.55)' });
      run(stage, [
        { transform: 'translate3d(0, 0, 0)' },
        { transform: 'translate3d(-2px, 0, 0)' },
        { transform: 'translate3d(2px, 0, 0)' },
        { transform: 'translate3d(-1px, 0, 0)' },
        { transform: 'translate3d(1px, 0, 0)' },
        { transform: 'translate3d(0, 0, 0)' },
      ], { delay: 1280, duration: 140, easing: 'linear', fill: 'none' });

      // 5. CONCRETO SWISS und Schweizerkreuz erscheinen
      run(part('el--word'), [
        { opacity: 0, transform: 'translateY(12%)' },
        { opacity: 1, transform: 'translateY(0)' },
      ], { delay: 1360, duration: 300, easing: EASE_OUT });
      run(part('el--swiss'), [{ opacity: 0 }, { opacity: 1 }], { delay: 1430, duration: 270, easing: 'ease-out' });
      run(part('el--cross'), [
        { opacity: 0, transform: 'scale(0.92)' },
        { opacity: 1, transform: 'scale(1)' },
      ], { delay: 1500, duration: 260, easing: EASE_OUT });

      // Übergabe an das unveränderte Originalbild: scharf und ruhig
      const handover = run(img, [{ opacity: 0 }, { opacity: 1 }], { delay: 1700, duration: 100, easing: 'linear' });
      handover.finished.then(finish, () => {});
      window.setTimeout(finish, 2600);
    }
  }

  /* -------------------------------------------------------
     Leistungen im Einstieg: aufklappbare Unterkategorien
     Grundlage ist <details>/<summary>, das auch ohne
     JavaScript funktioniert. Das Skript ergänzt weiches
     Auf- und Zuklappen und hält jeweils eine Leistung offen.
     ------------------------------------------------------- */
  function initHeroServices() {
    const items = $$('.hero__item');
    if (!items.length) return;

    const inner = $('.hero__inner');
    const columns = [$('.hero__copy'), $('.hero__visual')];
    const twoColumns = window.matchMedia('(min-width: 960px)');
    const running = new Map();
    let pinned = false;

    // Breite Ansicht: Text und Logo bleiben beim Aufklappen an ihrem Platz,
    // nur der Inhalt darunter wächst. Ohne Festhalten würde die zentrierte
    // Textspalte nach oben rutschen.
    const pin = () => {
      if (pinned || !twoColumns.matches) return;
      const top = inner.getBoundingClientRect().top;
      const offsets = columns.map((el) => el.getBoundingClientRect().top - top);
      columns.forEach((el, index) => {
        el.style.alignSelf = 'start';
        el.style.marginTop = `${offsets[index]}px`;
      });
      pinned = true;
    };
    const unpin = () => {
      if (!pinned) return;
      columns.forEach((el) => {
        el.style.alignSelf = '';
        el.style.marginTop = '';
      });
      pinned = false;
    };
    if (twoColumns.addEventListener) twoColumns.addEventListener('change', unpin);
    else twoColumns.addListener(unpin);
    window.addEventListener('resize', () => {
      if (items.every((item) => !item.open)) unpin();
    });

    const setOpen = (item, open, smooth) => {
      const content = $('.hero__sub', item);
      const fromHeight = item.open ? content.getBoundingClientRect().height : 0;
      const fromOpacity = item.open ? Number(getComputedStyle(content).opacity) : 0;
      const previous = running.get(item);
      if (previous) previous.cancel();

      const finish = () => {
        running.delete(item);
        content.style.overflow = '';
      };

      if (open) {
        item.classList.remove('is-closing');
        item.open = true;
        if (!smooth) return;
        content.style.overflow = 'hidden';
        const animation = content.animate([
          { height: `${fromHeight}px`, opacity: fromOpacity },
          { height: `${content.scrollHeight}px`, opacity: 1 },
        ], { duration: 240, easing: EASE_OUT });
        running.set(item, animation);
        animation.onfinish = finish;
        return;
      }

      if (!item.open) return;
      const close = () => {
        item.open = false;
        item.classList.remove('is-closing');
      };
      if (!smooth) {
        close();
        return;
      }
      item.classList.add('is-closing');
      content.style.overflow = 'hidden';
      const animation = content.animate([
        { height: `${fromHeight}px`, opacity: fromOpacity },
        { height: '0px', opacity: 0 },
      ], { duration: 200, easing: EASE_OUT });
      running.set(item, animation);
      animation.onfinish = () => {
        finish();
        close();
      };
    };

    items.forEach((item) => {
      // Das Skript schliesst die anderen Leistungen selbst, mit Animation.
      item.removeAttribute('name');
      $('summary', item).addEventListener('click', (event) => {
        event.preventDefault();
        pin();
        const smooth = canAnimate && !prefersReduced();
        const opening = !item.open || item.classList.contains('is-closing');
        if (opening) {
          items.forEach((other) => {
            if (other !== item && other.open && !other.classList.contains('is-closing')) setOpen(other, false, smooth);
          });
        }
        setOpen(item, opening, smooth);
      });
    });
  }

  /* -------------------------------------------------------
     2. Materialansicht: Zeitleisten der Szenen
     Endzustände stehen im CSS. Ohne JavaScript oder bei
     Bewegungsreduktion ist direkt der Endzustand sichtbar.
     ------------------------------------------------------- */
  function timeline(build) {
    let animations = [];
    const api = {
      prime() {
        api.cancel();
        if (!canAnimate || prefersReduced()) return;
        animations = build();
        animations.forEach((animation) => {
          animation.pause();
          animation.currentTime = 0;
        });
      },
      play() {
        if (!canAnimate || prefersReduced()) {
          api.cancel();
          return;
        }
        api.prime();
        animations.forEach((animation) => animation.play());
      },
      cancel() {
        animations.forEach((animation) => animation.cancel());
        animations = [];
      },
    };
    return api;
  }

  function createRueckbau(scene) {
    const opening = $('.rb__opening', scene);
    const kerf = $('.rb__kerf', scene);
    const kerfPath = $('.rb__kerf path', scene);
    const segment = $('.rb__segment', scene);
    const segmentEdge = $('.rb__segment-edge', scene);
    const shadow = $('.rb__shadow', scene);

    return timeline(() => [
      // Trennschnitt umfährt das Segment
      animate(kerf, [{ opacity: 1 }, { opacity: 1, offset: 0.6 }, { opacity: 0 }], { duration: 920, easing: 'linear' }),
      animate(kerfPath, [{ strokeDashoffset: 1 }, { strokeDashoffset: 0 }], { duration: 560, easing: EASE_IN_OUT }),
      // Segment löst sich, hebt leicht an und gibt die Öffnung frei
      animate(opening, [{ opacity: 0 }, { opacity: 1 }], { delay: 520, duration: 60, easing: 'linear' }),
      animate(segment, [
        { transform: 'translate(0%, 0%) rotate(0deg) scale(1)', easing: EASE_OUT },
        { transform: 'translate(-2%, -3%) rotate(-0.8deg) scale(1.04)', offset: 0.32, easing: EASE_IN_OUT },
        { transform: 'translate(105%, 85%) rotate(5deg) scale(1.02)' },
      ], { delay: 540, duration: 1100 }),
      animate(segmentEdge, [{ opacity: 0 }, { opacity: 1 }], { delay: 540, duration: 200, easing: 'ease-out' }),
      animate(shadow, [
        { opacity: 0, transform: 'translate(0%, 0%) rotate(0deg)', easing: EASE_OUT },
        { opacity: 0.75, transform: 'translate(2%, 5%) rotate(-0.8deg)', offset: 0.32, easing: EASE_IN_OUT },
        { opacity: 0.85, transform: 'translate(109%, 93%) rotate(5deg)' },
      ], { delay: 540, duration: 1100 }),
    ]);
  }

  function createDiamant(scene) {
    const whole = $('.dia__whole', scene);
    const lineSvg = $('.dia__line', scene);
    const lines = $$('.dia__line line', scene);
    const track = $('.dia__spark-track', scene);
    const spark = $('.dia__spark', scene);
    const halfA = $('.dia__half--a', scene);
    const halfB = $('.dia__half--b', scene);
    const edges = $$('.dia__edge', scene);
    const CUT = 720;

    return timeline(() => {
      // Abstand der Kanten: wenige Pixel senkrecht zur Schnittlinie (27,4°)
      const sep = parseFloat(window.getComputedStyle(scene).getPropertyValue('--sep')) || 3;
      const nx = (0.4602 * sep).toFixed(2);
      const ny = (0.8878 * sep).toFixed(2);
      return [
        animate(whole, [{ opacity: 1 }, { opacity: 0 }], { delay: CUT, duration: 1, easing: 'linear' }),
        animate(lineSvg, [{ opacity: 1 }, { opacity: 1, offset: 0.62 }, { opacity: 0 }], { duration: 1200, easing: 'linear' }),
        ...lines.map((line) => animate(line, [{ strokeDashoffset: 1 }, { strokeDashoffset: 0 }], { duration: CUT, easing: EASE_IN_OUT })),
        animate(track, [{ transform: 'translate(0%, 0%)' }, { transform: 'translate(100%, -69.14%)' }], { duration: CUT, easing: EASE_IN_OUT }),
        animate(spark, [{ opacity: 0 }, { opacity: 1, offset: 0.08 }, { opacity: 1, offset: 0.9 }, { opacity: 0 }], { duration: CUT, easing: EASE_IN_OUT }),
        animate(halfA, [{ transform: 'translate(0px, 0px)' }, { transform: `translate(-${nx}px, -${ny}px)` }], { delay: CUT, duration: 480, easing: EASE_OUT }),
        animate(halfB, [{ transform: 'translate(0px, 0px)' }, { transform: `translate(${nx}px, ${ny}px)` }], { delay: CUT, duration: 480, easing: EASE_OUT }),
        ...edges.map((edge) => animate(edge, [{ opacity: 0 }, { opacity: 1 }], { delay: CUT, duration: 360, easing: 'ease-out' })),
      ];
    });
  }

  /* -------------------------------------------------------
     3. Vorher-Nachher-Regler
     Maus: Klick oder Ziehen. Touch: waagrecht ziehen oder tippen,
     senkrechtes Wischen scrollt weiterhin die Seite.
     Tastatur: Pfeiltasten, Bild auf/ab, Pos1, Ende.
     ------------------------------------------------------- */
  function createCompare(scene) {
    const knob = $('.kos__knob', scene);
    const labelBefore = $('.kos__label--before', scene);
    const labelAfter = $('.kos__label--after', scene);
    let limits = { before: 0, after: 100 };
    const measure = () => {
      const width = scene.clientWidth;
      if (!width) return;
      limits = {
        before: ((labelBefore.offsetLeft + labelBefore.offsetWidth) / width) * 100 + 1,
        after: (labelAfter.offsetLeft / width) * 100 - 1,
      };
    };
    let pos = 50;
    let interacted = false;
    let frame = 0;

    const set = (value) => {
      pos = Math.min(100, Math.max(0, value));
      scene.style.setProperty('--pos', `${pos.toFixed(2)}%`);
      labelBefore.classList.toggle('is-hidden', pos < limits.before);
      labelAfter.classList.toggle('is-hidden', pos > limits.after);
      const rounded = Math.round(pos);
      knob.setAttribute('aria-valuenow', String(rounded));
      knob.setAttribute('aria-valuetext', `${rounded} % vorher, ${100 - rounded} % nachher`);
    };

    const stop = () => {
      if (frame) window.cancelAnimationFrame(frame);
      frame = 0;
    };

    const easeInOut = (k) => (k < 0.5 ? 4 * k * k * k : 1 - ((-2 * k + 2) ** 3) / 2);
    const easeOut = (k) => 1 - (1 - k) ** 3;

    const tween = (keys, ease) => {
      stop();
      const startTime = window.performance.now();
      const total = keys[keys.length - 1][0];
      const step = (now) => {
        const t = Math.min(now - startTime, total);
        let i = 0;
        while (i < keys.length - 2 && t > keys[i + 1][0]) i += 1;
        const [ta, pa] = keys[i];
        const [tb, pb] = keys[i + 1];
        const k = tb === ta ? 1 : (t - ta) / (tb - ta);
        set(pa + (pb - pa) * ease(Math.min(1, Math.max(0, k))));
        frame = t < total ? window.requestAnimationFrame(step) : 0;
      };
      frame = window.requestAnimationFrame(step);
    };

    const moveTo = (value) => {
      if (prefersReduced()) {
        stop();
        set(value);
        return;
      }
      tween([[0, pos], [240, Math.min(100, Math.max(0, value))]], easeOut);
    };

    const toPercent = (clientX) => {
      const rect = scene.getBoundingClientRect();
      return ((clientX - rect.left) / rect.width) * 100;
    };

    let mode = null;
    let pointerId = null;
    let startX = 0;
    let startY = 0;
    let grabOffset = 0;

    const beginDrag = () => {
      mode = 'drag';
      scene.classList.add('is-dragging');
      try {
        scene.setPointerCapture(pointerId);
      } catch (error) {
        /* Zeiger bereits freigegeben */
      }
    };

    scene.addEventListener('pointerdown', (event) => {
      if (event.pointerType === 'mouse' && event.button !== 0) return;
      stop();
      interacted = true;
      pointerId = event.pointerId;
      startX = event.clientX;
      startY = event.clientY;
      const onKnob = knob.contains(event.target);
      grabOffset = onKnob ? pos - toPercent(event.clientX) : 0;
      if (event.pointerType === 'touch' && !onKnob) {
        mode = 'pending';
        return;
      }
      beginDrag();
      if (!onKnob) set(toPercent(event.clientX));
    });

    scene.addEventListener('pointermove', (event) => {
      if (event.pointerId !== pointerId || !mode) return;
      if (mode === 'pending') {
        const dx = Math.abs(event.clientX - startX);
        const dy = Math.abs(event.clientY - startY);
        if (dx < 6 && dy < 6) return;
        if (dx <= dy) {
          mode = null;
          return;
        }
        beginDrag();
      }
      set(toPercent(event.clientX) + grabOffset);
    });

    const end = (event) => {
      if (event.pointerId !== pointerId) return;
      if (mode === 'pending' && event.type === 'pointerup') moveTo(toPercent(event.clientX));
      mode = null;
      pointerId = null;
      scene.classList.remove('is-dragging');
    };
    scene.addEventListener('pointerup', end);
    scene.addEventListener('pointercancel', end);

    knob.addEventListener('keydown', (event) => {
      const steps = { ArrowLeft: -5, ArrowDown: -5, ArrowRight: 5, ArrowUp: 5, PageDown: -20, PageUp: 20 };
      let next = null;
      if (event.key in steps) next = pos + steps[event.key];
      else if (event.key === 'Home') next = 0;
      else if (event.key === 'End') next = 100;
      if (next === null) return;
      event.preventDefault();
      interacted = true;
      stop();
      set(next);
    });

    // Sobald der Regler den Fokus erhält, stoppt der Hinweis und der Regler steht ruhig.
    knob.addEventListener('focus', () => {
      if (frame && !interacted) {
        stop();
        set(50);
      }
    });

    // Kurzer Hinweis, dass sich der Regler bewegen lässt
    const demo = () => {
      if (interacted || prefersReduced() || document.activeElement === knob) return;
      tween([[0, 50], [420, 36], [980, 60], [1380, 50]], easeInOut);
    };

    if ('ResizeObserver' in window) {
      new ResizeObserver(() => {
        measure();
        set(pos);
      }).observe(scene);
    }
    measure();
    set(50);

    return {
      prime() {
        stop();
        if (!interacted) set(50);
      },
      play() {
        stop();
        if (!interacted) {
          set(50);
          demo();
        }
      },
      cancel() {
        stop();
      },
    };
  }

  /* -------------------------------------------------------
     2b. Leistungswahl (Tabs)
     ------------------------------------------------------- */
  function initServices() {
    const section = $('#leistungen');
    if (!section) return null;

    const tablist = $('[role="tablist"]', section);
    const tabs = $$('[role="tab"]', section);
    const material = $('[data-material]', section);
    const caption = $('[data-material-caption]', section);
    const replay = $('[data-replay]', section);
    const sceneEls = {};
    $$('[data-scene-name]', material).forEach((el) => {
      sceneEls[el.dataset.sceneName] = el;
    });

    const scenes = {
      rueckbau: createRueckbau(sceneEls.rueckbau),
      diamant: createDiamant(sceneEls.diamant),
      kosmetik: createCompare(sceneEls.kosmetik),
    };

    const captions = {
      rueckbau: 'Schematische Darstellung: Das Segment wird herausgetrennt und gibt die Öffnung frei.',
      diamant: 'Schematische Darstellung: Ein gerader Schnitt trennt den Beton mit sauberen Kanten.',
      kosmetik: 'Ziehen Sie den Regler: links vorher, rechts nachher.',
    };

    const panelOf = (tab) => document.getElementById(tab.getAttribute('aria-controls'));
    const tabFor = (name) => tabs.find((tab) => tab.dataset.service === name);

    let current = (tabs.find((tab) => tab.getAttribute('aria-selected') === 'true') || tabs[0]).dataset.service;
    let inView = false;
    let pendingPlay = true;

    tabs.forEach((tab) => {
      panelOf(tab).hidden = tab.dataset.service !== current;
    });

    const placeIndicator = () => {
      const tab = tabFor(current);
      if (!tab) return;
      tablist.style.setProperty('--tab-y', `${tab.offsetTop}px`);
      tablist.style.setProperty('--tab-h', `${tab.offsetHeight}px`);
    };
    placeIndicator();
    window.requestAnimationFrame(() => {
      window.requestAnimationFrame(() => tablist.classList.add('is-ready'));
    });
    if ('ResizeObserver' in window) new ResizeObserver(placeIndicator).observe(tablist);

    const showScene = (previous, next) => {
      const from = sceneEls[previous];
      const to = sceneEls[next];
      from.classList.remove('is-active');
      from.classList.add('is-leaving');
      to.classList.remove('is-leaving');
      to.classList.add('is-active');
      material.dataset.scene = next;

      const release = () => {
        from.classList.remove('is-leaving');
        if (current !== previous) scenes[previous].cancel();
      };
      if (canAnimate) {
        to.animate([{ opacity: 0 }, { opacity: 1 }], { duration: 220, easing: 'ease-out' }).finished.then(release, release);
      } else {
        release();
      }

      if (inView) {
        scenes[next].play();
      } else {
        scenes[next].prime();
        pendingPlay = true;
      }
    };

    const select = (name, { focus = false } = {}) => {
      const tab = tabFor(name);
      if (!tab) return;
      tabs.forEach((item) => {
        const on = item === tab;
        item.setAttribute('aria-selected', String(on));
        item.tabIndex = on ? 0 : -1;
        panelOf(item).hidden = !on;
      });
      if (focus) tab.focus();
      if (name !== current) {
        const previous = current;
        current = name;
        showScene(previous, name);
      }
      placeIndicator();
      replay.hidden = name === 'kosmetik';
      if (caption) caption.textContent = captions[name];
    };

    tabs.forEach((tab) => {
      tab.addEventListener('click', () => select(tab.dataset.service));
    });

    tablist.addEventListener('keydown', (event) => {
      const index = tabs.indexOf(document.activeElement);
      if (index < 0) return;
      let next = null;
      switch (event.key) {
        case 'ArrowDown':
        case 'ArrowRight':
          next = (index + 1) % tabs.length;
          break;
        case 'ArrowUp':
        case 'ArrowLeft':
          next = (index - 1 + tabs.length) % tabs.length;
          break;
        case 'Home':
          next = 0;
          break;
        case 'End':
          next = tabs.length - 1;
          break;
        default:
          return;
      }
      event.preventDefault();
      select(tabs[next].dataset.service, { focus: true });
    });

    replay.addEventListener('click', () => scenes[current].play());

    if ('IntersectionObserver' in window) {
      const observer = new IntersectionObserver((entries) => {
        entries.forEach((entry) => {
          inView = entry.isIntersecting && entry.intersectionRatio >= 0.35;
          if (inView && pendingPlay) {
            pendingPlay = false;
            scenes[current].play();
          }
        });
      }, { threshold: [0, 0.35, 0.7] });
      observer.observe(material);
      scenes[current].prime();
    } else {
      inView = true;
      pendingPlay = false;
    }

    // Leistungslinks im Hero: Leistung wählen und zur Auswahl springen
    $$('[data-service-link]').forEach((link) => {
      link.addEventListener('click', (event) => {
        const name = link.dataset.serviceLink;
        if (!tabFor(name)) return;
        event.preventDefault();
        select(name);
        const head = $('.section-head', section);
        const grid = $('.services__grid', section);
        const headerHeight = $('.site-header').offsetHeight;
        const fitsWhole = head.offsetHeight + grid.offsetHeight + headerHeight + 32 <= window.innerHeight;
        (fitsWhole ? section : grid).scrollIntoView({ block: 'start' });
        tabFor(name).focus({ preventScroll: true });
      });
    });

    // Direkter Aufruf mit #panel-…
    const hashMatch = /^#panel-(rueckbau|diamant|kosmetik)$/.exec(window.location.hash);
    if (hashMatch) {
      select(hashMatch[1]);
      window.requestAnimationFrame(() => $('.services__grid', section).scrollIntoView({ block: 'start' }));
    }

    return { select };
  }

  /* -------------------------------------------------------
     Kopieren in die Zwischenablage
     ------------------------------------------------------- */
  async function copyText(value) {
    try {
      if (navigator.clipboard && window.isSecureContext) {
        await navigator.clipboard.writeText(value);
        return true;
      }
    } catch (error) {
      /* Ersatzweg unten */
    }
    const active = document.activeElement;
    const area = document.createElement('textarea');
    area.value = value;
    area.setAttribute('readonly', '');
    area.style.cssText = 'position:fixed;top:0;left:0;width:1px;height:1px;opacity:0;';
    document.body.appendChild(area);
    area.select();
    area.setSelectionRange(0, value.length);
    let ok = false;
    try {
      ok = document.execCommand('copy');
    } catch (error) {
      ok = false;
    }
    area.remove();
    if (active && typeof active.focus === 'function') active.focus({ preventScroll: true });
    return ok;
  }

  function bindCopyButton(button, getValue, onResult) {
    const label = $('[data-copy-label]', button);
    const original = label ? label.textContent : '';
    let timer = 0;
    button.addEventListener('click', async () => {
      const ok = await copyText(getValue());
      if (label) label.textContent = ok ? 'Kopiert' : original;
      window.clearTimeout(timer);
      timer = window.setTimeout(() => {
        if (label) label.textContent = original;
      }, 2000);
      onResult(ok);
    });
  }

  const selectText = (el) => {
    const range = document.createRange();
    range.selectNodeContents(el);
    const selection = window.getSelection();
    selection.removeAllRanges();
    selection.addRange(range);
  };

  /* -------------------------------------------------------
     4. Projektanfrage
     ------------------------------------------------------- */
  function initRequest() {
    const form = $('[data-request-form]');
    if (!form) return null;
    form.noValidate = true;

    const section = $('#anfrage');
    const heading = $('#request-title');
    const fieldset = $('#leistung-field', form);
    const boxes = $$('input[name="leistung"]', form);
    const place = $('#projektort', form);
    const description = $('#beschreibung', form);
    const counter = $('#beschreibung-count', form);
    const notice = $('[data-service-notice]', form);
    const result = $('[data-form-result]', form);
    const mailLink = $('[data-mailto-link]', form);
    let attempted = false;
    let lastDraft = '';

    const fields = {
      leistung: { target: fieldset, error: $('#leistung-error', form) },
      projektort: { target: place, error: $('#projektort-error', form) },
      beschreibung: { target: description, error: $('#beschreibung-error', form) },
    };

    const setError = (key, on) => {
      const { target, error } = fields[key];
      error.hidden = !on;
      if (on) target.setAttribute('aria-invalid', 'true');
      else target.removeAttribute('aria-invalid');
      const ids = (target.getAttribute('aria-describedby') || '').split(/\s+/).filter((id) => id && id !== error.id);
      if (on) ids.push(error.id);
      if (ids.length) target.setAttribute('aria-describedby', ids.join(' '));
      else target.removeAttribute('aria-describedby');
    };

    const values = () => ({
      services: boxes.filter((box) => box.checked).map((box) => box.value),
      place: place.value.trim(),
      text: description.value.trim(),
    });

    const validate = (data) => {
      const invalid = [];
      setError('leistung', data.services.length === 0);
      if (!data.services.length) invalid.push(boxes[0]);
      setError('projektort', !data.place);
      if (!data.place) invalid.push(place);
      setError('beschreibung', !data.text);
      if (!data.text) invalid.push(description);
      return invalid;
    };

    const buildDraft = (data) => {
      const list = data.services.join(', ');
      const subject = `Projektanfrage: ${list} – ${data.place}`;
      const body = [
        'Guten Tag',
        '',
        `Gerne möchte ich ${data.services.length > 1 ? 'folgende Leistungen' : 'folgende Leistung'} anfragen: ${list}`,
        '',
        `Projektort: ${data.place}`,
        '',
        'Beschreibung:',
        data.text.replace(/\r?\n/g, '\r\n'),
        '',
        'Freundliche Grüsse',
        '',
      ].join('\r\n');
      return {
        subject,
        body,
        url: `mailto:${EMAIL}?subject=${encodeURIComponent(subject)}&body=${encodeURIComponent(body)}`,
      };
    };

    const updateCounter = () => {
      counter.textContent = `${description.value.length} / ${description.maxLength}`;
    };
    description.addEventListener('input', updateCounter);
    updateCounter();

    const revalidate = () => {
      if (attempted) validate(values());
    };
    place.addEventListener('input', revalidate);
    description.addEventListener('input', revalidate);
    boxes.forEach((box) => {
      box.addEventListener('change', () => {
        delete box.dataset.auto;
        notice.textContent = '';
        revalidate();
      });
    });

    const goToForm = () => {
      section.scrollIntoView({ block: 'start' });
      heading.focus({ preventScroll: true });
    };

    const highlight = (el) => {
      if (!canAnimate || prefersReduced()) return;
      el.animate([
        { boxShadow: '0 0 0 0 rgba(221, 216, 214, 0.55)' },
        { boxShadow: '0 0 0 10px rgba(221, 216, 214, 0)' },
      ], { duration: 800, delay: 450, easing: EASE_OUT });
    };

    // Leistung aus der Auswahl übernehmen. Automatisch gesetzte Häkchen
    // werden ersetzt, selbst gesetzte bleiben erhalten.
    const preselect = (value) => {
      const box = boxes.find((item) => item.value === value);
      if (!box) return;
      boxes.forEach((item) => {
        if (item !== box && item.dataset.auto === '1') {
          item.checked = false;
          delete item.dataset.auto;
        }
      });
      if (!box.checked) {
        box.checked = true;
        box.dataset.auto = '1';
      }
      revalidate();
      notice.textContent = `${value} ist in Ihrer Anfrage ausgewählt.`;
      goToForm();
      highlight(box.nextElementSibling);
    };

    form.addEventListener('submit', (event) => {
      event.preventDefault();
      attempted = true;
      const data = values();
      const invalid = validate(data);
      if (invalid.length) {
        invalid[0].focus();
        return;
      }
      const draft = buildDraft(data);
      lastDraft = `An: ${EMAIL}\r\nBetreff: ${draft.subject}\r\n\r\n${draft.body}`;
      mailLink.href = draft.url;
      result.hidden = false;
      mailLink.click();
    });

    bindCopyButton($('[data-copy-draft]', form), () => lastDraft, (ok) => {
      announce(ok ? 'Der Anfragetext wurde kopiert.' : 'Kopieren war nicht möglich.');
    });

    $$('[data-request]').forEach((button) => {
      button.addEventListener('click', (event) => {
        event.preventDefault();
        preselect(button.dataset.request);
      });
    });

    $$('[data-request-link]').forEach((link) => {
      link.addEventListener('click', (event) => {
        event.preventDefault();
        goToForm();
      });
    });

    return { preselect };
  }

  function initContact() {
    const status = $('[data-copy-status]');
    const address = $('.contact-card__mail');
    $$('[data-copy]').forEach((button) => {
      bindCopyButton(button, () => button.dataset.copy, (ok) => {
        if (!status) return;
        if (ok) {
          status.textContent = `Die Adresse ${button.dataset.copy} wurde kopiert.`;
        } else {
          status.textContent = 'Kopieren war nicht möglich. Die Adresse ist markiert, Sie können sie manuell kopieren.';
          if (address) selectText(address);
        }
      });
    });
  }

  const year = $('[data-year]');
  if (year) year.textContent = String(new Date().getFullYear());

  initIntro();
  initHeroServices();
  initServices();
  initRequest();
  initContact();
})();
