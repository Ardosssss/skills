# SEORCH-Fixpass ardit.ch (Entwurf – nicht live, 7.12.2026)

> **Entwurf – nicht live.**
> - Nichts hochgeladen.
> - Keine Änderungen an FTP, DNS, Cloudflare oder Search Console.
> - Keine neuen Abos, kein Merge.
>
> Grundlage ist der Live-Stand von https://ardit.ch/, nicht eine Repo-Kopie. Die SEORCH-Regeln werden hier nicht als Google-Rankingfaktoren behandelt. Behoben wird nur, was HTML oder Barrierefreiheit tatsächlich verbessert.

## Kurzfassung

| Thema | Ergebnis |
| --- | --- |
| Nu Validator (vnu 26.11.28, lokal) | Startseite: **0 HTML-Fehler**. Es bleiben 6 CSS-Meldungen zu `offset-*` (Lücke im Validator) und 2 Warnungen. QV-Seite: 0 / 0. |
| Bereits live behoben (Upload 13:31 GMT) | Hut-Maske in Einzelangaben, `role="group"` an der Teilen-Leiste, PDF-Text. Das sind vermutlich 2 der 8 gemeldeten W3C-Fehler. |
| axe 4.14 (WCAG 2.2 A/AA) | Startseite: 2 Verstösse. Dazu kommen 3 Kontraststellen, die axe nicht bestimmen kann und die hier über die Pixel gemessen wurden. QV-Seite: 0. |
| **Paket A – sicher, unsichtbar** | 1 Attribut am Kontaktknopf (WCAG 2.5.3). 0 B Unterschied, gleiche Blockzahl. |
| **Option B – sichtbar, nur mit Freigabe** | 4 Werte für Kontrast (WCAG 1.4.3). −7 B, gleiche Blockzahl. |
| CSS/JS auslagern | ohne Funktionsverlust möglich (getestet), **derzeit nicht empfohlen**: 2 Speicherblöcke mehr, unsichere Upload-Reihenfolge, kein Nutzen |

## Baseline

Gesichert um 13:32 GMT; die Dateien liegen in `basis-live/`.

| Datei | Grösse | sha256 | Last-Modified |
| --- | --- | --- | --- |
| `/` (index.html) | 98 097 B, gzip 29 272 B | `109e54ad6206ce714ff116446fc8da0f0be9b7144836371739715d119dec4ee4` | Mo, 07 Dez 2026 13:31:31 GMT |
| `/projekte/qv-assistent/` | 12 252 B, gzip 4 642 B | `1d8c7cb707501cc669773972210c72fea0c981fff7e30d53e8d51e15ef7bfea4` | Mo, 07 Dez 2026 13:07:23 GMT |
| `/robots.txt` | 62 B | `5c72356e56b91d42fae02b07b68fc9c18fcd571ba4ffff5bff830879bf805c14` | – |
| `/sitemap.xml` | 300 B | `d1ba98257144c51a7ef1e6cd66a27a6f869fa8bf5b315157b0abdb460240e8c8` | – |

Die QV-Seite und die Sitemap sind bytegleich mit dem Entwurf vom Mittag. Die Startseite hat gegenüber diesem Entwurf drei Stellen mehr (siehe Kurzfassung).

## Paket A – sicher, ohne sichtbare Änderung

`patch/index.html` und `patch/index.html.diff`:

```diff
-        <a class="mailbtn" href="mailto:selimi@ardit.ch" aria-label="E-Mail an selimi@ardit.ch senden">
+        <a class="mailbtn" href="mailto:selimi@ardit.ch" aria-label="E-Mail senden an selimi@ardit.ch">
```

- **Warum:** Sichtbar steht «E-Mail senden». Der zugängliche Name enthielt diese Wörter nicht zusammenhängend. Wer per Sprache «E-Mail senden» sagt, traf den Knopf deshalb nicht (WCAG 2.5.3, Stufe A; axe: `label-content-name-mismatch`, serious).
- **Ergebnis:**
  - 98 097 B, 24 Blöcke à 4 KiB wie heute
  - sha256 `a041df0245935aee92c5d1ff4ed94a7383ec135f09873ed0db07bf21a58ab85f`

## Option B – Kontrast, sichtbar (nur mit Freigabe)

`option-kontrast/index.html` enthält Paket A und Option B. `option-kontrast/index.html.diff` zeigt nur den Schritt von A zu B. Das Bild `option-kontrast/vorher-nachher.jpg` zeigt den Unterschied.

