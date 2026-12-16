# T&G ConcretoSwiss – Website

Statische, für Mobilgeräte optimierte Website für T&G ConcretoSwiss mit den Leistungen Rückbau, Diamanttechnik und Betonkosmetik, dazu Montage und Renovation. Sie hat vier Inhaltsseiten (Start, Dienstleistungen, Referenzen, Wer wir sind) sowie Impressum und Datenschutzerklärung und besteht nur aus HTML, CSS und JavaScript. Hauptadresse ist `https://concretoswiss.ch`. Es gibt keine Abhängigkeiten, keinen Build-Schritt und keine externen Dienste. Jeder Webspace für statische Dateien genügt.

## Lokal ansehen

Im Ordner `concretoswiss-website` ausführen:

```bash
python3 -m http.server 8000
```

Danach im Browser `http://localhost:8000` öffnen.

Es geht auch ohne Server: `index.html` direkt im Browser öffnen, zum Beispiel per Doppelklick. Seiten, Links und Animationen funktionieren auch so, weil die Bildmasken der Logoanimation als Daten im CSS stehen.

## Aufbau

```
index.html               Startseite (Sprache de-CH)
dienstleistungen.html    Seite Dienstleistungen
referenzen.html          Seite Referenzen
wer-wir-sind.html        Seite Wer wir sind
impressum.html           Impressum
datenschutz.html         Datenschutzerklärung
robots.txt, sitemap.xml  Angaben für Suchmaschinen (Domain concretoswiss.ch)
assets/css/styles.css    Farben, Layout, Zustände der Animationen, Bildmasken des Logos (alle Seiten)
assets/js/main.js        Menü, Logoanimation, Leistungswahl, Materialansicht, Anfrage, Referenzen (alle Seiten)
assets/img/              Emblem, Beton- und Wandtexturen, Vorschaubild für geteilte Links (og-image.jpg)
assets/icons/            Favicon und App-Icons
logo/                    freigestelltes Emblem als transparentes PNG (1216 × 1216 px), ohne und mit Flagge
tools/                   Skripte, mit denen Emblem, Masken, Beton- und Wandtexturen und das Vorschaubild entstanden sind
```

## Seiten und Navigation

| Seite | Inhalt |
| --- | --- |
| Start (`index.html`) | Einstieg mit Logoanimation, «Was braucht Ihr Projekt?», Montage & Renovation, Anfrage |
| Dienstleistungen (`dienstleistungen.html`) | Alle Leistungen mit Unterkategorien, Materialbeispiel und den Angaben, die eine Anfrage erleichtern |
| Referenzen (`referenzen.html`) | Ausgeführte Projekte, nach Leistung filterbar. Solange keine eingetragen sind, steht dort «Projektbeispiele folgen.» |
| Wer wir sind (`wer-wir-sind.html`) | Steckbrief mit den bestätigten Angaben, «Worauf wir achten» im Wortlaut des Flyers, das Zeichen mit Drehung beim Darüberfahren und Antippen, Anfrage |
| Impressum (`impressum.html`) | Anbieter mit Adresse, Kontakt, Rechtsform, Haftung, Urheberrecht |
| Datenschutzerklärung (`datenschutz.html`) | 15 Abschnitte nach DSG und DSGVO mit Inhaltsverzeichnis |

- **Kopfzeile:** Links stehen das Emblem, das Zeichen G/T und «ConcretoSwiss». G/T ist wie im Logo gesetzt, untereinander wie ein Bruch: G oben links, T unten rechts, dazwischen ein schräger Strich im Silber des Emblems. Screenreader lesen weiterhin «T&G ConcretoSwiss, Startseite».
- **Menü am Handy (unter 720 px):** Oben rechts steht ein Knopf mit drei Strichen. Er öffnet das Menü unter der Kopfzeile und wird dabei zum X, mit dem es wieder schliesst. Das Menü enthält Start, Dienstleistungen, Referenzen, Wer wir sind, den roten Button «Projekt anfragen» und die E-Mail-Adresse. Es schliesst auch per Escape (Fokus zurück auf den Knopf), Tippen auf die abgedunkelte Seite, Wahl eines Links, Wegtabben und breiteres Fenster. Ab 720 px stehen Dienstleistungen, Referenzen, Wer wir sind und «Anfrage» direkt in der Kopfzeile, bis 959 px etwas enger gesetzt, damit alle vier neben der Marke Platz haben; zur Startseite führt das Logo. Die aktuelle Seite ist markiert.
- **Menü ohne Skript:** Das Menü ist ein HTML-Element `details`, der Knopf dessen `summary`. Es öffnet und schliesst deshalb auch, wenn `main.js` nicht lädt; Escape und die Wahl eines Links schliessen es dann über das kleine Skript im Kopf der Seite. Nur Abdunkelung und Ausblenden beim Schliessen fehlen. Ganz ohne JavaScript bedient man es über den Knopf.
- **Fusszeile** auf allen Seiten: Seiten, Leistungen (Sprung zum jeweiligen Abschnitt der Seite Dienstleistungen) und Kontakt; darunter © T&G ConcretoSwiss und die Links «Impressum» und «Datenschutz». Impressum und Datenschutzerklärung erscheinen nur in der Fusszeile, nicht in Kopfzeile und Menü.
- **Leistung in der Adresse:** `index.html?leistung=diamanttechnik#anfrage` öffnet die Anfrage mit vorgewählter Leistung. `referenzen.html?leistung=diamanttechnik` zeigt nur die Projekte dieser Leistung. Möglich sind `rueckbau`, `diamanttechnik`, `betonkosmetik` und `montage` (auch `diamant`, `kosmetik`, `renovation` und `montage-renovation`).
- **Seitenwechsel** blenden in Browsern, die das können, kurz über (CSS `@view-transition`, 180 ms), nicht bei «Bewegung reduzieren».
- Kopfzeile und Fusszeile stehen in allen sechs Dateien. Eine Änderung daran bitte in allen sechs gleich vornehmen.

## Startseite und Bedienung

