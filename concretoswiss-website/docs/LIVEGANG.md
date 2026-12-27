# Livegang-Checkliste concretoswiss.ch

Stand: 24. Dezember 2026

Diese Liste beschreibt die Schritte bis zum Livegang. **Erledigt ist davon noch nichts.** Es wurde nichts veröffentlicht und nichts an Domain, DNS, Hosting, Zertifikat oder E-Mail-Konto geändert. Jeder Schritt am Server oder an einem Konto braucht einen eigenen Auftrag.

Die Kontaktadresse bleibt fest **concretoswiss@gmail.com**. Angaben zu UID-Nummer, Betriebshaftpflicht oder SUVA gibt es nicht; sie gehören nirgends auf die Website.

Die Hinweise auf Hilfeseiten von Infomaniak (FAQ-Nummern) und Google (Hilfe zu App-Passwörtern, SMTP und den Absenderrichtlinien) stammen aus deren öffentlichen Seiten, abgerufen am 21. Dezember 2026. Vor jedem Schritt dort nachsehen, ob sie noch so gelten.

## Ausgangslage (geprüft am 21. Dezember 2026)

- https://concretoswiss.ch/ zeigt eine Platzhalterseite des Hostings. Das Zertifikat ist selbst ausgestellt (CN=localhost); Browser warnen deshalb vor der Seite.
- Unterseiten, robots.txt, sitemap.xml und das Vorschaubild antworten mit 404: Die Website ist noch nicht hochgeladen.
- Die Website in diesem Projekt besteht aus einzelnen HTML-Seiten ohne Build-Schritt; diese Dateien sind die Quelle für den Server. Adressen mit `?seite=` gibt es nur in der Einzeldatei-Demo (rund 3,5 MB). Die Demo ist zum Zeigen gedacht und gehört nie auf den Server. Dass produktiv genau diese `.html`-Dateien hochgeladen werden, ist eine Annahme; der Betrieb bestätigt sie noch (Tabelle unten).
- Das Hosting ist sehr wahrscheinlich Webhosting von Infomaniak (Platzhalterseite), aber vom Betrieb nicht bestätigt. Offen sind Paket und Serverstandort.

## Was der Betrieb noch liefern oder bestätigen muss

| Angabe | Wo sie hinkommt | Wie |
| --- | --- | --- |
| Telefonnummer | Kopfzeile, Menü, Fusszeile und Leiste am Handy (alle Seiten samt Fehlerseite), Anfrage, Abschluss «Wenige Angaben genügen.» (Dienstleistungen, Referenzen, Wer wir sind), Steckbrief «Wer wir sind», Impressum, Datenschutz Abschnitt 5, JSON-LD | `tools/kontakt_eintragen.py` |
| WhatsApp: ja oder nein, allenfalls Nummer | Menü und Fusszeile (alle Seiten samt Fehlerseite), Startseite bei der Anfrage, Impressum, Datenschutz Abschnitte 5 und 9 | `tools/kontakt_eintragen.py`: mit `--whatsapp "NUMMER"` oder `--whatsapp-wie-telefon`; ohne WhatsApp `--ohne-whatsapp` (löscht die Plätze endgültig); solange offen nur `--telefon` (WhatsApp bleibt verborgen und vorbereitet) |
| Einsatzgebiet (Orte, Regionen) | Startseite bei «Projekt anfragen», Steckbrief «Wer wir sind», JSON-LD `areaServed` | von Hand, siehe README «Platzhalter und Entwurfsansicht» |
| Ablauf (alle drei Schritte, Entwurf) | Startseite, Abschnitt «Von der Anfrage bis zur Ausführung.» | Text bestätigen oder anpassen, dann freischalten |
| Hinweis zu Gebäuden vor 1990 | Dienstleistungen, Rückbau (Vorschlag) | bestätigen und freischalten, oder Block löschen; entscheiden, ob er auch bei Demontagen und Entkernungen stehen soll (dort nicht vorbereitet) |
| Echte Fotos; für Referenzen das Einverständnis der Auftraggeberin oder des Auftraggebers (Bilder und Ortsangabe) | Referenzen, Startseite «Aus der Praxis», «Wer wir sind» «Bei der Arbeit» | `tools/08_referenzbilder.py` (Referenzen) und `tools/09_fotoplatz.py` (Fotoplätze), siehe README |
| Hosting: Anbieter, Paket, Sitz, Serverstandort; wie lange Server-Logdateien aufbewahrt werden und ob der Anbieter selbst Cookies setzt | Datenschutz Abschnitte 3 und 9; setzt der Anbieter Cookies, zusätzlich die Aussagen «keine Cookies» in der Datenschutzerklärung («Kurz gesagt», Inhaltsverzeichnis, Abschnitt 4), im README und in dieser Checkliste | vorbereiteter Text unten; Cookie-Aussagen anpassen und von der Fachperson prüfen lassen |
| Produktive Dateien: Werden die einzelnen `.html`-Dateien hochgeladen (Adressen wie `/dienstleistungen.html`)? | canonical, `og:url`, `sitemap.xml`, interne Links, `.htaccess` | bestätigen; bei anderen Adressen diese Stellen anpassen |
| Einzeldatei-Demo (rund 3,5 MB) | nirgends: gehört nie auf den Server (Schritt 5, «Nie hochladen») | bestätigen |
| Schwerpunkt: eher Privatkundschaft, Firmen oder beides (B2C, B2B) | Startseite (Einstieg, Leistungen), Dienstleistungen «Passt, wenn …» | bestätigen; die Texte sprechen heute keine bestimmte Kundschaft an (Montage & Renovation nennt «Räume, Wohnungen, Gewerbeflächen») |
| Firmenname | Impressum | mit dem Handelsregisteramt des Kantons Luzern klären (Art. 945 OR) |
| Inhaltliche Bestätigungen: Zuordnung der Unterkategorien, Montage & Renovation, Angaben auf «Wer wir sind» samt Beschreibung des Zeichens, Leistungstexte «Passt, wenn …», Leitsatz «Präzision am Beton.», bei den Kernkompetenzen die Einleitung, der erste Satz jeder Karte und «Hilfreich für Ihre Anfrage» sowie Titel und Beschreibungen für Suchmaschinen | Startseite, Dienstleistungen, Referenzen, Wer wir sind | bestätigen oder anpassen; Einzelheiten in README «Offene Punkte vor der Veröffentlichung» |

