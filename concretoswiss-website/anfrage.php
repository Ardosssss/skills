<?php
declare(strict_types=1);

// ===========================================================================
// Konfiguration (Standardwerte)
// Hier nichts Geheimes eintragen. Eigene Werte gehören in die private Datei
// anfrage-konfig.php (Vorlage: docs/anfrage-konfig.beispiel.php).
// ===========================================================================
$konfig = [
    'aktiv'                 => false,                       // nur der Inhaber schaltet nach einem Test ein
    'empfaenger'            => 'concretoswiss@gmail.com',
    'versand'               => 'smtp',                      // 'smtp' | 'mail'
    'absender'              => 'concretoswiss@gmail.com',
    'absender_name'         => 'Website T&G ConcretoSwiss',
    'smtp_host'             => 'smtp.gmail.com',
    'smtp_port'             => 587,                         // 587 = STARTTLS, 465 = implizites TLS
    'smtp_verschluesselung' => 'auto',                      // 'auto' (Port 465 = implizites TLS, sonst STARTTLS) | 'starttls' | 'tls' | 'keine' (nur 127.0.0.1, ::1, localhost)
    'smtp_benutzer'         => 'concretoswiss@gmail.com',
    'smtp_passwort'         => '',                          // App-Passwort – NIE im Repository, nur in anfrage-konfig.php
    'smtp_cafile'           => '',                          // nur für lokale Tests mit selbst signiertem Zertifikat
    'max_dateien'           => 5,
    'max_datei_mb'          => 8,
    'max_gesamt_mb'         => 15,
    'sperre_pro_stunde'     => 5,                           // Anfragen pro IP-Hash und Stunde; 0 = aus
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
 *   POST anfrage.php          → 200 {"ok":true}
 *                               422 {"ok":false,"fehler":…,"felder":{…}}
 *                               413 {"ok":false,"fehler":…,"felder":{"fotos":…}}
 *                               429 / 403 {"ok":false,"fehler":…}
 *                               503 {"ok":false,"grund":"inaktiv","fehler":…}
 *                               500 {"ok":false,"grund":"versand","fehler":…}
 *   andere Methoden           → 405 mit «Allow: GET, HEAD, POST»
 *   Ohne «Accept: application/json» antwortet die Datei mit einer kurzen HTML-Seite.
 *
 * Ablauf eines POST: Herkunft (Origin) → Grösse → eingeschaltet? → Spamfallen
 * → Sperre → Angaben → Fotos → Nachricht bauen → Versand.
 *
 * Datenschutz: Die Datei speichert keine Angaben aus dem Formular. Ins
 * Fehlerprotokoll kommen nur die Phase und der SMTP-Antwortcode, nie Namen,
 * Adressen, Telefonnummern, IP-Adressen oder Nachrichtentexte. Für die Sperre
 * wird nur ein HMAC-SHA256-Wert der IP-Adresse mit Zeitstempeln der letzten
 * Stunde gespeichert.
 *
 * Technik: eine Datei, keine Bibliotheken, PHP 8.1 oder neuer, nur
 * Standardfunktionen (kein mbstring, fileinfo, curl oder intl). Für SMTP mit
 * TLS wird die openssl-Unterstützung der PHP-Streams verwendet.
 *
 * Versandwege (Quellen; vor dem Einrichten prüfen):
 * - Empfohlen: angemeldetes SMTP über das Gmail-Konto selbst
 *   (From = To = concretoswiss@gmail.com, Reply-To = Besucherin oder Besucher).
 *   Gmail-SMTP für Apps: smtp.gmail.com, Port 587 (STARTTLS) oder 465
 *   (implizites TLS), Anmeldung mit der vollen Adresse und einem App-Passwort
 *   (laut Google-Hilfe, vor dem Einrichten prüfen). Mit
 *   'smtp_verschluesselung' => 'auto' richtet sich die Verschlüsselung nach
 *   dem Port: 465 implizites TLS, jeder andere Port STARTTLS.
 *   App-Passwörter (support.google.com/accounts/answer/185833) setzen die
 *   Bestätigung in zwei Schritten voraus und sind nicht für Arbeits- oder
 *   Schulkonten, den Erweiterten Schutz oder die Bestätigung nur mit
 *   Sicherheitsschlüsseln verfügbar; Google bezeichnet sie als «aren't
 *   recommended and are unnecessary in most cases».
 * - 'mail' (PHP mail()) ist nicht empfohlen: Laut Infomaniak-FAQ 2150 ist
 *   mail() pro Website standardmässig ausgeschaltet, muss im Manager
 *   eingeschaltet werden (mit einer bestehenden, gültigen Adresse als «Sender
 *   Email»); Infomaniak rät davon ab (nicht angemeldet, höchstens 50 pro 24 h
 *   ohne Mail-Dienst) und empfiehlt angemeldetes SMTP. Mit einem gmail.com-
 *   Absender würde mail() zudem gegen die Google-Absenderrichtlinien
 *   (support.google.com/a/answer/81126: «Don’t impersonate Gmail From:
 *   headers.») verstossen.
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
const CS_LEISTUNGEN = ['Rückbau', 'Diamanttechnik', 'Betonkosmetik', 'Montage & Renovation'];

const CS_MAX_NAME = 100;
const CS_MAX_TELEFON = 40;
const CS_MAX_EMAIL = 254;
const CS_MAX_PROJEKTORT = 120;
const CS_MAX_BESCHREIBUNG = 600;

const CS_MIB = 1048576;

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
    'fotos_unvollstaendig' => 'Ein Foto wurde nicht vollständig übertragen. Bitte wählen Sie es noch einmal aus.',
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
 */
function cs_konfig_laden(array $standard, ?string $datei): array
{
    $konfig = $standard;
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
        return $konfig;
    }
    $fehler = false;
    foreach ($werte as $schluessel => $wert) {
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
    if ($fehler) {
        $konfig['aktiv'] = false;
    }
    return $konfig;
}

/**
 * Eingeschaltet heisst auch: Der gewählte Versandweg kann funktionieren. Fehlt
 * etwas Nötiges, bleibt der Versand aus. Dann meldet ?status=1 «aktiv»: false,
 * und das Formular bleibt beim E-Mail-Entwurf, statt jede Anfrage (samt Fotos)
 * mit einem Fehler zu beenden. Ins Protokoll kommt nur, was fehlt, nie ein Wert.
 * Mit CS_ANFRAGE_TESTORDNER (nur Tests) wird nicht gesendet, also braucht es
 * dann auch keinen Versandweg.
 */
function cs_konfig_versandbereit(array $k): array
{
    if ($k['aktiv'] !== true || (string) getenv('CS_ANFRAGE_TESTORDNER') !== '') {
        return $k;
    }
    $mangel = null;
    if ($k['versand'] === 'mail') {
        if (!function_exists('mail')) {
            $mangel = 'mail() ist auf diesem Server abgeschaltet';
        }
    } elseif ($k['smtp_verschluesselung'] === 'keine') {
        if (!cs_smtp_lokal((string) $k['smtp_host'])) {
            $mangel = "smtp_verschluesselung 'keine' ist nur fuer einen Testserver auf demselben Rechner erlaubt";
        }
    } elseif (!extension_loaded('openssl')) {
        $mangel = 'die PHP-Erweiterung openssl fehlt (TLS)';
    }
    if ($mangel === null && $k['versand'] !== 'mail' && $k['smtp_benutzer'] !== '' && $k['smtp_passwort'] === '') {
        $mangel = 'smtp_passwort fehlt';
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
            'smtp_port'         => [1, 65535],
            'max_dateien'       => [0, 20],
            'max_datei_mb'      => [1, 100],
            'max_gesamt_mb'     => [1, 200],
            'sperre_pro_stunde' => [0, 1000],
        ];
        [$min, $max] = $grenzen[$schluessel] ?? [0, PHP_INT_MAX];
        return ($wert >= $min && $wert <= $max) ? $wert : null;
    }
    if (!is_string($wert) || preg_match('/[\x00-\x1F\x7F]/', $wert) === 1) {
        return null;
    }
    return match ($schluessel) {
        'versand'               => in_array($wert, ['smtp', 'mail'], true) ? $wert : null,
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
    //    sondern unvollständig: Er läuft weiter und endet bei den Angaben (422).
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

    // 4. Spamfallen: Honigtopf-Feld «website» ausgefüllt oder zu schnell abgeschickt.
    //    Die Antwort sieht aus wie ein Erfolg, es wird aber nichts gesendet.
    if (cs_ist_spam($_POST)) {
        cs_antworten(200, ['ok' => true], 'Anfrage gesendet', CS_TEXT['danke']);
    }

    // 5. Sperre: hier nur prüfen, gezählt wird erst beim Versand (siehe cs_sperre).
    if (cs_sperre($k['sperre_pro_stunde'], false) === true) {
        cs_antworten(429, ['ok' => false, 'fehler' => CS_TEXT['sperre']], 'Zu viele Anfragen', CS_TEXT['sperre'], [], cs_mailto_link($_POST));
    }

    // 6. Angaben prüfen
    [$daten, $felder] = cs_angaben_pruefen($_POST);

    // 7. Fotos prüfen
    $fotos = cs_fotos_pruefen($g);
    if ($fotos['fehler'] === 'server') {
        cs_log('Versand fehlgeschlagen (Phase upload, Code ' . $fotos['code'] . ')');
        cs_antworten(500, ['ok' => false, 'grund' => 'versand', 'fehler' => CS_TEXT['versand']],
            'Anfrage nicht gesendet', CS_TEXT['versand'], [], cs_mailto_link($_POST));
    }
    $fotoMeldung = match ($fotos['fehler']) {
        'anzahl'         => cs_text_anzahl($g['dateien']),
        'typ'            => CS_TEXT['fotos_typ'],
        'unvollstaendig' => CS_TEXT['fotos_unvollstaendig'],
        'groesse'        => cs_text_groesse('fotos_groesse', $g),
        'gesamt'         => cs_text_groesse('fotos_gesamt', $g),
        default          => null,
    };
    if ($felder !== [] || in_array($fotos['fehler'], ['anzahl', 'typ', 'unvollstaendig'], true)) {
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
        // Fehleingaben (422), zu grosse Fotos und Spam zählen nicht. Prüfen und
        // Zählen geschehen hier gemeinsam unter Dateisperre, damit gleichzeitige
        // Anfragen die Grenze nicht überschreiten.
        if (cs_sperre($k['sperre_pro_stunde'], true) === true) {
            cs_antworten(429, ['ok' => false, 'fehler' => CS_TEXT['sperre']], 'Zu viele Anfragen', CS_TEXT['sperre'], [], cs_mailto_link($_POST));
        }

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
 * max_file_uploads, file_uploads). Mit passenden Server-Einstellungen sind es
 * genau die konfigurierten Werte.
 */
function cs_grenzen(array $k): array
{
    $anzahl = $k['max_dateien'];
    $dateiMb = $k['max_datei_mb'];
    $gesamtMb = $k['max_gesamt_mb'];

    $upload = cs_ini_bytes(ini_get('upload_max_filesize'));
    if ($upload > 0) {
        $dateiMb = min($dateiMb, max(1, intdiv($upload, CS_MIB)));
    }
    $post = cs_ini_bytes(ini_get('post_max_size'));
    if ($post > 0) {
        // 64 KB Reserve für Textfelder und die multipart-Verpackung
        $gesamtMb = min($gesamtMb, max(1, intdiv(max(0, $post - 65536), CS_MIB)));
    }
    $dateiMb = min($dateiMb, $gesamtMb);

    $hochladen = ini_get('file_uploads');
    if ($hochladen === false || !filter_var($hochladen, FILTER_VALIDATE_BOOLEAN)) {
        $anzahl = 0;
    }
    $proAnfrage = (int) ini_get('max_file_uploads');
    if ($proAnfrage > 0) {
        $anzahl = min($anzahl, $proAnfrage);
    }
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

/**
 * Honigtopf «website» muss leer sein. «gestartet» ist die Browserzeit (ms), zu
 * der das Formular bedienbar wurde; weniger als 3 s bis zum Absenden gilt als
 * Spam. Weil die Uhren der Besucher abweichen können, zählen nur Werte zwischen
 * 0 und 3 s (eine vorgehende Uhr ergibt negative Werte und wird ignoriert).
 */
function cs_ist_spam(array $post): bool
{
    $falle = $post['website'] ?? '';
    if (!is_string($falle) || trim($falle) !== '') {
        return true;
    }
    $gestartet = $post['gestartet'] ?? '';
    if (is_string($gestartet) && preg_match('/^\d{10,16}$/', $gestartet) === 1) {
        $dauer = (int) floor(microtime(true) * 1000) - (int) $gestartet;
        if ($dauer >= 0 && $dauer < 3000) {
            return true;
        }
    }
    return false;
}

// ===========================================================================
// Sperre (höchstens N Anfragen pro IP-Hash und Stunde)
// ===========================================================================

/**
 * Prüft die Sperre und zählt die Anfrage, wenn $zaehlen gesetzt ist.
 * Rückgabe: true = gesperrt, false = frei, null = übersprungen (aus oder kein
 * beschreibbarer privater Ordner). Gespeichert werden nur HMAC-SHA256-Werte der
 * IP-Adresse (mit einem einmalig erzeugten Zufallsschlüssel) und die
 * Zeitstempel der letzten Stunde – keine IP-Adressen, keine Formularangaben.
 */
function cs_sperre(int $grenze, bool $zaehlen): ?bool
{
    if ($grenze <= 0) {
        return null;
    }
    $ordner = cs_sperre_ordner();
    $schluessel = $ordner === null ? null : cs_sperre_schluessel($ordner);
    $datei = $ordner === null ? '' : $ordner . DIRECTORY_SEPARATOR . 'anfragen.json';
    $handle = false;
    if ($schluessel !== null && !@is_link($datei)) {
        $alteMaske = umask(0077);
        $handle = @fopen($datei, 'c+b');
        umask($alteMaske);
    }
    if ($handle === false || !flock($handle, LOCK_EX)) {
        if ($handle !== false) {
            fclose($handle);
        }
        static $gemeldet = false;
        if (!$gemeldet) {
            cs_log('Sperrliste nicht beschreibbar, Begrenzung uebersprungen');
            $gemeldet = true;
        }
        return null;
    }
    try {
        $inhalt = stream_get_contents($handle);
        $liste = (is_string($inhalt) && $inhalt !== '') ? json_decode($inhalt, true) : [];
        if (!is_array($liste)) {
            $liste = [];
        }
        $jetzt = time();
        $aktuell = [];
        foreach ($liste as $wert => $zeiten) {
            if (!is_string($wert) || preg_match('/^[0-9a-f]{64}$/', $wert) !== 1 || !is_array($zeiten)) {
                continue;
            }
            $gueltig = array_values(array_filter($zeiten, static fn (mixed $z): bool => is_int($z) && $z > $jetzt - 3600 && $z <= $jetzt + 60));
            if ($gueltig !== []) {
                $aktuell[$wert] = $gueltig;
            }
        }
        $kennung = hash_hmac('sha256', cs_ip_kennung(), $schluessel);
        $gesperrt = count($aktuell[$kennung] ?? []) >= $grenze;
        if (!$gesperrt && $zaehlen) {
            $aktuell[$kennung][] = $jetzt;
        }
        $json = json_encode($aktuell === [] ? new stdClass() : $aktuell, JSON_UNESCAPED_SLASHES);
        if (is_string($json)) {
            ftruncate($handle, 0);
            rewind($handle);
            fwrite($handle, $json);
            fflush($handle);
        }
        flock($handle, LOCK_UN);
        return $gesperrt;
    } finally {
        fclose($handle);
    }
}

/** Privater Ordner (0700) im temporären Verzeichnis, eindeutig pro Website-Ordner. */
function cs_sperre_ordner(): ?string
{
    $basis = rtrim(sys_get_temp_dir(), '/\\');
    if ($basis === '') {
        return null;
    }
    $ordner = $basis . DIRECTORY_SEPARATOR . 'cs-anfrage-' . substr(hash('sha256', __DIR__), 0, 16);
    if (@is_link($ordner)) {
        return null;
    }
    if (!@is_dir($ordner)) {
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

/** Zufallsschlüssel für den HMAC: einmal mit random_bytes erzeugt, Rechte 0600. */
function cs_sperre_schluessel(string $ordner): ?string
{
    $pfad = $ordner . DIRECTORY_SEPARATOR . 'schluessel.bin';
    if (@is_link($pfad)) {
        return null;
    }
    if (!@is_file($pfad)) {
        $alteMaske = umask(0077);
        $handle = @fopen($pfad, 'xb');
        umask($alteMaske);
        if ($handle !== false) {
            $neu = random_bytes(32);
            $ok = fwrite($handle, $neu) === 32;
            fclose($handle);
            @chmod($pfad, 0600);
            if ($ok) {
                return $neu;
            }
            @unlink($pfad);
            return null;
        }
    }
    // Die Datei besteht schon (oder wird gerade von einer gleichzeitigen Anfrage geschrieben).
    for ($versuch = 0; $versuch < 5; $versuch++) {
        clearstatcache(true, $pfad);
        $inhalt = @file_get_contents($pfad);
        if (is_string($inhalt) && strlen($inhalt) === 32) {
            $rechte = @fileperms($pfad);
            if ($rechte === false || (($rechte & 0077) !== 0 && !@chmod($pfad, 0600))) {
                return null;
            }
            return $inhalt;
        }
        usleep(20000);
    }
    return null;
}

/** IPv4 unverändert, IPv6 auf das /64-Netz gekürzt (ein Anschluss hat meist ein ganzes /64). */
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
            return bin2hex(substr($binaer, 0, 8)) . '::/64';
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
 * @return array{fehler:?string, code:int, dateien:list<array{pfad:string,endung:string,typ:string}>}
 *         fehler: null, 'anzahl', 'typ', 'unvollstaendig', 'groesse', 'gesamt' oder 'server'
 */
function cs_fotos_pruefen(array $g): array
{
    $ergebnis = ['fehler' => null, 'code' => 0, 'dateien' => []];
    if (!isset($_FILES['fotos'])) {
        return $ergebnis;
    }
    $plaetze = cs_foto_plaetze($_FILES['fotos']);
    if ($plaetze === null) {
        $ergebnis['fehler'] = 'typ';
        return $ergebnis;
    }
    $belegt = [];
    foreach ($plaetze as $platz) {
        if ($platz['error'] !== UPLOAD_ERR_NO_FILE) { // leeres Dateifeld: kein Foto gewählt
            $belegt[] = $platz;
        }
    }
    if ($belegt === []) {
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

function cs_versenden(array $k, array $n): void
{
    // Testbetrieb: Nachricht in den Ordner schreiben statt senden.
    $testordner = (string) getenv('CS_ANFRAGE_TESTORDNER');
    if ($testordner !== '') {
        cs_testordner_schreiben($testordner, cs_nachricht_text($n));
        return;
    }
    if ($k['versand'] === 'mail') {
        cs_mail_senden($k, $n);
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

/** PHP mail(): nicht empfohlen (siehe Kopf dieser Datei). Kopfzeilen mit CRLF getrennt. */
function cs_mail_senden(array $k, array $n): void
{
    $betreff = '';
    $kopf = [];
    foreach ($n['kopf'] as [$name, $wert]) {
        if ($name === 'To') {
            continue; // setzt mail() selbst
        }
        if ($name === 'Subject') {
            $betreff = $wert; // setzt mail() selbst
            continue;
        }
        $kopf[] = $name . ': ' . $wert;
    }
    // mail() hängt selbst einen Zeilenumbruch an den Inhalt an; ohne das letzte
    // CRLF kommt die Nachricht genau so an wie bei SMTP.
    $koerper = str_ends_with($n['koerper'], "\r\n") ? substr($n['koerper'], 0, -2) : $n['koerper'];
    if (!function_exists('mail') || @mail($k['empfaenger'], $betreff, $koerper, implode("\r\n", $kopf)) !== true) {
        throw new CsVersandFehler('mail');
    }
}

/**
 * Kleiner SMTP-Client: EHLO, STARTTLS (Pflicht im Modus 'starttls') oder
 * implizites TLS (Modus 'tls'), Zertifikatsprüfung immer eingeschaltet,
 * TLS 1.2 oder neuer, AUTH PLAIN oder LOGIN, MAIL FROM, RCPT TO, DATA mit
 * Punkt-Verdopplung, QUIT. Zeitlimit je Schritt 20 s.
 */
function cs_smtp_senden(#[\SensitiveParameter] array $k, array $n): void
{
    $host = $k['smtp_host'];
    $modus = cs_smtp_modus($k);

    // Unverschlüsselt nur zu einem Testserver auf demselben Rechner – geprüft,
    // bevor irgendeine Verbindung aufgebaut wird (zusätzlich zur Prüfung beim
    // Laden der Konfiguration).
    if ($modus === 'keine' && !cs_smtp_lokal($host)) {
        throw new CsVersandFehler('konfig');
    }
    $benutzer = $k['smtp_benutzer'];
    $passwort = $k['smtp_passwort'];
    if ($benutzer !== '' && $passwort === '') {
        throw new CsVersandFehler('konfig');
    }
    if (strtolower($host) === 'smtp.gmail.com') {
        // Falls das App-Passwort mit Leerzeichen eingefügt wurde: Leerzeichen entfernen.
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
        if ($benutzer !== '') {
            cs_smtp_anmelden($verbindung, $faehigkeiten, $benutzer, $passwort);
        }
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

/** Testserver auf demselben Rechner (nur dorthin ist unverschlüsseltes SMTP erlaubt). */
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

function cs_text_groesse(string $schluessel, array $g): string
{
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

try {
    cs_ausfuehren($konfig);
} catch (Throwable $e) {
    cs_log('Unerwarteter Fehler (Phase intern, ' . get_class($e) . ', Zeile ' . $e->getLine() . ')');
    if (!headers_sent()) {
        cs_antworten(500, ['ok' => false, 'grund' => 'versand', 'fehler' => CS_TEXT['versand']], 'Anfrage nicht gesendet', CS_TEXT['versand']);
    }
}
