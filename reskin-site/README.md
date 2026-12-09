# RE|SKIN – Website-Vorschau

Private Vorschau der Website für RE|SKIN, Studio für Haarentfernung mit Diodenlaser und Tattooentfernung an der Zentralstrasse 10 in Ebikon. Statisch, ohne Build-Schritt und ohne Abhängigkeiten. Nicht veröffentlicht, alle Seiten stehen auf `noindex`.

Ziel: Auf dem Handy ist sofort klar, was RE|SKIN anbietet. Man vergleicht die zwei Behandlungen und fragt mit einem Tippen eine Beratung per WhatsApp an. Der Button öffnet nur WhatsApp. Es gibt kein Formular und keine vorgetäuschte Buchung oder Bestätigung.

## Lokal ansehen

```bash
cd reskin-site
python3 -m http.server 8080
```

Dann <http://localhost:8080> öffnen. Ohne Server: `vorschau-reskin.html` per Doppelklick öffnen. Diese Datei enthält die ganze Startseite. Nach Änderungen an `index.html` oder `assets/` neu erzeugen:

```bash
python3 tools/einzeldatei.py
```

## Aufbau

| Bereich | Inhalt |
| --- | --- |
| Einstieg | H1 «Tattoo- und Laserhaarentfernung in Ebikon», ein Satz, Button «Beratung per WhatsApp», Link «Behandlungen ansehen», Adresse, Vertrauensleiste (V-NISSG-zertifiziert, Kosmetikerin mit Diplom, Google-Bewertungen). Desktop: Text links, Bild rechts. Handy: zuerst Text, dann eigener Bildausschnitt |
| Behandlungen | Wahl «Haarentfernung» / «Tattooentfernung»: Kurzbeschreibung, Preis (zurzeit «auf Anfrage»), Ablauf in drei Schritten, passender WhatsApp-Link |
| Ergebnisse | Hinweis des Studios «Jede Haut ist anders und die Ergebnisse sind individuell.» Platz für ein freigegebenes Vorher-/Nachher-Paar |
| Ablauf | Beratung → Behandlung → Nachpflege |
| FAQ | Termin und Beratung, dann getrennt für Haar- und Tattooentfernung. Wo Fachangaben fehlen, verweisen die Antworten auf die Beratung |
| Studio | Valeria, Zitate aus den eigenen Beiträgen, Platz für Porträt und Studiofoto |
| Standort und Kontakt | Adresse, «Route planen» (öffnet Google Maps erst beim Klick, keine eingebettete Karte), WhatsApp und Instagram |
| `impressum.html`, `datenschutz.html` | Vorlagen: Angaben in [eckigen Klammern] ergänzen und rechtlich prüfen lassen |

## Gestaltung

- **Farben** (Vorschlag aus dem Briefing, keine offizielle CI): Creme `#F6F2EB` als Grund, Sand `#D9CEC0` für ausgewählte Flächen (aktive Behandlung, Bildflächen), Espresso `#241C19` für Text, Taupe `#80665B` sparsam für Striche und Linien. Ergänzt: helles Sand `#E8E0D6` für Bänder, `#554B45` für Sekundärtext.
- **Grün** (nur die Farbwerte aus der Beispielseite, sonst nichts übernommen): Waldgrün `#3E4D42` dort, wo die Beispielseite es zeigt: Hauptbuttons, gewählte Behandlung (Markierung), Symbole der Vertrauensleiste. Hover `#334037`. Blasses Salbei `#C9D1C4`, mit Creme gemischt `#E2E3D9`, für die Hinweise «Offen» in der Vorschau.
- **Kontraste**: Espresso auf Creme 15:1, auf Sand 10.8:1. Creme auf Waldgrün 8:1. `#554B45` auf Sand über 5:1. Taupe auf Creme 4.7:1, auf Sand nur 3.4:1, deshalb dort nur für Linien und grosse Schrift.
- **Schrift**: Cormorant Garamond für Titel (lokal in `assets/fonts/`, SIL Open Font License, keine Verbindung zu Google), Systemschrift für Text und Bedienung. Ziffern in Versalhöhe, damit «10» nicht wie «IO» aussieht.
- **Erkennungselement**: der senkrechte Strich aus RE|SKIN. Er trennt die beiden Behandlungen, markiert Adresse und Bildhinweise und steckt als Fensterpfosten im Lichteinfall der Bildflächen.
- **Bewegung «Licht und Strich»**: Jede Bewegung zeigt einen Wechsel oder einen Ablauf, nichts wiederholt sich, nichts verzögert die Bedienung. Details im Abschnitt «Bewegung» unten.