Freiwillig für die Firmendaten (JSON-LD) der Startseite: Öffnungszeiten, Koordinaten und Preisrahmen. Nur eintragen, wenn der Betrieb sie wünscht und bestätigt (README «Domain und Vorschaubild»).

Freischalten heisst: beim betreffenden Element `data-platzhalter="…"` und `hidden` entfernen, bei WhatsApp `data-platzhalter` in `data-kontakt-inhalt` umbenennen, diese Kennung nur bei WhatsApp (README, «Platzhalter und Entwurfsansicht»). Bis dahin sind alle Plätze auf der Website unsichtbar, unter concretoswiss.ch wie unter jeder anderen Adresse, auch einer Vorschauadresse des Hosters. Sichtbar sind sie nur in der Entwurfsansicht, also lokal oder mit `?platzhalter` in der Adresse.

## P0: zwingend vor dem Livegang

1. **Hosting bestätigen.** Anbieter, Paket und Serverstandort klären. Ohne diese Angaben bleiben die beiden roten Platzhalter in der Datenschutzerklärung (Abschnitte 3 und 9) sichtbar.
2. **Datenschutzerklärung ergänzen.** Die Abschnitte 3 und 9 mit den bestätigten Angaben füllen (Vorlage unten). Danach `python3 tools/pruefen.py --livegang` ausführen: Zu den Rechtstexten darf kein FEHLER mehr erscheinen. Die WARNUNG zum verborgenen WhatsApp-Vermerk in Abschnitt 9 bleibt, solange WhatsApp offen ist (P1, «Telefon und WhatsApp»); wird WhatsApp eingetragen, wird der Vermerk sichtbar, und `pruefen.py --livegang` meldet ihn als FEHLER, bis eine Fachperson ihn ergänzt hat.
3. **Rechtstexte prüfen lassen.** Impressum und Datenschutzerklärung vor der Veröffentlichung von einer Fachperson prüfen lassen, mit den Angaben zum Hosting aus Schritt 2. Dabei auch die Empfänger in Abschnitt 8 der Datenschutzerklärung (zum Beispiel Treuhand, beigezogene Firmen) mit den tatsächlichen Abläufen abgleichen. Ändert sich dabei etwas, in `datenschutz.html` das Datum bei «Stand» und in `sitemap.xml` `lastmod` der geänderten Seiten nachführen.
4. **SSL-Zertifikat einrichten.** Im Infomaniak Manager das kostenlose Let's-Encrypt-Zertifikat für concretoswiss.ch und www.concretoswiss.ch einschalten (Infomaniak-FAQ 2130). Voraussetzung: Die Domain zeigt per DNS auf dieses Hosting. Prüfen: https://concretoswiss.ch/ lädt ohne Warnung, das Zertifikat lautet nicht mehr auf «localhost».
5. **Dateien hochladen** in den Web-Ordner der Website, Struktur unverändert:

   | Hochladen | Nie hochladen |
   | --- | --- |
   | `index.html`, `dienstleistungen.html`, `referenzen.html`, `wer-wir-sind.html`, `impressum.html`, `datenschutz.html`, `404.html` | `README.md` und alle anderen `*.md` |
   | `assets/` (ganzer Ordner) | `docs/`, `tools/`, `logo/` |
   | `robots.txt`, `sitemap.xml`, `.htaccess` | `.git/`, `.gitignore`, `__pycache__/` |
   | `anfrage.php` (nur wenn PHP läuft; Versand bleibt aus, bis er eingeschaltet wird) | die Einzeldatei-Demo |
   | | `anfrage-konfig.php` mit Passwort: gehört eine Ebene **über** den Web-Ordner |

   `tools/pruefen.py` zeigt am Schluss dieselbe Liste und warnt bei Dateien, die nicht auf den Server gehören.
