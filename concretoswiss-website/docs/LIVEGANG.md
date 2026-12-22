# Livegang-Checkliste concretoswiss.ch

Stand: 22. Dezember 2026

Diese Liste beschreibt die Schritte bis zum Livegang. **Erledigt ist davon noch nichts.** Es wurde nichts veröffentlicht und nichts an Domain, DNS, Hosting, Zertifikat oder E-Mail-Konto geändert. Jeder Schritt am Server oder an einem Konto braucht einen eigenen Auftrag.

Die Kontaktadresse bleibt fest **concretoswiss@gmail.com**. Angaben zu UID-Nummer, Betriebshaftpflicht oder SUVA gibt es nicht; sie gehören nirgends auf die Website.

## Ausgangslage (geprüft am 21. Dezember 2026)

- https://concretoswiss.ch/ zeigt eine Platzhalterseite des Hostings. Das Zertifikat ist selbst ausgestellt (CN=localhost); Browser warnen deshalb vor der Seite.
- Unterseiten, robots.txt, sitemap.xml und das Vorschaubild antworten mit 404: Die Website ist noch nicht hochgeladen.
- Die Website besteht aus einzelnen HTML-Seiten ohne Build-Schritt. Adressen mit `?seite=` gibt es nur in der Einzeldatei-Demo (rund 3,5 MB). Die Demo ist zum Zeigen gedacht und gehört nie auf den Server.
- Das Hosting ist sehr wahrscheinlich Webhosting von Infomaniak (Platzhalterseite), aber vom Betrieb nicht bestätigt. Offen sind Paket und Serverstandort.

## Was der Betrieb noch liefern oder bestätigen muss

| Angabe | Wo sie hinkommt | Wie |
| --- | --- | --- |
| Telefonnummer | Kopfzeile, Menü, Fusszeile und Leiste am Handy (alle Seiten samt Fehlerseite), Anfrage, Abschluss «Wenige Angaben genügen.» (Dienstleistungen, Referenzen, Wer wir sind), Steckbrief «Wer wir sind», Impressum, Datenschutz Abschnitt 5, JSON-LD | `tools/kontakt_eintragen.py` |
| WhatsApp: ja oder nein, allenfalls Nummer | Menü und Fusszeile (alle Seiten samt Fehlerseite), Startseite bei der Anfrage, Impressum, Datenschutz Abschnitte 5 und 9 | `tools/kontakt_eintragen.py`: mit `--whatsapp "NUMMER"` oder `--whatsapp-wie-telefon`; ohne WhatsApp `--ohne-whatsapp` (löscht die Plätze endgültig); solange offen nur `--telefon` (WhatsApp bleibt verborgen und vorbereitet) |
| Einsatzgebiet (Orte, Regionen) | Startseite bei «Projekt anfragen», Steckbrief «Wer wir sind», JSON-LD `areaServed` | von Hand, siehe README «Platzhalter und Entwurfsansicht» |
| Ablauf, Schritte 2 und 3 | Startseite, Abschnitt «Ablauf» (Entwurf) | Text bestätigen oder anpassen, dann freischalten |
| Hinweis zu Gebäuden vor 1990 | Dienstleistungen, Rückbau (Vorschlag) | bestätigen und freischalten, oder Block löschen |
| Echte Fotos | Referenzen, Startseite «Aus der Praxis», «Wer wir sind» «Bei der Arbeit» | `tools/08_referenzbilder.py` (Referenzen) und `tools/09_fotoplatz.py` (Fotoplätze), siehe README |
| Hosting: Anbieter, Sitz, Serverstandort | Datenschutz Abschnitte 3 und 9 | vorbereiteter Text unten |
| Firmenname | Impressum | mit dem Handelsregisteramt des Kantons Luzern klären (Art. 945 OR) |

