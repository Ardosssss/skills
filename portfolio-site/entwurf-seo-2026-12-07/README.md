# Entwurf – nicht live: SEO/GEO für ardit.ch (Stand 7.12.2026)

> **Entwurf – nicht live.**
> - Auf ardit.ch ist nichts hochgeladen.
> - Es wurde nichts gemergt und nichts bei Google eingereicht.
> - Es gab keinen Kontakt mit Dritten.
> - Zweig: `entwurf/seo-qv-assistent`, abgezweigt von `apple-skill`.

Ziel: ardit.ch soll auch über konkrete Projekte gefunden werden, und KI-Antworten sollen die Seite richtig einordnen. Erster Schritt ist eine eigene Projektseite für den QV-Assistenten. Sie zielt auf die Suchabsicht «QV-Vorbereitung Kaufleute EFZ».

## Inhalt dieses Ordners

| Pfad | Inhalt |
| --- | --- |
| `neu/projekte/qv-assistent/index.html` | Neue Projektseite, 12 252 B. Alle Texte stehen im HTML. |
| `neu/index.html` | Live-Startseite vom 7.12.2026 mit drei kleinen Änderungen, 98 043 B (+473 B) |
| `neu/sitemap.xml` | Sitemap mit zwei Adressen |
| `patch/` | Diffs gegen den Live-Stand: `index.html.diff` und `sitemap.xml.diff` |
| `vorschau/` | Aufnahmen. Das rote Band «Entwurf – nicht live» ist nur in den Bildern, nicht in den Dateien. |
| `pruefung/` | Prüfskripte und Resultate. Die Roh-Aufnahmen sind nicht im Zweig. |
| `vorschlag/` | Separater Vorschlag zu Bildern, Cache und Speicher (nicht umgesetzt) und das optionale Vorschaubild `og-qv-assistent.jpg` |
| `basis-live/` | Live-Stand vom 7.12.2026 als Referenz und Rückweg |

## Grundlage: Live-Stand, nicht der Repo-Stand

| Datei | Grösse | sha256 |
| --- | --- | --- |
| `basis-live/index.html`: live, Last-Modified 7.12.2026 09:53:17 GMT | 97 570 B | `85d92ed12fce65a4c1fb867d2198a2a3a8c63768fb3123f694d281d8df2d8632` |
| `basis-live/robots.txt` | 62 B | `5c72356e56b91d42fae02b07b68fc9c18fcd571ba4ffff5bff830879bf805c14` |
| `basis-live/sitemap.xml`: lastmod 2026-11-22 | 194 B | `b638f508d977c386fc1ed73739b3a472f1d4e650ea4e872343cdade5a307d18a` |
| `neu/index.html` | 98 043 B | `6d5e831b0d272e838c9ec899760361f2d7020d8f41f1ac41fe7578b3f576a2c7` |
| `neu/projekte/qv-assistent/index.html` | 12 252 B | `1d8c7cb707501cc669773972210c72fea0c981fff7e30d53e8d51e15ef7bfea4` |
| `neu/sitemap.xml` | 300 B | `d1ba98257144c51a7ef1e6cd66a27a6f869fa8bf5b315157b0abdb460240e8c8` |

Die Repo-Datei `portfolio-site/index.html` (Commit 6fb913e, 86 426 B) ist älter als die Live-Version. Ihr fehlt unter anderem die Videoeinbindung über Cloudflare:

- Quelle `ardit-garten-medien.pages.dev`
- Rückfall-Video `garden-live-*.mp4`
- Poster `garden-live-d/m.webp`

Der Entwurf baut deshalb nur auf dem Live-Stand auf. Die Repo-Datei blieb unberührt.

## Änderungen

**1. Neue Seite `/projekte/qv-assistent/`**

- **Kopf:**
  - Title (62 Zeichen) und Description (150 Zeichen)
  - Canonical `https://ardit.ch/projekte/qv-assistent/`
  - Open Graph und Twitter mit dem bestehenden `og.jpg`
