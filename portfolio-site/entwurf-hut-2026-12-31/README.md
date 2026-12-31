# Startseite ohne Garten-Hero, Hut hebt im letzten Filmbild ab (Entwurf – nicht live, 31.12.2026)

> **Entwurf – nicht live.** Nichts hochgeladen. Es ändert sich nur die `index.html`; `intro.js` und das Cloudflare-Projekt bleiben, wie sie sind.

`vorschau-hut.jpg` zeigt den Ablauf auf Desktop und Handy (Aufnahmen aus dem Test).

## Kurzfassung

- **Hero weg:** Gartenbild und -video, Porträt, Projektkarten, Unterschrift und der Hinweis fallen weg. Nach dem Urwald-Intro folgt direkt «Was ich mache».
- **Abflug:** Der Hut hebt ab, sobald das letzte Filmbild erreicht ist, mit Ardit am Bach. Er startet genau auf Ardits Kopf, fliegt beim Weiterscrollen nach unten und begleitet die Seite wie bisher: Farbwechsel je Abschnitt, Hut-Regen beim Kontakt.
- **«Nach oben»:** Ein Klick auf den Hut führt zurück zum letzten Filmbild, und der Hut setzt sich wieder auf den Kopf.
- **Grösse:** 87 605 B statt 100 181 B, also **22 statt 25 Blöcke**.

## Baseline und Ergebnis

| Datei | Grösse | sha256 |
| --- | --- | --- |
| live (`basis-live/`, 31.12.; Last-Modified 30.12., 22:44:27 GMT) | 100 181 B | `191e40d07b9ece6488a60c71fc2e11d0fae4cf9dede0b971f64d35a39701b15b` |
| `index.html` (dieser Ordner) | 87 605 B | `908c1fb4aa5369767b843d17b6b30b2888096ac1d9d696fdf5a2be1e76771e43` |

`pruefung/bauen.py` baut `index.html` nur aus genau diesem Live-Stand und prüft dafür die SHA. `basis-live/htaccess-neu.txt` ist die `.htaccess` mit der ergänzten Sicherheitsregel, die seit dem 31.12. live ist.

## Was sich ändert

Alle Änderungen stehen in `index.html.diff`:

1. **Hero-Abschnitt entfernt:**
   - Die Überschrift bleibt für Suchmaschinen und Screenreader unsichtbar erhalten, mit dem gleichen Text wie bisher: «Ardit Selimi Webdesign, Web-Apps und digitale Lernprojekte».
   - Das Garten-Skript verliert die Teile für Porträt, Schweben der Karten, 3D-Neigung, Unterschrift und Hinweis.
   - Das zweite Skript verliert das Garten-Video.
2. **Hut-Abflug:**
   - **Startpunkt:** Ardits Kopf im letzten Filmbild. Die Lage ist aus dem Film gemessen: Filmpixel 957/402 der breiten Fassung, 69 px breit. Die Handy-Fassung ist derselbe Ausschnitt in der Mitte. Die Seite rechnet den Punkt mit der Bühne und `FILMINFO` auf den Bildschirm um.
   - **Abheben:** ab der Scrollstelle des letzten Bildes, über 0,6 Bildschirmhöhen, wie früher beim Porträt.
   - **Auf dem Kopf:** Solange der Hut dort sitzt, zeigt ihn der Film selbst. Die Klickfläche «Nach oben» ist dann weg, es liegt also kein unsichtbarer Knopf über dem Film.
   - **Ebenen:** Das Intro liegt jetzt auf Ebene 0, der Hut fliegt sichtbar über dem Film.
3. **Sonne und Blüten:** Sie ruhen, solange das Intro zu sehen ist, und blenden danach weich ein.
4. **Ohne Intro** (Quelle nicht erreichbar, kein JavaScript): Die Seite beginnt mit «Was ich mache», und der Hut fliegt beim Scrollen von oben herein.

## Hinweis: kurz zwei Hüte

Die Figur im Film behält ihren Hut, wie früher das Porträt. Beim Abheben sieht man deshalb kurz zwei Hüte, bis der Film aus dem Bild scrollt.

Ganz sauber geht es nur mit einer Fassung ohne Hut: Wird das letzte Filmbild samt Ruheschleife zusätzlich ohne Hut gerendert, kann das Intro beim Abheben darauf umschalten.

## Hochladen

1. Live-Stand prüfen. Erwartet ist `191e40d0…`; sonst nicht überschreiben, sondern den Diff übertragen.
   ```bash
   curl -s https://ardit.ch/ | shasum -a 256
   ```
