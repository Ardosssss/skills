<?php
declare(strict_types=1);

// ===========================================================================
// Konfiguration (Standardwerte)
// Hier nichts Geheimes eintragen. Eigene Werte gehören in die private Datei
// anfrage-konfig.php (Vorlage: docs/anfrage-konfig.beispiel.php).
// ===========================================================================
$konfig = [
    'aktiv'                    => false,                    // nur der Inhaber schaltet nach einem Test ein
    'empfaenger'               => 'concretoswiss@gmail.com',
    'absender'                 => 'concretoswiss@gmail.com',
    'absender_name'            => 'Website T&G ConcretoSwiss',
    'smtp_host'                => 'smtp.gmail.com',
    'smtp_port'                => 587,                      // 587 = STARTTLS, 465 = implizites TLS
    'smtp_verschluesselung'    => 'auto',                   // 'auto' (Port 465 = implizites TLS, sonst STARTTLS) | 'starttls' | 'tls' | 'keine' (nur 127.0.0.1, ::1, localhost)
    'smtp_benutzer'            => 'concretoswiss@gmail.com', // Pflicht wie das Passwort: fehlt eines, kein Versand (auch nicht lokal)
    'smtp_passwort'            => '',                       // Pflicht: App-Passwort – NIE im Repository, nur in anfrage-konfig.php
    'smtp_cafile'              => '',                       // nur für lokale Tests mit selbst signiertem Zertifikat
    'max_dateien'              => 5,
    'max_datei_mb'             => 8,
    'max_gesamt_mb'            => 15,
    'sperre_pro_stunde'        => 5,                        // Anfragen pro IP-Kennung (IPv6: /56) und Stunde; 0 = aus
    'sperre_gesamt_pro_stunde' => 30,                       // Anfragen pro Stunde von allen zusammen; 0 = aus
];

// Warnungen gehören ins Protokoll, nie in die Antwort (sonst wäre das JSON ungültig).
ini_set('display_errors', '0');

// Private Konfiguration suchen – die erste vorhandene Datei gilt:
// 1. Umgebungsvariable CS_ANFRAGE_KONFIG (nur für Tests, absoluter Pfad)
// 2. ein Ordner über dem Web-Ordner (empfohlen: dort ist die Datei von aussen nicht abrufbar)
// 3. im Web-Ordner neben anfrage.php
$konfigDatei = null;
foreach ([(string) getenv('CS_ANFRAGE_KONFIG'), dirname(__DIR__) . '/anfrage-konfig.php', __DIR__ . '/anfrage-konfig.php'] as $kandidat) {
    if ($kandidat !== '' && @is_file($kandidat) && @is_readable($kandidat)) {
        $konfigDatei = $kandidat;
        break;
    }
}
$konfig = cs_konfig_versandbereit(cs_konfig_laden($konfig, $konfigDatei));
unset($konfigDatei, $kandidat);

/*
 * ===========================================================================
 * anfrage.php – nimmt das Anfrageformular von concretoswiss.ch entgegen und
 * sendet die Anfrage als E-Mail an T&G ConcretoSwiss.
 * ===========================================================================
 *
 * Schnittstelle (wird von assets/js/main.js genutzt):
 *   GET  anfrage.php?status=1 → 200 {"aktiv":…,"maxDateien":…,"maxDateiMb":…,"maxGesamtMb":…}
 *                               (ganze Zahlen ab 0; maxDateien 0 = keine Fotos möglich,
 *                               dann haben die beiden MB-Werte keine Bedeutung)
 *   POST anfrage.php          → 200 {"ok":true}
 *                               422 {"ok":false,"fehler":…,"felder":{…}}
 *                               422 {"ok":false,"grund":"zu_schnell","fehler":…} (ohne «felder»)
 *                               413 {"ok":false,"fehler":…,"felder":{"fotos":…}}
 *                               429 / 403 {"ok":false,"fehler":…}
 *                               503 {"ok":false,"grund":"inaktiv","fehler":…}
 *                               500 {"ok":false,"grund":"versand","fehler":…}
 *   andere Methoden           → 405 mit «Allow: GET, HEAD, POST»
 *   Ohne «Accept: application/json» antwortet die Datei mit einer kurzen HTML-Seite.
 *
 * Felder eines POST: name, telefon, email, leistung[], projektort,
 * beschreibung, website (Honigtopf, bleibt leer), dauer (ganze Millisekunden,
 * seit das Formular bedienbar wurde, im Browser gemessen), fotos_anzahl (Zahl
 * der angehängten Fotos, 0 ohne Fotos) und fotos[].
 *
 * Ablauf eines POST: Herkunft (Origin) → Grösse → eingeschaltet? → Honigtopf
 * → Zeitfalle (dauer) → Sperre prüfen → Angaben → Fotos → Nachricht bauen
 * → Sperre prüfen und zählen → Versand. Vor jeder Antwort, gleich welcher
 * Methode, räumt die Datei die Sperrliste auf (siehe cs_sperre_aufraeumen).
 *
 * Datenschutz: Die Datei speichert keine Angaben aus dem Formular. Ins
 * Fehlerprotokoll kommen nur die Phase und der SMTP-Antwortcode sowie kurze
 * Hinweise ohne Werte (etwa fehlende oder ungültige Konfigurationsschlüssel,
 * eine nicht benutzbare, beschädigte oder zu grosse Sperrliste), nie Angaben
 * aus dem Formular oder IP-Adressen. Für die Sperre werden nur
 * HMAC-SHA256-Werte der IP-Kennung mit Zeitstempeln der letzten Stunde
 * gespeichert; steht 'sperre_pro_stunde' auf 0, nur die Zeitstempel unter
 * einem neutralen Eintrag, ohne Wert aus der IP-Adresse. Ältere Einträge
 * entfernt jeder Aufruf dieser Datei. Schaltet die Konfiguration selbst den
 * Versand aus ('aktiv' nicht true) oder sind beide Grenzen 0, löscht der
 * nächste Aufruf die Sperrliste samt Schlüssel und Sperrdatei; ein Mangel
 * (etwa ein fehlendes Passwort) löscht nichts.
 *
 * Technik: eine Datei, keine Bibliotheken, PHP 8.1 oder neuer, nur
 * Standardfunktionen (kein mbstring, fileinfo, curl oder intl). Für SMTP mit
 * TLS wird die openssl-Unterstützung der PHP-Streams verwendet.
 *
 * Versand (Quellen; vor dem Einrichten prüfen): nur angemeldetes SMTP über das
 * Gmail-Konto selbst (From = To = concretoswiss@gmail.com, Reply-To =
 * Besucherin oder Besucher). 'smtp_benutzer' und 'smtp_passwort' sind
 * Pflicht, für jeden Host, auch für einen Testserver auf demselben Rechner:
 * Fehlt eines (auch ein Wert nur aus Leerzeichen gilt als fehlend), bleibt
 * der Versand aus, und es gibt keine SMTP-Verbindung.
 * - Gmail-SMTP für Apps: smtp.gmail.com, Port 587 (STARTTLS) oder 465
 *   (implizites TLS), Anmeldung mit der vollen Adresse und einem App-Passwort
 *   (laut Google-Hilfe, vor dem Einrichten prüfen). Mit
 *   'smtp_verschluesselung' => 'auto' richtet sich die Verschlüsselung nach
 *   dem Port: 465 implizites TLS, jeder andere Port STARTTLS.
 * - App-Passwörter (support.google.com/accounts/answer/185833) setzen die
 *   Bestätigung in zwei Schritten voraus und sind nicht für Arbeits- oder
 *   Schulkonten, den Erweiterten Schutz oder die Bestätigung nur mit
 *   Sicherheitsschlüsseln verfügbar; Google bezeichnet sie als «aren't
 *   recommended and are unnecessary in most cases».
 * - PHP mail() gibt es hier bewusst nicht. mail() bräuchte eine
 *   Absenderadresse der eigenen Domain; das ist nicht vorgesehen, die
 *   Kontaktadresse bleibt concretoswiss@gmail.com. Mit der Gmail-Adresse als
 *   Absender verstiesse mail() gegen die Absenderrichtlinien von Google
 *   (support.google.com/a/answer/81126: «Don’t impersonate Gmail From:
 *   headers.»). Und die Datenschutzerklärung beschreibt den Versand über das
 *   Gmail-Konto. Ein Schlüssel 'versand' aus einer älteren Konfiguration wird
 *   ignoriert (nur ein Protokolleintrag).
 *
 * Nur für Tests: CS_ANFRAGE_KONFIG (Pfad zu einer Konfigurationsdatei) und
 * CS_ANFRAGE_TESTORDNER (statt zu senden wird die fertige Nachricht als
 * anfrage-<Zeit>-<Zufall>.eml in diesen Ordner geschrieben).
 */

// ===========================================================================
// Feste Werte und Texte
// ===========================================================================

/** Öffentliche Adresse für Hinweise und den mailto-Ersatzweg (fest vorgegeben). */
const CS_ADRESSE = 'concretoswiss@gmail.com';

/** Erlaubte Leistungen, in dieser Reihenfolge erscheinen sie in Betreff und Text. */
const CS_LEISTUNGEN = ['Demontagen', 'Entkernungen', 'Rückbau', 'Diamanttechnik', 'Betonkosmetik', 'Montage & Renovation'];

const CS_MAX_NAME = 100;
const CS_MAX_TELEFON = 40;
const CS_MAX_EMAIL = 254;
const CS_MAX_PROJEKTORT = 120;
const CS_MAX_BESCHREIBUNG = 600;

const CS_MIB = 1048576;

/** Zeitfalle: so viele Millisekunden muss das Formular mindestens bedienbar gewesen sein. */
const CS_MINDESTDAUER = 3000;

/**
 * Obergrenze der Sperrliste anfragen.json in Bytes (4 MiB, siehe
 * cs_sperre_lesen). Ein Eintrag braucht in der Datei rund 80 Bytes (Kennung
 * aus 64 Hex-Zeichen und ein Zeitstempel), jeder weitere Zeitstempel derselben
 * Kennung 11 Bytes. Mit Gesamtgrenze ('sperre_gesamt_pro_stunde' höchstens
 * 10000) hat die Liste höchstens 10 000 Einträge, also höchstens rund 800 KB;
 * 4 MiB lassen das Fünffache Reserve. Beim Dekodieren braucht ein Eintrag rund
 * 750 Bytes Speicher, 4 MiB (rund 52 000 Einträge) also rund 40 MB. Ohne
 * Gesamtgrenze (0) wächst die Liste mit der Zahl der Absender
 * ('sperre_pro_stunde' höchstens 1000 Einträge je Kennung); über der Grenze
 * beginnt sie neu.
 * Ein POST mit Fotos bis 15 MB brauchte (gemessen mit PHP 8.3) ohne Liste bis
 * rund 54 MB, mit einer Liste knapp unter der Grenze bis rund 85 MB. Das passt
 * unter ein memory_limit von 128 MB, die Vorgabe von PHP, nicht aber unter
 * 64 MB: Dort brach PHP die meisten dieser Anfragen ab (siehe
 * docs/anfrage-konfig.beispiel.php, «Fotos»). Die Werte gelten für eine
 * Liste, wie diese Datei sie schreibt.
 */
const CS_SPERRE_MAX_BYTES = 4194304;

const CS_TEXT = [
    'name'                 => 'Bitte geben Sie Ihren Namen an.',
    'name_lang'            => 'Bitte kürzen Sie den Namen auf höchstens 100 Zeichen.',
    'name_zeichen'         => 'Bitte prüfen Sie den Namen. Er enthält unzulässige Zeichen.',
    'kontakt'              => 'Bitte geben Sie eine Telefonnummer oder eine E-Mail-Adresse an.',
    'email'                => 'Bitte prüfen Sie die E-Mail-Adresse.',
    'telefon'              => 'Bitte prüfen Sie die Telefonnummer.',
    'leistung'             => 'Bitte wählen Sie mindestens eine Leistung.',
    'leistung_liste'       => 'Bitte wählen Sie nur Leistungen aus der Liste.',
    'projektort'           => 'Bitte geben Sie den Projektort an.',
    'projektort_lang'      => 'Bitte kürzen Sie den Projektort auf höchstens 120 Zeichen.',
    'projektort_zeichen'   => 'Bitte prüfen Sie den Projektort. Er enthält unzulässige Zeichen.',
    'beschreibung'         => 'Bitte beschreiben Sie Ihr Vorhaben kurz.',
    'beschreibung_lang'    => 'Bitte kürzen Sie die Beschreibung auf höchstens 600 Zeichen.',
    'beschreibung_zeichen' => 'Bitte prüfen Sie die Beschreibung. Sie enthält unzulässige Zeichen.',
    'fotos_typ'            => 'Bitte laden Sie nur Fotos im Format JPEG, PNG, WebP oder HEIC hoch.',
    'fotos_groesse'        => 'Ein Foto ist zu gross. Erlaubt sind höchstens %d MB pro Foto und %d MB insgesamt.',
    'fotos_gesamt'         => 'Die Fotos sind zusammen zu gross. Erlaubt sind höchstens %d MB pro Foto und %d MB insgesamt.',
    'fotos_unvollstaendig' => 'Ein Foto wurde nicht vollständig übertragen. Bitte wählen Sie die Fotos noch einmal aus und senden Sie die Anfrage erneut oder schicken Sie sie per E-Mail an concretoswiss@gmail.com.',
    'fotos_fehlen'         => 'Die Fotos sind nicht vollständig angekommen. Bitte wählen Sie die Fotos noch einmal aus und senden Sie die Anfrage erneut oder schicken Sie sie per E-Mail an concretoswiss@gmail.com.',
    'zu_schnell'           => 'Bitte warten Sie einen Moment und senden Sie die Anfrage dann noch einmal.',
    'pruefen'              => 'Bitte prüfen Sie die markierten Angaben.',
    'inaktiv'              => 'Der Versand über die Website ist noch nicht eingeschaltet. Bitte senden Sie Ihre Anfrage per E-Mail an concretoswiss@gmail.com.',
    'versand'              => 'Die Anfrage konnte gerade nicht gesendet werden. Bitte versuchen Sie es später noch einmal oder schreiben Sie an concretoswiss@gmail.com.',
    'sperre'               => 'Es wurden in kurzer Zeit zu viele Anfragen gesendet. Bitte versuchen Sie es später noch einmal oder schreiben Sie an concretoswiss@gmail.com.',
    'danke'                => 'Vielen Dank. Ihre Anfrage wurde gesendet.',
    'herkunft'             => 'Die Anfrage wurde abgelehnt. Bitte verwenden Sie das Formular auf der Website.',
    'methode'              => 'Diese Anfrageart wird nicht unterstützt.',
    'formular'             => 'Bitte verwenden Sie das Anfrageformular auf der Website.',
];

