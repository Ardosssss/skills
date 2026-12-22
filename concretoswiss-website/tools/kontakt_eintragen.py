#!/usr/bin/env python3
"""Telefon- und WhatsApp-Nummer in alle Seiten eintragen (nur Python-Standardbibliothek).

Die Seiten tragen für Telefon und WhatsApp Platzhalter:
  <… data-platzhalter="telefon" hidden>          Element, das erst mit der Nummer erscheint
  <a data-kontakt="telefon">                      Link, noch ohne href
  <span data-kontakt-nummer="telefon">…</span>    sichtbare Nummer
dasselbe mit "whatsapp", dazu in index.html das JSON-LD-Objekt HomeAndConstructionBusiness.

Das Werkzeug ändert nur diese Stellen, alles andere bleibt Zeichen für Zeichen gleich:
  - bei den Platzhaltern der eingetragenen Art fällt hidden weg; bei Telefon auch
    data-platzhalter, bei WhatsApp wird daraus die bleibende Kennung data-kontakt-inhalt="whatsapp",
  - Links erhalten href="tel:+41…" bzw. href="https://wa.me/41…"; WhatsApp-Links zudem
    rel="noreferrer" (wie die Instagram-Links), falls sie noch kein rel tragen,
  - die Spans erhalten die Nummer in der Form 0XX XXX XX XX,
  - im JSON-LD steht danach "telephone": "+41 XX XXX XX XX" (direkt nach "email"),
  - mit --ohne-whatsapp fallen alle WhatsApp-Platzhalter samt Inhalt weg, ebenso alle Elemente
    mit data-kontakt-inhalt="whatsapp", also auch WhatsApp-Stellen, die schon eingetragen und
    sichtbar sind (etwa die Absätze in Impressum und Datenschutzerklärung). Diese nennt das
    Werkzeug mit Datei und Zeile.
data-kontakt, data-kontakt-nummer und data-kontakt-inhalt bleiben stehen. Eine Nummer lässt sich
deshalb später mit demselben Befehl ändern, und ein zweiter Lauf mit derselben Nummer ändert nichts.
Ohne eine WhatsApp-Option bleiben die WhatsApp-Platzhalter, wie sie sind.

Sichtbare WhatsApp-Stellen ohne Platzhalter und ohne data-kontakt-inhalt (von Hand eingefügt oder
mit einer älteren Version dieses Werkzeugs freigeschaltet) entfernt --ohne-whatsapp nicht. Es nennt
sie als Warnung mit Datei und Zeile zum Entfernen von Hand: Links, Nummern, Attribute und jeden
Text, der WhatsApp nennt (etwa «Oder per WhatsApp:»), dazu WhatsApp im JSON-LD.

Ohne --schreiben ist es ein Probelauf: Er zeigt die Änderungen als Diff und schreibt nichts.
Bearbeitet werden alle *.html direkt im Ordner der Website (nicht in Unterordnern).

Beispiele (im Ordner der Website; NUMMER durch die bestätigte Nummer ersetzen):
  python3 tools/kontakt_eintragen.py --telefon "NUMMER"
  python3 tools/kontakt_eintragen.py --telefon "NUMMER" --whatsapp-wie-telefon --schreiben
  python3 tools/kontakt_eintragen.py --telefon "NUMMER" --ohne-whatsapp --schreiben

Nummern: Schweizer Festnetz- und Handynummern (Ortsnetze 021 bis 091, auch 058, und Handy 07x),
geschrieben als 0XX XXX XX XX, +41 XX XXX XX XX, 0041 XX XXX XX XX oder +41 (0)XX XXX XX XX, mit
Leerzeichen, Punkten, Schrägstrichen oder Bindestrichen. Unsichtbare Zeichen aus kopierten Nummern
(etwa aus den Kontakten) stören nicht. Abgelehnt werden ausländische Nummern und, bewusst,
Service- und Mehrwertnummern (0800, 084x, 086x, 0878, 090x …): Sie werden anders gruppiert
(0800 XXX XXX), kosten Anrufende teils Geld und taugen nicht für WhatsApp.

Exit-Codes: 0 in Ordnung, 1 eine Seite liess sich nicht bearbeiten oder schreiben,
2 ungültige Angaben (zum Beispiel eine ungültige Nummer).
"""
import argparse
import difflib
import html
import json
import os
import re
import subprocess
import sys
import tempfile
import unicodedata
from pathlib import Path

# ---------------------------------------------------------------- Konstanten

# Platzhalter-Arten der Konvention; andere Werte gelten als Tippfehler
ARTEN = ('telefon', 'whatsapp', 'einsatzgebiet', 'ablauf', 'foto', 'referenz-muster', 'schadstoff-hinweis')
NAMEN = {'telefon': 'Telefon', 'whatsapp': 'WhatsApp'}
GESCHAEFT = 'HomeAndConstructionBusiness'

# Bleibende Kennung freigeschalteter Inhalte: Beim Eintragen wird aus data-platzhalter="whatsapp"
# data-kontakt-inhalt="whatsapp". So findet --ohne-whatsapp diese Stellen auch dann, wenn WhatsApp
# schon eingetragen war. Telefon braucht keine Kennung, denn es gibt kein --ohne-telefon; dort
# fallen hidden und data-platzhalter wie bisher ganz weg.
KENNUNG = 'data-kontakt-inhalt'
MIT_KENNUNG = ('whatsapp',)
# WhatsApp in Text und Attributen: der Name oder ein Link auf wa.me bzw. www.wa.me (nicht etwa
# «kiwa.media» oder «wa.me.example»)
WHATSAPP_BEZUG = re.compile(r'whatsapp|(?<![\w.-])(?:www\.)?wa\.me(?![\w-]|\.\w)', re.I)

# Erste Ziffer nach +41: 2 bis 7 (Ortsnetze 021 bis 071, auch 058; Handy 075 bis 079). Mit 8 und 9
# beginnen nur die Ortsnetze 081 (Graubünden) und 091 (Tessin); alle anderen 08x und 09x sind
# Service- und Mehrwertnummern und bewusst ausgeschlossen, siehe oben.
ERSTE_ZIFFER_OK = '234567'
ORTSNETZE_8_9 = ('81', '91')
HANDY = ('75', '76', '77', '78', '79')

LEER = ' \t\n\r\f'      # Leerraum im Sinn von HTML; ein geschütztes Leerzeichen zählt nicht dazu

# Elemente ohne Inhalt und Endtag
LEERE_ELEMENTE = frozenset('area base basefont bgsound br col embed frame hr img input keygen link '
                           'meta param source track wbr'.split())
# Elemente, deren Inhalt reiner Text ist (darin gibt es keine Tags)
ROHTEXT = frozenset('script style xmp iframe noembed noframes textarea title'.split())
FREMD = frozenset(('svg', 'math'))      # dort schliesst «/>» ein Element
# Elemente, deren Endtag weggelassen werden darf
OPTIONALES_ENDE = frozenset('p li dt dd option optgroup rb rt rp rtc tr td th thead tbody tfoot '
                            'colgroup caption'.split())
# Starttags, die ein offenes <p> schliessen
P_SCHLIESSER = frozenset('address article aside blockquote center details dialog dir div dl fieldset '
                         'figcaption figure footer header hgroup main menu nav ol p search section '
                         'summary ul h1 h2 h3 h4 h5 h6 pre listing form li dd dt plaintext table hr '
                         'xmp'.split())