Freischalten heisst: beim betreffenden Element `data-platzhalter="…"` und `hidden` entfernen, bei WhatsApp `data-platzhalter` in `data-kontakt-inhalt` umbenennen, diese Kennung nur bei WhatsApp (README, «Platzhalter und Entwurfsansicht»). Bis dahin sind alle Plätze auf der Website unsichtbar, unter concretoswiss.ch wie unter jeder anderen Adresse, auch einer Vorschauadresse des Hosters. Sichtbar sind sie nur in der Entwurfsansicht, also lokal oder mit `?platzhalter` in der Adresse.

## P0: zwingend vor dem Livegang

1. **Hosting bestätigen.** Anbieter, Paket und Serverstandort klären. Ohne diese Angaben bleiben die beiden roten Platzhalter in der Datenschutzerklärung (Abschnitte 3 und 9) sichtbar.
2. **Datenschutzerklärung ergänzen.** Die Abschnitte 3 und 9 mit den bestätigten Angaben füllen (Vorlage unten). Danach `python3 tools/pruefen.py --livegang` ausführen: Es darf kein offener Rechtstext mehr gemeldet werden.
3. **SSL-Zertifikat einrichten.** Im Infomaniak Manager das kostenlose Let's-Encrypt-Zertifikat für concretoswiss.ch und www.concretoswiss.ch einschalten (Infomaniak-FAQ 2130). Voraussetzung: Die Domain zeigt per DNS auf dieses Hosting. Prüfen: https://concretoswiss.ch/ lädt ohne Warnung, das Zertifikat lautet nicht mehr auf «localhost».
4. **Dateien hochladen** in den Web-Ordner der Website, Struktur unverändert:

   | Hochladen | Nie hochladen |
   | --- | --- |
   | `index.html`, `dienstleistungen.html`, `referenzen.html`, `wer-wir-sind.html`, `impressum.html`, `datenschutz.html`, `404.html` | `README.md` und alle anderen `*.md` |
   | `assets/` (ganzer Ordner) | `docs/`, `tools/`, `logo/` |
   | `robots.txt`, `sitemap.xml`, `.htaccess` | `.git/`, `.gitignore`, `__pycache__/` |
   | `anfrage.php` (nur wenn PHP läuft; Versand bleibt aus, bis er eingeschaltet wird) | die Einzeldatei-Demo |
   | | `anfrage-konfig.php` mit Passwort: gehört eine Ebene **über** den Web-Ordner |

   `tools/pruefen.py` zeigt am Schluss dieselbe Liste und warnt bei Dateien, die nicht auf den Server gehören.
5. **Platzhalterseite ersetzen.** Die Startseite des Hostings wird durch die hochgeladene `index.html` ersetzt. Liegt im Web-Ordner eine andere Startdatei des Anbieters (etwa `index.php`), diese entfernen, sonst zeigt der Server weiter die Platzhalterseite.
6. **Nach dem Hochladen prüfen.** Erst mit http, sobald das Zertifikat läuft auch mit https:

   ```bash
   curl -I http://concretoswiss.ch/
   ```

   ```bash
   curl -I http://concretoswiss.ch/index.html
   ```

   ```bash
   curl -I http://concretoswiss.ch/README.md
   ```

   ```bash
   curl -I http://concretoswiss.ch/gibt/es/nicht
   ```

   Erwartet: Startseite 200; `/index.html` 301 auf `/`; `README.md` 404; unbekannte Adresse 404 mit der eigenen Fehlerseite (mit Gestaltung). Ausserdem im Browser öffnen: `/robots.txt`, `/sitemap.xml`, `/assets/img/og-image.jpg` (alle 200). Erscheint «Internal Server Error», akzeptiert der Server eine Zeile der `.htaccess` nicht: Datei sofort wieder entfernen und den Kopf der Datei lesen.
7. **Prüfwerkzeug vor jedem Hochladen:** `python3 tools/pruefen.py --livegang` im Ordner der Website. Es liest nur und ändert nichts. Ergebnis ohne Fehler, sonst nicht hochladen. Platzhaltertext, der nach dem Freischalten sichtbar geblieben ist, meldet es immer als Fehler, auch ohne `--livegang`.

