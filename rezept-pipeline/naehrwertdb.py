"""Schweizer Nährwertdatenbank (naehrwertdaten.ch) laden und Zutaten zuordnen.

Die Daten dürfen laut naehrwertdaten.ch mit Quellenvermerk auch kommerziell
genutzt werden (z. B. in einer Ernährungstagebuch-App).
"""
from __future__ import annotations

import json
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Optional

from rapidfuzz import fuzz, process

DB_URL = "https://naehrwertdaten.ch/wp-content/uploads/2026/07/Schweizer_Nahrwertdatenbank.xlsx"
QUELLENVERMERK = "Schweizer Nährwertdatenbank V 7.1, Bundesamt für Lebensmittelsicherheit und Veterinärwesen BLV, naehrwertdaten.ch"

# Spaltenname in der Excel-Datei -> internes Feld
SPALTEN = {
    "kcal": "Energie, Kilokalorien (kcal)",
    "protein": "Protein (g)",
    "kohlenhydrate": "Kohlenhydrate, verfügbar (g)",
    "zucker": "Zucker (g)",
    "fett": "Fett, total (g)",
    "gesaettigt": "Fettsäuren, gesättigt (g)",
    "ballaststoffe": "Nahrungsfasern (g)",
    "salz": "Salz (NaCl) (g)",
    "alkohol": "Alkohol (g)",
}