1. **Einstieg:** Überschrift «Beton ist unser Element.», darunter die drei Leistungen und der rote Button «Projekt anfragen», rechts das Emblem. Auf dem Handy steht der Button vor dem Logo. Jede Leistung lässt sich aufklappen und zeigt ihre Unterkategorien (siehe unten). Es ist jeweils eine Leistung offen. Darunter führt «… anfragen» direkt zur Anfrage mit vorgewählter Leistung, «Materialbeispiel ansehen» zur Materialansicht. Auf breiten Bildschirmen bleiben Überschrift und Logo beim Aufklappen ruhig stehen.
   - Laptop und Tablet (ab 720 px Breite und 500 px Höhe, also auch Tablets hochkant): zwei Spalten, das Logo sitzt wie eingeprägt in einer runden Vertiefung und steht trotzdem erhaben darin (Schattenkante oben links, Lichtkante unten rechts, Schlagschatten des Logos).
   - Handy: einspaltig wie bisher, auch quer, ohne Vertiefung.
2. **«Was braucht Ihr Projekt?»:** Drei wählbare Leistungen (Tab-Liste: Pfeiltasten, Pos1 und Ende) und eine grosse Materialansicht mit der Kennzeichnung «Materialbeispiel».
   - Rückbau: Ein abgegrenztes Betonsegment löst sich aus der Fläche und gibt die Öffnung frei.
   - Diamanttechnik: Eine diagonale Schnittlinie läuft durch den Beton, die Kanten gehen wenige Pixel auseinander.
   - Betonkosmetik: Vorher-Nachher-Regler über dieselbe Betonprobe (Ziehen, Tippen, Pfeiltasten, Bild auf/ab, Pos1, Ende). Senkrechtes Wischen scrollt weiterhin die Seite.
   - Unter der Materialansicht stehen dieselben Unterkategorien wie im Einstieg.
   - Der Button «… anfragen» übernimmt die Leistung in die Anfrage und springt dorthin.
3. **Montage & Renovation:** kurzer Abschnitt nach «Was braucht Ihr Projekt?» mit der Überschrift «Ausserdem». Ein Satz, die sechs Arbeiten aus der rechten Spalte des Flyers mit eigenen Symbolen und Kurzbeschreibungen, ein Materialbeispiel und der Button «Montage & Renovation anfragen», der die Leistung in die Anfrage übernimmt.
   - Materialbeispiel: eine alte Innenwand. Löcher und Riss werden gespachtelt, die Farbrolle streicht die Wand von links frisch, danach erscheinen Regal und Bild. Die Szene spielt einmal, sobald sie gut zur Hälfte sichtbar ist; der Knopf unten rechts spielt sie erneut. Bei «Bewegung reduzieren» und ohne JavaScript steht direkt das fertige Bild.
   - Am Desktop steht das Materialbeispiel links und bleibt beim Scrollen stehen, Text und Arbeiten (zwei Spalten) stehen rechts.
4. **Anfrage:** Leistung (Mehrfachauswahl), Projektort und kurze Beschreibung. «Anfrage im E-Mail-Programm öffnen» erstellt einen vorausgefüllten Entwurf an concretoswiss@gmail.com. Die Website überträgt keine Daten: Der Entwurf entsteht im E-Mail-Programm der Besucherin oder des Besuchers. Falls sich kein Programm öffnet, lässt sich der Entwurf erneut öffnen oder als Text kopieren. Die Adresse steht zusätzlich sichtbar daneben und lässt sich kopieren.
5. **Ohne JavaScript** lassen sich die Leistungen im Einstieg trotzdem aufklappen (HTML-Element `details`), alle drei Leistungsbeschreibungen sind sichtbar, das Logo erscheint fertig und das Formular nutzt den einfachen Mailto-Versand des Browsers. Die drei Leistungsbereiche stehen dann untereinander, jeder mit Nummer und Namen beschriftet.
6. **Wenn nur `main.js` fehlt:** Manche Vorschau-Umgebungen führen Skripte im Kopf der Seite aus, sperren aber die Datei `main.js`. Ein kleines Skript im Kopf jeder Seite prüft deshalb beim Laden, ob `main.js` gestartet ist (Klasse `js-ready`). Fehlt sie, zeigt die Seite die Fassung ohne JavaScript, statt halb aufgebaut stehen zu bleiben. `main.js` startet ausserdem jeden Teil (Menü, Einstieg, Leistungen, Anfrage, Szenen, Referenzen) einzeln: Ein Fehler in einem Teil hält die anderen nicht auf.

### Leistungen und Unterkategorien

Die Unterkategorien der drei Leistungen stammen aus der linken Spalte des Flyers.

| Leistung | Unterkategorien |
| --- | --- |
| Rückbau | Rückbau & Demontage |
| Diamanttechnik | Kernbohrungen, Betontrennen, Schlitzarbeiten |
| Betonkosmetik | Betonkosmetik, Betonsanierung, Schleifen & Bearbeiten |

Die rechte Spalte des Flyers, «Montage & Renovation», steht als eigener Abschnitt auf der Startseite (nach «Was braucht Ihr Projekt?») und als vierte Leistung auf der Seite Dienstleistungen. Im Einstieg und bei «Was braucht Ihr Projekt?» bleibt es bei den drei Leistungen aus der Bio.

| Montage & Renovation | Kurzbeschreibung aus dem Flyer |
| --- | --- |
| Montagearbeiten | Schränke, Regale, Möbel, TV-Halterungen |
| Kleininstallationen | Vorhangschienen, Garderoben, Bilder u.v.m. |
| Malerarbeiten | Innenanstriche, Wände, Decken, Türen |
| Spachtelarbeiten | Löcher, Risse, Unebenheiten ausbessern |
| Renovationsarbeiten | Räume, Wohnungen, Gewerbeflächen |
| Demontagen | Küchen, Möbel, Einbauten und mehr |

Die Zuordnung zu den drei Leistungen steht an drei Stellen: in `index.html` in der Liste im Einstieg (`hero__sublist`) und in den Leistungsbereichen (`panel__list`) sowie in `dienstleistungen.html` (`svc-items`). Die sechs Arbeiten von Montage & Renovation stehen in beiden Dateien im Abschnitt `#montage`.

## Seite Dienstleistungen

