# Vorschlag Bilder, Cache und Speicher (Entwurf – nicht live)

Separat vom SEO-Entwurf. Nichts davon ist umgesetzt. Das Garten-Design bleibt unberührt: Porträt, Karten, mobile Anordnung, Originalvideo über Cloudflare, Rückfall-Video und reduzierte Bewegung. Das Video wird weder neu kodiert noch verschoben.

## Messung (Live-Startseite, 7.12.2026)

Seite einmal ganz durchgescrollt, reduzierte Bewegung, Chromium.

| Gerät | Anfragen | Bilddaten | davon zu gross geliefert (grob) |
| --- | --- | --- | --- |
| Handy 390 px, 3-fache Dichte | 15 | 2 737 808 B | ca. 645 KB |
| Desktop 1440 px, 2-fach | 19 | 3 652 448 B | ca. 614 KB |
| Desktop 1440 px, 1-fach | 19 | 3 064 472 B | ca. 700 KB |

- Die schwebenden Karten im Hero kommen in 1440 px (Handykarten in 630 px). Gross dargestellt werden sie höchstens rund 320 px (Handykarten rund 100 px). Damit sind sie 2,3- bis 7-mal breiter als nötig.
- Keine Datei von ardit.ch hat eine `Cache-Control`-Angabe, und alle `.webp`-Dateien kommen ohne `Content-Type`.
- Ein Besuch gleich danach lädt nichts neu, weil der Browser die Frische selbst schätzt. Ist diese Schätzung abgelaufen, fragt er alle 15 bis 19 Dateien neu an.

## A) Hero-Karten verkleinern (spart Ladezeit und Speicher)

Die Karten werden auf 960 px verkleinert, die Handykarten auf 320 px. Die Dateien bekommen neue Namen, und sieben `src` in der index.html werden angepasst.

| Datei | heute | Vorschlag |
| --- | --- | --- |
| portrait-1440.webp | 287 350 B | portrait-960.webp 105 280 B |
| kmuwebstudio-hero-1440.webp | 105 392 B | 42 868 B |
| qv-hero-1440.webp | 69 164 B | 29 302 B |
| kmuwebstudio-blue-1440.webp | 61 152 B | 27 388 B |
| hkba-hero-1440.webp | 56 354 B | 26 188 B |
| hkbd-phone-630.webp | 52 036 B | 320 px: 16 684 B |
| kmuwebstudio-phone-630.webp | 42 846 B | 320 px: 14 272 B |
| **Summe** | **674 294 B** | **261 982 B (−412 312 B)** |

- **Wirkung:** Jeder Erstbesuch der Startseite lädt rund 412 KB weniger, auf allen Geräten.
- **Speicher:** Auf dem Server werden rund 343 KB frei, nicht 412 KB. `qv-hero-1440.webp` (69 164 B) muss bleiben, weil die neue Projektseite das Bild am Desktop rund 1000 px breit zeigt; 960 px wären dort sichtbar weicher. Neben der 1440er-Datei kommt also `qv-hero-960.webp` (29 302 B) für die Startseite dazu.
- **Qualität:** Den Hero-Block gegen das Original gerendert:
  - SSIM 0,990 am Handy (3-fach)
  - SSIM 0,989 am Desktop (2-fach)
  - SSIM 0,983 am Desktop (1-fach)
  - mittlere Abweichung rund 1 von 255 Stufen; im Bildvergleich nicht zu unterscheiden
- **Mitzuändern:**
  - `image` der Person im JSON-LD der Startseite: `portrait-1440.webp`
  - Die Projektseite bleibt bei `qv-hero-1440.webp`, deshalb muss dort nichts angepasst werden.
- **Nicht enthalten:** `hat-2x.webp`, `hat-mask-2x.webp` und `head-600.webp`. Sie sind Teil von Animationen und nicht gemessen.

## B) 2560er-Desktopaufnahmen streichen (Speicher)

Die vier Dateien `*-desktop-2560.webp` belegen 1 853 500 B. Gemessen lädt sie der Browser nur ab 3-facher Pixeldichte am Desktop:

- 1440 px bei 1-facher Dichte: 1280er-Variante
- 1440 px und 1920 px bei 2-facher Dichte: 1920er-Variante
- nur 1440 px bei 3-facher Dichte: 2560er-Variante

Werden sie aus den vier `srcset` und vom Server entfernt, sind 1,85 MB frei. Ein Retina-Mac sieht keinen Unterschied. Auf seltenen Desktops mit 3-facher Dichte erscheint die 1920er-Aufnahme leicht vergrössert.

## C) Cache-Regeln und WebP-Typ (.htaccess)

- **Datei:** `htaccess-ergaenzung.txt`. Sie ergänzt die bestehende .htaccess und ersetzt sie nicht.
- **Wirkung:**
  - `.webp` kommt mit dem Typ `image/webp`.
  - Bilder und Videos bleiben 7 Tage im Browser.
  - HTML, Sitemap und robots.txt werden immer neu geprüft.
- **Speicher:** rund 1 KB.
- **Nutzen:** klein, aber messbar. Wiederkehrende Besuche innerhalb von 7 Tagen brauchen 0 statt 15 bis 19 Rückfragen an den Server.
- **Risiko:** Erlaubt das Hosting diese Befehle nicht, antwortet die Seite mit Fehler 500. Darum sofort nach dem Upload testen; die Befehle stehen in der Datei.

## D) Nicht verlinkte Dateien auf dem Server

Die Startseite verweist auf rund 8,82 MB:

- 34 Bild- und Symboldateien: 8 537 050 B
- index.html: 97 570 B
- garden-live-*.mp4: 108 891 B
- og.jpg: 77 930 B
- robots.txt und sitemap.xml

Das Infomaniak-Panel zeigt 10,46 MB belegt. Rund 1,6 MB liegen also vermutlich in Dateien ohne Verweis, zum Beispiel in alten Fassungen. Bitte zuerst im WebFTP ansehen und nichts blind löschen.

## Reihenfolge, falls gewünscht

1. C zuerst: klein und sofort prüfbar.
2. Dann B: der grösste Speichergewinn, ohne sichtbare Änderung auf üblichen Geräten.
3. Dann A.

Mit B und A zusammen werden rund 2,2 MB frei (1 853 500 B + 343 148 B). Damit wäre Platz für:

- das QV-eigene Vorschaubild (55,8 KB)
- weitere Projektseiten (je rund 12 KB)
- auf Wunsch den Video-Kompromiss aus der letzten Lieferung
