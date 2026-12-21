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
 *
 * 5. Senden Sie über das Formular auf der Website eine Testanfrage und prüfen
 *    Sie, ob sie im Postfach concretoswiss@gmail.com ankommt. Kommt nichts an,
 *    setzen Sie 'aktiv' wieder auf false und sehen im PHP-Fehlerprotokoll des
 *    Hostings nach: anfrage.php schreibt dort nur die Phase und den
 *    SMTP-Antwortcode (zum Beispiel «Phase auth, SMTP-Code 535» = Anmeldung
 *    abgelehnt), nie Angaben aus dem Formular.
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
 * gewählten Versandweg aber etwas fehlt (etwa das Passwort).
 *
 *
 * Versand über Gmail (empfohlener Weg)
 * ------------------------------------
 * anfrage.php meldet sich mit dem Gmail-Konto selbst beim SMTP-Server von
 * Google an. Die Anfrage kommt von concretoswiss@gmail.com an
 * concretoswiss@gmail.com; «Antworten» geht an die Adresse der Besucherin
 * oder des Besuchers (Reply-To). Es braucht kein weiteres Postfach.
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
 *
 * PHP mail() (nicht empfohlen)
 * ----------------------------
 * 'versand' => 'mail' nutzt die PHP-Funktion mail() des Hostings.
 * - Laut Infomaniak-FAQ 2150 ist mail() pro Website standardmässig
 *   ausgeschaltet und muss im Manager eingeschaltet werden (Website >
 *   erweiterte Einstellungen > PHP/Apache); dort muss eine bestehende, gültige
 *   Adresse als «Sender Email» eingetragen sein. Infomaniak rät von mail() ab
 *   (keine Anmeldung, höchstens 50 Nachrichten pro 24 Stunden ohne
 *   Mail-Dienst) und empfiehlt angemeldetes SMTP.
 * - Mit dem Absender concretoswiss@gmail.com würde eine Nachricht über einen
 *   fremden Server eine Gmail-Adresse als Absender vortäuschen. Die
 *   Absenderrichtlinien von Google (support.google.com/a/answer/81126) sagen:
 *   «Don’t impersonate Gmail From: headers.»
 *
 *
 * Grössen der Fotos
 * -----------------
 * Damit Fotos bis zu den eingestellten Grössen ankommen, müssen auch die
 * PHP-Einstellungen des Hostings genügen: upload_max_filesize mindestens so
 * gross wie 'max_datei_mb' (z. B. 8M) und post_max_size etwas grösser als
 * 'max_gesamt_mb' (z. B. 16M). Sind sie kleiner, meldet anfrage.php
 * automatisch die kleineren Werte an das Formular.
 */

return [
    // Erst nach erfolgreichem Test auf true setzen.
    'aktiv'                 => false,

    // Fest vorgegeben: Empfang und Absender ist das Gmail-Konto.
    'empfaenger'            => 'concretoswiss@gmail.com',
    'absender'              => 'concretoswiss@gmail.com',
    'absender_name'         => 'Website T&G ConcretoSwiss',

    // 'smtp' (empfohlen) oder 'mail' (nicht empfohlen, siehe oben)
    'versand'               => 'smtp',

    // Gmail-SMTP: Port 587 (STARTTLS) oder Port 465 (implizites TLS).
    // 'auto' wählt die Verschlüsselung nach dem Port; wer den Port ändert,
    // muss hier nichts anpassen. 'keine' (unverschlüsselt) ist nur für einen
    // Testserver auf demselben Rechner erlaubt (127.0.0.1, ::1, localhost)
    // und schaltet den Versand sonst aus.
    'smtp_host'             => 'smtp.gmail.com',
    'smtp_port'             => 587,
    'smtp_verschluesselung' => 'auto',
    'smtp_benutzer'         => 'concretoswiss@gmail.com',

    // Hier trägt der Inhaber das App-Passwort von Google ein – nur in der
    // privaten Datei anfrage-konfig.php auf dem Webserver, nie im Repository.
    'smtp_passwort'         => '',

    // Leer lassen. Nur für lokale Tests mit einem selbst signierten Zertifikat.
    'smtp_cafile'           => '',

    // Fotos: Anzahl, Grösse pro Foto und Grösse insgesamt (in MB)
    'max_dateien'           => 5,
    'max_datei_mb'          => 8,
    'max_gesamt_mb'         => 15,

    // Höchstens so viele Anfragen pro Stunde von derselben IP-Adresse (als
    // Prüfwert gespeichert, nie die Adresse selbst); 0 schaltet die Sperre aus.
    // Läuft die Website hinter einem Proxy oder CDN, scheinen alle Anfragen
    // von wenigen Adressen zu kommen; dann die Zahl erhöhen oder 0 setzen.
    'sperre_pro_stunde'     => 5,
];