2. Die heutige `index.html` sichern, dann `index.html` aus diesem Ordner hochladen und überschreiben. Die Datei ist kleiner als heute, es braucht keinen zusätzlichen Platz.
3. https://ardit.ch/ in einem privaten Fenster öffnen.

Geht etwas schief, die gesicherte `index.html` wieder hochladen.

## Speicher freimachen (freiwillig, erst nach dem Upload)

Diese Dateien braucht die Startseite ohne Hero nicht mehr. QV-Seite, Sitemap und `llms.txt` verweisen nicht darauf.

| Datei | Grösse |
| --- | --- |
| `garden-live-d.webp` | 94 230 B |
| `garden-live-m.webp` | 57 166 B |
| `garden-live-d.mp4` | 62 959 B |
| `garden-live-m.mp4` | 45 932 B |
| `hkba-hero-1440.webp` | 56 354 B |
| `hkbd-phone-630.webp` | 52 036 B |
| `kmuwebstudio-blue-1440.webp` | 61 152 B |
| `kmuwebstudio-hero-1440.webp` | 105 392 B |
| `kmuwebstudio-phone-630.webp` | 42 846 B |
| **zusammen** | **578 067 B** |

**Nicht löschen:**
- `portrait-1440.webp`, denn es steht in den Personendaten der Startseite (JSON-LD)
- `hat-2x.webp`, `hat-mask-2x.webp` und `head-600.webp`

Die Garten-Videos auf `ardit-garten-medien.pages.dev` werden ebenfalls nicht mehr gebraucht. Der Eintrag in der Sicherheitsregel stört nicht.

## Erwartete Tests nach dem Upload

| Test | Erwartet |
| --- | --- |
| `curl -s https://ardit.ch/ \| shasum -a 256` | `908c1fb4…` |
| `curl -sI https://ardit.ch/ \| grep -i content-length` | 87605 |
| Startseite auf Handy und Desktop | Urwald-Flug; am Ende hebt der Hut von Ardits Kopf ab, fliegt nach unten und begleitet die Seite; danach «Was ich mache» |
| Browser-Konsole | keine Fehler |
| Nu Validator | dieselben Meldungen wie heute, eine Warnung weniger (sie stand im entfernten Hero) |

## Hier geprüft

- **`pruefung/hut-test.js`:** 36 Prüfungen grün (`roh/hut-test.log`), mit der echten Pages-Adresse, der Live-Sicherheitsregel und Chrome for Testing 159. Desktop und Handy je:
  - Hero weg, H1 vorhanden
  - im Flug kein Hut und keine Klickfläche, Sonne und Blüten aus
  - im letzten Bild sitzt der Hut auf Ardits Kopf, Abweichung 0,01 px vom berechneten Punkt
  - Abheben an 4 Stellen; danach Sonne und Blüten da
  - Farbwechsel in 4 Abschnitten
  - «Nach oben», «Zu den Projekten», «Weiter» und Sprunglink
  - keine Fehler

  Dazu die Fälle ohne Intro, mit reduzierter Bewegung (kein Hut, wie bisher) und ohne JavaScript.
- **Nu Validator:** keine neuen Meldungen (`roh/nu.log`).
- **axe:** nur der bekannte Satz-Kontrast im noch nicht eingeblendeten Zustand (`roh/a11y.log`).
- **Live, 31.12.:** Mit deiner neuen `.htaccess` läuft das Intro auf Desktop und Handy ohne Fehler (`roh/live-2026-12-31-nach-htaccess.log`).

## Nicht ausgeführt

- Kein Upload.
- Safari (iPhone, Mac) und Firefox nicht getestet, kein Screenreader.

## Inhalt dieses Ordners

| Pfad | Inhalt |
| --- | --- |
| `index.html`, `index.html.diff` | Startseite ohne Hero und Unterschied zum Live-Stand |
| `basis-live/` | Live-Stand vom 31.12. mit Kopfzeilen; `htaccess-neu.txt` = live `.htaccess` |
| `vorschau-hut.jpg` | Abflug des Huts auf Desktop und Handy |
| `pruefung/bauen.py` | baut `index.html` aus dem Live-Stand |
| `pruefung/hut-test.js`, `a11y.js` | Tests; Rohresultate in `pruefung/roh/` |

## Erneut prüfen

Diese Befehle laufen aus diesem Ordner. Voraussetzungen:
- Playwright mit Chromium und `axe-core` im `NODE_PATH`
- für den Film ein Chrome mit H.264 (Pfad in `CHROME`)

```bash
python3 -I pruefung/bauen.py
```

```bash
CHROME=/pfad/zu/chrome node pruefung/hut-test.js /tmp/hut-bilder
```

```bash
CHROME=/pfad/zu/chrome node pruefung/a11y.js
```