P_GRENZE = frozenset('applet button caption html marquee object table td th template svg math'.split())
# Besondere Elemente (HTML-Standard); ohne address, div und p begrenzen sie die Suche nach <li>, <dt>, <dd>
BESONDERE = frozenset('address applet area article aside base basefont bgsound blockquote body br button '
                      'caption center col colgroup dd details dir div dl dt embed fieldset figcaption '
                      'figure footer form frame frameset h1 h2 h3 h4 h5 h6 head header hgroup hr html '
                      'iframe img input keygen li link listing main marquee menu meta nav noembed '
                      'noframes noscript object ol p param plaintext pre script search section select '
                      'source style summary table tbody td template textarea tfoot th thead title tr '
                      'track ul wbr xmp svg math'.split())
LISTEN_GRENZE = BESONDERE - {'address', 'div', 'p', 'li', 'dd', 'dt'}


class NummerFehler(ValueError):
    """Die eingegebene Nummer ist keine gültige Schweizer Festnetz- oder Handynummer."""


class HtmlFehler(Exception):
    """Der Aufbau einer Seite passt nicht; die Seite bleibt dann unverändert."""


# ---------------------------------------------------------------- Nummern

class Nummer:
    """Schweizer Nummer, gespeichert als 9 Ziffern nach +41 (erste Ziffer nicht 0)."""

    def __init__(self, ziffern):
        self.ziffern = ziffern

    def _gruppen(self):
        z = self.ziffern
        return z[:2], z[2:5], z[5:7], z[7:]

    @property
    def anzeige(self):
        """Form für den sichtbaren Text: 0XX XXX XX XX."""
        a, b, c, d = self._gruppen()
        return f'0{a} {b} {c} {d}'

    @property
    def jsonld(self):
        """Form für das JSON-LD: +41 XX XXX XX XX."""
        a, b, c, d = self._gruppen()
        return f'+41 {a} {b} {c} {d}'

    @property
    def tel(self):
        """Link zum Anrufen, E.164 ohne Leerzeichen."""
        return 'tel:+41' + self.ziffern

    @property
    def wa(self):
        """Link zu WhatsApp: nur Ziffern, ohne Plus und ohne führende 0."""
        return 'https://wa.me/41' + self.ziffern


def _ist_trenner(c):
    """Trennzeichen in Nummern: jeder Leerraum, Punkt, Schrägstrich, Binde-, Gedanken- und Minusstriche."""
    return c.isspace() or c in './' or c == '\u2212' or unicodedata.category(c) == 'Pd'


def _zeichen(c):
    """Zeichen für eine Meldung; unsichtbare und ungewöhnliche als U+XXXX."""
    return c if c.isprintable() and not c.isspace() and ord(c) < 0x2000 else f'U+{ord(c):04X}'


def nummer_lesen(eingabe, was='Telefonnummer'):
    """Liest eine Schweizer Nummer und gibt sie als Nummer zurück (sonst NummerFehler)."""
    roh = (eingabe or '').strip()
    # Vollbreite Ziffern und besondere Leerzeichen vereinheitlichen; unsichtbare Formatzeichen
    # (Richtungsmarken U+202A bis U+202E aus kopierten Kontakten, U+200B, U+FEFF) fallen weg
    s = unicodedata.normalize('NFKC', roh)
    s = ''.join(c for c in s if unicodedata.category(c) != 'Cf' and not _ist_trenner(c))
    if not s:
        raise NummerFehler(f'Die {was} ist leer.')
    # «+41 (0)41 …»: die (0) direkt nach der Landesvorwahl fällt weg
    s = re.sub(r'^(\+41|0041)\(0\)', r'\1', s)
    falsch = sorted(set(re.sub(r'[0-9+]', '', s)))
    if falsch:
        raise NummerFehler(f'Die {was} «{roh}» enthält unzulässige Zeichen ({" ".join(map(_zeichen, falsch))}). '
                           'Erlaubt sind Ziffern, ein + am Anfang, Leerzeichen, Punkte, Schrägstriche '
                           'und Bindestriche.')
    if '+' in s[1:]:
        raise NummerFehler(f'Die {was} «{roh}»: Das + darf nur am Anfang stehen.')
    if s.startswith('+') or s.startswith('00'):
        vorwahl = '+41' if s.startswith('+') else '0041'
        if not s.startswith(vorwahl):
            raise NummerFehler(f'Die {was} «{roh}» ist keine Schweizer Nummer. Unterstützt werden nur '
                               'Schweizer Nummern (+41 oder 0041).')
        rest = s[len(vorwahl):]
        if rest.startswith('0'):
            raise NummerFehler(f'Die {was} «{roh}»: Nach {vorwahl} fällt die 0 der Vorwahl weg '
                               f'({vorwahl} 41 … statt {vorwahl} 041 …), oder schreiben Sie +41 (0)41 ….')
        ziffern_gesamt = len(rest)
        soll = '9 Ziffern nach +41'
    elif s.startswith('0'):
        rest = s[1:]
        ziffern_gesamt = len(s)
        soll = '10 Ziffern, geschrieben 0XX XXX XX XX'
    else:
        raise NummerFehler(f'Die {was} «{roh}» muss mit 0 (Vorwahl, z. B. 041 …), +41 oder 0041 beginnen.')
    if len(rest) != 9:
        raise NummerFehler(f'Die {was} «{roh}» hat {ziffern_gesamt} Ziffern. Eine Schweizer Nummer '
                           f'hat {soll}.')
    if rest[0] in '89' and rest[:2] not in ORTSNETZE_8_9:
        raise NummerFehler(f'Die {was} «{roh}» ist eine Service- oder Mehrwertnummer (zum Beispiel 0800, '
                           '084x, 090x). Unterstützt werden Festnetz- und Handynummern (Ortsnetze 021 bis '
                           '091, Handy 07x).')
    if rest[0] not in ERSTE_ZIFFER_OK and rest[:2] not in ORTSNETZE_8_9:
        raise NummerFehler(f'Die {was} «{roh}» hat keine gültige Schweizer Vorwahl '
                           '(Ortsnetze 021 bis 091, Handy 07x).')
    return Nummer(rest)


# ---------------------------------------------------------------- HTML lesen

class Attr:
    """Ein Attribut mit seiner Lage im Text (Name bis Ende des Werts), dem Ende des Namens (nstop)
    und der Lage des Werts."""
    __slots__ = ('name', 'start', 'nstop', 'stop', 'wstart', 'wstop', 'quote', 'wert')


class Tag:
    """Starttag, Endtag, Kommentar oder Sonstiges (<!DOCTYPE …>) mit Lage im Text."""
    __slots__ = ('art', 'name', 'start', 'stop', 'attrs', 'selbst', 'inhalt')

    def __init__(self, art, name, start, stop, attrs=(), selbst=False):
        self.art, self.name, self.start, self.stop = art, name, start, stop
        self.attrs, self.selbst = list(attrs), selbst
        self.inhalt = None          # bei <script> usw.: (start, stop) des Inhalts

    def attr(self, name):
        for a in self.attrs:
            if a.name == name:
                return a
        return None

    def wert(self, name):
        a = self.attr(name)
        return None if a is None else a.wert


# Tagnamen enden wie im Browser nur an Leerraum im Sinn von HTML, «/» oder «>»
_TAGNAME = re.compile(r'[^\t\n\f\r />]*')


def zeile(text, pos):
    return text.count('\n', 0, pos) + 1


