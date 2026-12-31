# Ton im Urwald-Intro (Entwurf – nicht live, 31.12.2026)

> **Entwurf – nicht live.** Die Ton-Steuerung ist gebaut und mit einem Prüfton getestet. Es fehlt noch der echte Ton aus dem Originalvideo. Der Film im Repo `ardit-urwald` hat keine Tonspur.

## Wie es funktioniert

- **Knopf:** «Ton an» steht oben links im Urwald. Zuerst ist der Ton aus, denn Browser erlauben Ton nur nach Tippen oder Klick. Der Ton (`film/ton.js`) lädt erst nach dem Einschalten, rund 1 MB.
- **Flug:** Es spielt der Ton der Stelle, an der die Kamera gerade ist, in normaler Geschwindigkeit. Weicht er mehr als 0,35 s ab, blendet er weich an die richtige Stelle über.
- **Anhalten:** Leise, auf 40 %, läuft eine Schleife um diese Stelle weiter: 1 s davor bis 3 s danach. Das ist die Urwald-Stimmung an dem Ort, wo man steht.
- **Ende bei Ardit:** Hier läuft die Schleife zum Ton der Ruheschleife (40 bis 45,6 s).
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

## Noch offen: echter Ton

Sobald das Originalvideo mit Ton da ist:

1. Den Ton auf die Zeitachse des Films legen; einen Versatz am Anfang gleicht `--ab` aus.
   ```bash
   python3 -I pruefung/ton-bauen.py ORIGINAL.mp4 ../../../ardit-urwald/film/ton.js
   ```
2. Mit dem echten Ton testen.
   ```bash
   PRUEFTON=0 URWALD=../../../ardit-urwald CHROME=/pfad/zu/chrome node pruefung/ton-test.js
   ```
3. Zweig `ton` in `main` übernehmen. Cloudflare Pages veröffentlicht dann automatisch.