- **Oben:** «Präzision am Beton.» (Leitsatz des Flyers), kurze Einleitung und eine Übersicht der vier Leistungen mit Sprung zum jeweiligen Abschnitt.
- **Je Leistung ein Abschnitt** (`#rueckbau`, `#diamanttechnik`, `#betonkosmetik`, `#montage`): Titel, Materialbeispiel, «Passt, wenn …», die Unterkategorien mit eigenen Symbolen und den Kurzbeschreibungen aus dem Flyer, «Hilfreich für Ihre Anfrage» und der Button «… anfragen», der die Anfrage auf der Startseite mit vorgewählter Leistung öffnet.
- **Materialbeispiele:** dieselben Szenen wie auf der Startseite, für Montage & Renovation die Wand aus dem Abschnitt der Startseite. Jede spielt einmal, sobald sie gut zur Hälfte sichtbar ist; der Knopf unten rechts spielt sie erneut. Bei «Bewegung reduzieren» steht direkt der Endzustand.
- Am Desktop stehen Text und Materialbeispiel nebeneinander, abwechselnd links und rechts; das Materialbeispiel bleibt beim Scrollen stehen.
- **Unten:** «Drei Angaben genügen.» mit dem Button zur Anfrage und der E-Mail-Adresse zum Kopieren.

## Seite Referenzen

Die Seite enthält bewusst noch keine Projekte, weil keine bestätigten vorliegen. Sie zeigt stattdessen «Projektbeispiele folgen.» und einen Link zur Seite Dienstleistungen. Sobald das erste Projekt eingetragen ist, verschwindet dieser Hinweis von selbst.

- Die Zahl der Projekte pro Leistung zählt das Skript selbst. Der Filter erscheint, sobald mindestens zwei Leistungen vertreten sind.
- Ein Klick auf ein Bild öffnet die Bildansicht: alle Bilder des Projekts, blättern mit Pfeilen, Pfeiltasten oder Wischen, schliessen mit Escape, dem Knopf oder Tippen neben das Bild.

### Referenzen ergänzen

Nur echte, ausgeführte Projekte eintragen, mit Einverständnis der Auftraggeberin oder des Auftraggebers für Bilder und Ortsangabe. Bilder nach `assets/img/referenzen/` legen, im Format 4:3: eine Vorschau mit 800 × 600 px und ein grosses Bild mit 1600 × 1200 px, jeweils als WebP. Jedes Projekt ist ein Eintrag in der Liste `<ul class="refs__grid" data-refs-grid>` in `referenzen.html`:

```html
<li class="ref" data-leistung="diamanttechnik">
  <article class="ref__card">
    <a class="ref__media" href="assets/img/referenzen/projekt-1-gross.webp" data-ref-bild>
      <img src="assets/img/referenzen/projekt-1.webp" width="800" height="600" alt="Kernbohrung durch eine Betondecke" loading="lazy" decoding="async">
      <span class="ref__more">3 Bilder</span>
      <span class="ref__zoom" aria-hidden="true"><svg><use href="#i-zoom"/></svg></span>
    </a>
    <a href="assets/img/referenzen/projekt-1-b-gross.webp" data-ref-bild data-bildtext="Bohrkern nach dem Ausbau" hidden></a>
    <a href="assets/img/referenzen/projekt-1-c-gross.webp" data-ref-bild data-bildtext="Fertige Öffnung" hidden></a>
    <div class="ref__body">
      <p class="ref__tags"><span class="ref__tag">Diamanttechnik</span> <span class="ref__sub">Kernbohrungen</span></p>
      <h3 class="ref__title">Kurzer Titel des Projekts</h3>
      <p class="ref__meta">Ort, Jahr</p>
      <p class="ref__text">Ein bis zwei Sätze zur Aufgabe und zur Ausführung.</p>
    </div>
  </article>
</li>
```

- `data-leistung`: `rueckbau`, `diamanttechnik`, `betonkosmetik` oder `montage`; mehrere mit Leerzeichen getrennt, zum Beispiel `"diamanttechnik betonkosmetik"`.
- `alt` beschreibt, was auf dem Bild zu sehen ist. Weitere Bilder sind die verborgenen Links darunter, `data-bildtext` ist ihre Bildunterschrift. Ohne weitere Bilder entfallen diese Links und «3 Bilder».
- Am Handy steht eine Spalte, ab 720 px zwei, ab 1100 px drei.

## Seite Wer wir sind

Die Seite verwendet nur bestätigte Angaben. Der Standort (6222 Gunzwil) stammt aus der Adresse für das Impressum. Wofür T und G stehen, seit wann es die Firma gibt und in welcher Region sie arbeitet, ist nicht bestätigt und deshalb nicht angegeben.

- **Oben:** «Präzision im Handwerk.» aus der Bio, ein Satz zu den Arbeiten aus Bio und Flyer und ein Steckbrief: Firma, Standort, Leitsatz «Beton ist unser Element.», Arbeiten (Links zu den vier Leistungen auf der Seite Dienstleistungen), E-Mail und Instagram.
- **Worauf wir achten:** vier Karten, deren Sätze die Kurzbeschreibungen des Flyers wörtlich aufnehmen: Kernbohrungen «präzise, sauber und massgenau», Rückbau & Demontage «kontrolliert, sicher und effizient», Betontrennen «erschütterungsarm», Schleifen & Bearbeiten «ebene, saubere und strapazierfähige Oberflächen». Unter jeder Karte steht die Leistung, aus der der Satz stammt. Am Handy eine Spalte, ab 640 px zwei, ab 1100 px vier.
- **Unser Zeichen:** das Emblem mit einer kurzen Beschreibung (Diamantbohrkrone, G und T mit schrägem Schnitt, darunter CONCRETO SWISS). Beim Darüberfahren mit der Maus und beim Antippen dreht sich die Bohrkrone wie im Einstieg der Startseite (siehe «Drehung beim Darüberfahren und Antippen»). Der Hinweis darunter nennt am Handy und Tablet das Antippen, mit Maus das Darüberfahren. Er erscheint nur mit JavaScript und ohne «Bewegung reduzieren».
- **Unten:** «Drei Angaben genügen.» wie auf den anderen Unterseiten.

### Angaben ergänzen

Sobald weitere Angaben bestätigt sind, kommen sie als Zeilen in den Steckbrief (`<dl class="profile__list">` in `wer-wir-sind.html`), zum Beispiel:

```html
<div class="profile__row">
  <dt>Gründung</dt>
  <dd>Jahr</dd>
</div>
```

Für ein Team mit Namen, Rollen und Fotos eignet sich ein eigener Abschnitt nach «Worauf wir achten». Fotos nur mit Einverständnis der abgebildeten Personen verwenden.

## Impressum und Datenschutzerklärung

Beide Seiten haben Kopfzeile, Menü und Fusszeile wie die anderen Unterseiten. In der Fusszeile ist die jeweils aktuelle Seite markiert.

- **Impressum** (`impressum.html`): Anbieter (T&G ConcretoSwiss, Inhaber Gennaro Esposito, Hauptstrasse 3, 6222 Gunzwil, Schweiz), Kontakt (E-Mail und Instagram), Rechtsform (Einzelunternehmen), Haftung für Inhalte, Links auf andere Websites, Urheberrecht und Bilder, Verweis auf die Datenschutzerklärung. Für UID, MWST-Nummer und Handelsregistereintrag steht ein Kommentar in der Datei bereit (siehe «Offene Punkte»).
- **Datenschutzerklärung** (`datenschutz.html`): oben «Kurz gesagt» und ein Inhaltsverzeichnis, darunter 15 nummerierte Abschnitte: Verantwortlicher, Geltendes Recht, Besuch der Website, Speicher im Browser (keine Cookies), Anfrage per Formular, E-Mail oder Instagram, E-Mail-Dienst von Google, Links zu Instagram, Empfänger, Bekanntgabe ins Ausland, Datensicherheit, keine automatisierten Entscheidungen, Ihre Rechte, Widerspruchsrecht (hervorgehoben), Beschwerde bei einer Aufsichtsbehörde, Änderungen mit Stand.
- **Rechtsgrundlagen:** Geschrieben nach dem Schweizer Datenschutzgesetz (DSG, SR 235.1) und der Datenschutzverordnung (DSV, SR 235.11) sowie, weil die Website auch Besucherinnen und Besucher in der EU erreicht, nach der EU-Datenschutz-Grundverordnung (DSGVO, Art. 3 Abs. 2). Die Informationspflichten nach Art. 19 DSG und Art. 13 DSGVO sind abgedeckt: Verantwortlicher und Kontakt, Zwecke, Rechtsgrundlagen, Empfänger, Bekanntgabe ins Ausland mit Garantien, Speicherdauer, Rechte, Beschwerderecht, Pflicht zur Angabe von Daten und automatisierte Entscheidungen. Das Impressum folgt Art. 3 Abs. 1 lit. s UWG (Name, Adresse, E-Mail).
- **Was die Website speichert:** keine Cookies und keine Ressourcen von fremden Servern. Nur der Merker `cs-intro-played` im `sessionStorage` hält fest, dass die Logoanimation in dieser Browsersitzung schon lief; er verschwindet mit dem Schliessen des Tabs. Das Formular überträgt nichts, es öffnet einen Entwurf im E-Mail-Programm. Der Hinweis unter dem Formular verlinkt den Abschnitt «Anfrage» der Datenschutzerklärung. Instagram-Links tragen `rel="noreferrer"`.
- **Zwei Platzhalter** sind rot gestrichelt umrandet (Klasse `legal-todo`) und müssen vor der Veröffentlichung ersetzt werden: Name, Sitz und Serverstandort des Hosting-Anbieters (Abschnitt 3) und, falls dessen Server ausserhalb der Schweiz stehen, Land und Garantie (Abschnitt 9). Danach die Klasse `legal-todo` entfernen und das Datum bei «Stand» anpassen.
- **Bei Änderungen** an Datenbearbeitungen (zum Beispiel Statistik, eingebettete Karten oder Videos, ein anderer E-Mail-Dienst) die Datenschutzerklärung vorher ergänzen und den Stand nachführen.

### Domain und Vorschaubild

`concretoswiss.ch` ist als Hauptadresse gesetzt: kanonische Adresse (`link rel="canonical"`) und `og:url` auf jeder Seite, `robots.txt` mit Verweis auf `sitemap.xml`, die alle sechs Seiten aufführt. Geteilte Links zeigen das Vorschaubild `assets/img/og-image.jpg` (1200 × 630 px, Emblem und «Beton ist unser Element.», erzeugt mit `tools/07_vorschaubild.py`). `concretoswiss.com` sollte beim Anbieter dauerhaft (301) auf `concretoswiss.ch` weiterleiten, damit Suchmaschinen nur eine Adresse führen. Ändert sich die Hauptadresse, sind die Angaben im Kopf aller sechs Seiten, `robots.txt` und `sitemap.xml` anzupassen.

## Logoanimation

Die Animation läuft beim ersten Aufruf pro Browsersitzung (Merker `cs-intro-played` im `sessionStorage`). Zum erneuten Ansehen `?intro` an die Adresse anhängen, zum Beispiel `http://localhost:8000/?intro`. Ist «Bewegung reduzieren» aktiv oder fehlt im Browser die Web-Animations-Schnittstelle, erscheint sofort das fertige Logo.

Die fünf Bildmasken für G, Strich, T, Schriftzug und SWISS stehen als verlustfreie WebP-Daten in `styles.css` (Eigenschaft `--mask` der Regeln `.emblem__el--*`, erzeugt von `tools/05_export_website.py`). Als eigene Dateien lädt sie der Browser nur über einen Server: Maskenbilder brauchen CORS, und das scheitert, wenn `index.html` direkt vom Computer geöffnet wird.

### Handy (unverändert, rund 1,8 s)

Die Seite ist während der Animation bedienbar.

| Zeit | Ablauf |
| --- | --- |
| 0–0,78 s | Der Metallring dreht sich im Uhrzeigersinn und bremst weich ab. In der Mitte ist zunächst nur die dunkle Betonstruktur zu sehen. |
| 0,54–0,88 s | Das G erscheint und gleitet von links an seinen Platz. |
| 0,84–1,14 s | Der diagonale Strich zieht sich von links unten nach rechts oben durch das Emblem. |
| 1,08–1,28 s | Das T kommt von rechts und rastet ein. |
| 1,28–1,42 s | Das Emblem zittert zweimal leicht (höchstens 2 px, 140 ms). |
| 1,36–1,70 s | CONCRETO und SWISS erscheinen. |
| 1,70–1,80 s | Übergabe an das statische Originalbild, das danach scharf und ruhig stehen bleibt. |