def _attribute(text, j):
    """Liest die Attribute eines Tags ab Position j bis zum schliessenden '>'.

    Gibt (attrs, stop, selbstschliessend) zurück oder None, wenn der Text vorher endet.
    Werte in doppelten oder einfachen Anführungszeichen dürfen '>' enthalten.
    """
    n = len(text)
    attrs = []
    while True:
        while j < n and text[j] in LEER:
            j += 1
        if j >= n:
            return None
        if text[j] == '>':
            return attrs, j + 1, False
        if text[j] == '/':
            if text.startswith('/>', j):
                return attrs, j + 2, True
            j += 1
            continue
        a = Attr()
        a.start = j
        j += 1                       # erstes Zeichen gehört immer zum Namen (auch ein '=')
        while j < n and text[j] not in LEER and text[j] not in '/>=':
            j += 1
        a.nstop = j
        a.name = text[a.start:j].lower()
        k = j
        while k < n and text[k] in LEER:
            k += 1
        if k < n and text[k] == '=':
            k += 1
            while k < n and text[k] in LEER:
                k += 1
            if k < n and text[k] in '"\'':
                zu = text.find(text[k], k + 1)
                if zu < 0:
                    return None
                a.quote, a.wstart, a.wstop, j = text[k], k + 1, zu, zu + 1
            else:
                a.quote, a.wstart = '', k
                while k < n and text[k] not in LEER and text[k] != '>':
                    k += 1
                a.wstop = j = k
            a.wert = html.unescape(text[a.wstart:a.wstop])
        else:
            a.quote = a.wstart = a.wstop = None
            a.wert = ''
        a.stop = j
        attrs.append(a)


def tags(text):
    """Alle Tags und Kommentare der Reihe nach, mit Lage im Text.

    Text dazwischen wird übersprungen, ebenso der Inhalt von <script>, <style>, <textarea> und
    <title> (darin gibt es keine Tags). Kommentare können Tags enthalten, die nicht zählen.
    """
    n = len(text)
    i = 0
    liste = []
    while True:
        lt = text.find('<', i)
        if lt < 0 or lt + 1 >= n:
            return liste
        c = text[lt + 1]
        if text.startswith('<!--', lt):
            # «-->» ab lt + 2 suchen, damit auch die kurzen Formen <!--> und <!---> enden wie im
            # Browser; «--!>» beendet einen Kommentar dort ebenfalls
            enden = [(z, z + 3) for z in (text.find('-->', lt + 2),) if z >= 0]
            enden += [(z, z + 4) for z in (text.find('--!>', lt + 4),) if z >= 0]
            stop = min(enden)[1] if enden else n
            liste.append(Tag('kommentar', '', lt, stop))
            i = stop
            continue
        if c in '!?':
            zu = text.find('>', lt + 2)
            stop = n if zu < 0 else zu + 1
            liste.append(Tag('sonst', '', lt, stop))
            i = stop
            continue
        if c == '/':
            d = text[lt + 2] if lt + 2 < n else ''
            if d.isascii() and d.isalpha():
                m = _TAGNAME.match(text, lt + 2)
                r = _attribute(text, m.end())
                if r is None:
                    return liste
                liste.append(Tag('end', m.group().lower(), lt, r[1]))
                i = r[1]
            elif d == '>':
                i = lt + 3                          # «</>» zählt nicht
            else:
                zu = text.find('>', lt + 2)         # «</ …>» gilt als Kommentar
                stop = n if zu < 0 else zu + 1
                liste.append(Tag('sonst', '', lt, stop))
                i = stop
            continue
        if c.isascii() and c.isalpha():
            m = _TAGNAME.match(text, lt + 1)
            name = m.group().lower()
            r = _attribute(text, m.end())
            if r is None:
                return liste
            t = Tag('start', name, lt, r[1], r[0], r[2])
            liste.append(t)
            i = t.stop
            if name in ROHTEXT:
                ende = re.compile(r'</' + re.escape(name) + r'[\t\n\f\r />]', re.I).search(text, t.stop)
                t.inhalt = (t.stop, ende.start() if ende else n)
                if not ende:
                    return liste
                i = ende.start()
            continue
        i = lt + 1                                  # ein '<' im Text, kein Tag


def _implizites_ende(text, pos):
    """Ende eines Elements ohne Endtag: direkt nach dem letzten Zeichen, das kein Leerraum ist."""
    while pos > 0 and text[pos - 1] in LEER:
        pos -= 1
    return pos, pos


def element_ende(text, liste, k):
    """Sucht zum Starttag liste[k] das Ende des Elements.

    Gibt (inhalt_stop, stop) zurück: inhalt_stop ist der Beginn des Endtags, stop die Position
    direkt danach. Berücksichtigt verschachtelte Elemente (auch mit demselben Namen), Elemente
    ohne Endtag (img, br, input …), «/>» in SVG, Kommentare und Skripte. Weggelassene Endtags
    sind nur dort erlaubt, wo HTML sie erlaubt (</li>, </p>, </td> …). Passt etwas nicht
    zusammen, gibt es einen HtmlFehler statt einer Vermutung.
    """
    st = liste[k]
    if st.name in LEERE_ELEMENTE or (st.selbst and st.name in FREMD):
        return st.stop, st.stop
    stapel = [st.name]

    def schliessen(namen, grenzen, t):
        """Schliesst das jüngste offene Element aus namen, wenn keine Grenze dazwischen liegt."""
        for i in range(len(stapel) - 1, -1, -1):
            if stapel[i] in namen:
                for x in stapel[i + 1:]:
                    if x not in OPTIONALES_ENDE:
                        raise HtmlFehler(f'<{x}> ist vor <{t.name}> in Zeile {zeile(text, t.start)} '
                                         'nicht geschlossen.')
                del stapel[i:]
                return
            if stapel[i] in grenzen:
                return

    for t in liste[k + 1:]:
        if t.art == 'start':
            if t.name in LEERE_ELEMENTE:
                continue
            if t.selbst and (t.name in FREMD or any(x in FREMD for x in stapel)):
                continue
            if t.name == 'li':
                schliessen({'li'}, LISTEN_GRENZE, t)
            elif t.name in ('dt', 'dd'):
                schliessen({'dt', 'dd'}, LISTEN_GRENZE, t)
            elif t.name == 'option' and stapel[-1] == 'option':
                stapel.pop()
            elif t.name == 'optgroup':
                schliessen({'option', 'optgroup'}, {'select', 'datalist'}, t)
            elif t.name == 'tr':
                schliessen({'tr'}, {'table', 'thead', 'tbody', 'tfoot', 'template'}, t)
            elif t.name in ('td', 'th'):
                schliessen({'td', 'th'}, {'tr', 'table', 'template'}, t)
            elif t.name in ('thead', 'tbody', 'tfoot'):
                schliessen({'thead', 'tbody', 'tfoot'}, {'table', 'template'}, t)
            if stapel and t.name in P_SCHLIESSER:
                schliessen({'p'}, P_GRENZE, t)
            if not stapel:
                return _implizites_ende(text, t.start)     # z. B. <li> ohne </li> vor dem nächsten <li>
            stapel.append(t.name)
        elif t.art == 'end':
            if t.name in stapel:
                i = len(stapel) - 1 - stapel[::-1].index(t.name)
                for x in stapel[i + 1:]:
                    if x not in OPTIONALES_ENDE:
                        raise HtmlFehler(f'<{x}> ist vor </{t.name}> in Zeile {zeile(text, t.start)} '
                                         'nicht geschlossen.')
                del stapel[i:]
                if not stapel:
                    return t.start, t.stop
            elif t.name in ('p', 'br'):
                continue                    # </p> ohne <p> und </br> erzeugen nur leere Elemente
            elif all(x in OPTIONALES_ENDE for x in stapel):
                return _implizites_ende(text, t.start)     # z. B. </ul> nach <li> ohne </li>
            else:
                raise HtmlFehler(f'</{t.name}> in Zeile {zeile(text, t.start)} passt nicht: '
                                 f'<{stapel[-1]}> ist noch offen.')
    raise HtmlFehler(f'Zu <{st.name}> in Zeile {zeile(text, st.start)} fehlt das Endtag.')


