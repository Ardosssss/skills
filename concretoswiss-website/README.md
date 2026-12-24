# T&G ConcretoSwiss – Website

Statische, für Mobilgeräte optimierte Website für T&G ConcretoSwiss mit den Leistungen Rückbau, Diamanttechnik und Betonkosmetik, dazu Montage und Renovation. Sie hat vier Inhaltsseiten (Start, Dienstleistungen, Referenzen, Wer wir sind), Impressum, Datenschutzerklärung und eine Fehlerseite. Die Seiten bestehen nur aus HTML, CSS und JavaScript. Hauptadresse ist `https://concretoswiss.ch`. Es gibt keine Abhängigkeiten, keinen Build-Schritt und keine Cookies, und solange der Formularversand ausgeschaltet ist, auch keine externen Dienste. Jeder Webspace für statische Dateien genügt. Nur der Versand des Anfrageformulars über die Website braucht zusätzlich PHP (`anfrage.php`) und nutzt eingeschaltet den Mailserver von Gmail (in der Datenschutzerklärung beschrieben). Er ist ausgeschaltet, bis er eingerichtet wird; bis dahin öffnet das Formular einen E-Mail-Entwurf.

Was vor und beim Livegang zu tun ist, steht in [`docs/LIVEGANG.md`](docs/LIVEGANG.md). Was der Betrieb noch liefern muss, steht dort und unten unter «Offene Punkte vor der Veröffentlichung».

## Lokal ansehen

Im Ordner `concretoswiss-website` ausführen:

```bash
python3 -m http.server 8000 --bind 127.0.0.1
```

Danach im Browser `http://127.0.0.1:8000` öffnen, die Adresse, die der Befehl auch anzeigt. `--bind 127.0.0.1` hält den Server auf dem eigenen Rechner und zeigt die Entwurfsansicht mit den Platzhaltern (siehe «Platzhalter und Entwurfsansicht»). Ohne diese Angabe wäre der Server im ganzen Netzwerk erreichbar, und die Adresse, die er dann anzeigt (`0.0.0.0` oder `[::]`), zeigt die Ansicht der Live-Website.

Es geht auch ohne Server: `index.html` direkt im Browser öffnen, zum Beispiel per Doppelklick. Seiten, Links und Animationen funktionieren auch so, weil die Bildmasken der Logoanimation als Daten im CSS stehen.

## Aufbau

```
index.html               Startseite (Sprache de-CH)
dienstleistungen.html    Seite Dienstleistungen
referenzen.html          Seite Referenzen
wer-wir-sind.html        Seite Wer wir sind
impressum.html           Impressum
datenschutz.html         Datenschutzerklärung
404.html                 Fehlerseite «Diese Seite gibt es nicht.», zeigt der Server bei unbekannten Adressen
robots.txt, sitemap.xml  Angaben für Suchmaschinen (Domain concretoswiss.ch)
.htaccess                Einstellungen für den Webserver (Apache): Fehlerseite, Weiterleitungen, Schutz, Cache
anfrage.php              Versand des Anfrageformulars über die Website (PHP, ausgeschaltet bis zur Einrichtung)
assets/css/styles.css    Farben, Layout, Zustände der Animationen, Bildmasken des Logos (alle Seiten)
assets/js/main.js        Menü, Logoanimation, Leistungswahl, Materialansicht, Anfrage, Referenzen, Platzhalter (alle Seiten)
assets/img/              Emblem, Beton- und Wandtexturen, Vorschaubild für geteilte Links (og-image.jpg)
assets/icons/            Favicon und App-Icons
docs/                    Livegang-Checkliste und Vorlage für die Einstellungen von anfrage.php (nicht hochladen)
logo/                    freigestelltes Emblem als transparentes PNG (1216 × 1216 px), ohne und mit Flagge
tools/                   Skripte für Emblem, Masken, Texturen und Vorschaubild, Werkzeuge für Fotos, zum Prüfen und Eintragen (siehe «Werkzeuge»)
```

## Seiten und Navigation

| Seite | Inhalt |
| --- | --- |
| Start (`index.html`) | Einstieg mit Logoanimation, «Was braucht Ihr Projekt?», Montage & Renovation, Anfrage |
| Dienstleistungen (`dienstleistungen.html`) | Alle Leistungen mit Unterkategorien, Materialbeispiel und den Angaben, die eine Anfrage erleichtern |
| Referenzen (`referenzen.html`) | Ausgeführte Projekte, nach Leistung filterbar. Solange keine eingetragen sind, steht dort «Projektbeispiele folgen.» |
| Wer wir sind (`wer-wir-sind.html`) | Steckbrief mit den bestätigten Angaben, «Worauf wir achten» im Wortlaut des Flyers, das Zeichen mit Drehung beim Darüberfahren und Antippen, Anfrage |
| Impressum (`impressum.html`) | Anbieter mit Adresse, Kontakt, Rechtsform, Haftung, Urheberrecht |
| Datenschutzerklärung (`datenschutz.html`) | 15 Abschnitte nach DSG und DSGVO mit Inhaltsverzeichnis |
| Fehlerseite (`404.html`) | «Diese Seite gibt es nicht.» mit Links zu den Inhaltsseiten und zur Anfrage. Erscheint nur über den Server (siehe «Fehlerseite und Servereinstellungen») |

- **Kopfzeile:** Links stehen das Emblem, das Zeichen G/T und «ConcretoSwiss». G/T ist wie im Logo gesetzt, untereinander wie ein Bruch: G oben links, T unten rechts, dazwischen ein schräger Strich im Silber des Emblems. Screenreader lesen weiterhin «T&G ConcretoSwiss, Startseite».
- **Telefon und WhatsApp:** Für die Telefonnummer sind Plätze in der Kopfzeile (ab 1024 px, bei grösserer Grundschrift erst in breiteren Fenstern), im Menü, in der Fusszeile, bei der Anfrage und in der Leiste am Handy vorbereitet, für WhatsApp im Menü, in der Fusszeile und bei der Anfrage auf der Startseite. Sie bleiben verborgen, bis die Nummern eingetragen sind (siehe «Platzhalter und Entwurfsansicht»).
- **Anfrage-Leiste am Handy (unter 720 px):** Unten erscheint eine Leiste mit «Projekt anfragen», sobald der Einstieg der Seite ganz unter der Kopfzeile verschwunden ist. Sie verschwindet beim Anfrageformular, bei offenem Menü und solange ein Eingabefeld den Fokus hat (Bildschirmtastatur). Sie bleibt auch verborgen, solange ein Button «Projekt anfragen» im Inhalt unter der Kopfzeile zu sehen ist: im Einstieg der Startseite, im Abschluss «Wenige Angaben genügen.» auf Dienstleistungen, Referenzen und Wer wir sind und auf der Fehlerseite. Die Buttons «… anfragen» einer Leistung zählen nicht (sie wählen eine Leistung vor). Verdeckt die Kopfzeile den Button ganz, zählt er nicht mehr. Die Fusszeile bekommt unten zusätzlichen Abstand, damit die Leiste am Seitenende nichts verdeckt. Ist eine Telefonnummer eingetragen, steht daneben «Anrufen». Die Leiste ist als eigener Bereich ausgezeichnet (`<aside aria-label="Schnellkontakt">`), Screenreader finden sie unter diesem Namen. Massgebend ist der Abschnitt mit dem Formular: Eine Überschrift mit derselben Sprungmarke `#anfrage` (Abschnitt 5 der Datenschutzerklärung) blendet die Leiste nicht aus.
- **Menü am Handy (unter 720 px):** Oben rechts steht ein Knopf mit drei Strichen. Er öffnet das Menü unter der Kopfzeile und wird dabei zum X, mit dem es wieder schliesst. Das Menü enthält Start, Dienstleistungen, Referenzen, Wer wir sind, den roten Button «Projekt anfragen» und die E-Mail-Adresse. Es schliesst auch per Escape (Fokus zurück auf den Knopf, die Seite bleibt dabei stehen), Tippen auf die abgedunkelte Seite, Wahl eines Links, Wegtabben und breiteres Fenster. Ab 720 px stehen Dienstleistungen, Referenzen, Wer wir sind und «Anfrage» direkt in der Kopfzeile, bis 959 px etwas enger gesetzt, damit alle vier neben der Marke Platz haben; zur Startseite führt das Logo. Die aktuelle Seite ist markiert.
- **Menü ohne Skript:** Das Menü ist ein HTML-Element `details`, der Knopf dessen `summary`. Es öffnet und schliesst deshalb auch, wenn `main.js` nicht lädt; Escape und die Wahl eines Links schliessen es dann über das kleine Skript im Kopf der Seite. Nur Abdunkelung und Ausblenden beim Schliessen fehlen. Ganz ohne JavaScript bedient man es über den Knopf.
- **Grössere Grundschrift im Browser** (etwa «Sehr gross» mit 24 px statt 16 px):
  - **Kopfzeile:** Ihre Grenzen stehen in em und wachsen darum mit; kleiner als bei 16 px werden sie nicht. Bei 16 px gelten 720 und 960 px und für die Telefonnummer 1024 px, bei 24 px 1080, 1440 und 1536 px. Das Menü erscheint dann auch in breiteren Fenstern, statt dass «Anfrage» über den Rand ragt. Wird die Schrift bei offener Seite wieder kleiner und erscheinen die Links, schliesst das Menü. Im schmalen Fenster wird der Schriftzug «ConcretoSwiss» nur so gross, dass er neben der Menütaste Platz hat; bei 16 px Grundschrift ändert sich ab 320 px nichts, auch nicht mit grösseren Zeilen- und Zeichenabständen (WCAG 1.4.12).
  - **Abschnitte:** Ebenso in em, mit derselben Untergrenze in px, stehen die Grenzen für die zwei Spalten der Abschnitte Montage & Renovation, Kopf von Dienstleistungen und von Wer wir sind, Leistungen und Abschluss (960 px, bei 24 px 1440 px), für die Spalten der Fusszeile und der Karten «Worauf wir achten», für die Platzhalter der Nummern (ihr Text darf in der Entwurfsansicht unter 1024 px umbrechen), für den Steckbrief (unter 360 px untereinander) und für «Anrufen» in der Leiste am Handy (unter 360 px nur als Symbol). Die Karten der Montage stehen ausserdem untereinander, sobald ihr eigener Platz zu schmal wird. Die übrigen Grenzen bleiben in px, etwa beim Einstieg, bei den Leistungen der Startseite, bei der Anfrage, den Referenzen und der Leiste am Handy (unter 720 px). Bei 16 px Grundschrift ändern diese Grenzen ab 320 px Fensterbreite nichts, ausser dass der Steckbrief auch bei Breiten mit Nachkommastellen knapp unter 360 px (etwa 359,5 px beim Zoomen) untereinander steht; schmaler als 320 px steht die Fusszeile in einer Spalte.
  - **Breite:** Der Inhalt ist samt Kopfzeile höchstens 1200 px breit, bei grösserer Grundschrift höchstens 75rem (bei 24 px 1800 px). Ebenso wachsen die Textbreiten mit, etwa höchstens 720 px, bei 24 px 1080 px. In breiten Fenstern passen so ähnlich viele Zeichen in eine Zeile wie bei 16 px, und in der Kopfzeile haben Marke, Links und Telefonnummer nebeneinander Platz.
  - **Lange Wörter:** Ein Wort, das allein nicht in die Zeile passt, bricht um, statt über den Rand zu ragen. Bei 175 bis 200 % trifft das in schmalen Spalten, vor allem am Handy, auch Wörter wie «Diamanttechnik», «Datenschutzerklärung» oder «Aufsichtsbehörde», und zwar ohne Trennstrich. Weiche Trennstellen stehen in den Namen der Montage-Leistungen, in «Vorhangschienen», in den Überschriften der Leistungen auf Dienstleistungen (in «Diamanttechnik» und «Betonkosmetik» je zwei) und im Titel der Datenschutzerklärung; der Browser nutzt sie nur, wenn der Teil davor in die Zeile passt. Kopierter Text enthält sie als unsichtbares Zeichen (U+00AD); die Suche im Browser (Strg+F) findet die Wörter trotzdem (beides in Chromium geprüft). Die Überschrift «Montage & Renovation» verteilt der Browser gleichmässig auf die Zeilen; getrennt wird «Renovation» erst, wenn es allein nicht in die Zeile passt, und nur in Browsern mit `text-wrap: balance` (ohne trennte die Trennstelle die Überschrift schon bei 16 px). Vor «&» bricht sie nur, wenn schon «Montage &» nicht in die Zeile passt (am Handy bei 175 und 200 %, mit grösseren Textabständen nach WCAG 1.4.12 schon bei 150 %). Passt «Montage» allein in die Zeile, mit dem Leerzeichen aber nicht, beginnt die zweite Zeile mit dem geschützten Leerzeichen, und «&» steht um dessen Breite eingerückt: ohne grössere Textabstände etwa bei 200 % bis 334 px Fensterbreite; mit ihnen bei 150 % bis 329 px, bei 175 % von 344 bis 382 px und bei 200 % von 393 bis 436 px. In Reitern, Auswahlfeldern und verlinkten Karten stehen keine, weil nicht geprüft ist, wie Sprachsteuerungen sie im Namen eines Bedienelements behandeln. Links mit der E-Mail-Adresse, die allein oder nach «E-Mail:» stehen, brechen nach dem @ um (`<wbr>`); nach «E-Mail:» rückt die Adresse zuerst als Ganzes in die nächste Zeile und bricht erst, wenn sie auch dort nicht passt. Ist schon «concretoswiss@» breiter als die Zeile, bricht sie davor oder in «concretoswiss»: bei 200 % am Handy in der Kontaktkarte der Startseite bis rund 360 px Fensterbreite, im Abschluss bis rund 350 px und im Steckbrief bis rund 340 px, in der Kontaktkarte auch bei 960 bis rund 1070 px; bei 175 % nur in der Kontaktkarte (bis 325 px und bei 960 px). Chromium macht daraus ein Leerzeichen im Namen des Links («concretoswiss@ gmail.com»), darum tragen sie die Adresse zusätzlich als `aria-label`. In Sätzen steht kein `<wbr>`: Dort würde die Adresse sonst schon bei 16 px getrennt, statt ganz auf die nächste Zeile zu rücken.
  - **Leiste am Handy:** Zeigt sie auch die Taste «Anrufen» (sobald eine Nummer eingetragen ist, und in der Entwurfsansicht), bricht «Projekt anfragen» bei 175 % in Fenstern bis 343 px und bei 200 % bis 375 px auf zwei Zeilen um. Die Leiste ist dann bis rund 98 px hoch; der Abstand beim Scrollen zu einem Fokus folgt ihrer gemessenen Höhe. Die Marken der Entwurfsansicht bleiben höchstens 11 px gross.