/** Bezeichnungen der Felder für die HTML-Antwort. */
const CS_FELDNAMEN = [
    'name'         => 'Name',
    'kontakt'      => 'Telefon oder E-Mail',
    'telefon'      => 'Telefon',
    'email'        => 'E-Mail',
    'leistung'     => 'Leistung',
    'projektort'   => 'Projektort',
    'beschreibung' => 'Beschreibung',
    'fotos'        => 'Fotos',
];

/** Fehler beim Versand; enthält nur die Phase und den SMTP-Antwortcode. */
final class CsVersandFehler extends RuntimeException
{
    public function __construct(public readonly string $phase, public readonly int $smtpCode = 0)
    {
        parent::__construct('Versand fehlgeschlagen in Phase ' . $phase);
    }
}

// ===========================================================================
// Konfiguration laden
// ===========================================================================

/**
 * Übernimmt bekannte Schlüssel aus der privaten Datei (die ein Array zurückgibt).
 * Ungültige Werte werden protokolliert (nur der Schlüsselname) und schalten den
 * Versand vorsichtshalber aus.
 * 'aktiv_eingestellt' hält fest, was die Konfiguration selbst für 'aktiv'
 * vorgibt, bevor ein Mangel den Versand ausschaltet: true oder false (auch
 * ohne Datei oder bei ungültigem Wert, dann gilt der Standard), null, wenn
 * die Datei kein Array liefert (etwa Syntaxfehler oder halb hochgeladen), die
 * Vorgabe also unbekannt ist. Nur danach richtet sich, ob
 * cs_sperre_aufraeumen die Sperrliste ganz löscht. Der Schlüssel steht nicht
 * im Standardblock und kann deshalb nicht aus der Datei kommen.
 */
function cs_konfig_laden(array $standard, ?string $datei): array
{
    $konfig = $standard;
    $konfig['aktiv_eingestellt'] = $standard['aktiv'];
    if ($datei === null) {
        return $konfig;
    }
    ob_start();
    try {
        $werte = (static function (string $pfad): mixed {
            return include $pfad;
        })($datei);
    } catch (Throwable) {
        $werte = null;
    } finally {
        ob_end_clean();
    }
    if (!is_array($werte)) {
        cs_log('Konfigurationsdatei liefert kein Array, Versand bleibt ausgeschaltet');
        $konfig['aktiv'] = false;
        $konfig['aktiv_eingestellt'] = null; // Vorgabe unbekannt: ein Mangel, kein Ausschalten
        return $konfig;
    }
    $fehler = false;
    foreach ($werte as $schluessel => $wert) {
        if ($schluessel === 'versand') {
            // Früher wählbar ('smtp' oder 'mail'). Heute gibt es nur angemeldetes
            // SMTP; der Eintrag ändert nichts und löst nie mail() aus.
            cs_log('Konfigurationsschluessel versand wird ignoriert: Versand nur ueber SMTP');
            continue;
        }
        if (!is_string($schluessel) || !array_key_exists($schluessel, $standard)) {
            cs_log('Unbekannter Konfigurationsschluessel ignoriert: ' . preg_replace('/[^A-Za-z0-9_]/', '?', substr((string) $schluessel, 0, 40)));
            continue;
        }
        $normal = cs_konfig_wert($schluessel, $wert, $standard[$schluessel]);
        if ($normal === null) {
            cs_log('Ungueltiger Konfigurationswert fuer ' . $schluessel . ', Versand bleibt ausgeschaltet');
            $fehler = true;
            continue;
        }
        $konfig[$schluessel] = $normal;
    }
    $konfig['aktiv_eingestellt'] = $konfig['aktiv'];
    if ($fehler) {
        $konfig['aktiv'] = false;
    }
    return $konfig;
}

/**
 * Besteht der Wert nur aus Leerraum? Dazu zählen auch Unicode-Leerzeichen und
 * unsichtbare Formatzeichen, etwa das geschützte Leerzeichen (U+00A0) oder das
 * Leerzeichen ohne Breite (U+200B), wie sie beim Einfügen aus einer Webseite
 * mitkommen können. Ungültiges UTF-8 gilt nicht als Leerraum. Der Wert selbst
 * bleibt, wie er ist.
 */
function cs_nur_leerraum(string $wert): bool
{
    return trim($wert) === '' || preg_match('/\A[\s\p{Z}\p{Cf}]*\z/u', $wert) === 1;
}

/**
 * Eingeschaltet heisst auch: Der Versand kann funktionieren. Fehlt etwas
 * Nötiges, bleibt der Versand aus. Dann meldet ?status=1 «aktiv»: false, und
 * das Formular bleibt beim E-Mail-Entwurf, statt jede Anfrage (samt Fotos) mit
 * einem Fehler zu beenden. Dazu gehören Benutzer und Passwort für die
 * SMTP-Anmeldung, bei jedem Host: Eine Ausnahme für einen Server auf
 * demselben Rechner liesse dort einen Mailserver ohne Anmeldung zu (etwa
 * localhost:25 beim Hosting), und die Nachricht mit dem Absender @gmail.com
 * ginge über einen fremden Server hinaus. Ein Wert nur aus Leerraum
 * (Leerzeichen, auch geschützte oder unsichtbare, siehe cs_nur_leerraum) gilt
 * als fehlend; geändert wird der Wert dabei nicht, ein Passwort darf
 * Leerzeichen enthalten. Dazu gehört auch die Sperrliste:
 * Ist mindestens eine Grenze eingeschaltet, muss sie benutzbar sein
 * (fail-closed), sonst gäbe es gar keine Begrenzung. Ins Protokoll kommt nur,
 * was fehlt, nie ein Wert und nie ein Pfad. Ausgeschaltet wird nur 'aktiv';
 * 'aktiv_eingestellt' bleibt, damit ein Mangel nicht Sperrliste und Schlüssel
 * löscht (siehe cs_sperre_aufraeumen).
 * Mit CS_ANFRAGE_TESTORDNER (nur Tests) wird nicht gesendet, also braucht es
 * dann keinen Versandweg, und diese Prüfung entfällt. Eine unbenutzbare
 * Sperrliste beendet dort erst den POST (503, siehe cs_sperre_beachten).
 * Läuft beim Laden der Konfiguration oben in der Datei, also bevor die
 * Konstanten weiter unten bestehen; die aufgerufenen Funktionen kommen ohne
 * sie aus.
 */
function cs_konfig_versandbereit(array $k): array
{
    if ($k['aktiv'] !== true || (string) getenv('CS_ANFRAGE_TESTORDNER') !== '') {
        return $k;
    }
    $mangel = null;
    if ($k['smtp_verschluesselung'] === 'keine') {
        if (!cs_smtp_lokal((string) $k['smtp_host'])) {
            $mangel = "smtp_verschluesselung 'keine' ist nur fuer einen Testserver auf demselben Rechner erlaubt";
        }
    } elseif (!extension_loaded('openssl')) {
        $mangel = 'die PHP-Erweiterung openssl fehlt (TLS)';
    }
    if ($mangel === null && cs_nur_leerraum($k['smtp_benutzer'])) {
        $mangel = 'smtp_benutzer fehlt';
    }
    if ($mangel === null && cs_nur_leerraum($k['smtp_passwort'])) {
        $mangel = 'smtp_passwort fehlt';
    }
    if ($mangel === null && cs_sperre_an($k) && !cs_sperre_benutzbar()) {
        $mangel = 'Sperrliste nicht benutzbar (privater Ordner, Schluessel oder Datei im temporaeren Verzeichnis)';
    }
    if ($mangel !== null) {
        cs_log('Versand bleibt ausgeschaltet: ' . $mangel);
        $k['aktiv'] = false;
    }
    return $k;
}

/** Prüft einen einzelnen Konfigurationswert; null = ungültig. */
function cs_konfig_wert(string $schluessel, mixed $wert, mixed $standard): mixed
{
    if (is_bool($standard)) {
        return is_bool($wert) ? $wert : null;
    }
    if (is_int($standard)) {
        if (is_string($wert) && preg_match('/^\d{1,9}$/', $wert) === 1) {
            $wert = (int) $wert;
        }
        if (!is_int($wert)) {
            return null;
        }
        $grenzen = [
            'smtp_port'                => [1, 65535],
            'max_dateien'              => [0, 20],
            'max_datei_mb'             => [1, 100],
            'max_gesamt_mb'            => [1, 200],
            'sperre_pro_stunde'        => [0, 1000],
            'sperre_gesamt_pro_stunde' => [0, 10000],
        ];
        [$min, $max] = $grenzen[$schluessel] ?? [0, PHP_INT_MAX];
        return ($wert >= $min && $wert <= $max) ? $wert : null;
    }
    if (!is_string($wert) || preg_match('/[\x00-\x1F\x7F]/', $wert) === 1) {
        return null;
    }
    return match ($schluessel) {
        'smtp_verschluesselung' => in_array($wert, ['auto', 'starttls', 'tls', 'keine'], true) ? $wert : null,
        'empfaenger', 'absender' => cs_adresse_gueltig($wert) ? $wert : null,
        'absender_name'         => (preg_match('//u', $wert) === 1 && strlen($wert) <= 200) ? $wert : null,
        'smtp_host'             => preg_match('/^[A-Za-z0-9.:-]{1,253}$/', $wert) === 1 ? $wert : null,
        default                 => $wert, // smtp_benutzer, smtp_passwort, smtp_cafile
    };
}

// ===========================================================================
// Hauptablauf
// ===========================================================================

