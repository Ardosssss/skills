# T&G ConcretoSwiss – Website

Statische, für Mobilgeräte optimierte Website für T&G ConcretoSwiss mit den Leistungen Rückbau, Diamanttechnik und Betonkosmetik, dazu Montage und Renovation. Sie hat vier Seiten (Start, Dienstleistungen, Referenzen, Wer wir sind) und besteht nur aus HTML, CSS und JavaScript. Es gibt keine Abhängigkeiten, keinen Build-Schritt und keine externen Dienste. Jeder Webspace für statische Dateien genügt.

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
assets/css/styles.css    Farben, Layout, Zustände der Animationen, Bildmasken des Logos (alle Seiten)
assets/js/main.js        Menü, Logoanimation, Leistungswahl, Materialansicht, Anfrage, Referenzen (alle Seiten)
assets/img/              Emblem, Beton- und Wandtexturen
assets/icons/            Favicon und App-Icons
logo/                    freigestelltes Emblem als transparentes PNG (1216 × 1216 px), ohne und mit Flagge
tools/                   Skripte, mit denen Emblem, Masken, Beton- und Wandtexturen entstanden sind
```

## Seiten und Navigation

| Seite | Inhalt |
| --- | --- |
| Start (`index.html`) | Einstieg mit Logoanimation, «Was braucht Ihr Projekt?», Montage & Renovation, Anfrage |
| Dienstleistungen (`dienstleistungen.html`) | Alle Leistungen mit Unterkategorien, Materialbeispiel und den Angaben, die eine Anfrage erleichtern |
| Referenzen (`referenzen.html`) | Ausgeführte Projekte, nach Leistung filterbar. Solange keine eingetragen sind, steht dort «Projektbeispiele folgen.» |
| Wer wir sind (`wer-wir-sind.html`) | Steckbrief mit den bestätigten Angaben, «Worauf wir achten» im Wortlaut des Flyers, das Zeichen mit Drehung beim Darüberfahren, Anfrage |

- **Kopfzeile:** Links stehen das Emblem, das Zeichen G/T und «ConcretoSwiss». G/T ist wie im Logo gesetzt, untereinander wie ein Bruch: G oben links, T unten rechts, dazwischen ein schräger Strich im Silber des Emblems. Screenreader lesen weiterhin «T&G ConcretoSwiss, Startseite».
- **Menü am Handy (unter 720 px):** Oben rechts steht ein Knopf mit drei Strichen. Er öffnet das Menü unter der Kopfzeile und wird dabei zum X, mit dem es wieder schliesst. Das Menü enthält Start, Dienstleistungen, Referenzen, Wer wir sind, den roten Button «Projekt anfragen» und die E-Mail-Adresse. Es schliesst auch per Escape (Fokus zurück auf den Knopf), Tippen auf die abgedunkelte Seite, Wahl eines Links, Wegtabben und breiteres Fenster. Ab 720 px stehen Dienstleistungen, Referenzen, Wer wir sind und «Anfrage» direkt in der Kopfzeile, bis 959 px etwas enger gesetzt, damit alle vier neben der Marke Platz haben; zur Startseite führt das Logo. Die aktuelle Seite ist markiert.
- **Menü ohne Skript:** Das Menü ist ein HTML-Element `details`, der Knopf dessen `summary`. Es öffnet und schliesst deshalb auch, wenn `main.js` nicht lädt; Escape und die Wahl eines Links schliessen es dann über das kleine Skript im Kopf der Seite. Nur Abdunkelung und Ausblenden beim Schliessen fehlen. Ganz ohne JavaScript bedient man es über den Knopf.
- **Fusszeile** auf allen Seiten: Seiten, Leistungen (Sprung zum jeweiligen Abschnitt der Seite Dienstleistungen) und Kontakt.
- **Leistung in der Adresse:** `index.html?leistung=diamanttechnik#anfrage` öffnet die Anfrage mit vorgewählter Leistung. `referenzen.html?leistung=diamanttechnik` zeigt nur die Projekte dieser Leistung. Möglich sind `rueckbau`, `diamanttechnik`, `betonkosmetik` und `montage` (auch `diamant`, `kosmetik`, `renovation` und `montage-renovation`).
- **Seitenwechsel** blenden in Browsern, die das können, kurz über (CSS `@view-transition`, 180 ms), nicht bei «Bewegung reduzieren».
- Kopfzeile und Fusszeile stehen in allen vier Dateien. Eine Änderung daran bitte in allen vieren gleich vornehmen.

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

Die Seite verwendet nur bestätigte Angaben. Wer hinter T&G ConcretoSwiss steht, wofür T und G stehen, seit wann und wo die Firma arbeitet, ist nicht bestätigt und deshalb nicht angegeben.