- **Kontrastmodus (Windows):** Bei erzwungenen Farben ersetzt der Browser Hintergrundfarben und lässt Verläufe und Schatten weg. Damit die drei Striche und das X der Menütaste, der Schrägstrich im Zeichen G/T, die Markierung der aktuellen Seite, die gewählte Leistung (Reiter der Startseite und Kästchen im Anfrageformular), der aktive Filter samt Fokusrahmen, die Listenstriche, der Griff des Vorher-Nachher-Reglers samt Fokusrahmen und der Streifen beim Widerspruchsrecht sichtbar bleiben, setzt `styles.css` dafür Systemfarben und Rahmen (`forced-colors: active`). Geprüft in Chromium mit erzwungenen Farben im hellen und im dunklen Design, nicht in echtem Windows.
- **Fusszeile** auf allen Seiten: Seiten, Leistungen (Sprung zum jeweiligen Abschnitt der Seite Dienstleistungen) und Kontakt; darunter © T&G ConcretoSwiss und die Links «Impressum» und «Datenschutz». Impressum und Datenschutzerklärung erscheinen nur in der Fusszeile, nicht in Kopfzeile und Menü.
- **Leistung in der Adresse:** `index.html?leistung=diamanttechnik#anfrage` öffnet die Anfrage mit vorgewählter Leistung. `referenzen.html?leistung=diamanttechnik` zeigt nur die Projekte dieser Leistung. Möglich sind `rueckbau`, `diamanttechnik`, `betonkosmetik` und `montage` (auch `diamant`, `kosmetik`, `renovation` und `montage-renovation`).
- **Seitenwechsel** blenden in Browsern, die das können, kurz über (CSS `@view-transition`, 180 ms), nicht bei «Bewegung reduzieren». Das kleine Skript im Kopf jeder Seite fängt die Meldung ab, wenn der Browser eine Überblendung abbricht. Das gelingt aber nur, wenn er sie der neuen Seite übergibt; der Kommentar dort («bleibt die Konsole ruhig») sagt mehr, lässt sich aber nicht ändern, ohne die Prüfsummen der Content-Security-Policy anzupassen. In Chromium ohne Fenster erschien trotzdem in einem Teil der Seitenwechsel die Meldung «Transition was aborted because of invalid state» in der Konsole der neuen Seite. Wie oft, schwankte stark von Messreihe zu Messreihe: nach einem Klick auf einen Link in 1 von 13 bis 9 von 12 Wechseln, nach «Zurück» und beim Wechsel per Skript in 1 bis 9 von 10. Mit «Bewegung reduzieren» erschien sie nie. Die Seite wechselt trotzdem normal; nur die Überblendung fällt dann aus. In echtem Chrome nicht geprüft.
- Kopfzeile und Fusszeile stehen in allen sieben Dateien, den sechs Seiten und der Fehlerseite `404.html`. Eine Änderung daran bitte in allen sieben gleich vornehmen; in `404.html` beginnen die Pfade mit «/» (siehe «Fehlerseite und Servereinstellungen»).

## Startseite und Bedienung

1. **Einstieg:** Überschrift «Beton ist unser Element.», darunter die drei Leistungen und der rote Button «Projekt anfragen», rechts das Emblem. Auf dem Handy steht der Button vor dem Logo. Jede Leistung lässt sich aufklappen und zeigt ihre Unterkategorien (siehe unten). Es ist jeweils eine Leistung offen. Darunter führt «… anfragen» direkt zur Anfrage mit vorgewählter Leistung, «Materialbeispiel ansehen» zur Materialansicht. Auf breiten Bildschirmen bleiben Überschrift und Logo beim Aufklappen ruhig stehen.
   - Laptop und Tablet (ab 720 px Breite und 500 px Höhe, also auch Tablets hochkant): zwei Spalten, das Logo sitzt wie eingeprägt in einer runden Vertiefung und steht trotzdem erhaben darin (Schattenkante oben links, Lichtkante unten rechts, Schlagschatten des Logos).
   - Handy: einspaltig wie bisher, auch quer, ohne Vertiefung.
2. **«Was braucht Ihr Projekt?»:** Drei wählbare Leistungen (Tab-Liste: Pfeiltasten, Pos1 und Ende) und eine grosse Materialansicht mit der Kennzeichnung «Materialbeispiel».
   - Rückbau: Ein abgegrenztes Betonsegment löst sich aus der Fläche und gibt die Öffnung frei.
   - Diamanttechnik: Eine diagonale Schnittlinie läuft durch den Beton, die Kanten gehen wenige Pixel auseinander.
   - Betonkosmetik: Vorher-Nachher-Regler über dieselbe Betonprobe (Ziehen, Tippen, Pfeiltasten, Bild auf/ab, Pos1, Ende). Senkrechtes Wischen scrollt weiterhin die Seite. Mit Tastaturfokus steht der Griff an den Enden 6 px weiter innen, damit der Fokusrahmen ganz sichtbar bleibt.
   - Unter der Materialansicht stehen dieselben Unterkategorien wie im Einstieg.
   - Der Button «… anfragen» übernimmt die Leistung in die Anfrage und springt dorthin.
3. **Montage & Renovation:** kurzer Abschnitt nach «Was braucht Ihr Projekt?» mit der Überschrift «Ausserdem». Ein Satz, die sechs Arbeiten aus der rechten Spalte des Flyers mit eigenen Symbolen und Kurzbeschreibungen, ein Materialbeispiel und der Button «Montage & Renovation anfragen», der die Leistung in die Anfrage übernimmt.
   - Materialbeispiel: eine alte Innenwand. Löcher und Riss werden gespachtelt, die Farbrolle streicht die Wand von links frisch, danach erscheinen Regal und Bild. Die Szene spielt einmal, sobald sie gut zur Hälfte sichtbar ist; der Knopf unten rechts spielt sie erneut. Bei «Bewegung reduzieren» und ohne JavaScript steht direkt das fertige Bild.
   - Am Desktop steht das Materialbeispiel links und bleibt beim Scrollen stehen, Text und Arbeiten (zwei Spalten) stehen rechts.
4. **Vorbereitet, noch verborgen:** «Aus der Praxis.» mit drei Plätzen für echte Fotos (Rückbau, Diamanttechnik, Betonkosmetik) nach Montage & Renovation und «Von der Anfrage bis zur Ausführung.» mit drei Schritten als Entwurf. Beide erscheinen nur in der Entwurfsansicht (siehe «Platzhalter und Entwurfsansicht»).
5. **Anfrage:** Leistung (Mehrfachauswahl), Projektort (Hinweis im Feld: «PLZ und Ort»), kurze Beschreibung, Name sowie Telefon oder E-Mail (eines von beiden genügt). Fehler stehen direkt beim Feld und sind mit ihm verknüpft (`aria-describedby`, `aria-invalid`); beim Absenden springt der Fokus zum ersten fehlerhaften Feld, ebenso bei einer Meldung des Servers oder zu grossen Fotos. Liegt das Feld samt Bezeichnung und Meldung ganz im Fenster, bleibt die Seite stehen, auch wenn dabei Meldungen erscheinen; oben zählt dabei erst der Abstand aus `scroll-padding-top` (Höhe der Kopfzeile und 16 px). Liegt das Feld näher an der Kopfzeile, rückt die Seite darum um höchstens rund 15 px nach. Sonst holt sie es ganz unter die Kopfzeile, auch wenn der Fokus inzwischen in der Kopfzeile lag; bei der Meldung «Bitte geben Sie eine Telefonnummer oder eine E-Mail-Adresse an.» die ganze Gruppe «Ihre Kontaktangaben». Ist der Block dafür zu hoch (etwa das Fotofeld mit vielen Fotos auf einem kleinen Handy), rückt die Seite weiter, bis auch die Meldung zu sehen ist, aber nur so weit, dass das Eingabefeld ganz unter der Kopfzeile bleibt. In einem sehr niedrigen Fenster (etwa am Handy quer, wenn Fotos gewählt sind) bleibt die Meldung darum ganz oder teilweise unter dem Fenster. Läuft beim Absenden noch ein Scrollen (etwa nach Bild ab) und schiebt es das Feld wieder aus dem Bild, rückt die Seite nach denselben Regeln nach, sobald sie 0,15 s lang stillsteht. Das gilt höchstens 1,2 s lang und nur, solange der Fokus auf dem Feld bleibt und niemand eine Taste drückt, klickt, tippt, das Mausrad dreht oder die Fenstergrösse ändert. Das Formular kennt zwei Wege:
   - **E-Mail-Entwurf (Standard):** «Anfrage im E-Mail-Programm öffnen» erstellt einen vorausgefüllten Entwurf an concretoswiss@gmail.com, den die Besucherin oder der Besucher selbst sendet. Die Website überträgt dabei nichts. Falls sich kein Programm öffnet, lässt sich der Entwurf erneut öffnen oder als Text kopieren. Die Adresse steht zusätzlich sichtbar daneben und lässt sich kopieren.
   - **Versand über die Website (vorbereitet, ausgeschaltet):** Ist `anfrage.php` eingerichtet und eingeschaltet, gehen die Angaben direkt an concretoswiss@gmail.com, auf Wunsch mit bis zu 5 Fotos (je höchstens 8 MB, zusammen 15 MB). Die Grenzen meldet `anfrage.php` beim Laden der Seite; lassen die Einstellungen des Servers weniger zu, gelten deren Werte, und der Hinweis beim Fotofeld nennt die Zahl (etwa «Bis 3 Fotos»). Nimmt der Server gar keine Dateien an oder lässt er weniger als 1 MB pro Foto oder insgesamt zu, fehlt das Fotofeld, und das Formular bittet, Fotos separat per E-Mail an concretoswiss@gmail.com zu senden. Der Browser verkleinert die Fotos vorher (längste Seite 2000 px, JPEG) und lässt dabei Zusatzdaten wie den Aufnahmeort weg. Kann er ein Foto nicht lesen (etwa HEIC in manchen Browsern), geht das Original mit, sofern es die Grenzen einhält. Klappt der Versand nicht, bietet das Formular den E-Mail-Entwurf als Ersatzweg an; der Kasten nennt die Adresse dabei nur einmal. Meldet der Server einen Fehler bei einem Feld (Status 422, bei zu grossen Fotos 413), steht die Meldung beim Feld und bleibt dort, bis der Wert geändert ist; unverändert erneut senden geht nicht an den Server. Dasselbe gilt für «Ein Foto ist zu gross …», wenn der Browser ein Foto nicht unter die Grenze pro Foto bringt, und für «Die Fotos sind zusammen zu gross …», wenn die verkleinerten Fotos zusammen über der Gesamtgrenze liegen (dieselben Texte wie in `anfrage.php`): Die Meldung bleibt bis zur nächsten Fotoauswahl. Als neue Fotoauswahl zählt jedes Öffnen des Dateidialogs, auch wenn dieselben Fotos gewählt werden; danach gilt auch eine Meldung des Servers zu den Fotos nicht mehr als Sperre. Fehlen Fotos («Die Fotos sind nicht vollständig angekommen. …») oder wurde eines nicht vollständig übertragen («Ein Foto wurde nicht vollständig übertragen. …»), nennt die Meldung beide Wege: die Fotos noch einmal auswählen und die Anfrage erneut senden oder per E-Mail an concretoswiss@gmail.com. Jede neue Absendung blendet zuerst Dank und Fehlerkasten der vorherigen aus. Einrichtung: `docs/LIVEGANG.md`, «Formular-Versand über die Website einschalten».
   - **Welcher Weg gilt,** entscheidet die Seite beim Laden: Das Formular nennt sein Skript im Attribut `data-anfrage="anfrage.php"` und fragt dort nach (`anfrage.php?status=1`). Nur wenn die Antwort «aktiv» lautet, erscheinen das Foto-Feld und «Anfrage senden». Ohne das Attribut fragt die Seite gar nicht erst nach, etwa auf einem Webspace ohne PHP. Direkt vom Computer geöffnet (`file://`) gilt immer der E-Mail-Entwurf.
   - **Schutz vor Spam:** Ein für Menschen unsichtbares Feld (`#website`) hält einfache Spam-Programme ab. Beim Versand über die Website misst der Browser zudem, wie lange die Seite schon offen ist (Feld `dauer`, in Millisekunden, unabhängig von der Uhr des Geräts), und sendet frühestens nach 3,2 Sekunden; bis dahin steht auf dem Knopf «Wird gesendet …». Kommt eine Anfrage nach weniger als 3 Sekunden an, sendet `anfrage.php` nichts und antwortet mit einer Meldung, die das Formular mit dem E-Mail-Entwurf als Ersatzweg anzeigt; die Angaben bleiben stehen. Am Feld `fotos_anzahl` erkennt `anfrage.php`, ob alle Fotos angekommen sind.
