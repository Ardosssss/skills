# Werkzeuge: Logo und Texturen aufbereiten

Mit diesen Skripten entstehen alle Bilder der Website. Für die Website selbst braucht es sie nicht: Die fertigen Bilder liegen schon in `../assets/` und `../logo/`.

## Voraussetzungen

- Python 3 mit den Paketen aus `requirements.txt`
  ```bash
  python3 -m pip install -r requirements.txt
  ```
- Das Quellbild: der Screenshot des Instagram-Profilbilds (921 × 2000 px). Es liegt nicht im Repository. Ablegen zum Beispiel unter `quelle/profilbild.jpg`.
- Das EDSR-Modell für die zweifache Vergrösserung, `EDSR_x2.pb`, aus dem Projekt Saafke/EDSR_Tensorflow auf GitHub (Ordner `models`). Ablegen unter `models/EDSR_x2.pb`.

`work/`, `models/` und `quelle/` sind in `.gitignore` eingetragen.

## Ablauf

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
| 05 | Exportiert alles in die Website: freigestelltes Emblem ohne Schweizer Flagge (WebP und transparentes PNG, dazu das PNG mit Flagge), Ring mit Bewegungsunschärfe für die schnelle Drehung auf Laptop und Tablet, Betonmitte, Masken, Texturen, Korn und Icons. Die Flagge wird durch Beton und Geröll links und rechts daneben ersetzt, im Emblem wie in der Betonmitte; ihre Maske wird nicht mehr exportiert. Schreibt ausserdem `work/web/layers.css` mit der Lage der Ebenen. |
| 06 | Erzeugt die beiden Wandflächen für das Materialbeispiel «Montage & Renovation» und schreibt sie direkt nach `../assets/img/`: eine alte, gestrichene Innenwand mit drei Dübellöchern und einem Riss (`wand-alt`) und dieselbe Wand frisch gestrichen (`wand-neu`), je in 1200 × 900 und 800 × 600 px. Prozedural, mit festen Startwerten. Braucht weder Quellbild noch Modell. Verschieben sich die Löcher oder der Riss (`HOLES`, `CRACK`), die Regeln `.mo__patch` in `../assets/css/styles.css` anpassen. |
| 07 | Erzeugt das Vorschaubild für geteilte Links (`og:image`, 1200 × 630 px) und schreibt es nach `../assets/img/og-image.jpg`: links die drei Leistungen aus der Bio, «Beton ist unser Element.», Firmenname und Domain, rechts das Emblem in seiner runden Vertiefung, dazu die Schnittlinie im Winkel von 27,4°. Braucht nur das fertige Emblem und das Korn aus `../assets/img/`. Schrift: Arial, wenn vorhanden, sonst die gleich breite Liberation Sans (mit `--schrift` und `--schrift-normal` wählbar). |

Ändern sich die Masken, die Regeln `.emblem__el--*` und `.emblem__core` in `../assets/css/styles.css` durch den Inhalt von `work/web/layers.css` ersetzen.

Mit `--work <ordner>` lässt sich ein anderer Arbeitsordner wählen, mit `--ziel <ordner>` (Schritte 05 bis 07) ein anderer Ausgabeordner, etwa zum Vergleichen, ohne die Website zu überschreiben.
