# Urwald-Intro auf ardit.ch (Entwurf – nicht live, 30.12.2026)

> **Entwurf – nicht live.**
> - Nichts hochgeladen, kein Cloudflare-Pages-Projekt angelegt.
> - Keine Änderungen an FTP, DNS, Cloudflare oder Search Console, kein Merge.

Der Flug durch den Urwald aus dem Repo `Ardosssss/ardit-urwald` steht zuoberst auf der Startseite. Am Ende des Flugs steht Ardit am Bach, die vier Projektfenster schweben herein. Danach scrollt man in die bestehende Gartenseite weiter. `vorschau-intro.jpg` zeigt den Ablauf auf Desktop und Handy (Aufnahmen aus dem Test).

## Stand 31.12.2026: online, aber vom Server blockiert

- **Erledigt:**
  - Der Zweig ist gemergt (Pull Request #1, 30.12., 23:36).
  - `ardit-urwald.pages.dev` liefert genau die Dateien aus dem Repo.
  - Die neue `index.html` ist live (30.12., 23:44, sha256 `191e40d0…`).
- **Noch nötig:**
  - Die Sicherheitsregel des Servers (Content-Security-Policy aus der `.htaccess` auf Infomaniak) erlaubt Skripte nur von ardit.ch selbst und Bilder nur zusätzlich von `ardit-qv-medien.pages.dev`. Der Browser blockiert deshalb `intro.js` und das Standbild. Das Intro fällt wie vorgesehen weg, und die Seite beginnt mit dem Garten.
  - In den ersten Tests fehlte diese Kopfzeile, deshalb fiel es erst live auf.
- **Behebung:** Die Zeile in der `.htaccess` auf dem Server ergänzen, siehe «Sicherheitsregel (CSP) anpassen». Sie wurde mit der echten Seite und der echten Pages-Adresse geprüft.

## Kurzfassung

| Teil | Wo | Grösse |
| --- | --- | --- |
| Hülle des Intros (leerer Abschnitt, 6 Zeilen Stil, kurzes Ladeskript) und 5 kleine Anpassungen der Garten-Logik | `index.html` in diesem Ordner, für Infomaniak | 100 181 B statt 98 242 B: **25 statt 24 Blöcke** (+4 KiB) |
| Ablauf und Stil des Intros: `intro.js` (23 367 B, gzip 9 021 B), `intro.css` (4 178 B) | Repo `ardit-urwald`, Zweig `intro-fuer-ardit-ch` | auf Cloudflare Pages |
| Film und Bilder | Repo `ardit-urwald`, unverändert | Desktop 43 Stücke, 128 MB; Handy 16 Stücke, 48 MB |

## Baseline

| Datei | Grösse | sha256 | Last-Modified |
| --- | --- | --- | --- |
| `/` live (in `basis-live/`, gesichert 30.12.2026, 21:41 GMT) | 98 242 B | `41dbdd7c8a554cec551529e4307d01cf9b7ffef470126840ec3bdf8cd9d20b0b` | Mo, 07 Dez 2026 20:35:43 GMT |
| `index.html` mit Intro (dieser Ordner) | 100 181 B | `191e40d07b9ece6488a60c71fc2e11d0fae4cf9dede0b971f64d35a39701b15b` | – |

Der Live-Stand entspricht Option B aus dem Fixpass vom 7.12. Dazu kommen die QV-Bilder von `ardit-qv-medien.pages.dev`. `pruefung/bauen.py` baut `index.html` nur aus genau diesem Stand und prüft dafür die SHA.

## Was sich an der Startseite ändert

Alle Änderungen stehen in `index.html.diff`:

1. **Stil:**
   - `.uw` ist die Hülle: 1475 lvh hoch, die Bühne klebt oben.
   - `.g-intro` blendet Sonne und Blüten aus, solange das Intro oben steht.
   - Beim Drucken fehlt das Intro.
2. **Intro-Abschnitt:** Er steht direkt nach dem Sprunglink, mit `data-quelle="https://ardit-urwald.pages.dev/"`. Das Ladeskript holt `intro.js`. Kommt es nicht, verschwindet das Intro: sofort bei einem Ladefehler, sonst spätestens nach 12 s.
3. **Garten-Skript:** Schweben, Hut, Hinweis und Videobewegung rechneten mit `scrollY` ab dem Seitenanfang. Jetzt rechnen sie ab Beginn des Gartens, weil oben das Intro steht.
4. **«Nach oben»:** Der Hut führt an den Anfang des Gartens, nicht zurück durch den ganzen Film.
5. **Video und Ebenen:** Garten-Video, Blüten und Staub starten erst, wenn der Garten ins Bild kommt. So nehmen sie dem Film beim Start keine Bandbreite weg.

Ohne Intro beginnt der Garten bei 0, und alle Werte sind gleich wie heute (getestet). Das gilt, wenn die Quelle nicht erreichbar ist, `film/info.js` fehlt oder JavaScript aus ist.

## So arbeitet das Intro

`intro.js` ist von `seite.js` abgeleitet. Die Unterschiede stehen oben in der Datei:

- **Namen:** Alle Namen beginnen mit `uw-`, damit nichts mit der Gartenseite zusammenstösst. Diese hat zum Beispiel selbst ein `#projekte`.
- **Herkunft:** Film, Bilder und Stil kommen von der Adresse in `data-quelle`.
- **Ablauf:** Die Bühne klebt. Nach 13,75 Bildschirmhöhen schiebt sich der Garten herein, wie im Original am Ende des Scrollwegs.
- **Pausen:** Ausserhalb des Bildes ruhen Nachladen, Film und Ruheschleife.
- **Laden:** Die Filmstücke kommen erst nach «load» der Seite. Die Seite ist so nach rund 1,1 s fertig geladen (gemessen mit lokaler Quelle), und die Ladeanzeige des Browsers dreht nicht weiter.
- **Standbild:** Es bleibt stehen, bis das erste Filmbild gezeichnet ist.
- **Browserleiste:** Am Handy ist sie dunkel, solange das Intro oben steht, danach wieder hell wie bisher.
- **Knöpfe:**
  - Oben rechts steht «Zu den Projekten» wie im Original; er springt ans Ende des Flugs.
  - Am Ende steht «Weiter» statt «Zum Anfang». Es führt zum Garten und setzt den Fokus auf den Hauptinhalt.
  - Der bestehende Sprunglink «Zu den Projekten» bleibt das erste Element und überspringt alles.
- **Bewegung reduzieren:** Das Intro verhält sich wie das Original: Die Kamera folgt ohne Nachgleiten, und es gibt keine Ruheschleife.

## Inbetriebnahme, in dieser Reihenfolge

1. **Repo `ardit-urwald`:** Den Zweig `intro-fuer-ardit-ch` in `main` übernehmen, auf GitHub über «Compare & pull request» und Merge oder lokal. Er bringt nur `intro.js`, `intro.css` und einen README-Abschnitt; die eigenständige Seite bleibt unverändert.
2. **Cloudflare Pages:**
   - Ein Projekt aus dem Repo `ardit-urwald` anlegen: Build-Befehl leer, Ausgabeordner `/`, Produktionszweig `main`.
   - Der Projektname bestimmt die Adresse. Vorgesehen ist `ardit-urwald`, also `https://ardit-urwald.pages.dev/`.
3. **Prüfen:** `https://ardit-urwald.pages.dev/` zeigt den Urwald. `…/intro.js` und `…/film/info.js` laden.
4. **Anderer Projektname?** Dann `index.html` mit der richtigen Adresse neu bauen. Nur `data-quelle` ändert sich.
   ```bash
   python3 -I pruefung/bauen.py https://NAME.pages.dev/
   ```
5. **Infomaniak:**
   - Live-Stand prüfen; erwartet ist `41dbdd7c…`.
     ```bash
     curl -s https://ardit.ch/ | shasum -a 256
     ```
   - Weicht der Wert ab, nicht überschreiben, sondern die Stellen aus `index.html.diff` in die aktuelle Datei übertragen.
   - Die heutige `index.html` sichern, dann `index.html` aus diesem Ordner hochladen.

Die Reihenfolge ist fehlertolerant: Ist die neue `index.html` vor Pages online, bleibt das Intro einfach weg, und die Seite beginnt wie heute mit dem Garten.

## Sicherheitsregel (CSP) anpassen

Die `.htaccess` auf dem Server setzt eine Content-Security-Policy. Die Kopie im Repo (`portfolio-site/.htaccess`) ist älter und enthält sie nicht. Ändern muss man also die Datei auf dem Server.

1. Im WebFTP den Ordner mit der `index.html` öffnen. Versteckte Dateien anzeigen lassen, denn `.htaccess` beginnt mit einem Punkt.
2. `.htaccess` herunterladen und als Rückweg sichern.
3. Die Zeile mit `Content-Security-Policy` suchen und nur den Text zwischen den doppelten Anführungszeichen ersetzen durch:
   ```
   default-src 'self'; base-uri 'self'; object-src 'none'; frame-ancestors 'self' https://kmuwebstudio.ch https://www.kmuwebstudio.ch; frame-src 'none'; form-action 'self'; script-src 'self' 'unsafe-inline' https://ardit-urwald.pages.dev; style-src 'self' 'unsafe-inline' https://ardit-urwald.pages.dev; img-src 'self' data: https://ardit-qv-medien.pages.dev https://ardit-urwald.pages.dev; media-src 'self' https://ardit-garten-medien.pages.dev blob:; font-src 'self' data:; connect-src 'self'
   ```
   Gegenüber heute kommt `https://ardit-urwald.pages.dev` bei `script-src`, `style-src` und `img-src` dazu, und `blob:` bei `media-src`. `blob:` braucht der Video-Ersatzweg für Browser ohne WebCodecs; ohne `blob:` bleibt dort das Bild stehen (getestet).
4. Speichern bzw. wieder hochladen. Die Änderung wirkt sofort.
5. https://ardit.ch/ in einem privaten Fenster öffnen: Jetzt erscheint der Urwald.

Alte und neue Regel stehen auch in `pruefung/roh/csp-alt.txt` und `csp-neu.txt`.

**Fertige Datei:** `server/.htaccess` ist die Live-Datei vom 31.12. (`basis-live/htaccess-live.txt`), in der nur Zeile 32 geändert ist. Sie ersetzt die `.htaccess` im Ordner der `index.html`.

Geprüft mit Apache 2.4.58:
- Beide Dateien ergeben «Syntax OK». Die alte erzeugt genau die heutige Live-Regel, die neue die ergänzte. Die übrigen Kopfzeilen und Weiterleitungen sind gleich.
- Im Browser mit den Apache-Kopfzeilen und den echten Pages-Dateien:
  - alte Datei: Intro blockiert, wie live;
  - neue Datei: Intro vollständig (erstes Filmbild nach 1,4 bzw. 1,9 s, Bild 2399, 4 Fenster, «Weiter»), keine Fehler.

## Speicher auf Infomaniak

- **Bedarf:** 1 Block mehr (4 KiB). Schreibt der Dateimanager beim Hochladen erst eine Kopie, braucht es kurz rund 100 KB.
- **Platz schaffen (freiwillig):** Diese 5 Dateien liegen noch auf dem Server, werden aber von keiner Seite mehr verwendet. Die Startseite holt sie seit dem 7.12. von `ardit-qv-medien.pages.dev`. QV-Seite, Sitemap und `llms.txt` verweisen nicht darauf.

  | Datei | Grösse |
  | --- | --- |
  | `qv-desktop-1280.webp` | 189 386 B |
  | `qv-desktop-1920.webp` | 312 440 B |
  | `qv-desktop-2560.webp` | 371 854 B |
  | `qv-mobile-780.webp` | 291 518 B |
  | `qv-mobile-1170.webp` | 468 618 B |
  | **zusammen** | **1,63 MB** |

  `qv-hero-1440.webp` braucht die QV-Seite noch.

## Erwartete Tests nach dem Upload

| Test | Erwartet |
| --- | --- |
| `curl -s https://ardit.ch/ \| shasum -a 256` | `191e40d0…` (bei anderer Pages-Adresse die SHA, die `bauen.py` ausgibt) |
| `curl -sI https://ardit.ch/ \| grep -i content-length` | 100181 |
| Startseite auf Handy und Desktop | Urwald-Standbild, dann der Film; Scrollen fliegt durch den Urwald; am Ende 4 Fenster und «Weiter»; danach der Garten wie bisher |
| Browser-Konsole | keine Fehler |
| Nu Validator (Live-Adresse) | dieselben Meldungen wie heute: 6 × `offset-*`, 2 Warnungen, 1 × `sizes` ohne `srcset` (siehe Befund 4) |
| Garten | Video, Blüten, Hut, Projekte, Kontakt und QV-Seite unverändert |

## Hier geprüft

- **`pruefung/intro-test.js`:**
  - Umgebung: Chrome for Testing 159 mit H.264. Die Urwald-Dateien kamen aus einem lokalen Klon statt von Pages, alles andere vom Live-Server.
  - Ergebnis: **64 Prüfungen grün**, Liste in `roh/intro-test.log`.
  - Inhalt: erstes Filmbild, Scrollweg 14,75 Höhen, Kamera an 5 Stellen, 4 Fenster am Ende, beide Knöpfe samt Fokus, Ruhe ausserhalb des Bildes, Browserleiste, Garten-Video, «Nach oben», Sprunglink, Drehen am Handy, keine Konsolenfehler.
  - Garten wie live: 49 von 49 Werten je Ansicht (Schweben, Hut, Videobewegung, Hinweis, Satz) in gleichem Abstand zum Garten-Anfang.
- **`pruefung/filmbild-check.py`:** 11 Aufnahmen gegen die echten Filmbilder (aus dem Film mit ffmpeg). Abweichung 1,6 bis 7,8 bei einer Grenze von 14; ein hängendes altes Bild lag bei rund 37.
- **Nu Validator 26.11.28:** gleiche Meldungen wie live; `intro.css` fehlerfrei (`roh/nu.log`).
- **axe:**
  - Intro: 0 Verstösse am Anfang und am Ende, Desktop und Handy.
  - Garten: wie live, nur der bekannte Satz-Kontrast im noch nicht eingeblendeten Zustand (`roh/a11y.log`).
- **Ausfälle:** Quelle nicht erreichbar, `film/info.js` fehlt, kein JavaScript: Das Intro fehlt, der Garten steht oben wie heute.
- **Nachtrag 31.12., mit der echten Pages-Adresse:**
  - Ohne Sicherheitsregel: 64 Prüfungen grün (`roh/intro-test-pages.log`). Erstes Filmbild nach 1,6 s auf Desktop und 1,3 s am Handy; die Seite ist nach 1,0 bis 1,2 s fertig geladen.
  - Mit der neuen Sicherheitsregel: ebenfalls 64 grün, keine Konsolenmeldung (`roh/intro-test-csp-neu.log`); die Filmbilder stimmen.
  - Live mit der heutigen Regel: Intro blockiert, Garten wie bisher (`roh/live-2026-12-31.log`).

## Befunde und Hinweise

1. **Datenmenge:** Solange das Intro im Bild ist, lädt der Film nach und nach vollständig. Auf Desktop sind das 128 MB als Datei, komprimiert übertragen etwa 100 MB; am Handy 48 MB bzw. etwa 37 MB. So ist der Urwald gebaut, für mobile Daten ist das viel. Möglich wäre, bei eingeschaltetem Datensparmodus nur das Standbild zu zeigen; das ist nicht umgesetzt.
2. **PageSpeed:** Das Intro wird zum grössten sichtbaren Element und bringt viel Daten. Der Labortest wird deutlich unter 100 fallen. Text, Überschriften und Links der Gartenseite bleiben im HTML; für Google ändert sich am Inhalt nichts.
3. **Zwei Fehler im eigenständigen Urwald (`seite.js`):** Im Intro sind sie behoben, im Original unverändert.
   - **Nach einem Sprung bleibt das alte Bild stehen:** Nach «Zum Anfang» oder nach einem Neuladen mitten im Flug sieht man das alte Bild mit einem Hauch des neuen, bis man weiterscrollt. Die Überblendung zeichnet nur weiter, solange neue Bilder kommen.
   - **Die Ladeanzeige dreht bis zum Schluss:** Die Filmstücke hängen am «load» der Seite, also dreht die Ladeanzeige des Browsers, bis der ganze Film da ist.

   Beides kann ich auf Wunsch auch in `seite.js` übernehmen.
4. **Live seit 7.12., 20:35: 1 HTML-Fehler.** Beim Handybild des QV-Assistenten steht `sizes` ohne `srcset`. Behebung: das Attribut `sizes="(min-width:900px) 150px, 275px"` entfernen. Diese Änderung ist nicht in diesem Entwurf.
5. **Browser ohne H.264** (selten) zeigen nur das Standbild und die Fenster. Getestet haben auch Chromium-Versionen ohne Chrome-Codecs den Film abgespielt (WebCodecs).

## Nicht ausgeführt

- Kein Upload, kein Pages-Projekt, kein Merge; keine Änderungen an DNS, Cloudflare oder Search Console.
- Safari (iPhone, Mac) und Firefox nicht getestet, nur Chrome bzw. Chromium unter Linux. Kein Screenreader.
- Echte Netzgeschwindigkeit nicht gemessen, weil die Urwald-Dateien lokal kamen. Auf langsamen Leitungen zeigt das Intro «Lädt … %».

## Inhalt dieses Ordners

| Pfad | Inhalt |
| --- | --- |
| `index.html`, `index.html.diff` | Startseite mit Intro und Unterschied zum Live-Stand |
| `basis-live/` | Live-Stand vom 30.12., 21:41 GMT, mit Kopfzeilen; `htaccess-live.txt` = `.htaccess` vom Server (31.12.) |
| `server/.htaccess` | neue `.htaccess` mit ergänzter Sicherheitsregel (nur Zeile 32 geändert) |
| `vorschau-intro.jpg` | Ablauf auf Desktop und Handy |
| `pruefung/bauen.py` | baut `index.html` aus dem Live-Stand (optional mit anderer Pages-Adresse) |
| `pruefung/intro-test.js`, `filmbild-check.py`, `a11y.js` | Tests; Rohresultate in `pruefung/roh/` |

## Erneut prüfen

Diese Befehle laufen aus diesem Ordner. Voraussetzungen:
- Playwright mit Chromium und `axe-core` im `NODE_PATH`
- `ffmpeg`, Python mit Pillow
- ein lokaler Klon von `ardit-urwald` auf dem Zweig `intro-fuer-ardit-ch` (Pfad in `URWALD`)
- für den echten Film ein Chrome mit H.264, zum Beispiel Chrome for Testing (Pfad in `CHROME`)

```bash
python3 -I pruefung/bauen.py
```

```bash
URWALD=../../../ardit-urwald CHROME=/pfad/zu/chrome node pruefung/intro-test.js /tmp/urwald-bilder
```

```bash
URWALD=../../../ardit-urwald python3 -I pruefung/filmbild-check.py /tmp/urwald-bilder
```

```bash
URWALD=../../../ardit-urwald node pruefung/a11y.js
```

Mit der echten Pages-Adresse und der Sicherheitsregel des Servers (`QUELLE_ECHT`, `CSP`):

```bash
QUELLE_ECHT=1 CSP="$(cat pruefung/roh/csp-neu.txt)" URWALD=../../../ardit-urwald CHROME=/pfad/zu/chrome node pruefung/intro-test.js /tmp/urwald-bilder
```