## P1: bald nach dem Livegang

- **Eine Hauptadresse.** Prüfen, ob http, www und concretoswiss.com schon von selbst auf https://concretoswiss.ch/ weiterleiten (Infomaniak-FAQ 1961). Wenn nicht: Block 3a in `.htaccess` einschalten. Voraussetzungen und Test stehen direkt im Block. concretoswiss.com muss dafür auf dasselbe Hosting zeigen, und das Zertifikat muss die .com-Adressen abdecken. Alternativ die .com-Domain im Manager als Weiterleitung auf https://concretoswiss.ch/ einrichten.
- **HSTS:** keinen eigenen Header setzen. Infomaniak setzt ihn nach dem Einschalten von SSL selbst (FAQ 2133).
- **Telefon und WhatsApp** eintragen, sobald bestätigt. Zuerst als Probelauf:

  ```bash
  python3 tools/kontakt_eintragen.py --telefon "NUMMER"
  ```

  Stimmt der angezeigte Diff, denselben Befehl mit `--schreiben` wiederholen. Ist WhatsApp noch offen, nichts weiter angeben: `--telefon` allein lässt die WhatsApp-Plätze verborgen und vorbereitet. Für WhatsApp `--whatsapp "NUMMER"` oder `--whatsapp-wie-telefon` anhängen. Dann erscheint in der Datenschutzerklärung Abschnitt 9 ein roter Prüfvermerk. Er muss vor dem nächsten Hochladen von einer Fachperson ergänzt werden; dabei nur den Text ersetzen und `data-kontakt-inhalt="whatsapp"` am Absatz stehen lassen. Ohne WhatsApp entfernt `python3 tools/kontakt_eintragen.py --ohne-whatsapp` (Probelauf, dann mit `--schreiben`) alle WhatsApp-Stellen; danach den Stand der Datenschutzerklärung nachführen. **Das ist endgültig:** Ein späteres `--whatsapp` endet mit Exit-Code 2 und schreibt nichts; die Stellen kommen nur aus der Versionsgeschichte zurück (README «Telefon und WhatsApp eintragen»).
- **Einsatzgebiet, Ablauf, Hinweis ältere Gebäude:** wie in der Tabelle oben.
- **Formular-Versand über die Website einschalten** (Abschnitt unten). Bis dahin öffnet das Formular einen E-Mail-Entwurf; das funktioniert ohne Server.

## P2: laufend

- **Echte Fotos und Referenzen** einsetzen (README «Referenzen ergänzen», «Echte Fotos einsetzen»). Beim ersten Projekt in `referenzen.html` den Satz «Erste Projektbeispiele folgen.» aus `description` und `og:description` streichen. In der Einleitung verschwindet er von selbst.
- **Sitemap:** Bei inhaltlichen Änderungen `lastmod` in `sitemap.xml` nachführen.
- **Rechtstexte:** Impressum und Datenschutzerklärung von einer Fachperson prüfen lassen, spätestens wenn WhatsApp oder der Versand über die Website dazukommt.
- **Sicherheits-Header (CSP):** Das Beispiel in `.htaccess` Abschnitt 4 erst nach dem Test einschalten, der dort beschrieben ist.

## Formular-Versand über die Website einschalten

Empfohlen ist der Versand über das Gmail-Konto selbst: Absender und Empfänger sind concretoswiss@gmail.com, «Antwort an» ist die Adresse der anfragenden Person. So bleibt es bei der festen Adresse, und es braucht kein weiteres Postfach.