function cs_ausfuehren(array $k): void
{
    $methode = strtoupper((string) ($_SERVER['REQUEST_METHOD'] ?? 'GET'));

    if ($methode === 'GET' || $methode === 'HEAD') {
        if (($_GET['status'] ?? null) === '1') {
            $g = cs_grenzen($k);
            cs_json_senden(200, [
                'aktiv'       => $k['aktiv'] === true,
                'maxDateien'  => $g['dateien'],
                'maxDateiMb'  => $g['datei_mb'],
                'maxGesamtMb' => $g['gesamt_mb'],
            ]);
        }
        cs_html_senden(200, 'Projektanfrage', CS_TEXT['formular']);
    }

    if ($methode !== 'POST') {
        header('Allow: GET, HEAD, POST');
        cs_antworten(405, ['ok' => false, 'fehler' => CS_TEXT['methode']], 'Nicht unterstützt', CS_TEXT['methode']);
    }

    // 1. Herkunft: Browser senden bei POST den Kopf «Origin». Stammt er von einer
    //    anderen Website als dieser, wird die Anfrage abgelehnt.
    if (!cs_herkunft_ok()) {
        cs_antworten(403, ['ok' => false, 'fehler' => CS_TEXT['herkunft']], 'Anfrage abgelehnt', CS_TEXT['herkunft']);
    }

    // 2. Grösse: Ist der Inhalt grösser als post_max_size, verwirft PHP alles
    //    ($_POST und $_FILES bleiben leer). Zusätzlich gilt eine feste Obergrenze
    //    aus der Konfiguration (Fotos insgesamt + 1 MB für Text und Verpackung).
    //    Ein Inhalt in einem anderen Format (etwa text/plain) ist nicht zu gross,
    //    sondern unvollständig: Er läuft weiter und endet bei der Zeitfalle (422,
    //    grund zu_schnell), weil «dauer» fehlt.
    $g = cs_grenzen($k);
    $laenge = cs_inhaltslaenge();
    $obergrenze = ($k['max_gesamt_mb'] + 1) * CS_MIB;
    $postGrenze = cs_ini_bytes(ini_get('post_max_size'));
    if ($laenge > $obergrenze || ($postGrenze > 0 && $laenge > $postGrenze)) {
        $meldung = cs_text_groesse('fotos_gesamt', $g);
        cs_antworten(413, ['ok' => false, 'fehler' => $meldung, 'felder' => ['fotos' => $meldung]], 'Fotos zu gross', $meldung);
    }

    // 3. Eingeschaltet?
    if ($k['aktiv'] !== true) {
        cs_antworten(503, ['ok' => false, 'grund' => 'inaktiv', 'fehler' => CS_TEXT['inaktiv']],
            'Versand nicht eingeschaltet', CS_TEXT['inaktiv'], [], cs_mailto_link($_POST));
    }

    // 4. Spamfallen
    //    a) Honigtopf: Ist das unsichtbare Feld «website» ausgefüllt, sieht die
    //       Antwort aus wie ein Erfolg, es wird aber nichts gesendet.
    if (cs_honigtopf_gefuellt($_POST)) {
        cs_antworten(200, ['ok' => true], 'Anfrage gesendet', CS_TEXT['danke']);
    }
    //    b) Zeitfalle (siehe cs_zu_schnell): Eine zu schnelle Anfrage erhält eine
    //       offene Meldung statt eines Schein-Erfolgs, damit nie eine echte Anfrage
    //       unbemerkt verloren geht. Sie zählt nicht für die Sperre.
    if (cs_zu_schnell($_POST)) {
        cs_antworten(422, ['ok' => false, 'grund' => 'zu_schnell', 'fehler' => CS_TEXT['zu_schnell']],
            'Anfrage nicht gesendet', CS_TEXT['zu_schnell'], [], cs_mailto_link($_POST));
    }

    // 5. Sperre: hier nur prüfen, gezählt wird erst beim Versand (siehe cs_sperre).
    cs_sperre_beachten($k, false);

    // 6. Angaben prüfen
    [$daten, $felder] = cs_angaben_pruefen($_POST);

    // 7. Fotos prüfen, auch gegen die angekündigte Zahl: So fällt auf, wenn PHP
    //    Dateien verworfen hat, statt dass sie still fehlen.
    $fotos = cs_fotos_pruefen($g, cs_fotos_angekuendigt($_POST));
    if ($fotos['fehler'] === 'server') {
        cs_log('Versand fehlgeschlagen (Phase upload, Code ' . $fotos['code'] . ')');
        cs_antworten(500, ['ok' => false, 'grund' => 'versand', 'fehler' => CS_TEXT['versand']],
            'Anfrage nicht gesendet', CS_TEXT['versand'], [], cs_mailto_link($_POST));
    }
    $fotoMeldung = match ($fotos['fehler']) {
        'anzahl'         => cs_text_anzahl($g['dateien']),
        'fehlen'         => CS_TEXT['fotos_fehlen'],
        'typ'            => CS_TEXT['fotos_typ'],
        'unvollstaendig' => CS_TEXT['fotos_unvollstaendig'],
        'groesse'        => cs_text_groesse('fotos_groesse', $g),
        'gesamt'         => cs_text_groesse('fotos_gesamt', $g),
        default          => null,
    };
    if ($felder !== [] || in_array($fotos['fehler'], ['anzahl', 'fehlen', 'typ', 'unvollstaendig'], true)) {
        if ($fotoMeldung !== null) {
            $felder['fotos'] = $fotoMeldung;
        }
        cs_antworten(422, ['ok' => false, 'fehler' => CS_TEXT['pruefen'], 'felder' => $felder], 'Angaben prüfen', CS_TEXT['pruefen'], $felder);
    }
    if ($fotoMeldung !== null) {
        cs_antworten(413, ['ok' => false, 'fehler' => $fotoMeldung, 'felder' => ['fotos' => $fotoMeldung]], 'Fotos zu gross', $fotoMeldung);
    }

    // 8. Nachricht bauen und 9. senden
    try {
        $nachricht = cs_nachricht_bauen($k, $daten, $fotos['dateien']);

        // Die Sperre zählt nur Anfragen, die bis hierher (zum Versand) kommen:
        // Fehleingaben und zu schnelle Anfragen (422), zu grosse Fotos und Spam
        // zählen nicht. Prüfen und Zählen geschehen hier gemeinsam unter
        // Dateisperre, damit gleichzeitige Anfragen keine der beiden Grenzen
        // überschreiten.
        cs_sperre_beachten($k, true);

        ignore_user_abort(true);
        if (function_exists('set_time_limit')) {
            @set_time_limit(120);
        }
        cs_versenden($k, $nachricht);
    } catch (CsVersandFehler $e) {
        cs_log(sprintf('Versand fehlgeschlagen (Phase %s, SMTP-Code %s)', $e->phase, $e->smtpCode > 0 ? (string) $e->smtpCode : '-'));
        cs_antworten(500, ['ok' => false, 'grund' => 'versand', 'fehler' => CS_TEXT['versand']],
            'Anfrage nicht gesendet', CS_TEXT['versand'], [], cs_mailto_link($_POST));
    }

    cs_antworten(200, ['ok' => true], 'Anfrage gesendet', CS_TEXT['danke']);
}

// ===========================================================================
// Grenzen, Herkunft, Spam
// ===========================================================================

/**
 * Wirksame Grenzen für Fotos: die konfigurierten Werte, aber nie mehr, als die
 * PHP-Einstellungen des Servers zulassen (upload_max_filesize, post_max_size,
 * max_file_uploads, file_uploads). Ist file_uploads aus oder max_file_uploads
 * 0 oder kleiner, verwirft PHP jede Datei; dann sind es 0 Fotos, und das
 * Formular bietet keine an. Dasselbe gilt, wenn upload_max_filesize unter
 * 1 MB liegt oder post_max_size nach Abzug der Reserve von 64 KB: Status und
 * Meldungen nennen ganze MB, und aufgerundet nennten sie eine Grenze, die PHP
 * gar nicht zulässt. Dann sind es ebenfalls 0 Fotos, und die MB-Werte haben
 * keine Bedeutung (der zu kleine Wert ist abgerundet 0). Mit passenden
 * Server-Einstellungen sind es genau die konfigurierten Werte.
 */
function cs_grenzen(array $k): array
{
    $anzahl = $k['max_dateien'];
    $dateiMb = $k['max_datei_mb'];
    $gesamtMb = $k['max_gesamt_mb'];

    $upload = cs_ini_bytes(ini_get('upload_max_filesize'));
    if ($upload > 0) {
        $dateiMb = min($dateiMb, intdiv($upload, CS_MIB));
    }
    $post = cs_ini_bytes(ini_get('post_max_size'));
    if ($post > 0) {
        // 64 KB Reserve für Textfelder und die multipart-Verpackung
        $gesamtMb = min($gesamtMb, intdiv(max(0, $post - 65536), CS_MIB));
    }
    $dateiMb = min($dateiMb, $gesamtMb);
    if ($dateiMb < 1) {
        $anzahl = 0; // weniger als 1 MB pro Foto oder insgesamt: keine Fotos
    }

    $hochladen = ini_get('file_uploads');
    if ($hochladen === false || !filter_var($hochladen, FILTER_VALIDATE_BOOLEAN)) {
        $anzahl = 0;
    }
    // Bei 0 oder weniger nimmt PHP gar keine Datei an (nicht etwa unbegrenzt viele).
    $anzahl = min($anzahl, max(0, (int) ini_get('max_file_uploads')));
    return [
        'dateien'      => $anzahl,
        'datei_mb'     => $dateiMb,
        'gesamt_mb'    => $gesamtMb,
        'datei_bytes'  => $dateiMb * CS_MIB,
        'gesamt_bytes' => $gesamtMb * CS_MIB,
    ];
}

/** Liest PHP-Grössenangaben wie «8M» oder «512K» als Bytes. */
function cs_ini_bytes(string|false $wert): int
{
    if ($wert === false) {
        return 0;
    }
    $wert = trim($wert);
    if (preg_match('/^(\d+)\s*([KkMmGg]?)$/', $wert, $t) !== 1) {
        return (int) $wert;
    }
    $zahl = (int) $t[1];
    return match (strtolower($t[2])) {
        'g'     => $zahl * 1073741824,
        'm'     => $zahl * 1048576,
        'k'     => $zahl * 1024,
        default => $zahl,
    };
}

function cs_inhaltslaenge(): int
{
    $wert = $_SERVER['CONTENT_LENGTH'] ?? ($_SERVER['HTTP_CONTENT_LENGTH'] ?? '');
    $wert = is_string($wert) ? trim($wert) : '';
    return preg_match('/^\d{1,18}$/', $wert) === 1 ? (int) $wert : 0;
}

/**
 * Ohne Origin-Kopf (kein Browser) wird die Anfrage zugelassen. Mit Origin muss
 * dessen Host (und Port) dem Host-Kopf dieser Anfrage entsprechen.
 */
function cs_herkunft_ok(): bool
{
    $origin = $_SERVER['HTTP_ORIGIN'] ?? '';
    if (!is_string($origin) || $origin === '') {
        return true;
    }
    $teile = parse_url($origin);
    if (!is_array($teile) || !isset($teile['scheme'], $teile['host'])
        || isset($teile['user']) || isset($teile['pass']) || isset($teile['query']) || isset($teile['fragment'])
        || (isset($teile['path']) && $teile['path'] !== '')) {
        return false;
    }
    $schema = strtolower($teile['scheme']);
    if ($schema !== 'http' && $schema !== 'https') {
        return false;
    }
    $standardPort = $schema === 'https' ? 443 : 80;
    $hostKopf = strtolower(trim((string) ($_SERVER['HTTP_HOST'] ?? '')));
    if (preg_match('/^(\[[0-9a-f:.]+\]|[^:\[\]\/\s]+)(?::(\d{1,5}))?$/', $hostKopf, $t) !== 1) {
        return false;
    }
    $hostPort = (isset($t[2]) && $t[2] !== '') ? (int) $t[2] : $standardPort;
    $originPort = isset($teile['port']) ? (int) $teile['port'] : $standardPort;
    return $t[1] === strtolower($teile['host']) && $hostPort === $originPort;
}

/** Honigtopf: Das unsichtbare Feld «website» bleibt bei Menschen leer. */
function cs_honigtopf_gefuellt(array $post): bool
{
    $falle = $post['website'] ?? '';
    return !is_string($falle) || trim($falle) !== '';
}

/**
 * Zeitfalle: «dauer» sind die ganzen Millisekunden, seit das Formular
 * bedienbar wurde. Der Browser misst sie selbst (performance.now()) und
 * rechnet sie direkt vor dem Senden aus; die Uhrzeit des Geräts spielt dabei
 * keine Rolle, und der Server vergleicht keine Uhren. Zu schnell ist eine
 * Anfrage, wenn «dauer» fehlt, ungültig ist (erlaubt sind nur Ziffern, 1 bis
 * 12 Stellen) oder kleiner als CS_MINDESTDAUER. Der Browser wartet selbst, bis
 * genug Zeit vergangen ist; bei Menschen kommt das also kaum vor.
 */
function cs_zu_schnell(array $post): bool
{
    $dauer = $post['dauer'] ?? '';
    if (!is_string($dauer) || preg_match('/^\d{1,12}$/D', $dauer) !== 1) {
        return true;
    }
    return (int) $dauer < CS_MINDESTDAUER;
}

// ===========================================================================
// Sperre (Anfragen pro Stunde: je IP-Kennung und von allen zusammen)
// ===========================================================================
//
// Alles liegt in einem privaten Ordner (0700, siehe cs_sperre_ordner), jede
// Datei mit Rechten 0600 und einem festen Namen:
// - sperre.lock     bleibt leer und dient nur der Dateisperre (flock). Sie
//                   besteht, solange eine Grenze gilt; nur der Löschzweig
//                   (cs_sperre_alles_loeschen) entfernt sie.
// - anfragen.json   die Sperrliste. Fehlt sie, ist sie leer; eine leere Liste
//                   wird gelöscht.
// - schluessel.bin  der Zufallsschlüssel für den HMAC.
// - <Name>.neu      Zwischendatei beim Schreiben: Sie wird ganz geschrieben
//                   und dann per rename an ihren Platz gesetzt (atomar).
// Lesen, Schreiben und Löschen der Liste sowie das Anlegen des Schlüssels
// geschehen nur, solange sperre.lock exklusiv gesperrt ist (LOCK_EX). Einzige
// Ausnahme ist der Löschzweig, wenn sich die Sperrdatei nicht sperren lässt:
// weil sie fehlt oder weil unter dem Namen keine gewöhnliche Datei liegt, die
// sich öffnen lässt (Symlink, Ordner, fremde Rechte). Dann kann auch keine
// Anfrage die Liste benutzen (siehe cs_sperre_alles_loeschen).

/** Ist mindestens eine der beiden Grenzen eingeschaltet? */
function cs_sperre_an(array $k): bool
{
    return $k['sperre_pro_stunde'] > 0 || $k['sperre_gesamt_pro_stunde'] > 0;
}

