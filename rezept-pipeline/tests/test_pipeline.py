"""Tests ohne Netzwerk: python -m pytest tests"""
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent.parent))
from naehrwertdb import NaehrwertDB  # noqa: E402
from pipeline import Pipeline, naehrwerte_berechnen  # noqa: E402
from quellen import AbrufFehler, jsonld_rezept  # noqa: E402
from zutaten import zerlegen  # noqa: E402

DB_DATEI = Path(__file__).parent.parent / "daten" / "Schweizer_Naehrwertdatenbank.xlsx"
pytestmark = pytest.mark.skipif(not DB_DATEI.exists(), reason="Nährwertdatenbank fehlt: einmal pipeline.py starten")


@pytest.fixture(scope="module")
def db():
    return NaehrwertDB(DB_DATEI)


@pytest.mark.parametrize("zeile, name, gramm", [
    ("250 g rote Linsen", "Linse, geschält, getrocknet", 250),
    ("1 große Kaffeetasse rote Linsen (ca. 250 gr.)", "Linse, geschält, getrocknet", 250),
    ("3 Möhren", "Karotte, roh", 240),
    ("1 EL Olivenöl", "Olivenöl", 13.8),
    ("2-3 Zwiebeln", "Zwiebel, roh", 250),
    ("1/2 TL Salz", "Kochsalz mit Jod", 3),
    ("1,5 dl Vollmilch", "Vollmilch, pasteurisiert", None),
    ("200 g Kirschtomaten", "Tomate, roh", 200),
    ("2 EL Dijonsenf", "Senf", None),
    ("1 TL Apfelessig", "Essig", None),
    ("Saft von 1 Zitrone", "Zitronensaft", 40),
    ("etwa 250 g Fischfilets (zum Beispiel Kabeljau)", "Dorsch, roh", 250),
])
def test_zerlegen(db, zeile, name, gramm):
    z = zerlegen(zeile, db)
    assert z.lebensmittel and z.lebensmittel.name == name
    if gramm is not None:
        assert z.gramm == pytest.approx(gramm, rel=0.05)


@pytest.mark.parametrize("zeile", ["Salz und Pfeffer nach Belieben", "1,2 l Wasser", "eine Prise Muskat", "1 TL Kreuzkümmel"])
def test_ausserdem(db, zeile):
    assert zerlegen(zeile, db).ausserdem


def test_ohne_menge_ist_unbekannt(db):
    z = zerlegen("Olivenöl", db)
    assert not z.ausserdem and z.gramm is None


def test_kokosmilch_bewusst_unbekannt(db):
    assert zerlegen("400 ml Kokosmilch", db).lebensmittel is None


def test_naehrwerte_pro_portion(db):
    zutaten = [zerlegen(z, db) for z in ["250 g rote Linsen", "240 g Möhren", "200 g Lauch", "14 g Olivenöl"]]
    nw, _, _ = naehrwerte_berechnen(zutaten, 4)
    gesamt, _, _ = naehrwerte_berechnen(zutaten, 1)
    assert nw.kcal == pytest.approx(gesamt.kcal / 4, abs=1)
    assert 200 < nw.kcal < 350


class FakeAbrufer:
    def __init__(self, html):
        self.html = html

    def holen(self, url):
        return self.html


SEITE = """<html><head><script type="application/ld+json">
{"@context":"https://schema.org","@graph":[{"@type":"WebPage"},{"@type":["Recipe"],
 "name":"Linsensuppe","recipeYield":"4 Portionen","license":"%s",
 "recipeIngredient":["250 g rote Linsen","3 Möhren","1 Stange Lauch","1 EL Olivenöl","1,2 l Wasser"],
 "recipeInstructions":[{"@type":"HowToStep","text":"Gemüse schneiden."},{"@type":"HowToStep","text":"20 Minuten kochen."}],
 "totalTime":"PT35M","suitableForDiet":"https://schema.org/VeganDiet"}]}
</script></head></html>"""


def test_jsonld_offene_lizenz(db):
    roh = jsonld_rezept(FakeAbrufer(SEITE % "https://creativecommons.org/licenses/by-sa/4.0/"), "https://x.example/r", set())
    assert roh.portionen == 4 and len(roh.zutaten) == 5 and len(roh.schritte) == 2
    assert roh.vegetarisch == "Vegan" and roh.zeit_bis_servierung_min == 35
    p = Pipeline(db, None)
    p.verarbeiten(roh)
    assert p.uebernommen, p.abgelehnt
    r = p.uebernommen[0]
    assert "vegan" in r["tags"] and r["ausserdem"] == ["1,2 l Wasser"]
    assert r["schritte"][1]["dauer_min"] == 20


def test_jsonld_ohne_lizenz_wird_uebersprungen():
    with pytest.raises(AbrufFehler):
        jsonld_rezept(FakeAbrufer(SEITE % "Alle Rechte vorbehalten"), "https://x.example/r", set())


def test_jsonld_erlaubte_domain():
    roh = jsonld_rezept(FakeAbrufer(SEITE % ""), "https://www.x.example/r", {"x.example"})
    assert roh.titel == "Linsensuppe"