# Begriff im Rezept (klein, Wortanfang) -> exakter Name in der Datenbank.
# Längere Begriffe gewinnen ("rote linsen" vor "linsen").
ALIASE = {
    "rote linsen": "Linse, geschält, getrocknet",
    "gelbe linsen": "Linse, geschält, getrocknet",
    "berglinsen": "Linse, ganz, getrocknet",
    "linsen": "Linse, ganz, getrocknet",
    "linse": "Linse, ganz, getrocknet",
    "kichererbsen": "Kichererbse, getrocknet",
    "erbsen": "Erbse, grün, tiefgekühlt",
    "grüne bohnen": "Bohne, grün, roh",
    "bohnen": "Bohne (alle Arten), getrocknet",
    "kidneybohnen": "Bohne (alle Arten), gekocht (ohne Zugabe von Fett und Salz)",
    "zwiebel": "Zwiebel, roh",
    "schalotte": "Zwiebel, roh",
    "frühlingszwiebel": "Zwiebel, roh",
    "lauchzwiebel": "Zwiebel, roh",
    "knoblauch": "Knoblauch, roh",
    "möhre": "Karotte, roh",
    "mohrrübe": "Karotte, roh",
    "karotte": "Karotte, roh",
    "rüebli": "Karotte, roh",
    "kartoffel": "Kartoffel, geschält, roh",
    "süsskartoffel": "Süsskartoffel, roh",
    "lauch": "Lauch, roh",
    "porree": "Lauch, roh",
    "knollensellerie": "Knollensellerie, roh",
    "sellerieknolle": "Knollensellerie, roh",
    "staudensellerie": "Stangensellerie, roh",
    "stangensellerie": "Stangensellerie, roh",
    "sellerie": "Knollensellerie, roh",
    "tomatenmark": "Tomatenpüree",
    "tomatenpüree": "Tomatenpüree",
    "dosentomaten": "Tomate, geschält (Konserve)",
    "geschälte tomaten": "Tomate, geschält (Konserve)",
    "pelati": "Tomate, geschält (Konserve)",
    "tomate": "Tomate, roh",
    "paprikapulver": "Paprika (Gewürz)",
    "paprikaschote": "Peperoni, rot, roh",
    "rote paprika": "Peperoni, rot, roh",
    "grüne paprika": "Peperoni, grün, roh",
    "peperoni": "Peperoni, rot, roh",
    "paprika": "Peperoni, rot, roh",
    "zucchini": "Zucchetti, roh",
    "zucchetti": "Zucchetti, roh",
    "aubergine": "Aubergine, roh",
    "spinat": "Spinat, roh",
    "brokkoli": "Broccoli, roh",
    "broccoli": "Broccoli, roh",
    "blumenkohl": "Blumenkohl, roh",
    "rotkohl": "Rotkohl, roh",
    "blaukraut": "Rotkohl, roh",
    "weisskohl": "Weisskohl, roh",
    "weisskraut": "Weisskohl, roh",
    "wirsing": "Wirz, roh",
    "wirz": "Wirz, roh",
    "chinakohl": "Chinakohl, roh",
    "grünkohl": "Federkohl, roh",
    "kürbis": "Kürbis, roh",
    "fenchel": "Fenchel, roh",
    "mangold": "Mangold, roh",
    "rote bete": "Rande, roh",
    "rote beete": "Rande, roh",
    "rande": "Rande, roh",
    "gurke": "Gurke, roh",
    "salatgurke": "Gurke, roh",
    "champignon": "Champignon, roh",
    "pilze": "Champignon, roh",
    "spargel": "Spargel (weiss und grün), roh",
    "radieschen": "Radieschen, roh",
    "rucola": "Rucola, roh",
    "kopfsalat": "Kopfsalat, roh",
    "avocado": "Avocado, roh",
    "mais": "Mais, roh",
    "ingwer": "Ingwer, roh",
    "petersilie": "Petersilie, roh",
    "schnittlauch": "Schnittlauch, roh",
    "basilikum": "Basilikum, roh",
    "minze": "Pfefferminze, roh",
    "zitronensaft": "Zitronensaft",
    "zitrone": "Zitrone, roh",
    "apfel": "Apfel, roh",
    "äpfel": "Apfel, roh",
    "orange": "Orange, roh",
    "orangensaft": "Orangensaft",
    "limettensaft": "Zitronensaft",
    "zitronensaft": "Zitronensaft",
    "fischfilet": "Dorsch, roh",
    "kohlrabi": "Kohlrabi, roh",
    "rosenkohl": "Rosenkohl, roh",
    "spitzkohl": "Weisskohl, roh",
    "olivenöl": "Olivenöl",
    "rapsöl": "Rapsöl",
    "sonnenblumenöl": "Sonnenblumenöl",
    "pflanzenöl": "Rapsöl",
    "speiseöl": "Rapsöl",
    "öl": "Rapsöl",
    "butter": "Vorzugsbutter",
    "ghee": "Bratbutter",
    "butterschmalz": "Bratbutter",
    "margarine": "Margarine, ohne Butter, 70 - 80 % Fett",
    "gemüsebrühe": "Bouillon, Gemüse, zubereitet",
    "gemüsebouillon": "Bouillon, Gemüse, zubereitet",
    "hühnerbrühe": "Bouillon, Geflügel, zubereitet",
    "fleischbrühe": "Bouillon, Fleisch, zubereitet",
    "rinderbrühe": "Bouillon, Fleisch, zubereitet",
    "brühe": "Bouillon, Gemüse, zubereitet",
    "bouillon": "Bouillon, Gemüse, zubereitet",
    "sahne": "Vollrahm, pasteurisiert",
    "schlagsahne": "Vollrahm, pasteurisiert",
    "rahm": "Vollrahm, pasteurisiert",
    "saure sahne": "Sauerrahm",
    "sauerrahm": "Sauerrahm",
    "crème fraîche": "Vollrahm, pasteurisiert",
    "creme fraiche": "Vollrahm, pasteurisiert",
    "mascarpone": "Doppelrahm, pasteurisiert",
    "schmand": "Sauerrahm",
    "milch": "Vollmilch, pasteurisiert",
    "joghurt": "Joghurt Bifidus, nature",
    "quark": "Quark, nature, halbfett",
    "parmesan": "Parmesan",
    "mozzarella": "Mozzarella",
    "eier": "Hühnerei, ganz, roh",
    "ei": "Hühnerei, ganz, roh",
    "eigelb": "Hühnereigelb, roh (Eidotter)",
    "eiweiss": "Hühnereiweiss, roh (Eiklar)",
    "mehl": "Weizenmehl, weiss, Typ 400",
    "weizenmehl": "Weizenmehl, weiss, Typ 400",
    "vollkornmehl": "Weizenmehl, Vollkorn, Typ 1700",
    "zucker": "Zucker, weiss",
    "brauner zucker": "Zucker, braun",
    "honig": "Honig (Blütenhonig)",
    "reis": "Reis poliert, trocken",
    "nudeln": "Teigwaren ohne Ei, trocken",
    "spaghetti": "Teigwaren ohne Ei, trocken",
    "teigwaren": "Teigwaren ohne Ei, trocken",
    "haferflocken": "Haferflocken",
    "hirse": "Hirse, Korn geschält",
    "graupen": "Rollgerste",
    "rollgerste": "Rollgerste",
    "tofu": "Tofu, fest, nature (Durchschnitt)",
    "sojasauce": "Sojasauce",
    "sojasosse": "Sojasauce",
    "balsamico": "Balsamicoessig",
    "senf": "Senf",
    "salz": "Kochsalz mit Jod",
    "zimt": "Zimt",
    "hähnchenbrust": "Poulet, Brust, ohne Haut, roh",
    "hühnerbrust": "Poulet, Brust, ohne Haut, roh",
    "pouletbrust": "Poulet, Brust, ohne Haut, roh",
    "hackfleisch": "Rind, Gehacktes, roh",
    "rinderhack": "Rind, Gehacktes, roh",
    "speck": "Kochspeck",
    "lachs": "Lachs, Zucht, roh",
    "thunfisch": "Thunfisch, roh",
    "hartkäse": "Hart- und Halbhartkäse, vollfett (Durchschnitt)",
    "bergkäse": "Hart- und Halbhartkäse, vollfett (Durchschnitt)",
    "emmentaler": "Hart- und Halbhartkäse, vollfett (Durchschnitt)",
    "gruyère": "Hart- und Halbhartkäse, vollfett (Durchschnitt)",
    "käse": "Hart- und Halbhartkäse, vollfett (Durchschnitt)",
    "blauschimmelkäse": "Blauschimmelkäse (Durchschnitt)",
    "schafskäse": "Käse in Salzlake (Schaf- und Ziegenmilch)",
    "schafkäse": "Käse in Salzlake (Schaf- und Ziegenmilch)",
    "feta": "Käse in Salzlake (Schaf- und Ziegenmilch)",
    "frischkäse": "Frischkäse, Doppelrahm",
    "rohschinken": "Rohschinken",
    "roher schinken": "Rohschinken",
    "schinken": "Hinterschinken",
    "schweinefleisch": "Schwein, Geschnetzeltes, roh",
    "rindfleisch": "Rind, Eckstück, roh",
    "rinderfilet": "Rind, Filet, roh",
    "artischockenherz": "Artischocken, Herz, abgetropft (Konserve)",
    "artischocke": "Artischocken, Herz, abgetropft (Konserve)",
    "portwein": "Portwein, 18.5 vol%",
    "sesamöl": "Sesamöl",
    "sesam": "Sesamsamen ungeschält",
    "erdnussöl": "Erdnussöl",
    "erdnüsse": "Erdnuss, geröstet, ohne Salz",
    "erdnuss": "Erdnuss, geröstet, ohne Salz",
    "mandeln": "Mandel",
    "mandel": "Mandel",
    "cashewkerne": "Cashewnuss",
    "pinienkerne": "Pinienkerne",
    "quinoa": "Quinoa, roh",
    "kokosöl": "Kokosfett",
    "kokosfett": "Kokosfett",
    "dorsch": "Dorsch, roh",
    "kabeljau": "Dorsch, roh",
    "seelachs": "Seelachs, roh",
    "forelle": "Forelle, roh",
    "gnocchi": "Kartoffelgnocchi, gekocht",
    "getrocknete tomaten": "Tomate, getrocknet",
    "rinderhackfleisch": "Rind, Gehacktes, roh",
    "schweinehack": "Schwein, Gehacktes, roh",
    "geschälte tomaten": "Tomate, geschält (Konserve)",
    "tomaten aus der dose": "Tomate, geschält (Konserve)",
    "essig": "Essig",
}