6. **Ohne JavaScript** lassen sich die Leistungen im Einstieg trotzdem aufklappen (HTML-Element `details`), alle drei Leistungsbeschreibungen sind sichtbar und das Logo erscheint fertig. Die drei Leistungsbereiche stehen dann untereinander, jeder mit Nummer und Namen beschriftet. Das Anfrageformular ist ausgeblendet, auch wenn nur `main.js` nicht startet oder die Einrichtung des Formulars abbricht (Punkt 7); an seiner Stelle steht ein kurzer Hinweis mit der E-Mail-Adresse als Link. Eine Formularaktion `mailto:` als Ersatzweg gibt es bewusst nicht: Unter https gilt sie als unsicher (gemischte Inhalte, «Mixed Content»), und Lighthouse wertet das bei Best Practices ab.
7. **Wenn nur `main.js` fehlt:** Manche Vorschau-Umgebungen führen Skripte im Kopf der Seite aus, sperren aber die Datei `main.js`. Ein kleines Skript im Kopf jeder Seite prüft deshalb, sobald das Dokument geladen ist (`DOMContentLoaded`), ob `main.js` gestartet ist (Klasse `js-ready`). Fehlt sie, zeigt die Seite die Fassung ohne JavaScript, statt halb aufgebaut stehen zu bleiben. Hängt `main.js`, wartet der Browser mit diesem Ereignis; für den Einstieg greift dann das Sicherheitsnetz (siehe «Logoanimation»). `main.js` startet ausserdem jeden Teil (Menü, Einstieg, Leistungen, Anfrage, Szenen, Referenzen, Platzhalter) einzeln: Ein Fehler in einem Teil hält die anderen nicht auf. Bricht die Einrichtung des Anfrageformulars ab, setzt `main.js` die Klasse `anfrage-gestoert`: Statt des Formulars steht dann wie ohne JavaScript der Hinweis mit der E-Mail-Adresse. Bis `main.js` das Formular eingerichtet hat, ist der Absendeknopf ein gewöhnlicher Knopf (`type="button"`): Klick und Enter senden nichts, und die Eingaben bleiben stehen. Solange `main.js` lädt, wirkt der Knopf wartend (blasser, wartender Mauszeiger).

### Leistungen und Unterkategorien

Die Unterkategorien der drei Leistungen stammen aus der linken Spalte des Flyers.

| Leistung | Unterkategorien |
| --- | --- |
| Rückbau | Rückbau & Demontage |
| Diamanttechnik | Kernbohrungen, Betontrennen, Schlitzarbeiten |
| Betonkosmetik | Betonkosmetik, Betonsanierung, Schleifen & Bearbeiten |

Die rechte Spalte des Flyers, «Montage & Renovation», steht als eigener Abschnitt auf der Startseite (nach «Was braucht Ihr Projekt?») und als vierte Leistung auf der Seite Dienstleistungen. Im Einstieg und bei «Was braucht Ihr Projekt?» bleibt es bei den drei Leistungen aus der Bio.

| Montage & Renovation | Kurzbeschreibung aus dem Flyer |
| --- | --- |
| Montagearbeiten | Schränke, Regale, Möbel, TV-Halterungen |
| Kleininstallationen | Vorhangschienen, Garderoben, Bilder u.v.m. |
| Malerarbeiten | Innenanstriche, Wände, Decken, Türen |
| Spachtelarbeiten | Löcher, Risse, Unebenheiten ausbessern |
| Renovationsarbeiten | Räume, Wohnungen, Gewerbeflächen |
| Demontagen | Küchen, Möbel, Einbauten und mehr |

Die Zuordnung zu den drei Leistungen steht an drei Stellen: in `index.html` in der Liste im Einstieg (`hero__sublist`) und in den Leistungsbereichen (`panel__list`) sowie in `dienstleistungen.html` (`svc-items`). Die sechs Arbeiten von Montage & Renovation stehen in beiden Dateien im Abschnitt `#montage`.

## Seite Dienstleistungen

- **Oben:** «Präzision am Beton.» (Leitsatz des Flyers), kurze Einleitung und eine Übersicht mit Sprung zum jeweiligen Abschnitt: die drei Kernleistungen mit 01 bis 03, Montage & Renovation mit «+» als Ergänzung. Im Abschnitt selbst steht über Montage & Renovation «Ausserdem».
- **Je Leistung ein Abschnitt** (`#rueckbau`, `#diamanttechnik`, `#betonkosmetik`, `#montage`): Titel, Materialbeispiel, «Passt, wenn …», die Unterkategorien mit eigenen Symbolen und den Kurzbeschreibungen aus dem Flyer, «Hilfreich für Ihre Anfrage» und der Button «… anfragen», der die Anfrage auf der Startseite mit vorgewählter Leistung öffnet.
- **Materialbeispiele:** dieselben Szenen wie auf der Startseite, für Montage & Renovation die Wand aus dem Abschnitt der Startseite. Jede spielt einmal, sobald sie gut zur Hälfte sichtbar ist; der Knopf unten rechts spielt sie erneut. Bei «Bewegung reduzieren» steht direkt der Endzustand.
- Am Desktop stehen Text und Materialbeispiel nebeneinander, abwechselnd links und rechts; das Materialbeispiel bleibt beim Scrollen stehen.
- **Vorbereitet, noch verborgen:** Im Abschnitt Rückbau ein Hinweis zu Gebäuden mit Baujahr vor 1990 (mögliche Schadstoffe wie Asbest, Bitte um das Baujahr in der Anfrage). Er ist ein Vorschlag und erscheint erst, wenn der Betrieb ihn bestätigt (siehe «Platzhalter und Entwurfsansicht»). Er nennt bewusst keine Zertifikate, Logos oder Zusicherungen.
- **Unten:** «Wenige Angaben genügen.» mit dem Button zur Anfrage und der E-Mail-Adresse zum Kopieren.

## Seite Referenzen

Die Seite enthält bewusst noch keine Projekte, weil keine bestätigten vorliegen. Sie zeigt stattdessen «Projektbeispiele folgen.» und einen Link zur Seite Dienstleistungen. Sobald das erste Projekt eingetragen ist, verschwindet dieser Hinweis von selbst, ebenso der Satz «Die ersten Beispiele folgen.» in der Einleitung.

In der Entwurfsansicht stehen zusätzlich zwei Musterkarten, eine mit Foto und eine mit Vorher-Nachher-Regler. Sie zeigen, wie ein Projekt erscheint. Sie stehen in einem `<template>` und kommen in der Ansicht der Live-Website gar nicht ins Dokument; unter concretoswiss.ch erscheinen sie nur mit `?platzhalter` in der Adresse (siehe «Platzhalter und Entwurfsansicht»).

- Die Zahl der Projekte pro Leistung zählt das Skript selbst. Der Filter erscheint, sobald mindestens zwei Leistungen vertreten sind.
- Ein Klick auf ein Bild öffnet die Bildansicht (ausser bei Vorher-Nachher-Karten: Dort setzt ein Klick den Regler): alle Bilder des Projekts, blättern mit Pfeilen, Pfeiltasten oder Wischen, schliessen mit Escape, dem Knopf oder Tippen neben das Bild.
- Die Bilder sind mit `loading="lazy"` ausgezeichnet (so gibt sie Werkzeug 08 aus); wann der Browser sie lädt, entscheidet er selbst. Chromium fragt sie je nach Verbindung schon weit vor dem sichtbaren Bereich an. Die oberste Reihe, die gleich zu sehen ist, stellt das Skript auf sofortiges Laden (`loading="eager"`): am Handy eine Karte, ab 720 px zwei, ab 1100 px drei, bei einem Filter aus der Adresse die ersten sichtbaren. Das ist Vorsorge für Browser, die verzögerte Bilder erst kurz vor dem sichtbaren Bereich anfragen; in Chromium brachte es lokal keinen messbaren Vorsprung.

### Referenzen ergänzen

Nur echte, ausgeführte Projekte eintragen, mit Einverständnis der Auftraggeberin oder des Auftraggebers für Bilder und Ortsangabe. Jedes Projekt hat einen eigenen Bildordner mit einem kurzen Namen aus Kleinbuchstaben, Ziffern und Bindestrichen. Alle Bilder sind 4:3 und WebP, je in zwei Grössen:

| Datei | Inhalt |
| --- | --- |
| `assets/img/referenzen/<projekt>/01-800.webp`, `01-1600.webp` | erstes Bild, 800 × 600 und 1600 × 1200 px; weitere Bilder `02-…`, `03-…` |
| `assets/img/referenzen/<projekt>/vorher-800.webp`, `nachher-800.webp` (und `-1600`) | Vorher-Nachher-Vergleich, zwei Fotos mit gleichem Ausschnitt |

Am einfachsten erledigt das `tools/08_referenzbilder.py`: Es dreht die Fotos nach der Kameralage, schneidet sie auf 4:3 zu, entfernt alle Metadaten (auch den Aufnahmeort), speichert beide Grössen und gibt die fertige Karte aus. Vorhandene Bilder ersetzt es nur mit `--ueberschreiben`. Beispiel mit zwei Fotos:

```bash
python3 tools/08_referenzbilder.py --projekt kernbohrung-decke --titel "Titel des Projekts" --ort "Ort" --leistung diamanttechnik --alt "Was Bild 1 zeigt" --alt "Was Bild 2 zeigt" foto-1.jpg foto-2.jpg
```

Vorher-Nachher-Vergleich:

```bash
python3 tools/08_referenzbilder.py --projekt betonflaeche-ausbesserung --titel "Titel des Projekts" --ort "Ort" --leistung betonkosmetik --alt "Was beide Bilder zeigen" --vorher vorher.jpg --nachher nachher.jpg
```