- **Oben:** «Präzision im Handwerk.» aus der Bio, ein Satz zu den Arbeiten aus Bio und Flyer und ein Steckbrief: Firma, Leitsatz «Beton ist unser Element.», Arbeiten (Links zu den vier Leistungen auf der Seite Dienstleistungen), E-Mail und Instagram.
- **Worauf wir achten:** vier Karten, deren Sätze die Kurzbeschreibungen des Flyers wörtlich aufnehmen: Kernbohrungen «präzise, sauber und massgenau», Rückbau & Demontage «kontrolliert, sicher und effizient», Betontrennen «erschütterungsarm», Schleifen & Bearbeiten «ebene, saubere und strapazierfähige Oberflächen». Unter jeder Karte steht die Leistung, aus der der Satz stammt. Am Handy eine Spalte, ab 640 px zwei, ab 1100 px vier.
- **Unser Zeichen:** das Emblem mit einer kurzen Beschreibung (Diamantbohrkrone, G und T mit schrägem Schnitt, darunter CONCRETO SWISS). Mit der Maus dreht sich die Bohrkrone wie im Einstieg der Startseite (siehe «Drehung beim Darüberfahren»). Der Hinweis darauf erscheint nur mit Maus, mit JavaScript und ohne «Bewegung reduzieren».
- **Unten:** «Drei Angaben genügen.» wie auf den anderen Unterseiten.

### Angaben ergänzen

Sobald weitere Angaben bestätigt sind, kommen sie als Zeilen in den Steckbrief (`<dl class="profile__list">` in `wer-wir-sind.html`), zum Beispiel:

```html
<div class="profile__row">
  <dt>Sitz</dt>
  <dd>Ort</dd>
</div>
```

Für ein Team mit Namen, Rollen und Fotos eignet sich ein eigener Abschnitt nach «Worauf wir achten». Fotos nur mit Einverständnis der abgebildeten Personen verwenden.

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

Die Ebenen sind keine Nachzeichnungen. Jede Ebene zeigt das Originalemblem durch eine eigene Bildmaske (als Daten in `styles.css`, siehe oben). G, Strich und T sehen deshalb exakt wie im Original aus. Die Betonmitte ohne Schrift (`emblem-core.webp`) ist nur während der Animation sichtbar. Für die schnelle Drehung gibt es zusätzlich den Ring mit Bewegungsunschärfe (`emblem-ring-blur.webp`, über 30° gemittelt, also über einen Zahn). Er wird nur auf Laptop und Tablet sowie für die Drehung mit der Maus geladen.

Die Schweizer Flagge unter SWISS ist aus dem Logo entfernt, auf der Website, in den Icons und in `logo/concretoswiss-emblem-freigestellt.png`. An ihrer Stelle setzen sich Beton und Geröll aus der Umgebung fort (Schritt 05 in `tools/`). Die Fassung mit Flagge liegt unverändert als `logo/concretoswiss-emblem-freigestellt-mit-flagge.png` daneben.

### Drehung beim Darüberfahren

Liegt die Maus auf dem Logo im Einstieg, dreht sich die Bohrkrone so schnell wie in der Animation (5 Umdrehungen pro Sekunde, mit Bewegungsunschärfe). Die Schrift bleibt dabei stehen.

- Die Krone läuft in 0,6 s hoch und dreht weiter, solange die Maus auf dem Logo liegt.
- Beim Verlassen bremst sie in 1,1 bis 1,7 s weich ab und hält genau in der Ausgangslage, damit Licht und Zähne wieder zum Bild passen. Auch kurzes Darüberfahren löst einen ganzen Lauf aus.
- Kehrt die Maus während des Abbremsens zurück, läuft die Krone aus der aktuellen Drehzahl wieder hoch.
- Nur mit Maus oder Trackpad. Auf Handy und Tablet ohne Maus gibt es kein Darüberfahren, dort bleibt alles wie bisher.
- Während der Einstiegsanimation und bei «Bewegung reduzieren» dreht sich nichts.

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

