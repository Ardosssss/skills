"""Zutatenzeilen zerlegen ("2 mittelgroße Möhren") und in Gramm umrechnen."""
from __future__ import annotations

import html
import re
from dataclasses import dataclass, field
from fractions import Fraction
from typing import Optional

from naehrwertdb import DICHTE_ERSATZ, STUECKGEWICHT, Lebensmittel, NaehrwertDB

BRUECHE = {"½": 0.5, "¼": 0.25, "¾": 0.75, "⅓": 1 / 3, "⅔": 2 / 3, "⅛": 0.125}
ZAHLWOERTER = {"ein": 1, "eine": 1, "einen": 1, "einer": 1, "eines": 1, "zwei": 2, "drei": 3,
               "vier": 4, "fünf": 5, "sechs": 6, "acht": 8, "zehn": 10, "halbe": 0.5, "halber": 0.5, "halbes": 0.5}

# Einheit -> (Anzeige, Art, Faktor). Art: masse (g), volumen (ml), stueck, fix (g pro Einheit), klein (Prise)
EINHEITEN = [
    (r"kg|kilo(?:gramm)?", ("kg", "masse", 1000)),
    (r"mg", ("mg", "masse", 0.001)),
    (r"g|gr\.?|gramm", ("g", "masse", 1)),
    (r"ml|milliliter", ("ml", "volumen", 1)),
    (r"cl", ("cl", "volumen", 10)),
    (r"dl", ("dl", "volumen", 100)),
    (r"l|ltr\.?|liter", ("l", "volumen", 1000)),
    (r"el|essl(?:\.|öffel)?|esslöffel|eßlöffel|tablespoons?|tbsp", ("EL", "volumen", 15)),
    (r"tl|teel(?:\.|öffel)?|teelöffel|teaspoons?|tsp", ("TL", "volumen", 5)),
    (r"gläser|glas", ("Glas", "volumen", 200)),
    (r"(?:kaffee)?tassen?", ("Tasse", "volumen", 150)),
    (r"becher", ("Becher", "fix", 180)),
    (r"dosen?|büchsen?", ("Dose", "fix", 400)),
    (r"bund", ("Bund", "fix", 30)),
    (r"handvoll", ("Handvoll", "fix", 25)),
    (r"scheiben?", ("Scheibe", "fix", 30)),
    (r"zehen?", ("Zehe", "stueck", 1)),
    (r"stück|stk\.?|stck\.?|knollen?|stangen?|köpfe?|kopf", ("Stück", "stueck", 1)),
    (r"prisen?|msp\.?|messerspitzen?", ("Prise", "klein", 0.5)),
    (r"spritzer|schuss", ("Schuss", "klein", 5)),
]
EINHEIT_RE = re.compile(r"^(" + "|".join(f"(?:{m})" for m, _ in EINHEITEN) + r")(?![a-zäöüß])\.?\s*", re.I)

GROESSE = [(r"sehr große|sehr grosse", 1.5), (r"große?n?|grosse?n?|dicke?n?", 1.3),
           (r"mittelgroße?n?|mittelgrosse?n?|mittlere?n?", 1.0), (r"kleine?n?", 0.7)]

NACH_BELIEBEN = re.compile(r"nach belieben|nach geschmack|etwas|evtl\.?|eventuell|optional|zum (?:bestreuen|garnieren)|n\.\s?b\.", re.I)
GEWUERZ = re.compile(
    r"salz|pfeffer|gewürz|kräuter|muskat|zimt|kümmel|kurkuma|curry|paprikapulver|chili(?:flocken|pulver|schote)?\b|"
    r"oregano|thymian|rosmarin|basilikum|petersilie|schnittlauch|dill|koriander|minze|lorbeer|nelke|piment|"
    r"vanille|cayenne|pul biber|majoran|estragon|salbei|liebstöckel|senfkörner|zitronenschale|sumach|"
    r"garam masala|kardamom|anis|bockshornklee|fenchelsamen|wacholder|safran|essig|zitronensaft|"
    r"limettensaft|limonensaft|worcester|tabasco|backpulver|natron|hefe", re.I)
