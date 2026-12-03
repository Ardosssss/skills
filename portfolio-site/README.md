# Portfolio – Personal-Brand-Seite

Eine einzelne Seite, die kurz zeigt, was ich mache, und meine Webseiten vorstellt. Der Hero ist ein einziger Block: das Porträt in der Mitte, darum schweben die Projekte, darunter steht der Name. Farben: tiefes Seeblau und ein helleres Blau auf warmem Hellgrau. Jede Projektseite läuft beim Scrollen als ganze Aufnahme durch ein Browser- und ein Handyfenster.

## Struktur

| Datei | Inhalt |
| --- | --- |
| `index.html` | Die ganze Seite in einer Datei (CSS und JavaScript inline): Hero, «Was ich mache», Projekte, Kontakt |
| `assets/` | Pro Projekt WebP-Bilder: Desktop-Aufnahme in 1280, 1920 und 2560 px Breite, Handy-Aufnahme in 780 und 1170 px (beide in doppelter bzw. dreifacher Pixeldichte aufgenommen), Ausschnitte für die schwebenden Karten im Hero (1440 px, Handys 630 px). Dazu `portrait-1440.webp`, `hat-2x.webp`, `hat-mask-2x.webp` und `head-600.webp`. Über `srcset` lädt der Browser jeweils die Grösse, die zum Bildschirm passt |

Online liegt die Seite unter ardit.ch (Infomaniak Starter-Hosting). Dort liegen die Bilder im selben Ordner wie `index.html`: Für den Upload werden in `index.html` alle Pfade `assets/…` durch den blossen Dateinamen ersetzt (`src`, `srcset`, `href`, `url()`).

Keine Build-Tools nötig. Lokal ansehen: im Repo-Ordner `python3 -m http.server` starten und `/portfolio-site/` öffnen.

## Projekte

KMU Web Studio, HKBa Coach, HKBd Coach und QV-Assistent, aufgenommen von den Live-Seiten.

Die Aufnahme von HKBd Coach setzt Startseite und Seite «Leistungsziele» untereinander, weil die Startseite allein zu kurz zum Durchscrollen ist. KMU Web Studio ist mit reduzierter Bewegung aufgenommen, damit alle Abschnitte sichtbar sind. Die Aufnahme von KMU Web Studio ist vom 3.12.2026 (neue Seite). Ihre grösste Desktop-Variante ist 2464 statt 2560 px breit, weil WebP höchstens 16383 px hoch sein darf. Die KWS-Bilder tragen `?v=2` in der Adresse, damit Browser nicht die alten Aufnahmen aus dem Zwischenspeicher zeigen.

## Porträt tauschen

Bild im Hochformat 3:4 (am besten 1440 × 1920 px) als `assets/portrait-1440.webp` ablegen. Das aktuelle Porträt ist ein Ausschnitt von 540 × 720 px, mit Real-ESRGAN auf das Vierfache hochgerechnet, mit der zweifachen Rechnung gemischt (natürlichere Haut) und auf 1440 px verkleinert. Hut und Kopf sind aus derselben Rechnung freigestellt.

## 3D-Neigung im Hero

Der Block neigt sich zur Maus: Die Ecke gegenüber dem Mauszeiger kommt nach vorn, in der Bildmitte liegt er flach. Die Karten liegen dafür in verschiedenen Tiefen (`translate` mit Z-Wert pro Klasse `f-a` bis `f-f` und beim Porträt). Die Neigung folgt der Maus weich nach, klingt beim Wegscrollen aus und ist ohne Maus sowie bei reduzierter Bewegung aus. Räumlich gezeichnet wird nur während der Neigung (Klassen `is-3d` und `is-deep` an `.scene`): Browser rastern 3D-Ebenen weicher, deshalb liegt der Block in Ruhe flach und ist gestochen scharf. Ruht die Maus 2 Sekunden, legt er sich wieder flach. Die `z-index`-Reihenfolge der Karten entspricht ihrer Tiefe, damit flach und räumlich dasselbe vorne liegt. Eine Leiste oben gibt es nicht mehr.