## Komponenten

Alle Komponenten liegen in `assets/site.css` und `assets/site.js` (ohne Bibliothek, ohne Tracking). Ohne JavaScript bleibt alles nutzbar: Die Behandlungen stehen untereinander, das FAQ klappt nativ auf.

- **Navigation**: Auf Handy und Tablet «Menü» mit `aria-expanded`. Schliesst mit Escape, Klick daneben oder wenn der Fokus das Menü verlässt. Der aktuelle Abschnitt ist mit `aria-current` markiert.
- **Buttons**: `.btn-primary` (Espresso), `.btn-secondary` (Linie), `.link` (unterstrichen). Trefferflächen mindestens 44 px. Auf dem Desktop ist «Beratung per WhatsApp» oben rechts nur eine Linie, damit im ersten Bildschirm eine einzige gefüllte Hauptaktion steht.
- **Behandlungswahl**: Tabs nach dem ARIA-Muster. Pfeiltasten, Pos1 und Ende. Aktiv: dunkler, fett und unterstrichen, also auch ohne Farbe erkennbar. Direktlinks `#haarentfernung` und `#tattooentfernung` öffnen die passende Behandlung.
- **FAQ**: natives `<details>`. Die Höhe wird weich animiert und lässt sich mitten in der Bewegung umkehren.
- **WhatsApp-Knopf auf Handy und Tablet**: erscheint nur, wenn kein anderer WhatsApp-Button im Bild ist (Einstieg, Behandlungsfeld, FAQ-Kopf, Kontakt), und nie über der Fusszeile. Er berücksichtigt die Sicherheitskante des Handys.
- **Bildplatzhalter**: Fläche mit CSS-Licht (`.ph` mit `.scene`) und gut sichtbarer Beschriftung «Bildplatzhalter: …». Gibt sich nie als Foto aus.
- **Vorher/Nachher-Vergleich**: fertig in CSS und JS, aber bewusst nicht eingebaut, solange kein freigegebenes Fotopaar vorliegt (siehe unten).
- **Einblendungen**: Elemente mit `data-reveal` erscheinen einmal, sobald sie ins Bild kommen. Gesteuert über die Klasse `reveal-on`, die der Kopf von `index.html` nur ohne Wunsch nach reduzierter Bewegung setzt.
- **Titel Wort für Wort** (`data-reveal="words"`): Komponente «Masked Reveal» aus dem Katalog von Meng To (MIT, siehe `LIZENZEN.md`), ohne GSAP umgesetzt. `site.js` setzt jedes Wort in eine Maske, Screenreader lesen den ganzen Titel über `aria-label`. Nur für reinen Text ohne Links.

## Bewegung

| Moment | Was passiert | Warum |
| --- | --- | --- |
| Laden (einmal) | Die drei Titelzeilen steigen nacheinander aus ihrer Grundlinie (je 0.9 s, 80 ms versetzt), der Strich im Logo zeichnet sich, Fensterlicht fällt aufs Einstiegsbild (1.8 s) | Erkennungsmoment. Button, Text und Adresse bleiben ruhig und sind sofort bedienbar |
| Abschnittstitel (einmal) | steigen Wort für Wort aus einer Maske (je 0.8 s, 40 ms versetzt) | zeigt, wo ein neuer Abschnitt beginnt |
| Behandlungen | der Strich zwischen «Haarentfernung» und «Tattooentfernung» zeichnet sich | zwei gleichwertige Wege |
| Wechsel der Behandlung | Markierung gleitet zur Wahl, Neues kommt von dieser Seite (0.3 s), Altes geht zur anderen (0.1 s) | räumlicher Zusammenhang. Per Tastatur sofort, ohne Bewegung |
| Ablauf (einmal) | Schritt 1, Linie, Schritt 2, Linie, Schritt 3 erscheinen nacheinander (gut 1 s) | erklärt die Reihenfolge Beratung → Behandlung → Nachpflege |
| Zitate (einmal) | der Strich daneben zeichnet sich | Strich aus RE\|SKIN als Erkennungszeichen |
| Studiobilder (einmal) | Licht fällt wie im Einstieg. Bei echten Fotos: weiche Bildblende | Stimmung, Bezug zum Einstieg |
| FAQ | Höhe öffnet 260 ms, schliesst 200 ms, lässt sich mitten in der Bewegung umkehren | kein Springen der Seite |
| Menü (Handy) | Einträge erscheinen kurz nacheinander (gut 0.1 s), schliessen ohne Staffel | Ordnung beim Öffnen, schnelles Schliessen |
| Buttons | geben beim Antippen leicht nach (0.97) | Rückmeldung sofort beim Drücken |

