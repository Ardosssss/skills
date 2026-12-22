<?php
/*
 * Vorlage für die private Konfiguration von anfrage.php
 * =====================================================
 *
 * Diese Beispieldatei enthält absichtlich KEIN Passwort und gehört zur
 * Dokumentation (der Ordner docs/ wird nicht auf den Webserver geladen).
 *
 * So richten Sie den Versand ein:
 *
 * 1. Kopieren Sie diese Datei und nennen Sie die Kopie «anfrage-konfig.php».
 *
 * 2. Legen Sie die Kopie am besten EINEN ORDNER ÜBER dem Web-Ordner ab, also
 *    neben (nicht in) den Ordner, in dem index.html und anfrage.php liegen.
 *    Dort ist sie über das Internet nicht abrufbar. anfrage.php sucht in
 *    dieser Reihenfolge:
 *      a) ein Ordner über dem Web-Ordner: …/anfrage-konfig.php   (empfohlen)
 *      b) im Web-Ordner neben anfrage.php: …/web/anfrage-konfig.php
 *    Die erste gefundene Datei gilt.
 *
 * 3. Die echte Datei «anfrage-konfig.php» enthält ein Passwort:
 *    - NIE ins Git-Repository aufnehmen (auch nicht in docs/),
 *    - nicht per E-Mail oder Chat weitergeben,
 *    - nur direkt auf dem Webserver anlegen.
 *
 * 4. Tragen Sie unten bei 'smtp_passwort' das App-Passwort von Google ein
 *    (siehe Hinweise weiter unten) und setzen Sie 'aktiv' auf true.
 *    'smtp_benutzer' enthält schon die volle Gmail-Adresse. Beide Angaben
 *    sind Pflicht: Fehlt eine, bleibt der Versand ausgeschaltet.
 *
 * 5. Senden Sie über das Formular auf der Website eine Testanfrage und prüfen
 *    Sie, ob sie im Postfach concretoswiss@gmail.com ankommt. Kommt nichts an,
 *    setzen Sie 'aktiv' wieder auf false und sehen im PHP-Fehlerprotokoll des
 *    Hostings nach: anfrage.php schreibt dort nur die Phase und den
 *    SMTP-Antwortcode (zum Beispiel «Versand fehlgeschlagen (Phase auth,
 *    SMTP-Code 535)» = Anmeldung abgelehnt) sowie kurze Hinweise ohne Werte
 *    (etwa fehlende oder ungültige Konfigurationsschlüssel, eine nicht
 *    benutzbare, beschädigte oder zu grosse Sperrliste), nie Angaben aus dem
 *    Formular oder IP-Adressen.
 *    Bleibt das Formular nach dem Einschalten beim E-Mail-Entwurf, fehlt dem
 *    Versand etwas (zum Beispiel das Passwort). Auch das steht im
 *    Fehlerprotokoll: «Versand bleibt ausgeschaltet: …».
 *
 * Solange 'aktiv' false ist, bleibt das Formular beim bisherigen Weg: Es
 * öffnet einen E-Mail-Entwurf im E-Mail-Programm der Besucherin oder des
 * Besuchers.
 *
 * Es müssen nur die Werte in der Datei stehen, die Sie ändern möchten; alle
 * anderen Werte kommen aus dem Konfigurationsblock oben in anfrage.php.
 * Ein ungültiger Wert wird im Fehlerprotokoll gemeldet und schaltet den
 * Versand vorsichtshalber aus. Dasselbe gilt, wenn 'aktiv' true ist, dem
 * Versand aber etwas fehlt (etwa das Passwort oder eine benutzbare
 * Sperrliste, siehe «Schutz vor Missbrauch»).
 *
 *
 * Versand über Gmail (der einzige Weg)
 * ------------------------------------
 * anfrage.php meldet sich mit dem Gmail-Konto selbst beim SMTP-Server von
 * Google an. Die Anfrage kommt von concretoswiss@gmail.com an
 * concretoswiss@gmail.com; «Antworten» geht an die Adresse der Besucherin
 * oder des Besuchers (Reply-To). Es braucht kein weiteres Postfach.
 * Ohne Anmeldung sendet anfrage.php nie, zu keinem Server: 'smtp_benutzer'
 * und 'smtp_passwort' sind Pflicht. Fehlt eines (auch ein Wert nur aus
 * Leerzeichen gilt als fehlend), bleibt der Versand ausgeschaltet, und das
 * Fehlerprotokoll meldet «Versand bleibt ausgeschaltet: smtp_benutzer fehlt»
 * bzw. «… smtp_passwort fehlt».
 *
 * - Server: smtp.gmail.com, Port 587 mit STARTTLS oder Port 465 mit
 *   implizitem TLS; Anmeldung mit der vollen Adresse und einem App-Passwort.
 *   Quelle: Seite «Send email from a printer, scanner, or app» der
 *   Google-Hilfe (laut Google-Hilfe, vor dem Einrichten prüfen).
 * - App-Passwort (support.google.com/accounts/answer/185833): setzt die
 *   Bestätigung in zwei Schritten voraus und ist nicht verfügbar für Arbeits-
 *   oder Schulkonten, mit dem Erweiterten Schutz oder wenn die Bestätigung in
 *   zwei Schritten nur mit Sicherheitsschlüsseln eingerichtet ist. Google
 *   schreibt dazu, App-Passwörter «aren't recommended and are unnecessary in
 *   most cases».
 * - Wird das App-Passwort mit Leerzeichen eingefügt, entfernt anfrage.php
 *   diese beim Versand über smtp.gmail.com selbst.
 *
 * Die PHP-Funktion mail() bietet anfrage.php bewusst nicht an: Sie bräuchte
 * eine Absenderadresse der eigenen Domain, die Kontaktadresse bleibt aber
 * concretoswiss@gmail.com. Mit der Gmail-Adresse als Absender verstiesse
 * mail() gegen die Absenderrichtlinien von Google, und die
 * Datenschutzerklärung beschreibt den Versand über das Gmail-Konto. Einen
 * Eintrag 'versand' aus einer älteren Fassung dieser Vorlage übergeht
 * anfrage.php (mit einem Hinweis im Fehlerprotokoll); er kann gelöscht werden.
 *
 *
 * Fotos
 * -----
 * Damit Fotos mitgehen, muss in den PHP-Einstellungen des Hostings
 * file_uploads eingeschaltet sein (On), und max_file_uploads muss mindestens
 * so gross sein wie 'max_dateien'. Ist file_uploads aus oder max_file_uploads
 * 0, meldet anfrage.php dem Formular 0 Fotos, und das Formular bietet keine
 * Fotos an.
 * Damit Fotos bis zu den eingestellten Grössen ankommen, müssen auch die
 * übrigen PHP-Einstellungen genügen: upload_max_filesize mindestens so gross
 * wie 'max_datei_mb' (z. B. 8M) und post_max_size etwas grösser als
 * 'max_gesamt_mb' (z. B. 16M). Sind sie kleiner, meldet anfrage.php
 * automatisch die kleineren Werte an das Formular. Liegt upload_max_filesize
 * unter 1M oder post_max_size unter 1M plus 64 KB (Reserve für die Angaben),
 * meldet anfrage.php 0 Fotos, und das Formular bietet keine an.
 * Speicher: memory_limit sollte mindestens 128M betragen (die Vorgabe von
 * PHP). Gemessen mit PHP 8.3 und Fotos bis zusammen 15 MB (Vorgabe unten)
 * brauchte eine Anfrage bis rund 54 MB, mit einer Sperrliste aus 10 000
 * Einträgen (Höchstwert mit Gesamtgrenze) bis rund 62 MB und mit einer
 * Sperrliste knapp unter 4 MB (nur ohne Gesamtgrenze möglich, siehe «Schutz
 * vor Missbrauch») bis rund 85 MB. Mit 64M brachen die meisten Anfragen mit
 * einer so grossen Liste ab. Reicht der Speicher nicht, beendet PHP die
 * Anfrage mittendrin: Sie geht nicht hinaus, das Formular meldet einen
 * Fehler und bietet den E-Mail-Entwurf an, und das Fehlerprotokoll nennt
 * «Allowed memory size of … bytes exhausted» mit Datei und Zeile, ohne
 * Angaben aus dem Formular. Bricht sie erst beim Senden ab, zählt sie für
 * die Sperre schon mit. Wer 'max_gesamt_mb' erhöht, braucht entsprechend
 * mehr Speicher: Mit 30 (Fotos bis zusammen 30 MB) waren es bis rund 88 MB,
 * mit einer Sperrliste knapp unter 4 MB bis rund 118 MB.
 *
 *
 * Schutz vor Missbrauch (Sperre)
 * ------------------------------
 * Zwei Grenzen gelten zusammen, beide pro Stunde: 'sperre_pro_stunde' für
 * Anfragen von derselben Adresse und 'sperre_gesamt_pro_stunde' für alle
 * Anfragen zusammen. Wer eine Grenze erreicht, erhält den Hinweis, es später
 * noch einmal zu versuchen, und einen E-Mail-Entwurf als Ersatzweg. Gezählt
 * werden nur Anfragen, die bis zum Versand kommen.
 * Für die Sperre legt anfrage.php im temporären Ordner des Servers einen
 * privaten Ordner an, mit der Sperrliste, einem geheimen Schlüssel und einer
 * leeren Sperrdatei, über die sich gleichzeitige Aufrufe abstimmen. Ist
 * mindestens eine Grenze eingeschaltet und die Sperrliste nicht benutzbar
 * (kein privater Ordner, keine Sperrdatei, kein Schlüssel oder eine Liste,
 * die sich nicht lesen lässt), bleibt der Versand ausgeschaltet: Das
 * Formular öffnet den E-Mail-Entwurf, und das Fehlerprotokoll meldet
 * «Versand bleibt ausgeschaltet: Sperrliste nicht benutzbar …». Lässt sich
 * die Liste beim Senden nicht schreiben, geht die Anfrage nicht hinaus; das
 * Formular bietet den E-Mail-Entwurf an, und das Fehlerprotokoll meldet
 * «Anfrage nicht gesendet: Sperrliste nicht benutzbar». Ist der Inhalt der
 * Liste beschädigt, beginnt sie neu («Sperrliste beschaedigt, neu
 * begonnen»). Wird die Liste grösser als 4 MB, beginnt sie ebenfalls neu
 * (Protokoll «Sperrliste zu gross, neu begonnen»); ohne Gesamtgrenze (0) kann
 * das bei sehr vielen Absendern geschehen. Sind beide Grenzen 0, gibt es
 * keine Begrenzung und keine Sperrliste.
 * Einträge, die älter als eine Stunde sind, entfernt jeder Aufruf von
 * anfrage.php. Steht 'aktiv' nicht auf true oder sind beide Grenzen 0,
 * löscht der nächste Aufruf die Sperrliste samt Schlüssel und Sperrdatei.
 * Schaltet anfrage.php den Versand dagegen nur aus, weil ihm etwas fehlt
 * (etwa das Passwort) oder weil sich diese Datei nicht auswerten lässt (etwa
 * wegen eines Tippfehlers), bleiben Liste und Schlüssel erhalten; dann
 * verschwinden nur die Einträge, die älter als eine Stunde sind.
 */

