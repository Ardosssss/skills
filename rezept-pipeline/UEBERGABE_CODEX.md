# Übergabe: Rezept-Pipeline für die Kalorien-Tracking-App

## Kontext
Ich baue eine Kalorien-Tracking-App (Schweiz, deutsch, Schweizer Schreibweise mit «ss», «Rüebli»).
Diese Pipeline sammelt kalorienarme Rezepte aus **erlaubten Quellen**, ordnet jede Zutat der
**Schweizer Nährwertdatenbank** zu, berechnet die Nährwerte pro Portion selbst und speichert sie
im Datenformat der App.

- Repository: `Ardosssss/skills`, Branch `claude/loving-feynman-oou0ye`, Ordner `rezept-pipeline/`
- Sprache: Python 3.11+ (getestet mit 3.13), Abhängigkeiten in `requirements.txt`
  (httpx, pydantic 2, rapidfuzz, openpyxl)

## Stand
Funktioniert und ist mit echten Daten getestet: 230 Wikibooks-Rezepte geprüft, 11 übernommen.
22 Tests laufen grün, ohne Internet.

```bash
cd rezept-pipeline
pip install -r requirements.txt
python pipeline.py --max 230        # lädt beim 1. Start die Nährwertdatenbank (≈1 MB)
python -m pytest tests -q
```

## Dateien
| Datei | Aufgabe |
|---|---|
| `pipeline.py` | Ablauf, pydantic-Datenmodell (App-Format), Nährwertberechnung, Filter, Tags, Einordnung, Ausgabe (JSON + SQLite), Bericht, CLI |
| `zutaten.py` | Zutatenzeile zerlegen («2 mittelgroße Möhren», «Saft von 1 Zitrone», «1 große Tasse … (ca. 250 g)») und in Gramm umrechnen |
| `naehrwertdb.py` | Excel der Nährwertdatenbank laden (Cache als JSON), Zuordnung Zutat → Lebensmittel: `ALIASE`, `STUECKGEWICHT`, `DICHTE_ERSATZ` |
| `quellen.py` | Abrufen mit robots.txt, 1 Anfrage/s pro Domain, Cache. Adapter: Wikibooks-Kochbuch (Wikitext) und beliebige Websites mit schema.org/Recipe (JSON-LD) |
| `tests/test_pipeline.py` | Tests für Zerlegen, Zuordnung, Nährwerte, JSON-LD und Lizenzprüfung |
| `ausgabe/` | Ergebnis des letzten Laufs: `recipes.json`, `recipes.db`, `rejected.json`, `skipped_sources.json`, `zuordnungen.json` |
| `erlaubte_domains.txt` | Domains mit schriftlicher Erlaubnis der Betreiber (aktuell leer) |

## Regeln, die NICHT gebrochen werden dürfen
1. **Nur erlaubte Quellen:** robots.txt beachten. Andere Websites nur mit offener Lizenz im JSON-LD
   (CC BY, CC BY-SA, CC0, Public Domain) oder mit einem Eintrag in `erlaubte_domains.txt`.
   Keine Fotos übernehmen. Höchstens 1 Anfrage pro Sekunde und Domain.
2. **Quellenangabe immer speichern:** URL, Lizenz, Urheber, Abrufdatum (Feld `quelle`).
   Für die Nährwerte gilt der Quellenvermerk der Schweizer Nährwertdatenbank.
3. **Nährwerte nie von der Website übernehmen**, sondern aus der Datenbank berechnen und durch die Anzahl Portionen teilen.
4. **Lieber ablehnen als falsche Kalorien:** Eine Zutat ohne Menge oder ohne Datenbank-Eintrag
   führt zur Ablehnung des Rezepts. Nur Wasser, Gewürze und Kräuter ohne Menge sowie «nach Belieben»
   kommen unter «Ausserdem». Keine Mengen erfinden, keine Fantasie-IDs.
5. **Lieber unbekannt als falsch zugeordnet:** Gibt es keinen passenden Eintrag, wird der Alias auf `None`
   gesetzt (z. B. Kokosmilch → nicht «Milch»).
6. **Grenzen** (oben in `pipeline.py`): Hauptgericht ≤ 500 kcal, Suppe/Salat/Snack ≤ 300 kcal,
   Zucker ≤ 25 g pro Portion, mindestens 4 Zutaten, 2 Schritte und eine Portionenangabe.
   Einordnung: eiweissreich ab 20 % der Energie aus Protein, ballaststoffreich ab 3 g pro 100 kcal.