Regeln: nur `transform`, `opacity` und `clip-path`, keine Bibliothek, keine Diashow, kein Autoplay, kein Scroll-Hijacking. Kein Layout-Sprung (CLS 0). Mit `prefers-reduced-motion` gibt es keine Wege und keine Einblendungen, nur kurze Überblendungen. Ohne JavaScript ist alles sofort sichtbar. Lädt `site.js` nicht, fällt die Seite nach 3 s auf die Fassung ohne JavaScript zurück.

### Echte Fotos einsetzen

Bilder als WebP in `assets/img/` ablegen, Platzhalter-Szene und Beschriftung entfernen.

- **Einstieg**: Das vorbereitete `<picture>` steht als Kommentar in `index.html`. Desktop im Hochformat (etwa 3:4, 1200 und 1600 px breit), Handy und Tablet quer (4:3, 600 und 900 px breit). Nur dieses Bild mit `fetchpriority="high"`, alle anderen mit `loading="lazy"`, immer mit `width` und `height`.
- **Porträt Valeria** 4:5, **Studio** quer. Alt-Text beschreibt, was zu sehen ist.

### Vorher/Nachher-Paar einsetzen

Nur mit schriftlicher Einwilligung der Kundin oder des Kunden, gleiche Zone, gleiches Licht, ohne Retusche, die das Resultat verändert. Dann in `index.html` den Platzhalter `.ph-frame` im Abschnitt «Ergebnisse» ersetzen:

```html
<figure class="compare" data-compare>
  <div class="compare-stage" style="--ratio:3/2">
    <img class="compare-before" src="assets/img/vorher.webp" width="1200" height="800" alt="Vorher: (Zone und Zeitpunkt beschreiben)" loading="lazy" decoding="async">
    <img class="compare-after" src="assets/img/nachher.webp" width="1200" height="800" alt="Nachher: (Zone, Anzahl Sitzungen beschreiben)" loading="lazy" decoding="async">
    <span class="compare-line" aria-hidden="true"></span>
    <span class="compare-tag compare-tag--before" aria-hidden="true">Vorher</span>
    <span class="compare-tag compare-tag--after" aria-hidden="true">Nachher</span>
  </div>
  <div class="compare-ctrl">
    <span aria-hidden="true">Vorher</span>
    <input class="compare-range" id="vergleich-1" type="range" min="0" max="100" value="50" aria-label="Vergleich Vorher und Nachher verschieben">
    <span aria-hidden="true">Nachher</span>
  </div>
  <div class="compare-btns">
    <button class="btn btn-secondary btn-sm" type="button" data-show="before">Vorher</button>
    <button class="btn btn-secondary btn-sm" type="button" data-show="after">Nachher</button>
  </div>
  <figcaption>(Behandlung, Zone und Anzahl Sitzungen eintragen.) Echte Fotos ohne Retusche.</figcaption>
</figure>
```

Der Hinweis «Jede Haut ist anders und die Ergebnisse sind individuell.» steht schon links daneben und bleibt.

Bedienung: Schieber per Pfeiltasten, Ziehen im Bild mit Maus oder Finger (senkrechtes Scrollen bleibt frei), Knöpfe «Vorher» und «Nachher» zeigen je ein ganzes Bild.

## Offen vor dem Livegang