Gemessen wurden die dargestellten Pixel: Schrift gegen den Hintergrund an derselben Stelle, Gartenbild, Sonnenlicht und Strahlen eingerechnet (`pruefung/kontrast.js`). Angegeben ist jeweils der Wert der schlechtesten 5 % der deutlich gedeckten Schriftpixel, zuerst Desktop, dann Handy.

| Stelle | Änderung | Kontrast vorher → nachher |
| --- | --- | --- |
| «Was ich mache» über dem Gartenbild | `.eyebrow` von `var(--muted)` auf `var(--ink-2)`. «Kontakt» hat eine eigene Farbe und bleibt. | 2,70 → 5,45:1 · 2,17 → 4,75:1 (nötig 4,5:1) |
| Bildunterschrift «Webseiten / Social Media und Apps / Verknüpfte Systeme» | `.sc-cap` von `var(--muted)` auf `var(--ink-2)` | 2,55 → 5,32:1 · 2,50 → 5,48:1 |
| Kontaktknopf «E-Mail senden» | Hintergrund nur dieses Knopfs `#2C82C0` → `#2876AE`. Rand, Schatten und Hut bleiben. | 4,08 → 4,81:1 · 4,13 → 4,88:1 |
| Satz «Was ich mache» (Wörter werden beim Scrollen eingeblendet) | Die Einblendung endet früher: `vh * 0.45` → `vh * 0.1`. Der Effekt bleibt, auch bei reduzierter Bewegung. | Satzmitte in der Bildmitte: vorher 15 bzw. 13 von 50 Wörtern unter 3:1 (grosse Schrift, nötig 3:1), jetzt 0 |

- **Ergebnis:**
  - 98 090 B, 24 Blöcke
  - sha256 `96a892e5787ed483f7dbd35575d268607ec1196da5107225f5927dfbe817b786`
- **Satz an weiteren Scrollstellen** (`pruefung/satz-positionen.js`, mit und ohne Bewegung):
  - Steht die Satzmitte zwischen 20 % und 50 % der Bildhöhe (Handy: bis 60 %), ist mit Option B kein Wort unter 3:1. Live sind es in diesem Bereich bis zu 15 Wörter (Desktop) bzw. 19 (Handy).
  - Tiefer im Bild läuft die Einblendung noch. Das ist der gewollte Effekt.
  - Voll eingeblendete Wörter liegen überall bei mindestens 3,98:1, auch unter Sonnenlicht und Strahlen. Das Sonnenlicht ist also kein Kontrastproblem und bleibt unverändert.
- **Warum axe trotzdem noch meldet:** axe meldet den Satz weiterhin, weil es die ganze Seite in der Startposition prüft. Dort ist der Satz noch nicht eingeblendet. Massgebend ist die Leseposition (`pruefung/kontrast.js`).
- **Alternative für einen ganz grünen Scanner:** Die Mindest-Deckkraft der Wörter von 0,16 auf 0,52 setzen. Der Effekt wird dann deutlich schwächer.
- **Ohne Änderung, weil ausreichend:**
  - Hero-Untertitel: dank Textschatten über 4,5:1 (dargestellt mindestens 7,9:1; vorsichtiger gerechnet, Schriftfarbe gegen die hellsten Stellen darunter, 5,1:1)
  - grauer Teil der Projektüberschrift: grosse Schrift, 3,2:1 bei nötigen 3:1

## Anwenden (erst nach Freigabe) und Speicher

- **Blockbedarf:** Paket A und Option B ändern den Blockbedarf nicht (24 Blöcke, wie heute). Neue Dateien gibt es keine.
- **Vorübergehende Belegung:** Unbekannt ist, ob der Dateimanager beim Hochladen zuerst eine temporäre Kopie schreibt und dann umbenennt. In diesem Fall braucht es kurz Platz für eine zweite index.html, also rund 100 KB.

Vorgehen:

1. Live-Stand prüfen. Der Befehl muss `109e54ad…` ergeben; sonst nicht hochladen, sondern die Zeile(n) aus dem Diff in die aktuelle Datei übertragen.
   ```bash
   curl -s https://ardit.ch/ | shasum -a 256
   ```
2. Die heutige `index.html` herunterladen (Rückweg; sie liegt auch in `basis-live/`).
3. Im Infomaniak-Panel den freien Speicher ansehen:
   - **Mindestens rund 100 KB frei:** `patch/index.html` (bzw. nach Freigabe `option-kontrast/index.html`) hochladen und die bestehende Datei überschreiben.
   - **Weniger frei:** Die eine Zeile von Paket A direkt im Editor des Dateimanagers ändern, falls er einen hat. Oder zuerst Platz schaffen: Laut Messung vom Mittag liegen rund 1,6 MB in nicht verlinkten Dateien. Diese vor dem Löschen im WebFTP ansehen und sichern.