Weitere Angaben: `--jahr` (nur wenn bekannt), `--text` (ein bis zwei Sätze), `--kein-zuschnitt` (ganzes Foto auf dunklem Grund). Das Werkzeug braucht Pillow (`python3 -m pip install Pillow`). Die ausgegebene Karte kommt als erster Eintrag in die Liste `<ul class="refs__grid" data-refs-grid>` in `referenzen.html`, direkt nach dem Kommentar «Projekte hier einfügen …» (das neueste Projekt zuoberst), so wie es Werkzeug 08 beschreibt. Von Hand sieht eine Karte so aus:

```html
<li class="ref" data-leistung="diamanttechnik">
  <article class="ref__card">
    <a class="ref__media" href="assets/img/referenzen/kernbohrung-decke/01-1600.webp" data-ref-bild>
      <img src="assets/img/referenzen/kernbohrung-decke/01-800.webp"
           srcset="assets/img/referenzen/kernbohrung-decke/01-800.webp 800w, assets/img/referenzen/kernbohrung-decke/01-1600.webp 1600w"
           sizes="(min-width: 1100px) 360px, (min-width: 720px) 50vw, 100vw"
           width="800" height="600" alt="Kernbohrung durch eine Betondecke" loading="lazy" decoding="async">
      <span class="ref__more">3 Bilder</span>
      <span class="ref__zoom" aria-hidden="true"><svg><use href="#i-zoom"/></svg></span>
    </a>
    <a href="assets/img/referenzen/kernbohrung-decke/02-1600.webp" data-ref-bild data-bildtext="Bohrkern nach dem Ausbau" hidden></a>
    <a href="assets/img/referenzen/kernbohrung-decke/03-1600.webp" data-ref-bild data-bildtext="Fertige Öffnung" hidden></a>
    <div class="ref__body">
      <p class="ref__tags"><span class="ref__tag">Diamanttechnik</span> <span class="ref__sub">Kernbohrungen</span></p>
      <h3 class="ref__title">Kurzer Titel des Projekts</h3>
      <p class="ref__meta">Ort, Jahr</p>
      <p class="ref__text">Ein bis zwei Sätze zur Aufgabe und zur Ausführung.</p>
    </div>
  </article>
</li>
```

- `data-leistung`: `rueckbau`, `diamanttechnik`, `betonkosmetik` oder `montage`; mehrere mit Leerzeichen getrennt, zum Beispiel `"diamanttechnik betonkosmetik"`.
- `alt` beschreibt, was auf dem Bild zu sehen ist. Weitere Bilder sind die verborgenen Links darunter, `data-bildtext` ist ihre Bildunterschrift. Ohne weitere Bilder entfallen diese Links und «3 Bilder».
- Am Handy steht eine Spalte, ab 720 px zwei, ab 1100 px drei.
- Eine Vorher-Nachher-Karte nutzt denselben Regler wie die Materialansicht der Startseite (Ziehen, Tippen, Pfeiltasten, Pos1, Ende). Ihr Aufbau steht in der zweiten Musterkarte im `<template>` von `referenzen.html`; `tools/08_referenzbilder.py` gibt sie fertig aus.
- Wer eine Karte aus einer der beiden Musterkarten im `<template>` abschreibt, setzt sie wie oben beschrieben vor das `<template>` und entfernt `data-platzhalter="referenz-muster"` und `hidden`. Bleiben beide stehen, fehlt das Projekt auf der Website. Bleibt nur `hidden` stehen, erscheint die Karte nur mit JavaScript; bleibt nur `data-platzhalter` stehen, erscheint sie, aber «Projektbeispiele folgen.» und «Die ersten Beispiele folgen.» bleiben daneben stehen. Eine Karte ohne `data-platzhalter` im `<template>` der Musterkarten und jede Karte in einem anderen `<template>` erscheinen nie auf der Live-Website. `tools/pruefen.py` meldet jeden dieser Fälle als FEHLER.
- Beim ersten Projekt den Satz «Erste Projektbeispiele folgen.» aus `description` und `og:description` im Kopf von `referenzen.html` streichen.

## Seite Wer wir sind

Die Seite verwendet nur bestätigte Angaben. Der Standort (6222 Gunzwil) stammt aus der Adresse für das Impressum. Wofür T und G stehen, seit wann es die Firma gibt und in welcher Region sie arbeitet, ist nicht bestätigt und deshalb nicht angegeben. Für das Einsatzgebiet (Zeile im Steckbrief) und für drei Fotos «Bei der Arbeit.» (Team, Gerät, Baustelle) sind verborgene Plätze vorbereitet.

- **Oben:** «Präzision im Handwerk.» aus der Bio, ein Satz zu den Arbeiten aus Bio und Flyer und ein Steckbrief: Firma, Standort, Leitsatz «Beton ist unser Element.», Arbeiten (Links zu den vier Leistungen auf der Seite Dienstleistungen), E-Mail und Instagram. Unter 360 px Breite (bei grösserer Grundschrift auch breiter) steht die Bezeichnung über dem Wert. Mitten im Wort bricht ein Wert dann nur noch um, wenn ein einzelnes Wort breiter ist als die Zeile, etwa bei 200 % Grundschrift und 320 px.
- **Worauf wir achten:** vier Karten, deren Sätze die Kurzbeschreibungen des Flyers wörtlich aufnehmen: Kernbohrungen «präzise, sauber und massgenau», Rückbau & Demontage «kontrolliert, sicher und effizient», Betontrennen «erschütterungsarm», Schleifen & Bearbeiten «ebene, saubere und strapazierfähige Oberflächen». Unter jeder Karte steht die Leistung, aus der der Satz stammt. Am Handy eine Spalte, ab 640 px zwei, ab 1100 px vier, bei grösserer Grundschrift erst in breiteren Fenstern (bei 24 px ab 960 und 1650 px).
- **Unser Zeichen:** das Emblem mit einer kurzen Beschreibung (Diamantbohrkrone, G und T mit schrägem Schnitt, darunter CONCRETO SWISS). Beim Darüberfahren mit der Maus und beim Antippen dreht sich die Bohrkrone wie im Einstieg der Startseite (siehe «Drehung beim Darüberfahren und Antippen»). Der Hinweis darunter nennt am Handy und Tablet das Antippen, mit Maus das Darüberfahren. Er erscheint nur mit JavaScript und ohne «Bewegung reduzieren».
- **Unten:** «Wenige Angaben genügen.» wie auf den anderen Unterseiten.

### Angaben ergänzen

Sobald weitere Angaben bestätigt sind, kommen sie als Zeilen in den Steckbrief (`<dl class="profile__list">` in `wer-wir-sind.html`), zum Beispiel:

```html
<div class="profile__row">
  <dt>Gründung</dt>
  <dd>Jahr</dd>
</div>
```

Für ein Team mit Namen, Rollen und Fotos eignet sich ein eigener Abschnitt nach «Worauf wir achten». Fotos nur mit Einverständnis der abgebildeten Personen verwenden.

## Platzhalter und Entwurfsansicht

Was der Betrieb noch liefern oder bestätigen muss, ist im Quelltext schon vorbereitet, aber verborgen: als Element mit `data-platzhalter="…"` und `hidden`. Auf der Website bleibt alles verborgen, unter concretoswiss.ch wie unter jeder anderen Adresse im Internet; Besucherinnen und Besucher sehen keine leeren Stellen.

**Entwurfsansicht:** Nur lokal, also direkt vom Computer geöffnet oder über eine Adresse des eigenen Rechners (`localhost`, Namen auf `.localhost`, `127.x.x.x`, `[::1]`), erscheinen die Platzhalter gestrichelt umrandet und beschriftet, zum Beispiel «Platzhalter: Telefonnummer». Jede andere Adresse zeigt die Ansicht der Live-Website, auch eine Vorschauadresse des Hosters, `0.0.0.0` und `[::]`. Mit `?platzhalter` in der Adresse erscheinen die Platzhalter überall, mit `?platzhalter=0` sind sie überall aus. So lässt sich lokal die Ansicht der Live-Website prüfen, zum Beispiel `http://127.0.0.1:8000/?platzhalter=0`, und auf dem Server die Entwurfsansicht, zum Beispiel `https://concretoswiss.ch/?platzhalter`. Die Beschriftungen verdecken den Platzhalter selbst nicht: Über Absätzen stehen sie über der ersten Zeile, bei den Musterkarten der Referenzen über der Karte, bei der Leiste am Handy über der Leiste. Am Handy können sie dabei Text darüber verdecken, etwa die Beschriftung der Leiste den Inhalt knapp über der Leiste. Das betrifft nur die Entwurfsansicht; die Ansicht der Live-Website ändert sich dadurch nicht. Die Platzhalter erscheinen erst, wenn `main.js` läuft. Zeichnet der Browser die Seite schon vorher, rücken ab 1024 px Fensterbreite (bei 16 px Grundschrift) die Links der Kopfzeile dabei einmal nach links, weil der Platz für die Telefonnummer dazukommt (in Lighthouse eine Verschiebung von 0,0035). In der Ansicht der Live-Website gibt es diesen Sprung nicht.

| `data-platzhalter` | Wo | Beschriftung | Freischalten |
| --- | --- | --- | --- |
| `telefon` | Kopfzeile (ab 1024 px, bei 16 px Grundschrift), Menü, Fusszeile und Leiste am Handy auf allen Seiten samt Fehlerseite; Startseite bei der Anfrage; Abschluss «Wenige Angaben genügen.» auf Dienstleistungen, Referenzen und Wer wir sind; Steckbrief Wer wir sind; Impressum (Kontakt); Datenschutz Abschnitt 5 | Platzhalter: Telefonnummer | `tools/kontakt_eintragen.py` |
| `whatsapp` | Menü und Fusszeile auf allen Seiten samt Fehlerseite; Startseite bei der Anfrage; Impressum (Links auf andere Websites); Datenschutz Abschnitte 5 und 9 | Platzhalter: WhatsApp (optional) | `tools/kontakt_eintragen.py` |
| `einsatzgebiet` | Startseite bei der Anfrage, Steckbrief Wer wir sind | Platzhalter: Einsatzgebiet | von Hand, siehe unten |
| `ablauf` | Startseite, «Von der Anfrage bis zur Ausführung.» | Entwurf: vom Inhaber bestätigen | Text prüfen, dann freischalten |
| `foto` | Startseite «Aus der Praxis.», Wer wir sind «Bei der Arbeit.» | Platzhalter: echtes Foto | siehe «Echte Fotos einsetzen» |
| `referenz-muster` | Referenzen, zwei Musterkarten | Muster: so erscheint ein Projekt | nie: nur Vorlage, siehe «Referenzen ergänzen» |
| `schadstoff-hinweis` | Dienstleistungen, Rückbau | Vorschlag: vom Inhaber bestätigen | bestätigen und freischalten oder Block löschen |

**Freischalten** heisst: Inhalt eintragen und beim Element `data-platzhalter="…"` und `hidden` entfernen. Ausnahme WhatsApp: Dort `data-platzhalter="whatsapp"` in `data-kontakt-inhalt="whatsapp"` umbenennen, statt es zu löschen (so macht es auch `tools/kontakt_eintragen.py`). An dieser Kennung findet das Werkzeug die WhatsApp-Stellen wieder, falls WhatsApp später wegfällt. Sie gehört nur an WhatsApp-Stellen: Trägt ein Platz einer anderen Art (etwa `telefon`) sie, meldet das Werkzeug eine Warnung und lässt den Platz unverändert; er wird weder freigeschaltet noch entfernt. `python3 tools/pruefen.py` listet alle Plätze, die noch offen sind, und meldet als Fehler, was nach dem Freischalten noch nach Platzhalter aussieht (etwa «Foto folgt» oder «Orte und Regionen folgen»).

### Telefon und WhatsApp eintragen

`tools/kontakt_eintragen.py` trägt die Nummern auf allen Seiten ein: Links (`tel:` und `https://wa.me/…`, WhatsApp-Links wie die Instagram-Links mit `rel="noreferrer"`), sichtbarer Text, Freischalten der Plätze und `telephone` in den Firmendaten (JSON-LD) der Startseite. Ohne `--schreiben` zeigt es nur, was es ändern würde. Zuerst als Probelauf:

```bash
python3 tools/kontakt_eintragen.py --telefon "NUMMER"
```