6. **Platzhalterseite ersetzen.** Die Startseite des Hostings wird durch die hochgeladene `index.html` ersetzt. Liegt im Web-Ordner eine andere Startdatei des Anbieters (etwa `index.php`), diese entfernen, sonst zeigt der Server weiter die Platzhalterseite.
7. **Nach dem Hochladen prüfen.** Erst mit http, sobald das Zertifikat läuft auch mit https:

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

   Sobald https läuft, zusätzlich:

   - **Lighthouse** (Chrome, Entwicklerwerkzeuge) oder **PageSpeed Insights** (pagespeed.web.dev) mit `https://concretoswiss.ch/` und mindestens einer Unterseite, am Handy und am Desktop, mit allen vier Bereichen: Leistung, Barrierefreiheit, Best Practices und SEO. Meldungen zu https oder zu gemischten Inhalten («Mixed Content») dürfen nicht vorkommen.
   - **HTML-Prüfung** mit dem Nu Html Checker (validator.w3.org/nu), Prüfung über die Adresse, für alle 7 Seiten: `https://concretoswiss.ch/`, `/dienstleistungen.html`, `/referenzen.html`, `/wer-wir-sind.html`, `/impressum.html`, `/datenschutz.html` und `/404.html` (direkt aufgerufen antwortet die Fehlerseite mit 200). Erwartet: keine Fehler und keine Warnungen (lokal mit dem Nu Html Checker 26.11.20 geprüft: keine Meldungen).
   - **Test für Rich-Suchergebnisse** von Google (search.google.com/test/rich-results) mit der Startseite: Er soll die Firmendaten (JSON-LD) ohne Fehler lesen. Hinweise auf fehlende empfohlene Angaben wie Telefon oder Öffnungszeiten sind kein Fehler; diese Felder bleiben leer, bis sie bestätigt sind (README «Domain und Vorschaubild»).
   - **Externe Links** von Hand öffnen: Instagram (Fusszeile aller Seiten, Impressum, Wer wir sind), policies.google.com (Datenschutzerklärung, Abschnitte 6 und 9) und edoeb.admin.ch (Abschnitt 14). Jeder Link muss die erwartete Seite zeigen.
8. **Prüfwerkzeug vor jedem Hochladen:** `python3 tools/pruefen.py --livegang` im Ordner der Website. Es liest nur und ändert nichts. Ergebnis ohne Fehler, sonst nicht hochladen. Platzhaltertext, der nach dem Freischalten sichtbar geblieben ist, meldet es immer als Fehler, auch ohne `--livegang`. Es vergleicht ausserdem die Hashes der Inline-`<script>`-Elemente, die der Browser gegen die CSP prüft (auf der Website die Skripte im Kopf der Seiten), mit der CSP-Zeile in `.htaccess` (siehe P2, «Sicherheits-Header»; Einzelheiten in `tools/README.md`).

## P1: bald nach dem Livegang