## Erwartete Tests nach dem Hochladen

| Test | Erwartet |
| --- | --- |
| `curl -s https://ardit.ch/ \| shasum -a 256` | Paket A: `a041df02…`; mit Option B: `96a892e5…` |
| `curl -sI https://ardit.ch/ \| grep -iE 'content-length\|last-modified'` | 98097 bzw. 98090; Last-Modified = Uploadzeit (SEORCH zeigt dann wieder «0 Tage», das ist richtig) |
| Nu Validator (validator.w3.org/nu mit der Live-Adresse) | 0 HTML-Fehler; unverändert 6 CSS-Meldungen `offset-*` und 2 Warnungen |
| axe oder Lighthouse, Barrierefreiheit | `label-content-name-mismatch` ist weg. Die Kontrastmeldung zum Satz bleibt, solange Option B fehlt bzw. aus dem oben genannten Grund. |
| `/projekte/qv-assistent/` | unverändert, sha256 `1d8c7cb7…` |
| Sichtprüfung am Handy und Desktop | Garten, Video und Hut wie bisher. Blüten und Bewegung laufen; mit «Bewegung reduzieren» ruhig. Kontaktknopf, QV-Karte und mobile Ansicht unverändert. Mit Option B wie im Vorher/Nachher-Bild. |

Hier bereits automatisch geprüft (`pruefung/vergleich.js`, live gegen Variante, Desktop 1440 px und Handy 390 px), für Paket A und für Option B jeweils grün:

- 495 Elemente gleich gross und gleich platziert, 25 Links gleich, JSON-LD gleich
- Video-Quelle gleich (Cloudflare, AV1)
- html-Klassen bei reduzierter und normaler Bewegung gleich
- Satz in 50 Wörter zerlegt, Blüten-Leinwand aktiv
- keine Fehler in Konsole und Netzwerk

## Restliste (begründet)

| SEORCH-Meldung | Befund | Entscheid |
| --- | --- | --- |
| 2 img ohne alt | Beide haben bewusst `alt=""`: das Gartenbild hinter dem Hero und eine dekorative schwebende Karte, beide in `aria-hidden`-Bereichen. Das ist für Schmuckbilder richtig. Alle inhaltlichen Bilder haben einen Alt-Text. | keine Änderung |
| 18 img ohne title | `title` ist weder für Barrierefreiheit noch für Google nötig. Tooltips wären doppelt zum Alt-Text und auf Touch und Tastatur nicht erreichbar. | keine Änderung (wie gewünscht) |
| 8 W3C-Fehler | Live heute: 0 HTML-Fehler. 6 Meldungen betreffen `offset-path`, `offset-distance` und `offset-rotate`: Standard-Eigenschaften (CSS Motion Path), die alle aktuellen Browser kennen, nur der Validator nicht. Sie bewegen das Symbol «Bewegung». Dazu 2 Warnungen zu `--` in Entwicklerkommentaren (nur für XML relevant). | keine Änderung; Auslagern würde die Meldungen nur verstecken |
| 111 Inline-Style-Attribute | 102 setzen nur CSS-Variablen (Verzögerung, Weg, Drehung, Sonnenstrahlen) je Element. 9 platzieren Teile einer kleinen Illustration. Gültiges HTML; Klassen dafür würden die Datei grösser machen. | keine Änderung |
| Inline-CSS und 3 Inline-JS-Bereiche | 1 × CSS (38 508 B), 2 Skripte (20 954 B und 6 207 B), 1 × JSON-LD (2 841 B, bleibt inline). Bewertung siehe unten. | derzeit nicht auslagern |
| HTML ca. 91,5 KB | 98 097 B roh, 29 272 B übertragen (gzip). Grösse ist kein Rankingfaktor. PageSpeed mobil laut deiner Ausgangslage vom Morgen 100/100 (Labortest, hier nicht neu gemessen). | keine Änderung |
| Textquote 4,31 % | Nachgemessen rund 4,2 %. Eine Designseite mit viel Markup; keine Rankinggrösse. | kein künstlicher Text (wie gewünscht) |
| kein Wikipedia-Backlink | Nicht steuerbar. Ein eigener Eintrag widerspräche den Wikipedia-Regeln zu Relevanz und Eigendarstellung. | kein Eintrag (wie gewünscht) |
| Last-Modified 0 Tage | Der Header ist korrekt (Zeit des Uploads). Der Server beantwortet `If-Modified-Since` und `If-None-Match` mit 304. «0 Tage» heisst nur «heute hochgeladen». | keine Änderung |
| Kontaktknopf-Name (axe) | echter Befund, WCAG 2.5.3 | **Paket A** |
| Kontraste (axe und Messung) | echte Befunde, WCAG 1.4.3, aber sichtbar | **Option B**, Freigabe nötig |