Stimmt die Vorschau, denselben Befehl mit `--schreiben` wiederholen. `--telefon` allein lässt die WhatsApp-Plätze verborgen und vorbereitet; so bleibt WhatsApp offen, bis es entschieden ist. Wird WhatsApp genutzt, `--whatsapp "NUMMER"` oder `--whatsapp-wie-telefon` anhängen. Mit WhatsApp erscheinen auch die Sätze dazu in Impressum und Datenschutzerklärung, dort mit einem roten Prüfvermerk (Abschnitt 9). Er muss vor dem Hochladen von einer Fachperson ergänzt werden. Dabei nur den Text des Absatzes ersetzen und `data-kontakt-inhalt="whatsapp"` am Absatz stehen lassen. `python3 tools/pruefen.py --livegang` meldet einen Fehler, solange eine Seite WhatsApp ohne gültigen Link nennt oder die Datenschutzerklärung WhatsApp nicht erwähnt.

Wird WhatsApp nicht genutzt oder fällt es später weg: `python3 tools/kontakt_eintragen.py --ohne-whatsapp`, zuerst als Probelauf, dann mit `--schreiben`. Es entfernt alle WhatsApp-Stellen samt den Absätzen in Impressum und Datenschutzerklärung. Freigeschaltete Stellen nennt es mit Datei und Zeile, Platzhalter mit ihrer Anzahl je Seite; die Zeilen zeigt der Diff des Probelaufs. **Das Entfernen ist endgültig:** Das Werkzeug kann die Stellen nicht wieder anlegen. Ein späteres `--whatsapp` oder `--whatsapp-wie-telefon` bricht mit Exit-Code 2 ab und schreibt nichts, auch nicht die Telefonnummer. Zurück kommen die Stellen nur aus der Versionsgeschichte, im Ordner der Website: `git log --oneline -- '*.html'` zeigt die Commits, `git restore --source=<Commit davor> -- '*.html'` holt die Seiten im Stand vor dem Lauf zurück. `<Commit davor>` ist der Eintrag unter dem Commit mit dem Lauf `--ohne-whatsapp`. Spätere Änderungen an den Seiten gehen dabei verloren: danach mit `git diff` prüfen und wieder einfügen. Ist der Lauf noch nicht committet: `git restore --source=HEAD --staged --worktree -- '*.html'`; das verwirft auch alle anderen nicht committeten Änderungen an den Seiten.

**Nach jedem Lauf mit `--schreiben`,** ob mit `--telefon`, `--whatsapp`, `--whatsapp-wie-telefon` oder `--ohne-whatsapp`: in `datenschutz.html` das Datum bei «Stand» und in `sitemap.xml` `lastmod` der geänderten Seiten nachführen (`404.html` steht nicht in der Sitemap). Die geänderten Dateien nennt das Werkzeug am Schluss; hat sich die Datenschutzerklärung geändert, erinnert es an den Stand. Die Sitemap ändert es nicht.

Stellen ohne Kennung (von Hand eingefügt oder mit einer älteren Version des Werkzeugs freigeschaltet) entfernt `--ohne-whatsapp` nicht. Es nennt sie als Warnung zum Entfernen von Hand, auch verborgene (in `<template>`, unter `hidden`, in einem Platzhalter einer anderen Art oder in `<input type="hidden">`), diese mit dem Vermerk «(verborgen)», denn Skripte oder eine spätere Freischaltung können sie einblenden. Im Probelauf gelten die Zeilen dieser Warnungen für die Seite nach dem Schreiben. `tools/pruefen.py` bewertet dagegen nur sichtbare Stellen. Für gültiges HTML erkennen beide Werkzeuge WhatsApp nach denselben Regeln: in jeder Gross- und Kleinschreibung, mit Leerraum oder Bindestrich zwischen «Whats» und «App», mit Zeichenreferenzen (auch doppelt kodiert), unsichtbaren Zeichen und vollbreiten Buchstaben, über Inline-Tags hinweg, nicht aber über eine Blockgrenze (`<p>Whats</p><p>App</p>`), dazu Links auf `wa.me`. Ausnahme: %-kodierte Adressen (etwa `w%61.me`) findet nur `kontakt_eintragen.py`. Bei fehlerhaftem HTML (fehlende oder verirrte Endtags) können die Werkzeuge voneinander und vom Browser abweichen.

### Einsatzgebiet, Ablauf und Hinweis zu älteren Gebäuden

- **Einsatzgebiet:** In `index.html` (bei der Anfrage, `p.request__gebiet`) und in `wer-wir-sind.html` (Steckbrief) den Text im Element mit `data-einsatzgebiet` ersetzen («Orte und Regionen folgen»), dann freischalten. Bleibt der Platzhaltertext stehen, meldet `tools/pruefen.py` einen Fehler. In den Firmendaten der Startseite `areaServed` ergänzen; der Kommentar über dem JSON-LD-Block zeigt, wo.
- **Ablauf:** Die drei Schritte (Anfrage, Abklärung und Offerte, Ausführung) sind ein Entwurf. Texte mit dem Betrieb abgleichen, dann freischalten.
- **Hinweis zu älteren Gebäuden:** in `dienstleistungen.html` im Abschnitt Rückbau (`div.svc-hinweis`). Bestätigen und freischalten oder den Block löschen.

### Echte Fotos einsetzen

Plätze für echte Fotos gibt es auf der Startseite («Aus der Praxis.»: Rückbau, Diamanttechnik, Betonkosmetik) und auf der Seite Wer wir sind («Bei der Arbeit.»: Team, Gerät, Baustelle). Jeder Platz nennt seinen Dateipfad, zum Beispiel `assets/img/fotos/rueckbau-800.webp`. Fotos von Personen nur mit deren Einverständnis verwenden, Fotos von Baustellen nur mit dem der Auftraggeber.

1. Je Foto die zwei WebP-Dateien im Format 4:3 erstellen: `<name>-800.webp` (800 × 600 px) und `<name>-1600.webp` (1600 × 1200 px), ohne Metadaten. Das erledigt `tools/09_fotoplatz.py` (braucht Pillow) mit derselben Bildbearbeitung wie bei den Referenzen. Als Name gilt der Name im Pfad des Platzes (`rueckbau`, `diamanttechnik`, `betonkosmetik`, `team`, `geraet`, `baustelle`); der ganze Pfad geht auch:

   ```bash
   python3 tools/09_fotoplatz.py rueckbau foto.jpg --alt "Was auf dem Foto zu sehen ist"
   ```

   Das Werkzeug nennt die Seite und die Zeile des Platzes und gibt das fertige `<img>` aus. Vorhandene Bilder ersetzt es nur mit `--ueberschreiben`; mit `--kein-zuschnitt` bleibt das ganze Foto sichtbar, auf dunklem Grund.
2. Im Platz den Rahmen `<div class="fotoplatz__rahmen">…</div>` durch das Bild ersetzen und die Bildunterschrift (`figcaption`) anpassen. So sieht das `<img>` aus:

   ```html
   <img src="assets/img/fotos/rueckbau-800.webp"
        srcset="assets/img/fotos/rueckbau-800.webp 800w, assets/img/fotos/rueckbau-1600.webp 1600w"
        sizes="(min-width: 1280px) 386px, (min-width: 720px) 31vw, 100vw"
        width="800" height="600" alt="Was auf dem Foto zu sehen ist" loading="lazy" decoding="async">
   ```

3. Sind die Fotos eines Abschnitts eingesetzt, beim Abschnitt (`section` mit `data-platzhalter="foto"`) `data-platzhalter` und `hidden` entfernen. Plätze ohne Foto vorher löschen (das ganze `li`). Bleibt ein leerer Rahmen stehen, meldet `tools/pruefen.py` einen Fehler.

## Impressum und Datenschutzerklärung

Beide Seiten haben Kopfzeile, Menü und Fusszeile wie die anderen Unterseiten. In der Fusszeile ist die jeweils aktuelle Seite markiert.

- **Impressum** (`impressum.html`): Anbieter (T&G ConcretoSwiss, Inhaber Gennaro Esposito, Hauptstrasse 3, 6222 Gunzwil, Schweiz), Kontakt (E-Mail und Instagram; Telefon vorbereitet), Rechtsform (Einzelunternehmen), Haftung für Inhalte, Links auf andere Websites (Instagram; ein Satz zu WhatsApp vorbereitet), Urheberrecht und Bilder, Verweis auf die Datenschutzerklärung.
- **Datenschutzerklärung** (`datenschutz.html`): oben «Kurz gesagt» und ein Inhaltsverzeichnis, darunter 15 nummerierte Abschnitte: Verantwortlicher, Geltendes Recht, Besuch der Website, Speicher im Browser (keine Cookies), Anfrage per Formular, E-Mail oder Instagram, E-Mail-Dienst von Google, Links zu Instagram, Empfänger, Bekanntgabe ins Ausland, Datensicherheit, keine automatisierten Entscheidungen, Ihre Rechte, Widerspruchsrecht (hervorgehoben), Beschwerde bei einer Aufsichtsbehörde, Änderungen mit Stand.
- **Rechtsgrundlagen:** Geschrieben nach dem Schweizer Datenschutzgesetz (DSG, SR 235.1) und der Datenschutzverordnung (DSV, SR 235.11) sowie, weil die Website auch Besucherinnen und Besucher in der EU erreicht, nach der EU-Datenschutz-Grundverordnung (DSGVO, Art. 3 Abs. 2). Die Informationspflichten nach Art. 19 DSG und Art. 13 DSGVO sind nach bestem Wissen abgedeckt (die Prüfung durch eine Fachperson steht aus, siehe «Rechtliche Prüfung»): Verantwortlicher und Kontakt, Zwecke, Rechtsgrundlagen, Empfänger, Bekanntgabe ins Ausland mit Garantien, Speicherdauer, Rechte, Beschwerderecht, Pflicht zur Angabe von Daten und automatisierte Entscheidungen. Das Impressum folgt Art. 3 Abs. 1 lit. s UWG (Name, Adresse, E-Mail).
- **Was die Website speichert:** keine Cookies und keine Ressourcen von fremden Servern. Nur der Merker `cs-intro-played` im `sessionStorage` hält fest, dass die Logoanimation in dieser Browsersitzung schon lief; er verschwindet mit dem Schliessen des Tabs. Solange der Versand über die Website ausgeschaltet ist, überträgt das Formular nichts; es öffnet einen Entwurf im E-Mail-Programm. Ist er eingeschaltet, gehen die Angaben an `anfrage.php` und von dort per E-Mail an concretoswiss@gmail.com. Für die Begrenzung der Anfragen speichert `anfrage.php` dann einen mit einem geheimen Schlüssel gebildeten Prüfwert der IP-Adresse (bei IPv6 ihres /56-Netzes) mit dem Zeitpunkt, nicht die Adresse selbst. Steht nur `'sperre_pro_stunde'` auf 0 (etwa hinter einem Proxy oder CDN), bildet `anfrage.php` keinen Wert aus der IP-Adresse und speichert nur die Zeitpunkte aller Anfragen; dann in Abschnitt 5 der Datenschutzerklärung den Satz zum Prüfwert und den Satz zum Löschen samt Schlüssel durch die vorbereiteten Sätze ersetzen, sobald die Prüfwerte von vorher gelöscht sind, und den Stand nachführen (`docs/LIVEGANG.md`, «Formular-Versand über die Website einschalten», Schritt 6). Einträge, die älter als eine Stunde sind, löscht jeder Aufruf von `anfrage.php`, auch die Abfrage beim Laden der Startseite. Wird die Liste grösser als 4 MB, beginnt sie neu (Protokoll «Sperrliste zu gross, neu begonnen»); ohne Gesamtgrenze (`'sperre_gesamt_pro_stunde' => 0`) kann das bei sehr vielen Absendern geschehen. Steht in der Konfiguration `'aktiv'` nicht auf true oder sind beide Grenzen 0, löscht der nächste Aufruf die ganze Liste samt Schlüssel und Sperrdatei. Bleibt der Versand nur aus, weil ihm etwas fehlt (etwa das Passwort), bleiben Liste und Schlüssel erhalten; dann verschwinden nur die Einträge, die älter als eine Stunde sind. Beides beschreibt Abschnitt 5 der Datenschutzerklärung. Der Hinweis unter dem Formular verlinkt diesen Abschnitt. Instagram-Links tragen `rel="noreferrer"`.
- **Zwei Platzhalter** sind rot gestrichelt umrandet (Klasse `legal-todo`) und müssen vor der Veröffentlichung ersetzt werden: Name, Sitz und Serverstandort des Hosting-Anbieters (Abschnitt 3) und, falls dessen Server ausserhalb der Schweiz stehen, Land und Garantie (Abschnitt 9). Vorbereitete Texte für den Fall, dass das Hosting bei Infomaniak in der Schweiz liegt, stehen in `docs/LIVEGANG.md`. Danach die Klasse `legal-todo` entfernen und das Datum bei «Stand» anpassen. Ein dritter Vermerk (Abschnitt 9, WhatsApp) ist verborgen und erscheint erst, wenn WhatsApp eingetragen wird.
- **Bei Änderungen** an Datenbearbeitungen (zum Beispiel Statistik, eingebettete Karten oder Videos, ein anderer E-Mail-Dienst) die Datenschutzerklärung vorher ergänzen und den Stand nachführen.

