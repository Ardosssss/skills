"""Rezepte abrufen: höflich (robots.txt, 1 Anfrage/Sekunde pro Domain, Cache)
und nur aus Quellen mit offener Lizenz oder ausdrücklicher Erlaubnis."""
from __future__ import annotations

import hashlib
import html
import json
import re
import time
import urllib.robotparser
from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional
from urllib.parse import quote, unquote, urljoin, urlparse

import httpx

from zutaten import wiki_bereinigen

OFFENE_LIZENZEN = re.compile(
    r"creativecommons\.org/(licenses/(by|by-sa)/|publicdomain/)|\bcc[- ]?by(-sa)?\b|\bcc0\b|public domain|gemeinfrei", re.I)


class AbrufFehler(Exception):
    pass


class Abrufer:
    def __init__(self, user_agent: str, cache_dir: Path, pause: float = 1.0):
        self.ua = user_agent
        self.pause = pause
        self.cache_dir = cache_dir
        cache_dir.mkdir(parents=True, exist_ok=True)
        self.client = httpx.Client(headers={"User-Agent": user_agent}, timeout=20, follow_redirects=True)
        self.robots: dict[str, Optional[urllib.robotparser.RobotFileParser]] = {}
        self.letzter_abruf: dict[str, float] = {}

    def _warten(self, host: str):
        seit = time.monotonic() - self.letzter_abruf.get(host, 0)
        if seit < self.pause:
            time.sleep(self.pause - seit)
        self.letzter_abruf[host] = time.monotonic()

    def erlaubt(self, url: str) -> bool:
        teile = urlparse(url)
        basis = f"{teile.scheme}://{teile.netloc}"
        if basis not in self.robots:
            self._warten(teile.netloc)
            try:
                r = self.client.get(basis + "/robots.txt")
            except httpx.HTTPError:
                self.robots[basis] = None      # unbekannt -> vorsichtshalber nicht abrufen
            else:
                rp = urllib.robotparser.RobotFileParser()
                if r.status_code == 200:
                    rp.parse(r.text.splitlines())
                elif 400 <= r.status_code < 500:
                    rp.allow_all = True        # keine robots.txt = keine Einschränkung
                else:
                    rp.disallow_all = True
                self.robots[basis] = rp
        rp = self.robots[basis]
        return rp is not None and rp.can_fetch(self.ua, url)

    def holen(self, url: str) -> str:
        datei = self.cache_dir / (hashlib.sha1(url.encode()).hexdigest() + ".txt")
        if datei.exists():
            return datei.read_text(encoding="utf-8")
        if not self.erlaubt(url):
            raise AbrufFehler("robots.txt verbietet den Abruf")
        self._warten(urlparse(url).netloc)
        try:
            r = self.client.get(url)
            r.raise_for_status()
        except httpx.HTTPError as e:
            raise AbrufFehler(f"Netzwerkfehler: {e}") from e
        datei.write_text(r.text, encoding="utf-8")
        return r.text


@dataclass
class RohRezept:
    url: str
    titel: str
    portionen: Optional[float]
    zutaten: list[str]
    schritte: list[str]
    lizenz: str
    lizenz_url: str
    urheber: str
    kategorie: str = ""              # z. B. "Suppen und Eintöpfe"
    sammlung: str = ""               # Kategorie, über die das Rezept gefunden wurde
    vegetarisch: Optional[str] = None  # "Ja" | "Nein" | "Vegan" | None
    zeit_bis_servierung_min: Optional[int] = None
    zusatz: dict = field(default_factory=dict)


# ---------------------------------------------------------------------------
# Wikibooks-Kochbuch (CC BY-SA 4.0)
# ---------------------------------------------------------------------------
WB_BASIS = "https://de.wikibooks.org"


def _minuten(text: str) -> Optional[int]:
    if not text:
        return None
    t = text.lower()
    h = re.search(r"(\d+(?:[.,]\d+)?)\s*(?:h|std|stunde)", t)
    m = re.findall(r"(\d+)\s*(?:-|–|bis)?\s*(\d+)?\s*(?:min|minuten)", t)
    gesamt = 0.0
    if h:
        gesamt += float(h[1].replace(",", ".")) * 60
    if m:
        a, b = m[0]
        gesamt += int(b or a)
    if not h and not m:
        zahl = re.search(r"(\d+)", t)
        return int(zahl[1]) if zahl else None
    return int(gesamt)