- **Eine Hauptadresse.** Prüfen, ob http, www und concretoswiss.com schon von selbst auf https://concretoswiss.ch/ weiterleiten (Infomaniak-FAQ 1961). Wenn nicht: Block 3a in `.htaccess` einschalten. Voraussetzungen und Test stehen direkt im Block. concretoswiss.com muss dafür auf dasselbe Hosting zeigen, und das Zertifikat muss die .com-Adressen abdecken. Alternativ die .com-Domain im Manager als Weiterleitung auf https://concretoswiss.ch/ einrichten.
- **HSTS:** keinen eigenen Header setzen. Infomaniak setzt ihn nach dem Einschalten von SSL selbst (FAQ 2133).
- **Telefon und WhatsApp** eintragen, sobald bestätigt. Zuerst als Probelauf:

  ```bash
  python3 tools/kontakt_eintragen.py --telefon "NUMMER"
  ```

  Stimmt der angezeigte Diff, denselben Befehl mit `--schreiben` wiederholen. Ist WhatsApp noch offen, nichts weiter angeben: `--telefon` allein lässt die WhatsApp-Plätze verborgen und vorbereitet. Für WhatsApp `--whatsapp "NUMMER"` oder `--whatsapp-wie-telefon` anhängen. Dann erscheint in der Datenschutzerklärung Abschnitt 9 ein roter Prüfvermerk. Er muss vor dem nächsten Hochladen von einer Fachperson ergänzt werden; dabei nur den Text ersetzen und `data-kontakt-inhalt="whatsapp"` am Absatz stehen lassen. `python3 tools/pruefen.py --livegang` meldet ihn bis dahin als FEHLER (P0, Schritt 8). Ohne WhatsApp entfernt `python3 tools/kontakt_eintragen.py --ohne-whatsapp` (Probelauf, dann mit `--schreiben`) alle WhatsApp-Stellen. **Das ist endgültig:** Ein späteres `--whatsapp` endet mit Exit-Code 2 und schreibt nichts; die Stellen kommen nur aus der Versionsgeschichte zurück (README «Telefon und WhatsApp eintragen»). Nach jedem Lauf mit `--schreiben`, ob mit `--telefon`, `--whatsapp`, `--whatsapp-wie-telefon` oder `--ohne-whatsapp`: in `datenschutz.html` das Datum bei «Stand» und in `sitemap.xml` `lastmod` der geänderten Seiten nachführen (`404.html` steht nicht in der Sitemap).
- **Einsatzgebiet, Ablauf, Hinweis ältere Gebäude:** wie in der Tabelle oben.
- **Formular-Versand über die Website einschalten** (Abschnitt unten). Bis dahin öffnet das Formular einen E-Mail-Entwurf; das funktioniert ohne Server.

## P2: laufend

- **Echte Fotos und Referenzen** einsetzen (README «Referenzen ergänzen», «Echte Fotos einsetzen»). Beim ersten Projekt in `referenzen.html` den Satz «Erste Projektbeispiele folgen.» aus `description` und `og:description` streichen; Werkzeug 08 erinnert daran. Der Satz «Die ersten Beispiele folgen.» in der Einleitung verschwindet von selbst.
- **Sitemap:** Bei inhaltlichen Änderungen `lastmod` in `sitemap.xml` nachführen.
- **Rechtstexte:** Impressum und Datenschutzerklärung erneut von einer Fachperson prüfen lassen, wenn WhatsApp oder der Versand über die Website dazukommt (die erste Prüfung steht unter P0, Schritt 3).
- **Sicherheits-Header (CSP):** Die Zeile in `.htaccess` Abschnitt 4 ist vorbereitet und auskommentiert. Sie enthält schon die Hashes der Skripte im Kopf der Seiten (einen für `index.html`, einen für die übrigen Seiten samt `404.html`) und erlaubt Formulare nur an die eigene Adresse (`form-action 'self'`). Jede Änderung an einem dieser Skripte ändert seinen Hash. `tools/pruefen.py` vergleicht die Hashes bei jedem Lauf: Passt einer nicht mehr, meldet es eine WARNUNG, solange die Zeile auskommentiert ist oder als `Content-Security-Policy-Report-Only` nur meldet, und einen FEHLER, sobald sie als `Content-Security-Policy` blockiert. Eingeschaltet wird die Zeile zuerst als `Content-Security-Policy-Report-Only` (meldet nur, blockiert nichts), mit dem Test, der in `.htaccess` beschrieben ist; erst wenn alle Seiten samt Anfrageformular ohne Meldung laufen, als `Content-Security-Policy`.