### Domain und Vorschaubild

`concretoswiss.ch` ist als Hauptadresse gesetzt: kanonische Adresse (`link rel="canonical"`) und `og:url` auf jeder Seite, `robots.txt` mit Verweis auf `sitemap.xml`, die alle sechs Seiten aufführt. Geteilte Links zeigen das Vorschaubild `assets/img/og-image.jpg` (1200 × 630 px, Emblem und «Beton ist unser Element.», erzeugt mit `tools/07_vorschaubild.py`). `concretoswiss.com` sollte beim Anbieter dauerhaft (301) auf `concretoswiss.ch` weiterleiten, damit Suchmaschinen nur eine Adresse führen. Ändert sich die Hauptadresse, sind die Angaben im Kopf aller sechs Seiten, `robots.txt`, `sitemap.xml` und die Firmendaten (JSON-LD) der Startseite anzupassen, ausserdem `BASIS_URL` und `EIGENE_HOSTS` in `tools/pruefen.py`, der Text der Anfrage-Mail in `anfrage.php`, Block 3a der `.htaccess` und das Vorschaubild (Domain in `tools/07_vorschaubild.py` ändern, Bild neu erzeugen).

- **Links auf die Startseite** zeigen auf `index.html`, damit die Seiten auch direkt vom Computer funktionieren. Die kanonische Adresse der Startseite ist trotzdem `https://concretoswiss.ch/`, und `.htaccess` leitet `/index.html` dauerhaft (301) auf `/` um. So führen Suchmaschinen nur eine Adresse; der Umweg kostet beim Klick auf das Logo eine Weiterleitung.
- **Firmendaten für Suchmaschinen:** Die Startseite enthält einen JSON-LD-Block (`HomeAndConstructionBusiness`) mit Name, Adresse, E-Mail, Logo, Vorschaubild, Leitsatz, Instagram und den vier Leistungen. Ein Kommentar direkt davor nennt die Felder, die noch fehlen: Telefon und Einsatzgebiet, die der Betrieb noch liefern muss, und die freiwilligen Felder Öffnungszeiten, Koordinaten und Preisrahmen. Alle bleiben leer, bis sie bestätigt sind.

## Fehlerseite und Servereinstellungen

- **Fehlerseite:** `404.html` zeigt der Server bei jeder unbekannten Adresse (`ErrorDocument 404 /404.html` in `.htaccess`). Weil die Adresse dabei beliebig tief sein kann, zum Beispiel `/a/b/c`, verwenden Links, Bilder und Stile dieser Seite Pfade ab der Wurzel (`/assets/…`). Lokal funktioniert sie deshalb nur über einen Server: `http://127.0.0.1:8000/404.html`. Sie ist für Suchmaschinen gesperrt (`noindex`), hat wie die anderen Seiten eine Kurzbeschreibung (`meta name="description"`) und steht nicht in der Sitemap.
- **`.htaccess`** gilt für Apache-Server (zum Beispiel Webhosting von Infomaniak): Fehlerseite, Weiterleitung von `/index.html` auf `/`, 404 für Dateien, die nicht öffentlich sind, Sicherheits-Header, Komprimierung und Cache-Regeln. Die Weiterleitung auf https und auf die Hauptadresse (Block 3a) und eine Content-Security-Policy (Abschnitt 4) sind vorbereitet, aber auskommentiert. Wann und wie man sie einschaltet, steht in der Datei und in `docs/LIVEGANG.md`. Die Zeile der CSP enthält schon die Hashes der Skripte im Kopf der Seiten (einen für `index.html`, einen für die übrigen Seiten samt `404.html`) und erlaubt Formulare nur an die eigene Adresse (`form-action 'self'`). Jede Änderung an einem dieser Skripte ändert seinen Hash: `tools/pruefen.py` vergleicht die Hashes bei jedem Lauf und meldet einen, der nicht mehr passt, als WARNUNG, solange die Zeile auskommentiert ist oder als `Content-Security-Policy-Report-Only` nur meldet, und als FEHLER, sobald sie als `Content-Security-Policy` blockiert. Eingeschaltet wird sie zuerst als `Content-Security-Policy-Report-Only`. Erscheint nach dem Hochladen «Internal Server Error», die Datei sofort wieder entfernen und den Kopf der Datei lesen.
- **Was hochgeladen wird** und was nie auf den Server gehört (unter anderem `docs/`, `tools/`, `logo/`, alle `*.md`, die Einzeldatei-Demo), steht als Tabelle in `docs/LIVEGANG.md`.

## Werkzeuge

Alle Werkzeuge laufen mit Python 3 im Ordner der Website. Die Schritte `01` bis `07` in `tools/` haben Emblem, Masken, Texturen und Vorschaubild erzeugt; für den Betrieb braucht es sie nicht.

| Werkzeug | Zweck |
| --- | --- |
| `tools/pruefen.py` | Prüft die Website vor dem Hochladen: Dateigrössen, Links und Sprungziele, Kontaktangaben (auch ob WhatsApp nur mit gültigem Link genannt und in der Datenschutzerklärung erwähnt wird; erkannt wird WhatsApp bei gültigem HTML wie in `tools/kontakt_eintragen.py`, bewertet werden nur sichtbare Stellen), Kopfdaten und kanonische Adressen, `robots.txt` und Sitemap, Firmendaten (JSON-LD), offene Platzhalter und Rechtstexte, Platzhaltertext, der nach dem Freischalten sichtbar geblieben ist, Schreibweise und unzulässige Angaben (auch in HTML-Kommentaren, `<script>` und `<style>` sowie in allen Stilen und Skripten, die eine Seite lädt), Bilder (alt, Masse, lazy loading), Dateien, die nicht auf den Server gehören, und die CSP-Hashes der Inline-`<script>`-Elemente, die der Browser gegen die CSP prüft (auf der Website die Skripte im Kopf der Seiten), gegen `.htaccess`; Einzelheiten in `tools/README.md`. Liest nur, ändert nichts, braucht nur Python. Mit `--livegang` gelten offene Punkte, die den Livegang blockieren, als Fehler. |
| `tools/kontakt_eintragen.py` | Trägt Telefon und WhatsApp auf allen Seiten ein oder entfernt WhatsApp endgültig (`--ohne-whatsapp`, zurück nur über Git), siehe «Telefon und WhatsApp eintragen». Ohne `--schreiben` nur ein Probelauf. |
| `tools/08_referenzbilder.py` | Bereitet Fotos für die Referenzen auf und gibt die Karte für `referenzen.html` aus, siehe «Referenzen ergänzen». Braucht Pillow. |
| `tools/09_fotoplatz.py` | Bereitet ein Foto für einen Fotoplatz auf der Startseite oder der Seite Wer wir sind auf und gibt das `<img>` aus, siehe «Echte Fotos einsetzen». Braucht Pillow. |

Jedes Werkzeug zeigt mit `--help` alle Angaben.

## Logoanimation

Die Animation läuft beim ersten Aufruf pro Browsersitzung (Merker `cs-intro-played` im `sessionStorage`). Zum erneuten Ansehen `?intro` an die Adresse anhängen, zum Beispiel `http://localhost:8000/?intro`. Ist «Bewegung reduzieren» aktiv oder fehlt im Browser die Web-Animations-Schnittstelle, erscheint sofort das fertige Logo.

**Wenn `main.js` fehlt, hängt oder spät startet:** Lädt das Skript nicht oder bricht es ab, zeigt die Seite die Fassung ohne JavaScript, sobald das Dokument geladen ist (siehe «Wenn nur `main.js` fehlt»). Hängt es, etwa bei sehr langsamer Verbindung, blendet ein Sicherheitsnetz in `styles.css` 2,5 s nach dem Laden des Stylesheets in 0,4 s ein, was der Einstieg noch verbirgt: am Handy Logo und Schnittlinie (Text und Button sind dort von Anfang an sichtbar), auf Laptop und Tablet zusätzlich Überschrift, Leistungen und Button. Bei schneller Verbindung ist so nach rund 3 s alles sichtbar, sonst entsprechend später. Startet `main.js` erst 2,5 s nach dem Aufruf der Seite oder später, zeigt es den Einstieg ohne Animation, damit nichts schon Sichtbares nochmals verschwindet. Dasselbe gilt, wenn `main.js` zwar früher startet, die Bilder für die Animation aber nicht rechtzeitig geladen sind. Rechtzeitig heisst am Handy bis 2,5 s nach dem Aufruf; sonst erscheinen Logo und Schnittlinie spätestens dann fertig. Auf Laptop und Tablet heisst es bis 1,8 s nach dem Start von `main.js` und zugleich bis 2,5 s nach dem Aufruf; sonst steht der Einstieg spätestens 1,8 s nach dem Start von `main.js` fertig da. Sind die Bilder rechtzeitig da, läuft die Animation wie gewohnt, auf Laptop und Tablet also rund 6 s lang.

Die fünf Bildmasken für G, Strich, T, Schriftzug und SWISS stehen als verlustfreie WebP-Daten in `styles.css` (Eigenschaft `--mask` der Regeln `.emblem__el--*`, erzeugt von `tools/05_export_website.py`). Als eigene Dateien lädt sie der Browser nur über einen Server: Maskenbilder brauchen CORS, und das scheitert, wenn `index.html` direkt vom Computer geöffnet wird.

### Handy (unverändert, rund 1,8 s)

Die Seite ist während der Animation bedienbar.

| Zeit | Ablauf |
| --- | --- |
| 0–0,78 s | Der Metallring dreht sich im Uhrzeigersinn und bremst weich ab. In der Mitte ist zunächst nur die dunkle Betonstruktur zu sehen. |
| 0,54–0,88 s | Das G erscheint und gleitet von links an seinen Platz. |
| 0,84–1,14 s | Der diagonale Strich zieht sich von links unten nach rechts oben durch das Emblem. |
| 1,08–1,28 s | Das T kommt von rechts und rastet ein. |
| 1,28–1,42 s | Das Emblem zittert zweimal leicht (höchstens 2 px, 140 ms). |
| 1,36–1,70 s | CONCRETO und SWISS erscheinen. |
| 1,70–1,80 s | Übergabe an das statische Originalbild, das danach scharf und ruhig stehen bleibt. |

### Laptop und Tablet (rund 6 s)

Gilt ab 720 px Breite und 500 px Höhe. Überschrift, Leistungen und Button erscheinen erst, nachdem das Logo an seinen Platz geglitten ist.

| Zeit | Ablauf |
| --- | --- |
| 0–2,5 s | Das Logo erscheint allein, waagrecht in der Mitte und senkrecht schon auf der Höhe seines späteren Platzes. Die Bohrkrone dreht ohne Schrift schnell (5 Umdrehungen pro Sekunde, die Zähne sind durch Bewegungsunschärfe verwischt) und bremst ab 1,2 s weich bis zum Stillstand ab. Dabei werden die Zähne wieder scharf. In der Mitte ist dunkler Beton. |
| 2,26–3,52 s | G, Strich, T, zweifaches Zittern, CONCRETO und SWISS, genau wie auf dem Handy, nur 1,72 s später. |
| 3,56–4,12 s | Einprägen: Das Logo hebt sich kurz an und drückt sich in die Seite. Beim Aufprall entsteht die runde Vertiefung, das Logo bleibt erhaben darin. |
| 4,28–5,23 s | Das Logo gleitet weich nach rechts an seinen Platz, nur waagrecht: Es steigt und sinkt dabei nicht. |
| 4,80–5,96 s | Die Überschrift erscheint, die Leistungen gehen mit einem Schnitt im Winkel des Emblems (27,4°) auf, zuletzt erscheint der Button «Projekt anfragen». |