### Laptop und Tablet (rund 6 s)

Gilt ab 720 px Breite und 500 px Höhe. Überschrift, Leistungen und Button erscheinen erst, nachdem das Logo an seinen Platz geglitten ist.

| Zeit | Ablauf |
| --- | --- |
| 0–2,5 s | Das Logo erscheint allein, waagrecht in der Mitte und senkrecht schon auf der Höhe seines späteren Platzes. Die Bohrkrone dreht ohne Schrift schnell (5 Umdrehungen pro Sekunde, die Zähne sind durch Bewegungsunschärfe verwischt) und bremst ab 1,2 s weich bis zum Stillstand ab. Dabei werden die Zähne wieder scharf. In der Mitte ist dunkler Beton. |
| 2,26–3,52 s | G, Strich, T, zweifaches Zittern, CONCRETO und SWISS, genau wie auf dem Handy, nur 1,72 s später. |
| 3,56–4,12 s | Einprägen: Das Logo hebt sich kurz an und drückt sich in die Seite. Beim Aufprall entsteht die runde Vertiefung, das Logo bleibt erhaben darin. |
| 4,28–5,23 s | Das Logo gleitet weich nach rechts an seinen Platz, nur waagrecht: Es steigt und sinkt dabei nicht. |
| 4,80–5,96 s | Die Überschrift erscheint, die Leistungen gehen mit einem Schnitt im Winkel des Emblems (27,4°) auf, zuletzt erscheint der Button «Projekt anfragen». |

- In niedrigen Fenstern (zum Beispiel 1366 × 657) ist das Logo etwas kleiner, damit es ganz in den ersten Bildschirm passt und näher an dessen Mitte steht.
- Jede Eingabe (Klick, Tippen, Taste, Mausrad, Scrollen, geänderte Fensterbreite) zeigt sofort den Endzustand. Die Seite bleibt so jederzeit bedienbar.
- Wird die Seite über einen Link auf einen Abschnitt geöffnet (zum Beispiel `#anfrage`) oder ist sie schon gescrollt, läuft stattdessen der Ablauf wie auf dem Handy.
- Ist die Seite im Hintergrund geöffnet, wartet die Animation, bis sie sichtbar wird.
- Lädt das Skript nicht, zeigt die Seite die Fassung ohne JavaScript (siehe oben, «Wenn nur `main.js` fehlt»). Unabhängig davon ist nach spätestens 2,5 s alles sichtbar.

Die Ebenen sind keine Nachzeichnungen. Jede Ebene zeigt das Originalemblem durch eine eigene Bildmaske (als Daten in `styles.css`, siehe oben). G, Strich und T sehen deshalb exakt wie im Original aus. Die Betonmitte ohne Schrift (`emblem-core.webp`) ist nur während der Animation sichtbar. Für die schnelle Drehung gibt es zusätzlich den Ring mit Bewegungsunschärfe (`emblem-ring-blur.webp`, über 30° gemittelt, also über einen Zahn). Er wird nur auf Laptop und Tablet sowie für die Drehung beim Darüberfahren oder Antippen geladen.

Die Schweizer Flagge unter SWISS ist aus dem Logo entfernt, auf der Website, in den Icons und in `logo/concretoswiss-emblem-freigestellt.png`. An ihrer Stelle setzen sich Beton und Geröll aus der Umgebung fort (Schritt 05 in `tools/`). Die Fassung mit Flagge liegt unverändert als `logo/concretoswiss-emblem-freigestellt-mit-flagge.png` daneben.

### Drehung beim Darüberfahren und Antippen

Liegt die Maus auf dem Logo im Einstieg oder auf dem Zeichen der Seite Wer wir sind, oder tippt man es an, dreht sich die Bohrkrone so schnell wie in der Animation (5 Umdrehungen pro Sekunde, mit Bewegungsunschärfe). Die Schrift bleibt dabei stehen.

- **Mit Maus oder Trackpad:** Die Krone läuft in 0,6 s hoch und dreht weiter, solange die Maus auf dem Logo liegt. Beim Verlassen bremst sie in 1,1 bis 1,7 s weich ab und hält genau in der Ausgangslage, damit Licht und Zähne wieder zum Bild passen. Auch kurzes Darüberfahren löst einen ganzen Lauf aus. Kehrt die Maus während des Abbremsens zurück, läuft die Krone aus der aktuellen Drehzahl wieder hoch. Ein Mausklick löst keinen zusätzlichen Lauf aus.
- **Auf Handy und Tablet:** Antippen löst einen Lauf aus. Die Krone läuft hoch, bremst von selbst ab und steht nach rund 2,1 s wieder genau in der Ausgangslage. Erneutes Tippen während des Abbremsens lässt sie wieder hochlaufen. Wischen über das Logo scrollt die Seite und dreht nichts.
- Während der Einstiegsanimation und bei «Bewegung reduzieren» dreht sich nichts. Ein Tippen, das den Einstieg auf dem Tablet beendet, dreht die Krone nicht zusätzlich; auf dem Handy läuft der Einstieg beim Tippen einfach weiter.

## Farben und Schrift

Die Farben sind aus dem Emblem abgeleitet:

| Rolle | Wert |
| --- | --- |
| Hintergrund (dunkles Anthrazit) | `#161515`, tiefer `#0e0d0d` |
| Flächen (Betongrau) | `#1f1e1d`, `#2a2827`, Beton `#59524f` |
| Details (Stahlsilber) | `#b3aca9`, hell `#ddd8d6` |
| Text | `#f7f5f4`, gedämpft `#bdb6b2` |
| Wichtigster Button (Rot der Linien neben SWISS) | `#d0161d`, Hover `#b31217` |

Schrift ist durchgehend Arial; als Ersatz dienen Liberation Sans, Arimo und Helvetica. Die schräge Schnittkante zwischen G und T kehrt als Detail wieder: abgeschrägte Ecken an Buttons, Menüknopf und Materialansicht, Schnittmarken vor den Leistungen, eine Schnittlinie durch den Einstiegsbereich und der Strich im Zeichen G/T der Kopfzeile. Der Winkel entspricht dem Strich im Emblem (27,4°).

