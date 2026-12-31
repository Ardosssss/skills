# Drei Pfeile

Eigenständiger Darts-Zähler für den Browser, ohne Build-Schritt und ohne Abhängigkeiten.

- `engine.js`: Regeln aller Modi, Bot, Checkout-Wege, Turniere. Ein Match ist eine Konfiguration plus Ereignisliste, der Stand entsteht durch Abspielen.
- `store.js`: Speicher im Browser und Abgleich über die Artifact-Datenbank, falls vorhanden.
- `app.js`, `style.css`: Oberfläche.
- `sw.js`, `manifest.webmanifest`: nur beim eigenen Hosting aktiv, für Startbildschirm und Offline-Betrieb.

Lokal starten: `python3 -m http.server` in diesem Ordner. Regeln testen: `node --test drei-pfeile/test/engine.test.js`.