- In niedrigen Fenstern (zum Beispiel 1366 × 657) ist das Logo etwas kleiner, damit es ganz in den ersten Bildschirm passt und näher an dessen Mitte steht.
- Jede Eingabe (Klick, Tippen, Taste, Mausrad, Scrollen, geänderte Fensterbreite) zeigt sofort den Endzustand. Die Seite bleibt so jederzeit bedienbar.
- Wird die Seite über einen Link auf einen Abschnitt geöffnet (zum Beispiel `#anfrage`) oder ist sie schon gescrollt, läuft stattdessen der Ablauf wie auf dem Handy.
- Ist die Seite im Hintergrund geöffnet, wartet die Animation, bis sie sichtbar wird.
- Lädt das Skript nicht, steht das fertige Bild da, sobald das Dokument geladen ist. Hängt es, ist bei schneller Verbindung nach rund 3 s alles sichtbar. Startet es erst 2,5 s nach dem Aufruf oder sind die Bilder nicht rechtzeitig geladen (bis 1,8 s nach seinem Start und zugleich bis 2,5 s nach dem Aufruf), erscheint der Einstieg ohne Animation (siehe oben, «Wenn `main.js` fehlt, hängt oder spät startet»).

Die Ebenen sind keine Nachzeichnungen. Jede Ebene zeigt das Originalemblem durch eine eigene Bildmaske (als Daten in `styles.css`, siehe oben). G, Strich und T sehen deshalb exakt wie im Original aus. Die Betonmitte ohne Schrift (`emblem-core.webp`) ist nur während der Animation sichtbar. Für die schnelle Drehung gibt es zusätzlich den Ring mit Bewegungsunschärfe (`emblem-ring-blur.webp`, über 30° gemittelt, also über einen Zahn). Er wird nur auf Laptop und Tablet sowie für die Drehung beim Darüberfahren oder Antippen geladen.

Die Schweizer Flagge unter SWISS ist aus dem Logo entfernt, auf der Website, in den Icons und in `logo/concretoswiss-emblem-freigestellt.png`. An ihrer Stelle setzen sich Beton und Geröll aus der Umgebung fort (Schritt 05 in `tools/`). Die Fassung mit Flagge liegt unverändert als `logo/concretoswiss-emblem-freigestellt-mit-flagge.png` daneben.

### Drehung beim Darüberfahren und Antippen

Liegt die Maus auf dem Logo im Einstieg oder auf dem Zeichen der Seite Wer wir sind, oder tippt man es an, dreht sich die Bohrkrone so schnell wie in der Animation (5 Umdrehungen pro Sekunde, mit Bewegungsunschärfe). Die Schrift bleibt dabei stehen.

- **Mit Maus oder Trackpad:** Die Krone läuft in 0,6 s hoch und dreht weiter, solange die Maus auf dem Logo liegt. Beim Verlassen bremst sie in 1,1 bis 1,7 s weich ab und hält genau in der Ausgangslage, damit Licht und Zähne wieder zum Bild passen. Auch kurzes Darüberfahren löst einen ganzen Lauf aus. Kehrt die Maus während des Abbremsens zurück, läuft die Krone aus der aktuellen Drehzahl wieder hoch. Ein Mausklick löst keinen zusätzlichen Lauf aus.
- **Auf Handy und Tablet:** Antippen löst einen Lauf aus. Die Krone läuft hoch, bremst von selbst ab und steht nach rund 2,1 s wieder genau in der Ausgangslage. Erneutes Tippen während des Abbremsens lässt sie wieder hochlaufen. Wischen über das Logo scrollt die Seite und dreht nichts.
- Während der Einstiegsanimation und bei «Bewegung reduzieren» dreht sich nichts. Ein Tippen, das den Einstieg auf dem Tablet beendet, dreht die Krone nicht zusätzlich; auf dem Handy läuft der Einstieg beim Tippen einfach weiter.

## Farben und Schrift

Die Farben sind aus dem Emblem abgeleitet:

| Rolle | Wert |
| --- | --- |
| Hintergrund (dunkles Anthrazit) | `#161515`, tiefer `#0e0d0d` |
| Flächen (Betongrau) | `#1f1e1d`, `#2a2827`, Beton `#59524f` |
| Details (Stahlsilber) | `#b3aca9`, hell `#ddd8d6` |
| Text | `#f7f5f4`, gedämpft `#bdb6b2` |
| Wichtigster Button (Rot der Linien neben SWISS) | `#d0161d`, Hover `#b31217` |

Schrift ist durchgehend Arial; als Ersatz dienen Liberation Sans, Arimo und Helvetica. Die schräge Schnittkante zwischen G und T kehrt als Detail wieder: abgeschrägte Ecken an Buttons, Menüknopf und Materialansicht, Schnittmarken vor den Leistungen, eine Schnittlinie durch den Einstiegsbereich und der Strich im Zeichen G/T der Kopfzeile. Der Winkel entspricht dem Strich im Emblem (27,4°).

## Inhalte

Verwendet sind nur Angaben aus der Instagram-Bio und dem Flyer; die Seite Wer wir sind fasst sie zusammen, die Beschreibung des Zeichens folgt dem Logo selbst. Aus der Bio stammen Name, «Beton ist unser Element.», die drei Leistungen, «Präzision im Handwerk» (in der Bio «Präzision in Handwerk»; die korrigierte Form ist bestätigt), die E-Mail-Adresse und der Instagram-Name. Inhaber, Adresse und Rechtsform (Einzelfirma) stammen aus den Angaben für das Impressum und sind vom Betrieb bestätigt; der Standort steht auch im Steckbrief der Seite Wer wir sind. Aus dem Flyer stammen die sieben Unterkategorien mit ihren Kurzbeschreibungen (linke Spalte), die sechs Arbeiten von «Montage & Renovation» mit ihren Kurzbeschreibungen (rechte Spalte) und der Leitsatz «Präzision am Beton.» auf der Seite Dienstleistungen. Alle Bilder ausser dem Logo und den daraus abgeleiteten Icons sind eigens erstellt (siehe `tools/`), auch die dreizehn Symbole der Unterkategorien und Arbeiten und die Wand im Materialbeispiel Montage & Renovation. Telefonnummer, Gründungsjahr, weitere Namen, Referenzen, Preise oder Fristen sind nicht angegeben, weil sie nicht bestätigt sind. Die Seite Referenzen enthält deshalb noch keine Projekte. Für Telefon, WhatsApp, Einsatzgebiet, Ablauf und echte Fotos sind verborgene Plätze vorbereitet (siehe «Platzhalter und Entwurfsansicht»). UID-Nummer, Betriebshaftpflicht und SUVA sind bewusst nirgends erwähnt, auch nicht als Platzhalter.

## Durchgeführte Prüfungen

Geprüft in Chromium (Playwright) auf 390 × 664 px mit Touch-Emulation, ergänzt um Laptop (1440 × 900, 1366 × 657), grosse Bildschirme (1920 × 1080, 2560 × 1300) und Tablet (820 × 1180, 744 × 1133, 1024 × 768):

- Logoanimation auf dem Handy: Reihenfolge und Zeiten wie oben, Gesamtdauer 1,8 s, Zittern höchstens 1,86 px während rund 140 ms. Danach steht das statische Bild ohne Transformation und Filter. Mit «Bewegung reduzieren» erscheint sofort das fertige Logo.
- Einstiegsanimation auf dem Handy nach dem Umbau der Kopfzeile (Zeichen G/T, Menüknopf mit drei Strichen), dem neuen Abschnitt Montage & Renovation und zuletzt nach Drehung beim Antippen, neuer Fusszeile und den rechtlichen Seiten unverändert, 5 von 5 Prüfpunkten bestanden: Verglichen mit dem Stand davor haben alle 18 Animationen identische Zeiten und Werte, 18 Zwischenbilder sind unterhalb der Kopfzeile pixelgleich (390 × 844, doppelte Auflösung), die Kopfzeile ist gleich hoch (57 px). Beim Entfernen der Flagge war zuvor geprüft worden, dass nur deren Animation entfällt.
- Neuer Einstieg auf Laptop und Tablet, 36 von 36 Prüfpunkten bestanden: Logo zuerst allein, waagrecht in der Mitte und auf der Höhe seines Platzes; 5 Umdrehungen pro Sekunde mit verwischten Zähnen; bis 2 s keine Schrift; nach 2,5 s Stillstand mit scharfen Zähnen; Aufbau der Schrift identisch zum Handy, nur 1,72 s später; Vertiefung entsteht erst beim Aufprall; Gleiten nach rechts mit genauer Landung am Platz; die Höhe des Logos bleibt vom Anfang bis zum Ende gleich (alle 100 bis 200 ms gemessen, Abweichung unter 0,5 px bei 1440 × 900, 1366 × 657, 1920 × 1080, 2560 × 1300 und den Tablets 820 × 1180, 744 × 1133 und 1024 × 768; vorher stieg oder sank es je nach Fenster um 4,5 bis 31 px); Logo und Überschrift überdecken sich nie; Endzustand identisch zur Seite ohne Animation; Überspringen per Taste, Mausrad und Klick; zweiter Aufruf, Bewegungsreduktion, Direktlink, Öffnen im Hintergrund, Seite ohne Skript und gesperrter Sitzungsspeicher; zwei Spalten mit einzeiligen Leistungen auf allen Tablet- und Laptopgrössen oben; Handy quer bleibt beim bisherigen Ablauf.
- Drehung beim Darüberfahren, 22 von 22 Prüfpunkten bestanden: startet sofort, aber nicht in den Ecken ausserhalb des runden Logos; 5 Umdrehungen pro Sekunde mit verwischten Zähnen; Mitte und Schrift bleiben pixelgleich stehen; dreht weiter, solange die Maus auf dem Logo liegt; bremst ohne Sprung in der Drehzahl in 1,1 bis 1,8 s ab (gemessen mit Messtoleranz; rechnerisch 1,1 bis 1,7 s) und hält genau in der Ausgangslage, danach ist das Logo pixelgleich wie vorher; kurzes Darüberfahren und Zurückkehren während des Auslaufs; keine Drehung bei Bewegungsreduktion und während des Einstiegs; auf Handy und Tablet mit Touch kein Darüberfahren. Zusätzlich in einer Vorschau-Datei mit eingebetteten Bildern geprüft.
- Drehung beim Antippen, 24 von 24 Prüfpunkten bestanden (390 × 844 und Tablet mit Touch): startet rund 50 ms nach dem Tippen, erreicht 5 Umdrehungen pro Sekunde und steht nach rund 2,1 s genau in der Ausgangslage, danach pixelgleich wie vorher, Mitte unverändert; erneutes Tippen während des Abbremsens lässt die Krone wieder hochlaufen; Wischen über das Logo scrollt die Seite ohne Drehung; keine Drehung bei «Bewegung reduzieren»; während des Einstiegs auf dem Handy keine Drehung, der Einstieg läuft weiter; auf dem Tablet beendet ein Tippen den Einstieg ohne Drehung, danach dreht Tippen die Krone; Hinweise auf der Seite Wer wir sind für Handy, Laptop und «Bewegung reduzieren»; ein Mausklick stört das Darüberfahren nicht; keine Konsolenfehler. Auch in der Vorschau-Datei geprüft.
- Aufklappbare Leistungen im Einstieg, 25 von 25 Prüfpunkten bestanden: weiches Auf- und Zuklappen per Tippen, Enter und Leertaste, jeweils eine Leistung offen, auch nach schnellem Doppeltippen ein sauberer Endzustand, Unterkategorien vollständig, «… anfragen» und «Materialbeispiel ansehen» funktionieren, Überschrift und Logo bleiben am Desktop ruhig, sofortiges Aufklappen bei Bewegungsreduktion, Aufklappen ohne JavaScript.
- Ablauf auf dem Handy, 30 von 30 Prüfpunkten bestanden: Button vor dem Logo und im ersten Bildschirm; Bedienung während der Animation; Leistungswahl per Tippen und per Tastatur; Regler per Ziehen, Tippen und Tasten, senkrechtes Wischen scrollt die Seite; Übernahme der Leistung in die Anfrage; Fehlermeldungen bei leeren Feldern; vollständiger Mailentwurf mit Betreff, Leistung, Projektort und Beschreibung; Kopieren der Adresse; sichtbarer Fokus und logische Tab-Reihenfolge.
- Seiten, Menü, Montage & Renovation, Referenzen, Wer wir sind, Impressum und Datenschutzerklärung, 109 von 109 Prüfpunkten bestanden (390 × 844 mit Touch, 768 × 1024, 1440 × 900 und Zwischengrössen):
  - Menü: drei Striche oben rechts, Knopf mindestens 44 × 44 px; öffnet mit Abdunkelung, die Striche werden zum X; das X schliesst wieder und die Striche kehren zurück; schliesst auch per Escape (Fokus zurück auf den Knopf), Tippen auf die Abdunkelung, Wegtabben und breiteres Fenster; schnelles Zu und wieder Auf endet sauber offen; verborgene Links sind nicht per Tab erreichbar; passt auf 390 × 844; Zurück-Taste zeigt die Seite mit geschlossenem Menü; Menü-Button «Projekt anfragen» auf der Startseite.
  - Ohne JavaScript am Laptop: Links in der Kopfzeile, kein Menüknopf. Mit gesperrtem `main.js`: Startseite in der Fassung ohne Skript, die drei Leistungen beschriftet untereinander; am Handy öffnet der Knopf das Menü, Link und Escape schliessen es.
  - Leistung aus der Adresse (auch Kurzform und Umlaut, ebenso `montage` und `renovation`), unbekannte Leistung ohne Wirkung, Adresse danach bereinigt; «Diamanttechnik anfragen» und «Montage & Renovation anfragen» (Startseite und Seite Dienstleistungen) führen zum Formular mit Häkchen.
  - Materialbeispiele auf der Seite Dienstleistungen und Montage & Renovation auf der Startseite warten, spielen beim Sichtbarwerden und erneut per Knopf; die Montage-Szene endet mit gestrichener Wand. Bei «Bewegung reduzieren» keine Bewegung und Endzustand; ohne JavaScript fertiges Bild ohne Wiederholen-Knopf.
  - Seite Dienstleistungen: vierte Karte führt zu Montage & Renovation mit sechs Arbeiten; die Fusszeile aller Seiten verlinkt Montage & Renovation.
  - Sprünge aus Übersicht und Fusszeile landen mit dem Titel sichtbar unter der Kopfzeile.
  - «Adresse kopieren» auf Startseite und Unterseiten.
  - Referenzen ohne Projekte: Hinweis sichtbar, Filter verborgen. Mit Testprojekten, die nur im Test eingesetzt und nicht in der Seite gespeichert sind: Zahlen pro Leistung, Filter mit Einblenden, Direktlink, Filter verborgen bei nur einer Leistung, eine bis drei Spalten; Bildansicht mit Pfeiltasten, Wischen mit Maus und Finger, Klick aufs Bild lässt sie offen, Klick daneben, Knopf und Escape schliessen, Fokus zurück, Seite gesperrt solange offen; bei «Bewegung reduzieren» ohne Bewegung.
  - Fusszeile ohne Überlappung bei 390, 800 und 1440 px, auf allen sechs Seiten mit den Links Impressum und Datenschutz (mindestens 44 px hoch, aktuelle Seite markiert).
  - Wer wir sind: Inhalt nur aus bestätigten Angaben (Steckbrief, Links, vier Karten mit Herkunft), in Kopfzeile, Menü und Fusszeile als aktuelle Seite markiert; eine, zwei und vier Spalten; die E-Mail-Adresse bricht höchstens nach dem @; Steckbrief mit Standort; die Bohrkrone dreht beim Darüberfahren und beim Antippen und hält wieder an, nicht bei «Bewegung reduzieren»; der Hinweis nennt am Handy das Antippen, am Laptop die Maus; ohne JavaScript alles sichtbar.
  - Impressum: Anbieter mit Inhaber und Adresse, Kontakt, Rechtsform. Datenschutzerklärung: 15 nummerierte Abschnitte, Inhaltsverzeichnis springt zum Abschnitt unter der Kopfzeile, Widerspruchsrecht hervorgehoben, Stand angegeben, keine übersprungene Überschriftenebene, durchgehend ss statt Eszett, genau zwei Platzhalter; Titel bei 390 px einzeilig; beide Seiten ohne JavaScript lesbar, ohne Überlauf und ohne Konsolenfehler.
  - Domain: kanonische Adresse, `og:url` und Vorschaubild auf jeder Seite, `robots.txt`, `sitemap.xml` mit sechs Adressen, Vorschaubild 1200 × 630 px; Instagram-Links ohne Referrer; keine Ressourcen von fremden Servern, keine Cookies; der Hinweis im Formular führt zum Abschnitt «Anfrage» der Datenschutzerklärung.
  - Kopfzeile bei 720, 768 und 959 px: vier Einträge einzeilig neben der Marke, auf allen Seiten.