- [ ] **Fotos**: Studio für den Einstieg (Desktop hoch, Handy quer), Porträt von Valeria, Studio und Ambiente. Alle mit Freigabe für die Website.
- [ ] **Vorher/Nachher**: ein vergleichbares Paar mit Einwilligung (siehe oben). Bis dahin bleibt der Platzhalter.
- [ ] **Preise**: Nichts ist freigegeben, deshalb steht überall «auf Anfrage» (`<dd data-preis="…">` in `index.html`). Ein älterer Entwurf nannte «ab 29.–», «ab 149.–», «Achseln 1. Behandlung 35.–» und Rabatte von 20 %. Diese Angaben wurden nicht übernommen, bis das Studio sie bestätigt.
- [ ] **Öffnungszeiten** und **Anfahrt**: ÖV, Auto, Parkplätze, Eingang.
- [ ] **Logo** als Originaldatei (SVG). Die Wortmarke ist ein typografischer Platzhalter.
- [ ] **Kurzporträt** von Valeria in ihren Worten. Ausbildung oder Zertifikate nur mit Nachweis.
- [ ] **FAQ**: Hinweise zu Vorbereitung und Nachpflege je Behandlung, vom Studio formuliert oder freigegeben.
- [ ] **Impressum und Datenschutz**: Angaben in Klammern ergänzen, rechtlich prüfen lassen.
- [ ] **Domain**: `og:image` als absolute Adresse, in den strukturierten Daten `url` ergänzen, ebenso Telefon oder Öffnungszeiten, sobald bestätigt.
- [ ] **Vertrauensleiste**: Sachkundenachweis nach V-NISSG und Diplom als Nachweis bereithalten. Die fünf Sterne nur stehen lassen, wenn der Schnitt auf Google wirklich 5 ist. Den Link «Google-Bewertungen» (zurzeit eine Google-Maps-Suche nach Name und Adresse) durch die Adresse des Google-Profils ersetzen. In den strukturierten Daten steht bewusst keine Bewertung.
- [ ] **Indexierung**: `noindex` erst nach Freigabe aller Inhalte entfernen. Bis dahin nichts bei Google einreichen.
- [ ] **Vorschaubild** `assets/og-image.png` (1200 × 630) durch ein freigegebenes Studiofoto ersetzen. `assets/apple-touch-icon.png` und `assets/favicon.svg` sind Platzhalter-Monogramme.

## Geprüfte Angaben (Stand 8. Dezember 2026)

| Angabe | Quelle |
| --- | --- |
| Zentralstrasse 10, Ebikon | [Reel vom 5.12.2026](https://www.instagram.com/reel/DgkJBnlq1o-/): «📍 RE\|SKIN \| Zentralstrasse 10, Ebikon». PLZ 6030 laut Post. Ältere Luzerner Adressen aus Verzeichnissen bewusst nicht übernommen |
| Tattooentfernung und dauerhafte Haarentfernung, Diodenlaser | dasselbe Reel, Hashtag #diodelaser |
| Persönliche Beratung oder direkt Termin, Buchung per DM oder WhatsApp | dasselbe Reel |
| WhatsApp-Link `wa.me/message/VYAOAUXTYIVYP1` | Briefing (Link aus der Profil-Bio). Ziel geprüft: WhatsApp-Business-Profil «RE\|SKIN». Es wurde nichts gesendet |
| Valeria, «Aus einer kleinen Vision wurde ein grosser Traum» | [Eröffnungs-Reel](https://www.instagram.com/reel/DTJOKxvDRKa/) |
| «Bei RE\|SKIN geht es um mehr als nur die Behandlung. Es sind auch die kleinen Dinge, die den Unterschied machen.» | [Studio-Reel vom 28.11.2026](https://www.instagram.com/reel/DgSbiCpt4J6/) |
| «Jede Haut ist anders und die Ergebnisse sind individuell.» | [Ergebnis-Reel](https://www.instagram.com/reel/DgDUyJ4h1CD/) |

Den Profiltext auf Instagram konnte ich nicht direkt lesen, weil Instagram die Abfrage blockierte. Die Reels dienten nur als Gestaltungsreferenz. Es wurden keine Clips oder Bilder heruntergeladen.

## Technik

- `index.html`, `impressum.html`, `datenschutz.html`
- `assets/site.css`, `assets/site.js`, `assets/fonts/`, `assets/favicon.svg`, `assets/apple-touch-icon.png`, `assets/og-image.png`
- `tools/einzeldatei.py` erzeugt `vorschau-reskin.html` (nur Python-Standardbibliothek)
- `LIZENZEN.md`: Schrift (SIL Open Font License) und die übernommene Titel-Einblendung (MIT)
- Keine Cookies, keine Analyse, keine externen Skripte oder Schriften. Externe Dienste (WhatsApp, Instagram, Google Maps) öffnen sich erst beim Klick.
- Strukturierte Daten (`BeautySalon`) enthalten nur geprüfte Angaben: Name, Adresse, Gründerin, Instagram.
- Animationen nur mit `transform`, `opacity` und `clip-path`. Hover nur auf Geräten mit Maus. Hoher Kontrast unter Windows wird unterstützt.