## Weitere Bewegung

- Die Karten im Hero sind Links: Ein Klick führt zum jeweiligen Projekt, beim Hover heben sie sich leicht an.
- Unter dem Namen zeigt eine kleine Kapsel mit laufendem Punkt, dass es nach unten weitergeht. Sie blendet beim Scrollen aus.
- Über Design, Umsetzung und Motion läuft je ein kleines Bewegtbild (Flächen ordnen sich um, Zeilen werden geschrieben, ein Punkt fährt eine Kurve ab), nur solange der Abschnitt zu sehen ist.
- Zähler, Titel, Stichworte, Text und Knopf eines Projekts kommen gestaffelt herein.
- Bei «Seite ansehen» wächst die Farbfüllung aus dem Pfeil heraus.

## Handys

Alle Handyrahmen sind im iPhone-Stil gebaut (Titanrahmen, schmaler schwarzer Rand, Dynamic Island, Seitentasten), rein mit CSS und in Anteilen der Gerätebreite, damit sie in jeder Grösse stimmen.

## Weitere Projekte folgen

Nach dem letzten Projekt steht der Abschnitt `#mehr`: Titel mit drei hüpfenden Punkten und daneben drei Szenen, die sich frei auf der Fläche abwechseln, je 7 Sekunden mit weichem Übergang: eine Webseite im Browserfenster baut sich auf, zwei Handys zeigen einen Social-Media-Post (mit Like) und eine App (eine Antwort wird gewählt), und Systeme werden verknüpft (Linien zeichnen sich, Punkte laufen darüber). Darunter wechselt eine kleine Beschriftung mit. Dauer und Tempo stehen als `--T` und `--D` bei `.soon`. Die Animation läuft nur, solange der Abschnitt zu sehen ist. Kommt ein neues Projekt dazu, wird es davor als `<article class="project">` eingefügt.

## Suchmaschinen und geteilte Links

Titel und Beschreibung stehen im Kopf von `index.html`, dazu die Hauptadresse `https://ardit.ch/` und der Seitenname «Ardit Selimi». `favicon.png` (Kopf mit Hut auf Blau) ist das Symbol im Browser-Tab und bei Google, `og.jpg` (1200 × 630) das Vorschaubild, wenn der Link geteilt wird.

## Dateien nur fürs Hosting

`.htaccess` leitet `http://`, `www.ardit.ch` und `/index.html` per 301 auf `https://ardit.ch/` um und setzt Browser-Cache für Bilder. `robots.txt` und `sitemap.xml` zeigen Suchmaschinen den Weg. Alle drei liegen auf dem Hosting neben `index.html`.

## Hut-Regen und Hingucker

- **Hut-Regen:** Ein Klick auf «E-Mail senden» lässt 70 Hüte (am Handy 46) aus dem Kopf im Knopf springen. Sie verteilen sich dicht und unregelmässig über den ganzen sichtbaren Bildschirm, jeder etwa so gross wie der Begleithut, und wippen danach leicht. Scrollt man nach oben weg, steigen sie nach oben aus dem Bild.
- **Rückflug:** Ein Klick auf irgendeinen Hut (auch den Begleithut) fährt die Seite nach oben, die Hüte steigen dabei pendelnd nach oben aus dem Bild. Dreht man währenddessen am Mausrad, stoppt die Fahrt.
- **Name als Unterschrift:** «Ardit Selimi» ist eine von Hand gezeichnete Unterschrift: schräg, gleichmässig dünne Linie, grosse Anfangsbuchstaben mit Schlaufen und ein Schwung darunter. Beim Laden wird sie Strich für Strich in Schreibreihenfolge mit gleichmässigem Stifttempo geschrieben, mit kurzen Pausen, wo der Stift abgesetzt wird. Maus darüber oder Antippen: neu unterschreiben. Für Suchmaschinen steht der Name weiter als Text in der H1.
- **Kontakt:** Ein heller Lichtfleck folgt der Maus. «Seite ansehen» und der Mail-Knopf ziehen leicht zur Maus.