## Formular-Versand über die Website einschalten

Empfohlen ist der Versand über das Gmail-Konto selbst: Absender und Empfänger sind concretoswiss@gmail.com, «Antwort an» ist die Adresse der anfragenden Person. So bleibt es bei der festen Adresse, und es braucht kein weiteres Postfach.

1. **Voraussetzungen:** PHP 8.1 oder neuer für die Website (im Manager einstellbar; getestet ist `anfrage.php` mit PHP 8.3, für 8.1 nur der Code durchgesehen, darum möglichst eine aktuelle Version wählen), https funktioniert (P0, Schritt 4).
2. **App-Passwort bei Google erstellen.** Laut Google-Hilfe (support.google.com/accounts/answer/185833) braucht es dafür die Bestätigung in zwei Schritten. App-Passwörter gibt es nicht für Konten von Arbeit oder Schule, nicht mit dem Erweiterten Sicherheitsprogramm und nicht, wenn die Bestätigung in zwei Schritten nur mit Sicherheitsschlüsseln läuft. Google selbst empfiehlt App-Passwörter nur, wenn es nicht anders geht.
3. **SMTP-Zugang:** `smtp.gmail.com`, Port 587 (STARTTLS) oder 465 (TLS von Anfang an). Anmeldung mit der vollen Adresse und dem App-Passwort (laut Google-Hilfe «Send email from a printer, scanner, or app»; vor dem Einrichten dort prüfen). `anfrage.php` sendet nur mit Anmeldung: Benutzer (`'smtp_benutzer'`) und Passwort (`'smtp_passwort'`) sind beide Pflicht, für jeden SMTP-Server. Ein Wert nur aus Leerzeichen gilt als fehlend, auch aus geschützten oder unsichtbaren Leerzeichen (etwa U+00A0 oder U+200B), wie sie beim Einfügen aus einer Webseite mitkommen können. In der Konfiguration genügt der Port: Die Vorgabe `'smtp_verschluesselung' => 'auto'` wählt die Verschlüsselung danach.
4. **Konfiguration anlegen:** `docs/anfrage-konfig.beispiel.php` kopieren und `anfrage-konfig.php` nennen. Darin `'aktiv' => true` und das App-Passwort bei `'smtp_passwort'` eintragen; der Benutzer `'smtp_benutzer'` ist in der Vorlage schon auf concretoswiss@gmail.com gesetzt. Die Datei auf dem Server eine Ebene **über** den Web-Ordner legen, nie ins Git-Repository. Fehlt dem Versand etwas oder ist ein Wert ungültig, bleibt er von selbst ausgeschaltet: Das Formular öffnet weiter den E-Mail-Entwurf, und das PHP-Fehlerprotokoll nennt, was fehlt, ohne Werte, zum Beispiel «Versand bleibt ausgeschaltet: smtp_passwort fehlt» oder «Versand bleibt ausgeschaltet: smtp_benutzer fehlt».
5. **PHP-Einstellungen:** Das Formular nimmt bis 5 Fotos, je höchstens 8 MB und zusammen 15 MB. Die meisten Fotos verkleinert der Browser vorher. Im Manager (FAQ 2158) `file_uploads` eingeschaltet lassen (On), `upload_max_filesize` auf mindestens 8M, `post_max_size` auf mindestens 16M und `max_file_uploads` auf mindestens 5 setzen (mindestens so viel wie `'max_dateien'`). Liegen die Werte tiefer, meldet `anfrage.php` dem Formular die kleineren Grenzen: Der Hinweis beim Fotofeld nennt die Zahl, und sind Fotos zu gross, nennt das Formular die Grössen. Ist `file_uploads` aus, `max_file_uploads` 0, `upload_max_filesize` unter 1M oder `post_max_size` unter 1M plus 64 KB, bietet das Formular keine Fotos an und bittet, sie separat per E-Mail zu senden. `memory_limit` auf mindestens 128M lassen oder setzen (die Vorgabe von PHP): Gemessen mit PHP 8.3 und Fotos bis zusammen 15 MB brauchte eine Anfrage bis rund 54 MB, mit einer Sperrliste knapp unter 4 MB (nur ohne Gesamtgrenze möglich) bis rund 85 MB; mit 64M brachen die meisten Anfragen mit so grosser Liste ab. Reicht der Speicher nicht, geht die Anfrage nicht hinaus: Das Formular meldet einen Fehler und bietet den E-Mail-Entwurf an, und das PHP-Fehlerprotokoll nennt «Allowed memory size of … bytes exhausted» (Einzelheiten in `docs/anfrage-konfig.beispiel.php`, Abschnitt «Fotos»). `display_errors` ausgeschaltet lassen (Off): Sonst schreibt PHP Warnungen in die Antworten, und das Formular kann sie nicht mehr lesen. `log_errors` eingeschaltet lassen (On) und das Protokoll ausserhalb des Web-Ordners führen: Die Meldungen von `anfrage.php` (etwa «Versand bleibt ausgeschaltet: …») stehen nur dort.
6. **Schutz vor Missbrauch** ist eingebaut:
   - ein unsichtbares Feld gegen einfache Bots. Ist es ausgefüllt, antwortet `anfrage.php` wie bei Erfolg, sendet aber nichts.
   - eine Mindestzeit: Der Browser misst, wie lange die Seite schon offen ist (unabhängig von der Uhr des Geräts), und sendet frühestens nach gut drei Sekunden. Kommt eine Anfrage schneller an, sendet `anfrage.php` nichts und antwortet mit einer Meldung, die das Formular samt E-Mail-Entwurf anzeigt.
   - höchstens 5 Anfragen pro Stunde von derselben IP-Adresse, bei IPv6 aus demselben /56-Netz (`'sperre_pro_stunde'`), und höchstens 30 pro Stunde von allen zusammen (`'sperre_gesamt_pro_stunde'`). 0 schaltet eine Grenze aus. Gezählt werden nur Anfragen, die bis zum Versand kommen.

   Gespeichert wird dafür nur ein Prüfwert der IP-Adresse mit den Zeitpunkten, nie die Adresse selbst; so steht es in Abschnitt 5 der Datenschutzerklärung (zum Fall, dass nur `'sperre_pro_stunde'` auf 0 steht, siehe unten). Die Liste liegt in einem privaten Ordner im temporären Verzeichnis des Servers, zusammen mit dem geheimen Schlüssel und einer leeren Sperrdatei (`sperre.lock`), über die sich gleichzeitige Aufrufe abstimmen. Ist eine Grenze eingeschaltet und die Liste dort nicht benutzbar (etwa nicht lesbar), bleibt der Versand aus; das Protokoll nennt dann «Versand bleibt ausgeschaltet: Sperrliste nicht benutzbar …». Lässt sich die Liste beim Senden nicht schreiben (etwa weil der Speicher voll ist), geht die Anfrage nicht hinaus: Das Formular bietet den E-Mail-Entwurf an, und das Protokoll nennt «Anfrage nicht gesendet: Sperrliste nicht benutzbar». Eine beschädigte Liste beginnt neu («Sperrliste beschaedigt, neu begonnen»), ebenso eine Liste, die grösser als 4 MB wird («Sperrliste zu gross, neu begonnen»). Ohne Gesamtgrenze (`'sperre_gesamt_pro_stunde' => 0`) kann das bei sehr vielen Absendern geschehen. Werden beide Grenzen auf 0 gesetzt, speichert `anfrage.php` nichts mehr: Dann in Abschnitt 5 der Datenschutzerklärung den Absatz «Beim Versand über die Website begrenzt der Server …» entfernen und den Stand nachführen. Läuft die Website hinter einem Proxy oder CDN, kommen alle Anfragen scheinbar von derselben Adresse: dann `'sperre_pro_stunde'` erhöhen oder auf 0 setzen; die Gesamtgrenze schützt weiter.

   Steht nur `'sperre_pro_stunde'` auf 0, bildet `anfrage.php` keinen Wert aus der IP-Adresse und speichert nur die Zeitpunkte aller Anfragen, unter einem neutralen Eintrag; den geheimen Schlüssel legt es weiterhin an. Prüfwerte von vor der Umstellung bleiben in der Liste, bis sie älter als eine Stunde sind und `anfrage.php` danach wieder aufgerufen wird (etwa beim Öffnen der Startseite). Erst dann in Abschnitt 5 der Datenschutzerklärung diesen Satz

   > Dafür speichert er einen Prüfwert, den er mit einem geheimen Schlüssel aus Ihrer IP-Adresse bildet (Hashwert; bei IPv6 aus dem Netzbereich der Adresse), und die Zeitpunkte Ihrer Anfragen, nicht aber die IP-Adresse selbst oder Ihre Angaben.

   durch diesen ersetzen

   > Dafür speichert er nur die Zeitpunkte aller Anfragen, nicht aber Ihre IP-Adresse, einen daraus gebildeten Wert oder Ihre Angaben.

   Weil dieser Satz keinen Schlüssel mehr nennt, im selben Absatz auch diesen Satz

   > Schalten wir den Versand über die Website oder die Begrenzung aus, löscht er die Liste samt Schlüssel.

   durch diesen ersetzen

   > Schalten wir den Versand über die Website oder die Begrenzung aus, löscht er die Liste und den dazugehörigen technischen Schlüssel.

   Danach den Stand nachführen. Wird `'sperre_pro_stunde'` später wieder eingeschaltet, gelten wieder beide ursprünglichen Sätze; dann beide zusammen mit dem Wiedereinschalten wieder einsetzen und den Stand nachführen.