# Kein passender Eintrag in der Datenbank: lieber unbekannt als falsch
for _k in ("kokosmilch", "kokosnussmilch", "currypaste", "pesto", "blätterteig", "brühwürfel", "fond",
           "wein", "weisswein", "rotwein", "kapern", "oliven", "walnüsse", "walnuss", "couscous", "bulgur"):
    ALIASE[_k] = None
ALIASE["olivenöl"] = "Olivenöl"
ALIASE["walnussöl"] = "Rapsöl"

# Durchschnittliches Gewicht pro Stück (essbarer Anteil, Gramm)
STUECKGEWICHT = {
    "Zwiebel, roh": 100, "Knoblauch, roh": 4, "Karotte, roh": 80,
    "Kartoffel, geschält, roh": 150, "Süsskartoffel, roh": 250,
    "Lauch, roh": 200, "Knollensellerie, roh": 400, "Stangensellerie, roh": 40,
    "Tomate, roh": 120, "Peperoni, rot, roh": 160, "Peperoni, grün, roh": 160,
    "Zucchetti, roh": 250, "Aubergine, roh": 300, "Gurke, roh": 400,
    "Fenchel, roh": 250, "Avocado, roh": 150, "Zitrone, roh": 100,
    "Apfel, roh": 150, "Orange, roh": 150, "Zitronensaft": 40, "Orangensaft": 80, "Kohlrabi, roh": 300, "Hühnerei, ganz, roh": 55, "Hühnereigelb, roh (Eidotter)": 18,
    "Hühnereiweiss, roh (Eiklar)": 35, "Blumenkohl, roh": 600, "Broccoli, roh": 400,
    "Kopfsalat, roh": 300, "Champignon, roh": 20, "Radieschen, roh": 10,
    "Rande, roh": 150, "Poulet, Brust, ohne Haut, roh": 150,
    "Tomate, geschält (Konserve)": 400,  # 1 Dose
}