Bei reduzierter Bewegung ist das alles aus; der Mail-Knopf funktioniert normal.

## KI-Suchen (GEO)

`llms.txt` fasst für KI-Suchen in Klartext zusammen, wer Ardit Selimi ist und welche Projekte es gibt. `robots.txt` erlaubt die Crawler von ChatGPT, Claude, Perplexity, Google und Bing ausdrücklich. Im Kopf von `index.html` stehen die vier Projekte zusätzlich als strukturierte Daten (`ItemList` mit `WebApplication`/`WebSite`, Urheber Ardit Selimi).

## Schwebender Hut

`assets/hat-2x.webp` ist der Hut aus dem Porträt, freigestellt. Ganz oben liegt er deckungsgleich auf dem Kopf im Foto. Beim Scrollen löst er sich, wird etwas grösser und schwebt auf einer Bahn, die der Scroll-Position folgt, durch die ganze Seite. Er liegt über den Farbflächen der Abschnitte und unter Texten und Fenstern. Die Lage des Huts im Porträt gibt `.hat-anchor` im CSS vor (Anteile von Breite und Höhe) und muss angepasst werden, wenn das Porträt getauscht wird. Das Foto selbst zeigt den Hut weiterhin. Sein Farbschimmer passt sich dem Abschnitt an, über dem er schwebt (Farben in `TINTS` im Skript). Ein Klick auf den Hut führt nach oben: Darüber liegt eine unsichtbare Klickfläche, die Klicks an darunterliegende Links weitergibt.

## Mail-Knopf

Der Knopf im Kontakt folgt einem Entwurf von Uiverse.io (barisdogansutcu), in den Farben der Seite: in Ruhe der Kopf neben «E-Mail senden», beim Hover fährt der Kopf gross nach rechts und «Jetzt!» erscheint. Ein Klick oder Tippen zeigt dieselbe Bewegung, öffnet das Mailprogramm und kopiert die Adresse in die Zwischenablage. `assets/head-600.webp` ist der freigestellte Kopf aus dem Porträt. Die Adresse steht zusätzlich als Text darunter.

## Schwebende Karten im Hero

Jede Karte ist ein `<div class="float">` in der `.scene`. Position und Grösse stehen in den Klassen `f-a` bis `f-f` (eine Anordnung fürs Handy, eine ab 760 px Breite), die Bewegung im `style` in `--ax`/`--ay` (Weg), `--tx`/`--ty` (Dauer) und `--ar` (Drehung). `data-depth` bestimmt, wie stark die Karte beim Scrollen mitzieht.

## Projekt hinzufügen

1. Ganzseitige Aufnahmen der Seite machen: Desktop mit 1280 px Breite in doppelter Pixeldichte, Handy mit 390 px Breite in dreifacher Pixeldichte. Als WebP in `assets/` ablegen (`name-desktop-1280/1920/2560.webp`, `name-mobile-780/1170.webp`, `name-hero-1440.webp`, `name-phone-630.webp`), leicht nachgeschärft.
2. In `index.html` einen `<article class="project">` kopieren und Titel, Tags, Text, Link und Bilder anpassen. `width` und `height` der Bilder müssen zur Datei passen.
3. Für die Farbbühne eine Zeile `.project[data-p="name"]{…}` mit den `--p-*`-Farben ergänzen.
4. `--travel` (Desktop) und `--travel-m` (Handy) legen fest, wie lange man durch das Projekt scrollt. Lange Seiten brauchen einen grösseren Wert.
5. Die Zähler `01 / 04` anpassen.

## Motion-Entscheidungen