def _anwenden(text, aenderungen):
    """Ersetzt die Bereiche (start, stop, neu); sie dürfen sich nicht überlappen."""
    aenderungen = sorted(aenderungen, key=lambda x: (x[0], x[1]))
    for (a1, b1, _), (a2, _, _) in zip(aenderungen, aenderungen[1:]):
        if a2 < b1:
            raise HtmlFehler(f'Zwei Änderungen überlappen sich in Zeile {zeile(text, a2)}.')
    teile = []
    pos = 0
    for a, b, neu in aenderungen:
        teile.append(text[pos:a])
        teile.append(neu)
        pos = b
    teile.append(text[pos:])
    return ''.join(teile)


def platzhalter_art(t):
    return (t.wert('data-platzhalter') or '').strip()


def ist_whatsapp_inhalt(t):
    """WhatsApp-Platzhalter oder schon freigeschalteter WhatsApp-Inhalt (Kennung KENNUNG)."""
    return platzhalter_art(t) == 'whatsapp' or (t.wert(KENNUNG) or '').strip() == 'whatsapp'


def textbereiche(text, liste):
    """Bereiche (start, stop) mit Text zwischen den Tags. Kommentare und der Inhalt von <script>
    und <style> fehlen, denn sie erscheinen nicht auf der Seite."""
    bereiche = []
    pos = 0
    for t in liste:
        if t.start > pos:
            bereiche.append((pos, t.start))
        pos = max(pos, t.stop)
        if t.art == 'start' and t.name in ('script', 'style') and t.inhalt:
            pos = max(pos, t.inhalt[1])
    if pos < len(text):
        bereiche.append((pos, len(text)))
    return bereiche


def sichtbarer_text(text, bereiche, start, stop):
    """Text zwischen start und stop ohne Tags, mit aufgelösten Entitäten und zusammengefasstem
    Leerraum (bereiche aus textbereiche)."""
    teile = [text[max(a, start):min(b, stop)] for a, b in bereiche if a < stop and b > start]
    return ' '.join(html.unescape(''.join(teile)).split())


def _kurz(s, laenge=60):
    """s für eine Meldung, höchstens laenge Zeichen lang."""
    return s if len(s) <= laenge else s[:laenge - 1].rstrip() + '…'


def _beschreibung(was, inhalt):
    return f'{was} «{_kurz(inhalt)}»' if inhalt else was


# ---------------------------------------------------------------- Änderungen an einer Seite

def whatsapp_entfernen(text):
    """Entfernt jedes Element mit data-platzhalter="whatsapp" oder data-kontakt-inhalt="whatsapp"
    samt Inhalt, also verborgene Platzhalter und schon freigeschaltete WhatsApp-Inhalte.

    Bleibt auf der Zeile nur Leerraum übrig, fällt die ganze Zeile weg. Gibt (neuer Text, Anzahl
    entfernter Platzhalter, entfernte freigeschaltete Inhalte) zurück; diese als Liste von (Zeile,
    Beschreibung), die Zeile im Text vor dem Entfernen.
    """
    liste = tags(text)
    bereiche = []
    for k, t in enumerate(liste):
        if t.art == 'start' and ist_whatsapp_inhalt(t):
            bereiche.append((t.start, element_ende(text, liste, k)[1], t))
    aussen = []
    for a, b, t in sorted(bereiche, key=lambda x: x[0]):
        if aussen and a < aussen[-1][1]:
            continue                  # liegt in einem Element, das ohnehin wegfällt
        aussen.append((a, b, t))
    texte = textbereiche(text, liste)
    frei = [(zeile(text, a), _beschreibung(f'<{t.name}>', sichtbarer_text(text, texte, t.stop, b)))
            for a, b, t in aussen if platzhalter_art(t) != 'whatsapp']
    for a, b, _ in reversed(aussen):
        zs = text.rfind('\n', 0, a) + 1             # Anfang der Zeile mit dem Starttag
        ze = text.find('\n', b)                      # Ende der Zeile mit dem Endtag
        ze = len(text) if ze < 0 else ze
        if not text[zs:a].strip(LEER) and not text[b:ze].strip(LEER):
            text = text[:zs] + text[ze + 1:]
        else:
            text = text[:a] + text[b:]
    return text, len(aussen) - len(frei), frei


def attribute_entfernen(text, t, namen, ausser=None):
    """Änderungen, die die Attribute namen samt Leerraum davor aus dem Starttag t entfernen
    (das Attribut ausser bleibt stehen).

    Folgt nach einem entfernten Attribut direkt (ohne Leerraum) ein weiteres, bleibt ein
    Leerzeichen als Trenner stehen; sonst würde aus <li data-platzhalter="x"class="y"> ein
    <liclass="y">.
    """
    bereiche = []
    for a in t.attrs:
        if a.name not in namen or a is ausser:
            continue
        s = a.start
        while s > t.start and text[s - 1] in LEER:          # samt Leerraum davor
            s -= 1
        if bereiche and s <= bereiche[-1][1]:
            bereiche[-1][1] = a.stop                        # direkt anschliessend: zusammenfassen
        else:
            bereiche.append([s, a.stop])
    return [(s, e, '' if text[e] in LEER or text[e] in '/>' else ' ') for s, e in bereiche]


def platzhalter_freischalten(text, art):
    """Schaltet jedes Element mit data-platzhalter="<art>" frei: hidden fällt weg.

    Bei den Arten in MIT_KENNUNG (WhatsApp) wird aus dem Namen data-platzhalter die Kennung
    data-kontakt-inhalt; Wert und Anführungszeichen bleiben. Bei Telefon und bei einem Element,
    das die Kennung schon trägt, fällt data-platzhalter ganz weg.
    """
    aenderungen = []
    anzahl = 0
    for t in tags(text):
        if t.art != 'start' or platzhalter_art(t) != art:
            continue
        anzahl += 1
        erstes = t.attr('data-platzhalter')
        if art in MIT_KENNUNG and t.attr(KENNUNG) is None:
            aenderungen.append((erstes.start, erstes.nstop, KENNUNG))
            aenderungen += attribute_entfernen(text, t, ('hidden', 'data-platzhalter'), ausser=erstes)
        else:
            aenderungen += attribute_entfernen(text, t, ('hidden', 'data-platzhalter'))
    return _anwenden(text, aenderungen), anzahl


def links_setzen(text, art, href, datei, warnungen):
    """Setzt href bei jedem <a data-kontakt="<art>">. Gibt (Text, gefunden, geändert) zurück.

    WhatsApp-Links ohne rel erhalten rel="noreferrer", wie die Instagram-Links. Die Platzhalter
    tragen es noch nicht: Ein <a> ohne href, aber mit rel, gilt Suchmaschinen als kaputter Link.
    """
    aenderungen = []
    gefunden = geaendert = 0
    for t in tags(text):
        if t.art != 'start' or (t.wert('data-kontakt') or '').strip() != art:
            continue
        if t.name != 'a':
            warnungen.append(f'{datei}, Zeile {zeile(text, t.start)}: data-kontakt="{art}" steht an '
                             f'<{t.name}> statt an <a>; dort wird kein Link gesetzt.')
            continue
        gefunden += 1
        alt = t.attr('href')
        # Neues kommt vor data-kontakt, meist also direkt nach class
        dk = t.attr('data-kontakt')
        luecke = '' if text[dk.start - 1] in LEER else ' '
        rel = 'rel="noreferrer" ' if art == 'whatsapp' and t.attr('rel') is None else ''
        if alt is None:
            aenderungen.append((dk.start, dk.start, f'{luecke}href="{html.escape(href)}" {rel}'))
        else:
            if alt.wert == href and not rel:
                continue
            if alt.wert != href:
                if alt.quote:
                    aenderungen.append((alt.wstart, alt.wstop, html.escape(href)))
                else:
                    aenderungen.append((alt.start, alt.stop, f'href="{html.escape(href)}"'))
            if rel:
                aenderungen.append((dk.start, dk.start, f'{luecke}{rel}'))
        geaendert += 1
    return _anwenden(text, aenderungen), gefunden, geaendert


