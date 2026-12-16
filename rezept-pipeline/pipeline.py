"""Rezept-Pipeline für die Kalorien-Tracking-App.

Holt Rezepte aus erlaubten Quellen, ordnet jede Zutat der Schweizer
Nährwertdatenbank zu, berechnet die Nährwerte pro Portion selbst und
übernimmt nur kalorienarme Rezepte.

Beispiele:
    python pipeline.py                               # 50 Rezepte aus dem Wikibooks-Kochbuch
    python pipeline.py --max 200
    python pipeline.py --urls urls.txt               # eigene Rezept-URLs (JSON-LD)
"""
from __future__ import annotations

import argparse
import json
import re
import sqlite3
import unicodedata
from collections import Counter
from datetime import date
from pathlib import Path
from typing import Optional

from pydantic import BaseModel, Field
from rapidfuzz import fuzz

from naehrwertdb import DB_URL, QUELLENVERMERK, NaehrwertDB
from quellen import AbrufFehler, Abrufer, RohRezept, jsonld_rezept, wikibooks_kategorie, wikibooks_rezept
from zutaten import Zutat, zerlegen

ORDNER = Path(__file__).parent
STANDARD_KATEGORIEN = [
    "Kochbuch/ Suppen und Eintöpfe",
    "Kochbuch/ Gemüsegerichte",
    "Kochbuch/ Salatrezepte",
    "Kochbuch/ Vegane Rezepte",
    "Kochbuch/ Fischgerichte",
    "Kochbuch/ Fleischgerichte",
]
KCAL_LIMIT_HAUPT = 500
KCAL_LIMIT_KLEIN = 300          # Suppe, Salat, Beilage, Snack
ZUCKER_MAX = 25                 # g pro Portion (WHO: höchstens 25-50 g freier Zucker pro Tag)
PLAUSI_TOLERANZ = 0.15

# ---------------------------------------------------------------------------
# Datenmodell (entspricht dem Format der App)
# ---------------------------------------------------------------------------


class ZutatOut(BaseModel):
    menge: Optional[float]
    einheit: str
    anzeige: str
    name: str
    gramm: Optional[float]
    db_id: Optional[int]
    naehrwerte_vollstaendig: bool
    original: str


class Schritt(BaseModel):
    nr: int
    text: str
    dauer_min: Optional[int] = None


class Naehrwerte(BaseModel):
    kcal: Optional[float]
    protein_g: Optional[float]
    kohlenhydrate_g: Optional[float]
    zucker_g: Optional[float]
    fett_g: Optional[float]
    gesaettigte_fettsaeuren_g: Optional[float]
    ballaststoffe_g: Optional[float]
    salz_g: Optional[float]
    unvollstaendig: list[str] = Field(default_factory=list)
    fehlende_zutaten_anzahl: int = 0


class Einordnung(BaseModel):
    label: str
    erfuellt: bool
    wert: str
    schwelle: str
    hinweis: Optional[str] = None


class Quelle(BaseModel):
    url: str
    website: str
    lizenz: str
    lizenz_url: str
    urheber: str
    bearbeitet: str
    abgerufen_am: str


class Rezept(BaseModel):
    id: str
    titel: str
    tags: list[str]
    portionen: int
    zutaten: list[ZutatOut]
    ausserdem: list[str]
    schritte: list[Schritt]
    naehrwerte_pro_portion: Naehrwerte
    naehrwerte_pro_100g: Optional[Naehrwerte] = None
    einordnung: list[Einordnung]
    manuelle_pruefung: list[str] = Field(default_factory=list)
    quelle: Quelle
    naehrwert_quelle: str = f"{QUELLENVERMERK} (gerundete Richtwerte, nicht geprüft)"