## Inhalte

Verwendet sind nur Angaben aus der Instagram-Bio und dem Flyer; die Seite Wer wir sind fasst sie zusammen, die Beschreibung des Zeichens folgt dem Logo selbst. Aus der Bio stammen Name, «Beton ist unser Element.», die drei Leistungen, «Präzision im Handwerk» (in der Bio «Präzision in Handwerk»; die korrigierte Form ist bestätigt), die E-Mail-Adresse und der Instagram-Name. Inhaber, Adresse und Rechtsform stammen aus den Angaben für das Impressum; der Standort steht auch im Steckbrief der Seite Wer wir sind. Aus dem Flyer stammen die sieben Unterkategorien mit ihren Kurzbeschreibungen (linke Spalte), die sechs Arbeiten von «Montage & Renovation» mit ihren Kurzbeschreibungen (rechte Spalte) und der Leitsatz «Präzision am Beton.» auf der Seite Dienstleistungen. Alle Bilder ausser dem Logo und den daraus abgeleiteten Icons sind eigens erstellt (siehe `tools/`), auch die dreizehn Symbole der Unterkategorien und Arbeiten und die Wand im Materialbeispiel Montage & Renovation. Telefonnummer, Gründungsjahr, weitere Namen, Referenzen, Preise oder Fristen sind nicht angegeben, weil sie nicht bestätigt sind. Die Seite Referenzen enthält deshalb noch keine Projekte.

## Durchgeführte Prüfungen

Geprüft in Chromium (Playwright) auf 390 × 664 px mit Touch-Emulation, ergänzt um Laptop (1440 × 900, 1366 × 657), grosse Bildschirme (1920 × 1080, 2560 × 1300) und Tablet (820 × 1180, 744 × 1133, 1024 × 768):