def nummern_setzen(text, art, anzeige, datei, warnungen):
    """Ersetzt den Inhalt jedes Elements mit data-kontakt-nummer="<art>" durch die Nummer."""
    liste = tags(text)
    aenderungen = []
    gefunden = geaendert = 0
    for k, t in enumerate(liste):
        if t.art != 'start' or (t.wert('data-kontakt-nummer') or '').strip() != art:
            continue
        if t.name in LEERE_ELEMENTE:
            warnungen.append(f'{datei}, Zeile {zeile(text, t.start)}: data-kontakt-nummer an '
                             f'<{t.name}> kann keinen Text aufnehmen.')
            continue
        gefunden += 1
        inhalt_stop = element_ende(text, liste, k)[0]
        if text[t.stop:inhalt_stop] != anzeige:
            aenderungen.append((t.stop, inhalt_stop, anzeige))
            geaendert += 1
    return _anwenden(text, aenderungen), gefunden, geaendert


# ---------------------------------------------------------------- JSON-LD

class JsonKnoten:
    """Objekt, Liste oder einfacher Wert mit Lage im JSON-Text."""
    __slots__ = ('art', 'start', 'stop', 'wert', 'mitglieder', 'elemente')

    def mitglied(self, schluessel):
        for m in self.mitglieder:
            if m[0] == schluessel:
                return m
        return None


_J_LEER = ' \t\n\r'
_J_STRING = re.compile(r'"(?:[^"\\\x00-\x1f]|\\(?:["\\/bfnrt]|u[0-9a-fA-F]{4}))*"')
_J_ATOM = re.compile(r'-?(?:0|[1-9][0-9]*)(?:\.[0-9]+)?(?:[eE][+-]?[0-9]+)?|true|false|null')


def _j_leer(s, i):
    while i < len(s) and s[i] in _J_LEER:
        i += 1
    return i


def _j_knoten(s, i):
    """Liest einen JSON-Wert ab i; gibt (Knoten, Position danach) zurück."""
    if i >= len(s):
        raise ValueError('JSON endet zu früh')
    k = JsonKnoten()
    k.start = i
    if s[i] in '{[':
        objekt = s[i] == '{'
        k.art = 'objekt' if objekt else 'liste'
        k.mitglieder, k.elemente = [], []
        zu = '}' if objekt else ']'
        i = _j_leer(s, i + 1)
        if i < len(s) and s[i] == zu:
            k.stop = i + 1
            return k, k.stop
        while True:
            if objekt:
                m = _J_STRING.match(s, i)
                if not m:
                    raise ValueError(f'Schlüssel erwartet an Stelle {i}')
                i = _j_leer(s, m.end())
                if i >= len(s) or s[i] != ':':
                    raise ValueError(f'«:» erwartet an Stelle {i}')
                w, i = _j_knoten(s, _j_leer(s, i + 1))
                k.mitglieder.append((json.loads(m.group()), m.start(), w))
            else:
                w, i = _j_knoten(s, i)
                k.elemente.append(w)
            i = _j_leer(s, i)
            if i < len(s) and s[i] == ',':
                i = _j_leer(s, i + 1)
                continue
            if i < len(s) and s[i] == zu:
                k.stop = i + 1
                return k, k.stop
            raise ValueError(f'«,» oder «{zu}» erwartet an Stelle {i}')
    m = (_J_STRING if s[i] == '"' else _J_ATOM).match(s, i)
    if not m:
        raise ValueError(f'unerwartetes Zeichen an Stelle {i}')
    k.art, k.wert, k.stop = 'wert', json.loads(m.group()), m.end()
    return k, k.stop


def json_lesen(s):
    json.loads(s)                     # klare Fehlermeldung bei ungültigem JSON
    k, i = _j_knoten(s, _j_leer(s, 0))
    if _j_leer(s, i) != len(s):
        raise ValueError('Zeichen nach dem JSON-Wert')
    return k


def _objekte(k):
    if k.art == 'objekt':
        yield k
        for _, _, w in k.mitglieder:
            yield from _objekte(w)
    elif k.art == 'liste':
        for e in k.elemente:
            yield from _objekte(e)


def _ist_geschaeft(obj):
    m = obj.mitglied('@type')
    if m is None:
        return False
    w = m[2]
    if w.art == 'wert':
        return w.wert == GESCHAEFT
    return w.art == 'liste' and any(e.art == 'wert' and e.wert == GESCHAEFT for e in w.elemente)


def _ld_skripte(text):
    for t in tags(text):
        if t.art == 'start' and t.name == 'script' and t.inhalt:
            typ = (t.wert('type') or '').split(';')[0].strip().lower()
            if typ == 'application/ld+json':
                yield t


def jsonld_telefon(text, wert, datei, warnungen):
    """Ergänzt oder ändert "telephone" im Objekt HomeAndConstructionBusiness.

    Fügt den Eintrag direkt nach "email" ein, mit demselben Einzug; alles andere im JSON bleibt
    stehen, wie es ist. Gibt (Text, Liste der Ergebnisse je Objekt) zurück.
    """
    eintrag_wert = json.dumps(wert, ensure_ascii=False)
    aenderungen = []
    ergebnisse = []
    for t in _ld_skripte(text):
        a0 = t.inhalt[0]
        inhalt = text[a0:t.inhalt[1]]
        try:
            baum = json_lesen(inhalt)
        except ValueError as e:
            warnungen.append(f'{datei}, Zeile {zeile(text, a0)}: Das JSON-LD ist kein gültiges JSON ({e}); '
                             '"telephone" wurde nicht eingetragen.')
            continue
        for obj in _objekte(baum):
            if not _ist_geschaeft(obj):
                continue
            tel = obj.mitglied('telephone')
            if tel is not None:
                w = tel[2]
                if w.art != 'wert' or not isinstance(w.wert, str):
                    warnungen.append(f'{datei}: "telephone" im JSON-LD ist kein einfacher Text; bitte von '
                                     'Hand prüfen.')
                    ergebnisse.append('nicht geändert')
                elif w.wert == wert:
                    ergebnisse.append('unverändert')
                else:
                    aenderungen.append((a0 + w.start, a0 + w.stop, eintrag_wert))
                    ergebnisse.append('geändert')
                continue
            nach = obj.mitglied('email') or (obj.mitglieder[-1] if obj.mitglieder else None)
            if nach is None:
                warnungen.append(f'{datei}: Das Objekt {GESCHAEFT} im JSON-LD ist leer; '
                                 '"telephone" wurde nicht eingetragen.')
                continue
            if nach[0] != 'email':
                warnungen.append(f'{datei}: Im JSON-LD fehlt "email"; "telephone" steht deshalb am Schluss '
                                 'des Objekts.')
            zs = inhalt.rfind('\n', 0, nach[1]) + 1
            einzug = inhalt[zs:nach[1]]
            if einzug.strip(' \t'):
                neu = f', "telephone": {eintrag_wert}'          # Objekt auf einer Zeile
            else:
                neu = f',{_zeilenende(text, a0 + nach[2].stop)}{einzug}"telephone": {eintrag_wert}'
            aenderungen.append((a0 + nach[2].stop, a0 + nach[2].stop, neu))
            ergebnisse.append('ergänzt')
    neu_text = _anwenden(text, aenderungen)
    if aenderungen:
        # Kontrolle: Das JSON bleibt gültig, und jedes bearbeitete Objekt trägt die neue Nummer
        soll = sum(1 for e in ergebnisse if e in ('unverändert', 'geändert', 'ergänzt'))
        if _mit_nummer(neu_text, wert) != soll:
            raise HtmlFehler('Interner Fehler beim Eintragen ins JSON-LD; die Seite bleibt unverändert.')
    return neu_text, ergebnisse