# ---------------------------------------------------------------------------
# Schweizer Schreibweise
# ---------------------------------------------------------------------------
WOERTER = [
    (r"\bMöhren\b|\bKarotten\b|\bMohrrüben\b", "Rüebli"), (r"\bMöhre\b|\bKarotte\b|\bMohrrübe\b", "Rüebli"),
    (r"\bSahne\b", "Rahm"), (r"\bSchlagsahne\b", "Vollrahm"), (r"\bsaure Sahne\b", "Sauerrahm"),
    (r"\bZucchini\b", "Zucchetti"), (r"\bPaprikaschoten?\b", "Peperoni"),
    (r"\bRote Bete\b|\bRote Beete\b", "Randen"), (r"\bBlumenkohls?\b", "Blumenkohl"),
    (r"\bGemüsebrühe\b", "Gemüsebouillon"), (r"\bBrühe\b", "Bouillon"),
    (r"\bKartoffelpüree\b", "Kartoffelstock"), (r"\bHähnchen", "Poulet"),
    (r"\bTomatenmark\b", "Tomatenpüree"), (r"\bQuark\b", "Quark"),
]


def schweizerisch(text: str) -> str:
    t = text.replace("ß", "ss")
    for muster, ersatz in WOERTER:
        t = re.sub(muster, ersatz, t)
    return t


def slug(titel: str) -> str:
    t = titel.lower().replace("ä", "ae").replace("ö", "oe").replace("ü", "ue").replace("ß", "ss")
    t = unicodedata.normalize("NFKD", t).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "-", t).strip("-")


# ---------------------------------------------------------------------------
# Nährwerte
# ---------------------------------------------------------------------------
FELDER = [("kcal", "kcal"), ("protein", "protein_g"), ("kohlenhydrate", "kohlenhydrate_g"), ("zucker", "zucker_g"),
          ("fett", "fett_g"), ("gesaettigt", "gesaettigte_fettsaeuren_g"), ("ballaststoffe", "ballaststoffe_g"),
          ("salz", "salz_g")]


def runden(feld: str, wert: float) -> float:
    if feld == "kcal":
        return float(round(wert))
    return round(wert, 1) if wert < 10 else float(round(wert))


def naehrwerte_berechnen(zutaten: list[Zutat], teiler: float) -> tuple[Naehrwerte, dict[str, int], float]:
    summen = {f: 0.0 for f, _ in FELDER}
    fehlend_pro_feld: Counter = Counter()
    fehlende_zutaten = 0
    alkohol = 0.0
    for z in zutaten:
        if z.lebensmittel is None or z.gramm is None:
            fehlende_zutaten += 1
            for f, _ in FELDER:
                fehlend_pro_feld[f] += 1
            continue
        for f, _ in FELDER:
            wert = z.lebensmittel.werte.get(f)
            if wert is None:
                fehlend_pro_feld[f] += 1
            else:
                summen[f] += wert * z.gramm / 100
        alkohol += (z.lebensmittel.werte.get("alkohol") or 0) * z.gramm / 100
    nw = Naehrwerte(
        **{aus: (runden(f, summen[f] / teiler) if fehlend_pro_feld[f] < len(zutaten) else None) for f, aus in FELDER},
        unvollstaendig=[aus for f, aus in FELDER if fehlend_pro_feld[f]],
        fehlende_zutaten_anzahl=fehlende_zutaten,
    )
    return nw, dict(fehlend_pro_feld), alkohol / teiler


def plausibel(nw: Naehrwerte, alkohol_g: float) -> bool:
    if not nw.kcal:
        return False
    rechnung = 4 * (nw.protein_g or 0) + 4 * (nw.kohlenhydrate_g or 0) + 9 * (nw.fett_g or 0) \
        + 2 * (nw.ballaststoffe_g or 0) + 7 * alkohol_g
    return abs(rechnung - nw.kcal) / nw.kcal <= PLAUSI_TOLERANZ


def hinweis_fehlend(anzahl: int) -> Optional[str]:
    if not anzahl:
        return None
    return f"Für {anzahl} Zutat{'en' if anzahl > 1 else ''} fehlt der Wert – gezählt sind nur bekannte Werte."


def einordnen(nw: Naehrwerte, fehlend: dict[str, int]) -> list[Einordnung]:
    e = []
    if nw.kcal and nw.protein_g is not None:
        anteil = nw.protein_g * 4 / nw.kcal * 100
        e.append(Einordnung(label="eiweissreich", erfuellt=anteil >= 20,
                            wert=f"{round(anteil)} % der Energie aus Protein",
                            schwelle="mindestens 20 % der Energie aus Protein",
                            hinweis=hinweis_fehlend(fehlend.get("protein", 0))))
    if nw.kcal and nw.ballaststoffe_g is not None:
        pro100 = nw.ballaststoffe_g / nw.kcal * 100
        e.append(Einordnung(label="ballaststoffreich", erfuellt=pro100 >= 3,
                            wert=f"{pro100:.1f}".replace(".", ",") + " g Ballaststoffe pro 100 kcal",
                            schwelle="mindestens 3 g Ballaststoffe pro 100 kcal",
                            hinweis=hinweis_fehlend(fehlend.get("ballaststoffe", 0))))
    return e