Verwendet sind nur Angaben aus der Instagram-Bio und dem Flyer; die Seite Wer wir sind fasst sie zusammen, die Beschreibung des Zeichens folgt dem Logo selbst. Aus der Bio stammen Name, «Beton ist unser Element.», die drei Leistungen, «Präzision im Handwerk», die E-Mail-Adresse und der Instagram-Name. Aus dem Flyer stammen die sieben Unterkategorien mit ihren Kurzbeschreibungen (linke Spalte), die sechs Arbeiten von «Montage & Renovation» mit ihren Kurzbeschreibungen (rechte Spalte) und der Leitsatz «Präzision am Beton.» auf der Seite Dienstleistungen. Alle Bilder ausser dem Logo und den daraus abgeleiteten Icons sind eigens erstellt (siehe `tools/`), auch die dreizehn Symbole der Unterkategorien und Arbeiten und die Wand im Materialbeispiel Montage & Renovation. Adresse, Telefonnummer, Gründungsjahr, Namen, Referenzen, Preise oder Fristen sind nicht angegeben, weil sie nicht bestätigt sind. Die Seite Referenzen enthält deshalb noch keine Projekte.

## Durchgeführte Prüfungen

Geprüft in Chromium (Playwright) auf 390 × 664 px mit Touch-Emulation, ergänzt um Laptop (1440 × 900, 1366 × 657), grosse Bildschirme (1920 × 1080, 2560 × 1300) und Tablet (820 × 1180, 744 × 1133, 1024 × 768):