def _zeilenende(text, pos):
    """Zeilenende der Zeile, in der pos liegt (bei gemischten Dateien zählt die Stelle selbst)."""
    nl = text.find('\n', pos)
    if nl < 0:
        nl = text.rfind('\n', 0, pos)
    if nl < 0:
        return '\r\n' if '\r\n' in text else '\n'
    return '\r\n' if nl > 0 and text[nl - 1] == '\r' else '\n'


def _mit_nummer(text, wert):
    """Zahl der Objekte HomeAndConstructionBusiness, deren "telephone" schon wert ist."""
    anzahl = 0
    for t in _ld_skripte(text):
        try:
            baum = json_lesen(text[t.inhalt[0]:t.inhalt[1]])
        except ValueError:
            continue
        for obj in _objekte(baum):
            m = obj.mitglied('telephone') if _ist_geschaeft(obj) else None
            if m is not None and m[2].art == 'wert' and m[2].wert == wert:
                anzahl += 1
    return anzahl


# ---------------------------------------------------------------- Ablauf

class Auftrag:
    def __init__(self, nummern, ohne_whatsapp):
        self.nummern = nummern                  # {'telefon': Nummer, 'whatsapp': Nummer}
        self.ohne_whatsapp = ohne_whatsapp


def seite_bearbeiten(datei, text, auftrag, warnungen):
    """Wendet alle Änderungen auf den Text einer Seite an; gibt (neuer Text, Bericht) zurück."""
    bericht = {'entfernt': 0, 'entfernt_frei': [], 'jsonld': []}
    if auftrag.ohne_whatsapp:
        text, bericht['entfernt'], bericht['entfernt_frei'] = whatsapp_entfernen(text)
    for art, nummer in auftrag.nummern.items():
        text, sichtbar = platzhalter_freischalten(text, art)
        href = nummer.tel if art == 'telefon' else nummer.wa
        text, links, links_neu = links_setzen(text, art, href, datei, warnungen)
        text, spans, spans_neu = nummern_setzen(text, art, nummer.anzeige, datei, warnungen)
        bericht[art] = {'sichtbar': sichtbar, 'links': links, 'links_neu': links_neu,
                        'nummern': spans, 'nummern_neu': spans_neu}
    if 'telefon' in auftrag.nummern:
        text, bericht['jsonld'] = jsonld_telefon(text, auftrag.nummern['telefon'].jsonld, datei, warnungen)
    return text, bericht


def bestand(text):
    """Platzhalter je Art, die nach der Bearbeitung noch auf der Seite stehen."""
    platzhalter = {}
    for t in tags(text):
        if t.art == 'start' and t.attr('data-platzhalter') is not None:
            art = platzhalter_art(t)
            platzhalter[art] = platzhalter.get(art, 0) + 1
    return platzhalter


def whatsapp_bezuege(text):
    """WhatsApp-Stellen, die nach --ohne-whatsapp noch auf der Seite stehen, als Liste von
    (Zeile, Beschreibung), je Zeile ein Eintrag.

    Gefunden werden Links und Nummern (data-kontakt, data-kontakt-nummer="whatsapp"), Elemente
    mit einem Attribut, das WhatsApp oder wa.me nennt (href, title, aria-label, data-kontakt-inhalt
    mit anderer Schreibweise …), Text, der WhatsApp nennt, und WhatsApp im JSON-LD. Kommentare,
    Skripte und Stile zählen nicht. Was in einem schon genannten Element steht, erscheint nicht
    noch einmal.
    """
    liste = tags(text)
    texte = textbereiche(text, liste)
    funde = []                  # (Position, Beschreibung)
    genannt = []                # Lage der schon genannten Elemente

    def in_genanntem(pos):
        return any(a <= pos < b for a, b in genannt)

    for k, t in enumerate(liste):
        if t.art != 'start' or in_genanntem(t.start):
            continue
        if (t.wert('data-kontakt') or '').strip() == 'whatsapp':
            was = 'Link' if t.name == 'a' else f'<{t.name} data-kontakt="whatsapp">'
        elif (t.wert('data-kontakt-nummer') or '').strip() == 'whatsapp':
            was = 'Nummer'
        else:
            # Ein übrig gebliebener Platzhalter (etwa ein Tippfehler) ist verborgen und wird
            # schon als unbekannter Platzhalter gemeldet
            attr = next((a for a in t.attrs if a.name != 'data-platzhalter' and WHATSAPP_BEZUG.search(a.wert)),
                        None)
            if attr is None:
                continue
            was = f'<{t.name} {attr.name}="{_kurz(attr.wert, 40)}">'
        try:
            stop = element_ende(text, liste, k)[1]
        except HtmlFehler:
            stop = t.stop
        genannt.append((t.start, stop))
        funde.append((t.start, _beschreibung(was, sichtbarer_text(text, texte, t.stop, stop))))
    for a, b in texte:
        for m in WHATSAPP_BEZUG.finditer(text, a, b):
            if in_genanntem(m.start()):
                continue
            zs = text.rfind('\n', 0, m.start()) + 1
            ze = text.find('\n', m.start())
            ze = len(text) if ze < 0 else ze
            funde.append((m.start(), _beschreibung('Text', sichtbarer_text(text, texte, zs, ze))))
    for t in _ld_skripte(text):
        m = WHATSAPP_BEZUG.search(text, t.inhalt[0], t.inhalt[1])
        if m:
            funde.append((m.start(), 'JSON-LD nennt WhatsApp'))
    je_zeile = {}
    for pos, was in sorted(funde, key=lambda f: f[0]):
        eintraege = je_zeile.setdefault(zeile(text, pos), [])
        if was not in eintraege:
            eintraege.append(was)
    return [(z, ', '.join(eintraege)) for z, eintraege in je_zeile.items()]


def _mehrzahl(n, einzahl, mehrzahl):
    return f'{n} {einzahl if n == 1 else mehrzahl}'


def bericht_text(b, auftrag):
    """Kurzer Bericht für eine Seite: (was geändert wird, was schon stimmt)."""
    neu, aktuell = [], []
    teile = []
    if b['entfernt']:
        teile.append(f'{b["entfernt"]} Platzhalter')
    if b['entfernt_frei']:
        teile.append(_mehrzahl(len(b['entfernt_frei']), 'freigeschaltete Stelle', 'freigeschaltete Stellen'))
    if teile:
        neu.append('WhatsApp ' + ' und '.join(teile) + ' entfernt')
    for art in auftrag.nummern:
        x = b[art]
        teile = []
        if x['sichtbar']:
            teile.append(f'{x["sichtbar"]} Platzhalter sichtbar')
        if x['links_neu']:
            teile.append(_mehrzahl(x['links_neu'], 'Link', 'Links') + ' gesetzt')
        if x['nummern_neu']:
            teile.append(_mehrzahl(x['nummern_neu'], 'Nummer', 'Nummern') + ' eingesetzt')
        if teile:
            neu.append(f'{NAMEN[art]} ' + ', '.join(teile))
        teile = []
        if x['links'] > x['links_neu']:
            teile.append(_mehrzahl(x['links'] - x['links_neu'], 'Link', 'Links'))
        if x['nummern'] > x['nummern_neu']:
            teile.append(_mehrzahl(x['nummern'] - x['nummern_neu'], 'Nummer', 'Nummern'))
        if teile:
            aktuell.append(f'{NAMEN[art]} ' + ', '.join(teile))
    for e in b['jsonld']:
        if e == 'unverändert':
            aktuell.append('JSON-LD telephone')
        else:
            neu.append(f'JSON-LD telephone {e}')
    return neu, aktuell


