# Werkzeuge

Alle Skripte laufen mit Python 3. Für die Website selbst braucht es keines: Die fertigen Bilder liegen schon in `../assets/` und `../logo/`, und der Ordner `tools/` kommt nicht auf den Server (die `.htaccess` sperrt ihn ohnehin).

| Skript | Wofür | Braucht |
| --- | --- | --- |
| `01` bis `07` | Emblem, Masken, Texturen, Wandbilder und Vorschaubild der Website erzeugen, siehe «Bilder der Website erzeugen» | Pakete aus `requirements.txt`, Quellbild, EDSR-Modell |
| `08_referenzbilder.py` | Fotos eines Referenzprojekts aufbereiten und die Karte für `referenzen.html` ausgeben | Pillow |
| `09_fotoplatz.py` | Ein Foto für einen Fotoplatz (Startseite, Wer wir sind) aufbereiten und das `<img>` ausgeben | Pillow (und `08_referenzbilder.py` daneben) |
| `kontakt_eintragen.py` | Telefon und WhatsApp auf allen Seiten eintragen oder WhatsApp endgültig entfernen (`--ohne-whatsapp`, zurück nur über Git); ohne `--schreiben` nur ein Probelauf | nur Python ab 3.9 |
| `pruefen.py` | Die Website vor dem Hochladen prüfen; liest nur, ändert nichts | nur Python ab 3.9 |

Die Werkzeuge 08, 09, `kontakt_eintragen.py` und `pruefen.py` laufen im Ordner der Website (`python3 tools/…`). Anleitungen stehen im README der Website («Referenzen ergänzen», «Echte Fotos einsetzen», «Telefon und WhatsApp eintragen»), die Reihenfolge bis zum Livegang in `../docs/LIVEGANG.md`. Jedes Werkzeug zeigt mit `--help` alle Optionen. Pillow allein lässt sich so installieren:

```bash
python3 -m pip install Pillow
```

## Website prüfen

Während der Arbeit, im Ordner der Website:

```bash
python3 tools/pruefen.py
```

Vor jedem Hochladen auf die Live-Website, vor und nach dem Livegang, mit `--livegang` (`../docs/LIVEGANG.md`, P0, Schritt 8): Dann gelten offene Punkte, die so nicht auf die Live-Website dürfen, als FEHLER, zum Beispiel sichtbare Platzhalter in den Rechtstexten, auch der Prüfvermerk zu WhatsApp in der Datenschutzerklärung, sobald WhatsApp eingetragen ist. Hochladen erst, wenn dieser Lauf keinen FEHLER meldet.

```bash
python3 tools/pruefen.py --livegang
```

Die Ausgabe ordnet die Meldungen nach FEHLER, WARNUNG und HINWEIS, wo möglich mit Datei und Zeile. Der Rückgabewert ist 1, sobald es mindestens einen FEHLER gibt, sonst 0.

Bei jedem Lauf vergleicht `pruefen.py` auch die Hashes (`'sha256-…'`) der Content-Security-Policy in der `.htaccess` mit den Inline-Skripten der Seiten (heute je eines im `<head>`), auch in der auskommentierten Beispielzeile. Passt ein Hash nicht mehr, etwa nach einer Änderung an einem dieser Skripte, nennt die Meldung den richtigen: als WARNUNG, solange die Zeile auskommentiert ist oder als `Content-Security-Policy-Report-Only` nur meldet, und als FEHLER, sobald sie als `Content-Security-Policy` blockiert. Mitgezählt werden die `<script>`-Elemente ohne `src` (in SVG ohne `href`), die der Browser gegen die CSP prüft, auch `type="module"`, `type="importmap"`, `type="speculationrules"` und `<script>` in SVG (dort mit aufgelösten Zeichenreferenzen wie `&gt;`, wie im Browser); Datenblöcke wie JSON-LD und `<script>` in MathML nicht. Ein `<script>` in SVG, dessen Quelltext das Werkzeug nicht sicher bestimmen kann (etwa mit «`</script>`» in einem Kommentar), meldet es als WARNUNG. Nicht geprüft werden Ereignisattribute wie `onclick` und `<script>` in SVG-Elementen, die in HTML nur Text enthalten (etwa `<title>`, `<style>` oder `<textarea>`); beides hat die Website nicht. Fehlen einem Hash nur die Füllzeichen «=» am Ende, sagt die Meldung das: Chromium führt das Skript damit aus, andere Browser können es blockieren.

## Bilder der Website erzeugen (Schritte 01 bis 07)

Mit diesen Skripten sind Emblem, Masken, Texturen, Wandbilder und Vorschaubild entstanden.