- Logoanimation auf dem Handy: Reihenfolge und Zeiten wie oben, Gesamtdauer 1,8 s, Zittern höchstens 1,86 px während rund 140 ms. Danach steht das statische Bild ohne Transformation und Filter. Mit «Bewegung reduzieren» erscheint sofort das fertige Logo.
- Einstiegsanimation auf dem Handy nach dem Umbau der Kopfzeile (Zeichen G/T, Menüknopf mit drei Strichen), dem neuen Abschnitt Montage & Renovation und zuletzt nach Drehung beim Antippen, neuer Fusszeile und den rechtlichen Seiten unverändert, 5 von 5 Prüfpunkten bestanden: Verglichen mit dem Stand davor haben alle 18 Animationen identische Zeiten und Werte, 18 Zwischenbilder sind unterhalb der Kopfzeile pixelgleich (390 × 844, doppelte Auflösung), die Kopfzeile ist gleich hoch (57 px). Beim Entfernen der Flagge war zuvor geprüft worden, dass nur deren Animation entfällt.
- Neuer Einstieg auf Laptop und Tablet, 36 von 36 Prüfpunkten bestanden: Logo zuerst allein, waagrecht in der Mitte und auf der Höhe seines Platzes; 5 Umdrehungen pro Sekunde mit verwischten Zähnen; bis 2 s keine Schrift; nach 2,5 s Stillstand mit scharfen Zähnen; Aufbau der Schrift identisch zum Handy, nur 1,72 s später; Vertiefung entsteht erst beim Aufprall; Gleiten nach rechts mit genauer Landung am Platz; die Höhe des Logos bleibt vom Anfang bis zum Ende gleich (alle 100 bis 200 ms gemessen, Abweichung unter 0,5 px bei 1440 × 900, 1366 × 657, 1920 × 1080, 2560 × 1300 und den Tablets 820 × 1180, 744 × 1133 und 1024 × 768; vorher stieg oder sank es je nach Fenster um 4,5 bis 31 px); Logo und Überschrift überdecken sich nie; Endzustand identisch zur Seite ohne Animation; Überspringen per Taste, Mausrad und Klick; zweiter Aufruf, Bewegungsreduktion, Direktlink, Öffnen im Hintergrund, Seite ohne Skript und gesperrter Sitzungsspeicher; zwei Spalten mit einzeiligen Leistungen auf allen Tablet- und Laptopgrössen oben; Handy quer bleibt beim bisherigen Ablauf.
- Drehung beim Darüberfahren, 22 von 22 Prüfpunkten bestanden: startet sofort, aber nicht in den Ecken ausserhalb des runden Logos; 5 Umdrehungen pro Sekunde mit verwischten Zähnen; Mitte und Schrift bleiben pixelgleich stehen; dreht weiter, solange die Maus auf dem Logo liegt; bremst ohne Sprung in der Drehzahl in 1,1 bis 1,8 s ab und hält genau in der Ausgangslage, danach ist das Logo pixelgleich wie vorher; kurzes Darüberfahren und Zurückkehren während des Auslaufs; keine Drehung bei Bewegungsreduktion und während des Einstiegs; auf Handy und Tablet mit Touch kein Darüberfahren. Zusätzlich in einer Vorschau-Datei mit eingebetteten Bildern geprüft.
- Drehung beim Antippen, 24 von 24 Prüfpunkten bestanden (390 × 844 und Tablet mit Touch): startet rund 50 ms nach dem Tippen, erreicht 5 Umdrehungen pro Sekunde und steht nach rund 2,1 s genau in der Ausgangslage, danach pixelgleich wie vorher, Mitte unverändert; erneutes Tippen während des Abbremsens lässt die Krone wieder hochlaufen; Wischen über das Logo scrollt die Seite ohne Drehung; keine Drehung bei «Bewegung reduzieren»; während des Einstiegs auf dem Handy keine Drehung, der Einstieg läuft weiter; auf dem Tablet beendet ein Tippen den Einstieg ohne Drehung, danach dreht Tippen die Krone; Hinweise auf der Seite Wer wir sind für Handy, Laptop und «Bewegung reduzieren»; ein Mausklick stört das Darüberfahren nicht; keine Konsolenfehler. Auch in der Vorschau-Datei geprüft.
- Aufklappbare Leistungen im Einstieg, 25 von 25 Prüfpunkten bestanden: weiches Auf- und Zuklappen per Tippen, Enter und Leertaste, jeweils eine Leistung offen, auch nach schnellem Doppeltippen ein sauberer Endzustand, Unterkategorien vollständig, «… anfragen» und «Materialbeispiel ansehen» funktionieren, Überschrift und Logo bleiben am Desktop ruhig, sofortiges Aufklappen bei Bewegungsreduktion, Aufklappen ohne JavaScript.
- Ablauf auf dem Handy, 30 von 30 Prüfpunkten bestanden: Button vor dem Logo und im ersten Bildschirm; Bedienung während der Animation; Leistungswahl per Tippen und per Tastatur; Regler per Ziehen, Tippen und Tasten, senkrechtes Wischen scrollt die Seite; Übernahme der Leistung in die Anfrage; Fehlermeldungen bei leeren Feldern; vollständiger Mailentwurf mit Betreff, Leistung, Projektort und Beschreibung; Kopieren der Adresse; sichtbarer Fokus und logische Tab-Reihenfolge.
- Seiten, Menü, Montage & Renovation, Referenzen, Wer wir sind, Impressum und Datenschutzerklärung, 109 von 109 Prüfpunkten bestanden (390 × 844 mit Touch, 768 × 1024, 1440 × 900 und Zwischengrössen):
  - Menü: drei Striche oben rechts, Knopf mindestens 44 × 44 px; öffnet mit Abdunkelung, die Striche werden zum X; das X schliesst wieder und die Striche kehren zurück; schliesst auch per Escape (Fokus zurück auf den Knopf), Tippen auf die Abdunkelung, Wegtabben und breiteres Fenster; schnelles Zu und wieder Auf endet sauber offen; verborgene Links sind nicht per Tab erreichbar; passt auf 390 × 844; Zurück-Taste zeigt die Seite mit geschlossenem Menü; Menü-Button «Projekt anfragen» auf der Startseite.
  - Ohne JavaScript am Laptop: Links in der Kopfzeile, kein Menüknopf. Mit gesperrtem `main.js`: Startseite in der Fassung ohne Skript, die drei Leistungen beschriftet untereinander; am Handy öffnet der Knopf das Menü, Link und Escape schliessen es.
  - Leistung aus der Adresse (auch Kurzform und Umlaut, ebenso `montage` und `renovation`), unbekannte Leistung ohne Wirkung, Adresse danach bereinigt; «Diamanttechnik anfragen» und «Montage & Renovation anfragen» (Startseite und Seite Dienstleistungen) führen zum Formular mit Häkchen.
  - Materialbeispiele auf der Seite Dienstleistungen und Montage & Renovation auf der Startseite warten, spielen beim Sichtbarwerden und erneut per Knopf; die Montage-Szene endet mit gestrichener Wand. Bei «Bewegung reduzieren» keine Bewegung und Endzustand; ohne JavaScript fertiges Bild ohne Wiederholen-Knopf.
  - Seite Dienstleistungen: vierte Karte führt zu Montage & Renovation mit sechs Arbeiten; die Fusszeile aller Seiten verlinkt Montage & Renovation.
  - Sprünge aus Übersicht und Fusszeile landen mit dem Titel sichtbar unter der Kopfzeile.
  - «Adresse kopieren» auf Startseite und Unterseiten.
  - Referenzen ohne Projekte: Hinweis sichtbar, Filter verborgen. Mit Testprojekten, die nur im Test eingesetzt und nicht in der Seite gespeichert sind: Zahlen pro Leistung, Filter mit Einblenden, Direktlink, Filter verborgen bei nur einer Leistung, eine bis drei Spalten; Bildansicht mit Pfeiltasten, Wischen mit Maus und Finger, Klick aufs Bild lässt sie offen, Klick daneben, Knopf und Escape schliessen, Fokus zurück, Seite gesperrt solange offen; bei «Bewegung reduzieren» ohne Bewegung.
  - Fusszeile ohne Überlappung bei 390, 800 und 1440 px, auf allen sechs Seiten mit den Links Impressum und Datenschutz (mindestens 44 px hoch, aktuelle Seite markiert).
  - Wer wir sind: Inhalt nur aus bestätigten Angaben (Steckbrief, Links, vier Karten mit Herkunft), in Kopfzeile, Menü und Fusszeile als aktuelle Seite markiert; eine, zwei und vier Spalten; die E-Mail-Adresse bricht höchstens nach dem @; Steckbrief mit Standort; die Bohrkrone dreht beim Darüberfahren und beim Antippen und hält wieder an, nicht bei «Bewegung reduzieren»; der Hinweis nennt am Handy das Antippen, am Laptop die Maus; ohne JavaScript alles sichtbar.
  - Impressum: Anbieter mit Inhaber und Adresse, Kontakt, Rechtsform. Datenschutzerklärung: 15 nummerierte Abschnitte, Inhaltsverzeichnis springt zum Abschnitt unter der Kopfzeile, Widerspruchsrecht hervorgehoben, Stand angegeben, keine übersprungene Überschriftenebene, durchgehend ss statt Eszett, genau zwei Platzhalter; Titel bei 390 px einzeilig; beide Seiten ohne JavaScript lesbar, ohne Überlauf und ohne Konsolenfehler.
  - Domain: kanonische Adresse, `og:url` und Vorschaubild auf jeder Seite, `robots.txt`, `sitemap.xml` mit sechs Adressen, Vorschaubild 1200 × 630 px; Instagram-Links ohne Referrer; keine Ressourcen von fremden Servern, keine Cookies; der Hinweis im Formular führt zum Abschnitt «Anfrage» der Datenschutzerklärung.
  - Kopfzeile bei 720, 768 und 959 px: vier Einträge einzeilig neben der Marke, auf allen Seiten.