def _zeilen(text):
    teile = text.split('\n')
    zeilen = [z + '\n' for z in teile[:-1]]
    if teile[-1]:
        zeilen.append(teile[-1])
    return zeilen


def diff_ausgeben(name, alt, neu):
    for z in difflib.unified_diff(_zeilen(alt), _zeilen(neu), f'a/{name}', f'b/{name}', n=2):
        if not z.endswith('\n'):
            z += '\n\\ No newline at end of file\n'
        sys.stdout.write(z)


def git_offen(ordner, namen):
    """Namen der Dateien, die laut git noch nicht committete Änderungen haben (ohne git: keine)."""
    offen = []
    for name in namen:
        try:
            r = subprocess.run(['git', '--no-optional-locks', 'status', '--porcelain', '--', name],
                               cwd=str(ordner), capture_output=True, text=True, timeout=30)
        except (OSError, subprocess.SubprocessError):
            return []
        if r.returncode != 0:
            return []                   # kein git-Repository
        if r.stdout.strip():
            offen.append(name)
    return offen


class _Hilfe(argparse.RawDescriptionHelpFormatter):
    def add_usage(self, usage, actions, groups, prefix=None):
        return super().add_usage(usage, actions, groups, 'Aufruf: ')


class _Parser(argparse.ArgumentParser):
    """argparse mit deutschen Fehlermeldungen (die häufigsten werden übersetzt)."""
    UEBERSETZUNG = [
        (r'unrecognized arguments: (.*)', r'unbekannte Angaben: \1'),
        (r'the following arguments are required: (.*)', r'Es fehlt: \1'),
        (r'argument (\S+): expected one argument', r'Bei \1 fehlt der Wert.'),
        (r'argument (\S+): expected at least one argument', r'Bei \1 fehlt der Wert.'),
        (r'argument (\S+): not allowed with argument (\S+)', r'\1 und \2 schliessen sich aus.'),
        (r'argument (\S+): ignored explicit argument (.*)', r'\1 erwartet keinen Wert (\2).'),
        (r'ambiguous option: (\S+) could match (.*)', r'Die Option \1 ist mehrdeutig: \2'),
    ]

    def error(self, message):
        for muster, ersatz in self.UEBERSETZUNG:
            neu, n = re.subn('^' + muster + '$', ersatz, message)
            if n:
                message = neu
                break
        self.print_usage(sys.stderr)
        self.exit(2, f'Fehler: {message}\n')


def _parser():
    ap = _Parser(description=__doc__, formatter_class=_Hilfe, add_help=False)
    ap._optionals.title = 'Optionen'
    ap.add_argument('-h', '--help', action='help', help='diese Hilfe anzeigen und beenden')
    ap.add_argument('--telefon', metavar='NUMMER',
                    help='Telefonnummer in der Form 0XX XXX XX XX (Schreibweise wie oben beschrieben)')
    ap.add_argument('--whatsapp', metavar='NUMMER', help='WhatsApp-Nummer eintragen')
    ap.add_argument('--whatsapp-wie-telefon', action='store_true',
                    help='für WhatsApp dieselbe Nummer wie bei --telefon verwenden')
    ap.add_argument('--ohne-whatsapp', action='store_true',
                    help='alle WhatsApp-Platzhalter und freigeschalteten WhatsApp-Inhalte '
                         '(data-kontakt-inhalt="whatsapp") samt Inhalt entfernen; andere '
                         'WhatsApp-Stellen nennt es zum Entfernen von Hand')
    ap.add_argument('--schreiben', action='store_true',
                    help='Änderungen wirklich schreiben (ohne: Probelauf mit Diff)')
    ap.add_argument('--ordner', default=str(Path(__file__).resolve().parent.parent),
                    help='Ordner der Website (Standard: der Ordner über tools/)')
    return ap