return [
    // Erst nach erfolgreichem Test auf true setzen.
    'aktiv'                    => false,

    // Fest vorgegeben: Empfang und Absender ist das Gmail-Konto.
    'empfaenger'               => 'concretoswiss@gmail.com',
    'absender'                 => 'concretoswiss@gmail.com',
    'absender_name'            => 'Website T&G ConcretoSwiss',

    // Gmail-SMTP: Port 587 (STARTTLS) oder Port 465 (implizites TLS).
    // 'auto' wählt die Verschlüsselung nach dem Port; wer den Port ändert,
    // muss hier nichts anpassen. 'keine' (unverschlüsselt) ist nur für einen
    // Testserver auf demselben Rechner erlaubt (127.0.0.1, ::1, localhost)
    // und schaltet den Versand sonst aus. Auch ein solcher Testserver muss
    // eine Anmeldung anbieten (AUTH PLAIN oder LOGIN).
    'smtp_host'                => 'smtp.gmail.com',
    'smtp_port'                => 587,
    'smtp_verschluesselung'    => 'auto',

    // Pflicht: die volle Gmail-Adresse für die Anmeldung. Leer bleibt der
    // Versand ausgeschaltet («Versand bleibt ausgeschaltet: smtp_benutzer
    // fehlt»).
    'smtp_benutzer'            => 'concretoswiss@gmail.com',

    // Pflicht: Hier trägt der Inhaber das App-Passwort von Google ein – nur in
    // der privaten Datei anfrage-konfig.php auf dem Webserver, nie im
    // Repository. Leer bleibt der Versand ausgeschaltet («Versand bleibt
    // ausgeschaltet: smtp_passwort fehlt»).
    'smtp_passwort'            => '',

    // Leer lassen. Nur für lokale Tests mit einem selbst signierten Zertifikat.
    'smtp_cafile'              => '',

    // Fotos: Anzahl, Grösse pro Foto und Grösse insgesamt (in MB).
    // Fotos gehen nur mit, wenn file_uploads auf dem Server eingeschaltet ist
    // (siehe «Fotos» oben); sonst bietet das Formular keine Fotos an.
    'max_dateien'              => 5,
    'max_datei_mb'             => 8,
    'max_gesamt_mb'            => 15,

    // Höchstens so viele Anfragen pro Stunde von derselben Adresse (0 bis
    // 1000; 0 schaltet diese Grenze aus). Eine IPv4-Adresse zählt einzeln;
    // bei IPv6 zählt das ganze /56-Netz als eine Adresse, denn
    // Privatanschlüsse erhalten oft ein /56 oder /48. Gespeichert wird nur
    // ein Prüfwert, nie die Adresse selbst. Läuft die Website hinter einem
    // Proxy oder CDN, scheinen alle Anfragen von wenigen Adressen zu kommen;
    // dann die Zahl erhöhen oder 0 setzen. Steht nur diese Grenze auf 0, bildet
    // anfrage.php keinen Wert aus der IP-Adresse mehr und speichert nur die
    // Zeitpunkte aller Anfragen. Sobald die Prüfwerte von vorher gelöscht
    // sind, die Sätze zum Prüfwert und zum Löschen in Abschnitt 5 der
    // Datenschutzerklärung ersetzen, wie es docs/LIVEGANG.md im Abschnitt
    // «Formular-Versand über die Website einschalten», Schritt 6, beschreibt,
    // und den Stand nachführen.
    // Ist diese oder die folgende Grenze eingeschaltet und die Sperrliste nicht
    // benutzbar, bleibt der Versand ausgeschaltet (siehe «Schutz vor
    // Missbrauch» oben).
    'sperre_pro_stunde'        => 5,

    // Höchstens so viele Anfragen pro Stunde von allen Adressen zusammen (0 bis
    // 10000; 0 schaltet diese Grenze aus). Sie bremst auch Angreifer mit
    // vielen Adressen. Ohne sie (0) kann die Sperrliste bei sehr vielen
    // Absendern grösser als 4 MB werden und beginnt dann neu (siehe «Schutz
    // vor Missbrauch» oben). Sind beide Grenzen 0, gibt es keine Begrenzung.
    'sperre_gesamt_pro_stunde' => 30,
];