## CSS und JS auslagern – Bewertung

Getestet wurde eine Variante mit `style.css`, `app-1.js` und `app-2.js` an denselben Stellen; das JSON-LD blieb inline. `pruefung/vergleich.js` war bei Desktop und Handy in allen Punkten gleich wie live. Es geht also ohne Funktionsverlust. Trotzdem lohnt es sich derzeit nicht:

- **Speicher:** heute 24 Blöcke, ausgelagert 26 Blöcke (index.html 32 483 B, style.css 38 508 B, Skripte 20 954 B und 6 207 B). Das sind 8 KiB mehr bei kaum freiem Speicher.
- **Upload-Reihenfolge:**
  - Werden die neuen Dateien zuerst hochgeladen, liegen kurz rund 72 KiB doppelt.
  - Wird die index.html zuerst ersetzt, ist die Seite bis zum Ende ohne Gestaltung und ohne Skripte.
  - Bricht ein Upload wegen Speicher ab, bleibt sie kaputt.
- **Laden:** Erstbesuch mit 3 Anfragen mehr, davon eine CSS-Anfrage, die das erste Zeichnen blockiert. Komprimiert (gzip -9) sind es zusammen 29 790 B statt 29 196 B.
- **Nutzen:**
  - Es gibt keine Cache-Regeln (siehe Vorschlag vom Mittag), und die QV-Seite nutzt dieses CSS nicht. Ein Wiedererkennungs-Vorteil entsteht also kaum.
  - Für Google spielt inline oder extern keine Rolle.
- **Wann sinnvoll:** wieder prüfen, wenn Speicher frei ist (z. B. Vorschlag B vom Mittag) und mehrere Seiten dasselbe CSS teilen.
- **Nachbauen:** `python3 -I pruefung/varianten.py <Ordner ausserhalb des Repos>` schreibt die getestete Variante (`index.html`, `style.css`, `app-1.js`, `app-2.js`). Sie gehört bewusst nicht zur Lieferung.

## Inhalt dieses Ordners

| Pfad | Inhalt |
| --- | --- |
| `basis-live/` | Live-Stand 13:32 GMT mit Kopfzeilen (`kopf-*.txt`) |
| `patch/` | Paket A: `index.html`, `index.html.diff`, `LIESMICH.txt` (Kleinpatch-Paket zum Hochladen) |
| `option-kontrast/` | Paket A + Option B: `index.html`, `index.html.diff` (A → B), `vorher-nachher.jpg` |
| `pruefung/` | `varianten.py` (baut Patch und Option aus der Baseline, prüft deren SHA), `vergleich.js`, `a11y.js`, `kontrast.js`, `satz-positionen.js`, `option-bilder.js/.py`, Rohresultate in `roh/` |

**Erneut prüfen** (aus diesem Ordner; Playwright mit Chromium, dazu `axe-core` und `pngjs` im `NODE_PATH`):

```bash
python3 -I pruefung/varianten.py
```

```bash
node pruefung/vergleich.js patch/index.html
```

```bash
node pruefung/a11y.js patch
```

```bash
node pruefung/kontrast.js option
```

```bash
node pruefung/satz-positionen.js option
```

```bash
java -jar vnu.jar --format text option-kontrast/index.html
```

Die Ergebnisse vom 7.12. liegen in `pruefung/roh/` (`nu.log`, `a11y-*.json`, `kontrast-*.json`, `satz-positionen-*.log`, `vergleich.log`).

## Nicht ausgeführt

- **Online-Validator von W3C:** nicht benutzt. Lokal lief dieselbe Engine (vnu.jar 26.11.28).
- **SEORCH selbst:** Den Neulauf machst du separat.
- **Echte Geräte und Hilfsmittel:** Safari auf iPhone und Firefox nicht getestet, nur Chromium; kein Screenreader, nur automatische Prüfung.
- **Upload-Prüfungen:** erst nach Freigabe und Upload.
