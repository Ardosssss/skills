# KMU Web Studio – überarbeitetes Design

Statische, überarbeitete Fassung von [kmuwebstudio.ch](https://kmuwebstudio.ch/) als Website mit mehreren Seiten und Anfrageformular. Logo, Schriften und **alle Farben** stammen unverändert von der bestehenden Seite, ebenso die Strandaufnahme im Hero (seit 17.12.2026 technisch aufbereitet, siehe «Hero-Video»); die Texte ebenfalls, bis auf die unter «Neue Texte» genannten.

## Seiten

| Datei | Inhalt |
| --- | --- |
| `index.html` | Startseite: Hero, Warum, Angebot in Kürze, Für wen und wo, Referenzen auf MacBook und iPhone, Manifest, häufige Fragen (8), Abschluss mit rundem Anfrage-Button |
| `angebot.html` | «Website erstellen lassen für Schweizer KMU»: Website-Paket mit Fixpreis, «Im Paket» mit vier bewegten Erklärbildern, «Was inklusive ist und was nicht» mit Zeitrahmen, Hosting und Kosten nach dem Start, «Ablauf in Kürze», drei echte Referenzen mit Aufgabe und Beitrag, Konfigurator, Abschluss «Jetzt Offerte anfragen» |
| `webdesign-zentralschweiz.html` | Regionalseite «Webdesign Luzern & Zentralschweiz»: Standort Beromünster, Region (Michelsamt, Sursee, Luzern, ganze Zentralschweiz), Website-Beratung für KMU aus der ganzen Deutschschweiz, drei Referenzen, häufige Fragen (5), Abschluss «Jetzt Offerte anfragen» |
| `ablauf.html` | Vier Schritte, «Gut vorbereitet» und «Nach dem Start», häufige Fragen (7) |
| `referenzen.html` | Sieben Referenzen in zwei Spalten: links vier Websites, rechts drei Lern-Apps, alle gleich gross, je mit Branche, Aufgabe, Beitrag von KWS und Ergebnis; bei den drei Kunden-Websites «Website wie «…» anfragen»; Fallstudie Swiss Carpoint |
| `ueber-uns.html` | Ardit Selimi mit Porträt, Hintergrund und Erfahrung, warum KMU Web Studio |
| `kontakt.html` | Anfrageformular, E-Mail-Adresse, Anschrift |
| `impressum.html`, `datenschutz.html` | Rechtliche Seiten |
| `assets/site.css` | Gesamtes Styling, Farbwerte als Variablen in `:root` |
| `assets/site.js` | Menü, Video, Referenzen, Konfigurator, FAQ, Anfrageformular, Bewegungen |
| `assets/brand/`, `assets/fonts/`, `assets/media/`, `assets/refs/` | Logo, Schriften, Hero-Video, Teilen-Bild, Bildschirmfotos der Referenzen |

**Adressen ohne `.html`:** Im Browser heissen die Seiten `kmuwebstudio.ch/angebot`, `/ablauf`, `/referenzen`, `/ueber-uns`, `/kontakt`, `/webdesign-zentralschweiz`, `/impressum` und `/datenschutz`. Die Dateien behalten ihre Endung; die `.htaccess` liefert `/ueber-uns` aus der Datei `ueber-uns.html` aus und leitet alte Adressen mit `.html` (oder mit `/` am Ende) in einem Schritt auf die saubere Adresse um. Alle Links, Canonicals, strukturierten Daten, die Sitemap und `llms.txt` nennen die sauberen Adressen. Ausnahme: `/impressum.html` und `/datenschutz.html` leiten nicht um, sondern zeigen die Seite direkt. Eine frühere `.htaccess` leitete `/impressum` auf `/impressum.html` um, und Browser speichern solche Weiterleitungen dauerhaft; eine Umleitung zurück ergäbe dort eine Endlosschleife. Das Canonical und ein kleines Skript auf diesen beiden Seiten zeigen trotzdem die saubere Adresse. Ohne Apache (zum Beispiel direkt geöffnet oder auf einem anderen Static-Host) funktionieren diese Links nicht; dann braucht der Host eine gleichwertige Regel. Eine neue Seite in der `.htaccess` in Regel 2 und Regel 4 ergänzen.

Keine Build-Tools nötig: Ordner auf einen Apache-Server legen, zum Beispiel Infomaniak (siehe «Hochladen per FTP»). Lokal ansehen, mit Adressen ohne `.html` wie auf dem Server:

```bash
python3 - <<'PY'
import http.server, os
class Seiten(http.server.SimpleHTTPRequestHandler):
    def send_head(self):
        pfad = self.path.split('?')[0].split('#')[0]
        if pfad != '/' and os.path.isfile('.' + pfad + '.html'):
            self.path = pfad + '.html'
        return super().send_head()
http.server.ThreadingHTTPServer(('', 8000), Seiten).serve_forever()
PY
```

Danach `http://localhost:8000/` öffnen.

Kopfzeile, Fusszeile und Symbole stehen in jeder HTML-Datei. Wer dort etwas ändert, ändert es in allen neun Dateien.

`assets/site.css` und `assets/site.js` sind mit einer Versionsnummer eingebunden (`site.css?v=…`). Nach einer Änderung an einer der beiden Dateien die Nummer in allen neun Seiten durch einen neuen Wert ersetzen; sonst zeigen Browser, die die Seite schon kennen, noch die alte Fassung.

## Referenzen: MacBook und iPhone

Jede Referenz steht als MacBook mit einem iPhone daneben da, gebaut nur mit CSS: das MacBook mit schmalem schwarzem Rand, Notch, Menüleiste, Safari-Leiste mit den drei Punkten und der Adresse und einem Unterteil aus Aluminium; das iPhone mit Titanrahmen, Dynamic Island und Seitentasten. In beiden Geräten steckt ein langes Bildschirmfoto der echten Website.

Startseite und Seite Referenzen verhalten sich gleich. Wie man durch eine Website scrollt, hängt vom Gerät ab; das Skript setzt dafür eine Klasse an die Section mit `data-showcase`.

| Gerät | Verhalten |
| --- | --- |
| Computer mit Maus oder Trackpad (`.is-mouse`) | Fährt man mit der Maus auf eine Referenz, wird sie gross: Sie zoomt um die Stelle unter der Maus, liegt auf einer dunklen Karte, und die anderen treten zurück. «Scrollen» erscheint. Scrollt man jetzt, läuft genau diese Website durch MacBook und iPhone, im selben Tempo wie die Seite; die Seite selbst bleibt stehen. Am Ende der Referenz scrollt die Seite normal weiter. Ohne Klick. |
| Handy und Tablet (`.is-touch`) | Jede Website läuft beim Vorbeiscrollen von oben nach unten durch: oben, wenn die Referenz unten ganz hereingekommen ist, am Ende, wenn sie oben ankommt. |
| «Bewegung reduzieren» auf Handy und Tablet, ohne JavaScript | Die Referenzen stehen ruhig; jede zeigt den Anfang ihrer Website. |

| Referenz | Adresse | Bezeichnung |
| --- | --- | --- |
| Swiss Carpoint | swisscarpoint.ch | Fahrzeugservice · Premium, dunkel, präzise |
| Logistikexperte | logistikexperte.ch | Bildung & Beratung · Klar, kompetent, praxisnah |
| Sadri Selimi | selimi.ch | Personal Branding · Editorial, persönlich, klar |
| Ardit Selimi | ardit.ch | Portfolio · Persönlich, lebendig, voller Bewegung |
| HKBa Coach | hkba.live | KI-Lerncoach · Hell, motivierend, interaktiv |
| HKBd Coach | hkbd.live | Lern-App · Ruhig, schlicht, fokussiert |
| QV-Assistent | qv-assistent.ch | QV-Vorbereitung · Warm, farbig, motivierend |

Auf der Startseite stehen die Kategorie und der Name; die Seite `referenzen.html` zeigt zusätzlich die Bezeichnung mit dem Stil und darunter Aufgabe, Beitrag von KWS und Ergebnis (`dl.ref-facts`). Sprungmarken: `#ref-swiss-carpoint`, `#ref-logistikexperte`, `#ref-sadri-selimi`, `#ardit-selimi`, `#ref-hkba-coach`, `#ref-hkbd-coach`, `#ref-qv-assistent` und `#fallstudie-swiss-carpoint`.

### Mit Maus

- **Gross zeigen:** Kleine Referenzen werden stärker vergrössert als grosse (höchstens 1,8-fach). Die grosse Referenz bleibt immer innerhalb der Fläche und zwischen Kopfzeile und unterem Bildschirmrand; die Stelle unter der Maus bleibt dabei bedeckt.
- **Kein Hängenbleiben:** Eine Referenz wird nur gewählt, wenn sich die Maus wirklich bewegt. Schiebt das Scrollen der Seite eine Referenz unter den stehenden Mauszeiger, scrollt die Seite einfach weiter. Fährt die Seite die gewählte Referenz unter dem Zeiger weg, ist sie nicht mehr gewählt und gleitet zurück an den Anfang.
- **Tastatur:** Mit der Tabulatortaste lässt sich jede Referenz wählen; mit den Pfeiltasten, Bild auf/ab, Pos1 und Ende scrollt man durch sie.
- Bei «Bewegung reduzieren» gibt es keinen Zoom, keine Schräglage und kein Nachgleiten; das Scrollen durch die Referenz bleibt, weil es direkt an der Hand des Besuchers hängt.

### Anordnung

- **Startseite ab 1041 px Breite:** zwölf Spalten, versetzt und leicht schräg. Swiss Carpoint und Logistikexperte stehen gross nebeneinander am Anfang (je sechs Spalten), die übrigen fünf sind gleich gross (je vier Spalten). Die Plätze stehen in `assets/site.css` bei `.showcase__board > .device:nth-child(1)` bis `(7)`: Spalten (`grid-column`), Versatz nach unten (`margin-top`) und Schräglage (`--tilt`).
- **Startseite 721 bis 1040 px:** Swiss Carpoint und Logistikexperte je in einer eigenen Zeile über zehn Spalten, die übrigen in zwei versetzten Spalten, die letzte mittig.
- **Startseite am Handy:** eine Spalte. Swiss Carpoint und Logistikexperte über die ganze Breite, die übrigen etwas schmaler, abwechselnd links und rechts versetzt.
- **Seite Referenzen ab 721 px:** zwei Spalten. Links «Websites» (Swiss Carpoint, Logistikexperte, Sadri Selimi, Ardit Selimi), rechts «Lern-Apps» (HKBa Coach, HKBd Coach, QV-Assistent). Alle sind gleich gross; die drei rechts verteilen sich gleichmässig auf die Höhe der vier links. Schmaler: eine Spalte.

### Bilder und weitere Referenzen

- Die Bilder sind lange Bildschirmfotos: `assets/refs/<name>-desktop-lang.webp` (1200 px breit, aufgenommen mit 1440 px Fensterbreite) und `<name>-mobile-lang.webp` (480 px breit, aufgenommen mit 390 px). Ersetzt man ein Bild, in beiden Seiten im `<img>` Breite und Höhe anpassen.
- Eine weitere Referenz braucht ein Gerät (`.device`, am einfachsten ein bestehendes kopieren) in `index.html` in `.showcase__board` und in `referenzen.html` in der passenden Spalte, den angepassten Satz «Sieben echte KWS-Referenzen …» und auf der Startseite einen Platz für grosse Bildschirme (`.showcase__board > .device:nth-child(8)` in `assets/site.css`).

### Wie die Aufnahmen entstanden sind

- **ardit.ch** koppelt die Projekte an die Scroll-Position. Für eine ruhige Ganzseitenaufnahme wurde die Seite mit reduzierter Bewegung geladen, einmal ganz durchgescrollt (damit alles eingeblendet ist) und danach die Kopplung abgeschaltet. Der Satz unter «Was ich mache» ist im gelesenen, dunklen Zustand aufgenommen. Desktop und Handy zeigen die ganze Seite bis zum Kontakt.
- **HKBd Coach:** Die Startseite allein ist nur eine Bildschirmhöhe hoch. Darunter folgt deshalb die Seite «Leistungsziele», wie auf ardit.ch.
- **HKBa Coach, QV-Assistent** und die drei älteren Referenzen: Startseite von oben, am Desktop bis 5400 px, am Handy bis 3800 px Höhe gekürzt.

## Hero-Video

- Zwei Fassungen derselben Schleife, je 24 Bilder pro Sekunde, 4,04 s, H.264 (High, BT.709), ohne Tonspur:
  - `assets/media/kws-beach-waves-20261217.mp4`: 1920 × 1080, Level 4.0, 2,5 MB. Für Handys, Bildschirme bis Full HD und langsame Verbindungen.
  - `assets/media/kws-beach-waves-20261218-1440p.mp4`: 2560 × 1440, Level 5.0, 4,1 MB. Für grosse und hochauflösende Bildschirme (Retina-MacBook, iPad quer, Monitore ab 2560 px).
- Welche Fassung lädt, entscheidet ein kleines Skript direkt nach dem `<video>` in `index.html`: 1440p, wenn das Fenster mindestens 900 px breit ist und das Video mehr als 2100 Bildschirmpixel Breite füllt. Sonst, und immer bei «Datensparen» oder 2G/3G, bleibt es bei 1080p. Auf dem Handy ist 1440p kaum schärfer (der dunkle Verlauf deckt viel ab), braucht aber 1,7 MB mehr.
- **Kein Startbild** (seit 18.12.2026; auf ausdrücklichen Wunsch nie wieder ein Bild im Startbereich verwenden): kein `poster`, kein Vorabladen eines Bildes und seit 20.12.2026 auch kein Hintergrundbild mehr in `site.css`. `.hero__media` hat zusätzlich `style="background-image:none"`, damit auch eine ältere `site.css`, die noch auf dem Server liegt, kein Bild zeigt. Bis das Video läuft, ist der Hero dunkelblau; dann blendet das Video in 0,8 s ein (bei «Bewegung reduzieren» ohne Übergang). Blockiert der Browser das automatische Abspielen (z. B. iPhone im Stromsparmodus) oder ist «Bewegung reduzieren» eingestellt, bleibt der Hero dunkelblau, und der Knopf unten rechts startet das Video.
- Aufbereitet am 17.12.2026 aus dem bisherigen `kws-beach-waves.mp4` (1280 × 720, 5,3 s). Die Aufnahme schwenkte langsam nach links, deshalb sprang das Bild bei jedem Neustart zurück. Jetzt steht die Kamera still: Jedes Bild ist per Merkmalsabgleich auf das mittlere ausgerichtet, der gemeinsame Ausschnitt umfasst 89 % der Breite. Wellen und Palmen bewegen sich wie gehabt, die letzten 1,25 s blenden weich in den Anfang über.
- Geschärft mit Real-ESRGAN (`realesr-general-x4v3`, BSD-3-Lizenz, Entrauschen 0,5): vierfach hochgerechnet, auf 1920 × 1080 bzw. 2560 × 1440 verkleinert, danach eine leichte zeitliche Glättung gegen Flimmern (`hqdn3d=0:0:7:7`). Farben und Tempo sind unverändert.
- Das linke Drittel liegt immer unter dem dunklen Verlauf (am Desktop 86–96 % Deckung, am Handy ausserhalb des Bildes). Dort ist das Bild leicht weichgezeichnet und gröber kodiert. Das spart rund 1,5 MB, ohne dass es sichtbar ist.
- **Entfernt am 20.12.2026 und nicht wieder verwenden:** das Strandfoto `kws-beach-hero.webp` (früher Hintergrund des Startbereichs), das alte Teilen-Bild `og-kmu-web-studio.jpg` mit demselben Foto, das Standbild `kws-beach-hero-frame.webp` und das alte Video `kws-beach-waves.mp4`. Sie liegen nicht mehr in diesem Ordner; auf dem Server nach dem Hochladen löschen. Das Startbild `kws-beach-hero-frame-20261217.webp` vom 17.12.2026 war nie online und ist ebenfalls entfernt.
- Eine höher aufgelöste Originalaufnahme (z. B. 4K) liesse sich auf dieselbe Weise aufbereiten und brächte mehr echte Details als jede Hochrechnung.

## Bewegung

Angeregt von [uiverse.io](https://uiverse.io/elements) (Buttons, Tooltips, Karten, Eingaben), vom letzten Button auf [ardit.ch](https://ardit.ch/) (KWS-Button), [prompt-motion.com](https://prompt-motion.com/) (bewegte Typografie) und den Produktseiten von Apple (Geräte, Zoom, Überschriften, die Wort für Wort aufsteigen). Eigener Code, ohne Bibliotheken; animiert werden nur `transform`, `opacity` und Strichlängen. [refs.gallery](https://refs.gallery/category/motion) liess sich nicht laden: Die Seite blockiert automatische Browser mit einer Prüfung.

| Stelle | Bewegung |
| --- | --- |
| Wechsel zwischen den Seiten | Weiche Überblendung (View Transitions; Browser ohne Unterstützung wechseln wie gewohnt) |
| Grosse Überschriften | Die Wörter steigen nacheinander auf, wenn die Überschrift ins Bild kommt |
| Kopfzeile | Ein dünner Balken zeigt, wie weit man gescrollt hat |
| Hero der Startseite | Das Video sinkt beim Scrollen langsamer, der Text hebt sich und blendet aus, die Preiskarte schwebt mit |
| Buttons (Maus) | Ziehen leicht zur Maus; bei den blauen zieht ein Lichtschein durch, und der Pfeil fliegt hinaus und neu herein |
| Karten (Maus) | Neigen sich zur Maus, mit einem Glanz an der Stelle des Zeigers |
| Preiskarte | Ein Lichtrand läuft um die Karte, solange die Maus darauf ist oder der Fokus darin liegt; ein weicher Lichtpunkt folgt der Maus |
| Referenzen | Fliegen gestaffelt ein, die gewählte wird gross, ein Lichtschein folgt der Maus über die Fläche |
| Angebot, «Im Paket» | Vier kleine Filme: eine Farbe wird gewählt, vier Seiten fächern auf, eine Seite passt sich von Desktop über Tablet zum Smartphone an, eine Anfrage wird gesendet. Sie laufen nur, solange sie zu sehen sind; der Knopf «Animationen anhalten» hält sie an |
| Abschluss der Startseite | Runder Button «Anfrage senden», der zur Maus zieht; der Text-Ring dreht sich, solange die Maus darauf ist |
| Häkchen in Listen, Konfigurator | Zeichnen sich nacheinander, wenn die Liste erscheint oder etwas gewählt wird |
| Schritte im Ablauf | Jede Nummer sendet einen Ring aus, sobald die Linie sie erreicht |
| «Kopieren», Formular | Symbol blendet zum Häkchen über; drehender Ring beim Senden, Fehlerhinweise gleiten ein, Häkchen beim Erfolg |
| «Projekt starten» (Kopfzeile, Startseite, Referenzen) | Nach dem letzten Button auf ardit.ch: Der Text gleitet hinaus, das KWS-Zeichen fährt herein, dazu «Los geht’s!» (in der Kopfzeile nur das Zeichen) |
| «Frage stellen» (Ablauf) | Aus dem Pfeil wird eine Chat-Blase mit drei tippenden Punkten |
| Anfrage-Buttons («Offerte anfragen» auf der Preiskarte, «Idee an KWS senden», Formular) | Ein Papierflieger hebt ab und kommt wieder |
| Tooltips | «Angebot ansehen»: «CHF 500.– Fixpreis»; «So arbeiten wir»: «In 4 Schritten online»; Referenz-Links: «Öffnet in neuem Tab»; «Kopieren»: «In die Zwischenablage» |
| Navigation in der Kopfzeile | Eine Kapsel gleitet zum Link unter der Maus und zurück zur aktuellen Seite |
| «Das ist dabei» (Startseite) | Ein Lichtrand läuft um den Glas-Button |
| Häufige Fragen, Konfigurator, Fusszeile | Das Plus dreht sich; das Branchen-Symbol hüpft; unter Fusszeilen-Links wächst ein Strich |

Bei «Bewegung reduzieren» entfallen diese Bewegungen: Überschriften, Bilder und Karten stehen sofort da, der Ring steht still. Effekte mit der Maus gibt es nur auf Geräten mit Maus. Ohne JavaScript ist alles sichtbar.

## Anfrageformular

Jeder Button «Projekt starten», «Anfrage senden», «Offerte anfragen» oder «Jetzt Offerte anfragen» öffnet das Anfragefenster (am Handy als Blatt von unten). Auf der Kontaktseite steht dasselbe Formular direkt auf der Seite. Der Konfigurator übergibt die Auswahl als Text in die Nachricht.

Die Links «Website wie «…» anfragen» auf der Seite Referenzen geben mit `data-anfrage-text` einen kurzen Satz vor, zum Beispiel «Ich interessiere mich für eine ähnliche Website wie die Referenz «Swiss Carpoint».». Ein Vorschlag ersetzt nur ein leeres Nachrichtenfeld oder einen noch unveränderten früheren Vorschlag; was jemand selbst geschrieben hat, bleibt stehen. So steht in jeder Anfrage-E-Mail, welche Referenz den Anstoss gab, ohne Tracking.

### Versand per E-Mail einrichten

Eine statische Website kann selbst keine E-Mails verschicken. Das Formular sendet die Angaben deshalb an einen Formular-Dienst, der sie als E-Mail zustellt. Eingerichtet wird das an **einer** Stelle, ganz oben in `assets/site.js`:

```js
var ANFRAGE = {
  endpoint: "",   // z. B. "https://api.web3forms.com/submit"
  accessKey: "",  // Schlüssel des Dienstes
  email: "hallo@kmuwebstudio.ch",
  subject: "Neue Anfrage über kmuwebstudio.ch"
};
```

Mit [Web3Forms](https://web3forms.com/) geht es so:

1. Auf web3forms.com mit `hallo@kmuwebstudio.ch` einen «Access Key» anfordern. Er kommt per E-Mail.
2. `endpoint` auf `https://api.web3forms.com/submit` setzen und den Schlüssel bei `accessKey` eintragen.
3. Eine Testanfrage über die Website senden und prüfen, ob sie im Postfach ankommt.

Das Formular sendet die Felder `name`, `email`, `phone`, `message`, `subject`, `from_name`, `seite` und – falls gesetzt – `access_key` als normales Formular (`multipart/form-data`) und erwartet eine JSON-Antwort. Jeder Dienst, der das annimmt, funktioniert ebenfalls, zum Beispiel Formspree.

**Solange `endpoint` leer ist**, verschickt das Formular nichts selbst: Der Button heisst dann «Anfrage per E-Mail senden» und öffnet das Mailprogramm mit der fertigen Nachricht.

### Verhalten

- Pflichtfelder: Name, E-Mail, Nachricht. Fehler stehen direkt unter dem Feld.
- «Danke für Deine Anfrage» erscheint erst, wenn der Dienst den Versand bestätigt hat. Schlägt er fehl, bleiben die Eingaben erhalten und die E-Mail-Adresse wird als Ausweg genannt.
- Ein unsichtbares Feld fängt einfache Spam-Programme ab.

## Neue Texte

Diese Sätze gab es auf der bisherigen Seite nicht:

- Anfragefenster und Kontaktseite: «Unverbindlich anfragen», «Deine Anfrage», «Erzähl uns kurz von Deinem Projekt. Wir melden uns persönlich bei Dir.», die Feldnamen, Fehlermeldungen und «Danke für Deine Anfrage. Deine Nachricht ist bei uns angekommen. Wir melden uns persönlich bei Dir.»
- Kontaktseite: «Kontakt» und «Deine neue Website beginnt hier.» (statt «Bereit für Deinen neuen Auftritt? Lass uns Deine Website starten.»)
- Abschluss der Startseite: «Dein Projekt», «Und jetzt: Deine Website.», «Erzähl uns in ein paar Sätzen, was Dein KMU braucht. Wir melden uns persönlich bei Dir.», «Lieber direkt?» und der Ring «Projekt starten · CHF 500.– Fixpreis · Persönlich».
- Angebot, «Im Paket»: «Das steckt im Fixpreis.», «Jede KWS-Website bringt diese vier Dinge mit.», die Titel «Eigenes Design», «Bis 4 Seiten», «Jedes Gerät», «Klarer Kontakt» und die Sätze darunter (der Satz bei «Jedes Gerät» stammt von der bisherigen Seite).
- Referenzen-Seite: «Sieben echte KWS-Referenzen, vier Websites und drei Lern-Apps, jede auf MacBook und iPhone.», die Spaltentitel «Websites» und «Lern-Apps», «Deine Website als nächste Referenz?»
- Referenzen allgemein: die Bezeichnungen der vier neuen Referenzen (z. B. «KI-Lerncoach · Hell, motivierend, interaktiv»), «Sieben echte KWS-Referenzen, jede zum Durchscrollen.», die Hinweise «Fahre mit der Maus auf eine Website und scrolle durch sie.» (Computer) und «Beim Scrollen läuft jede Website von oben nach unten durch.» (Handy) sowie «Scrollen» auf der gewählten Referenz.
- Ablauf-Seite: «Noch etwas offen? Schreib uns – wir antworten persönlich.»
- Datenschutz: Kurzfassung «Das Wichtigste in Kürze», Inhaltsverzeichnis, die Abschnitte 2 (Welches Recht gilt), 7 (Links), 11 (Beschwerde) und 12 (Keine automatisierten Entscheidungen), die Rechtsgrundlagen nach DSGVO, das Widerspruchsrecht sowie Ergänzungen in den Abschnitten 5, 6, 8, 9 und 10.
- Hinweis unter dem Formular: «Wir verwenden Deine Angaben, um Deine Anfrage zu beantworten. Mehr dazu in der Datenschutzerklärung.»
- Angebot: «Animationen anhalten» / «Animationen abspielen». Externe Links: «(öffnet in neuem Tab)» für Screenreader.
- Buttons und Tooltips: «Los geht’s!», «CHF 500.– Fixpreis», «In 4 Schritten online», «Öffnet in neuem Tab», «In die Zwischenablage».
- Links zwischen den Seiten: «Angebot ansehen», «Anfrage senden».
- SEO- und Anfrage-Update vom 20.12.2026: alle Texte der Seite «Webdesign Zentralschweiz»; auf dem Angebot die Überzeile «Website erstellen lassen für Schweizer KMU», «Ablauf in Kürze» mit den vier Schritten, «Echte Referenzen» mit den Karten und «Bereit für Deine neue Website?»; auf den Referenzen die Angaben «Aufgabe», «Beitrag von KWS» und «Ergebnis» (Aufgabe und Ergebnis aus den bisherigen Texten) und «Website wie «…» anfragen»; auf der Startseite die Links «Webdesign für KMU in der Zentralschweiz» und «Alle Referenzen mit Aufgabe und Beitrag»; in der Fusszeile «Webdesign Zentralschweiz».

## Was sich gegenüber der Live-Seite geändert hat

| Vorher | Nachher | Warum |
| --- | --- | --- |
| Eine lange Seite | Fünf Seiten plus Impressum und Datenschutz | Jede Seite hat ein Thema und eine eigene Adresse |
| Kontakt nur als E-Mail-Link | Anfragefenster auf jeder Seite, Formular auf der Kontaktseite | Anfragen ohne Mailprogramm |
| Ladebildschirm mit 1,45 s künstlicher Wartezeit | Entfernt | Wartezeit ohne Nutzen kostet Besucher |
| Navigation nur ganz oben | Feste Kopfzeile mit «Projekt starten» und grossem Handy-Menü | Der nächste Schritt ist immer erreichbar |
| Beschriftungen in 9–11 px, Fliesstext 13–14 px | Mindestens 12 px für Beschriftungen, 16–19 px für Fliesstext | Lesbarkeit, besonders auf dem Handy |
| Preis im Hero als kleiner, drehender Kreis | Klare Preiskarte, die zum Angebot führt | Der Fixpreis ist das stärkste Argument |
| Karten mit Pfeil, der wie ein Link aussieht, aber nichts tut | Karten mit Symbol | Keine falschen Klickziele |
| Schwebende Module (Design, Seiten, Mobil, Kontakt) überlagern die Preiskarte | Eigener Abschnitt «Im Paket» auf der Angebotsseite: vier Karten mit kleinen bewegten Erklärbildern | Der Preis ist ungestört lesbar, die Leistungen werden anschaulich |
| Referenzen: nachgebaute Attrappen einer einzigen Seite | Die echten Websites und Lern-Apps aller sieben Referenzen auf MacBook und iPhone, von oben bis unten zum Durchscrollen (am Computer: Maus darauf, sie wird gross, dann scrollen) | Zeigt die tatsächliche Arbeit |
| Kontaktbereich «Bereit für Deinen neuen Auftritt?» | Jede Seite endet eigen: Startseite mit rundem Anfrage-Button, Referenzen mit «Deine Website als nächste Referenz?», Angebot mit dem Konfigurator, Ablauf mit den Fragen | Derselbe Abschluss auf jeder Seite nutzt sich ab |
| Deko-Leiste, «Project Lab» | Entfernt | Weniger Ablenkung |

## Datenschutz (DSGVO und Schweizer DSG)

Geprüft am 27. November 2026 anhand der DSGVO auf [dsgvo-gesetz.de](https://dsgvo-gesetz.de/) (Art. 3, 5, 6, 7, 12, 13, 15–21, 25, 27, 28, 30, 32, 44–46, 77 und § 25 TDDDG) und des Schweizer DSG. Keine Rechtsberatung; vor der Veröffentlichung von einer Fachperson prüfen lassen.

**Technik, gemessen auf allen Seiten (Computer und Handy):**

- Die Website lädt nichts von fremden Servern: Schriften, Bilder und Video liegen im Ordner `assets/`. Keine Google Fonts, kein YouTube, keine Karten, kein Tracking, keine eingebetteten Fremdinhalte.
- Keine Cookies, nichts in `localStorage`, `sessionStorage` oder IndexedDB, kein Service Worker. Deshalb braucht es kein Cookie-Banner (§ 25 TDDDG, Art. 6 und 7 DSGVO).
- Links zu den Referenzen öffnen fremde Websites erst beim Klick.
- Das Formular fragt nur, was für eine Antwort nötig ist (Telefon freiwillig), hat nichts vorausgewählt (Art. 25 DSGVO) und fängt Spam mit einem unsichtbaren Feld statt mit reCAPTCHA ab. Solange kein Formular-Dienst eingetragen ist, öffnet es das E-Mail-Programm; es geht also nichts an Dritte.

**Datenschutzerklärung (`datenschutz.html`):** Sie enthält jetzt alle Angaben nach Art. 13 DSGVO und Art. 19 DSG, in einfacher Sprache (Art. 12 DSGVO): Kurzfassung, Inhaltsverzeichnis, verantwortliche Stelle, anwendbares Recht, Zwecke mit Rechtsgrundlagen und berechtigten Interessen, Empfänger und Hosting mit Hinweis auf den Angemessenheitsbeschluss für die Schweiz, Pflichtangaben im Formular, Speicherdauer mit Kriterien, Rechte (Auskunft, Berichtigung, Löschung, Einschränkung, Herausgabe, Widerspruch), ein vom übrigen Text abgehobenes Widerspruchsrecht (Art. 21 Abs. 4 DSGVO), das Beschwerderecht beim EDÖB und bei den EU-Aufsichtsbehörden (Art. 77 DSGVO) sowie keine automatisierten Entscheidungen. Die Adresse ist unverändert übernommen. Abschnitt 4 nennt den Hosting-Anbieter allgemein als Auftragsbearbeiter, weil die Website per FTP zu einem neuen Anbieter umzieht.

**Was KMU Web Studio selbst einhalten muss,** weil es in der Erklärung steht: Anfragen ohne Auftrag löschen, sobald sie erledigt sind; Buchungsbelege zehn Jahre aufbewahren (Art. 958f OR); Auskunftsgesuche kostenlos und in der Regel innerhalb von 30 Tagen beantworten; die Website nur über HTTPS ausliefern.

**Wenn ein Formular-Dienst eingetragen wird** (zum Beispiel Web3Forms), gehen die Angaben an diesen Dienst. Dann in `datenschutz.html`, Abschnitt 5, den Absatz «Das Formular verschickt nichts selbst …» ersetzen, etwa durch:

> Sendest Du das Formular ab, übermittelt es Deine Angaben verschlüsselt an [Name des Dienstes, Sitz], der sie uns als E-Mail zustellt. Der Dienst bearbeitet die Angaben in unserem Auftrag. [Falls der Dienst ausserhalb der Schweiz und der EU sitzt: Für die Übermittlung gelten Standardvertragsklauseln.]

Vorher prüfen, wo der Dienst seinen Sitz hat und wo er die Daten bearbeitet, und mit ihm einen Vertrag zur Auftragsverarbeitung abschliessen (Art. 28 DSGVO, Art. 9 DSG).

**Hosting:** In Abschnitt 4 (Hosting und Empfänger) Name und Sitz des Hosting-Anbieters ergänzen. Liegen dessen Server ausserhalb der Schweiz und der EU, gehört ein Hinweis auf die Garantien dazu (zum Beispiel Standardvertragsklauseln).

**Weitere Punkte zum Prüfen:**

- **Impressum:** Ist KMU Web Studio im Handelsregister eingetragen oder mehrwertsteuerpflichtig, gehören die UID beziehungsweise die MWST-Nummer ins Impressum.
- **EU-Vertreter (Art. 27 DSGVO):** Richtet sich das Angebot gezielt an Kundschaft in der EU, ist ein Vertreter in der EU nötig, ausser die Bearbeitung erfolgt nur gelegentlich und ohne nennenswertes Risiko. Bei einzelnen Anfragen aus der EU ist das in der Regel nicht der Fall.
- **Verzeichnis der Bearbeitungstätigkeiten:** Nach DSG sind Unternehmen mit weniger als 250 Mitarbeitenden befreit, wenn ihre Datenbearbeitung nur ein geringes Risiko mit sich bringt (Art. 12 Abs. 5 DSG, Einzelheiten in der Datenschutzverordnung). Nach DSGVO (Art. 30 Abs. 5) gilt die Ausnahme nur bei gelegentlicher Bearbeitung; regelmässige Kundenanfragen fallen nicht darunter. Ein kurzes Verzeichnis (Anfragen, Kundendaten, Buchhaltung) schadet nicht.

## Bedienung und Zugänglichkeit

- Geprüft mit axe-core 4.10 nach WCAG 2.2 Stufe A und AA sowie Best Practices, auf allen sieben Seiten am Computer und am Handy: keine Verstösse. Dazu ein Tastaturtest: Jeder Tabulator-Stopp hat einen sichtbaren Fokusrahmen und ist im Bild.
- «Zum Inhalt springen» setzt den Fokus auf den Hauptinhalt (`<main id="inhalt" tabindex="-1">`).
- Bewegung, die länger als fünf Sekunden läuft, lässt sich anhalten (WCAG 2.2.2): Hero-Video mit Pause-Knopf, Erklärbilder im Angebot mit «Animationen anhalten». Lichtrand der Preiskarte und Text-Ring laufen nur bei Maus oder Fokus.
- Kontraste: Auf blauem Grund ist das betonte Wort weiss mit einem Cyan-Strich darunter statt cyanfarben (Cyan auf Blau erreicht nur 2,9 : 1). Einleitungstexte auf hellgrauem Grund sind etwas dunkler, Überzeilen auf Blau weiss. Die Farbwerte selbst sind unverändert.
- Der Preis «CHF 500.–» wird von Screenreadern vorgelesen; Links, die einen neuen Tab öffnen, sagen das an.
- Der Pause-Knopf des Videos nennt im Namen, was ein Klick tut («pausieren» oder «abspielen»).
- Buttons reagieren beim Drücken (Skalierung 0.97); Hover-Effekte nur auf Geräten mit Maus.
- Tippflächen sind mindestens 44 px hoch, Eingabefelder haben 16 px Schrift (kein Zoom auf dem iPhone).
- Anfragefenster: Fokus springt ins erste Feld, Escape und Klick neben das Fenster schliessen es, danach liegt der Fokus wieder auf dem auslösenden Button.
- Das Hero-Video lädt erst nach dem Seitenaufbau, pausiert ausserhalb des Sichtfelds und startet bei «Bewegung reduzieren» oder Datensparmodus gar nicht.
- Ohne JavaScript bleiben alle Inhalte lesbar; statt des Formulars steht die E-Mail-Adresse da.
- `prefers-reduced-motion` und `prefers-reduced-transparency` werden berücksichtigt.

## Suchmaschinen und KI-Suche (SEO/GEO)

- **Weiterleitungen:** `.htaccess` leitet `http://`, `http://www.`, `https://www.`, `/index.html` und alte Adressen mit `.html` in einem einzigen Schritt (301) auf `https://kmuwebstudio.ch/…` weiter, nie über Zwischenschritte (zum Beispiel `http://www.kmuwebstudio.ch/ueber-uns.html` direkt auf `https://kmuwebstudio.ch/ueber-uns`). Sie sendet `Content-Type: text/html; charset=utf-8`.
- **Titel und Beschreibungen:** jede Seite eigener Titel mit Stichwort (unter 580 px) und eigene Beschreibung (unter 920 px). Die kleine Zeile über der grossen Überschrift gehört zur H1 (Klasse `.title`), zum Beispiel «Webdesign für KMU in der Schweiz».
- **Strukturierte Daten (JSON-LD):** auf allen Seiten `WebSite`, `Organization`/`ProfessionalService` (Adresse, Gebiet, Preisrahmen, Logo, Inhaber) und `BreadcrumbList` auf den Unterseiten; Startseite und Ablauf zusätzlich `FAQPage`, Ablauf `HowTo`, Angebot `Service` mit `Offer`, Referenzen `ItemList`, Über uns `AboutPage` mit `Person`, Webdesign Zentralschweiz `WebPage` (die häufigen Fragen dort ohne `FAQPage`). Alle Texte darin stehen wörtlich auf der Seite. Prüfen: [Schema Markup Validator](https://validator.schema.org/) und [Rich Results Test](https://search.google.com/test/rich-results).
- **`llms.txt`:** Zusammenfassung für KI-Assistenten (Angebot, Preis, Ablauf, Region, Kontakt, alle Seiten, Referenzen, häufige Fragen).
- **`robots.txt`:** erlaubt ausdrücklich GPTBot, OAI-SearchBot, ChatGPT-User, PerplexityBot, ClaudeBot, Google-Extended, Bingbot und weitere KI-Crawler; nennt die Sitemap.
- **`sitemap.xml`:** alle neun Seiten mit `lastmod`.
- **Kleinigkeiten:** Open Graph (Teilen-Bild 1200 × 630) und Twitter Card auf allen Seiten, Apple-Touch-Icon (`apple-touch-icon.png`, 180 × 180), Logo als PNG für Google (`assets/brand/kws-logo-512.png`), Alt-Text bei allen Bildern, keine leeren `<b>`/`<strong>` und höchstens sechs Hervorhebungen pro Seite. Das Handy-Menü bekommt seine Links per Skript aus der Hauptnavigation, damit jeder Linktext nur einmal im HTML steht; geschlossen ist es `inert`.
- **Lesbarer Text für Crawler:** Der Generator setzt Leerzeichen zwischen Elemente und vor jedes `<br>`. Ein Crawler liest die H1 so als «Webdesign für KMU in der Schweiz Deine Website. Professionell und fair.» statt «…SchweizDeine…», die Adresse im Impressum als «Chappelhof 2 6215 Beromünster» statt «Chappelhof 26215». Optisch ändert das nichts (Pixelvergleich aller Seiten am Computer und am Handy). «Los geht’s!» in den KWS-Knöpfen kommt aus dem Stil (`::after`), damit der Linktext nur die Beschriftung ist.
- **Linktexte:** Im Inhalt kommt kein Linktext doppelt vor. Der Startbereich und der Abschluss der Referenzen heissen «Offerte anfragen», die Kopfzeile behält «Projekt starten». Gleich bleiben nur Navigation, Fusszeile und E-Mail-Adressen. Auf Angebot und Webdesign Zentralschweiz heisst der Abschluss «Jetzt Offerte anfragen», weil weiter oben schon «Offerte anfragen» steht; die Referenzkarten heissen «Swiss Carpoint ansehen» usw.
- **Teilen-Bild:** `assets/media/og-kmu-web-studio-20261218.jpg`, 1200 × 630, 97 KB, im Stil des Startbereichs (Bild aus dem Hero-Video, Logo, Stichwort-Zeile, H1, Preis-Etikett, Adresse). Diese Vorschau zeigen WhatsApp, iMessage, LinkedIn usw., wenn jemand einen Link auf die Seite teilt. Der neue Dateiname sorgt dafür, dass nicht das alte Bild aus einem Zwischenspeicher erscheint. Das alte `og-kmu-web-studio.jpg` (Strandfoto) ist entfernt, siehe «Hero-Video».
- **Lokale Angaben (NAP):** überall «KMU Web Studio, Chappelhof 2, 6215 Beromünster» (Fusszeile, Kontakt, Impressum, strukturierte Daten), die Region als «Kanton Luzern». Eine Telefonnummer gibt es noch nicht. Kommt eine dazu, an allen vier Stellen gleich schreiben.
- **Startseite, strukturierte Daten:** zusätzlich das Angebot (`Offer`: Website-Paket bis 4 Seiten, CHF 500) mit demselben `@id` wie auf der Angebotsseite.
- **Fakten** (Angaben von Ardit Selimi, 30. November 2026): Dauer in der Regel 2–3 Wochen nach Erhalt der Inhalte; Hosting und Domain zahlt der Kunde selbst, KWS richtet sie ein; Änderungen macht KWS nach Aufwand, vorher offeriert; kein Abo, keine laufenden Kosten bei KWS. Das Porträt stammt von ardit.ch.

## SEO- und Anfrage-Update (20.12.2026)

Ziel: mehr passende Offertanfragen, zuerst aus der Zentralschweiz, daneben aus der ganzen Deutschschweiz. Ausgangslage laut Search Console (25.11.–18.12.2026, Web, Schweiz): 491 Impressionen, 5 Klicks, Ø Position 78,9; «webdesign kmu», «kmu website», «website für kmu», «webdesign für kmu» und «website beratung kmu» ohne Klick. Preise und Paketumfang sind unverändert.

- **Angebot** (`/angebot`) bleibt die einzige Leistungsseite: Titel «Website erstellen lassen für Schweizer KMU: Fixpreis CHF 500.–» (577 px), dieselbe Überzeile in der H1. Neu: «Ablauf in Kürze» (vier Schritte, Link auf den Ablauf), «Echte Referenzen» (drei Karten mit Aufgabe und Beitrag, Link zur Fallstudie) und ein Abschluss mit «Jetzt Offerte anfragen» und Link zur Regionalseite. Der Button der Preiskarte heisst «Offerte anfragen». Der einzeilige Abschnitt «Praxisbeispiel» entfällt, die Referenzen ersetzen ihn.
- **Regionalseite** (`/webdesign-zentralschweiz`): eine Seite für die Region statt Ortskopien, nur mit bestätigten Angaben (Standort Beromünster, Leistungen, Fixpreis, Dauer, belegte Referenzen). Keine erfundenen Kunden, Bewertungen oder Filialen. Symbol `i-pin` nur im Symbol-Set dieser Seite.
- **Referenzen:** Aufgabe, Beitrag von KWS und Ergebnis zu jedem Projekt, Fallstudie Swiss Carpoint als ruhige Karte, Weg zur Anfrage mit Vorschlagstext (siehe «Anfrageformular»).
- **Startseite:** bleibt die Marken- und Übersichtsseite; nur zwei Textlinks zur Regionalseite und zu den Referenzen.
- **Fusszeile:** Link «Webdesign Zentralschweiz» auf allen Seiten (ab Desktop rechtsbündig in einer zweiten Zeile, damit die Textspalte gleich breit bleibt).
- **`.htaccess`:** `webdesign-zentralschweiz` in Regel 2 (Weiterleitung von `.html` und `/` am Ende) und Regel 4 (Auslieferung ohne `.html`). Die Regel für http und www ist unverändert.
- **Stil:** am Ende von `assets/site.css` ab «Angebot, Regionalseite, Referenzen: echte Referenzen mit Aufgabe und Beitrag», ohne neue Farben. Skript: Vorschlagstext `data-anfrage-text` in `assets/site.js` und `assets/site-showcase-20261207.js`.
- **Bilder:** `assets/refs/<name>-karte-20261220.webp` (800 × 500) für die Referenzkarten, Ausschnitt oben links (1200 × 750) aus dem langen Desktop-Bildschirmfoto.
- **`/referenzen` und `/referenzen.html`** (ebenso `/ablauf` und `/ablauf.html`) sind dieselbe Datei. Gewünscht ist die Adresse ohne `.html`: Links, Canonicals, Sitemap und `llms.txt` nennen nur sie, `.html` und `/` am Ende leiten in einem Schritt (301) dorthin weiter.
- **Nach dem Hochladen in der Search Console:** `https://kmuwebstudio.ch/referenzen`, `https://kmuwebstudio.ch/webdesign-zentralschweiz` und `https://kmuwebstudio.ch/angebot` mit der URL-Prüfung prüfen und die Indexierung beantragen, danach `https://kmuwebstudio.ch/sitemap.xml` erneut einreichen.
- **Anfragen auswerten (Vorschlag, nicht umgesetzt):** ohne Tracking im Postfach. Jede Anfrage bekommt ein Label (zum Beispiel «Anfrage 2027»), dazu einmal im Monat eine Strichliste mit Region (aus der Anfrage oder dem Gespräch), Anstoss (Referenz-Vorschlagstext in der Nachricht, «Google», «Empfehlung», auf Nachfrage) und Ergebnis (Offerte, Auftrag). Suchdaten liefert die Search Console. Keine personenbezogenen Daten über die Anfrage hinaus.

## Offene Punkte

- **Versand:** Ohne eingetragenen Formular-Dienst geht keine Anfrage direkt per E-Mail ein (siehe oben).
- **Datenschutz:** Wird ein Formular-Dienst eingetragen oder wechselt das Hosting, die Datenschutzerklärung anpassen (siehe «Datenschutz (DSGVO und Schweizer DSG)»). UID oder MWST-Nummer ins Impressum, falls vorhanden.
- **Live-Seite:** Dieser Ordner ist ein eigenständiger Nachbau. Er ersetzt die Live-Seite erst, wenn er veröffentlicht wird.
- **Server aufräumen:** Nach dem Hochladen auf dem Server `kws-beach-hero.webp`, `kws-beach-hero-frame.webp`, `og-kmu-web-studio.jpg` und `kws-beach-waves.mp4` löschen.
- **Referenzen:** Die Angaben «Beitrag von KWS» für Logistikexperte, Sadri Selimi, ardit.ch und die drei Lern-Apps von Ardit Selimi bestätigen lassen; für Swiss Carpoint (Fallstudie) das Einverständnis zur Nennung klären.

## Seite teilen

Seit dem 18.12.2026 steht in der Fusszeile jeder Seite die Zeile «Seite teilen»: Teilen (Teilen-Menü des Geräts), WhatsApp, LinkedIn und «Link kopieren». Geteilt wird immer die kanonische Adresse der Seite (`<link rel="canonical">`), ohne Parameter.

- WhatsApp (`https://wa.me/?text=…`) und LinkedIn (`https://www.linkedin.com/sharing/share-offsite/?url=…`) sind normale Links im HTML, mit der Adresse der jeweiligen Seite. Sie öffnen erst beim Klick ein neues Fenster. Vorher lädt die Seite nichts von diesen Anbietern: keine Skripte, Widgets, Cookies, Pixel oder Vorabverbindungen. Gepostet wird nur, was jemand dort selbst bestätigt.
- «Teilen» und «Link kopieren» blendet das Skript ein (Abschnitt «Seite teilen» am Ende von `assets/site.js` und `assets/site-showcase-20261207.js`). «Teilen» erscheint nur, wo der Browser ein Teilen-Menü hat (`navigator.share`, vor allem Handys und Safari). «Link kopieren» nutzt die Zwischenablage, sonst den älteren Kopierbefehl; geht beides nicht, steht der Link markiert in einem Feld. Die Bestätigung «Link kopiert» ist sichtbar und wird Screenreadern angesagt (`role="status"`).
- Ohne JavaScript bleiben WhatsApp und LinkedIn als Links stehen.
- Stil am Ende von `assets/site.css` («Fusszeile: Seite teilen»), Symbole `i-share`, `i-whatsapp` und `i-linkedin` im Symbol-Set jeder Seite. `index.html` und `referenzen.html` laden `site-showcase-20261207.js` seither auch mit `?v=…`, damit Browser die neue Fassung holen.
- Ändert sich die Adresse einer Seite, in ihrer Fusszeile beide Links anpassen (die Adresse steht URL-kodiert darin).

## Hochladen per FTP

**Live-Server bei Infomaniak: alles in einem Ordner.** Auf kmuwebstudio.ch liegen alle Dateien ohne Unterordner direkt im Hauptverzeichnis. Dafür gibt es eine flache Fassung dieses Ordners: Alle Dateien liegen nebeneinander, und die Verweise zeigen ohne `assets/…` direkt auf die Dateinamen (`site.css`, `site.js`, `kws-logo-white.svg`, `kws-beach-waves-20261217.mp4`, `hkba-desktop-lang.webp` usw.; in `site.css` die Schriften und das Hero-Bild ebenso). Die Dateinamen sind dafür alle eindeutig. Die Versionsnummern `site.css?v=…` und `site.js?v=…` werden aus dem Inhalt der flachen Dateien neu berechnet. Nach einer Änderung hier die flache Fassung neu erzeugen und die geänderten Dateien hochladen.


Alles in diesem Ordner gehört auf den Server, ausser `README.md`:

- die neun Seiten (`index.html`, `angebot.html`, `webdesign-zentralschweiz.html`, `ablauf.html`, `referenzen.html`, `ueber-uns.html`, `kontakt.html`, `impressum.html`, `datenschutz.html`),
- der Ordner `assets/` mit Stil, Skript, Schriften, Logo, Bildern und Video,
- `.htaccess`, `robots.txt`, `sitemap.xml`, `llms.txt` und `apple-touch-icon.png`.

Die Dateien kommen direkt in das Hauptverzeichnis der Domain (je nach Anbieter `public_html`, `httpdocs`, `www` oder `web`), so dass `index.html` dort ganz oben liegt. `.htaccess` beginnt mit einem Punkt und ist deshalb in vielen Programmen versteckt; im FTP-Programm versteckte Dateien einblenden und sie mit hochladen.

`.htaccess` (nur auf Apache-Servern wirksam, andere ignorieren sie) leitet http, www und `/index.html` in einem Schritt auf `https://kmuwebstudio.ch/` um, liefert die Seiten unter Adressen ohne `.html` aus (`/ueber-uns`), leitet alte Adressen mit `.html` oder mit `/` am Ende (`/ueber-uns.html`, `/impressum/`) in einem Schritt dorthin weiter, setzt die Dateitypen für Schriften, Bilder und Video und regelt das Zwischenspeichern im Browser über `mod_headers` (Infomaniak hat kein `mod_expires`): Seiten fragen jedes Mal beim Server nach, Stil und Skript bleiben dank Versionsnummer ein Jahr, Bilder, Schriften und Video einen Monat, Weiterleitungen eine Stunde. Nach dem Hochladen prüfen: `http://kmuwebstudio.ch` muss auf `https://` wechseln, und ein SSL-Zertifikat muss beim Anbieter aktiv sein.

`sitemap.xml` listet die neun Seiten für Suchmaschinen; sie lässt sich in der Google Search Console einreichen. Jede Seite nennt ihre eigene Adresse als Canonical (`https://kmuwebstudio.ch/angebot` usw.).
- **Referenzbilder:** Momentaufnahmen (Swiss Carpoint, Logistikexperte, Sadri Selimi vom 16. November 2026; ardit.ch, HKBa Coach, HKBd Coach, QV-Assistent vom 26. November 2026). Ändert sich eine Referenzseite, die Bilder in `assets/refs/` ersetzen. Die Kartenbilder `*-karte-20261220.webp` (20. Dezember 2026) sind Ausschnitte aus den Desktop-Aufnahmen.