- Links, Sprungziele, ARIA-Verweise, Symbole und Dateipfade aller sechs Seiten automatisch abgeglichen (440 Verweise, dazu CSS und `main.js`): keine Fehler.
- Waagrechter Überlauf: alle sechs Seiten von 320 bis 1600 px Breite in Schritten von 10 px gemessen (774 Messungen), kein Überlauf. Dabei gefunden und behoben: Der Titel «Diamanttechnik» ragte bei 960 bis 990 px über den Rand, die Beschriftung «Anfrage im E-Mail-Programm öffnen» unter 350 px.
- Direkt vom Computer geöffnet (`file://`, ohne Server), 12 von 12 Aufrufen ohne Fehler: alle sechs Seiten bei 390 und 1440 px ohne Konsolenfehler, alle Bilder geladen, alle Seitenlinks gültig, kein Überlauf. Die Schrift im Logo baut sich beim Einstieg zu denselben Zeitpunkten auf wie über einen Server (Bilder im Abstand von 150 ms verglichen). Vorher blockierte der Browser dort die fünf Maskenbilder, und dem Logo fehlte während des Einstiegs die Schrift. Nach dem Einbetten der Masken ist der Einstieg auf dem Handy gegenüber dem Stand davor Bild für Bild gleich (18 Zeitpunkte, 5 von 5 Prüfpunkten).
- Wandbilder: `tools/06_wand_texturen.py` erzeugt dieselben vier Dateien Byte für Byte.
- Kein waagrechtes Scrollen, keine Konsolenfehler, Darstellung ohne JavaScript.

Nicht geprüft: echte Geräte (iPhone mit Safari, Android mit Chrome), Firefox und Safari als Browser, das tatsächliche Öffnen eines E-Mail-Programms (geprüft ist der erzeugte Mailto-Link) und die Website unter der endgültigen Domain (HTTPS, Weiterleitung von concretoswiss.com, Vorschau beim Teilen eines Links).

## Offene Punkte vor der Veröffentlichung

Die Reihenfolge der Schritte bis zum Livegang steht in `docs/LIVEGANG.md`.

- **Hosting-Anbieter:** Anbieter und Paket bestätigen. In der Datenschutzerklärung die zwei rot umrandeten Platzhalter ersetzen (Name, Sitz und Serverstandort des Anbieters; bei Servern ausserhalb der Schweiz Land und Garantie). Beim Anbieter klären, wie lange er Server-Logdateien aufbewahrt und ob er selbst Cookies setzt (falls ja: die Aussagen «keine Cookies» in der Datenschutzerklärung, in diesem README und in `docs/LIVEGANG.md` anpassen und prüfen lassen), und HTTPS (TLS-Zertifikat) einschalten; das Kopieren in die Zwischenablage nutzt dort die moderne Schnittstelle, ohne HTTPS greift ein Ersatzweg. Die Domains verwenden Nameserver von Infomaniak; ob die Website auch dort liegt, ist nicht bestätigt. Unter concretoswiss.ch stand am 21. Dezember 2026 eine Platzhalterseite des Hostings mit einem selbst ausgestellten Zertifikat.
- **Telefon und WhatsApp:** Nummer bestätigen, ebenso ob WhatsApp genutzt wird. Eintragen mit `tools/kontakt_eintragen.py`.
- **Einsatzgebiet:** Orte und Regionen bestätigen, dann auf Startseite, Seite Wer wir sind und in den Firmendaten eintragen. Öffnungszeiten, Koordinaten und Preisrahmen sind in den Firmendaten freiwillig (siehe «Domain und Vorschaubild»).
- **Schwerpunkt:** bestätigen, ob sich die Website eher an Privatkundschaft, an Firmen oder an beide richtet (B2C, B2B). Die Texte sprechen heute keine bestimmte Kundschaft an.
- **Produktive Dateien:** bestätigen, dass auf den Server die einzelnen `.html`-Dateien kommen (Adressen wie `/dienstleistungen.html`) und die Einzeldatei-Demo nie. Von diesen Adressen gehen canonical, `og:url`, `sitemap.xml`, die internen Links und `.htaccess` aus.
- **Ablauf und Hinweis zu älteren Gebäuden:** die vorbereiteten Texte bestätigen oder anpassen (Startseite, Seite Dienstleistungen).
- **Formular-Versand über die Website:** bei Bedarf einrichten (`docs/LIVEGANG.md`). Bis dahin öffnet das Formular einen E-Mail-Entwurf.
- **Echte Fotos:** für «Aus der Praxis.», «Bei der Arbeit.» und die Referenzen (siehe «Echte Fotos einsetzen» und «Referenzen ergänzen»; Werkzeuge `tools/09_fotoplatz.py` und `tools/08_referenzbilder.py`).
- **Firmenname:** Die Firma eines Einzelunternehmens muss den Familiennamen des Inhabers enthalten, und Zusätze dürfen kein Gesellschaftsverhältnis andeuten (Art. 945 OR); «T&G» kann auf mehrere Beteiligte hindeuten. Bitte bei Gelegenheit mit dem Handelsregisteramt des Kantons Luzern klären.
- **concretoswiss.com:** beim Anbieter dauerhaft (301) auf `https://concretoswiss.ch` weiterleiten.
- **Rechtliche Prüfung:** Impressum und Datenschutzerklärung sind sorgfältig nach DSG, DSV, DSGVO, UWG und OR erstellt, ersetzen aber keine Rechtsberatung. Vor der Veröffentlichung von einer Fachperson prüfen lassen, dabei auch die Empfänger in Abschnitt 8 (zum Beispiel Treuhand, beigezogene Firmen) mit den tatsächlichen Abläufen abgleichen.
- **Zuordnung der Unterkategorien:** Der Flyer gruppiert nach «Betontechnik, Rückbau, Sanierung», die Website nach den drei Leistungen aus der Bio. Betonsanierung sowie Schleifen & Bearbeiten stehen deshalb unter Betonkosmetik. Bitte bestätigen oder umstellen.
- **Montage & Renovation:** Die sechs Arbeiten und ihre Kurzbeschreibungen stammen wörtlich aus dem Flyer; der Einleitungssatz «Neben den Arbeiten am Beton übernehmen wir auch …» fasst sie zusammen. Der Abschnitt steht nach «Was braucht Ihr Projekt?» und auf der Seite Dienstleistungen, nicht im Einstieg. Bitte bestätigen, ob das so passt oder ob Montage & Renovation auch im Einstieg erscheinen soll.
- **Wer wir sind:** Die Seite zeigt nur bestätigte Angaben. Für eine persönlichere Seite fehlen: Personen mit Rollen und allenfalls Fotos, wofür T und G stehen, seit wann es die Firma gibt und in welcher Region sie arbeitet. Bitte ausserdem bestätigen, dass die Beschreibung des Zeichens (Diamantbohrkrone mit G und T) so stimmt.
- **Leistungstexte:** Die Einleitungen «Passt, wenn …» beschreiben allgemein, wofür die Leistung passt. Bitte prüfen, ob sie zum tatsächlichen Angebot passen.
- **Leitsatz:** Der Flyer schliesst mit «Präzision am Beton.». Er steht jetzt als Titel der Seite Dienstleistungen; die Startseite zeigt weiterhin «Präzision im Handwerk» aus der Bio. Bitte bestätigen.
- **Referenzen:** Für die Seite Referenzen braucht es echte Projekte mit Bildern, Ort, Leistung und kurzem Text sowie das Einverständnis der Auftraggeber. Bis dahin steht dort «Projektbeispiele folgen.» (Anleitung oben unter «Referenzen ergänzen»).
- **Rot** markiert den Button «Projekt anfragen» im Einstieg und den Button, der den Mailentwurf öffnet. Beide gehören zur Hauptaktion Projektanfrage. Soll Rot nur einmal vorkommen, lässt sich der zweite Button auf Stahlsilber umstellen.