# Dichte (g/ml) für Löffelmasse, wenn die Datenbank keine liefert
DICHTE_ERSATZ = {
    "Kochsalz mit Jod": 1.2, "Paprika (Gewürz)": 0.45, "Zimt": 0.5,
    "Weizenmehl, weiss, Typ 400": 0.55, "Weizenmehl, Vollkorn, Typ 1700": 0.55,
    "Zucker, weiss": 0.85, "Zucker, braun": 0.85, "Haferflocken": 0.4,
    "Reis poliert, trocken": 0.85, "Linse, geschält, getrocknet": 0.85,
    "Linse, ganz, getrocknet": 0.85, "Honig (Blütenhonig)": 1.4,
    "Tomatenpüree": 1.1, "Senf": 1.05,
}

TIERISCH_FLEISCH = re.compile(r"fleisch|speck|poulet|huhn|hähnchen|rind|schwein|kalb|lamm|wurst|schinken|fisch|lachs|thunfisch|sardelle|garnele|crevette|schnecke|gelatine|geflügel", re.I)
TIERISCH_ANDERE = re.compile(r"butter|milch|rahm|sahne|käse|parmesan|mozzarella|joghurt|quark|hühnerei|\bei\b|eier|eigelb|honig|ghee|schmand|sauerrahm", re.I)


@dataclass
class Lebensmittel:
    id: int
    name: str
    synonyme: list[str]
    kategorie: str
    dichte: Optional[float]
    werte: dict[str, Optional[float]]  # pro 100 g, None = keine Angabe

    @property
    def ist_fleisch_oder_fisch(self) -> bool:
        return bool(re.search(r"Fleisch|Fisch|Wurst|Geflügel", self.kategorie)) or bool(TIERISCH_FLEISCH.search(self.name))

    @property
    def ist_tierisch(self) -> bool:
        return self.ist_fleisch_oder_fisch or bool(re.search(r"Milch|Eier|Käse", self.kategorie)) or bool(TIERISCH_ANDERE.search(self.name))


def _zahl(v) -> Optional[float]:
    if isinstance(v, (int, float)):
        return float(v)
    if isinstance(v, str):
        v = v.strip().replace(",", ".")
        if v.startswith("<"):  # "< 0.1" -> Spuren
            return 0.0
        try:
            return float(v)
        except ValueError:
            return None
    return None