7. Die Plausibilitätsprüfung und unsichere Schätzungen **markieren** das Rezept (`manuelle_pruefung`),
   sie lehnen es nicht ab.
8. Nach jeder Änderung `python -m pytest tests -q` ausführen. Für jedes neue Verhalten einen Test schreiben.

## Bekannte Grenzen
- Nur 11 von 230 Wikibooks-Rezepten sind vollständig genug. Häufigste Gründe: Mengenangabe fehlt (100×),
  Portionen fehlen (93×), Zutat nicht in der Datenbank (14×).
- Grosse Rezeptseiten (Fooby, Betty Bossi usw.) haben keine offene Lizenz und werden deshalb übersprungen.
- Die Zubereitungstexte sind nur leicht bearbeitet und nicht in eigenen Worten neu geschrieben.
  Für Wikibooks (CC BY-SA) ist das erlaubt, die Texte bleiben aber unter CC BY-SA.
- Stückgewichte («1 Avocado ≈ 150 g») sind Durchschnittswerte. Die Tags glutenfrei und laktosefrei werden nicht vergeben.
- `naehrwerte_pro_100g` ist immer `null`, weil das Endgewicht des Gerichts unbekannt ist.

## Nächste Aufgaben (Vorschlag, nach Priorität)
1. **Zuordnung verbessern:** `ausgabe/zuordnungen.json` und `rejected.json` («Zutat nicht in der Nährwertdatenbank»)
   auswerten und `ALIASE` und `STUECKGEWICHT` ergänzen, nur mit exakten Namen aus der Datenbank.
   Ziel: weniger Ablehnungen ohne falsche Zuordnungen.
2. **Weitere offene Quellen** als Adapter in `quellen.py` anbinden (gleiche Struktur `RohRezept`),
   jeweils mit geprüfter Lizenz.
3. **Optional die Zubereitung in eigenen Worten neu schreiben** lassen (LLM, per Schalter `--umschreiben`
   und API-Schlüssel aus einer Umgebungsvariablen). Mengen und Zeiten dürfen sich dabei nicht ändern.
4. **Import in die App:** ein Seed-Skript, das `ausgabe/recipes.json` in die Datenbank der App schreibt.
   Die App zeigt Quelle, Lizenz und Link pro Rezept an (Pflicht für CC BY-SA).
5. Laktosefrei- und glutenfrei-Tags nur über die Lebensmittelkategorien der Datenbank vergeben, mit Tests.

## Datenformat (gekürzt)
```json
{
  "id": "knoblauchsuppe", "titel": "Knoblauchsuppe",
  "tags": ["Mittagessen", "Abendessen", "Suppe", "Vorkochen", "vegetarisch"],
  "portionen": 4,
  "zutaten": [{"menge": 1, "einheit": "EL", "anzeige": "1 EL (ca. 15 g)", "name": "Vorzugsbutter",
               "gramm": 15, "db_id": 49, "naehrwerte_vollstaendig": true, "original": "1 EL Butter"}],
  "ausserdem": ["Pfeffer aus der Mühle"],
  "schritte": [{"nr": 1, "text": "…", "dauer_min": 15}],
  "naehrwerte_pro_portion": {"kcal": 141, "protein_g": 2.1, "kohlenhydrate_g": 4.6, "zucker_g": 1.3,
    "fett_g": 13, "gesaettigte_fettsaeuren_g": 7.3, "ballaststoffe_g": 0.8, "salz_g": 1.6,
    "unvollstaendig": ["ballaststoffe_g"], "fehlende_zutaten_anzahl": 0},
  "naehrwerte_pro_100g": null,
  "einordnung": [{"label": "eiweissreich", "erfuellt": false, "wert": "6 % der Energie aus Protein",
                  "schwelle": "mindestens 20 % der Energie aus Protein", "hinweis": null}],
  "manuelle_pruefung": ["Gewicht geschätzt (Stückgewicht): 8 - 10 Knoblauchzehen"],
  "quelle": {"url": "…", "website": "de.wikibooks.org", "lizenz": "CC BY-SA 4.0", "lizenz_url": "…",
             "urheber": "…", "bearbeitet": "…", "abgerufen_am": "2026-12-16"},
  "naehrwert_quelle": "Schweizer Nährwertdatenbank V 7.1, BLV, naehrwertdaten.ch (…)"
}
```

## Deine erste Aufgabe
Lies `README.md` und diese Datei, führe die Tests aus und starte dann Aufgabe 1 aus «Nächste Aufgaben».
Melde vorher kurz, welche Aliase du ergänzen willst und welchen Datenbank-Eintrag jeder bekommt.