# ---------------------------------------------------------------------------
# Tags
# ---------------------------------------------------------------------------
def ist_klein(tags: list[str]) -> bool:
    return any(t in tags for t in ("Suppe", "Salat", "Snack"))


SUPPE = re.compile(r"suppe|brühe|bouillon|minestrone|gazpacho|borschtsch|consommé|chowder", re.I)


def tags_bestimmen(roh: RohRezept, zutaten: list[Zutat], ausserdem_text: list[str]) -> list[str]:
    k = f"{roh.kategorie} {roh.sammlung} {roh.titel}".lower()
    tags = []
    if re.search(r"frühstück|müsli|porridge", k):
        tags.append("Frühstück")
    elif re.search(r"snack|\bdip\b|aufstrich|guacamole|hummus|chutney", k):
        tags.append("Snack")
    else:
        tags += ["Mittagessen", "Abendessen"]
    if SUPPE.search(roh.titel) or (re.search(r"suppe", roh.kategorie, re.I) and not re.search(r"eintopf", roh.titel, re.I)
                                   and "Suppen" in roh.sammlung and SUPPE.search(roh.kategorie + roh.titel)):
        tags.append("Suppe")
    if re.search(r"suppe|eintopf|curry|chili|gulasch|ragout|\bdal\b|minestrone", k):
        tags.append("Vorkochen")
    if re.search(r"salat", roh.titel + " " + roh.sammlung, re.I):
        tags.append("Salat")

    # vegetarisch/vegan nur, wenn ALLE Zutaten es erfüllen (Angabe der Quelle + eigene Prüfung)
    from naehrwertdb import TIERISCH_ANDERE, TIERISCH_FLEISCH
    texte = [z.name for z in zutaten] + ausserdem_text
    alle_zugeordnet = all(z.lebensmittel for z in zutaten)
    fleisch = any(z.lebensmittel and z.lebensmittel.ist_fleisch_oder_fisch for z in zutaten) or \
        any(TIERISCH_FLEISCH.search(t) for t in texte)
    tierisch = fleisch or any(z.lebensmittel and z.lebensmittel.ist_tierisch for z in zutaten) or \
        any(TIERISCH_ANDERE.search(t) for t in texte)
    quelle = (roh.vegetarisch or "").lower()
    if not fleisch and (quelle in ("ja", "vegan") or alle_zugeordnet):
        tags.append("vegetarisch")
        if not tierisch and (quelle == "vegan" or alle_zugeordnet):
            tags.append("vegan")
    if roh.zeit_bis_servierung_min is not None and roh.zeit_bis_servierung_min <= 30:
        tags.append("schnell (≤ 30 Min.)")
    return list(dict.fromkeys(tags))


def dauer(text: str) -> Optional[int]:
    m = re.search(r"(\d+)\s*(?:-|–|bis)?\s*(\d+)?\s*(?:min\b|minuten)", text, re.I)
    if m:
        return int(m[2] or m[1])
    h = re.search(r"(\d+(?:[.,]5)?)\s*(?:std\b|stunden?)", text, re.I)
    return int(float(h[1].replace(",", ".")) * 60) if h else None


