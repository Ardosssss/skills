# Rezept-Pipeline für die Kalorien-Tracking-App

Sammelt kalorienarme Rezepte aus **erlaubten Quellen**, ordnet jede Zutat der
**Schweizer Nährwertdatenbank** zu und berechnet die Nährwerte pro Portion selbst.
Das Ergebnis hat genau das Format der App (Zutaten, «Ausserdem», Schritte,
Nährwerte pro Portion, Einordnung «eiweissreich»/«ballaststoffreich», Tags).

## Starten

```bash
pip install -r requirements.txt
```

```bash
python pipeline.py
```

Beim ersten Start wird die Nährwertdatenbank (≈1 MB) von naehrwertdaten.ch
geladen. Danach prüft die Pipeline 50 Rezepte aus dem Wikibooks-Kochbuch.

| Option | Bedeutung |
|---|---|
| `--max 230` | mehr Rezeptseiten prüfen |
| `--kategorie "Kochbuch/ Gemüsegerichte"` | eigene Wikibooks-Kategorie (mehrfach möglich) |
| `--urls meine_urls.txt` | eigene URLs (Websites mit schema.org/Recipe) |
| `--kontakt "deine@mail.ch"` | Kontakt im User-Agent – Wikimedia bittet darum |

## Ergebnisse (Ordner `ausgabe/`)

| Datei | Inhalt |
|---|---|
| `recipes.json` | übernommene Rezepte im App-Format |
| `recipes.db` | dasselbe als SQLite (Tabellen `rezepte`, `zutaten`) |
| `rejected.json` | abgelehnte Rezepte mit Grund |
| `skipped_sources.json` | nicht abgerufene Quellen (robots.txt, Lizenz, Netzwerk) |
| `zuordnungen.json` | jede Zutatenzeile → Datenbank-Eintrag, Gramm, Methode – zum Kontrollieren |

Rezepte mit `manuelle_pruefung` haben geschätzte Stückgewichte oder unscharfe
Zuordnungen: kurz ansehen, bevor sie in die App gehen.

## Regeln

**Quellen**
- robots.txt wird beachtet, höchstens 1 Anfrage pro Sekunde und Domain, Antworten werden zwischengespeichert.
- Wikibooks-Kochbuch: Lizenz CC BY-SA 4.0. In der App müssen Quelle, Lizenz und Link
  angezeigt werden (steht in `quelle`). Bearbeitete Rezepttexte bleiben unter CC BY-SA.
- Andere Websites: nur mit offener Lizenz im JSON-LD oder mit schriftlicher Erlaubnis
  (`erlaubte_domains.txt`). Sonst wird die Seite übersprungen.
- Keine Fotos.

**Nährwerte**
- Werte der Website werden nie übernommen, sondern aus der Schweizer Nährwertdatenbank
  berechnet (Quellenvermerk ist Pflicht, steht in `naehrwert_quelle`).
- Mengen: g/kg/ml/dl/l direkt, EL = 15 ml, TL = 5 ml (mal Dichte), Stück über Durchschnittsgewichte.
- Wasser, Salz und Pfeffer nach Belieben, Gewürze ohne Menge → «Ausserdem», nicht mitgerechnet.
- Eine Zutat ohne Menge (z. B. «Olivenöl») oder ohne Eintrag in der Datenbank → Rezept wird **abgelehnt**,
  weil die Kalorien sonst falsch wären.

**Auswahl**
| Kriterium | Grenze |
|---|---|
| Hauptgericht | ≤ 500 kcal pro Portion |
| Suppe, Salat, Snack | ≤ 300 kcal pro Portion |
| Zucker | ≤ 25 g pro Portion |
| Mindestens | 4 Zutaten, 2 Schritte, Portionenangabe |
| Duplikat | Titel > 85 % ähnlich oder > 85 % gleiche Zutaten |

Die Grenzen stehen oben in `pipeline.py` und lassen sich dort ändern.

**Einordnung** (wie in der App)
- eiweissreich: mindestens 20 % der Energie aus Protein
- ballaststoffreich: mindestens 3 g Ballaststoffe pro 100 kcal

## Erweitern

- Neue Zutat wird nicht erkannt → Eintrag in `ALIASE` (`naehrwertdb.py`): Begriff → exakter Name aus der Datenbank.
- Stückgewicht fehlt → `STUECKGEWICHT` ergänzen.
- Tests ohne Internet: `python -m pytest tests`