def wikibooks_kategorie(abrufer: Abrufer, kategorie: str) -> list[str]:
    url = f"{WB_BASIS}/wiki/Kategorie:{quote(kategorie.replace(' ', '_'))}"
    titel = []
    while url:
        seite = abrufer.holen(url)
        bereich = seite.split('id="mw-pages"', 1)[-1]
        for href in re.findall(r'href="(/wiki/Kochbuch/[^"#?]+)"', bereich):
            t = unquote(href[len("/wiki/"):]).replace("_", " ")
            if t not in titel and not t.startswith("Kochbuch/ Vorlage"):
                titel.append(t)
        weiter = re.search(r'href="([^"]+)"[^>]*>nächste Seite', bereich)
        url = urljoin(WB_BASIS, html.unescape(weiter[1])) if weiter else None
    return titel


ZAHLWORT = {"eine": 1, "ein": 1, "zwei": 2, "drei": 3, "vier": 4, "fünf": 5, "sechs": 6, "acht": 8, "zehn": 10, "zwölf": 12}


def _portionen(text: str, nur_mit_wort: bool = False) -> Optional[float]:
    """'4', '4-6', 'für zwei Personen', '(ca. 4 Portionen)'."""
    zahl = r"(\d+|" + "|".join(ZAHLWORT) + r")"
    m = re.search(zahl + r"\s*(?:[-–]\s*\d+\s*)?(?:portionen|personen|portion|person|pers\.)", text, re.I)
    if not m and not nur_mit_wort:
        m = re.search(r"(\d+)", text)
    if not m:
        return None
    w = m[1].lower()
    return float(ZAHLWORT.get(w) or w)


def _abschnitt(wikitext: str, *namen: str) -> str:
    for name in namen:
        m = re.search(rf"^==+\s*{name}[^=\n]*==+\s*$(.*?)(?=^==[^=]|\Z)", wikitext, re.M | re.S | re.I)
        if m:
            return m[1]
    return ""


def _aufzaehlung(text: str, fliesstext: bool = False) -> list[str]:
    punkte = [wiki_bereinigen(z[1]) for z in re.finditer(r"^[*#]+\s*(.+)$", text, re.M)]
    punkte = [p for p in punkte if p and not re.match(r"^\S+\s*=\s*\S", p)]   # "g = Gramm" (Legende)
    if punkte or not fliesstext:
        return punkte
    # Zubereitung als Fliesstext: jeder Absatz (bzw. Satzgruppe) wird ein Schritt
    absaetze = [wiki_bereinigen(a) for a in re.split(r"\n\s*\n|\n(?=[A-ZÄÖÜ])", text)]
    absaetze = [a for a in absaetze if a and not a.startswith(("{|", "|", "!", "=", "[[Bild", "[[Datei", "[[Image"))]
    if len(absaetze) == 1:
        absaetze = [s.strip() for s in re.split(r"(?<=[.!])\s+(?=[A-ZÄÖÜ])", absaetze[0]) if s.strip()]
    return absaetze


def wikibooks_rezept(abrufer: Abrufer, titel: str) -> RohRezept:
    seite = f"{WB_BASIS}/wiki/{quote(titel.replace(' ', '_'))}"
    wt = abrufer.holen(seite + "?action=raw")
    box = {}
    b = re.search(r"\{\{:?Kochbuch/[ _]Vorlage/[ _]RezeptBox(.*?)\n\}\}", wt, re.S)
    if b:
        for k, v in re.findall(r"^\|\s*([^=\n]+?)\s*=\s*(.*)$", b[1], re.M):
            box[k.strip()] = re.sub(r"<!--.*?-->", "", v).strip()

    zutaten_text = _abschnitt(wt, "Zutaten")
    portionen = _portionen(box.get("Portionen", "")) or _portionen(wt, nur_mit_wort=True)

    return RohRezept(
        url=seite,
        titel=titel.split("/", 1)[-1].strip(),
        portionen=portionen,
        zutaten=_aufzaehlung(zutaten_text),
        schritte=_aufzaehlung(_abschnitt(wt, "Zubereitung", "Zubereitungsschritte"), fliesstext=True),
        lizenz="CC BY-SA 4.0",
        lizenz_url="https://creativecommons.org/licenses/by-sa/4.0/deed.de",
        urheber=f"Wikibooks-Autorinnen und -Autoren (Versionsgeschichte: {seite}?action=history)",
        kategorie=box.get("Kategorie", ""),
        vegetarisch=box.get("Vegetarisch") or None,
        zeit_bis_servierung_min=_minuten(box.get("Zeit bis Servierung", "")),
    )