7. **Testen:** Eine Anfrage mit mindestens einem Foto über die Website senden und im Postfach concretoswiss@gmail.com prüfen, auch im Spam-Ordner: Kommen Angaben und Foto an, und nennt der Hinweis beim Fotofeld die erwartete Zahl? Kommt nichts an: `'aktiv'` wieder auf false setzen und im PHP-Fehlerprotokoll nachsehen. `anfrage.php` schreibt dort nur Phase, SMTP-Code und kurze Hinweise ohne Werte, nie Formularangaben oder IP-Adressen. Steht `'aktiv'` auf false oder sind beide Grenzen 0, löscht der nächste Aufruf von `anfrage.php` die Sperrliste samt Schlüssel und Sperrdatei. Bleibt der Versand nur aus, weil ihm etwas fehlt (etwa das Passwort), bleiben sie erhalten; dann verschwinden nur die Einträge, die älter als eine Stunde sind.

**Kein PHP `mail()`.** `anfrage.php` sendet nur über SMTP mit Anmeldung (Benutzer und Passwort, siehe Schritte 3 und 4) mit dem Gmail-Konto; ohne Anmeldung sendet es nichts. `mail()` bräuchte eine Absenderadresse der eigenen Domain, die Kontaktadresse bleibt aber concretoswiss@gmail.com. Mit einer Absenderadresse @gmail.com über einen fremden Server verstiesse der Versand gegen Googles Richtlinien für Absender («Don’t impersonate Gmail From: headers»), und solche Mails landen leicht im Spam. Bei Infomaniak ist `mail()` zudem standardmässig aus, nicht authentifiziert und auf höchstens 50 Mails in 24 Stunden begrenzt (FAQ 2150). Ein Eintrag `'versand'` aus einer älteren Konfiguration wird ignoriert; er kann gelöscht werden, sonst steht bei jedem Aufruf eine Zeile im Protokoll.