/**
 * Prüft die Sperre und zählt die Anfrage, wenn $zaehlen gesetzt ist. Beide
 * Grenzen gelten unter derselben Dateisperre: höchstens 'sperre_pro_stunde'
 * Anfragen von derselben IP-Kennung und höchstens 'sperre_gesamt_pro_stunde'
 * Anfragen von allen zusammen (alle Einträge der Liste) in der letzten Stunde.
 * Gezählt ist eine Anfrage erst, wenn die Liste mit ihr geschrieben ist.
 * Rückgabe: true = gesperrt, false = frei, null = Sperrliste nicht benutzbar
 * (kein privater Ordner, Sperrdatei nicht zu öffnen oder zu sperren, kein
 * Schlüssel, Liste nicht zu lesen oder nicht zu schreiben). Sind beide
 * Grenzen 0, gibt es keine Begrenzung (false), und es wird nichts gespeichert.
 * Gespeichert werden nur HMAC-SHA256-Werte der IP-Kennung (mit einem einmalig
 * erzeugten Zufallsschlüssel) und die Zeitstempel der letzten Stunde – keine
 * IP-Adressen, keine Formularangaben. Ist nur die Gesamtgrenze eingeschaltet,
 * braucht es keinen Bezug zur Adresse: Die Zeitstempel stehen dann unter einem
 * neutralen Eintrag.
 */
function cs_sperre(array $k, bool $zaehlen): ?bool
{
    if (!cs_sperre_an($k)) {
        return false;
    }
    $proAdresse = $k['sperre_pro_stunde'];
    $gesamt = $k['sperre_gesamt_pro_stunde'];
    $ordner = cs_sperre_ordner(true);
    $sperre = $ordner === null ? null : cs_sperre_sperren($ordner, true);
    if ($sperre === null) {
        return null;
    }
    try {
        $schluessel = cs_sperre_schluessel($ordner);
        $jetzt = time();
        $gelesen = $schluessel === null ? null : cs_sperre_lesen($ordner, $jetzt);
        if ($gelesen === null) {
            return null;
        }
        [$liste, $geaendert] = $gelesen;
        $kennung = $proAdresse > 0 ? hash_hmac('sha256', cs_ip_kennung(), $schluessel) : str_repeat('0', 64);
        $gesperrt = ($proAdresse > 0 && count($liste[$kennung] ?? []) >= $proAdresse)
            || ($gesamt > 0 && array_sum(array_map('count', $liste)) >= $gesamt);
        if (!$gesperrt && $zaehlen) {
            $liste[$kennung][] = $jetzt;
            $geaendert = true;
        }
        // Lässt sich die Liste nicht schreiben, ist die Sperrliste nicht
        // benutzbar (fail-closed): Sonst ginge die Anfrage ungezählt hinaus.
        if ($geaendert && !cs_sperre_ablegen($ordner, $liste)) {
            return null;
        }
        return $gesperrt;
    } finally {
        cs_sperre_freigeben($sperre);
    }
}

/**
 * Wendet die Sperre an: 429 mit E-Mail-Entwurf, wenn eine Grenze erreicht ist.
 * Ist eine Grenze eingeschaltet, die Sperrliste aber nicht benutzbar, endet
 * die Anfrage wie bei ausgeschaltetem Versand mit 503 und E-Mail-Entwurf
 * (fail-closed), statt ohne jede Begrenzung zu senden.
 */
function cs_sperre_beachten(array $k, bool $zaehlen): void
{
    $gesperrt = cs_sperre($k, $zaehlen);
    if ($gesperrt === null) {
        cs_log('Anfrage nicht gesendet: Sperrliste nicht benutzbar');
        cs_antworten(503, ['ok' => false, 'grund' => 'inaktiv', 'fehler' => CS_TEXT['inaktiv']],
            'Versand nicht eingeschaltet', CS_TEXT['inaktiv'], [], cs_mailto_link($_POST));
    }
    if ($gesperrt) {
        cs_antworten(429, ['ok' => false, 'fehler' => CS_TEXT['sperre']], 'Zu viele Anfragen', CS_TEXT['sperre'], [], cs_mailto_link($_POST));
    }
}

/**
 * Lässt sich die Sperrliste benutzen? Legt dafür bei Bedarf den privaten
 * Ordner, die Sperrdatei und den Schlüssel an, sperrt die Sperrdatei und
 * prüft, dass unter dem Namen der Liste (und ihrer Zwischendatei) nichts
 * anderes als eine gewöhnliche Datei liegt und dass sich eine vorhandene
 * Liste lesen lässt. So meldet ?status=1 «aktiv»: false, statt dass jeder
 * POST mit 503 endet. Die Liste selbst legt sie nicht an. Läuft beim Laden
 * der Konfiguration (cs_konfig_versandbereit), daher ohne eigene Konstanten.
 */
function cs_sperre_benutzbar(): bool
{
    $ordner = cs_sperre_ordner(true);
    $sperre = $ordner === null ? null : cs_sperre_sperren($ordner, true);
    if ($sperre === null) {
        return false;
    }
    try {
        $liste = $ordner . DIRECTORY_SEPARATOR . 'anfragen.json';
        return cs_sperre_schluessel($ordner) !== null && cs_sperre_name_ok($liste) && cs_sperre_name_ok($liste . '.neu')
            && cs_sperre_lesbar($liste);
    } finally {
        cs_sperre_freigeben($sperre);
    }
}

/**
 * Räumt die Sperrliste bei jedem Aufruf dieser Datei auf, gleich mit welcher
 * Methode und mit welcher Antwort, aber nur, wenn der private Ordner schon
 * besteht (angelegt wird er dafür nicht):
 * - Versand in der Konfiguration selbst ausgeschaltet ('aktiv_eingestellt'
 *   false, siehe cs_konfig_laden) oder beide Grenzen 0: Löschzweig, siehe
 *   cs_sperre_alles_loeschen.
 * - sonst, auch wenn der Versand nur wegen eines Mangels aus ist (etwa ein
 *   fehlendes Passwort, eine nicht benutzbare Sperrliste oder eine
 *   Konfigurationsdatei ohne Array): unter der Sperre nur Einträge entfernen,
 *   die älter als eine Stunde sind; ist die Liste danach leer, wird die Datei
 *   gelöscht. Schlüssel und Sperrdatei bleiben. Fehlt die Liste oder lässt
 *   sie sich nicht sperren, lesen oder schreiben, bleibt alles, wie es ist.
 * Es gelten dieselben Schutzprüfungen wie bei der Sperre: keinem Symlink
 * folgen, nur der eigene Ordner mit 0700, nur die eigenen festen Dateinamen.
 * Fehler bleiben still, höchstens ein Protokolleintrag ohne Pfad.
 */
function cs_sperre_aufraeumen(array $k): void
{
    $ordner = cs_sperre_ordner(false);
    if ($ordner === null) {
        return;
    }
    if (($k['aktiv_eingestellt'] ?? null) === false || !cs_sperre_an($k)) {
        cs_sperre_alles_loeschen($ordner);
        return;
    }
    $liste = $ordner . DIRECTORY_SEPARATOR . 'anfragen.json';
    clearstatcache(true, $liste);
    if (@lstat($liste) === false) {
        return; // keine Liste: nichts aufzuräumen, keine Sperre nötig
    }
    $sperre = cs_sperre_sperren($ordner, true);
    if ($sperre === null) {
        return;
    }
    try {
        $gelesen = cs_sperre_lesen($ordner, time());
        if ($gelesen !== null && $gelesen[1]) {
            cs_sperre_ablegen($ordner, $gelesen[0]);
        }
    } finally {
        cs_sperre_freigeben($sperre);
    }
}

/**
 * Löschzweig von cs_sperre_aufraeumen: löscht Liste, Schlüssel, die
 * Zwischendateien und zuletzt die Sperrdatei, dann den leeren Ordner. Er läuft
 * nur, wenn die Konfiguration den Versand ausschaltet oder keine Grenze gilt;
 * dann schreibt keine Anfrage mehr in die Liste. Lässt sich die Sperrdatei
 * sperren, wird unter ihrer Sperre gelöscht (falls eine Anfrage noch mit der
 * vorherigen Konfiguration läuft); angelegt wird sie dafür nicht, sonst
 * legten gleichzeitige Aufrufe sie einander immer wieder neu an. Fehlt sie
 * oder lässt sie sich nicht sperren (Symlink, Ordner, fremde Rechte), wird
 * ohne Sperre gelöscht: Dann kann auch keine Anfrage die Liste benutzen.
 * Einem Symlink wird nie gefolgt, er bleibt stehen; dann bleibt auch der
 * Ordner, und es gibt einen Protokolleintrag ohne Pfad.
 */
function cs_sperre_alles_loeschen(string $ordner): void
{
    $sperre = cs_sperre_sperren($ordner, false);
    $ok = true;
    try {
        foreach (['anfragen.json', 'anfragen.json.neu', 'schluessel.bin', 'schluessel.bin.neu', 'sperre.lock'] as $name) {
            $ok = cs_sperre_loeschen($ordner . DIRECTORY_SEPARATOR . $name) && $ok;
        }
    } finally {
        if ($sperre !== null) {
            cs_sperre_freigeben($sperre);
        }
    }
    if ($ok && !@rmdir($ordner)) {
        clearstatcache(true, $ordner);
        $ok = !@is_dir($ordner); // eine gleichzeitige Anfrage war schneller
    }
    if (!$ok) {
        cs_log('Sperrliste konnte nicht ganz geloescht werden');
    }
}

/**
 * Privater Ordner (0700) im temporären Verzeichnis, eindeutig pro
 * Website-Ordner. Ein Symlink gilt nie; ein Ordner mit anderen Rechten nur,
 * wenn er sich auf 0700 setzen lässt. Mit $anlegen = false wird ein fehlender
 * Ordner nicht angelegt (null).
 */
function cs_sperre_ordner(bool $anlegen = true): ?string
{
    $basis = rtrim(sys_get_temp_dir(), '/\\');
    if ($basis === '') {
        return null;
    }
    $ordner = $basis . DIRECTORY_SEPARATOR . 'cs-anfrage-' . substr(hash('sha256', __DIR__), 0, 16);
    clearstatcache(true, $ordner);
    if (@is_link($ordner)) {
        return null;
    }
    if (!@is_dir($ordner)) {
        if (!$anlegen) {
            return null;
        }
        $alteMaske = umask(0077);
        @mkdir($ordner, 0700);
        umask($alteMaske);
        clearstatcache(true, $ordner);
        if (!@is_dir($ordner) || @is_link($ordner)) {
            return null;
        }
    }
    $rechte = @fileperms($ordner);
    if ($rechte === false) {
        return null;
    }
    if (($rechte & 0777) !== 0700) {
        if (!@chmod($ordner, 0700)) {
            return null;
        }
        clearstatcache(true, $ordner);
        $rechte = @fileperms($ordner);
        if ($rechte === false || ($rechte & 0777) !== 0700) {
            return null;
        }
    }
    return @is_writable($ordner) ? $ordner : null;
}

/**
 * Öffnet die Sperrdatei sperre.lock im privaten Ordner und sperrt sie
 * exklusiv (flock mit LOCK_EX; wartet, bis eine gleichzeitige Anfrage sie
 * freigibt). Einem Symlink wird nie gefolgt: Angelegt wird nur mit 'x'
 * (O_EXCL), und nach dem Sperren muss der Name noch auf dieselbe gewöhnliche
 * Datei zeigen (dev/ino). Wurde sie gelöscht, während hier auf die Sperre
 * gewartet wurde (Löschzweig), oder gleichzeitig angelegt, wird neu geöffnet,
 * höchstens fünfmal; mit $anlegen wird dabei auch der private Ordner neu
 * angelegt, falls ihn der Löschzweig eben entfernt hat.
 * @return resource|null gesperrter Handle (freigeben mit cs_sperre_freigeben);
 *                       null, wenn sich die Datei nicht öffnen oder sperren
 *                       lässt oder wenn sie fehlt und $anlegen false ist
 */
function cs_sperre_sperren(string $ordner, bool $anlegen)
{
    $pfad = $ordner . DIRECTORY_SEPARATOR . 'sperre.lock';
    for ($versuch = 0; $versuch < 5; $versuch++) {
        clearstatcache(true, $pfad);
        $name = @lstat($pfad);
        if ($name === false) {
            if (!$anlegen) {
                return null;
            }
            $alteMaske = umask(0077);
            $handle = @fopen($pfad, 'xb');
            umask($alteMaske);
        } elseif (($name['mode'] & 0170000) === 0100000) {
            $handle = @fopen($pfad, 'r+b');
        } else {
            return null; // Symlink, Ordner o. Ä.
        }
        if ($handle === false) {
            // Eben gleichzeitig angelegt oder gelöscht, vielleicht samt Ordner
            // (Löschzweig einer Anfrage mit vorheriger Konfiguration): noch einmal.
            if ($anlegen && cs_sperre_ordner(true) !== $ordner) {
                return null;
            }
            continue;
        }
        if (!@flock($handle, LOCK_EX)) {
            fclose($handle);
            return null;
        }
        clearstatcache(true, $pfad);
        $offen = @fstat($handle);
        $name = @lstat($pfad);
        if (is_array($offen) && is_array($name) && $offen['dev'] === $name['dev'] && $offen['ino'] === $name['ino']
            && ($offen['mode'] & 0170000) === 0100000) {
            if (($offen['mode'] & 0077) === 0 || @chmod($pfad, 0600)) {
                return $handle;
            }
            cs_sperre_freigeben($handle);
            return null;
        }
        cs_sperre_freigeben($handle);
    }
    return null;
}