1. **Voraussetzungen:** PHP 8.1 oder neuer für die Website (im Manager einstellbar), https funktioniert (P0, Schritt 3).
2. **App-Passwort bei Google erstellen.** Laut Google-Hilfe (support.google.com/accounts/answer/185833) braucht es dafür die Bestätigung in zwei Schritten. App-Passwörter gibt es nicht für Konten von Arbeit oder Schule, nicht mit dem Erweiterten Sicherheitsprogramm und nicht, wenn die Bestätigung in zwei Schritten nur mit Sicherheitsschlüsseln läuft. Google selbst empfiehlt App-Passwörter nur, wenn es nicht anders geht.
3. **SMTP-Zugang:** `smtp.gmail.com`, Port 587 (STARTTLS) oder 465 (TLS von Anfang an). Anmeldung mit der vollen Adresse und dem App-Passwort (laut Google-Hilfe «Send email from a printer, scanner, or app»; vor dem Einrichten dort prüfen). In der Konfiguration genügt der Port: Die Vorgabe `'smtp_verschluesselung' => 'auto'` wählt die Verschlüsselung danach.
4. **Konfiguration anlegen:** `docs/anfrage-konfig.beispiel.php` kopieren und `anfrage-konfig.php` nennen. Darin `'aktiv' => true` und das App-Passwort bei `'smtp_passwort'` eintragen. Die Datei auf dem Server eine Ebene **über** den Web-Ordner legen, nie ins Git-Repository. Fehlt dem Versand etwas (etwa das Passwort) oder ist ein Wert ungültig, bleibt er von selbst ausgeschaltet: Das Formular öffnet weiter den E-Mail-Entwurf, und das PHP-Fehlerprotokoll nennt, was fehlt, ohne Werte.
5. **PHP-Einstellungen:** Das Formular nimmt bis 5 Fotos, je höchstens 8 MB und zusammen 15 MB. Die meisten Fotos verkleinert der Browser vorher. Im Manager (FAQ 2158) `file_uploads` eingeschaltet lassen (On), `upload_max_filesize` auf mindestens 8M, `post_max_size` auf mindestens 16M und `max_file_uploads` auf mindestens 5 setzen (mindestens so viel wie `'max_dateien'`). Liegen die Werte tiefer, meldet `anfrage.php` dem Formular die kleineren Grenzen: Der Hinweis beim Fotofeld nennt die Zahl, und sind Fotos zu gross, nennt das Formular die Grössen. Ist `file_uploads` aus, `max_file_uploads` 0, `upload_max_filesize` unter 1M oder `post_max_size` unter 1M plus 64 KB, bietet das Formular keine Fotos an und bittet, sie separat per E-Mail zu senden. `display_errors` ausgeschaltet lassen (Off): Sonst schreibt PHP Warnungen in die Antworten, und das Formular kann sie nicht mehr lesen.
6. **Schutz vor Missbrauch** ist eingebaut:
   - ein unsichtbares Feld gegen einfache Bots. Ist es ausgefüllt, antwortet `anfrage.php` wie bei Erfolg, sendet aber nichts.
   - eine Mindestzeit: Der Browser misst, wie lange die Seite schon offen ist (unabhängig von der Uhr des Geräts), und sendet frühestens nach gut drei Sekunden. Kommt eine Anfrage schneller an, sendet `anfrage.php` nichts und antwortet mit einer Meldung, die das Formular samt E-Mail-Entwurf anzeigt.
   - höchstens 5 Anfragen pro Stunde von derselben IP-Adresse, bei IPv6 aus demselben /56-Netz (`'sperre_pro_stunde'`), und höchstens 30 pro Stunde von allen zusammen (`'sperre_gesamt_pro_stunde'`). 0 schaltet eine Grenze aus. Gezählt werden nur Anfragen, die bis zum Versand kommen.

   Gespeichert wird dafür nur ein Prüfwert der IP-Adresse mit den Zeitpunkten, nie die Adresse selbst; so steht es in Abschnitt 5 der Datenschutzerklärung. Die Liste liegt in einem privaten Ordner im temporären Verzeichnis des Servers, zusammen mit dem geheimen Schlüssel und einer leeren Sperrdatei (`sperre.lock`), über die sich gleichzeitige Aufrufe abstimmen. Ist eine Grenze eingeschaltet und die Liste dort nicht benutzbar (etwa nicht lesbar), bleibt der Versand aus; das Protokoll nennt dann «Versand bleibt ausgeschaltet: Sperrliste nicht benutzbar …». Lässt sich die Liste beim Senden nicht schreiben (etwa weil der Speicher voll ist), geht die Anfrage nicht hinaus: Das Formular bietet den E-Mail-Entwurf an, und das Protokoll nennt «Anfrage nicht gesendet: Sperrliste nicht benutzbar». Eine beschädigte Liste beginnt neu («Sperrliste beschaedigt, neu begonnen»). Werden beide Grenzen auf 0 gesetzt, speichert `anfrage.php` nichts mehr: Dann in Abschnitt 5 der Datenschutzerklärung den Absatz «Beim Versand über die Website begrenzt der Server …» entfernen und den Stand nachführen. Läuft die Website hinter einem Proxy oder CDN, kommen alle Anfragen scheinbar von derselben Adresse: dann `'sperre_pro_stunde'` erhöhen oder auf 0 setzen; die Gesamtgrenze schützt weiter.