- Die Aufnahmen sind 1:1 an die Scroll-Position gekoppelt, ohne Easing. Pro Frame wird nur `transform` geschrieben, Grössen werden nur bei Layout-Änderungen gemessen.
- Beim Hereinscrollen fährt die Bühne von 93 % auf 100 % Grösse. Die Karten im Hero schweben über zwei Pendel mit verschiedenen Laufzeiten (reines CSS, pausiert ausserhalb des Sichtfelds) und ziehen beim Scrollen je nach Tiefe unterschiedlich stark mit. Der Satz unter «Was ich mache» wird Wort für Wort dunkel.
- Einblendungen laufen einmalig mit `cubic-bezier(.23,1,.32,1)` und 70 ms Versatz. Buttons skalieren beim Drücken auf 0.97, Hover-Effekte gelten nur für Mausgeräte.
- Mit `prefers-reduced-motion` (z. B. «Bewegung reduzieren» am Handy) bleibt, was direkt am Scrollen hängt: das Durchscrollen der Projekte, der Satz, der Wort für Wort dunkel wird, und Einblendungen ohne Verschiebung. Schweben, 3D-Neigung, Hut und alle Schleifen stehen still (Klasse `soft`).
- Ohne JavaScript entfällt die Kopplung. Die Aufnahmen lassen sich dann direkt im Fenster scrollen.

## Offene Punkte

- Ansichten hinter einem Login (z. B. der Assistent im QV-Assistent) sind nicht aufgenommen.

## Vorschau «Garten»

`vorschau-garten.html` ist eine Variante der Seite (nicht indexiert, `index.html` bleibt unverändert). Sie entsteht mit `python3 tools/vorschau-garten.py` aus `index.html` und legt Folgendes darüber:

- **Höhlengarten-Video im Hero:** Füllt den ersten Bildschirm, Porträt und Karten schweben darüber, unten geht es weich in die helle Seite über. Beim Scrollen zieht es langsamer mit und kommt leicht näher. Es gibt zwei Fassungen: breit (2560 × 1920) und als Hochformat-Ausschnitt fürs Handy (1080 × 1920), jeweils als AV1, HEVC und H.264. Das Skript nimmt das beste Format, das der Browser kann (`garden-d-*.mp4`, `garden-m-*.mp4`, Standbilder `garden-poster-d/m.webp`). Das Video läuft nur, solange der Hero zu sehen ist, und bei reduzierter Bewegung gar nicht.
- **Schärfe des Videos:** Die Kamera steht still. Aus allen Bildern wird ein rauschfreies Standbild gebildet und mit Real-ESRGAN verdoppelt. Pro Bild kommen Farben, Licht und Bewegung aus dem Video, die feinen Details aus dem Standbild. Sie werden mit optischem Fluss der Bewegung der Pflanzen nachgeführt; nur wo das nicht passt (Wasser), bleiben die Details aus dem Video. Die letzte halbe Sekunde ist in den Anfang überblendet, damit der Loop nicht springt.
- **Ranken:** Die Blätter sind echte Ausschnitte aus dem Video: der sonnenbeschienene Efeu an der linken Felswand, freigestellt mit `tools/ranken-aus-video.py` (Blattfarbe, Trimap, Closed-Form-Matting mit pymatting, Farben ohne Fels) und in 25 Blattgruppen zerlegt (`assets/vine-atlas.webp`, 71 KB; Ansatz- und Endpunkte in `tools/vine-atlas.json`). Leicht aufgehellt, damit sie auf hellem Grund so wirken wie im Video vor dem dunklen Fels. Die Seite hängt die Gruppen Stück an Stück entlang zweier Ranken pro Rand, im gleichen Massstab wie im Video. Die Ranken setzen im Bild an, dort wo im Video Ranken an den Felswänden hängen (am Handy unten in den Ecken), und fallen ohne Unterbruch über die ganze Seite bis zum Kontakt. Beim Laden fallen sie bis zum unteren Fensterrand, danach wachsen sie mit dem Scrollen weiter. Seitenranken mit Einzelblättern pendeln leise. Sie bleiben im Rand neben dem Inhalt, über den Farbflächen und unter Texten und Fenstern; weiter innen hängt die Blattmasse nach aussen, damit nichts in den Text ragt. Die goldenen Hängeranken oben im Video sind dafür zu unscharf und wurden nicht übernommen.
- **Blütenblätter und Licht:** Rosa Blütenblätter wie vom Baum im Video treiben vereinzelt über die Seite. Warme Lichtstrahlen fallen von oben links und schimmern, dazu treibt Staub im Licht.