/** @param resource $sperre Handle aus cs_sperre_sperren */
function cs_sperre_freigeben($sperre): void
{
    flock($sperre, LOCK_UN);
    fclose($sperre);
}

/**
 * Zufallsschlüssel für den HMAC (32 Bytes, Rechte 0600). Nur unter der Sperre
 * aufrufen: Fehlt er, wird er hier einmalig mit random_bytes erzeugt und atomar
 * abgelegt. Hat die Datei nicht genau 32 Bytes (etwa nach einem Absturz einer
 * älteren Fassung), wird sie ersetzt (Protokolleintrag ohne Werte); bisherige
 * Einträge zählen dann nur noch für die Gesamtgrenze. Ein Symlink oder Ordner
 * unter dem Namen, eine nicht lesbare Datei oder Rechte, die sich nicht auf
 * 0600 setzen lassen, machen die Sperrliste unbenutzbar (null).
 */
function cs_sperre_schluessel(string $ordner): ?string
{
    $pfad = $ordner . DIRECTORY_SEPARATOR . 'schluessel.bin';
    clearstatcache(true, $pfad);
    $name = @lstat($pfad);
    if ($name !== false) {
        if (($name['mode'] & 0170000) !== 0100000) {
            return null;
        }
        $inhalt = @file_get_contents($pfad, false, null, 0, 33);
        if (!is_string($inhalt)) {
            return null;
        }
        if (strlen($inhalt) === 32) {
            if (($name['mode'] & 0077) !== 0 && !@chmod($pfad, 0600)) {
                return null;
            }
            return $inhalt;
        }
        cs_log('Schluessel der Sperrliste ungueltig, neu erzeugt');
    }
    try {
        $neu = random_bytes(32);
    } catch (Throwable) {
        return null;
    }
    return cs_sperre_schreiben($pfad, $neu) ? $neu : null;
}

/**
 * Liest die Sperrliste (nur unter der Sperre aufrufen) und behält nur gültige
 * Einträge der letzten Stunde (Schlüssel aus 64 Hex-Zeichen, Zeitstempel als
 * ganze Zahlen). Fehlt die Datei, ist die Liste leer. Lässt sich ein nicht
 * leerer Inhalt nicht als JSON-Objekt lesen (etwa abgeschnitten), beginnt die
 * Liste neu; das kommt ohne Werte ins Protokoll. Ebenso bei einer Liste über
 * CS_SPERRE_MAX_BYTES (laut fstat oder beim Lesen): Gelesen werden nie mehr
 * als CS_SPERRE_MAX_BYTES + 1 Bytes. Sonst könnte eine sehr grosse Datei den
 * Speicher sprengen; jeder Aufruf, auch ?status=1, endete dann mit einem
 * leeren 500, und die Liste bliebe liegen.
 * @return array{0: array<string, list<int>>, 1: bool}|null die Liste und ob sie
 *         zurückgeschrieben (oder gelöscht) werden muss; null, wenn unter dem
 *         Namen etwas anderes als eine gewöhnliche Datei liegt oder sie sich
 *         nicht lesen lässt
 */
function cs_sperre_lesen(string $ordner, int $jetzt): ?array
{
    $datei = $ordner . DIRECTORY_SEPARATOR . 'anfragen.json';
    clearstatcache(true, $datei);
    $name = @lstat($datei);
    if ($name === false) {
        return [[], false];
    }
    if (($name['mode'] & 0170000) !== 0100000) {
        return null; // Symlink, Ordner o. Ä.: nie folgen
    }
    $handle = @fopen($datei, 'rb');
    if ($handle === false) {
        return null;
    }
    $offen = @fstat($handle);
    $gleich = is_array($offen) && $offen['dev'] === $name['dev'] && $offen['ino'] === $name['ino'];
    $zuGross = $gleich && $offen['size'] > CS_SPERRE_MAX_BYTES;
    $inhalt = ($gleich && !$zuGross) ? @stream_get_contents($handle, CS_SPERRE_MAX_BYTES + 1) : false;
    fclose($handle);
    if ($zuGross || (is_string($inhalt) && strlen($inhalt) > CS_SPERRE_MAX_BYTES)) {
        cs_log('Sperrliste zu gross, neu begonnen');
        return [[], true];
    }
    if (!is_string($inhalt)) {
        return null;
    }
    if ($inhalt === '') {
        return [[], true]; // leere Datei (etwa aus einer älteren Fassung): löschen
    }
    $daten = json_decode($inhalt, true);
    if (!is_array($daten) || ($daten !== [] && array_is_list($daten))) {
        cs_log('Sperrliste beschaedigt, neu begonnen');
        return [[], true];
    }
    $aktuell = [];
    foreach ($daten as $wert => $zeiten) {
        if (!is_string($wert) || preg_match('/^[0-9a-f]{64}$/', $wert) !== 1 || !is_array($zeiten)) {
            continue;
        }
        $gueltig = array_values(array_filter($zeiten, static fn (mixed $z): bool => is_int($z) && $z > $jetzt - 3600 && $z <= $jetzt + 60));
        if ($gueltig !== []) {
            $aktuell[$wert] = $gueltig;
        }
    }
    return [$aktuell, $aktuell === [] || $aktuell !== $daten];
}

/**
 * Schreibt die Liste zurück (nur unter der Sperre aufrufen). Eine leere Liste
 * bleibt nicht liegen: Dann wird die Datei gelöscht. Rückgabe: false, wenn
 * das nicht gelingt; die alte Liste bleibt dann unverändert.
 */
function cs_sperre_ablegen(string $ordner, array $liste): bool
{
    $datei = $ordner . DIRECTORY_SEPARATOR . 'anfragen.json';
    if ($liste === []) {
        return cs_sperre_loeschen($datei);
    }
    $json = json_encode($liste, JSON_UNESCAPED_SLASHES);
    return is_string($json) && cs_sperre_schreiben($datei, $json);
}

/**
 * Schreibt eine eigene Datei atomar (nur unter der Sperre aufrufen): zuerst
 * ganz in «<Name>.neu», angelegt mit 'x' (O_EXCL, also nie über einen
 * Symlink) und Rechten 0600, dann per rename an ihren Platz. Jeder Schritt
 * wird geprüft; scheitert einer, wird die Zwischendatei entfernt, und die
 * bisherige Datei bleibt, wie sie war.
 */
function cs_sperre_schreiben(string $pfad, string $inhalt): bool
{
    $neu = $pfad . '.neu';
    if (!cs_sperre_loeschen($neu)) { // Rest eines Abbruchs; ein Symlink bleibt stehen
        return false;
    }
    $alteMaske = umask(0077);
    $handle = @fopen($neu, 'xb');
    umask($alteMaske);
    if ($handle === false) {
        return false;
    }
    $ok = @fwrite($handle, $inhalt) === strlen($inhalt) && @fflush($handle);
    if ($ok && function_exists('fsync')) {
        $ok = @fsync($handle);
    }
    $ok = @fclose($handle) && $ok;
    $ok = $ok && @chmod($neu, 0600) && @rename($neu, $pfad);
    if (!$ok) {
        cs_sperre_loeschen($neu);
    }
    return $ok;
}

/** Liegt unter dem Namen nichts oder eine gewöhnliche Datei (kein Symlink, kein Ordner)? */
function cs_sperre_name_ok(string $pfad): bool
{
    clearstatcache(true, $pfad);
    $name = @lstat($pfad);
    return $name === false || ($name['mode'] & 0170000) === 0100000;
}

/**
 * Lässt sich die Datei zum Lesen öffnen (nach cs_sperre_name_ok, also kein
 * Symlink)? Fehlt sie, ja. Ausgewertet wird sie hier nicht, sonst käme eine
 * beschädigte Liste doppelt ins Protokoll.
 */
function cs_sperre_lesbar(string $pfad): bool
{
    clearstatcache(true, $pfad);
    if (@lstat($pfad) === false) {
        return true;
    }
    $handle = @fopen($pfad, 'rb');
    if ($handle === false) {
        return false;
    }
    fclose($handle);
    return true;
}

/**
 * Löscht eine der eigenen Dateien im privaten Ordner, aber nur eine
 * gewöhnliche Datei: Einem Symlink wird nie gefolgt, er bleibt stehen, ebenso
 * ein Ordner. Rückgabe: true, wenn danach nichts mehr unter dem Namen liegt
 * (auch wenn eine gleichzeitige Anfrage schneller war).
 */
function cs_sperre_loeschen(string $pfad): bool
{
    clearstatcache(true, $pfad);
    if (!@is_link($pfad) && @is_file($pfad)) {
        @unlink($pfad);
        clearstatcache(true, $pfad);
    }
    return !@is_link($pfad) && !@file_exists($pfad);
}

/**
 * Kennung für die Grenze pro Adresse: IPv4 unverändert, IPv6 auf das /56-Netz
 * gekürzt. Privatanschlüsse erhalten oft ein /56 oder /48 und damit viele
 * /64-Netze; gegen viele Adressen zugleich hilft die Gesamtgrenze.
 * IPv4-gemappte Adressen (::ffff:a.b.c.d) zählen wie IPv4.
 */
function cs_ip_kennung(): string
{
    $ip = (string) ($_SERVER['REMOTE_ADDR'] ?? '');
    if (str_contains($ip, ':')) {
        $binaer = @inet_pton($ip);
        if (is_string($binaer) && strlen($binaer) === 16) {
            if (substr($binaer, 0, 12) === str_repeat("\0", 10) . "\xFF\xFF") {
                $ipv4 = @inet_ntop(substr($binaer, 12));
                return is_string($ipv4) ? $ipv4 : $ip;
            }
            return bin2hex(substr($binaer, 0, 7)) . '::/56';
        }
    }
    return $ip;
}

// ===========================================================================
// Angaben prüfen
// ===========================================================================

/**
 * @return array{0: array{name:string,telefon:string,email:string,leistung:list<string>,projektort:string,beschreibung:string}, 1: array<string,string>}
 */
function cs_angaben_pruefen(array $post): array
{
    $felder = [];

    [$name, $fehler] = cs_einzeilig($post['name'] ?? '', CS_MAX_NAME);
    if ($fehler !== null) {
        $felder['name'] = CS_TEXT[$fehler === 'leer' ? 'name' : 'name_' . $fehler];
    }

    [$telefon, $fehlerTelefon] = cs_einzeilig($post['telefon'] ?? '', CS_MAX_TELEFON);
    $telefonOk = $fehlerTelefon === null || $fehlerTelefon === 'leer';
    if ($fehlerTelefon === null && (preg_match('/^[0-9 +()\/.\-]+$/', $telefon) !== 1 || preg_match('/\d/', $telefon) !== 1)) {
        $telefonOk = false;
    }
    if (!$telefonOk || $fehlerTelefon === 'leer') {
        $telefon = '';
    }

    [$email, $fehlerEmail] = cs_einzeilig($post['email'] ?? '', CS_MAX_EMAIL);
    $emailOk = $fehlerEmail === null || $fehlerEmail === 'leer';
    if ($fehlerEmail === null && !cs_adresse_gueltig($email)) {
        $emailOk = false;
    }
    if (!$emailOk || $fehlerEmail === 'leer') {
        $email = '';
    }

    if ($telefonOk && $emailOk && $telefon === '' && $email === '') {
        $felder['kontakt'] = CS_TEXT['kontakt'];
    }
    if (!$telefonOk) {
        $felder['telefon'] = CS_TEXT['telefon'];
    }
    if (!$emailOk) {
        $felder['email'] = CS_TEXT['email'];
    }

    $roh = $post['leistung'] ?? [];
    if (is_string($roh)) {
        $roh = [$roh];
    }
    $leistungen = [];
    $fehlerLeistung = null;
    if (!is_array($roh) || count($roh) > 10) {
        $fehlerLeistung = 'leistung_liste';
    } else {
        foreach ($roh as $eintrag) {
            if ($eintrag === '') {
                continue;
            }
            if (!is_string($eintrag) || !in_array($eintrag, CS_LEISTUNGEN, true)) {
                $fehlerLeistung = 'leistung_liste';
                break;
            }
        }
        if ($fehlerLeistung === null) {
            foreach (CS_LEISTUNGEN as $leistung) {
                if (in_array($leistung, $roh, true)) {
                    $leistungen[] = $leistung;
                }
            }
            if ($leistungen === []) {
                $fehlerLeistung = 'leistung';
            }
        }
    }
    if ($fehlerLeistung !== null) {
        $felder['leistung'] = CS_TEXT[$fehlerLeistung];
        $leistungen = [];
    }

    [$projektort, $fehler] = cs_einzeilig($post['projektort'] ?? '', CS_MAX_PROJEKTORT);
    if ($fehler !== null) {
        $felder['projektort'] = CS_TEXT[$fehler === 'leer' ? 'projektort' : 'projektort_' . $fehler];
    }

    [$beschreibung, $fehler] = cs_mehrzeilig($post['beschreibung'] ?? '', CS_MAX_BESCHREIBUNG);
    if ($fehler !== null) {
        $felder['beschreibung'] = CS_TEXT[$fehler === 'leer' ? 'beschreibung' : 'beschreibung_' . $fehler];
    }

    $daten = [
        'name'         => $name,
        'telefon'      => $telefon,
        'email'        => $email,
        'leistung'     => $leistungen,
        'projektort'   => $projektort,
        'beschreibung' => $beschreibung,
    ];
    return [$daten, $felder];
}