- **Strukturierte Daten:**
  - `WebPage` mit `BreadcrumbList`
  - `WebApplication` mit der `@id` `https://ardit.ch/projekte/qv-assistent/#app` und `creator` → `https://ardit.ch/#person`
  - Person-Knoten mit derselben bestehenden `@id`, ohne `sameAs`
  - Ohne Preis, Bewertung, Nutzerzahlen und Partner
- **Inhalt:**
  - H1 «QV-Assistent» mit der Unterzeile «Lern-App zur QV-Vorbereitung für Kaufleute EFZ» (beides in der H1) und eine kurze Einleitung
  - Zielgruppe mit den Handlungskompetenzbereichen b, c und e
  - Sechs geprüfte Funktionen
  - Anwendungsfall in fünf Schritten: Die Schritte 1 und 2 sind öffentlich nachvollziehbar, ab Schritt 3 braucht es einen persönlichen Prüfungs-Code.
  - «Mein Beitrag» in Ich-Form
  - Links zu qv-assistent.ch und zurück zum Portfolio
  - Ein Satz zu HKBa Coach und HKBd Coach
- **Was nicht drin ist:**
  - keine Testerzahlen, Resultate oder Partnerschaften
  - kein von qv-assistent.ch kopierter Text
- **Bilder:** Die Seite nutzt nur bestehende Bilder (`qv-hero-1440.webp`, `og.jpg`, Icons). Es kommen 0 B Bilddaten dazu.

**2. Startseite: drei Stellen, siehe `patch/index.html.diff`**

- Die QV-Karte bekommt einen zweiten Knopf «Projektseite» → `/projekte/qv-assistent/`.
- Drei CSS-Zeilen für diesen Knopf.
- Im JSON-LD bekommt der QV-Eintrag die `@id` `https://ardit.ch/projekte/qv-assistent/#app`. Damit verweisen Startseite und Projektseite auf dieselbe App.

Unverändert bleiben:

- Title, Description, Canonical, Person-`@id` `https://ardit.ch/#person` und `dateModified`
- beide Skripte (bytegleich), Video-Lader, Porträt, Karten, Garten und reduzierte Bewegung

**3. `sitemap.xml`:** zwei Adressen mit Schrägstrich am Ende, `lastmod` 2026-12-07.

**4. `robots.txt`:** unverändert, weil es keinen Befund gibt. Die Datei erlaubt alles und nennt die Sitemap. Diese Crawler dürfen zugreifen und erhalten 200:

- Googlebot und Bingbot
- GPTBot und OAI-SearchBot
- ClaudeBot und PerplexityBot

## Hochladen – erst nach Freigabe

**Vorher prüfen:**

1. Ist die Live-Startseite noch dieselbe? Der Befehl muss `85d92ed1…` ergeben:
   ```bash
   curl -s https://ardit.ch/ | shasum -a 256
   ```
   Wenn nicht, `neu/index.html` **nicht** hochladen. Stattdessen die drei Stellen aus `patch/index.html.diff` in die aktuelle Datei übertragen.
2. Reicht der Speicher? Die Projektseite braucht 3 Blöcke à 4 KiB, dazu kommen zwei neue Ordner. Das sind rund 20 KiB. Startseite (+473 B) und Sitemap (+106 B) bleiben in ihren bisherigen Blöcken. Frei waren rund 25 KB, das reicht knapp.

**Datum:** Erfolgt der Upload nicht am 7.12.2026, vorher auf das Upload-Datum setzen:

- `neu/sitemap.xml`: beide `<lastmod>`
- Projektseite: `datePublished` und `dateModified` im JSON-LD
- Startseite: `dateModified` der ProfilePage

Der Fusstext «Stand: Dezember 2026» passt bis Ende Dezember.

**Reihenfolge im WebFTP:**

1. Ordner `projekte` anlegen, darin den Ordner `qv-assistent`.
2. `neu/projekte/qv-assistent/index.html` in den Ordner `qv-assistent` laden.
3. https://ardit.ch/projekte/qv-assistent/ im Browser ansehen.
4. `neu/index.html` als `index.html` in den Hauptordner laden. So verlinkt die Startseite erst, wenn die Projektseite schon steht.
5. `neu/sitemap.xml` als `sitemap.xml` in den Hauptordner laden.

