# Ton im Urwald-Intro (live seit 31.12.2026)

> **Live:**
> - Der Ton aus `video/ardit-urwald-mit-ton.mp4` steckt in `film/ton.js` im Repo `ardit-urwald`.
> - Zweig `ton` ist in `main` übernommen (Commit `b84e2af`), Cloudflare Pages hat veröffentlicht.
> - Auf ardit.ch selbst musste nichts geändert werden.

## Wie es funktioniert

- **Knopf:** «Ton an» steht oben links im Urwald. Zuerst ist der Ton aus, denn Browser erlauben Ton nur nach Tippen oder Klick. Der Ton (`film/ton.js`) lädt erst nach dem Einschalten, rund 1 MB.
- **Flug:** Es spielt der Ton der Stelle, an der die Kamera gerade ist, in normaler Geschwindigkeit. Weicht er mehr als 0,35 s ab, blendet er weich an die richtige Stelle über.
- **Anhalten:** Leise, auf 40 %, läuft eine Schleife um diese Stelle weiter: 1 s davor bis 3 s danach. Das ist die Urwald-Stimmung an dem Ort, wo man steht.
- **Ende bei Ardit:** Hier läuft eine Schleife aus den letzten Sekunden des Tons, 37 bis 41 s. Das Video endet nach 42 s und blendet in der letzten Sekunde aus.
- **Hinausscrollen:** Der Ton wird mit dem Teil des Urwalds leiser, der noch zu sehen ist. Im Garten und bei Tabwechsel ist es still.
- **iPhone:** Ist der Ton ausdrücklich eingeschaltet, spielt er auch bei eingeschaltetem Stummschalter.
- **Sicherheitsregel:** Unverändert, denn der Ton lädt wie der Film als Skript von `ardit-urwald.pages.dev`.

Code: Repo `ardit-urwald`, Zweig `ton`, Dateien `intro.js` und `intro.css`. Die `index.html` auf Infomaniak bleibt gleich.

## Geprüft

`pruefung/ton-test.js` nutzt einen Prüfton: Seine Tonhöhe ist 300 Hz plus 20 Hz pro Sekunde Filmzeit. So lässt sich am Ausgang ablesen, welche Filmstelle zu hören ist. Die übrigen Urwald-Dateien kamen echt von Pages, dazu die Live-Sicherheitsregel.

- **19 Prüfungen grün** (`roh/ton-test-pruefton.log`):
  - Knopf oben links, vorher nichts geladen
  - Flug mit höchstens 0,25 s Abweichung, volle Lautstärke
  - Anhalten: Schleife auf 40 %, ohne Lücke, nur aus dem Fenster um die Stelle
  - Ende mit Ruheschleife; im Garten still, zurück im Urwald wieder hörbar
  - Aus- und Einschalten
  - Handy: kein Überlappen mit «Zu den Projekten», Antippen schaltet ein
  - reduzierte Bewegung
  - keine Fehler
- **Bisherige Tests mit der neuen `intro.js`:** weiter 36 von 36 grün (`roh/hut-test-mit-ton.log`).

## Echter Ton

- **Quelle:** `video/ardit-urwald-mit-ton.mp4` (1280 × 720, 30 Bilder/s, 42,0 s; Ton AAC Stereo 48 kHz 256 kbit/s; −17 LUFS).
- **Zeitachse:** Bild für Bild geprüft. Bis 42 s gilt Filmzeit = Videozeit, auf ein Bild genau. Ab 34 s sind im Video die Projektfenster eingerechnet, deshalb wurde nur die Bildmitte mit Ardit verglichen. Nach 42 s endet das Video; die Ruheschleife des Films nimmt Bilder um 39 bis 40 s wieder auf.
- **Ton:** Durchgehend Urwald-Stimmung mit Vogelrufen, lauter um 13 bis 24 s (Wasserfall), kein Einzelgeräusch bei den Fenstern. In der letzten Sekunde blendet das Video aus. Die Schleife am Ende nimmt deshalb 37 bis 41 s.
- **`film/ton.js`:** MP3 192 kbit/s, Stereo, 48 kHz, 42,0 s, Pegel wie im Original (−17,2 LUFS). Die MP3 ist 1,01 MB gross, als Base64 1,35 MB; übertragen wird sie mit Brotli.

```bash
python3 -I pruefung/ton-bauen.py ardit-urwald-mit-ton.mp4 ../../../ardit-urwald/film/ton.js
```

## Geprüft mit dem echten Ton und der neuen Fassung von `main`

- **Ton-Test mit echtem Ton:** 20 Prüfungen grün (`roh/ton-test-echt.log`). Beim Anhalten läuft die Schleife hörbar weiter, mit −32 bis −37 dBFS Effektivpegel. Das Ende-Fenster liegt bei 37 bis 41 s.
- **Ton-Test mit Prüfton:** 20 Prüfungen grün (`roh/ton-test-pruefton.log`). Im Flug folgt der Ton der Kamera mit höchstens 0,44 s Abweichung.
- **Hut und Seite ohne Hero:** 36 Prüfungen grün mit der neuen `intro.js` (`roh/hut-test-mit-ton.log`).
- **Live auf ardit.ch, ohne Umleitung** (`roh/live-ton-2026-12-31.log`):
  - Desktop und Handy: Knopf da; Ton nach 0,6 s bzw. 1 s geladen
  - im Flug volle Lautstärke, beim Anhalten leise Schleife (41 %)
  - keine Fehler

Die einzigen Konsolenmeldungen im Testbrowser sind Treiberhinweise («GPU stall due to ReadPixels»). Sie kommen von einer einmaligen Prüfung beim Start in `werk.js`, nicht vom Ton.