- Logoanimation auf dem Handy: Reihenfolge und Zeiten wie oben, Gesamtdauer 1,8 s, Zittern höchstens 1,86 px während rund 140 ms. Danach steht das statische Bild ohne Transformation und Filter. Mit «Bewegung reduzieren» erscheint sofort das fertige Logo.
- Einstiegsanimation auf dem Handy nach dem Umbau der Kopfzeile (Zeichen G/T, Menüknopf mit drei Strichen) und dem neuen Abschnitt Montage & Renovation unverändert, 5 von 5 Prüfpunkten bestanden: Verglichen mit dem Stand davor haben alle 18 Animationen identische Zeiten und Werte, 18 Zwischenbilder sind unterhalb der Kopfzeile pixelgleich (390 × 844, doppelte Auflösung), die Kopfzeile ist gleich hoch (57 px). Beim Entfernen der Flagge war zuvor geprüft worden, dass nur deren Animation entfällt.
- Neuer Einstieg auf Laptop und Tablet, 36 von 36 Prüfpunkten bestanden: Logo zuerst allein, waagrecht in der Mitte und auf der Höhe seines Platzes; 5 Umdrehungen pro Sekunde mit verwischten Zähnen; bis 2 s keine Schrift; nach 2,5 s Stillstand mit scharfen Zähnen; Aufbau der Schrift identisch zum Handy, nur 1,72 s später; Vertiefung entsteht erst beim Aufprall; Gleiten nach rechts mit genauer Landung am Platz; die Höhe des Logos bleibt vom Anfang bis zum Ende gleich (alle 100 bis 200 ms gemessen, Abweichung unter 0,5 px bei 1440 × 900, 1366 × 657, 1920 × 1080, 2560 × 1300 und den Tablets 820 × 1180, 744 × 1133 und 1024 × 768; vorher stieg oder sank es je nach Fenster um 4,5 bis 31 px); Logo und Überschrift überdecken sich nie; Endzustand identisch zur Seite ohne Animation; Überspringen per Taste, Mausrad und Klick; zweiter Aufruf, Bewegungsreduktion, Direktlink, Öffnen im Hintergrund, Seite ohne Skript und gesperrter Sitzungsspeicher; zwei Spalten mit einzeiligen Leistungen auf allen Tablet- und Laptopgrössen oben; Handy quer bleibt beim bisherigen Ablauf.
- Drehung beim Darüberfahren, 22 von 22 Prüfpunkten bestanden: startet sofort, aber nicht in den Ecken ausserhalb des runden Logos; 5 Umdrehungen pro Sekunde mit verwischten Zähnen; Mitte und Schrift bleiben pixelgleich stehen; dreht weiter, solange die Maus auf dem Logo liegt; bremst ohne Sprung in der Drehzahl in 1,1 bis 1,8 s ab und hält genau in der Ausgangslage, danach ist das Logo pixelgleich wie vorher; kurzes Darüberfahren und Zurückkehren während des Auslaufs; keine Drehung bei Bewegungsreduktion, während des Einstiegs und auf Handy und Tablet mit Touch. Zusätzlich in einer Vorschau-Datei mit eingebetteten Bildern geprüft.
- Aufklappbare Leistungen im Einstieg, 25 von 25 Prüfpunkten bestanden: weiches Auf- und Zuklappen per Tippen, Enter und Leertaste, jeweils eine Leistung offen, auch nach schnellem Doppeltippen ein sauberer Endzustand, Unterkategorien vollständig, «… anfragen» und «Materialbeispiel ansehen» funktionieren, Überschrift und Logo bleiben am Desktop ruhig, sofortiges Aufklappen bei Bewegungsreduktion, Aufklappen ohne JavaScript.
- Ablauf auf dem Handy, 30 von 30 Prüfpunkten bestanden: Button vor dem Logo und im ersten Bildschirm; Bedienung während der Animation; Leistungswahl per Tippen und per Tastatur; Regler per Ziehen, Tippen und Tasten, senkrechtes Wischen scrollt die Seite; Übernahme der Leistung in die Anfrage; Fehlermeldungen bei leeren Feldern; vollständiger Mailentwurf mit Betreff, Leistung, Projektort und Beschreibung; Kopieren der Adresse; sichtbarer Fokus und logische Tab-Reihenfolge.
- Seiten, Menü, Montage & Renovation, Referenzen und Wer wir sind, 92 von 92 Prüfpunkten bestanden (390 × 844 mit Touch, 768 × 1024, 1440 × 900 und Zwischengrössen):
  - Menü: drei Striche oben rechts, Knopf mindestens 44 × 44 px; öffnet mit Abdunkelung, die Striche werden zum X; das X schliesst wieder und die Striche kehren zurück; schliesst auch per Escape (Fokus zurück auf den Knopf), Tippen auf die Abdunkelung, Wegtabben und breiteres Fenster; schnelles Zu und wieder Auf endet sauber offen; verborgene Links sind nicht per Tab erreichbar; passt auf 390 × 844; Zurück-Taste zeigt die Seite mit geschlossenem Menü; Menü-Button «Projekt anfragen» auf der Startseite.
  - Ohne JavaScript am Laptop: Links in der Kopfzeile, kein Menüknopf. Mit gesperrtem `main.js`: Startseite in der Fassung ohne Skript, die drei Leistungen beschriftet untereinander; am Handy öffnet der Knopf das Menü, Link und Escape schliessen es.
  - Leistung aus der Adresse (auch Kurzform und Umlaut, ebenso `montage` und `renovation`), unbekannte Leistung ohne Wirkung, Adresse danach bereinigt; «Diamanttechnik anfragen» und «Montage & Renovation anfragen» (Startseite und Seite Dienstleistungen) führen zum Formular mit Häkchen.
  - Materialbeispiele auf der Seite Dienstleistungen und Montage & Renovation auf der Startseite warten, spielen beim Sichtbarwerden und erneut per Knopf; die Montage-Szene endet mit gestrichener Wand. Bei «Bewegung reduzieren» keine Bewegung und Endzustand; ohne JavaScript fertiges Bild ohne Wiederholen-Knopf.
  - Seite Dienstleistungen: vierte Karte führt zu Montage & Renovation mit sechs Arbeiten; die Fusszeile aller Seiten verlinkt Montage & Renovation.
  - Sprünge aus Übersicht und Fusszeile landen mit dem Titel sichtbar unter der Kopfzeile.
  - «Adresse kopieren» auf Startseite und Unterseiten.
  - Referenzen ohne Projekte: Hinweis sichtbar, Filter verborgen. Mit Testprojekten, die nur im Test eingesetzt und nicht in der Seite gespeichert sind: Zahlen pro Leistung, Filter mit Einblenden, Direktlink, Filter verborgen bei nur einer Leistung, eine bis drei Spalten; Bildansicht mit Pfeiltasten, Wischen mit Maus und Finger, Klick aufs Bild lässt sie offen, Klick daneben, Knopf und Escape schliessen, Fokus zurück, Seite gesperrt solange offen; bei «Bewegung reduzieren» ohne Bewegung.
  - Fusszeile ohne Überlappung bei 390, 800 und 1440 px.
  - Wer wir sind: Inhalt nur aus bestätigten Angaben (Steckbrief, Links, vier Karten mit Herkunft), in Kopfzeile, Menü und Fusszeile als aktuelle Seite markiert; eine, zwei und vier Spalten; die E-Mail-Adresse bricht höchstens nach dem @; die Bohrkrone dreht mit der Maus und hält wieder an, nicht beim Antippen und nicht bei «Bewegung reduzieren»; Hinweis nur mit Maus; ohne JavaScript alles sichtbar.
  - Kopfzeile bei 720, 768 und 959 px: vier Einträge einzeilig neben der Marke, auf allen Seiten.