# ---------------------------------------------------------------------------
# Pipeline
# ---------------------------------------------------------------------------
class Pipeline:
    def __init__(self, db: NaehrwertDB, abrufer: Abrufer):
        self.db = db
        self.abrufer = abrufer
        self.uebernommen: list[dict] = []
        self.abgelehnt: list[dict] = []
        self.uebersprungen: list[dict] = []
        self.zuordnungen: list[dict] = []

    def ablehnen(self, roh: RohRezept, grund: str, **extra):
        self.abgelehnt.append({"url": roh.url, "titel": roh.titel, "grund": grund, **extra})

    def duplikat(self, titel: str, namen: set[str]) -> Optional[str]:
        for r in self.uebernommen:
            andere = {z["name"] for z in r["zutaten"]}
            jaccard = len(namen & andere) / max(1, len(namen | andere))
            if fuzz.ratio(titel.lower(), r["titel"].lower()) > 85 or (namen and jaccard > 0.85):
                return r["titel"]
        return None

    def verarbeiten(self, roh: RohRezept):
        if not roh.portionen:
            return self.ablehnen(roh, "Portionen fehlen")
        if len(roh.zutaten) < 4:
            return self.ablehnen(roh, f"Zu wenige Zutaten ({len(roh.zutaten)})")
        if len(roh.schritte) < 2:
            return self.ablehnen(roh, "Zubereitung fehlt oder ist unvollständig")

        zeilen = []
        for z in roh.zutaten:   # "Salz, Pfeffer, Milch" -> drei Zutaten
            if not re.match(r"^\s*[\d½¼¾]", z) and re.search(r",\s|\sund\s|\s&\s", z) and len(z) < 60 \
                    and "(" not in z:
                zeilen += [t for t in re.split(r",\s*|\s+und\s+|\s*&\s*", z) if t.strip()]
            else:
                zeilen.append(z)
        zerlegt = [zerlegen(z, self.db) for z in zeilen]
        zutaten = [z for z in zerlegt if not z.ausserdem]
        ausserdem = [schweizerisch(z.original) for z in zerlegt if z.ausserdem]
        for z in zerlegt:
            self.zuordnungen.append({
                "rezept": roh.titel, "zeile": z.original, "erkannt": z.name,
                "lebensmittel": z.lebensmittel.name if z.lebensmittel else None,
                "methode": "ausserdem" if z.ausserdem else z.zuordnung,
                "gramm": round(z.gramm, 1) if z.gramm is not None else None, "gramm_quelle": z.gramm_quelle,
            })

        nw, fehlend, alkohol = naehrwerte_berechnen(zutaten, roh.portionen)
        ohne_menge = [z.original for z in zutaten if z.gramm is None]
        if ohne_menge:
            return self.ablehnen(roh, "Mengenangabe fehlt oder unklar", zutaten=ohne_menge)
        unbekannt = [z.original for z in zutaten if z.lebensmittel is None]
        if unbekannt:
            return self.ablehnen(roh, "Zutat nicht in der Nährwertdatenbank", zutaten=unbekannt)

        tags = tags_bestimmen(roh, zutaten, ausserdem)
        limit = KCAL_LIMIT_KLEIN if ist_klein(tags) else KCAL_LIMIT_HAUPT
        if nw.kcal > limit:
            return self.ablehnen(roh, f"Zu viele Kalorien: {nw.kcal:g} kcal pro Portion (Limit {limit})")
        if nw.zucker_g is not None and nw.zucker_g > ZUCKER_MAX:
            return self.ablehnen(roh, f"Zu viel Zucker: {nw.zucker_g:g} g pro Portion (Limit {ZUCKER_MAX})")

        titel = schweizerisch(roh.titel)
        namen = {z.lebensmittel.name for z in zutaten}
        if (gleich := self.duplikat(titel, namen)):
            return self.ablehnen(roh, f"Duplikat von «{gleich}»")

        pruefen = []
        if not plausibel(nw, alkohol):
            pruefen.append("kcal weichen mehr als 15 % von der Berechnung aus Protein, Kohlenhydraten und Fett ab")
        geschaetzt = [z.original for z in zutaten if z.gramm_quelle == "geschätzt"]
        if geschaetzt:
            pruefen.append(f"Gewicht geschätzt (Stückgewicht): {', '.join(geschaetzt)}")
        unscharf = [f"{z.original} → {z.lebensmittel.name}" for z in zutaten if z.zuordnung.startswith("unscharf")]
        if unscharf:
            pruefen.append(f"Zuordnung unscharf: {'; '.join(unscharf)}")

        rezept = Rezept(
            id=slug(titel),
            titel=titel,
            tags=tags,
            portionen=int(roh.portionen),
            zutaten=[ZutatOut(
                menge=z.menge, einheit=z.einheit, anzeige=z.anzeige(), name=z.lebensmittel.name,
                gramm=round(z.gramm, 1), db_id=z.lebensmittel.id,
                naehrwerte_vollstaendig=all(z.lebensmittel.werte.get(f) is not None for f, _ in FELDER),
                original=schweizerisch(z.original),
            ) for z in zutaten],
            ausserdem=ausserdem,
            schritte=[Schritt(nr=i, text=schweizerisch(s), dauer_min=dauer(s)) for i, s in enumerate(roh.schritte, 1)],
            naehrwerte_pro_portion=nw,
            naehrwerte_pro_100g=None,   # nur mit gewogenem Endgewicht sinnvoll
            einordnung=einordnen(nw, fehlend),
            manuelle_pruefung=pruefen,
            quelle=Quelle(
                url=roh.url, website=roh.url.split("/")[2], lizenz=roh.lizenz, lizenz_url=roh.lizenz_url,
                urheber=roh.urheber,
                bearbeitet="Zutaten der Nährwertdatenbank zugeordnet, Nährwerte neu berechnet, Schweizer Schreibweise",
                abgerufen_am=date.today().isoformat(),
            ),
        )
        self.uebernommen.append(rezept.model_dump())

    # --- Ausgabe -----------------------------------------------------------
    def speichern(self, ziel: Path):
        ziel.mkdir(parents=True, exist_ok=True)
        for name, daten in [("recipes.json", self.uebernommen), ("rejected.json", self.abgelehnt),
                            ("skipped_sources.json", self.uebersprungen), ("zuordnungen.json", self.zuordnungen)]:
            (ziel / name).write_text(json.dumps(daten, ensure_ascii=False, indent=2), encoding="utf-8")

        db = ziel / "recipes.db"
        db.unlink(missing_ok=True)
        con = sqlite3.connect(db)
        con.executescript("""
            CREATE TABLE rezepte (id TEXT PRIMARY KEY, titel TEXT, portionen INT, kcal REAL, protein_g REAL,
                kohlenhydrate_g REAL, fett_g REAL, ballaststoffe_g REAL, tags TEXT, quelle_url TEXT, lizenz TEXT, json TEXT);
            CREATE TABLE zutaten (rezept_id TEXT REFERENCES rezepte(id), pos INT, anzeige TEXT, name TEXT,
                gramm REAL, db_id INT);
        """)
        for r in self.uebernommen:
            n = r["naehrwerte_pro_portion"]
            con.execute("INSERT INTO rezepte VALUES (?,?,?,?,?,?,?,?,?,?,?,?)", (
                r["id"], r["titel"], r["portionen"], n["kcal"], n["protein_g"], n["kohlenhydrate_g"], n["fett_g"],
                n["ballaststoffe_g"], json.dumps(r["tags"], ensure_ascii=False), r["quelle"]["url"],
                r["quelle"]["lizenz"], json.dumps(r, ensure_ascii=False)))
            con.executemany("INSERT INTO zutaten VALUES (?,?,?,?,?,?)", [
                (r["id"], i, z["anzeige"], z["name"], z["gramm"], z["db_id"]) for i, z in enumerate(r["zutaten"], 1)])
        con.commit()
        con.close()

    def bericht(self) -> str:
        gruende = Counter(re.sub(r"[:(].*", "", a["grund"]).strip() for a in self.abgelehnt)
        gruende_u = Counter(re.sub(r"\(.*", "", u["grund"]).strip() for u in self.uebersprungen)
        z = [
            "=" * 60, "PIPELINE-BERICHT", "=" * 60,
            f"Geprüft:       {len(self.uebernommen) + len(self.abgelehnt) + len(self.uebersprungen)}",
            f"Übernommen:    {len(self.uebernommen)}",
            f"Abgelehnt:     {len(self.abgelehnt)}",
            f"Übersprungen:  {len(self.uebersprungen)}",
        ]
        if gruende:
            z += ["", "Ablehnungsgründe:"] + [f"  {n:>3} × {g}" for g, n in gruende.most_common()]
        if gruende_u:
            z += ["", "Übersprungen, weil:"] + [f"  {n:>3} × {g}" for g, n in gruende_u.most_common()]
        if self.uebernommen:
            z += ["", "Übernommene Rezepte:"]
            for r in self.uebernommen:
                n = r["naehrwerte_pro_portion"]
                z.append(f"  {n['kcal']:>4.0f} kcal  {r['titel']}" + ("  [prüfen]" if r["manuelle_pruefung"] else ""))
        z.append("=" * 60)
        return "\n".join(z)