def _excel_lesen(pfad: Path) -> list[dict]:
    import openpyxl

    wb = openpyxl.load_workbook(pfad, read_only=True)
    ws = wb["Generische Lebensmittel"]
    zeilen = ws.iter_rows(values_only=True)
    kopf = None
    for z in zeilen:
        if z and z[0] == "ID":
            kopf = list(z)
            break
    if not kopf:
        raise RuntimeError("Kopfzeile in der Nährwertdatenbank nicht gefunden")
    idx = {feld: kopf.index(spalte) for feld, spalte in SPALTEN.items()}
    i_name, i_syn, i_kat, i_dichte = kopf.index("Name"), kopf.index("Synonyme"), kopf.index("Kategorie"), kopf.index("Dichte")
    daten = []
    for z in zeilen:
        if not z or not z[i_name]:
            continue
        daten.append({
            "id": int(z[0]),
            "name": str(z[i_name]).strip(),
            "synonyme": [s.strip() for s in str(z[i_syn] or "").split(";") if s.strip()],
            "kategorie": str(z[i_kat] or ""),
            "dichte": _zahl(z[i_dichte]),
            "werte": {feld: _zahl(z[i]) for feld, i in idx.items()},
        })
    return daten


def _alias_regexe(k: str) -> tuple[re.Pattern, re.Pattern]:
    """(Kopf-Muster, Anfang-Muster). Im Deutschen steht das Grundwort am Ende:
    "Apfelessig" ist Essig, "Kirschtomaten" sind Tomaten. Deshalb wird zuerst
    das Wortende geprüft, danach der Wortanfang ("Zwiebeln", "Linsensuppe")."""
    e = re.escape(k)
    ende = r"(?:n|en|e|s|er|es)?(?![a-zäöü])"
    if len(k) <= 3 and k != "öl":          # "ei" nur als ganzes Wort
        ganz = re.compile(r"(?<![a-zäöüß])" + e + r"(?![a-zäöü])")
        return ganz, ganz
    return re.compile(e + ende), re.compile(r"(?<![a-zäöüß])" + e)


class NaehrwertDB:
    def __init__(self, datei: Path):
        cache = datei.with_suffix(".json")
        if cache.exists() and cache.stat().st_mtime >= datei.stat().st_mtime:
            daten = json.loads(cache.read_text(encoding="utf-8"))
        else:
            daten = _excel_lesen(datei)
            cache.write_text(json.dumps(daten, ensure_ascii=False), encoding="utf-8")
        self.lebensmittel = [Lebensmittel(**d) for d in daten]
        self.nach_name = {lm.name: lm for lm in self.lebensmittel}
        fehlend = sorted({n for n in [v for v in ALIASE.values() if v] + list(STUECKGEWICHT) if n not in self.nach_name})
        if fehlend:
            print(f"WARNUNG: {len(fehlend)} Alias-Ziele fehlen in der Datenbank: {fehlend}")
        self._alias_muster = [
            (*_alias_regexe(k), v)
            for k, v in sorted(ALIASE.items(), key=lambda kv: -len(kv[0]))
            if v is None or v in self.nach_name
        ]
        # Für die unscharfe Suche: nur rohe/unverarbeitete Grundlebensmittel
        self._fuzzy = {}
        for lm in self.lebensmittel:
            if "zubereitet" in lm.name or "gebacken" in lm.name or "gekocht" in lm.name:
                continue
            for begriff in [lm.name.split(",")[0]] + lm.synonyme:
                self._fuzzy.setdefault(begriff.lower(), lm)

    def finde(self, text: str) -> tuple[Optional[Lebensmittel], str]:
        """Gibt (Lebensmittel, Methode) zurück. Methode: alias | synonym | unscharf | keine"""
        t = normalisiere(text)
        for stufe in (0, 1):                      # 0 = Grundwort am Ende, 1 = Wortanfang
            for *muster, ziel in self._alias_muster:
                if muster[stufe].search(t):
                    if ziel is None:              # bewusst unbekannt (z. B. Kokosmilch)
                        return None, "keine"
                    return self.nach_name[ziel], "alias"
        if t in self._fuzzy:
            return self._fuzzy[t], "synonym"
        treffer = process.extractOne(t, list(self._fuzzy), scorer=fuzz.WRatio, score_cutoff=92)
        if treffer:
            return self._fuzzy[treffer[0]], f"unscharf ({treffer[1]:.0f})"
        return None, "keine"


def normalisiere(text: str) -> str:
    t = text.lower().replace("ß", "ss")
    t = re.sub(r"[^a-zäöüéèàçîâêô\s-]", " ", t)
    return re.sub(r"\s+", " ", t).strip()