- Links, Sprungziele, ARIA-Verweise, Symbole und Dateipfade aller sechs Seiten automatisch abgeglichen (440 Verweise, dazu CSS und `main.js`): keine Fehler.
- Waagrechter Überlauf: alle sechs Seiten von 320 bis 1600 px Breite in Schritten von 10 px gemessen (774 Messungen), kein Überlauf. Dabei gefunden und behoben: Der Titel «Diamanttechnik» ragte bei 960 bis 990 px über den Rand, die Beschriftung «Anfrage im E-Mail-Programm öffnen» unter 350 px.
- Direkt vom Computer geöffnet (`file://`, ohne Server), 12 von 12 Aufrufen ohne Fehler: alle sechs Seiten bei 390 und 1440 px ohne Konsolenfehler, alle Bilder geladen, alle Seitenlinks gültig, kein Überlauf. Die Schrift im Logo baut sich beim Einstieg zu denselben Zeitpunkten auf wie über einen Server (Bilder im Abstand von 150 ms verglichen). Vorher blockierte der Browser dort die fünf Maskenbilder, und dem Logo fehlte während des Einstiegs die Schrift. Nach dem Einbetten der Masken ist der Einstieg auf dem Handy gegenüber dem Stand davor Bild für Bild gleich (18 Zeitpunkte, 5 von 5 Prüfpunkten).
- Wandbilder: `tools/06_wand_texturen.py` erzeugt dieselben vier Dateien Byte für Byte.
- Kein waagrechtes Scrollen, keine Konsolenfehler, Darstellung ohne JavaScript.

Nicht geprüft: echte Geräte (iPhone mit Safari, Android mit Chrome), Firefox und Safari als Browser, das tatsächliche Öffnen eines E-Mail-Programms (geprüft ist der erzeugte Mailto-Link) und die Website unter der endgültigen Domain (HTTPS, Weiterleitung von concretoswiss.com, Vorschau beim Teilen eines Links).

## Offene Punkte vor der Veröffentlichung

- **Hosting-Anbieter:** In der Datenschutzerklärung die zwei rot umrandeten Platzhalter ersetzen (Name, Sitz und Serverstandort des Anbieters; bei Servern ausserhalb der Schweiz Land und Garantie). Beim Anbieter klären, wie lange er Server-Logdateien aufbewahrt und ob er selbst Cookies setzt, und HTTPS (TLS-Zertifikat) einschalten; das Kopieren in die Zwischenablage nutzt dort die moderne Schnittstelle, ohne HTTPS greift ein Ersatzweg. Die Domains verwenden Nameserver von Infomaniak; ob die Website auch dort liegt, ist nicht bestätigt.
- **Inhaber:** Das Impressum nennt «Inhaber: Gennaro Esposito», abgeleitet aus der Adresse «Gennaro Esposito, Hauptstrasse 3, 6222 Gunzwil». Bitte bestätigen.
- **Firmenname und Handelsregister:** Ist die Einzelfirma im Handelsregister eingetragen, muss die Website den eingetragenen Namen genau so verwenden (Art. 954a OR), und UID sowie allenfalls MWST-Nummer gehören ins Impressum (Kommentar in `impressum.html`). Eintragen lassen muss sich eine Einzelfirma ab 100 000 Franken Umsatz im Jahr (Art. 931 OR). Die Firma eines Einzelunternehmens muss den Familiennamen des Inhabers enthalten, und Zusätze dürfen kein Gesellschaftsverhältnis andeuten (Art. 945 OR); «T&G» kann auf mehrere Beteiligte hindeuten. Bitte mit dem Handelsregisteramt des Kantons Luzern klären.
- **concretoswiss.com:** beim Anbieter dauerhaft (301) auf `https://concretoswiss.ch` weiterleiten.
- **E-Mail-Adresse (freiwillig):** Anfragen gehen an eine Gmail-Adresse, also an Google. Eine Adresse unter der eigenen Domain (zum Beispiel `info@concretoswiss.ch`) würde diese Bekanntgabe vermeiden; dann Website, Abschnitte 6 und 9 der Datenschutzerklärung und `mailto`-Links anpassen.
- **Rechtliche Prüfung:** Impressum und Datenschutzerklärung sind sorgfältig nach DSG, DSV, DSGVO, UWG und OR erstellt, ersetzen aber keine Rechtsberatung. Vor der Veröffentlichung von einer Fachperson prüfen lassen, dabei auch die Empfänger in Abschnitt 8 (zum Beispiel Treuhand, beigezogene Firmen) mit den tatsächlichen Abläufen abgleichen.
- **Zuordnung der Unterkategorien:** Der Flyer gruppiert nach «Betontechnik, Rückbau, Sanierung», die Website nach den drei Leistungen aus der Bio. Betonsanierung sowie Schleifen & Bearbeiten stehen deshalb unter Betonkosmetik. Bitte bestätigen oder umstellen.
- **Montage & Renovation:** Die sechs Arbeiten und ihre Kurzbeschreibungen stammen wörtlich aus dem Flyer; der Einleitungssatz «Neben den Arbeiten am Beton übernehmen wir auch …» fasst sie zusammen. Der Abschnitt steht nach «Was braucht Ihr Projekt?» und auf der Seite Dienstleistungen, nicht im Einstieg. Bitte bestätigen, ob das so passt oder ob Montage & Renovation auch im Einstieg erscheinen soll.
- **Wer wir sind:** Die Seite zeigt nur bestätigte Angaben. Für eine persönlichere Seite fehlen: Personen mit Rollen und allenfalls Fotos, wofür T und G stehen, seit wann es die Firma gibt und in welcher Region sie arbeitet. Bitte ausserdem bestätigen, dass die Beschreibung des Zeichens (Diamantbohrkrone mit G und T) so stimmt.
- **Leistungstexte:** Die Einleitungen «Passt, wenn …» beschreiben allgemein, wofür die Leistung passt. Bitte prüfen, ob sie zum tatsächlichen Angebot passen.
- **Leitsatz:** Der Flyer schliesst mit «Präzision am Beton.». Er steht jetzt als Titel der Seite Dienstleistungen; die Startseite zeigt weiterhin «Präzision im Handwerk» aus der Bio. Bitte bestätigen.
- **Referenzen:** Für die Seite Referenzen braucht es echte Projekte mit Bildern, Ort, Leistung und kurzem Text sowie das Einverständnis der Auftraggeber. Bis dahin steht dort «Projektbeispiele folgen.» (Vorlage oben unter «Referenzen ergänzen»).
- **Rot** markiert den Button «Projekt anfragen» im Einstieg und den Button, der den Mailentwurf öffnet. Beide gehören zur Hauptaktion Projektanfrage. Soll Rot nur einmal vorkommen, lässt sich der zweite Button auf Stahlsilber umstellen.