7. **Testen:** Eine Anfrage mit mindestens einem Foto über die Website senden und im Postfach concretoswiss@gmail.com prüfen, auch im Spam-Ordner: Kommen Angaben und Foto an, und nennt der Hinweis beim Fotofeld die erwartete Zahl? Kommt nichts an: `'aktiv'` wieder auf false setzen und im PHP-Fehlerprotokoll nachsehen. `anfrage.php` schreibt dort nur Phase, SMTP-Code und kurze Hinweise ohne Werte, nie Formularangaben oder IP-Adressen. Steht `'aktiv'` auf false oder sind beide Grenzen 0, löscht der nächste Aufruf von `anfrage.php` die Sperrliste samt Schlüssel und Sperrdatei. Bleibt der Versand nur aus, weil ihm etwas fehlt (etwa das Passwort), bleiben sie erhalten; dann verschwinden nur die Einträge, die älter als eine Stunde sind.

**Kein PHP `mail()`.** `anfrage.php` sendet nur über angemeldetes SMTP mit dem Gmail-Konto. `mail()` bräuchte eine Absenderadresse der eigenen Domain, die Kontaktadresse bleibt aber concretoswiss@gmail.com. Mit einer Absenderadresse @gmail.com über einen fremden Server verstiesse der Versand gegen Googles Richtlinien für Absender («Don’t impersonate Gmail From: headers»), und solche Mails landen leicht im Spam. Bei Infomaniak ist `mail()` zudem standardmässig aus, nicht authentifiziert und auf höchstens 50 Mails in 24 Stunden begrenzt (FAQ 2150). Ein Eintrag `'versand'` aus einer älteren Konfiguration wird ignoriert; er kann gelöscht werden, sonst steht bei jedem Aufruf eine Zeile im Protokoll.

## Vorbereitete Texte für die Datenschutzerklärung

Nur einsetzen, wenn der Betrieb Infomaniak als Hosting und den Serverstandort Schweiz bestätigt hat.

**Abschnitt 3, «Hosting-Anbieter»,** statt des roten Platzhalters:

> Infomaniak Network SA, Rue Eugène Marziano 25, 1227 Les Acacias (Genf), Schweiz. Die Server der Website stehen in der Schweiz.

**Abschnitt 9:** Den roten Absatz zum Serverstandort löschen, wenn die Server in der Schweiz stehen. Andernfalls Land und Garantie nach Art. 16 DSG ergänzen.

Danach `Stand:` am Ende der Datenschutzerklärung nachführen.

## Was bewusst nicht vorbereitet ist

- Kein Tracking, keine Statistik, keine Cookies, keine fremden Schriften oder Skripte.
- Keine Umstellung auf eine andere E-Mail-Adresse als concretoswiss@gmail.com.
- Keine Angaben oder Platzhalter zu UID-Nummer, Betriebshaftpflicht oder SUVA.
- Keine Einträge in Suchmaschinen-Konten: Die Search Console von Google bräuchte eine Bestätigung über DNS, und das ist ein eigener Auftrag.