IMMER_AUSSERDEM = re.compile(r"(?<![a-zäöü])(wasser)(?!melone)|eiswürfel", re.I)


@dataclass
class Zutat:
    original: str
    menge: Optional[float] = None
    einheit: str = ""
    name: str = ""
    gramm: Optional[float] = None
    gramm_quelle: str = ""          # angegeben | umgerechnet | geschätzt
    lebensmittel: Optional[Lebensmittel] = None
    zuordnung: str = "keine"
    ausserdem: bool = False
    hinweise: list[str] = field(default_factory=list)

    def anzeige(self) -> str:
        if self.menge is None:
            return ""
        m = f"{self.menge:g}".replace(".", ",")
        if self.einheit in ("g", "ml"):
            return f"{m} {self.einheit}"
        teil = f"{m} {self.einheit}".strip()
        if self.gramm is not None:
            return f"{teil} (ca. {round(self.gramm):d} g)"
        return teil


def wiki_bereinigen(text: str) -> str:
    t = html.unescape(text)
    t = re.sub(r"<ref[^>]*/>|<ref[^>]*>.*?</ref>", "", text, flags=re.S)
    t = re.sub(r"\[\[(?:[^|\]]*\|)?([^\]]*)\]\]", r"\1", t)   # [[Ziel|Text]] -> Text
    t = re.sub(r"\[https?://\S+\s+([^\]]*)\]", r"\1", t)       # [url Text] -> Text
    t = re.sub(r"\{\{[^}]*\}\}", "", t)
    t = re.sub(r"'{2,}", "", t)
    t = re.sub(r"<[^>]+>", "", t)
    return re.sub(r"\s+", " ", t).strip()


FUELLWOERTER = re.compile(r"^(?:ca\.?|circa|etwa|ungefähr|gut|knapp|je|jeweils)\s+", re.I)
LOEFFEL_ZUSATZ = re.compile(r"^(?:gehäufte[nrs]?|gestrichene[nrs]?|gehäuft|gestrichen|volle[nrs]?)\s+", re.I)


def _zahl_lesen(s: str) -> tuple[Optional[float], str]:
    s = s.strip()
    m = re.match(r"^(\d+)\s+(\d+)\s*/\s*(\d+)", s)                       # 1 1/2
    if m:
        return float(int(m[1]) + Fraction(int(m[2]), int(m[3]))), s[m.end():]
    m = re.match(r"^(\d+(?:[.,]\d+)?)\s*(?:-|–|bis)\s*(\d+(?:[.,]\d+)?)", s)  # 2-3 -> 2,5
    if m:
        a, b = float(m[1].replace(",", ".")), float(m[2].replace(",", "."))
        return (a + b) / 2, s[m.end():]
    m = re.match(r"^(\d+)\s*/\s*(\d+)", s)                                # 1/4
    if m:
        return float(Fraction(int(m[1]), int(m[2]))), s[m.end():]
    m = re.match(r"^(\d+(?:[.,]\d+)?)\s*([½¼¾⅓⅔⅛])?", s)                  # 1,5 / 1½
    if m:
        return float(m[1].replace(",", ".")) + BRUECHE.get(m[2] or "", 0), s[m.end():]
    if s[:1] in BRUECHE:
        return BRUECHE[s[0]], s[1:]
    w = re.match(r"^([a-zäöü]+)\b", s, re.I)
    if w and w[1].lower() in ZAHLWOERTER:
        return float(ZAHLWOERTER[w[1].lower()]), s[w.end():]
    return None, s