## Vorbereitete Texte für die Datenschutzerklärung

Nur einsetzen, wenn der Betrieb Infomaniak als Hosting und den Serverstandort Schweiz bestätigt hat.

**Abschnitt 3, «Hosting-Anbieter»,** statt des roten Platzhalters und des Punkts direkt danach:

> Infomaniak Network SA, Rue Eugène Marziano 25, 1227 Les Acacias (Genf), Schweiz. Die Server der Website stehen in der Schweiz.

Für die Adresse ist im Projekt keine Quelle festgehalten: vor dem Einsetzen mit dem aktuellen Impressum von Infomaniak und dem Vertrag abgleichen, den Serverstandort mit dem gewählten Paket.

**Abschnitt 9:** Den roten Absatz zum Serverstandort löschen, wenn die Server in der Schweiz stehen. Andernfalls Land und Garantie nach Art. 16 DSG ergänzen.

Danach `Stand:` am Ende der Datenschutzerklärung nachführen.

## Was bewusst nicht vorbereitet ist

- Kein Tracking, keine Statistik, keine Cookies, keine fremden Schriften oder Skripte.
- Keine Umstellung auf eine andere E-Mail-Adresse als concretoswiss@gmail.com.
- Keine Angaben oder Platzhalter zu UID-Nummer, Betriebshaftpflicht oder SUVA.
- Keine Einträge in Suchmaschinen-Konten: Die Search Console von Google bräuchte eine Bestätigung über DNS, und das ist ein eigener Auftrag.