/**
 * Einzeiliges Feld: gültiges UTF-8, keine Steuerzeichen (auch kein CR, LF oder
 * Tabulator) und keine Zeilentrenner – so kann nichts in Kopfzeilen gelangen.
 * @return array{0:string, 1:?string} Wert und Fehler (null, 'leer', 'lang', 'zeichen')
 */
function cs_einzeilig(mixed $wert, int $max): array
{
    if (!is_string($wert)) {
        return ['', 'zeichen'];
    }
    if (strlen($wert) > $max * 4 + 64) {
        return ['', 'lang'];
    }
    if (preg_match('//u', $wert) !== 1) {
        return ['', 'zeichen'];
    }
    if (preg_match('/[\p{Cc}\x{2028}\x{2029}]/u', $wert) === 1) {
        return ['', 'zeichen'];
    }
    $wert = cs_trimmen($wert);
    if ($wert === '') {
        return ['', 'leer'];
    }
    if (cs_zeichenzahl($wert) > $max) {
        return [$wert, 'lang'];
    }
    return [$wert, null];
}

/**
 * Mehrzeiliges Feld: Zeilenumbrüche werden auf LF vereinheitlicht (CRLF und CR
 * → LF), erst dann wird gezählt. Erlaubt sind LF und Tabulator, andere
 * Steuerzeichen nicht.
 * @return array{0:string, 1:?string}
 */
function cs_mehrzeilig(mixed $wert, int $max): array
{
    if (!is_string($wert)) {
        return ['', 'zeichen'];
    }
    if (strlen($wert) > $max * 5 + 64) {
        return ['', 'lang'];
    }
    if (preg_match('//u', $wert) !== 1) {
        return ['', 'zeichen'];
    }
    $wert = str_replace(["\r\n", "\r"], "\n", $wert);
    $wert = (string) preg_replace('/[\x{2028}\x{2029}]/u', "\n", $wert);
    if (preg_match('/(?![\n\t])\p{Cc}/u', $wert) === 1) {
        return ['', 'zeichen'];
    }
    $wert = cs_trimmen($wert);
    if ($wert === '') {
        return ['', 'leer'];
    }
    if (cs_zeichenzahl($wert) > $max) {
        return [$wert, 'lang'];
    }
    return [$wert, null];
}

/** Entfernt Leerraum (auch Unicode-Leerzeichen) am Anfang und Ende; erwartet gültiges UTF-8. */
function cs_trimmen(string $wert): string
{
    return (string) preg_replace('/^\s+|\s+$/u', '', $wert);
}

/** Anzahl Zeichen (Unicode-Codepunkte) eines gültigen UTF-8-Textes. */
function cs_zeichenzahl(string $wert): int
{
    return (int) preg_match_all('/./su', $wert);
}

/**
 * Gewöhnliche E-Mail-Adresse: FILTER_VALIDATE_EMAIL, höchstens 254 Zeichen, keine
 * Anführungszeichen oder IP-Literale. (Ohne Konstanten, weil diese Funktion schon
 * beim Laden der Konfiguration oben in der Datei läuft.)
 */
function cs_adresse_gueltig(string $adresse): bool
{
    if ($adresse === '' || strlen($adresse) > 254) {
        return false;
    }
    if (filter_var($adresse, FILTER_VALIDATE_EMAIL) === false) {
        return false;
    }
    return preg_match('/^[A-Za-z0-9!#$%&\'*+\/=?^_`{|}~.-]{1,64}@[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?(?:\.[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?)+$/', $adresse) === 1;
}

// ===========================================================================
// Fotos prüfen
// ===========================================================================

/**
 * Angekündigte Zahl der Fotos aus dem Feld «fotos_anzahl» (nur Ziffern).
 * Fehlt es oder ist es ungültig, gilt 0.
 */
function cs_fotos_angekuendigt(array $post): int
{
    $wert = $post['fotos_anzahl'] ?? '';
    return (is_string($wert) && preg_match('/^\d{1,3}$/D', $wert) === 1) ? (int) $wert : 0;
}

/**
 * Prüft die Fotos gegen die wirksamen Grenzen und gegen die angekündigte Zahl.
 * Ist file_uploads aus oder max_file_uploads überschritten, verwirft PHP
 * Dateien, ohne dass sie in $_FILES auftauchen; erst der Vergleich mit der
 * Ankündigung zeigt dann, dass Fotos fehlen ('fehlen').
 * @return array{fehler:?string, code:int, dateien:list<array{pfad:string,endung:string,typ:string}>}
 *         fehler: null, 'anzahl', 'fehlen', 'typ', 'unvollstaendig', 'groesse', 'gesamt' oder 'server'
 */
function cs_fotos_pruefen(array $g, int $angekuendigt): array
{
    $ergebnis = ['fehler' => null, 'code' => 0, 'dateien' => []];
    // Mehr Fotos angekündigt, als möglich sind (bei 0: gar keine).
    if ($angekuendigt > $g['dateien']) {
        $ergebnis['fehler'] = 'anzahl';
        return $ergebnis;
    }
    $belegt = [];
    if (isset($_FILES['fotos'])) {
        $plaetze = cs_foto_plaetze($_FILES['fotos']);
        if ($plaetze === null) {
            $ergebnis['fehler'] = 'typ';
            return $ergebnis;
        }
        foreach ($plaetze as $platz) {
            if ($platz['error'] !== UPLOAD_ERR_NO_FILE) { // leeres Dateifeld: kein Foto gewählt
                $belegt[] = $platz;
            }
        }
    }
    if ($belegt === []) {
        if ($angekuendigt > 0) {
            $ergebnis['fehler'] = 'fehlen'; // angekündigt, aber keines angekommen
        }
        return $ergebnis;
    }

    // Fehler des Servers (UPLOAD_ERR_NO_TMP_DIR, UPLOAD_ERR_CANT_WRITE,
    // UPLOAD_ERR_EXTENSION oder unbekannte Codes) haben Vorrang.
    foreach ($belegt as $platz) {
        if (!in_array($platz['error'], [UPLOAD_ERR_OK, UPLOAD_ERR_INI_SIZE, UPLOAD_ERR_FORM_SIZE, UPLOAD_ERR_PARTIAL], true)) {
            return ['fehler' => 'server', 'code' => $platz['error'], 'dateien' => []];
        }
    }
    if (count($belegt) > $g['dateien']) {
        $ergebnis['fehler'] = 'anzahl';
        return $ergebnis;
    }
    // Weniger angekommen als angekündigt: PHP hat Dateien verworfen.
    if (count($belegt) < $angekuendigt) {
        $ergebnis['fehler'] = 'fehlen';
        return $ergebnis;
    }

    $arten = [];
    $summe = 0;
    $dateien = [];
    foreach ($belegt as $platz) {
        if ($platz['error'] === UPLOAD_ERR_PARTIAL) {
            $arten['unvollstaendig'] = true;
            continue;
        }
        if ($platz['error'] !== UPLOAD_ERR_OK) { // UPLOAD_ERR_INI_SIZE oder UPLOAD_ERR_FORM_SIZE
            $arten['groesse'] = true;
            continue;
        }
        if (!is_uploaded_file($platz['tmp'])) {
            return ['fehler' => 'server', 'code' => -1, 'dateien' => []];
        }
        clearstatcache(true, $platz['tmp']);
        $groesse = @filesize($platz['tmp']);
        if ($groesse === false) {
            return ['fehler' => 'server', 'code' => -2, 'dateien' => []];
        }
        $summe += $groesse;
        if ($groesse > $g['datei_bytes']) {
            $arten['groesse'] = true;
        }
        $typ = cs_bildtyp($platz['tmp']);
        if ($typ === null) {
            $arten['typ'] = true;
            continue;
        }
        $dateien[] = ['pfad' => $platz['tmp'], 'endung' => $typ[0], 'typ' => $typ[1]];
    }
    if ($summe > $g['gesamt_bytes']) {
        $arten['gesamt'] = true;
    }
    foreach (['typ', 'unvollstaendig', 'groesse', 'gesamt'] as $art) {
        if (isset($arten[$art])) {
            $ergebnis['fehler'] = $art;
            return $ergebnis;
        }
    }
    $ergebnis['dateien'] = $dateien;
    return $ergebnis;
}

/**
 * Bringt $_FILES['fotos'] (mehrere Dateien «fotos[]» oder eine einzelne «fotos»)
 * in eine einfache Liste. null = unerwarteter Aufbau.
 * @return list<array{error:int, tmp:string}>|null
 */
function cs_foto_plaetze(mixed $eintrag): ?array
{
    if (!is_array($eintrag) || !isset($eintrag['error'], $eintrag['tmp_name'])) {
        return null;
    }
    $codes = $eintrag['error'];
    $pfade = $eintrag['tmp_name'];
    if (!is_array($codes)) {
        $codes = [$codes];
        $pfade = [$pfade];
    }
    if (!is_array($pfade)) {
        return null;
    }
    $plaetze = [];
    foreach ($codes as $i => $code) {
        if (!is_int($code) || !array_key_exists($i, $pfade) || !is_string($pfade[$i])) {
            return null;
        }
        $plaetze[] = ['error' => $code, 'tmp' => $pfade[$i]];
    }
    return $plaetze;
}

/**
 * Erkennt den Bildtyp an den ersten Bytes (nie am Dateinamen oder am vom Browser
 * gemeldeten Typ). Rückgabe: [Endung, Content-Type] oder null.
 */
function cs_bildtyp(string $pfad): ?array
{
    $handle = @fopen($pfad, 'rb');
    if ($handle === false) {
        return null;
    }
    $kopf = (string) fread($handle, 16);
    fclose($handle);

    if (strncmp($kopf, "\xFF\xD8\xFF", 3) === 0) {
        return ['jpg', 'image/jpeg'];
    }
    if (strncmp($kopf, "\x89PNG\r\n\x1A\n", 8) === 0) {
        return ['png', 'image/png'];
    }
    if (strlen($kopf) >= 12 && substr($kopf, 0, 4) === 'RIFF' && substr($kopf, 8, 4) === 'WEBP') {
        return ['webp', 'image/webp'];
    }
    // HEIC/HEIF: ISO-BMFF mit «ftyp»-Box, massgebend ist die Hauptmarke (major brand).
    if (strlen($kopf) >= 12 && substr($kopf, 4, 4) === 'ftyp') {
        return match (substr($kopf, 8, 4)) {
            'heic', 'heix', 'heim', 'heis' => ['heic', 'image/heic'],
            'hevc', 'hevx'                 => ['heic', 'image/heic-sequence'],
            'mif1'                         => ['heif', 'image/heif'],
            'msf1'                         => ['heif', 'image/heif-sequence'],
            default                        => null,
        };
    }
    return null;
}

// ===========================================================================
// Nachricht bauen (MIME)
// ===========================================================================

function cs_betreff(array $leistungen, string $projektort): string
{
    $betreff = 'Projektanfrage';
    if ($leistungen !== []) {
        $betreff .= ': ' . implode(', ', $leistungen);
    }
    if ($projektort !== '') {
        $betreff .= ' – ' . $projektort;
    }
    return $betreff;
}

/**
 * Baut Kopfzeilen und Inhalt. Kopfzeilen: To, Subject, Date, From, Reply-To
 * (nur mit geprüfter Adresse), Message-ID, MIME-Version, Content-Type.
 * Zeilenenden CRLF, keine Zeile länger als 998 Zeichen.
 * @return array{kopf: list<array{0:string,1:string}>, koerper: string}
 */
function cs_nachricht_bauen(array $k, array $d, array $fotos): array
{
    $absender = $k['absender'];
    $domain = substr($absender, (int) strrpos($absender, '@') + 1);
    $datum = (new DateTimeImmutable('now', new DateTimeZone('Europe/Zurich')))->format('D, d M Y H:i:s O');

    $kopf = [
        ['To', $k['empfaenger']],
        ['Subject', cs_kopf_falten('Subject: ', cs_kodierte_woerter(cs_betreff($d['leistung'], $d['projektort'])))],
        ['Date', $datum],
        ['From', cs_adresse_mit_name('From: ', $k['absender_name'], $absender)],
    ];
    if ($d['email'] !== '') {
        $kopf[] = ['Reply-To', cs_adresse_mit_name('Reply-To: ', $d['name'], $d['email'])];
    }
    $kopf[] = ['Message-ID', '<' . bin2hex(random_bytes(16)) . '@' . $domain . '>'];
    $kopf[] = ['MIME-Version', '1.0'];

    $text = cs_qp(cs_textkoerper($d, count($fotos)));
    if ($fotos === []) {
        $kopf[] = ['Content-Type', 'text/plain; charset=UTF-8'];
        $kopf[] = ['Content-Transfer-Encoding', 'quoted-printable'];
        return ['kopf' => $kopf, 'koerper' => $text];
    }

    // «=_» kann weder in Base64 noch in Quoted-Printable vorkommen; 24 Hex-Zeichen
    // halten die Content-Type-Zeile unter 78 Zeichen.
    $grenze = '=_cs_' . bin2hex(random_bytes(12));
    $kopf[] = ['Content-Type', 'multipart/mixed; boundary="' . $grenze . '"'];
    $koerper = '--' . $grenze . "\r\n"
        . "Content-Type: text/plain; charset=UTF-8\r\n"
        . "Content-Transfer-Encoding: quoted-printable\r\n"
        . "\r\n"
        . $text . "\r\n";
    foreach ($fotos as $i => $foto) {
        $dateiname = 'foto-' . ($i + 1) . '.' . $foto['endung'];
        $inhalt = @file_get_contents($foto['pfad']);
        if (!is_string($inhalt)) {
            throw new CsVersandFehler('anhang');
        }
        $koerper .= '--' . $grenze . "\r\n"
            . 'Content-Type: ' . $foto['typ'] . '; name="' . $dateiname . "\"\r\n"
            . 'Content-Disposition: attachment; filename="' . $dateiname . "\"\r\n"
            . "Content-Transfer-Encoding: base64\r\n"
            . "\r\n"
            . chunk_split(base64_encode($inhalt), 76, "\r\n");
        unset($inhalt);
    }
    $koerper .= '--' . $grenze . "--\r\n";
    return ['kopf' => $kopf, 'koerper' => $koerper];
}

