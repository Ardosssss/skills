/* =========================================================
   T&G ConcretoSwiss – Interaktionen (alle Seiten)
   0. Navigation mit Menü auf dem Handy
   1. Einstiegsanimation des Emblems (WAAPI, Bildmasken)
      Bohrkrone dreht beim Darüberfahren
      Aufklappbare Leistungen im Einstieg (Unterkategorien)
   2. Leistungswahl mit Materialansicht
   3. Vorher-Nachher-Regler (Betonkosmetik)
   4. Projektanfrage (E-Mail-Entwurf oder Versand über die Website)
   5. Einzelne Materialbeispiele (Dienstleistungen, Montage & Renovation)
   6. Seite Referenzen: Filter und Bildansicht
   7. Platzhalter (Entwurfsansicht) und Anfrage-Leiste am Handy
   8. Kernkompetenzen: Karten erscheinen beim Scrollen
   Jeder Teil prüft zuerst, ob seine Elemente auf der Seite
   vorhanden sind, und tut sonst nichts.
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
  const RING_BLUR = 'assets/img/emblem-ring-blur.webp';

  const $ = (selector, context = document) => context.querySelector(selector);
  const $$ = (selector, context = document) => Array.from(context.querySelectorAll(selector));

  const animate = (el, keyframes, options) => el.animate(keyframes, { fill: 'both', ...options });

  // Fehler eines Teils nur melden: Die übrigen Teile der Seite laufen weiter.
  const report = (error) => {
    if (window.console && typeof window.console.error === 'function') window.console.error(error);
  };

  const announce = (message) => {
    const live = $('#live');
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

  // Leistungen in Adressen, zum Beispiel index.html?leistung=diamanttechnik#anfrage
  const SERVICES = {
    demontagen: 'Demontagen',
    entkernungen: 'Entkernungen',
    rueckbau: 'Rückbau',
    diamanttechnik: 'Diamanttechnik',
    betonkosmetik: 'Betonkosmetik',
    montage: 'Montage & Renovation',
  };
  const SERVICE_ALIASES = {
    demontage: 'demontagen',
    entkernung: 'entkernungen',
    'rückbau': 'rueckbau',
    diamant: 'diamanttechnik',
    kosmetik: 'betonkosmetik',
    renovation: 'montage',
    'montage-renovation': 'montage',
  };
  const serviceKey = (value) => {
    const key = String(value || '').trim().toLowerCase();
    const resolved = SERVICE_ALIASES[key] || key;
    return Object.prototype.hasOwnProperty.call(SERVICES, resolved) ? resolved : null;
  };
  const urlParam = (name) => {
    try {
      return new URLSearchParams(window.location.search).get(name);
    } catch (error) {
      return null;
    }
  };

  /* -------------------------------------------------------
     0. Navigation
     Handy (unter 720 px, bei grösserer Grundschrift auch breiter): Drei
     Striche öffnen das Menü unter der Kopfzeile, offen werden sie zum X.
     Das Menü ist ein details-Element und öffnet auch ohne Skript. Hier
     kommen dazu: Ausblenden beim Schliessen, abgedunkelte Seite,
     Schliessen per Escape, Tippen daneben, Wahl eines Links oder
     Wegtabben.
     ------------------------------------------------------- */
  function initNav() {
    const header = $('.site-header');
    const menu = header && $('[data-nav]', header);
    const toggle = menu && $('summary', menu);
    const panel = menu && $('.site-menu', menu);
    if (!toggle || !panel) return;

    // Dieselbe Grenze wie in styles.css (Kopfzeile), in em: 720 px bei 16 px
    // Grundschrift, bei grösserer Schrift entsprechend mehr, nie weniger
    const narrow = window.matchMedia('not all and (min-width: 720px), not all and (min-width: 45em)');
    let scrim = null;
    let hideTimer = 0;
    let exit = null;

    const showScrim = (on) => {
      window.clearTimeout(hideTimer);
      if (on) {
        if (!scrim) {
          scrim = document.createElement('div');
          scrim.className = 'nav-scrim';
          scrim.hidden = true;
          scrim.addEventListener('click', () => close());
          header.after(scrim);
        }
        scrim.hidden = false;
        void scrim.offsetWidth;
        scrim.classList.add('is-visible');
      } else if (scrim) {
        scrim.classList.remove('is-visible');
        hideTimer = window.setTimeout(() => {
          if (!menu.open || exit) scrim.hidden = true;
        }, 220);
      }
    };

    const sync = (on) => {
      header.classList.toggle('is-menu-open', on);
      showScrim(on);
    };

    const stopExit = () => {
      menu.classList.remove('is-closing');
      if (!exit) return;
      const running = exit;
      exit = null;
      running.cancel();
    };

    const open = () => {
      stopExit();
      menu.open = true;
      sync(true);
    };

    // Ohne Bewegung sofort zu, sonst kurz nach oben ausblenden. Der Fokus geht
    // ohne Scrollen zurück: Der Knopf steht in der klebenden Kopfzeile, und mit
    // scroll-padding-top würde der Browser die Seite sonst nach oben schieben.
    const close = ({ restoreFocus = false, instant = false } = {}) => {
      if (!menu.open || exit) return;
      sync(false);
      if (restoreFocus) toggle.focus({ preventScroll: true });
      if (instant || !canAnimate || prefersReduced()) {
        menu.open = false;
        return;
      }
      menu.classList.add('is-closing');
      const run = animate(panel, [
        { opacity: 1, transform: 'translateY(0)' },
        { opacity: 0, transform: 'translateY(-6px)' },
      ], { duration: 160, easing: EASE_OUT });
      exit = run;
      const done = () => {
        if (exit !== run) return;
        exit = null;
        menu.open = false;
        menu.classList.remove('is-closing');
        run.cancel();
      };
      run.finished.then(done, done);
    };

    toggle.addEventListener('click', (event) => {
      event.preventDefault();
      if (menu.open && !exit) close();
      else open();
    });
    // Öffnet der Browser das Menü selbst, etwa bei der Suche im Text
    menu.addEventListener('toggle', () => {
      if (!exit) sync(menu.open);
    });
    panel.addEventListener('click', (event) => {
      if (event.target.closest('a')) close();
    });
    document.addEventListener('keydown', (event) => {
      if (event.key === 'Escape' && menu.open && !exit) close({ restoreFocus: true });
    });
    header.addEventListener('focusout', (event) => {
      if (menu.open && event.relatedTarget && !header.contains(event.relatedTarget)) close();
    });
    const onWidth = () => {
      if (!narrow.matches && menu.open) {
        stopExit();
        close({ instant: true });
      }
    };
    if (narrow.addEventListener) narrow.addEventListener('change', onWidth);
    else narrow.addListener(onWidth);
    // Ändert sich die Grundschrift bei offener Seite, melden manche Browser den
    // Wechsel über die Grenze in em nicht (gesehen in Chromium). Die Menütaste
    // verschwindet trotzdem aus der Kopfzeile, und das meldet ResizeObserver.
    if ('ResizeObserver' in window) new ResizeObserver(onWidth).observe(toggle);
    // Zurück-Taste: Seite aus dem Verlauf immer mit geschlossenem Menü zeigen
    window.addEventListener('pageshow', () => {
      stopExit();
      close({ instant: true });
    });
  }

  /* -------------------------------------------------------
     1. Einstiegsanimation
     Handy: Ring dreht und bremst ab, G gleitet ein, Schnitt läuft
     von links unten nach rechts oben, T rastet ein (zweifaches
     Zittern, max. 2 px, 140 ms), danach Schriftzug und SWISS.
     Gesamtdauer rund 1,8 s.
     Laptop und Tablet: Das Logo erscheint allein in der Mitte. Die
     Bohrkrone dreht zuerst 2,5 s schnell und ohne Schrift, danach
     folgt derselbe Aufbau wie auf dem Handy. Dann prägt sich das
     Logo in die Seite ein, gleitet nach rechts an seinen Platz und
     Überschrift, Leistungen und Button erscheinen. Jede Eingabe
     (Klick, Tippen, Taste, Scrollen) zeigt sofort den Endzustand.
     ------------------------------------------------------- */
  const WIDE_QUERY = '(min-width: 960px), (min-width: 720px) and (min-height: 500px)';
  const STAGE_QUERY = '(min-width: 720px) and (min-height: 500px)';
  // Millisekunden seit dem Aufruf der Seite (performance.now()), nach denen der
  // Einstieg nicht mehr wartet. Das Sicherheitsnetz in styles.css (Animation
  // intro-failsafe) blendet nach derselben Zeit ein, zählt aber ab dem Laden des
  // Stylesheets und beginnt darum nie früher. Es gilt, solange dieses Skript
  // nicht läuft, auf Laptop und Tablet auch, solange es auf die Bilder wartet.
  const INTRO_FAILSAFE_MS = 2500;

  function initIntro() {
    const emblem = $('[data-emblem]');
    if (!emblem || !root.hasAttribute('data-intro')) return;

    const img = $('.emblem__img', emblem);
    const stage = $('.emblem__stage', emblem);
    const cutline = $('.hero__cutline', emblem);
    const part = (name) => $(`.emblem__${name}`, stage);
    const running = [];
    const cleanups = [];
    let staged = root.hasAttribute('data-intro-stage');
    let finished = false;

    const finish = () => {
      if (finished) return;
      finished = true;
      root.setAttribute('data-intro', 'done');
      root.removeAttribute('data-intro-stage');
      running.forEach((animation) => animation.cancel());
      running.length = 0;
      cleanups.forEach((cleanup) => cleanup());
    };

    const run = (el, keyframes, options) => {
      const animation = animate(el, keyframes, options);
      running.push(animation);
      return animation;
    };

    // Startet dieses Skript erst so spät (sehr langsame Verbindung), blendet das
    // Sicherheitsnetz den Einstieg vielleicht schon ein. Dann bleibt er ohne
    // Animation stehen, statt nochmals zu verschwinden.
    if (window.performance.now() >= INTRO_FAILSAFE_MS) {
      finish();
      return;
    }

    // Falls die Bilder zu lange laden, erscheint direkt das fertige Logo: auf
    // Laptop und Tablet 1,8 s nach dem Start dieses Skripts, am Handy spätestens
    // INTRO_FAILSAFE_MS nach dem Aufruf der Seite. Dort gilt das Sicherheitsnetz
    // nur, bis dieses Skript startet; ohne diese Grenze fehlten Logo und
    // Schnittlinie bei spätem Start bis zu 5 s lang.
    const loadTimeout = window.setTimeout(finish, staged ? 1800 : INTRO_FAILSAFE_MS - window.performance.now());

    // Die Masken für G, T und Schrift stehen als Daten im CSS und brauchen kein Vorladen.
    const sources = ['assets/img/emblem-core.webp'];
    if (staged) sources.push(RING_BLUR);

    Promise.all([imageReady(img), ...sources.map(preload)]).then(() => {
      window.clearTimeout(loadTimeout);
      if (finished) return;
      // Auf Laptop und Tablet blendet das Sicherheitsnetz den wartenden Einstieg
      // frühestens INTRO_FAILSAFE_MS nach dem Aufruf ein. Kommen die Bilder erst
      // danach, bleibt er ohne Animation stehen, statt nochmals zu verschwinden.
      if (staged && window.performance.now() >= INTRO_FAILSAFE_MS) {
        finish();
        return;
      }
      stage.style.setProperty('--emblem', `url("${img.currentSrc || img.src}")`);
      // Die Bühne in der Mitte nur ganz oben auf der Seite und im zweispaltigen Layout
      if (staged && (window.scrollY > 40 || !window.matchMedia(STAGE_QUERY).matches)) {
        staged = false;
        root.removeAttribute('data-intro-stage');
      }
      if (!staged) {
        whenVisible(emblem, 0.25, start);
        return;
      }
      if (document.visibilityState !== 'hidden') {
        startStage();
        return;
      }
      // Im Hintergrund geöffnet: warten, bis die Seite zu sehen ist
      root.setAttribute('data-intro', 'wait');
      const onShow = () => {
        if (document.visibilityState === 'hidden') return;
        document.removeEventListener('visibilitychange', onShow);
        startStage();
      };
      document.addEventListener('visibilitychange', onShow);
    }, finish);

    function markPlayed() {
      try {
        window.sessionStorage.setItem('cs-intro-played', '1');
      } catch (error) {
        /* Speicher nicht verfügbar: Animation läuft trotzdem einmal */
      }
    }

    // Aufbau der Schrift, auf Handy, Laptop und Tablet gleich. shift verschiebt alles zeitlich.
    function playLetters(shift) {
      // Mitte zeigt zuerst dunklen Beton und hellt dann auf
      run(part('shade'), [{ opacity: 1 }, { opacity: 0 }], { delay: 520 + shift, duration: 860, easing: 'linear' });

      // 2. G erscheint und gleitet von links wenige Pixel an seinen Platz
      run(part('el--g'), [
        { opacity: 0, transform: 'translateX(-5.4%)' },
        { opacity: 1, offset: 0.55 },
        { opacity: 1, transform: 'translateX(0)' },
      ], { delay: 540 + shift, duration: 340, easing: EASE_OUT });

      // 3. Diagonaler Schnitt von links unten nach rechts oben
      run(part('el--slash'), [
        { clipPath: 'polygon(64.80% 345.26%, -69.02% -143.45%, -194.38% -20.45%, -60.56% 468.26%)' },
        { clipPath: 'polygon(169.18% 242.84%, 35.37% -245.87%, -194.38% -20.45%, -60.56% 468.26%)' },
      ], { delay: 840 + shift, duration: 300, easing: EASE_IN_OUT });
      run(part('glint'), [
        { opacity: 0, transform: 'translate(0%, 0%)' },
        { opacity: 1, offset: 0.12 },
        { opacity: 1, offset: 0.84 },
        { opacity: 0, transform: 'translate(759.12%, -393.48%)' },
      ], { delay: 840 + shift, duration: 300, easing: EASE_IN_OUT });
      if (cutline) {
        run(cutline, [
          { opacity: 0, transform: 'translate(-50%, -50%) rotate(-27.4deg) scaleX(0.2)' },
          { opacity: 1, transform: 'translate(-50%, -50%) rotate(-27.4deg) scaleX(1)' },
        ], { delay: 1100 + shift, duration: 650, easing: EASE_OUT });
      }

      // 4. T kommt von rechts und rastet ein, das Emblem zittert zweimal leicht
      run(part('el--t'), [
        { opacity: 0, transform: 'translateX(16%)' },
        { opacity: 1, offset: 0.4 },
        { opacity: 1, transform: 'translateX(0)' },
      ], { delay: 1080 + shift, duration: 200, easing: 'cubic-bezier(0.5, 0, 0.9, 0.55)' });
      run(stage, [
        { transform: 'translate3d(0, 0, 0)' },
        { transform: 'translate3d(-2px, 0, 0)' },
        { transform: 'translate3d(2px, 0, 0)' },
        { transform: 'translate3d(-1px, 0, 0)' },
        { transform: 'translate3d(1px, 0, 0)' },
        { transform: 'translate3d(0, 0, 0)' },
      ], { delay: 1280 + shift, duration: 140, easing: 'linear', fill: 'none' });

      // 5. CONCRETO und SWISS erscheinen
      run(part('el--word'), [
        { opacity: 0, transform: 'translateY(12%)' },
        { opacity: 1, transform: 'translateY(0)' },
      ], { delay: 1360 + shift, duration: 300, easing: EASE_OUT });
      run(part('el--swiss'), [{ opacity: 0 }, { opacity: 1 }], { delay: 1430 + shift, duration: 270, easing: 'ease-out' });

      // Übergabe an das unveränderte Originalbild: scharf und ruhig
      return run(img, [{ opacity: 0 }, { opacity: 1 }], { delay: 1700 + shift, duration: 100, easing: 'linear' });
    }

    // Handy: bisheriger Ablauf
    function start() {
      if (finished) return;
      markPlayed();
      root.setAttribute('data-intro', 'run');

      // 1. Metallring dreht im Uhrzeigersinn und bremst weich ab
      run(stage, [{ opacity: 0 }, { opacity: 1 }], { duration: 180, easing: 'linear' });
      run(part('ring'), [{ transform: 'rotate(-170deg)' }, { transform: 'rotate(0deg)' }], { duration: 780, easing: EASE_DRAWER });

      const handover = playLetters(0);
      handover.finished.then(finish, () => {});
      window.setTimeout(finish, 2600);
    }

    // Laptop und Tablet: Bühne in der Mitte, Einprägen, Gleiten an den Platz
    function startStage() {
      if (finished) return;
      markPlayed();

      const visual = emblem.parentElement;
      const body = $('.emblem__body', emblem);
      const header = $('.site-header');
      const [eyebrow, title, list, button] = Array.from($('.hero__copy').children);

      // Waagrecht in der Mitte des Bildschirms, senkrecht schon auf der Höhe seines Platzes im
      // fertigen Layout: Das Logo gleitet am Schluss nur nach rechts, nie nach oben oder unten.
      // Die Grösse richtet sich nach dem sichtbaren Teil des Einstiegs unter der Kopfzeile.
      const box = emblem.getBoundingClientRect();
      const hero = emblem.closest('.hero').getBoundingClientRect();
      const viewW = root.clientWidth;
      const top = Math.max(header ? header.getBoundingClientRect().bottom : 0, hero.top, 0);
      const bottom = Math.min(window.innerHeight, hero.bottom);
      const dx = viewW / 2 - (box.left + box.width / 2);
      const grow = Math.min(1.3, Math.max(1, (Math.min(viewW, bottom - top) * 0.58) / box.width));

      // Zeitplan in ms
      const SPIN = 2500;        // schnelle Drehung ohne Schrift, zum Schluss weich abgebremst
      const FAST = 1200;        // davon mit voller Drehzahl
      const SPEED = 1.8;        // Grad pro ms: 5 Umdrehungen pro Sekunde
      const BRAKE = 'cubic-bezier(0.33, 1, 0.68, 1)';
      const brakeAngle = SPEED * (SPIN - FAST) * 0.33;   // Anfangssteigung 1/0.33: Drehzahl ohne Sprung
      const SHIFT = SPIN - 780; // Schrift genau wie auf dem Handy, nur später
      const STAMP = 1700 + SHIFT + 140;
      const IMPACT = STAMP + 290;
      const MOVE = STAMP + 720;
      const MOVE_TIME = 950;
      const REVEAL = MOVE + 520;  // erst, wenn das Logo die Überschrift freigibt
      const END = REVEAL + 640 + 520;

      root.setAttribute('data-intro', 'run');

      // Das Logo steht zuerst in der Mitte und gleitet am Schluss weich an seinen Platz
      run(visual, [
        { translate: `${dx}px 0px`, scale: String(grow) },
        { translate: '0px 0px', scale: '1' },
      ], { delay: MOVE, duration: MOVE_TIME, easing: 'cubic-bezier(0.65, 0, 0.35, 1)' });

      // Erscheinen in der Mitte, zunächst schwebend
      run(stage, [{ opacity: 0, scale: '0.94' }, { opacity: 1, scale: '1' }], { duration: 520, easing: EASE_OUT });
      const liftEnd = IMPACT + 160;
      run($('.emblem__lift', body), [
        { opacity: 0 },
        { opacity: 1, offset: 520 / liftEnd },
        { opacity: 1, offset: (IMPACT - 80) / liftEnd },
        { opacity: 0 },
      ], { duration: liftEnd, easing: 'linear' });

      // 1. Bohrkrone dreht schnell, ohne Schrift. Bei voller Drehzahl verschwimmen die Zähne,
      //    beim Abbremsen werden sie wieder scharf.
      const spin = [
        { transform: `rotate(${-(SPEED * FAST + brakeAngle)}deg)`, easing: 'linear' },
        { transform: `rotate(${-brakeAngle}deg)`, offset: FAST / SPIN, easing: BRAKE },
        { transform: 'rotate(0deg)' },
      ];
      run(part('ring-blur'), spin, { duration: SPIN, easing: 'linear' });
      run(part('ring'), spin, { duration: SPIN, easing: 'linear' });
      run(part('ring'), [{ opacity: 0 }, { opacity: 1 }], { delay: FAST + 0.42 * (SPIN - FAST), duration: 260, easing: 'linear' });
      run(part('ring-blur'), [{ opacity: 1 }, { opacity: 0 }], { delay: FAST + 0.55 * (SPIN - FAST), duration: 320, easing: 'linear' });

      // 2. bis 5. wie auf dem Handy
      playLetters(SHIFT);

      // Einprägen: kurz anheben, fest in die Seite drücken, leicht zurückfedern.
      // Dabei entsteht die runde Vertiefung, das Logo bleibt erhaben darin.
      run(body, [
        { scale: '1', easing: EASE_OUT },
        { scale: '1.04', offset: 0.3, easing: 'cubic-bezier(0.55, 0, 1, 0.45)' },
        { scale: '0.97', offset: 0.52, easing: EASE_OUT },
        { scale: '1.006', offset: 0.76, easing: 'ease-in-out' },
        { scale: '1' },
      ], { delay: STAMP, duration: 560 });
      run($('.emblem__bed', emblem), [
        { opacity: 0, scale: '0.95' },
        { opacity: 1, offset: 0.4 },
        { opacity: 1, scale: '1' },
      ], { delay: IMPACT - 20, duration: 320, easing: EASE_OUT });
      run($('.emblem__shadow', emblem), [{ opacity: 0 }, { opacity: 1 }], { delay: IMPACT - 20, duration: 260, easing: EASE_OUT });

      // Überschrift und Leistungen gehen auf, während das Logo nach rechts gleitet
      [eyebrow, title].forEach((el, index) => {
        run(el, [
          { opacity: 0, transform: 'translateX(-18px)' },
          { opacity: 1, transform: 'translateX(0)' },
        ], { delay: REVEAL + index * 90, duration: 560, easing: EASE_OUT });
      });
      // Die Leistungen öffnen sich mit einem Schnitt im Winkel des Emblems (27,4°)
      const w = list.offsetWidth;
      const h = list.offsetHeight;
      const k = h * 1.93;
      const slant = (p) => `polygon(${-k - 200}px -20px, ${p + k + 38.6}px -20px, ${p - 38.6}px ${h + 20}px, ${-k - 200}px ${h + 20}px)`;
      run(list, [
        { opacity: 1, clipPath: slant(-k - 60) },
        { opacity: 1, clipPath: slant(w + 60) },
      ], { delay: REVEAL + 200, duration: 820, easing: 'cubic-bezier(0.45, 0.05, 0.25, 1)', fill: 'forwards' });
      const last = run(button, [
        { opacity: 0, transform: 'translateY(12px)' },
        { opacity: 1, transform: 'translateY(0)' },
      ], { delay: REVEAL + 640, duration: 520, easing: EASE_OUT });
      last.finished.then(finish, () => {});
      window.setTimeout(finish, END + 1500);

      // Jede Eingabe zeigt sofort den Endzustand, die Seite bleibt bedienbar
      const startW = window.innerWidth;
      const startY = window.scrollY;
      const skip = () => finish();
      const onResize = () => {
        if (Math.abs(window.innerWidth - startW) > 1) finish();
      };
      const onScroll = () => {
        if (Math.abs(window.scrollY - startY) > 4) finish();
      };
      const inputs = ['pointerdown', 'wheel', 'touchstart', 'keydown'];
      inputs.forEach((type) => window.addEventListener(type, skip, { capture: true, passive: true }));
      window.addEventListener('resize', onResize);
      window.addEventListener('scroll', onScroll, { passive: true });
      cleanups.push(() => {
        inputs.forEach((type) => window.removeEventListener(type, skip, { capture: true }));
        window.removeEventListener('resize', onResize);
        window.removeEventListener('scroll', onScroll);
      });
    }
  }

  /* -------------------------------------------------------
     Bohrkrone dreht beim Darüberfahren und beim Antippen
     Liegt die Maus auf dem Logo, läuft die Bohrkrone so schnell
     wie im Einstieg (5 Umdrehungen pro Sekunde). Die Schrift
     bleibt dabei stehen. Beim Verlassen bremst sie weich ab und
     hält genau in der Ausgangslage, damit Licht und Zähne wieder
     zum Bild passen. Auf Handy und Tablet startet ein Antippen
     denselben Ablauf: ganz hochdrehen, dann auslaufen. Nicht
     während des Einstiegs und nicht bei reduzierter Bewegung.
     ------------------------------------------------------- */
  function initEmblemSpin() {
    const emblem = $('[data-emblem]');
    const spin = emblem && $('.emblem__spin', emblem);
    const img = emblem && $('.emblem__img', emblem);
    if (!spin || !img) return;

    const ring = $('.emblem__ring', spin);
    const blur = $('.emblem__ring-blur', spin);
    const hoverQuery = window.matchMedia('(hover: hover) and (pointer: fine)');

    const SPEED = 1.8;          // Grad pro ms, wie im Einstieg
    const RAMP = 600;           // ms bis zur vollen Drehzahl
    const BRAKE_MIN = 1100;     // ms Auslauf, mindestens
    const smooth = (x) => x * x * (3 - 2 * x);
    const clamp = (value) => Math.min(1, Math.max(0, value));

    let ready = null;
    let hovering = false;
    let state = 'idle';         // idle, up (beschleunigt oder läuft), brake
    let angle = 0;              // Grad, 0 bis 360
    let speed = 0;              // Grad pro ms
    let ramp = 0;               // Fortschritt der Beschleunigung, 0 bis 1
    let brake = null;
    let frame = 0;
    let last = 0;

    const introBusy = () => {
      const intro = root.getAttribute('data-intro');
      return intro !== null && intro !== 'done';
    };

    const prepare = () => {
      if (!ready) {
        ready = Promise.all([imageReady(img), preload(RING_BLUR)]).then(() => true, () => false);
      }
      return ready;
    };

    // Unschärfe wie im Einstieg: Ab rund einem Drittel der Drehzahl verschwimmen die Zähne.
    const render = () => {
      const r = speed / SPEED;
      spin.style.transform = `rotate(${angle.toFixed(2)}deg)`;
      ring.style.opacity = String(clamp((0.336 - r) / 0.192));
      blur.style.opacity = String(clamp((r - 0.042) / 0.16));
    };

    const stop = () => {
      window.cancelAnimationFrame(frame);
      frame = 0;
      state = 'idle';
      angle = 0;
      speed = 0;
      ramp = 0;
      brake = null;
      spin.classList.remove('is-spinning');
      spin.style.transform = '';
    };

    // Auslauf mit Ease-out (kubisch): Anfangsdrehzahl ohne Sprung, Halt auf einer vollen Umdrehung
    const startBrake = (now) => {
      const distance = Math.ceil((angle + (SPEED * BRAKE_MIN) / 3) / 360) * 360 - angle;
      brake = { start: now, from: angle, distance, duration: (3 * distance) / SPEED };
      state = 'brake';
    };

    const tick = (now) => {
      const dt = Math.min(now - last, 40);
      last = now;
      if (state === 'up') {
        ramp = Math.min(1, ramp + dt / RAMP);
        speed = SPEED * smooth(ramp);
        angle = (angle + speed * dt) % 360;
        // Auch bei kurzem Darüberfahren läuft die Krone erst ganz hoch und dann aus
        if (!hovering && ramp >= 1) startBrake(now);
      } else if (state === 'brake') {
        const u = Math.min(1, (now - brake.start) / brake.duration);
        const k = 1 - u;
        angle = brake.from + brake.distance * (1 - k * k * k);
        speed = ((3 * brake.distance) / brake.duration) * k * k;
        if (u >= 1) {
          stop();
          return;
        }
      }
      render();
      frame = window.requestAnimationFrame(tick);
    };

    const spinUp = () => {
      if (state === 'brake') {
        // Läuft noch aus: von der aktuellen Drehzahl aus wieder hochfahren
        const target = speed / SPEED;
        let lo = 0;
        let hi = 1;
        for (let i = 0; i < 20; i += 1) {
          const mid = (lo + hi) / 2;
          if (smooth(mid) < target) lo = mid;
          else hi = mid;
        }
        ramp = lo;
        angle %= 360;
        brake = null;
        state = 'up';
        return;
      }
      if (state !== 'idle') return;
      spin.style.setProperty('--emblem', `url("${img.currentSrc || img.src}")`);
      state = 'up';
      ramp = 0;
      speed = 0;
      angle = 0;
      render();
      spin.classList.add('is-spinning');
      last = performance.now();
      frame = window.requestAnimationFrame(tick);
    };

    const onEnter = (event) => {
      if (event.pointerType === 'touch' || !hoverQuery.matches || prefersReduced() || introBusy()) return;
      hovering = true;
      prepare().then((ok) => {
        if (ok && hovering && !introBusy()) spinUp();
      });
    };

    img.addEventListener('pointerenter', onEnter);
    // Endet der Einstieg, während die Maus schon auf dem Logo liegt
    img.addEventListener('pointermove', (event) => {
      if (!hovering || state === 'idle') onEnter(event);
    });
    img.addEventListener('pointerleave', () => {
      hovering = false;
    });

    // Antippen: «click» folgt nur auf ein kurzes Tippen, nie auf Wischen oder Scrollen.
    // Ohne Maus auf dem Logo bleibt «hovering» falsch, die Krone läuft also von selbst aus.
    // Ein weiteres Tippen während des Auslaufs dreht sie wieder hoch.
    let lastPointer = '';
    let introAtDown = false;
    // Auf dem Fenster und vor dem Überspringen des Einstiegs (dessen Zuhörer kommt später dazu):
    // Ein Tippen, das den Einstieg beendet, dreht die Krone nicht zusätzlich.
    window.addEventListener('pointerdown', (event) => {
      lastPointer = event.pointerType;
      introAtDown = introBusy();
    }, { capture: true, passive: true });
    img.addEventListener('pointerdown', () => {
      if (lastPointer !== 'mouse' && !introAtDown && !prefersReduced()) prepare();
    });
    img.addEventListener('click', () => {
      const tapped = lastPointer === 'touch' || lastPointer === 'pen';
      // Mit Maus übernimmt das Darüberfahren; nur wo es das nicht gibt, dreht auch ein Mausklick.
      if ((!tapped && hoverQuery.matches) || introAtDown || introBusy() || prefersReduced()) return;
      const start = performance.now();
      prepare().then((ok) => {
        // Lädt das Bild zu lange, bleibt das Logo stehen, statt verspätet loszudrehen
        if (ok && !introBusy() && performance.now() - start < 1000) spinUp();
      });
    });

    document.addEventListener('visibilitychange', () => {
      if (document.visibilityState === 'hidden') {
        hovering = false;
        stop();
      }
    });
    if (hoverQuery.matches) {
      // Bilder für die Drehung vorbereiten, sobald die Seite geladen ist
      window.addEventListener('load', prepare, { once: true });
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
    const twoColumns = window.matchMedia(WIDE_QUERY);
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

  // Diamanttechnik als Kernbohrung: Die Bohrkrone setzt auf, dreht sich in
  // den Beton und hebt wieder ab; zurück bleibt der Ringschnitt. Dann hebt
  // sich der Bohrkern heraus und steht neben dem sauberen Bohrloch.
  function createDiamant(scene) {
    const crown = $('.kb__crown', scene);
    const spin = $('.kb__crown-spin', scene);
    const wet = $('.kb__wet', scene);
    const kerf = $('.kb__kerf', scene);
    const hole = $('.kb__hole', scene);
    const core = $('.kb__core', scene);
    const coreWall = $('.kb__core-wall', scene);
    const coreWet = $('.kb__core-wet', scene);
    const coreEdge = $('.kb__core-edge', scene);
    const shadow = $('.kb__shadow', scene);
    const LIFT = 1180; // Krone hebt ab
    const PULL = 1480; // Kern kommt heraus

    return timeline(() => [
      animate(crown, [
        { opacity: 0, transform: 'scale(1.12)', easing: EASE_OUT },
        { opacity: 1, transform: 'scale(1)', offset: 0.2 },
        { opacity: 1, transform: 'scale(0.985)', offset: LIFT / PULL, easing: 'ease-in' },
        { opacity: 0, transform: 'scale(1.14)' },
      ], { duration: PULL }),
      // Bis zum Abheben gleichmässig gut 400° pro Sekunde, danach langsamer:
      // Bei 12 Segmenten sähe eine schnellere Drehung in einer Aufnahme mit
      // 30 Bildern pro Sekunde wie ein Stillstand oder Rücklauf aus.
      animate(spin, [
        { transform: 'rotate(0deg)' },
        { transform: 'rotate(500deg)', offset: LIFT / PULL },
        { transform: 'rotate(570deg)' },
      ], { duration: PULL, easing: 'linear' }),
      animate(wet, [
        { opacity: 0, transform: 'scale(0.62)' },
        { opacity: 0.8, transform: 'scale(1)' },
      ], { delay: 220, duration: 1300, easing: EASE_OUT }),
      animate(coreWet, [{ opacity: 0 }, { opacity: 1 }], { delay: 300, duration: 900, easing: 'ease-out' }),
      // Der Ringschnitt bleibt sichtbar, bis das Bohrloch ihn überdeckt
      animate(kerf, [
        { opacity: 0 },
        { opacity: 1, offset: 0.1 },
        { opacity: 1, offset: 0.9 },
        { opacity: 0 },
      ], { delay: LIFT, duration: PULL + 120 - LIFT, easing: 'linear' }),
      animate(coreEdge, [{ opacity: 0 }, { opacity: 1 }], { delay: LIFT, duration: 240, easing: 'ease-out' }),
      animate(hole, [{ opacity: 0 }, { opacity: 1 }], { delay: PULL, duration: 60, easing: 'linear' }),
      animate(core, [
        { transform: 'translate(0%, 0%) scale(1)', easing: EASE_OUT },
        { transform: 'translate(5%, 5.5%) scale(1.08)', offset: 0.3, easing: EASE_IN_OUT },
        { transform: 'translate(130.9091%, -38.1818%) scale(1.04)' },
      ], { delay: PULL, duration: 1000 }),
      animate(coreWall, [{ opacity: 0 }, { opacity: 1 }], { delay: PULL, duration: 300, easing: 'ease-out' }),
      animate(shadow, [
        { opacity: 0, transform: 'translate(0%, 0%) scale(1)', easing: EASE_OUT },
        { opacity: 0.6, transform: 'translate(12%, 14%) scale(1.06)', offset: 0.3, easing: EASE_IN_OUT },
        { opacity: 0.85, transform: 'translate(136.4%, -31.2%) scale(1.04)' },
      ], { delay: PULL, duration: 1000 }),
    ]);
  }

  // Montage & Renovation: Löcher werden gespachtelt, der Roller streicht die
  // Wand, dann sitzt das Regal ein und das Bild pendelt sich gerade ein.
  function createMontage(scene) {
    const patches = $$('.mo__patch', scene);
    const paint = $('.mo__paint', scene);
    const track = $('.mo__roller-track', scene);
    const roller = $('.mo__roller', scene);
    const shelf = $('.mo__shelf', scene);
    const frame = $('.mo__frame', scene);
    const ROLL_AT = 420;
    const ROLL = 1050;
    const WAVE = 'ease-in-out';

    return timeline(() => [
      ...patches.map((patch, index) => animate(patch, [
        { opacity: 0, scale: '0.3' },
        { opacity: 1, scale: '1' },
      ], { delay: index * 90, duration: 360, easing: EASE_OUT })),
      animate(paint, [{ clipPath: 'inset(0 92% 0 0)' }, { clipPath: 'inset(0 42% 0 0)' }], { delay: ROLL_AT, duration: ROLL, easing: EASE_IN_OUT }),
      animate(track, [{ transform: 'translateX(-50%)' }, { transform: 'translateX(0%)' }], { delay: ROLL_AT, duration: ROLL, easing: EASE_IN_OUT }),
      animate(roller, [
        { transform: 'translateY(16%)', easing: WAVE },
        { transform: 'translateY(-12%)', easing: WAVE },
        { transform: 'translateY(10%)', easing: WAVE },
        { transform: 'translateY(-6%)', easing: WAVE },
        { transform: 'translateY(0%)' },
      ], { delay: ROLL_AT, duration: ROLL }),
      animate(shelf, [
        { opacity: 0, transform: 'translateY(-4%)' },
        { opacity: 1, transform: 'translateY(0.35%)', offset: 0.7 },
        { opacity: 1, transform: 'translateY(0%)' },
      ], { delay: ROLL_AT + ROLL - 60, duration: 480, easing: EASE_OUT }),
      animate(frame, [
        { opacity: 0, transform: 'rotate(-7deg)' },
        { opacity: 1, transform: 'rotate(1.2deg)', offset: 0.6 },
        { opacity: 1, transform: 'rotate(0deg)' },
      ], { delay: ROLL_AT + ROLL + 200, duration: 640, easing: EASE_OUT }),
    ]);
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
    const badge = $('[data-material-badge]', section);
    const replay = $('[data-replay]', section);
    const sceneEls = {};
    $$('[data-scene-name]', material).forEach((el) => {
      sceneEls[el.dataset.sceneName] = el;
    });

    const captions = {
      rueckbau: 'Schematische Darstellung: Das Segment wird herausgetrennt und gibt die Öffnung frei.',
      diamant: 'Schematische Darstellung: Die Bohrkrone bohrt einen runden Kern heraus und hinterlässt ein sauberes Bohrloch.',
      kosmetik: 'Ziehen Sie den Regler: links vorher, rechts nachher.',
    };
    // Kennzeichnung der Materialansicht: Bei der Diamanttechnik nennt sie, was die Szene zeigt,
    // denn die Animation zeigt nur die Kernbohrung (nicht auch Betontrennen und Schlitzarbeiten).
    const badges = {
      rueckbau: 'Materialbeispiel',
      diamant: 'Kernbohrung',
      kosmetik: 'Materialbeispiel',
    };

    const panelOf = (tab) => document.getElementById(tab.getAttribute('aria-controls'));
    const tabFor = (name) => tabs.find((tab) => tab.dataset.service === name);

    let current = (tabs.find((tab) => tab.getAttribute('aria-selected') === 'true') || tabs[0]).dataset.service;
    let inView = false;
    let pendingPlay = true;

    tabs.forEach((tab) => {
      panelOf(tab).hidden = tab.dataset.service !== current;
    });

    // Startet eine Szene nicht, bleibt ihr Endbild stehen und die Reiter funktionieren weiter.
    const NO_SCENE = { prime() {}, play() {}, cancel() {} };
    const makeScene = (create, el) => {
      if (!el) return NO_SCENE;
      try {
        return create(el);
      } catch (error) {
        report(error);
        return NO_SCENE;
      }
    };
    const scenes = {
      rueckbau: makeScene(createRueckbau, sceneEls.rueckbau),
      diamant: makeScene(createDiamant, sceneEls.diamant),
      kosmetik: makeScene(createCompare, sceneEls.kosmetik),
    };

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
      if (badge) badge.textContent = badges[name];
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
     Zwei Wege, dasselbe Formular:
     - E-Mail-Entwurf (Standard): Das Skript baut aus den Angaben
       einen Entwurf an concretoswiss@gmail.com, den der Besucher in
       seinem E-Mail-Programm prüft und selbst sendet.
     - Versand über die Website: Das Formular nennt in data-anfrage
       sein Skript (anfrage.php). Antwortet es auf ?status=1 mit
       «aktiv», gehen Angaben und Fotos direkt an den Betrieb.
       Klappt das nicht, bleibt der E-Mail-Entwurf als Ersatzweg
       (Entwurf öffnen oder Text kopieren). Ohne data-anfrage fragt
       die Seite gar nicht erst nach (Betrieb ohne PHP).
     ------------------------------------------------------- */
  const PHOTO_MAX_EDGE = 2000;
  const PHOTO_SOURCE_LIMIT_MB = 30;

  function initRequest() {
    const form = $('[data-request-form]');
    if (!form) return null;
    form.noValidate = true;
    const backend = (form.getAttribute('data-anfrage') || '').trim();

    const section = $('#anfrage');
    const heading = $('#request-title');
    const fieldset = $('#leistung-field', form);
    const boxes = $$('input[name="leistung"]', form);
    const place = $('#projektort', form);
    const description = $('#beschreibung', form);
    const counter = $('#beschreibung-count', form);
    const nameInput = $('#name', form);
    const phoneInput = $('#telefon', form);
    const mailInput = $('#email', form);
    const contactGroup = $('#kontakt-field', form);
    const photoField = $('[data-foto-feld]', form);
    const photoInput = $('#fotos', form);
    const photoList = $('[data-foto-liste]', form);
    const photoClear = $('[data-fotos-leeren]', form);
    const photoCount = $('[data-foto-anzahl]', form);
    const trap = $('#website', form);
    const submit = $('[data-submit]', form);
    const submitIcon = $('[data-submit-icon] use', submit);
    const notice = $('[data-service-notice]', form);
    const result = $('[data-form-result]', form);
    const resultTitle = $('[data-result-title]', form);
    const resultText = $('[data-result-text]', form);
    const sent = $('[data-form-sent]', form);
    const mailLink = $('[data-mailto-link]', form);
    const mailLabel = $('[data-mailto-label]', form);
    let attempted = false;
    let lastDraft = '';
    let mode = 'mail';
    let limits = { maxDateien: 5, maxDateiMb: 8, maxGesamtMb: 15 };
    let photoPicks = 0;

    // Zeitfalle: Gesendet wird die Dauer seit dem Start (performance.now, nicht
    // die Uhrzeit des Geräts), frühestens nach SEND_MIN_MS. Der Server lehnt
    // Anfragen unter 3 s ab.
    const SEND_MIN_MS = 3200;
    const clock = () => (window.performance && typeof window.performance.now === 'function'
      ? window.performance.now()
      : Date.now());
    const startedAt = clock();
    const elapsed = () => Math.max(0, Math.floor(clock() - startedAt));

    // Feld, Fehlermeldung und die Elemente, die als ungültig gelten.
    // focus: Bedienelement, das bei einem Fehler den Fokus bekommt; block: was
    // dabei ganz zu sehen sein soll, falls nicht nur das Feld darum herum.
    // standard: Text der Meldung im HTML; server: Meldung des Servers (422)
    // samt dem Wert, für den sie gilt.
    const fields = {
      leistung: { targets: [fieldset], focus: boxes[0], error: $('#leistung-error', form) },
      projektort: { targets: [place], focus: place, error: $('#projektort-error', form) },
      beschreibung: { targets: [description], focus: description, error: $('#beschreibung-error', form) },
      fotos: { targets: [photoInput], focus: photoInput, error: $('#fotos-error', form) },
      name: { targets: [nameInput], focus: nameInput, error: $('#name-error', form) },
      telefon: { targets: [phoneInput], focus: phoneInput, error: $('#telefon-error', form) },
      email: { targets: [mailInput], focus: mailInput, error: $('#email-error', form) },
      kontakt: { targets: [phoneInput, mailInput], focus: phoneInput, block: contactGroup, error: $('#kontakt-error', form) },
    };
    Object.keys(fields).forEach((key) => {
      const entry = fields[key];
      entry.standard = entry.error ? entry.error.textContent : '';
      entry.server = null;
    });

    // Ohne Text gilt wieder der Standardtext, auch beim Ausblenden
    const setError = (key, on, message) => {
      const entry = fields[key];
      if (!entry || !entry.error) return;
      entry.error.textContent = message || entry.standard;
      entry.error.hidden = !on;
      entry.targets.forEach((target) => {
        if (!target) return;
        const ids = (target.getAttribute('aria-describedby') || '').split(/\s+/).filter((id) => id && id !== entry.error.id);
        if (on) ids.push(entry.error.id);
        if (ids.length) target.setAttribute('aria-describedby', ids.join(' '));
        else target.removeAttribute('aria-describedby');
        const invalid = Object.keys(fields).some((other) => fields[other].targets.includes(target)
          && fields[other].error && !fields[other].error.hidden);
        if (invalid) target.setAttribute('aria-invalid', 'true');
        else target.removeAttribute('aria-invalid');
      });
    };

    // Alle Meldungen zurücksetzen, auch die gemerkten des Servers
    const clearErrors = () => {
      Object.keys(fields).forEach((key) => {
        fields[key].server = null;
        setError(key, false);
      });
    };

    // Wie weit die Seite rücken muss, damit der Block eines Felds zu sehen ist
    // (das Feld samt Bezeichnung und Meldung, bei der Meldung «Telefon oder
    // E-Mail» die ganze Gruppe). Liegt er ganz im Fenster, oben mindestens im
    // Abstand aus scroll-padding-top, bleibt die Seite stehen (0); näher an der
    // Kopfzeile rückt er um diesen Rest nach. Sonst kommt er ganz unter die
    // Kopfzeile. Ist er dafür zu hoch (etwa das Fotofeld mit vielen Fotos auf
    // kleinem Handy), rückt die Seite weiter, bis auch die Meldung zu sehen
    // ist, aber nur so weit, dass das Bedienelement ganz unter der Kopfzeile
    // bleibt; in einem sehr niedrigen Fenster bleibt die Meldung dann unten.
    // Liegt die Seite schon am Ziel, ergibt dieselbe Rechnung 0.
    const fieldShift = (entry, control, box) => {
      const top = parseFloat(window.getComputedStyle(root).scrollPaddingTop) || 0;
      const bottom = window.innerHeight;
      const rect = box.getBoundingClientRect();
      if (rect.top >= top && rect.bottom <= bottom) return 0;
      let shift = rect.top - top;
      const message = entry.error && !entry.error.hidden ? entry.error.getBoundingClientRect() : null;
      if (message && message.bottom - shift > bottom) {
        const room = control.getBoundingClientRect().top - shift - top;
        shift += Math.max(0, Math.min(message.bottom - shift - bottom, room));
      }
      return shift;
    };

    // Nachkontrolle nach focusField. Lief beim Absenden noch ein weiches
    // Scrollen (etwa nach Bild ab), hält scrollTo es zwar an, in Chromium kann
    // aber noch ein Schritt ankommen (gemessen bis rund 300 px); mit emulierter
    // reduzierter Bewegung lief das Scrollen mit der Taste dort sogar ganz zu
    // Ende. Steht die Seite danach 150 ms lang still, wird darum einmal
    // nachgemessen und nötigenfalls nachgerückt. Das gilt höchstens 1,2 s lang
    // und nur, solange der Fokus auf dem Feld bleibt: Verlässt er es, endet die
    // Kontrolle, ebenso bei jeder neuen Eingabe (Taste, Zeiger, Tippen, Mausrad)
    // und jeder geänderten Fenstergrösse (etwa durch die Bildschirmtastatur).
    // Wer dann selbst scrollt, wird nicht zurückgeholt.
    const SETTLE_REST_MS = 150;
    const SETTLE_MAX_MS = 1200;
    const SETTLE_INPUTS = ['keydown', 'pointerdown', 'touchstart', 'wheel'];
    let stopSettle = null;
    const settleField = (entry, control, box) => {
      if (stopSettle) stopSettle();
      const viewport = window.visualViewport;
      let rest = 0;
      let limit = 0;
      const stop = () => {
        window.clearTimeout(rest);
        window.clearTimeout(limit);
        window.removeEventListener('scroll', onScroll);
        window.removeEventListener('resize', stop);
        if (viewport) viewport.removeEventListener('resize', stop);
        SETTLE_INPUTS.forEach((type) => window.removeEventListener(type, stop, true));
        control.removeEventListener('blur', stop);
        stopSettle = null;
      };
      const check = () => {
        stop();
        if (document.activeElement !== control) return;
        const shift = fieldShift(entry, control, box);
        if (Math.abs(shift) >= 1) window.scrollTo(window.scrollX, window.scrollY + shift);
      };
      const onScroll = () => {
        window.clearTimeout(rest);
        rest = window.setTimeout(check, SETTLE_REST_MS);
      };
      window.addEventListener('scroll', onScroll, { passive: true });
      window.addEventListener('resize', stop);
      if (viewport) viewport.addEventListener('resize', stop);
      SETTLE_INPUTS.forEach((type) => window.addEventListener(type, stop, { capture: true, passive: true }));
      control.addEventListener('blur', stop);
      rest = window.setTimeout(check, SETTLE_REST_MS);
      limit = window.setTimeout(stop, SETTLE_MAX_MS);
      stopSettle = stop;
    };

    // Fokus auf das Feld mit dem Fehler (Schlüssel aus fields). focus() allein
    // holt nur das Bedienelement ins Bild; Bezeichnung, Hinweis und Meldung
    // konnten dabei unter der Kopfzeile oder unter dem Fenster liegen, etwa die
    // Legende «Leistung», wenn der Knopf unten im Fenster stand. Zuerst kommt
    // darum der Fokus, ohne Scrollen: Lag er in der Kopfzeile (etwa während des
    // Sendens dorthin gewechselt), gilt oben erst danach wieder der Abstand aus
    // scroll-padding-top. Gerechnet wird vor dem Scrollen, weil weiches
    // Scrollen erst danach ankommt. scrollTo läuft auch, wenn der Block schon
    // ganz zu sehen ist: Es hält ein noch laufendes weiches Scrollen an, das
    // den Block sonst wieder aus dem Bild schöbe; was danach noch ankommt,
    // gleicht settleField aus.
    const focusField = (key) => {
      const entry = fields[key];
      const control = entry.focus;
      const box = entry.block || control.closest('.field-gruppe__feld, .field') || control;
      control.focus({ preventScroll: true });
      window.scrollTo(window.scrollX, window.scrollY + fieldShift(entry, control, box));
      settleField(entry, control, box);
    };

    // Meldungen einblenden und zum ersten Feld mit Fehler: show() blendet sie
    // ein und gibt den Schlüssel dieses Felds zurück (keinen, wenn alles
    // stimmt). Bis focusField gerechnet und das Scrollen angestossen hat, gilt
    // kein Scroll-Anchoring (html.is-ohne-anker). Sonst verschob Chromium die
    // Seite beim Einblenden schon vor focusField, auch wenn der Block mit dem
    // Fehler ganz im Fenster lag (gemessen bis 115 px, bei weichem Scrollen als
    // Ruck zu sehen). Was schon vorher geändert war (etwa eine Meldung, die die
    // Prüfung beim Tippen eben ausgeblendet hat), gleicht das Anchoring noch
    // aus: darum zuerst das Layout (offsetHeight), dann die Klasse.
    const showErrors = (show) => {
      void form.offsetHeight;
      root.classList.add('is-ohne-anker');
      try {
        const key = show();
        if (key) focusField(key);
        return key;
      } finally {
        root.classList.remove('is-ohne-anker');
      }
    };

    // Fotos gehen nur über die Website und nur, wenn der Server welche annimmt
    const photosAllowed = () => mode === 'server' && limits.maxDateien > 0;

    // E-Mail-Adresse nach derselben Regel wie anfrage.php: nur ASCII, höchstens
    // 254 Zeichen. Vor dem @ 1 bis 64 Zeichen, kein Punkt am Anfang oder Ende und
    // keine zwei hintereinander. Danach Labels aus Buchstaben, Ziffern und
    // Bindestrich (nicht am Rand, höchstens 63 Zeichen), mindestens ein Punkt; die
    // Endung beginnt mit einem Buchstaben. Eine Domain mit Umlauten
    // (info@bäckerei-müller.ch) wird vorher in die ASCII-Form xn--… umgewandelt.
    // Chromium tut das bei type="email" selbst, andere Browser nicht unbedingt.
    const MAIL_LOCAL = /^[A-Za-z0-9!#$%&'*+/=?^_`{|}~-]+(?:\.[A-Za-z0-9!#$%&'*+/=?^_`{|}~-]+)*$/;
    const MAIL_LABEL = /^[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?$/;
    const MAIL_UMLAUT = 'Bitte prüfen Sie die E-Mail-Adresse. Vor dem @ sind keine Umlaute möglich.';
    const NOT_ASCII = /[^\x00-\x7f]/;
    const mailAscii = (value) => {
      const at = value.lastIndexOf('@');
      const domain = value.slice(at + 1);
      if (at < 1 || !NOT_ASCII.test(domain) || /[\s/?#@:\\[\]%]/.test(domain)) return value;
      try {
        return `${value.slice(0, at)}@${new URL(`http://${domain}`).hostname}`;
      } catch (error) {
        return value;
      }
    };
    const mailOk = (value) => {
      const at = value.lastIndexOf('@');
      const local = value.slice(0, at);
      const labels = value.slice(at + 1).split('.');
      return at > 0 && value.length <= 254 && local.length <= 64 && MAIL_LOCAL.test(local)
        && labels.length > 1 && labels.every((label) => MAIL_LABEL.test(label))
        && /^[A-Za-z]/.test(labels[labels.length - 1]);
    };
    // Umlaute (und andere Zeichen ausserhalb ASCII) vor dem @ haben eine eigene Meldung
    const mailMessage = (value) => {
      const at = value.lastIndexOf('@');
      return at > 0 && NOT_ASCII.test(value.slice(0, at)) ? MAIL_UMLAUT : '';
    };

    // Werte so, wie sie gesendet werden: die E-Mail-Adresse in ASCII-Form
    const values = () => ({
      services: boxes.filter((box) => box.checked).map((box) => box.value),
      place: place.value.trim(),
      text: description.value.trim(),
      name: nameInput.value.trim(),
      phone: phoneInput.value.trim(),
      mail: mailAscii(mailInput.value.trim()),
      photos: photosAllowed() && photoInput.files ? Array.from(photoInput.files) : [],
      photoPick: photoPicks,
    });

    // Wert eines Felds, für den eine Meldung des Servers gilt. Fotos: Namen und
    // Grössen; jedes Öffnen des Dateidialogs zählt als neuer Wert.
    const fieldValue = {
      leistung: (data) => data.services.join('\n'),
      projektort: (data) => data.place,
      beschreibung: (data) => data.text,
      fotos: (data) => [data.photoPick].concat(data.photos.map((file) => `${file.name} ${file.size}`)).join('\n'),
      name: (data) => data.name,
      telefon: (data) => data.phone,
      email: (data) => data.mail,
      kontakt: (data) => `${data.phone}\n${data.mail}`,
    };

    const PHONE_OK = /^[0-9 +()/.-]{6,40}$/;
    const digits = (value) => value.replace(/\D/g, '').length;

    const photoProblem = (files) => {
      if (files.length > limits.maxDateien) {
        return limits.maxDateien === 1
          ? 'Bitte wählen Sie höchstens 1 Foto.'
          : `Bitte wählen Sie höchstens ${limits.maxDateien} Fotos.`;
      }
      if (files.some((file) => file.type && !/^image\//.test(file.type))) {
        return 'Bitte laden Sie nur Fotos im Format JPEG, PNG, WebP oder HEIC hoch.';
      }
      if (files.some((file) => file.size > PHOTO_SOURCE_LIMIT_MB * 1024 * 1024)) {
        return `Ein Foto ist zu gross. Erlaubt sind höchstens ${limits.maxDateiMb} MB pro Foto und ${limits.maxGesamtMb} MB insgesamt.`;
      }
      return '';
    };

    // Prüft alle Felder; gibt die Elemente in der Reihenfolge des Formulars zurück.
    // Eine Meldung des Servers bleibt mit Text und aria-invalid stehen, bis sich
    // der Wert genau ihres Felds ändert; bis dahin gilt das Feld als ungültig.
    const validate = (data) => {
      const invalid = [];
      const check = (key, bad, message) => {
        const entry = fields[key];
        if (entry.server && entry.server.value === fieldValue[key](data)) {
          setError(key, true, entry.server.message);
          invalid.push(key);
          return;
        }
        entry.server = null;
        setError(key, bad, message);
        if (bad) invalid.push(key);
      };
      check('leistung', data.services.length === 0);
      check('projektort', !data.place);
      check('beschreibung', !data.text);
      const photoMessage = photosAllowed() ? photoProblem(data.photos) : '';
      check('fotos', Boolean(photoMessage), photoMessage);
      check('name', !data.name);
      check('telefon', Boolean(data.phone) && (!PHONE_OK.test(data.phone) || digits(data.phone) < 6));
      const mailBad = Boolean(data.mail) && !mailOk(data.mail);
      check('email', mailBad, mailBad ? mailMessage(data.mail) : '');
      check('kontakt', !data.phone && !data.mail);
      return invalid;
    };

    const buildDraft = (data) => {
      const list = data.services.join(', ');
      const subject = `Projektanfrage: ${list} – ${data.place}`;
      const contact = [`Name: ${data.name}`];
      if (data.phone) contact.push(`Telefon: ${data.phone}`);
      if (data.mail) contact.push(`E-Mail: ${data.mail}`);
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
        ...contact,
        '',
        'Freundliche Grüsse',
        data.name,
        '',
      ].join('\r\n');
      return {
        subject,
        body,
        url: `mailto:${EMAIL}?subject=${encodeURIComponent(subject)}&body=${encodeURIComponent(body)}`,
      };
    };

    const prepareDraft = (data) => {
      const draft = buildDraft(data);
      lastDraft = `An: ${EMAIL}\r\nBetreff: ${draft.subject}\r\n\r\n${draft.body}`;
      mailLink.href = draft.url;
      return draft;
    };

    // Rückmeldung unter dem Formular: Entwurf vorbereitet oder Versand gescheitert.
    // Die Meldungen des Servers sind auch für die Antwortseite ohne Skript
    // geschrieben: Beginnt eine mit dem Titelsatz, fällt er hier weg, und nennt
    // sie die Adresse schon, nennt der Zusatz sie nicht noch einmal.
    const FAIL_TITLE = 'Die Anfrage konnte gerade nicht gesendet werden.';
    const showResult = (kind, message) => {
      sent.hidden = true;
      result.hidden = false;
      result.classList.toggle('form-result--fehler', kind === 'fehler');
      if (kind === 'fehler') {
        let text = String(message || '').trim();
        if (text.startsWith(FAIL_TITLE)) text = text.slice(FAIL_TITLE.length).trim();
        const tail = text.includes(EMAIL)
          ? 'Ihre Angaben sind als E-Mail-Entwurf vorbereitet: Entwurf öffnen oder Text kopieren. Fotos hängen Sie im E-Mail-Programm an.'
          : `Sie können sie stattdessen per E-Mail senden: Entwurf öffnen oder Text kopieren und an ${EMAIL} senden. Fotos hängen Sie im E-Mail-Programm an.`;
        resultTitle.textContent = FAIL_TITLE;
        resultText.textContent = text ? `${text} ${tail}` : tail;
        mailLabel.textContent = 'Entwurf öffnen';
      } else {
        resultTitle.textContent = 'Ihr Entwurf ist vorbereitet.';
        resultText.textContent = `Hat sich Ihr E-Mail-Programm nicht geöffnet? Öffnen Sie den Entwurf erneut oder kopieren Sie den Text und senden Sie ihn an ${EMAIL}.`;
        mailLabel.textContent = 'Entwurf erneut öffnen';
      }
    };

    const updateCounter = () => {
      counter.textContent = `${description.value.length} / ${description.maxLength}`;
    };
    description.addEventListener('input', updateCounter);
    updateCounter();

    const revalidate = () => {
      if (attempted) validate(values());
    };
    [place, description, nameInput, phoneInput, mailInput].forEach((input) => {
      input.addEventListener('input', revalidate);
    });
    boxes.forEach((box) => {
      box.addEventListener('change', () => {
        delete box.dataset.auto;
        notice.textContent = '';
        revalidate();
      });
    });

    /* Fotos: Liste der Auswahl mit Grösse, Auswahl leeren */
    const sizeLabel = (bytes) => (bytes >= 1024 * 1024
      ? `${(bytes / (1024 * 1024)).toFixed(1).replace('.', ',')} MB`
      : `${Math.max(1, Math.round(bytes / 1024))} KB`);
    const renderPhotos = () => {
      const files = photoInput.files ? Array.from(photoInput.files) : [];
      photoList.textContent = '';
      files.forEach((file) => {
        const item = document.createElement('li');
        const name = document.createElement('span');
        name.className = 'foto-liste__name';
        name.textContent = file.name;
        const size = document.createElement('span');
        size.className = 'foto-liste__groesse';
        size.textContent = sizeLabel(file.size);
        item.append(name, size);
        photoList.append(item);
      });
      photoList.hidden = files.length === 0;
      photoClear.hidden = files.length === 0;
      revalidate();
    };
    photoInput.addEventListener('change', () => {
      photoPicks += 1;
      renderPhotos();
    });
    // Jedes Öffnen des Dateidialogs zählt als neue Auswahl («click» kommt auch
    // beim Klick aufs Label und mit der Tastatur). Wählt man dieselben Fotos
    // erneut, meldet der Browser nur «cancel»; auch dann gilt eine Meldung des
    // Servers zur alten Auswahl nicht mehr, geprüft wird beim Schliessen.
    photoInput.addEventListener('click', () => {
      photoPicks += 1;
    });
    photoInput.addEventListener('cancel', revalidate);
    photoClear.addEventListener('click', () => {
      photoInput.value = '';
      renderPhotos();
      photoInput.focus();
    });

    // Versandart umschalten: Texte, Knopf und Fotofeld. Sätze zu Fotos stehen im
    // HTML in zwei Fassungen (data-fotos="mit" und "ohne"); hier wird nur
    // umgeschaltet. Meldet der Server 0 Fotos, bleibt das Fotofeld verborgen.
    // Der Absendeknopf hat ein einziges Symbol (hidden ist an svg nicht
    // zulässig): Brief für den E-Mail-Entwurf, Pfeil für den Versand.
    const setMode = (next) => {
      mode = next;
      const withPhotos = photosAllowed();
      $$('[data-modus]', section).forEach((el) => {
        const fits = el.dataset.modus === mode
          && (!el.dataset.fotos || (el.dataset.fotos === 'mit') === withPhotos);
        el.toggleAttribute('hidden', !fits);
      });
      if (submitIcon) submitIcon.setAttribute('href', mode === 'server' ? '#i-arrow' : '#i-mail');
      photoField.hidden = !withPhotos;
      if (!withPhotos) {
        photoInput.value = '';
        renderPhotos();
      }
    };

    // Ist der Versand über die Website eingeschaltet? Ohne Antwort bleibt der E-Mail-Entwurf.
    const probe = () => {
      if (!backend || window.location.protocol === 'file:' || typeof window.fetch !== 'function') return;
      const controller = 'AbortController' in window ? new AbortController() : null;
      const timer = window.setTimeout(() => controller && controller.abort(), 5000);
      window.fetch(`${backend}?status=1`, {
        headers: { Accept: 'application/json' },
        cache: 'no-store',
        credentials: 'same-origin',
        signal: controller ? controller.signal : undefined,
      })
        .then((response) => (response.ok ? response.json() : null))
        .then((status) => {
          if (!status || status.aktiv !== true) return;
          // Nur gültige Zahlen übernehmen, sonst gilt der Standard. maxDateien 0
          // heisst: keine Fotos über die Website.
          const count = (value, fallback) => (Number.isInteger(value) && value >= 0 ? value : fallback);
          const size = (value, fallback) => (Number.isFinite(value) && value > 0 ? value : fallback);
          limits = {
            maxDateien: count(status.maxDateien, limits.maxDateien),
            maxDateiMb: size(status.maxDateiMb, limits.maxDateiMb),
            maxGesamtMb: size(status.maxGesamtMb, limits.maxGesamtMb),
          };
          // Hinweis «Bis 5 Fotos …» an die gemeldete Anzahl anpassen
          if (photoCount && limits.maxDateien > 0) {
            photoCount.textContent = limits.maxDateien === 1 ? '1 Foto' : `${limits.maxDateien} Fotos`;
          }
          setMode('server');
        })
        .catch(() => { /* kein Server-Versand: E-Mail-Entwurf bleibt */ })
        .finally(() => window.clearTimeout(timer));
    };

    // Fotos verkleinern (längste Seite 2000 px, JPEG). Dabei fallen Zusatzdaten
    // wie der Aufnahmeort weg. Kann der Browser ein Bild nicht lesen (etwa HEIC),
    // geht das Original mit, sofern es klein genug ist.
    const shrinkPhoto = async (file) => {
      if (typeof window.createImageBitmap !== 'function') return file;
      let bitmap;
      try {
        bitmap = await window.createImageBitmap(file, { imageOrientation: 'from-image' });
      } catch (error) {
        return file;
      }
      const scale = Math.min(1, PHOTO_MAX_EDGE / Math.max(bitmap.width, bitmap.height));
      const canvas = document.createElement('canvas');
      canvas.width = Math.max(1, Math.round(bitmap.width * scale));
      canvas.height = Math.max(1, Math.round(bitmap.height * scale));
      const context = canvas.getContext('2d');
      if (!context) return file;
      context.fillStyle = '#ffffff';
      context.fillRect(0, 0, canvas.width, canvas.height);
      context.drawImage(bitmap, 0, 0, canvas.width, canvas.height);
      if (typeof bitmap.close === 'function') bitmap.close();
      const blob = await new Promise((resolve) => canvas.toBlob(resolve, 'image/jpeg', 0.82));
      return blob || file;
    };

    const preparePhotos = async (files) => {
      const out = [];
      for (const [index, file] of files.entries()) {
        const shrunk = await shrinkPhoto(file);
        const extension = shrunk === file ? (file.name.split('.').pop() || 'jpg').toLowerCase().replace(/[^a-z0-9]/g, '') : 'jpg';
        out.push({ blob: shrunk, name: `foto-${index + 1}.${extension || 'jpg'}` });
      }
      const mb = 1024 * 1024;
      if (out.some((item) => item.blob.size > limits.maxDateiMb * mb)) {
        throw new Error('foto-gross');
      }
      if (out.reduce((sum, item) => sum + item.blob.size, 0) > limits.maxGesamtMb * mb) {
        throw new Error('fotos-gesamt');
      }
      return out;
    };

    const setBusy = (busy) => {
      form.setAttribute('aria-busy', String(busy));
      if (busy) submit.setAttribute('aria-disabled', 'true');
      else submit.removeAttribute('aria-disabled');
      const label = $('span[data-modus="server"]', submit);
      if (label) label.textContent = busy ? 'Wird gesendet …' : 'Anfrage senden';
    };

    const sendToServer = async (data) => {
      let photos = [];
      try {
        photos = await preparePhotos(data.photos);
      } catch (error) {
        // Gemerkt wie eine Meldung des Servers: Sie bleibt bis zur nächsten
        // Fotoauswahl stehen, auch wenn sich ein anderes Feld ändert. Die Texte
        // sind dieselben wie in anfrage.php (fotos_groesse, fotos_gesamt).
        const grenzen = `Erlaubt sind höchstens ${limits.maxDateiMb} MB pro Foto und ${limits.maxGesamtMb} MB insgesamt.`;
        const message = error && error.message === 'fotos-gesamt'
          ? `Die Fotos sind zusammen zu gross. ${grenzen}`
          : `Ein Foto ist zu gross. ${grenzen}`;
        fields.fotos.server = { message, value: fieldValue.fotos(data) };
        showErrors(() => {
          setError('fotos', true, message);
          return 'fotos';
        });
        return;
      }
      // Zeitfalle: frühestens SEND_MIN_MS nach dem Start senden. Den Rest wartet
      // das Formular ab, der Knopf zeigt solange «Wird gesendet …».
      while (elapsed() < SEND_MIN_MS) {
        await new Promise((resolve) => { window.setTimeout(resolve, SEND_MIN_MS - elapsed()); });
      }
      const body = new FormData();
      body.append('name', data.name);
      body.append('telefon', data.phone);
      body.append('email', data.mail);
      data.services.forEach((service) => body.append('leistung[]', service));
      body.append('projektort', data.place);
      body.append('beschreibung', data.text);
      body.append('website', trap ? trap.value : '');
      body.append('fotos_anzahl', String(photos.length));
      photos.forEach((photo) => body.append('fotos[]', photo.blob, photo.name));
      body.append('dauer', String(elapsed()));

      const controller = 'AbortController' in window ? new AbortController() : null;
      const timer = window.setTimeout(() => controller && controller.abort(), 90000);
      let response = null;
      let answer = null;
      try {
        response = await window.fetch(backend, {
          method: 'POST',
          body,
          headers: { Accept: 'application/json' },
          credentials: 'same-origin',
          signal: controller ? controller.signal : undefined,
        });
        answer = await response.json().catch(() => null);
      } catch (error) {
        response = null;
      } finally {
        window.clearTimeout(timer);
      }

      // Erfolg nur mit genau «"ok": true», wie anfrage.php antwortet. Andere Werte
      // («"false"», 1) kämen nur von einem Zwischenserver; dann gilt der Ersatzweg.
      if (response && response.ok && answer && answer.ok === true) {
        // Zuerst die Prüfung abschalten: Das geleerte Formular zeigt keine Meldungen
        attempted = false;
        form.reset();
        renderPhotos();
        updateCounter();
        boxes.forEach((box) => delete box.dataset.auto);
        notice.textContent = '';
        clearErrors();
        result.hidden = true;
        sent.hidden = false;
        sent.focus();
        return;
      }

      // 422 mit «felder» (Angaben prüfen) und 413 mit «felder» (Fotos zu gross):
      // Meldungen an den Feldern, gemerkt mit dem gesendeten Wert. Unverändert
      // erneut absenden geht dann nicht an den Server. Ohne «felder» (etwa
      // «zu_schnell») gilt der allgemeine Fehlerweg unten.
      if (response && (response.status === 422 || response.status === 413) && answer && answer.felder) {
        const order = ['leistung', 'projektort', 'beschreibung', 'fotos', 'name', 'telefon', 'email', 'kontakt'];
        const keys = order.filter((key) => answer.felder[key]);
        if (keys.length) {
          showErrors(() => {
            keys.forEach((key) => {
              fields[key].server = { message: String(answer.felder[key]), value: fieldValue[key](data) };
              setError(key, true, fields[key].server.message);
            });
            return keys[0];
          });
          return;
        }
      }

      // Versand ausgeschaltet oder gescheitert: E-Mail-Entwurf als Ersatzweg
      if (response && response.status === 503) setMode('mail');
      prepareDraft(data);
      showResult('fehler', answer && answer.fehler ? answer.fehler : '');
      resultTitle.focus();
    };

    // Zuerst den Fokus setzen, dann scrollen: Liegt der Fokus noch in der
    // Kopfzeile (Klick auf «Anfrage»), gilt dort kein Abstand oben, und der
    // Abschnitt landete unter der Kopfzeile.
    const goToForm = () => {
      heading.focus({ preventScroll: true });
      section.scrollIntoView({ block: 'start' });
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

    // Dank und Fehlerkasten gelten nur für die letzte Absendung: Jede neue blendet
    // sie zuerst aus, damit weder beim Senden noch neben neuen Feldmeldungen eine
    // alte Rückmeldung oder ein alter Entwurf stehen bleibt. Lag der Fokus darin
    // (Safari fokussiert angeklickte Knöpfe nicht), geht er auf den Absendeknopf,
    // statt mit dem Ausblenden verloren zu gehen.
    const hideFeedback = () => {
      const active = document.activeElement;
      const inside = Boolean(active) && (sent.contains(active) || result.contains(active));
      sent.hidden = true;
      result.hidden = true;
      if (inside) submit.focus({ preventScroll: true });
    };

    let sending = false;
    form.addEventListener('submit', (event) => {
      event.preventDefault();
      if (sending) return;
      attempted = true;
      const data = values();
      const first = showErrors(() => {
        hideFeedback();
        return validate(data)[0];
      });
      if (first) return;
      if (mode === 'server') {
        sending = true;
        setBusy(true);
        sendToServer(data)
          .catch((error) => {
            report(error);
            prepareDraft(data);
            showResult('fehler', '');
            resultTitle.focus();
          })
          .finally(() => {
            sending = false;
            setBusy(false);
          });
        return;
      }
      prepareDraft(data);
      showResult('entwurf');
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

    // Leistung aus der Adresse übernehmen, zum Beispiel von der Seite
    // Dienstleistungen: index.html?leistung=diamanttechnik#anfrage.
    // Zum Formular scrollt der Browser selbst über #anfrage.
    const linked = serviceKey(urlParam('leistung'));
    const linkedBox = linked && boxes.find((item) => item.value === SERVICES[linked]);
    if (linkedBox) {
      if (!linkedBox.checked) {
        linkedBox.checked = true;
        linkedBox.dataset.auto = '1';
      }
      notice.textContent = `${SERVICES[linked]} ist in Ihrer Anfrage ausgewählt.`;
      // Zum Formular springt der Browser selbst über #anfrage. Einen Fokus aus dem
      // Skript würde er dabei wieder entfernen, darum nur der kurze Hinweis am Feld.
      if (window.location.hash === '#anfrage') highlight(linkedBox.nextElementSibling);
      // Nur ?leistung entfernen; andere Zusätze (etwa ?platzhalter) und die Sprungmarke bleiben
      try {
        const params = new URLSearchParams(window.location.search);
        params.delete('leistung');
        const query = params.toString();
        window.history.replaceState(window.history.state, '', window.location.pathname + (query ? `?${query}` : '') + window.location.hash);
      } catch (error) {
        /* zum Beispiel in einer eingebetteten Vorschau */
      }
    }

    // Erst jetzt, da alle Listener hängen, wird der Knopf zum Absendeknopf.
    // Lädt das Skript noch oder bricht es vorher ab, schicken weder der Knopf
    // noch Enter das Formular (ohne Aktion) an die Seite selbst, und die
    // Eingaben bleiben stehen. Ohne Absendeknopf löst Enter nichts aus, weil
    // das Formular mehrere Textfelder hat.
    submit.type = 'submit';
    probe();
    return { preselect };
  }

  function initContact() {
    $$('[data-copy]').forEach((button) => {
      // Kontaktkarte auf der Startseite oder Anfrageblock auf den Unterseiten
      const scope = button.closest('.contact-card, .cta-band') || document;
      const status = $('[data-copy-status]', scope);
      const address = $('a[href^="mailto:"]', scope);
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

  /* -------------------------------------------------------
     5. Einzelne Materialbeispiele
     Seite Dienstleistungen und Abschnitt Montage & Renovation.
     Dieselben Szenen wie auf der Startseite. Jede spielt einmal,
     sobald sie gut zur Hälfte zu sehen ist; der Knopf unten
     rechts spielt sie erneut. Bei Bewegungsreduktion steht
     direkt der Endzustand.
     ------------------------------------------------------- */
  function initSoloScenes() {
    const factories = { rueckbau: createRueckbau, diamant: createDiamant, kosmetik: createCompare, montage: createMontage };
    $$('[data-solo-scene]').forEach((material) => {
      const create = factories[material.dataset.soloScene];
      const scene = $('.scene', material);
      if (!create || !scene) return;
      let api;
      try {
        api = create(scene);
      } catch (error) {
        // Ohne Ablauf bleibt das fertige Bild stehen
        report(error);
        return;
      }
      const replay = $('[data-replay]', material);
      if (replay) replay.addEventListener('click', () => api.play());
      if (!('IntersectionObserver' in window)) return;
      api.prime();
      whenVisible(material, 0.45, () => api.play());
    });
  }

  /* -------------------------------------------------------
     6. Seite Referenzen
     Die Projekte stehen als fertiges HTML in referenzen.html
     (Vorlage im README). Das Skript zählt sie, blendet den
     Filter nach Leistung ein und öffnet Bilder gross.
     Ohne Projekte bleibt der Hinweis «Projektbeispiele folgen.»
     ------------------------------------------------------- */
  function initReferences() {
    const section = $('[data-refs]');
    if (!section) return;
    // Muster aus der Entwurfsansicht (data-platzhalter) zählen nicht als Projekt
    const items = $$('.ref:not([data-platzhalter])', section);
    const empty = $('[data-refs-empty]', section);
    if (empty) empty.hidden = items.length > 0;
    // «Die ersten Beispiele folgen.» im Seitenkopf, ausserhalb von section
    $$('.refs-leer-hinweis').forEach((el) => { el.hidden = items.length > 0; });
    if (!items.length) return;

    const bar = $('[data-refs-bar]', section);
    const group = $('.refs__filter', section);
    const chips = $$('[data-filter]', section);
    const count = $('[data-refs-count]', section);

    const servicesOf = (item) => (item.dataset.leistung || '').split(/\s+/).map(serviceKey).filter(Boolean);
    const totals = { alle: items.length };
    items.forEach((item) => {
      servicesOf(item).forEach((key) => {
        totals[key] = (totals[key] || 0) + 1;
      });
    });
    const used = Object.keys(totals).filter((key) => key !== 'alle');

    chips.forEach((chip) => {
      const key = chip.dataset.filter;
      const out = $('[data-count]', chip);
      if (out) out.textContent = String(totals[key] || 0);
      chip.hidden = key !== 'alle' && !totals[key];
    });
    // Filtern lohnt sich erst, wenn mindestens zwei Leistungen vertreten sind
    if (group) group.hidden = used.length < 2;
    if (bar) bar.hidden = false;

    const label = (n, key) => {
      const noun = n === 1 ? 'Projekt' : 'Projekte';
      return key === 'alle' ? `${n} ${noun}` : `${n} ${noun} in ${SERVICES[key]}`;
    };

    let current = null;
    const apply = (key, smooth) => {
      if (key === current) return;
      current = key;
      chips.forEach((chip) => chip.setAttribute('aria-pressed', String(chip.dataset.filter === key)));
      const shown = [];
      items.forEach((item) => {
        const match = key === 'alle' || servicesOf(item).includes(key);
        item.hidden = !match;
        if (match) shown.push(item);
      });
      if (count) count.textContent = label(shown.length, key);
      if (smooth && canAnimate && !prefersReduced()) {
        shown.forEach((item, index) => {
          item.animate([
            { opacity: 0, transform: 'translateY(10px)' },
            { opacity: 1, transform: 'translateY(0)' },
          ], { duration: 260, delay: Math.min(index, 6) * 35, easing: EASE_OUT, fill: 'backwards' });
        });
      }
    };

    chips.forEach((chip) => {
      chip.addEventListener('click', () => apply(chip.dataset.filter, true));
    });

    // Direktlink auf eine Leistung: referenzen.html?leistung=diamanttechnik
    const wanted = serviceKey(urlParam('leistung'));
    apply(wanted && totals[wanted] && !(group && group.hidden) ? wanted : 'alle', false);

    // Im HTML sind alle Bilder mit loading="lazy" ausgezeichnet; wann der Browser
    // sie lädt, entscheidet er selbst. Die oberste Reihe steht im ersten Bildschirm
    // und lädt darum sofort (Vorsorge für Browser, die erst kurz vor dem sichtbaren
    // Bereich anfragen): am Handy eine Karte, ab 720 px zwei, ab 1100 px drei (wie
    // die Spalten im CSS).
    const perRow = window.matchMedia('(min-width: 1100px)').matches ? 3
      : window.matchMedia('(min-width: 720px)').matches ? 2 : 1;
    items.filter((item) => !item.hidden).slice(0, perRow).forEach((item) => {
      $$('img[loading="lazy"]', item).forEach((img) => { img.loading = 'eager'; });
    });

    initViewer(section);
  }

  /* Bildansicht: alle Bilder eines Projekts, mit Pfeiltasten, Wischen und Escape */
  function initViewer(scope) {
    const links = $$('a[data-ref-bild]', scope);
    if (!links.length || typeof window.HTMLDialogElement !== 'function') return;

    let dialog = null;
    let parts = null;
    let list = [];
    let index = 0;
    let opener = null;
    let closing = false;

    const show = (next, direction) => {
      index = (next + list.length) % list.length;
      const link = list[index];
      const thumb = $('img', link);
      const card = link.closest('.ref');
      const title = card ? $('.ref__title', card) : null;
      const text = link.dataset.bildtext || (title ? title.textContent.trim() : '');
      parts.img.src = link.href;
      parts.img.alt = (thumb && thumb.alt) || text;
      parts.caption.textContent = text;
      parts.count.textContent = list.length > 1 ? `Bild ${index + 1} von ${list.length}` : '';
      if (direction && canAnimate && !prefersReduced()) {
        parts.img.animate([
          { opacity: 0, transform: `translateX(${direction * 24}px)` },
          { opacity: 1, transform: 'translateX(0)' },
        ], { duration: 240, easing: EASE_OUT });
      }
    };

    const close = () => {
      if (!dialog || !dialog.open || closing) return;
      if (!canAnimate || prefersReduced()) {
        dialog.close();
        return;
      }
      closing = true;
      dialog.animate([{ opacity: 1 }, { opacity: 0 }], { duration: 140, easing: 'ease-out' }).finished.then(() => {
        closing = false;
        dialog.close();
      }, () => {
        closing = false;
        dialog.close();
      });
    };

    const build = () => {
      dialog = document.createElement('dialog');
      dialog.className = 'viewer';
      dialog.setAttribute('aria-label', 'Projektbilder');
      dialog.innerHTML = `
        <div class="viewer__frame">
          <div class="viewer__stage"><img class="viewer__img" alt="" draggable="false"></div>
          <div class="viewer__bar"><p class="viewer__caption"></p><p class="viewer__count"></p></div>
          <button class="viewer__btn viewer__prev" type="button" aria-label="Vorheriges Bild"><svg aria-hidden="true"><use href="#i-arrow"/></svg></button>
          <button class="viewer__btn viewer__next" type="button" aria-label="Nächstes Bild"><svg aria-hidden="true"><use href="#i-arrow"/></svg></button>
          <button class="viewer__btn viewer__close" type="button" aria-label="Bildansicht schliessen"><svg aria-hidden="true"><use href="#i-close"/></svg></button>
        </div>`;
      document.body.appendChild(dialog);
      parts = {
        frame: $('.viewer__frame', dialog),
        stage: $('.viewer__stage', dialog),
        img: $('.viewer__img', dialog),
        caption: $('.viewer__caption', dialog),
        count: $('.viewer__count', dialog),
        prev: $('.viewer__prev', dialog),
        next: $('.viewer__next', dialog),
      };
      parts.prev.addEventListener('click', () => show(index - 1, -1));
      parts.next.addEventListener('click', () => show(index + 1, 1));
      $('.viewer__close', dialog).addEventListener('click', close);
      // Tippen neben das Bild schliesst. Das Ende einer Ziehbewegung zählt nicht als Tippen.
      let dragged = false;
      parts.frame.addEventListener('click', (event) => {
        if (dragged) {
          dragged = false;
          return;
        }
        if (event.target === parts.frame || event.target === parts.stage) close();
      });
      dialog.addEventListener('cancel', (event) => {
        event.preventDefault();
        close();
      });
      dialog.addEventListener('close', () => {
        root.classList.remove('is-viewer-open');
        if (opener && opener.isConnected) opener.focus({ preventScroll: true });
      });
      dialog.addEventListener('keydown', (event) => {
        if (list.length < 2) return;
        if (event.key === 'ArrowLeft') show(index - 1, -1);
        else if (event.key === 'ArrowRight') show(index + 1, 1);
      });
      // Waagrecht wischen oder ziehen blättert
      let start = null;
      parts.frame.addEventListener('pointerdown', (event) => {
        dragged = false;
        if (event.pointerType === 'mouse' && event.button !== 0) return;
        start = { x: event.clientX, y: event.clientY, id: event.pointerId };
      });
      parts.frame.addEventListener('pointermove', (event) => {
        if (!start || event.pointerId !== start.id || dragged) return;
        if (Math.abs(event.clientX - start.x) > 10 || Math.abs(event.clientY - start.y) > 10) {
          dragged = true;
          // Loslassen ausserhalb des Bildes zählt trotzdem
          try {
            parts.frame.setPointerCapture(event.pointerId);
          } catch (error) {
            /* Zeiger bereits freigegeben */
          }
        }
      });
      parts.frame.addEventListener('pointerup', (event) => {
        if (!start || event.pointerId !== start.id) return;
        const dx = event.clientX - start.x;
        const dy = event.clientY - start.y;
        start = null;
        if (list.length > 1 && Math.abs(dx) > 48 && Math.abs(dx) > Math.abs(dy) * 1.5) {
          show(index + (dx < 0 ? 1 : -1), dx < 0 ? 1 : -1);
        }
      });
      parts.frame.addEventListener('pointercancel', () => {
        start = null;
      });
    };

    links.forEach((link) => {
      link.addEventListener('click', (event) => {
        if (event.button !== 0 || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
        event.preventDefault();
        if (!dialog) build();
        const card = link.closest('.ref') || scope;
        list = $$('a[data-ref-bild]', card);
        opener = link;
        parts.prev.hidden = list.length < 2;
        parts.next.hidden = list.length < 2;
        show(list.indexOf(link), 0);
        root.classList.add('is-viewer-open');
        dialog.showModal();
        if (canAnimate && !prefersReduced()) {
          dialog.animate([{ opacity: 0 }, { opacity: 1 }], { duration: 180, easing: 'ease-out' });
          parts.img.animate([
            { opacity: 0, transform: 'scale(0.96)' },
            { opacity: 1, transform: 'scale(1)' },
          ], { duration: 260, easing: EASE_OUT });
        }
      });
    });
  }

  /* -------------------------------------------------------
     7. Platzhalter und Anfrage-Leiste
     Platzhalter sind Inhalte, die der Inhaber noch liefert
     (Telefon, WhatsApp, Einsatzgebiet, Fotos …). Sie stehen mit
     hidden und data-platzhalter im Quelltext und bleiben
     verborgen. Markiert erscheinen sie nur in der Entwurfsansicht:
     mit ?platzhalter in der Adresse oder ohne Zusatz, wenn die
     Seite lokal läuft (Datei vom Computer, localhost, Namen auf
     .localhost, 127.x.x.x, ::1). Jede andere Adresse zeigt ohne
     Zusatz die Live-Ansicht, auch technische Vorschauadressen des
     Hosters, Übersetzungsdienste und Archive. ?platzhalter=0
     blendet die Platzhalter überall aus.
     ------------------------------------------------------- */
  const LOCAL_HOST = /^(?:localhost|.+\.localhost|127(?:\.\d{1,3}){3}|::1|\[::1\])?$/;
  const PLATZHALTER_TEXT = {
    telefon: 'Platzhalter: Telefonnummer',
    whatsapp: 'Platzhalter: WhatsApp (optional)',
    einsatzgebiet: 'Platzhalter: Einsatzgebiet',
    ablauf: 'Entwurf: vom Inhaber bestätigen',
    foto: 'Platzhalter: echtes Foto',
    'referenz-muster': 'Muster: so erscheint ein Projekt',
    'schadstoff-hinweis': 'Vorschlag: vom Inhaber bestätigen',
  };

  const draftView = () => {
    const flag = urlParam('platzhalter');
    if (flag !== null) return flag !== '0';
    if (window.location.protocol === 'file:') return true;
    // Gross- und Kleinschreibung und ein Punkt am Ende (localhost.) zählen nicht
    const host = window.location.hostname.toLowerCase().replace(/\.$/, '');
    return LOCAL_HOST.test(host);
  };

  function initPlaceholders() {
    if (!draftView()) return;
    root.classList.add('is-entwurf');
    // Muster, die nur hier erscheinen (Referenzkarten), stehen in <template> und
    // werden erst jetzt eingesetzt, damit sie auf der Live-Seite nie im Dokument sind.
    $$('template[data-platzhalter-vorlage]').forEach((template) => {
      template.replaceWith(template.content.cloneNode(true));
    });
    $$('[data-platzhalter]').forEach((el) => {
      el.hidden = false;
      el.classList.add('is-platzhalter');
      const mark = document.createElement('span');
      mark.className = 'platzhalter-marke';
      mark.setAttribute('aria-hidden', 'true');
      mark.textContent = PLATZHALTER_TEXT[el.dataset.platzhalter] || 'Platzhalter';
      el.prepend(mark);
    });
  }

  /* Anfrage-Leiste unter 720 px: erscheint, sobald der Einstieg (der erste
     Abschnitt im main) ganz unter der Kopfzeile liegt. Sie verschwindet beim
     Anfrageformular, solange ein Knopf «Projekt anfragen» im Inhalt zu sehen
     ist, bei offenem Menü und solange ein Eingabefeld den Fokus hat
     (Bildschirmtastatur). Fehlt der Einstieg, gilt 60 % der Fensterhöhe. */
  function initCtaBar() {
    const bar = $('[data-cta-leiste]');
    if (!bar) return;
    const narrow = window.matchMedia('(max-width: 719px)');
    const header = $('.site-header');
    // Der Einstieg wächst etwa mit aufgeklappten Leistungen: Seine Lage wird
    // darum bei jedem Scrollen und jeder Grössenänderung neu gemessen.
    const intro = $('main > .hero, main > .page-hero');
    // Abschnitt mit dem Anfrageformular, nur über das Formular gesucht: Auf
    // datenschutz.html trägt eine Überschrift ebenfalls die id «anfrage».
    const form = $('[data-request-form]');
    const request = form && (form.closest('#anfrage') || form);
    // Knöpfe «Projekt anfragen» im Inhalt: Einstieg der Startseite, Abschluss
    // auf Dienstleistungen, Referenzen und Wer wir sind, Knopf der Fehlerseite.
    // Die Knöpfe «… anfragen» einer Leistung zählen nicht: Sie wählen eine
    // Leistung vor, und auf Dienstleistungen ginge die Leiste beim Scrollen
    // sonst ständig auf und zu.
    const buttons = $$('main a.btn--primary[href$="#anfrage"]');
    let typing = false;
    let frame = 0;

    const update = () => {
      frame = 0;
      const menuOpen = Boolean(header && header.classList.contains('is-menu-open'));
      const headerBottom = header ? header.getBoundingClientRect().bottom : 0;
      const past = intro && header
        ? intro.getBoundingClientRect().bottom <= headerBottom
        : window.scrollY > window.innerHeight * 0.6;
      // Die Anfrage (Abschnitt mit dem Formular) zählt, sobald ein Teil davon
      // im Fenster ist. Gemessen wird hier und nicht über den Beobachter unten:
      // Dessen Meldung kommt nach einem Sprung zum Formular ein bis zwei Bilder
      // zu spät, und ohne Bewegung blitzte die Leiste so kurz auf.
      const requestBox = request ? request.getBoundingClientRect() : null;
      const requestInView = Boolean(requestBox && requestBox.height > 0
        && requestBox.bottom > 0 && requestBox.top < window.innerHeight);
      // Ein Knopf zählt nur, solange er unter der Kopfzeile zu sehen ist: Ganz
      // von ihr verdeckt, wären sonst weder er noch die Leiste zu sehen.
      const buttonShown = buttons.some((button) => {
        const box = button.getBoundingClientRect();
        return box.width > 0 && box.bottom > headerBottom && box.top < window.innerHeight;
      });
      bar.classList.toggle('is-sichtbar',
        narrow.matches && past && !requestInView && !buttonShown && !typing && !menuOpen);
    };
    const schedule = () => {
      if (!frame) frame = window.requestAnimationFrame(update);
    };

    bar.hidden = false;
    root.classList.add('has-cta-leiste');

    // Höhe der Knöpfe für den Abstand beim Scrollen zu einem Fokus und unter
    // der Fusszeile (styles.css, --cta-leiste-inhalt): Steht «Anrufen»
    // daneben, wird «Projekt anfragen» bei grosser Schrift zweizeilig und die
    // Leiste höher als die 69 px bei 16 px Grundschrift.
    const inner = $('.cta-leiste__inner', bar);
    if (inner && 'ResizeObserver' in window) {
      new ResizeObserver(() => {
        const height = inner.getBoundingClientRect().height;
        if (height > 0) root.style.setProperty('--cta-leiste-inhalt', `${height}px`);
      }).observe(inner);
    }

    // Der Beobachter meldet auch Lageänderungen ohne Scrollen (etwa durch
    // aufgeklappte Leistungen); was im Fenster ist, misst update() selbst.
    const watched = [request, ...buttons].filter(Boolean);
    if (watched.length && 'IntersectionObserver' in window) {
      const observer = new IntersectionObserver(schedule);
      watched.forEach((el) => observer.observe(el));
    }

    const isTextField = (el) => el instanceof HTMLElement
      && el.matches('input:not([type="checkbox"]):not([type="radio"]):not([type="button"]):not([type="submit"]), textarea, select');
    document.addEventListener('focusin', (event) => {
      if (isTextField(event.target)) {
        typing = true;
        schedule();
      }
    });
    document.addEventListener('focusout', () => {
      window.setTimeout(() => {
        typing = isTextField(document.activeElement);
        schedule();
      }, 0);
    });

    window.addEventListener('scroll', schedule, { passive: true });
    window.addEventListener('resize', schedule);
    if (intro && 'ResizeObserver' in window) new ResizeObserver(schedule).observe(intro, { box: 'border-box' });
    const menu = header && $('[data-nav]', header);
    if (menu) menu.addEventListener('toggle', schedule);
    if (header && 'MutationObserver' in window) {
      new MutationObserver(schedule).observe(header, { attributes: true, attributeFilter: ['class'] });
    }
    update();
  }

  /* -------------------------------------------------------
     8. Kernkompetenzen (Startseite, Dienstleistungen)
     Die Karten «Demontagen» und «Entkernungen» erscheinen, sobald
     ihr oberer Rand 12 % der Fensterhöhe über dem unteren Rand
     steht; Ablauf und Verzögerungen stehen in styles.css.
     Verborgen sind sie nur mit Skript und ohne «Bewegung
     reduzieren» (styles.css): Wer das später einschaltet, sieht
     sie sofort. Fehlt IntersectionObserver, stehen sie sofort da,
     ebenso wenn dieser Teil abbricht (start()) oder wenn dieses
     Skript erst INTRO_FAILSAFE_MS nach dem Aufruf der Seite oder
     später startet: Dann hat das Sicherheitsnetz in styles.css
     (Animation kern-failsafe) sie vielleicht schon eingeblendet.
     ------------------------------------------------------- */
  const showCoreCards = () => {
    $$('[data-kern-karte]').forEach((card) => card.classList.add('is-sichtbar'));
  };

  function initCoreCards() {
    const cards = $$('[data-kern-karte]');
    if (!cards.length) return;
    if (prefersReduced() || !('IntersectionObserver' in window)
      || window.performance.now() >= INTRO_FAILSAFE_MS) {
      showCoreCards();
      return;
    }
    const observer = new IntersectionObserver((entries) => {
      entries.forEach((entry) => {
        if (!entry.isIntersecting) return;
        observer.unobserve(entry.target);
        entry.target.classList.add('is-sichtbar');
      });
    }, { rootMargin: '0px 0px -12% 0px' });
    cards.forEach((card) => observer.observe(card));
  }

  /* -------------------------------------------------------
     Start
     «js-ready» zeigt dem kleinen Skript im Kopf der Seite, dass
     dieses Skript läuft. Fehlt die Klasse, zeigt die Seite die
     Fassung ohne Skript (alle Leistungen untereinander).
     Bricht die Einrichtung des Anfrageformulars ab, setzt start()
     «anfrage-gestoert»: Statt des Formulars steht dann wie ohne
     Skript der Hinweis mit der E-Mail-Adresse.
     ------------------------------------------------------- */
  function start() {
    const year = $('[data-year]');
    if (year) year.textContent = String(new Date().getFullYear());
    [initPlaceholders, initNav, initIntro, initEmblemSpin, initHeroServices, initCoreCards, initServices,
      initRequest, initContact, initSoloScenes, initReferences, initCtaBar].forEach((init) => {
      try {
        init();
      } catch (error) {
        report(error);
        if (init === initRequest) root.classList.add('anfrage-gestoert');
        if (init === initCoreCards) showCoreCards();
      }
    });
  }

  root.classList.add('js-ready');
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', start, { once: true });
  else start();
})();