- Links, Sprungziele, ARIA-Verweise, Symbole und Dateipfade aller vier Seiten automatisch abgeglichen (317 Verweise, dazu CSS und `main.js`): keine Fehler.
- Waagrechter Überlauf: alle vier Seiten von 320 bis 1600 px Breite in Schritten von 10 px gemessen (516 Messungen), kein Überlauf. Dabei gefunden und behoben: Der Titel «Diamanttechnik» ragte bei 960 bis 990 px über den Rand, die Beschriftung «Anfrage im E-Mail-Programm öffnen» unter 350 px.
- Direkt vom Computer geöffnet (`file://`, ohne Server), 8 von 8 Aufrufen ohne Fehler: alle vier Seiten bei 390 und 1440 px ohne Konsolenfehler, alle Bilder geladen, alle Seitenlinks gültig, kein Überlauf. Die Schrift im Logo baut sich beim Einstieg zu denselben Zeitpunkten auf wie über einen Server (Bilder im Abstand von 150 ms verglichen). Vorher blockierte der Browser dort die fünf Maskenbilder, und dem Logo fehlte während des Einstiegs die Schrift. Nach dem Einbetten der Masken ist der Einstieg auf dem Handy gegenüber dem Stand davor Bild für Bild gleich (18 Zeitpunkte, 5 von 5 Prüfpunkten).
- Wandbilder: `tools/06_wand_texturen.py` erzeugt dieselben vier Dateien Byte für Byte.
- Kein waagrechtes Scrollen, keine Konsolenfehler, Darstellung ohne JavaScript.

Nicht geprüft: echte Geräte (iPhone mit Safari, Android mit Chrome), Firefox und Safari als Browser sowie das tatsächliche Öffnen eines E-Mail-Programms (geprüft ist der erzeugte Mailto-Link).

## Offene Punkte vor der Veröffentlichung

- **Impressum und Datenschutzerklärung** fehlen noch, weil dafür bestätigte Angaben nötig sind (vollständiger Firmenname, Rechtsform, Adresse, allenfalls UID). Beides sollte vor der Veröffentlichung ergänzt werden.
- **«Präzision im Handwerk»:** In der Bio steht «Präzision in Handwerk». Auf der Website ist die sprachlich korrigierte Form verwendet, auf der Startseite und als Titel der Seite Wer wir sind; bitte bestätigen.
- **Zuordnung der Unterkategorien:** Der Flyer gruppiert nach «Betontechnik, Rückbau, Sanierung», die Website nach den drei Leistungen aus der Bio. Betonsanierung sowie Schleifen & Bearbeiten stehen deshalb unter Betonkosmetik. Bitte bestätigen oder umstellen.
- **Montage & Renovation:** Die sechs Arbeiten und ihre Kurzbeschreibungen stammen wörtlich aus dem Flyer; der Einleitungssatz «Neben den Arbeiten am Beton übernehmen wir auch …» fasst sie zusammen. Der Abschnitt steht nach «Was braucht Ihr Projekt?» und auf der Seite Dienstleistungen, nicht im Einstieg. Bitte bestätigen, ob das so passt oder ob Montage & Renovation auch im Einstieg erscheinen soll.
- **Wer wir sind:** Die Seite zeigt nur bestätigte Angaben. Für eine persönlichere Seite fehlen: wer hinter T&G ConcretoSwiss steht (Namen, Rollen, allenfalls Fotos), wofür T und G stehen, seit wann es die Firma gibt und in welcher Region sie arbeitet. Bitte ausserdem bestätigen, dass die Beschreibung des Zeichens (Diamantbohrkrone mit G und T) so stimmt.
- **Leistungstexte:** Die Einleitungen «Passt, wenn …» beschreiben allgemein, wofür die Leistung passt. Bitte prüfen, ob sie zum tatsächlichen Angebot passen.
- **Leitsatz:** Der Flyer schliesst mit «Präzision am Beton.». Er steht jetzt als Titel der Seite Dienstleistungen; die Startseite zeigt weiterhin «Präzision im Handwerk» aus der Bio. Bitte bestätigen.
- **Referenzen:** Für die Seite Referenzen braucht es echte Projekte mit Bildern, Ort, Leistung und kurzem Text sowie das Einverständnis der Auftraggeber. Bis dahin steht dort «Projektbeispiele folgen.» (Vorlage oben unter «Referenzen ergänzen»).
- **Rot** markiert den Button «Projekt anfragen» im Einstieg und den Button, der den Mailentwurf öffnet. Beide gehören zur Hauptaktion Projektanfrage. Soll Rot nur einmal vorkommen, lässt sich der zweite Button auf Stahlsilber umstellen.
- **Hosting über HTTPS:** Das Kopieren in die Zwischenablage nutzt dort die moderne Schnittstelle; ohne HTTPS greift ein Ersatzweg.
- **Nach dem Aufschalten:** Vorschaubild für geteilte Links (`og:image`) und kanonische Adresse brauchen die endgültige Domain und sind deshalb noch nicht gesetzt.