**Rückweg:**

1. `basis-live/index.html` und `basis-live/sitemap.xml` wieder hochladen.
2. Den Ordner `projekte` löschen.

### Nach dem Hochladen prüfen

```bash
curl -s -o /dev/null -w '%{http_code}\n' https://ardit.ch/projekte/qv-assistent/
```
Erwartet: 200.

```bash
curl -s -o /dev/null -w '%{http_code} %{redirect_url}\n' https://ardit.ch/projekte/qv-assistent
```
Erwartet: 301 auf die Adresse mit Schrägstrich.

```bash
curl -s -o /dev/null -w '%{http_code} %{redirect_url}\n' http://www.ardit.ch/projekte/qv-assistent/
```
Erwartet: 301 auf `https://ardit.ch/projekte/qv-assistent/`. Heute leitet der Server Pfade so weiter (geprüft mit `og.jpg`).

```bash
curl -s -o /dev/null -w '%{http_code}\n' https://ardit.ch/projekte/
```
Erwartet: 403 oder 404, keine Dateiliste. Erscheint eine Liste, `Options -Indexes` in die .htaccess eintragen und die Seite danach sofort auf Fehler 500 prüfen.

```bash
curl -s https://ardit.ch/sitemap.xml
```
Erwartet: zwei `<loc>`-Einträge.

Dazu im Browser auf Handy und Desktop prüfen:

- Die QV-Karte zeigt zwei Knöpfe.
- Der Garten und das Video laufen wie bisher.
- Die Projektseite zeigt das Bild.
- Der Speicher im Infomaniak-Panel reicht noch.

## Google Search Console: Reihenfolge

Nichts davon ist erfolgt.

1. **Sitemaps:** `https://ardit.ch/sitemap.xml` einreichen. Erwartet werden der Status «Erfolgreich» und 2 gefundene Seiten.
2. **URL-Prüfung** `https://ardit.ch/projekte/qv-assistent/`: «Live-URL testen» wählen. Ist die URL verfügbar, «Indexierung beantragen».
3. **URL-Prüfung** `https://ardit.ch/`: «Live-URL testen» und «Indexierung beantragen». Grund: neuer Link und neue `@id`.
4. **Optional, nur durch dich:**
   - den Rich-Results-Test mit der Live-Adresse. Erwartet werden gültige «Breadcrumbs». Ein Software-App-Snippet erscheint bewusst nicht, weil Google dafür Preis und Bewertungen verlangt, und die werden nicht erfunden.
   - Bing Webmaster Tools: die Website aus der Search Console importieren und dieselbe Sitemap einreichen.

## Prüfresultate (7.12.2026)

| Prüfung | Resultat |
| --- | --- |
| Title, Description, Canonical, `og:url`, H1 (`pruefung/pruefen.py`) | ok auf beiden Seiten. Titles und Descriptions sind verschieden. Title, Description und Canonical der Startseite sind gegenüber live unverändert. |
| Strukturierte Daten | JSON gültig. Person-`@id` auf beiden Seiten `https://ardit.ch/#person`, kein `sameAs` an der Person. Beide Seiten teilen dieselbe App-`@id`. |
| Links und Dateien (HTTP-Status vom Live-Server) | Projektseite 12 Ziele, Startseite 47 Ziele: alle erreichbar, alle Sprungmarken vorhanden. Die Projektseite selbst gibt bis zum Upload erwartungsgemäss 404. |
| Sitemap | gültiges XML; die Adressen entsprechen den Canonicals; Datum im Format JJJJ-MM-TT |
| robots.txt und Crawler | unverändert; alle sechs geprüften Crawler sind erlaubt und erhalten 200 |
| HTML-Validierung (html-validate 11.27) | Projektseite: 1 Stilhinweis (doctype klein geschrieben, wie auf der Startseite). Startseite: 11 Hinweise, identisch zu live (siehe unten). |
| Lighthouse 13.7, Projektseite auf lokalem Testserver | Handy 100/100/100/100 (LCP 0,6 s, CLS 0); Desktop 100/100/100/100 (LCP 0,3 s, CLS 0). Restliche Hinweise betreffen Cache-Dauer, fehlende Kompression des Testservers und die Bildgrösse. |
| Darstellung Projektseite (Chromium, 1440 px und 390 px, 2-fach) | kein seitliches Überlaufen, Bild geladen, keine Konsolen- oder Skriptfehler |
| Startseite vorher/nachher (`pruefung/layout-vergleich.js`) | 492 Elemente verglichen, nur der Knopfbereich der QV-Karte weicht ab (Desktop 171 → 336 px breit; Handy gleiche Box) |
| Startseite vorher/nachher (`pruefung/vorschau.js`) | Seitenhöhe gleich (11 963 bzw. 13 023 px). Video-Quelle gleich (Cloudflare, AV1). Mit normaler Bewegung weichen nur der neue Knopf und die animierten Blüten ab. Keine Fehler. |