### Voraussetzungen

- Python 3 mit den Paketen aus `requirements.txt`
  ```bash
  python3 -m pip install -r requirements.txt
  ```
- Das Quellbild: der Screenshot des Instagram-Profilbilds (921 × 2000 px). Es liegt nicht im Repository. Ablegen zum Beispiel unter `quelle/profilbild.jpg`.
- Das EDSR-Modell für die zweifache Vergrösserung, `EDSR_x2.pb`, aus dem Projekt Saafke/EDSR_Tensorflow auf GitHub (Ordner `models`). Ablegen unter `models/EDSR_x2.pb`.

`work/`, `models/` und `quelle/` sind in `.gitignore` eingetragen.

### Ablauf

Alle Befehle im Ordner `tools/` ausführen:

```bash
python3 01_emblem_freistellen.py quelle/profilbild.jpg --modell models/EDSR_x2.pb
```

```bash
python3 02_ebenen_masken.py
```

```bash
python3 03_mitte_synthetisieren.py
```

```bash
python3 04_texturen.py
```

```bash
python3 05_export_website.py
```

```bash
python3 06_wand_texturen.py
```

```bash
python3 07_vorschaubild.py
```

| Schritt | Was passiert |
| --- | --- |
| 01 | Schneidet das runde Emblem subpixelgenau aus dem Screenshot aus (Kreismitte und Radius sind auf diesem Screenshot gemessen), vergrössert es mit EDSR auf 1216 × 1216 px und zentriert es exakt. |
| 02 | Leitet die Bildmasken für G, diagonalen Strich, T, CONCRETO, SWISS (mit den roten Linien) und Schweizerkreuz aus dem Original ab. Die Regionen sind von Hand vermessene Polygone; innerhalb jeder Region entscheidet die Helligkeit des Originals. `work/out/overlay.png` zeigt die Ebenen farbig zur Kontrolle. |
| 03 | Erzeugt die Betonmitte ohne Schrift. Sie ist am Anfang der Logoanimation zu sehen, bevor G, Strich und T erscheinen. |
| 04 | Erzeugt die Betontexturen der Materialansicht (Sichtbetonfläche, Schnittfläche, Vorher-Nachher-Probe). Alles ist prozedural und ohne fremde Bilder; feste Startwerte ergeben bei jedem Lauf dieselben Bilder. |
| 05 | Exportiert alles in die Website: freigestelltes Emblem ohne Schweizer Flagge (WebP und transparentes PNG, dazu das PNG mit Flagge), Ring mit Bewegungsunschärfe für die schnelle Drehung auf Laptop und Tablet, Betonmitte, Masken, Texturen, Korn (`grain.webp`, verlustfrei) und Icons. Die Flagge wird durch Beton und Geröll links und rechts daneben ersetzt, im Emblem wie in der Betonmitte; ihre Maske wird nicht mehr exportiert. Schreibt ausserdem `work/web/layers.css` mit der Lage der Ebenen. |
| 06 | Erzeugt die beiden Wandflächen für das Materialbeispiel «Montage & Renovation» und schreibt sie direkt nach `../assets/img/`: eine alte, gestrichene Innenwand mit drei Dübellöchern und einem Riss (`wand-alt`) und dieselbe Wand frisch gestrichen (`wand-neu`), je in 1200 × 900 und 800 × 600 px. Prozedural, mit festen Startwerten. Braucht weder Quellbild noch Modell. Verschieben sich die Löcher oder der Riss (`HOLES`, `CRACK`), die Regeln `.mo__patch` in `../assets/css/styles.css` anpassen. |
| 07 | Erzeugt das Vorschaubild für geteilte Links (`og:image`, 1200 × 630 px) und schreibt es nach `../assets/img/og-image.jpg`: links die drei Leistungen aus der Bio, «Beton ist unser Element.», Firmenname und Domain, rechts das Emblem in seiner runden Vertiefung, dazu die Schnittlinie im Winkel von 27,4°. Braucht nur das fertige Emblem und das Korn aus `../assets/img/`. Schrift: Arial, wenn vorhanden, sonst die gleich breite Liberation Sans (mit `--schrift` und `--schrift-normal` wählbar). |

Ändern sich die Masken, die Regeln `.emblem__el--*` und `.emblem__core` in `../assets/css/styles.css` durch den Inhalt von `work/web/layers.css` ersetzen.

Mit `--work <ordner>` lässt sich ein anderer Arbeitsordner wählen, mit `--ziel <ordner>` (Schritte 05 bis 07) ein anderer Ausgabeordner, etwa zum Vergleichen, ohne die Website zu überschreiben.