# ---------------------------------------------------------------------------
# Beliebige Website mit schema.org/Recipe (JSON-LD)
# Nur mit offener Lizenz im JSON-LD oder Domain in erlaubte_domains.txt
# ---------------------------------------------------------------------------
def _ist_rezept(obj) -> bool:
    typ = obj.get("@type") if isinstance(obj, dict) else None
    typen = typ if isinstance(typ, list) else [typ]
    return any(isinstance(t, str) and t.split("/")[-1] == "Recipe" for t in typen)


def _rezepte_finden(daten) -> list[dict]:
    gefunden = []
    if isinstance(daten, list):
        for d in daten:
            gefunden += _rezepte_finden(d)
    elif isinstance(daten, dict):
        if _ist_rezept(daten):
            gefunden.append(daten)
        for schluessel in ("@graph", "mainEntity", "itemListElement"):
            if schluessel in daten:
                gefunden += _rezepte_finden(daten[schluessel])
    return gefunden


def _anweisungen(wert) -> list[str]:
    if isinstance(wert, str):
        teile = re.split(r"\n+|(?<=\.)\s+(?=[A-ZÄÖÜ])", html.unescape(re.sub(r"<[^>]+>", " ", wert)))
        return [t.strip() for t in teile if t.strip()]
    if isinstance(wert, list):
        schritte = []
        for w in wert:
            schritte += _anweisungen(w)
        return schritte
    if isinstance(wert, dict):
        if "itemListElement" in wert:
            return _anweisungen(wert["itemListElement"])
        return _anweisungen(wert.get("text") or wert.get("name") or "")
    return []


def _iso_dauer_min(wert) -> Optional[int]:
    if not isinstance(wert, str):
        return None
    m = re.match(r"P(?:\d+D)?T?(?:(\d+)H)?(?:(\d+)M)?", wert)
    if not m or not (m[1] or m[2]):
        return None
    return int(m[1] or 0) * 60 + int(m[2] or 0)


def _text(wert) -> str:
    if isinstance(wert, list):
        return " ".join(_text(w) for w in wert)
    if isinstance(wert, dict):
        return wert.get("name") or wert.get("url") or wert.get("@id") or ""
    return str(wert or "")


def jsonld_rezept(abrufer: Abrufer, url: str, erlaubte_domains: set[str]) -> RohRezept:
    seite = abrufer.holen(url)
    rezepte = []
    for block in re.findall(r'<script[^>]+type=["\']application/ld\+json["\'][^>]*>(.*?)</script>', seite, re.S | re.I):
        try:
            rezepte += _rezepte_finden(json.loads(html.unescape(block.strip())))
        except json.JSONDecodeError:
            continue
    if not rezepte:
        raise AbrufFehler("Kein schema.org/Recipe (JSON-LD) gefunden")
    r = rezepte[0]

    lizenz = _text(r.get("license"))
    domain = urlparse(url).netloc.removeprefix("www.")
    if not OFFENE_LIZENZEN.search(lizenz) and domain not in erlaubte_domains:
        raise AbrufFehler(f"Keine offene Lizenz ({lizenz or 'keine Angabe'}) und Domain nicht in erlaubte_domains.txt")

    portionen = None
    ertrag = r.get("recipeYield")
    p = re.search(r"(\d+)", _text(ertrag[0] if isinstance(ertrag, list) and ertrag else ertrag))
    if p:
        portionen = float(p[1])
    diaet = _text(r.get("suitableForDiet")).lower()
    return RohRezept(
        url=url,
        titel=html.unescape(_text(r.get("name"))).strip(),
        portionen=portionen,
        zutaten=[html.unescape(z) for z in r.get("recipeIngredient") or r.get("ingredients") or [] if isinstance(z, str)],
        schritte=_anweisungen(r.get("recipeInstructions")),
        lizenz=lizenz or "ausdrückliche Erlaubnis (erlaubte_domains.txt)",
        lizenz_url=lizenz if lizenz.startswith("http") else "",
        urheber=_text(r.get("author")) or domain,
        kategorie=_text(r.get("recipeCategory")),
        vegetarisch="Vegan" if "vegan" in diaet else ("Ja" if "vegetarian" in diaet else None),
        zeit_bis_servierung_min=_iso_dauer_min(r.get("totalTime")),
    )