def zerlegen(zeile: str, db: NaehrwertDB) -> Zutat:
    z = Zutat(original=wiki_bereinigen(zeile))
    text = z.original

    # Ausdrückliche Grammangabe in Klammern hat Vorrang: "(ca. 250 gr.)"
    angabe = re.search(r"\(\s*(?:ca\.?|etwa|ungefähr)?\s*(\d+(?:[.,]\d+)?)\s*(kg|g|gr\.?|gramm|ml|l)\b", text, re.I)
    text = re.sub(r"\([^)]*\)", " ", text)
    # Zusatzinfos und Alternativen abschneiden
    text = re.split(r"\s[–—]\s|(?<!\d)\s-\s(?!\d)|;|,\s|:|\soder\s|\sbzw\.?\s|/(?!\d)", text)[0].strip()

    saft = re.match(r"^(?:der\s+)?saft\s+(?:von\s+)?(?:einer?\s+)?([\d/,.½]+)?\s*(?:bio-?)?(zitronen?|limetten?|orangen?)", text, re.I)
    if saft:   # "Saft von 1 Zitrone" -> ca. 40 ml Zitronensaft pro Frucht
        frucht = "Orangensaft" if saft[2].lower().startswith("orange") else "Zitronensaft"
        text = f"{saft[1] or 1} Stück {frucht}"
    text = FUELLWOERTER.sub("", text)
    z.menge, rest = _zahl_lesen(text)
    rest = LOEFFEL_ZUSATZ.sub("", rest.strip())
    art, faktor = None, 1.0
    groesse = 1.0
    for muster, f in GROESSE:                 # "1 große Tasse …"
        g = re.match(rf"^(?:{muster})\s+(?=\S+\s)", rest, re.I)
        if g and EINHEIT_RE.match(rest[g.end():]):
            rest = rest[g.end():]
            break
    m = EINHEIT_RE.match(rest)
    if m:
        for muster, (anzeige, a, f) in EINHEITEN:
            if re.fullmatch(muster, m[1], re.I):
                z.einheit, art, faktor = anzeige, a, f
                break
        rest = rest[m.end():]
    for muster, f in GROESSE:
        g = re.match(rf"^(?:{muster})\s+", rest, re.I)
        if g:
            groesse, rest = f, rest[g.end():]
            break
    z.name = rest.strip(" .") or z.original

    if IMMER_AUSSERDEM.search(z.name):
        z.ausserdem = True
        return z

    z.lebensmittel, z.zuordnung = db.finde(z.name)
    lm = z.lebensmittel

    if angabe:
        wert = float(angabe[1].replace(",", "."))
        z.gramm = wert * (1000 if angabe[2].lower() in ("kg", "l") else 1)
        z.gramm_quelle = "angegeben"
    elif z.menge is not None and art == "masse":
        z.gramm, z.gramm_quelle = z.menge * faktor, "angegeben"
    elif z.menge is not None and art == "volumen":
        dichte = (lm.dichte if lm and lm.dichte else None) or (DICHTE_ERSATZ.get(lm.name) if lm else None) or 1.0
        z.gramm, z.gramm_quelle = z.menge * faktor * dichte, "umgerechnet"
    elif z.menge is not None and art == "fix":
        z.gramm, z.gramm_quelle = z.menge * faktor, "geschätzt"
    elif z.menge is not None and art == "klein":
        z.ausserdem = True          # Prise, Schuss: vernachlässigbar
        return z
    elif z.menge is not None and lm and lm.name in STUECKGEWICHT and (art == "stueck" or not z.einheit):
        z.einheit = z.einheit or "Stück"
        z.gramm, z.gramm_quelle = z.menge * STUECKGEWICHT[lm.name] * groesse, "geschätzt"

    gewuerz = bool(GEWUERZ.search(z.name))
    # Gewürze, Kräuter, Essig ohne Menge oder "nach Belieben": nicht mitgerechnet
    if gewuerz and (z.gramm is None or NACH_BELIEBEN.search(z.original)):
        z.ausserdem = True
    # Kleine Gewürzmengen ohne Eintrag in der Datenbank (z. B. 1 TL Kreuzkümmel)
    elif gewuerz and lm is None and z.gramm is not None and z.gramm <= 15:
        z.ausserdem = True
    elif z.gramm is not None and z.gramm < 3 and lm is None:
        z.ausserdem = True
    # Alles andere ohne Menge bleibt "unbekannt" -> Rezept wird abgelehnt
    return z