function cs_textkoerper(array $d, int $anzahlFotos): string
{
    $zeilen = [
        'Neue Projektanfrage über die Website concretoswiss.ch',
        '',
        'Name: ' . $d['name'],
        'Telefon: ' . ($d['telefon'] !== '' ? $d['telefon'] : '(keine Angabe)'),
        'E-Mail: ' . ($d['email'] !== '' ? $d['email'] : '(keine Angabe)'),
        'Leistung: ' . implode(', ', $d['leistung']),
        'Projektort: ' . $d['projektort'],
        '',
        'Beschreibung:',
        $d['beschreibung'],
    ];
    if ($anzahlFotos > 0) {
        $zeilen[] = '';
        $zeilen[] = 'Fotos: ' . $anzahlFotos . ' (im Anhang)';
    }
    return implode("\n", $zeilen) . "\n";
}

/**
 * Quoted-Printable (RFC 2045) für Text mit LF-Zeilenenden; Ausgabe mit CRLF,
 * Zeilen höchstens 76 Zeichen. Ein Punkt am Zeilenanfang wird als «=2E»
 * geschrieben, damit keine Zeile mit «.» beginnt (SMTP und sendmail).
 */
function cs_qp(string $text): string
{
    $ausgabe = [];
    foreach (explode("\n", $text) as $zeile) {
        $laenge = strlen($zeile);
        $aktuell = '';
        for ($i = 0; $i < $laenge; $i++) {
            $zeichen = $zeile[$i];
            $code = ord($zeichen);
            $letztes = $i === $laenge - 1;
            if (($code >= 33 && $code <= 126 && $zeichen !== '=') || (($code === 32 || $code === 9) && !$letztes)) {
                $stueck = $zeichen;
            } else {
                $stueck = sprintf('=%02X', $code);
            }
            if (strlen($aktuell) + strlen($stueck) > 75) {
                $ausgabe[] = $aktuell . '='; // weicher Zeilenumbruch
                $aktuell = '';
            }
            if ($aktuell === '' && $stueck === '.') {
                $stueck = '=2E';
            }
            $aktuell .= $stueck;
        }
        $ausgabe[] = $aktuell;
    }
    return implode("\r\n", $ausgabe);
}

/**
 * RFC 2047: UTF-8-Text als «encoded words» (Base64), höchstens 36 Bytes pro
 * Wort und nie mitten in einem Zeichen geteilt. CR und LF können so nie in
 * eine Kopfzeile gelangen.
 * @return list<string>
 */
function cs_kodierte_woerter(string $text): array
{
    if ($text === '' || preg_match_all('/./su', $text, $treffer) === false) {
        return [];
    }
    $woerter = [];
    $stueck = '';
    foreach ($treffer[0] as $zeichen) {
        if ($stueck !== '' && strlen($stueck) + strlen($zeichen) > 36) {
            $woerter[] = '=?UTF-8?B?' . base64_encode($stueck) . '?=';
            $stueck = '';
        }
        $stueck .= $zeichen;
    }
    if ($stueck !== '') {
        $woerter[] = '=?UTF-8?B?' . base64_encode($stueck) . '?=';
    }
    return $woerter;
}

/** Anzeigename (RFC 2047) und Adresse, z. B. «=?UTF-8?B?…?= <adresse>». */
function cs_adresse_mit_name(string $praefix, string $name, string $adresse): string
{
    $teile = $name === '' ? [] : cs_kodierte_woerter($name);
    $teile[] = '<' . $adresse . '>';
    return cs_kopf_falten($praefix, $teile);
}

/** Verbindet Teile mit Leerzeichen und faltet (CRLF + Leerzeichen), sobald eine Zeile 76 Zeichen überschreiten würde. */
function cs_kopf_falten(string $praefix, array $teile): string
{
    $ergebnis = '';
    $laenge = strlen($praefix);
    foreach (array_values($teile) as $i => $teil) {
        if ($i === 0) {
            $ergebnis = $teil;
            $laenge += strlen($teil);
        } elseif ($laenge + 1 + strlen($teil) > 76) {
            $ergebnis .= "\r\n " . $teil;
            $laenge = 1 + strlen($teil);
        } else {
            $ergebnis .= ' ' . $teil;
            $laenge += 1 + strlen($teil);
        }
    }
    return $ergebnis;
}

/** Vollständige Nachricht (Kopf + Leerzeile + Inhalt), genau so, wie sie gesendet wird. */
function cs_nachricht_text(array $n): string
{
    $zeilen = [];
    foreach ($n['kopf'] as [$name, $wert]) {
        $zeilen[] = $name . ': ' . $wert;
    }
    return implode("\r\n", $zeilen) . "\r\n\r\n" . $n['koerper'];
}

// ===========================================================================
// Versand
// ===========================================================================

/** Versand nur über angemeldetes SMTP (kein mail(), siehe Kopf dieser Datei). */
function cs_versenden(array $k, array $n): void
{
    // Testbetrieb: Nachricht in den Ordner schreiben statt senden.
    $testordner = (string) getenv('CS_ANFRAGE_TESTORDNER');
    if ($testordner !== '') {
        cs_testordner_schreiben($testordner, cs_nachricht_text($n));
        return;
    }
    cs_smtp_senden($k, $n);
}

function cs_testordner_schreiben(string $ordner, string $nachricht): void
{
    if (!@is_dir($ordner) || !@is_writable($ordner)) {
        throw new CsVersandFehler('testordner');
    }
    $zeit = (new DateTimeImmutable('now', new DateTimeZone('Europe/Zurich')))->format('Ymd-His');
    $pfad = rtrim($ordner, '/\\') . DIRECTORY_SEPARATOR . 'anfrage-' . $zeit . '-' . bin2hex(random_bytes(4)) . '.eml';
    if (@file_put_contents($pfad, $nachricht, LOCK_EX) !== strlen($nachricht)) {
        throw new CsVersandFehler('testordner');
    }
}

/**
 * Kleiner SMTP-Client: EHLO, STARTTLS (Pflicht im Modus 'starttls') oder
 * implizites TLS (Modus 'tls'), Zertifikatsprüfung immer eingeschaltet,
 * TLS 1.2 oder neuer, AUTH PLAIN oder LOGIN (immer: ohne Benutzer und
 * Passwort keine Verbindung, ohne angebotenes Verfahren kein MAIL FROM),
 * MAIL FROM, RCPT TO, DATA mit Punkt-Verdopplung, QUIT. Zeitlimit je
 * Schritt 20 s.
 */