def db_laden(abrufer: Abrufer, datei: Path) -> NaehrwertDB:
    if not datei.exists():
        print("Lade Schweizer Nährwertdatenbank …")
        if not abrufer.erlaubt(DB_URL):
            raise SystemExit("robots.txt von naehrwertdaten.ch erlaubt den Download nicht")
        r = abrufer.client.get(DB_URL)
        r.raise_for_status()
        datei.write_bytes(r.content)
    return NaehrwertDB(datei)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--max", type=int, default=50, help="höchstens so viele Rezeptseiten prüfen (Standard 50)")
    ap.add_argument("--kategorie", action="append", help="Wikibooks-Kategorie, mehrfach möglich")
    ap.add_argument("--urls", type=Path, help="Datei mit eigenen Rezept-URLs (eine pro Zeile)")
    ap.add_argument("--ausgabe", type=Path, default=ORDNER / "ausgabe")
    ap.add_argument("--kontakt", default="", help="Kontakt für den User-Agent, z. B. eine E-Mail oder Website")
    args = ap.parse_args()

    ua = "TellerliRezeptBot/1.0 (open-licence recipes for a nutrition app"
    ua += f"; {args.kontakt})" if args.kontakt else ")"
    abrufer = Abrufer(ua, ORDNER / "cache")
    db = db_laden(abrufer, ORDNER / "daten" / "Schweizer_Naehrwertdatenbank.xlsx")
    p = Pipeline(db, abrufer)

    erlaubte = set()
    datei_erlaubt = ORDNER / "erlaubte_domains.txt"
    if datei_erlaubt.exists():
        erlaubte = {z.strip().removeprefix("www.") for z in datei_erlaubt.read_text().splitlines()
                    if z.strip() and not z.startswith("#")}

    if args.urls:
        urls = [z.strip() for z in args.urls.read_text().splitlines() if z.strip() and not z.startswith("#")]
        for url in urls[: args.max]:
            print(f"→ {url}")
            try:
                if "wikibooks.org/wiki/Kochbuch" in url:
                    from urllib.parse import unquote
                    roh = wikibooks_rezept(abrufer, unquote(url.split("/wiki/", 1)[1]).replace("_", " "))
                else:
                    roh = jsonld_rezept(abrufer, url, erlaubte)
            except AbrufFehler as e:
                p.uebersprungen.append({"url": url, "grund": str(e)})
                continue
            p.verarbeiten(roh)
    else:
        listen = []
        sammlung: dict[str, str] = {}
        for kat in args.kategorie or STANDARD_KATEGORIEN:
            print(f"Kategorie: {kat}")
            try:
                liste = wikibooks_kategorie(abrufer, kat)
                listen.append(liste)
                for t in liste:
                    sammlung.setdefault(t, kat.split("/", 1)[-1].strip())
            except AbrufFehler as e:
                p.uebersprungen.append({"url": kat, "grund": str(e)})
        # abwechselnd aus jeder Kategorie, damit nicht nur Suppen geprüft werden
        titel: list[str] = []
        for runde in range(max(map(len, listen), default=0)):
            for liste in listen:
                if runde < len(liste) and liste[runde] not in titel:
                    titel.append(liste[runde])
        print(f"{len(titel)} Rezeptseiten gefunden, prüfe {min(len(titel), args.max)} …")
        for t in titel[: args.max]:
            print(f"→ {t}")
            try:
                roh = wikibooks_rezept(abrufer, t)
                roh.sammlung = sammlung.get(t, "")
            except AbrufFehler as e:
                p.uebersprungen.append({"url": t, "grund": str(e)})
                continue
            p.verarbeiten(roh)

    p.speichern(args.ausgabe)
    print(p.bericht())
    print(f"Ergebnisse in: {args.ausgabe}")


if __name__ == "__main__":
    main()