def main(argv=None):
    for strom in (sys.stdout, sys.stderr):
        try:
            strom.reconfigure(errors='backslashreplace')
        except AttributeError:
            pass
    ap = _parser()
    args = ap.parse_args(argv)
    wa_optionen = [o for o, an in (('--whatsapp', args.whatsapp is not None),
                                   ('--whatsapp-wie-telefon', args.whatsapp_wie_telefon),
                                   ('--ohne-whatsapp', args.ohne_whatsapp)) if an]
    if args.telefon is None and not wa_optionen:
        ap.error('Bitte --telefon und/oder eine WhatsApp-Option angeben '
                 '(--whatsapp, --whatsapp-wie-telefon oder --ohne-whatsapp).')
    if len(wa_optionen) > 1:
        ap.error(f'Bitte nur eine WhatsApp-Option angeben, nicht {" und ".join(wa_optionen)}.')
    if args.whatsapp_wie_telefon and args.telefon is None:
        ap.error('--whatsapp-wie-telefon braucht --telefon.')

    nummern = {}
    try:
        if args.telefon is not None:
            nummern['telefon'] = nummer_lesen(args.telefon, 'Telefonnummer')
        if args.whatsapp is not None:
            nummern['whatsapp'] = nummer_lesen(args.whatsapp, 'WhatsApp-Nummer')
        elif args.whatsapp_wie_telefon:
            nummern['whatsapp'] = nummern['telefon']
    except NummerFehler as e:
        print(f'Fehler: {e}', file=sys.stderr)
        return 2

    ordner = Path(args.ordner)
    try:                        # auch is_dir bricht bei zu langen Namen oder fehlenden Rechten ab
        if not ordner.is_dir():
            print(f'Fehler: Den Ordner {ordner} gibt es nicht.', file=sys.stderr)
            return 2
        dateien = sorted(p for p in ordner.glob('*.html') if p.is_file())
    except OSError as e:
        print(f'Fehler: Der Ordner {ordner} lässt sich nicht lesen ({e}).', file=sys.stderr)
        return 2
    if not dateien:
        print(f'Fehler: Im Ordner {ordner} liegen keine HTML-Dateien.', file=sys.stderr)
        return 2

    auftrag = Auftrag(nummern, args.ohne_whatsapp)
    if 'telefon' in nummern:
        n = nummern['telefon']
        print(f'Telefon:   {n.anzeige}   (Link {n.tel}, JSON-LD "{n.jsonld}")')
    if 'whatsapp' in nummern:
        n = nummern['whatsapp']
        print(f'WhatsApp:  {n.anzeige}   (Link {n.wa})')
    elif args.ohne_whatsapp:
        print('WhatsApp:  wird entfernt (--ohne-whatsapp)')
    else:
        print('WhatsApp:  bleibt, wie es ist')
    print()

    warnungen = []
    fehler = []
    ergebnisse = []
    for pfad in dateien:
        try:
            roh = pfad.read_bytes()
        except OSError as e:
            fehler.append(f'{pfad.name} lässt sich nicht lesen ({e}).')
            continue
        try:
            alt = roh.decode('utf-8')
        except UnicodeDecodeError as e:
            fehler.append(f'{pfad.name}: keine gültige UTF-8-Datei ({e}).')
            continue
        try:
            neu, bericht = seite_bearbeiten(pfad.name, alt, auftrag, warnungen)
        except HtmlFehler as e:
            fehler.append(f'{pfad.name}: {e}')
            continue
        ergebnisse.append((pfad, roh, alt, neu, bericht))

    if fehler:
        for f in fehler:
            print(f'Fehler: {f}', file=sys.stderr)
        print('Es wurde nichts geschrieben. Bitte die genannten Stellen prüfen.', file=sys.stderr)
        return 1

    # Hinweise über alle Seiten
    for art in nummern:
        if not any(b[art]['sichtbar'] or b[art]['links'] or b[art]['nummern'] for *_, b in ergebnisse):
            zusatz = ' Wurden sie mit --ohne-whatsapp entfernt?' if art == 'whatsapp' else ''
            warnungen.append(f'Keine Stellen für {NAMEN[art]} gefunden (data-platzhalter, data-kontakt oder '
                             f'data-kontakt-nummer="{art}").{zusatz}')
    if 'telefon' in nummern and not any(b['jsonld'] for *_, b in ergebnisse):
        warnungen.append(f'Kein JSON-LD-Objekt {GESCHAEFT} gefunden; "telephone" wurde nicht eingetragen.')
    if 'whatsapp' in nummern and nummern['whatsapp'].ziffern[:2] not in HANDY:
        warnungen.append('Die WhatsApp-Nummer ist keine Handynummer (075 bis 079). Das geht nur, wenn sie '
                         'bei WhatsApp Business eingerichtet ist.')
    uebrige = {}
    wa_reste = []                   # Seiten, auf denen nach --ohne-whatsapp noch WhatsApp steht
    for pfad, _, alt, neu, _ in ergebnisse:
        for art, anzahl in bestand(neu).items():
            if art not in ARTEN:
                warnungen.append(f'{pfad.name}: unbekannter Platzhalter data-platzhalter="{art}" '
                                 f'(erlaubt: {", ".join(ARTEN)}).')
            elif art not in ('telefon', 'whatsapp'):
                uebrige[art] = uebrige.get(art, 0) + anzahl
        if not args.ohne_whatsapp:
            continue
        stellen = whatsapp_bezuege(neu)
        if stellen:
            wa_reste.append(pfad.name)
            wann = ' (Zeilen nach dem Schreiben)' if neu != alt and not args.schreiben else ''
            warnungen.append(f'{pfad.name}: WhatsApp-Stellen ausserhalb eines Platzhalters{wann}. '
                             '--ohne-whatsapp entfernt nur Platzhalter und freigeschaltete Inhalte '
                             f'({KENNUNG}="whatsapp"); diese Stellen bitte von Hand entfernen, samt '
                             'umgebenden Elementen, die dadurch leer werden (etwa <li> oder <div>):'
                             + ''.join(f'\n    Zeile {z}: {was}' for z, was in stellen))
    if args.ohne_whatsapp and not any(b['entfernt'] or b['entfernt_frei'] for *_, b in ergebnisse):
        if wa_reste:
            print('Hinweis: Keine WhatsApp-Platzhalter gefunden und keine freigeschalteten WhatsApp-Inhalte '
                  f'({KENNUNG}="whatsapp"). WhatsApp steht aber noch auf den Seiten (siehe Warnungen); '
                  'sie wurden wohl von Hand oder mit einer älteren Version dieses Werkzeugs bearbeitet.')
        else:
            print('Hinweis: Keine WhatsApp-Platzhalter gefunden (schon entfernt?).')
    wa_rest = (f'WhatsApp steht noch auf {_mehrzahl(len(wa_reste), "Seite", "Seiten")} '
               '(siehe Warnungen). Diese Stellen bitte von Hand entfernen.')

    geaendert = [(p, roh, alt, neu, b) for p, roh, alt, neu, b in ergebnisse if neu != alt]
    if not args.schreiben:
        for p, _, alt, neu, _ in geaendert:
            diff_ausgeben(p.name, alt, neu)
            print()

    breite = max(len(p.name) for p, *_ in ergebnisse)
    print('Zusammenfassung' + ('' if args.schreiben else ' (Probelauf, nichts geschrieben)') + ':')
    for p, _, alt, neu, b in ergebnisse:
        neu_teile, aktuell = bericht_text(b, auftrag)
        if neu_teile:
            text = '; '.join(neu_teile) + (f' (schon aktuell: {"; ".join(aktuell)})' if aktuell else '')
        elif aktuell:
            text = 'bereits aktuell: ' + '; '.join(aktuell)
        else:
            text = 'keine Kontakt-Stellen'
        print(f'  {p.name:<{breite}}  {text}')
    if uebrige:
        print('Weitere offene Platzhalter (nicht Teil dieses Werkzeugs): '
              + ', '.join(f'{art} {n}' for art, n in sorted(uebrige.items())))
    frei = [(p.name, z, was) for p, *_, b in ergebnisse for z, was in b['entfernt_frei']]
    if frei:
        print(f'Freigeschaltete WhatsApp-Inhalte ({KENNUNG}="whatsapp"), die wegfallen '
              '(Zeile vor dem Entfernen):')
        for name, z, was in frei:
            print(f'  {name}, Zeile {z}: {was}')
    for w in warnungen:
        print(f'Warnung: {w}', file=sys.stderr)

    if not geaendert:
        if wa_reste:
            print('Automatisch ist nichts zu ändern. ' + wa_rest)
        else:
            print('Nichts zu ändern: Die Seiten entsprechen bereits diesen Angaben.')
        return 0
    if not args.schreiben:
        print(f'{_mehrzahl(len(geaendert), "Datei würde", "Dateien würden")} geändert. Zum Schreiben '
              'denselben Befehl mit --schreiben ausführen.')
        if wa_reste:
            print('Auch danach gilt: ' + wa_rest)
        return 0

    for name in git_offen(ordner, [p.name for p, *_ in geaendert]):
        print(f'Achtung: {name} hat noch nicht committete Änderungen (git status). Sie bleiben erhalten '
              'und werden mitgeschrieben; prüfen Sie danach mit git diff, was alles geändert ist.',
              file=sys.stderr)
    rueckgabe = 0
    geschrieben = []
    for p, roh, _, neu, _ in geaendert:
        try:
            if p.read_bytes() != roh:
                print(f'Fehler: {p.name} wurde während des Laufs geändert und deshalb nicht geschrieben. '
                      'Bitte noch einmal ausführen.', file=sys.stderr)
                rueckgabe = 1
                continue
            schreiben(p, neu.encode('utf-8'))
        except OSError as e:
            print(f'Fehler: {p.name} liess sich nicht schreiben ({e}); die Datei ist unverändert.',
                  file=sys.stderr)
            rueckgabe = 1
            continue
        geschrieben.append(p.name)
        print(f'geschrieben: {p.name}')
    print(f'{_mehrzahl(len(geschrieben), "Datei", "Dateien")} geschrieben.')
    if rueckgabe:
        print('Nicht alle Seiten wurden geschrieben. Nach dem Beheben der Ursache denselben Befehl noch '
              'einmal ausführen; schon geschriebene Seiten bleiben dann, wie sie sind.', file=sys.stderr)
    if 'datenschutz.html' in geschrieben:
        print('Hinweis: Die Datenschutzerklärung hat sich geändert; bitte das Datum bei «Stand» nachführen.')
    if wa_reste:
        print('Noch offen: ' + wa_rest)
    return rueckgabe


def schreiben(pfad, daten):
    """Schreibt über eine Zwischendatei im selben Ordner: Bricht das Schreiben ab (etwa bei vollem
    Datenträger), bleibt die alte Seite ganz erhalten statt halb überschrieben."""
    if pfad.is_symlink():
        pfad.write_bytes(daten)
        return
    fd, zwischen = tempfile.mkstemp(dir=str(pfad.parent), prefix=f'.{pfad.name}.', suffix='.tmp')
    try:
        with os.fdopen(fd, 'wb') as f:
            f.write(daten)
        os.chmod(zwischen, pfad.stat().st_mode & 0o7777)
        os.replace(zwischen, str(pfad))
    except BaseException:
        try:
            os.unlink(zwischen)
        except OSError:
            pass
        raise


if __name__ == '__main__':
    sys.exit(main())