function cs_smtp_senden(#[\SensitiveParameter] array $k, array $n): void
{
    $host = $k['smtp_host'];
    $modus = cs_smtp_modus($k);

    // Unverschlüsselt nur zu einem Testserver auf demselben Rechner – geprüft,
    // bevor irgendeine Verbindung aufgebaut wird (zusätzlich zur Prüfung beim
    // Laden der Konfiguration). Die Anmeldung geht dann im Klartext, aber nur
    // an diesen Rechner.
    if ($modus === 'keine' && !cs_smtp_lokal($host)) {
        throw new CsVersandFehler('konfig');
    }
    // Ohne Anmeldung wird nie gesendet, zu keinem Host: Fehlt Benutzer oder
    // Passwort oder besteht einer davon nur aus Leerraum, gibt es keine
    // Verbindung (wie beim Laden der Konfiguration). Die Werte selbst bleiben,
    // wie sie sind.
    $benutzer = $k['smtp_benutzer'];
    $passwort = $k['smtp_passwort'];
    if (cs_nur_leerraum($benutzer) || cs_nur_leerraum($passwort)) {
        throw new CsVersandFehler('konfig');
    }
    if (strtolower($host) === 'smtp.gmail.com') {
        // Falls das App-Passwort mit Leerzeichen eingefügt wurde: Leerzeichen
        // entfernen. Leer wird es dadurch nie: Ein Passwort nur aus Leerraum
        // ist oben schon abgelehnt, jedes andere behält ein Zeichen, das kein
        // Leerzeichen ist.
        $passwort = str_replace(' ', '', $passwort);
    }

    $methode = STREAM_CRYPTO_METHOD_TLSv1_2_CLIENT;
    if (defined('STREAM_CRYPTO_METHOD_TLSv1_3_CLIENT')) {
        $methode |= STREAM_CRYPTO_METHOD_TLSv1_3_CLIENT;
    }
    $ssl = [
        'verify_peer'         => true,
        'verify_peer_name'    => true,
        'allow_self_signed'   => false,
        'peer_name'           => $host,
        'SNI_enabled'         => true,
        'disable_compression' => true,
        'crypto_method'       => $methode,
    ];
    if ($k['smtp_cafile'] !== '') {
        $ssl['cafile'] = $k['smtp_cafile'];
    }
    $kontext = stream_context_create(['ssl' => $ssl]);
    $ziel = 'tcp://' . (str_contains($host, ':') ? '[' . $host . ']' : $host) . ':' . $k['smtp_port'];
    $fehlernummer = 0;
    $fehlertext = '';
    $verbindung = @stream_socket_client($ziel, $fehlernummer, $fehlertext, 20, STREAM_CLIENT_CONNECT, $kontext);
    if ($verbindung === false) {
        throw new CsVersandFehler('verbindung');
    }
    try {
        stream_set_timeout($verbindung, 20);
        if ($modus === 'tls') {
            cs_smtp_tls($verbindung, $methode);
        }
        cs_smtp_erwarten($verbindung, [220], 'begruessung');
        $ehloName = cs_ehlo_name();
        $faehigkeiten = cs_smtp_ehlo($verbindung, $ehloName);
        if ($modus === 'starttls') {
            // STARTTLS ist Pflicht: ohne Verschlüsselung werden keine Zugangsdaten gesendet.
            if (!isset($faehigkeiten['STARTTLS'])) {
                throw new CsVersandFehler('starttls');
            }
            cs_smtp_befehl($verbindung, 'STARTTLS', [220], 'starttls');
            // Vor dem TLS-Handshake sendet ein echter Server nichts mehr. Liegt schon
            // Klartext im Puffer, wurde er eingeschleust (STARTTLS-Injection): abbrechen,
            // sonst würde er später wie eine verschlüsselte Antwort gelesen.
            if ((int) (stream_get_meta_data($verbindung)['unread_bytes'] ?? 0) !== 0) {
                throw new CsVersandFehler('starttls');
            }
            cs_smtp_tls($verbindung, $methode);
            $faehigkeiten = cs_smtp_ehlo($verbindung, $ehloName);
        }
        // Anmeldung immer; bietet der Server kein Verfahren an: Abbruch vor MAIL FROM.
        cs_smtp_anmelden($verbindung, $faehigkeiten, $benutzer, $passwort);
        cs_smtp_befehl($verbindung, 'MAIL FROM:<' . $k['absender'] . '>', [250], 'mail-from');
        cs_smtp_befehl($verbindung, 'RCPT TO:<' . $k['empfaenger'] . '>', [250, 251], 'rcpt-to');
        cs_smtp_befehl($verbindung, 'DATA', [354], 'data');

        // Punkt-Verdopplung (RFC 5321, 4.5.2): beginnt eine Zeile mit «.», wird ein Punkt vorangestellt.
        $daten = cs_nachricht_text($n);
        if (str_starts_with($daten, '.')) {
            $daten = '.' . $daten;
        }
        $daten = str_replace("\r\n.", "\r\n..", $daten);
        if (!str_ends_with($daten, "\r\n")) {
            $daten .= "\r\n";
        }
        cs_smtp_schreiben($verbindung, $daten, 'data');
        unset($daten);
        cs_smtp_befehl($verbindung, '.', [250], 'data-ende');
        try {
            cs_smtp_befehl($verbindung, 'QUIT', [221], 'quit');
        } catch (CsVersandFehler) {
            // Die Nachricht ist bereits angenommen; ein Fehler beim Abmelden ändert nichts.
        }
    } finally {
        fclose($verbindung);
    }
}

/**
 * Verschlüsselung der Verbindung: 'auto' richtet sich nach dem Port (465 =
 * implizites TLS wie bei smtp.gmail.com:465, jeder andere Port STARTTLS wie
 * bei smtp.gmail.com:587); sonst gilt der eingestellte Wert.
 */
function cs_smtp_modus(array $k): string
{
    if ($k['smtp_verschluesselung'] === 'auto') {
        return (int) $k['smtp_port'] === 465 ? 'tls' : 'starttls';
    }
    return (string) $k['smtp_verschluesselung'];
}

/**
 * Testserver auf demselben Rechner (nur dorthin ist unverschlüsseltes SMTP
 * erlaubt). Die Anmeldung braucht es auch dort: Ein solcher Testserver muss
 * AUTH PLAIN oder LOGIN anbieten.
 */
function cs_smtp_lokal(string $host): bool
{
    return in_array(strtolower($host), ['127.0.0.1', '::1', 'localhost'], true);
}

/** @param resource $verbindung */
function cs_smtp_tls($verbindung, int $methode): void
{
    if (@stream_socket_enable_crypto($verbindung, true, $methode) !== true) {
        throw new CsVersandFehler('tls');
    }
}

/** @param resource $verbindung */
function cs_smtp_anmelden($verbindung, array $faehigkeiten, string $benutzer, #[\SensitiveParameter] string $passwort): void
{
    $verfahren = $faehigkeiten['AUTH'] ?? [];
    if (in_array('PLAIN', $verfahren, true)) {
        cs_smtp_befehl($verbindung, 'AUTH PLAIN ' . base64_encode("\0" . $benutzer . "\0" . $passwort), [235], 'auth');
        return;
    }
    if (in_array('LOGIN', $verfahren, true)) {
        cs_smtp_befehl($verbindung, 'AUTH LOGIN', [334], 'auth');
        cs_smtp_befehl($verbindung, base64_encode($benutzer), [334], 'auth');
        cs_smtp_befehl($verbindung, base64_encode($passwort), [235], 'auth');
        return;
    }
    throw new CsVersandFehler('auth');
}

/**
 * @param resource $verbindung
 * @return array<string, list<string>> Erweiterungen aus der EHLO-Antwort, z. B. ['AUTH' => ['PLAIN', 'LOGIN']]
 */
function cs_smtp_ehlo($verbindung, string $name): array
{
    $zeilen = cs_smtp_befehl($verbindung, 'EHLO ' . $name, [250], 'ehlo');
    $faehigkeiten = [];
    foreach (array_slice($zeilen, 1) as $zeile) {
        $teile = preg_split('/[\s=]+/', strtoupper(trim($zeile)), -1, PREG_SPLIT_NO_EMPTY);
        if (!is_array($teile) || $teile === []) {
            continue;
        }
        $wort = (string) array_shift($teile);
        $faehigkeiten[$wort] = array_merge($faehigkeiten[$wort] ?? [], $teile);
    }
    return $faehigkeiten;
}

/** @param resource $verbindung */
function cs_smtp_befehl($verbindung, string $befehl, array $erwartet, string $phase): array
{
    cs_smtp_schreiben($verbindung, $befehl . "\r\n", $phase);
    return cs_smtp_erwarten($verbindung, $erwartet, $phase);
}

/** @param resource $verbindung */
function cs_smtp_erwarten($verbindung, array $erwartet, string $phase): array
{
    [$code, $zeilen] = cs_smtp_antwort($verbindung, $phase);
    if (!in_array($code, $erwartet, true)) {
        throw new CsVersandFehler($phase, $code);
    }
    return $zeilen;
}

/**
 * Liest eine (auch mehrzeilige) SMTP-Antwort: «250-…» geht weiter, «250 …» schliesst ab.
 * @param resource $verbindung
 * @return array{0:int, 1:list<string>}
 */
function cs_smtp_antwort($verbindung, string $phase): array
{
    $zeilen = [];
    for ($i = 0; $i < 100; $i++) {
        $zeile = fgets($verbindung, 4096);
        if ($zeile === false) {
            throw new CsVersandFehler($phase); // Zeitlimit oder Verbindung beendet
        }
        $zeile = rtrim($zeile, "\r\n");
        if (preg_match('/^(\d{3})(?:([ -])(.*))?$/s', $zeile, $t) !== 1) {
            throw new CsVersandFehler($phase);
        }
        $zeilen[] = $t[3] ?? '';
        if (($t[2] ?? '') !== '-') {
            return [(int) $t[1], $zeilen];
        }
    }
    throw new CsVersandFehler($phase);
}

/** @param resource $verbindung */
function cs_smtp_schreiben($verbindung, string $daten, string $phase): void
{
    $laenge = strlen($daten);
    $position = 0;
    while ($position < $laenge) {
        $geschrieben = @fwrite($verbindung, substr($daten, $position, 65536));
        if ($geschrieben === false || $geschrieben === 0) {
            throw new CsVersandFehler($phase);
        }
        $position += $geschrieben;
    }
}

/** Name für EHLO: der Servername, sofern er wie ein Hostname aussieht, sonst «localhost». */
function cs_ehlo_name(): string
{
    $name = strtolower((string) ($_SERVER['SERVER_NAME'] ?? ''));
    if (filter_var($name, FILTER_VALIDATE_IP, FILTER_FLAG_IPV4) !== false) {
        return '[' . $name . ']';
    }
    if (preg_match('/^(?=.{1,253}$)[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?(?:\.[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?)*$/', $name) === 1) {
        return $name;
    }
    return 'localhost';
}

// ===========================================================================
// Antworten
// ===========================================================================

function cs_log(string $text): void
{
    error_log('anfrage.php: ' . $text);
}

function cs_will_json(): bool
{
    $accept = $_SERVER['HTTP_ACCEPT'] ?? '';
    return is_string($accept) && stripos($accept, 'application/json') !== false;
}

function cs_grundkoepfe(): void
{
    header_remove('X-Powered-By');
    header('X-Content-Type-Options: nosniff');
    header('Cache-Control: no-store');
    header('Referrer-Policy: same-origin');
    header('X-Robots-Tag: noindex');
}

/** JSON, wenn der Browser es verlangt (Accept), sonst eine kurze HTML-Seite. */
function cs_antworten(int $status, array $json, string $titel, string $text, array $felder = [], ?string $mailto = null): never
{
    header('Vary: Accept');
    if (cs_will_json()) {
        cs_json_senden($status, $json);
    }
    cs_html_senden($status, $titel, $text, $felder, $mailto);
}

function cs_json_senden(int $status, array $daten): never
{
    http_response_code($status);
    cs_grundkoepfe();
    header('Content-Type: application/json; charset=utf-8');
    $json = json_encode($daten, JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES);
    echo is_string($json) ? $json : '{"ok":false}';
    exit;
}

/** Schlichte, barrierearme HTML-Seite, auch ohne CSS lesbar; alle Texte maskiert. */
function cs_html_senden(int $status, string $titel, string $text, array $felder = [], ?string $mailto = null): never
{
    $css = 'body{margin:0;padding:1.5rem;font:1.0625rem/1.55 system-ui,-apple-system,"Segoe UI",Roboto,sans-serif;color:#1d1d1b;background:#fff}'
        . 'main{max-width:38rem;margin:0 auto}h1{font-size:1.5rem;line-height:1.25}a{color:#0b4f8a}li{margin:.3rem 0}';
    http_response_code($status);
    cs_grundkoepfe();
    header('Content-Type: text/html; charset=utf-8');
    header("Content-Security-Policy: default-src 'none'; style-src 'sha256-" . base64_encode(hash('sha256', $css, true))
        . "'; base-uri 'none'; form-action 'none'; frame-ancestors 'none'");

    $h = static fn (string $s): string => htmlspecialchars($s, ENT_QUOTES | ENT_SUBSTITUTE | ENT_HTML5, 'UTF-8');
    $seite = [
        '<!DOCTYPE html>',
        '<html lang="de-CH">',
        '<head>',
        '<meta charset="utf-8">',
        '<meta name="viewport" content="width=device-width, initial-scale=1">',
        '<meta name="robots" content="noindex">',
        '<title>' . $h($titel . ' – T&G ConcretoSwiss') . '</title>',
        '<style>' . $css . '</style>',
        '</head>',
        '<body>',
        '<main>',
        '<h1>' . $h($titel) . '</h1>',
        '<p>' . $h($text) . '</p>',
    ];
    if ($felder !== []) {
        $seite[] = '<ul>';
        foreach ($felder as $feld => $meldung) {
            $seite[] = '<li>' . $h((CS_FELDNAMEN[$feld] ?? (string) $feld) . ': ' . $meldung) . '</li>';
        }
        $seite[] = '</ul>';
    }
    if ($mailto !== null) {
        $seite[] = '<p><a href="' . $h($mailto) . '">Anfrage im E-Mail-Programm öffnen</a></p>';
        $seite[] = '<p>Fotos können Sie dort als Anhang hinzufügen.</p>';
    }
    $seite[] = '<p>E-Mail: <a href="' . $h('mailto:' . CS_ADRESSE) . '">' . $h(CS_ADRESSE) . '</a></p>';
    $seite[] = '<p><a href="index.html#anfrage">Zurück zum Anfrageformular</a></p>';
    $seite[] = '</main>';
    $seite[] = '</body>';
    $seite[] = '</html>';
    echo implode("\n", $seite), "\n";
    exit;
}

/** Meldung zu grossen Fotos; sind gar keine Fotos möglich, sagt sie das, statt Grössen zu nennen. */
function cs_text_groesse(string $schluessel, array $g): string
{
    if ($g['dateien'] < 1) {
        return cs_text_anzahl(0);
    }
    return sprintf(CS_TEXT[$schluessel], $g['datei_mb'], $g['gesamt_mb']);
}

function cs_text_anzahl(int $max): string
{
    if ($max <= 0) {
        return 'Über dieses Formular können keine Fotos gesendet werden.';
    }
    return $max === 1 ? 'Bitte wählen Sie höchstens 1 Foto.' : sprintf('Bitte wählen Sie höchstens %d Fotos.', $max);
}

/**
 * mailto-Link an concretoswiss@gmail.com mit Betreff und Text aus den
 * gesendeten Feldern (Ersatzweg, wenn der Versand aus ist oder scheitert).
 * Nur gültiges UTF-8, ohne Steuerzeichen, auf die Höchstlängen gekürzt.
 */
function cs_mailto_link(array $post): string
{
    $leistungen = [];
    $roh = $post['leistung'] ?? [];
    if (is_string($roh)) {
        $roh = [$roh];
    }
    if (is_array($roh)) {
        foreach (CS_LEISTUNGEN as $leistung) {
            if (in_array($leistung, $roh, true)) {
                $leistungen[] = $leistung;
            }
        }
    }
    $projektort = cs_rohtext($post['projektort'] ?? null, CS_MAX_PROJEKTORT);
    $zeilen = [
        'Name: ' . cs_rohtext($post['name'] ?? null, CS_MAX_NAME),
        'Telefon: ' . cs_rohtext($post['telefon'] ?? null, CS_MAX_TELEFON),
        'E-Mail: ' . cs_rohtext($post['email'] ?? null, CS_MAX_EMAIL),
        'Leistung: ' . implode(', ', $leistungen),
        'Projektort: ' . $projektort,
        '',
        'Beschreibung:',
        cs_rohtext($post['beschreibung'] ?? null, CS_MAX_BESCHREIBUNG, true),
    ];
    $text = str_replace("\n", "\r\n", implode("\n", $zeilen));
    return 'mailto:' . CS_ADRESSE . '?subject=' . rawurlencode(cs_betreff($leistungen, $projektort)) . '&body=' . rawurlencode($text);
}

/** Bereinigter Text für den mailto-Link (ungültige Eingaben ergeben einen leeren Text). */
function cs_rohtext(mixed $wert, int $max, bool $mehrzeilig = false): string
{
    if (!is_string($wert) || $wert === '' || strlen($wert) > $max * 5 + 64 || preg_match('//u', $wert) !== 1) {
        return '';
    }
    if ($mehrzeilig) {
        $wert = str_replace(["\r\n", "\r"], "\n", $wert);
        $wert = (string) preg_replace('/[\x{2028}\x{2029}]/u', "\n", $wert);
        $wert = (string) preg_replace('/(?![\n\t])\p{Cc}/u', '', $wert);
    } else {
        $wert = (string) preg_replace('/[\p{Cc}\x{2028}\x{2029}]+/u', ' ', $wert);
    }
    $wert = cs_trimmen($wert);
    if (preg_match('/^.{0,' . $max . '}/su', $wert, $t) === 1) {
        $wert = $t[0];
    }
    return $wert;
}

// ===========================================================================
// Start
// ===========================================================================

// Zuerst die Sperrliste aufräumen: so geschieht es bei jedem Aufruf, für jede
// Methode und vor jeder Antwort (die Antworten beenden die Ausführung).
// Ein Fehler dabei hält die Anfrage nicht auf.
try {
    cs_sperre_aufraeumen($konfig);
} catch (Throwable) {
    cs_log('Sperrliste: Aufraeumen fehlgeschlagen');
}

try {
    cs_ausfuehren($konfig);
} catch (Throwable $e) {
    cs_log('Unerwarteter Fehler (Phase intern, ' . get_class($e) . ', Zeile ' . $e->getLine() . ')');
    if (!headers_sent()) {
        cs_antworten(500, ['ok' => false, 'grund' => 'versand', 'fehler' => CS_TEXT['versand']], 'Anfrage nicht gesendet', CS_TEXT['versand']);
    }
}