Die 11 Hinweise auf der Startseite (identisch zu live):

- 9× Inline-Style für Animationswerte
- 1× doctype klein geschrieben
- 1× `aria-label` auf `div.share`

**Nicht ausgeführt:**

- **Google Rich-Results-Test und Schema-Validator:** Das hätte den Entwurf an Dritte geschickt. Nach dem Upload ist es mit der Live-Adresse möglich.
- **Search Console:** Weder Einreichung noch URL-Prüfung; das war ausdrücklich nicht gewünscht.
- **PageSpeed Insights live:** Die Seite ist nicht live.
- **Echte Geräte:** Safari auf dem iPhone und Firefox wurden nicht getestet, nur Chromium.
- **Screenreader:** nur die automatische Prüfung (Lighthouse Barrierefreiheit 100).
- **Prüfungen nach dem Upload:** 200, 301, Ordnerliste und Speicher.
- **Ganzseiten-Aufnahme der Startseite:** Chromium liefert ab rund 8000 px Höhe nur leere Fläche. Als Beleg dienen stattdessen der Layoutvergleich und die Ausschnitte der Karte.

**Erneut ausführen** (aus diesem Ordner; Playwright mit Chromium nötig):

```bash
python3 -I pruefung/pruefen.py
```

```bash
node pruefung/layout-vergleich.js
```

```bash
node pruefung/vorschau.js && python3 -I pruefung/vorschau-bilder.py
```

## Vergleich 2–4 Wochen nach der Veröffentlichung

**Baseline aus deiner Übergabe (20.11.–05.12.2026, 16 Tage):**

- 15 Impressionen und 4 Klicks; alle Klicks kamen über «ardit selimi»
- Position im Schnitt 4,7
- generative Funktionen: 5 Impressionen, 0 Klicks
- 1 indexierte URL
- Sitemap ohne sichtbare Einreichung

**Zeitpunkte:**

- **Nach 2 Wochen:** Indexierung (Seitenbericht und URL-Prüfung), Sitemap-Status und erste Impressionen
- **Nach 4 Wochen:** Vergleich über gleich lange Zeiträume. Die Tage 13 bis 28 nach dem Upload werden mit dem 20.11.–05.12. verglichen.

**Messgrössen in der Search Console** (Leistung → Suchergebnisse):

| Was | Wie | Baseline |
| --- | --- | --- |
| Suchanfragen ohne Namen | Filter «Suchanfrage» → «Benutzerdefiniert (regulärer Ausdruck)» → «Stimmt nicht überein»: `ardit\|selimi` | denselben Filter auch auf den 20.11.–05.12. anwenden (Klicks dort: 0) |
| Neue Projektseiten | Filter «Seite» → «URLs mit»: `/projekte/`; dazu der Tab «Suchanfragen» | 0, die Seite existiert noch nicht |
| Google-KI-Impressionen | dieselbe Ansicht wie in der Baseline | 5 Impressionen / 0 Klicks |
| Indexierte Seiten | Bericht «Seiten» | 1 |

**KI-Antworten** stichprobenartig selbst prüfen:

Dieselben drei Fragen jeweils in ChatGPT (mit Suche), Perplexity und Google (KI-Modus oder KI-Übersicht) stellen, einmal vor dem Upload und einmal nach 4 Wochen:

1. «Wer ist Ardit Selimi?»
2. «Welche Projekte hat Ardit Selimi gebaut?»
3. «Gibt es eine Lern-App zur QV-Vorbereitung für Kaufleute EFZ?»

Dabei notieren:

- Wird ardit.ch oder die Projektseite zitiert?
- Wird der QV-Assistent dir zugeordnet?
- Wirst du als Person beschrieben, nicht als Firma?

Jeweils einen Screenshot mit Datum ablegen.

**Erwartung:** Bei 15 Impressionen in 16 Tagen sind nach 2–4 Wochen kleine Zahlen realistisch. Erstes Ziel sind eine indexierte Projektseite und die ersten Impressionen ohne Namen.

## Später: Seiten für HKBa und HKBd (nur Skizze)

**`/projekte/hkba-coach/`**

- Suchabsicht etwa «Leistungsziele Kaufleute EFZ üben» oder «HKB a üben»
- Idee für die H1: «HKBa Coach – Lern-App für die Leistungsziele der KV-Ausbildung»

**`/projekte/hkbd-coach/`**

- Suchabsicht etwa «HKB d Kunden- und Lieferantenbeziehungen üben»
- Idee für die H1: «HKBd Coach – Lern-App für Kunden- und Lieferantenbeziehungen»

**Vorher prüfen:**

- Was zeigen hkba.live und hkbd.live öffentlich, und was geht ohne Zugang? Daraus ergibt sich der Anwendungsfall.
- Zahlen aus den Karten (zum Beispiel «über 100 Ziele») im Code oder in der App bestätigen.
- Die offizielle Bezeichnung des Kompetenzbereichs übernehmen.
- Den eigenen Beitrag beschreiben.

**Aufbau:**

- Gleiche Vorlage wie die QV-Seite, je rund 12 KB.
- Die Seiten verlinken sich gegenseitig.
- Auf der Startseite bekommt jede Karte einen Knopf «Projektseite».
- Jede App bekommt eine eigene `@id`.
- Die Sitemap bekommt zwei weitere Einträge.

**Speicher:** je rund 16 KiB (3 Blöcke plus Ordner), also erst nach dem Freiräumen (siehe `vorschlag/`).

## Befunde ausserhalb dieses Entwurfs

Hier wurde nichts geändert.

1. **QV-Karte auf der Startseite und App:** Dort steht «PDF-Export der Lösungen». Laut Code exportiert die App aber die Prüfung als PDF, mit Ausgangslage, Teilaufgaben, Punkten und Bewertungskriterien. Die Projektseite beschreibt es richtig; die Karte ist unverändert.
2. **qv-assistent.ch:**
   - `/impressum`, `/datenschutz` und `/agb` zeigen nur die Startseite.
   - `/sitemap.xml` fehlt («Not found»).
   - `<html lang="en">` statt `de-CH`.
   - Im Kopf steht noch ein Vorlagen-Kommentar («TODO: Set the document title …»).
   - robots.txt ist in Ordnung.
3. **Startseite live:** `aria-label` auf `div.share` ohne Rolle. Screenreader ignorieren das; mit `role="group"` wäre es behoben. Ein kleiner, bestehender Punkt.

## Offene Entscheidungen

1. **Social-Vorschaubild der Projektseite:**
   - entweder das bestehende `og.jpg` (Porträt und Projekte, 0 B zusätzlich; so ist es im Entwurf)
   - oder das eigene `vorschlag/og-qv-assistent.jpg` (55,8 KB). Dafür muss zuerst Speicher frei werden.
2. **Vorschlag Bilder, Cache und Speicher** (`vorschlag/bilder-cache-speicher.md`):
   - C: .htaccess
   - B: 2560er-Aufnahmen streichen, −1,85 MB Speicher
   - A: Hero-Karten verkleinern, −412 KB pro Erstbesuch

   Ganz, teilweise oder gar nicht umsetzen?
3. **Wortlaut der QV-Karte:** «PDF-Export der Lösungen» in der Karte (und in der App) korrigieren, zum Beispiel zu «Prüfung als PDF speichern»?
