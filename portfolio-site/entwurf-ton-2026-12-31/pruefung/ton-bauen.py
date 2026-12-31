# Baut film/ton.js für das Urwald-Intro aus dem Originalvideo (oder einer Tondatei).
# Der Ton muss auf der Zeitachse des Films liegen: 0 s = erstes Filmbild, 40 s = letztes Flugbild (Filmbild ÷ 60).
# Mit --ab lässt sich ein Versatz ausgleichen (Sekunden, die am Anfang wegfallen), mit --bis das Ende setzen.
# Der Pegel bleibt wie im Original; --pegel gleicht auf eine Lautheit in LUFS an, falls nötig.
# Ergebnis: MP3 (Stereo, 48 kHz, Standard 192 kbit/s), als Base64 in FILMTON("…"); so lädt es wie der Film über
# script-src, und die Sicherheitsregel auf ardit.ch muss nicht geändert werden.
# Aufruf:  python3 -I pruefung/ton-bauen.py <video-oder-ton> <ziel/film/ton.js> [--ab S] [--bis S] [--kbit 192] [--pegel LUFS]
import argparse
import base64
import json
import os
import subprocess
import tempfile

a = argparse.ArgumentParser()
a.add_argument('quelle')
a.add_argument('ziel')
a.add_argument('--ab', type=float, default=0.0, help='Versatz am Anfang in Sekunden')
a.add_argument('--bis', type=float, default=None, help='Ende in Sekunden (ohne Angabe: bis zum Schluss)')
a.add_argument('--kbit', type=int, default=192, help='MP3-Datenrate')
a.add_argument('--pegel', type=float, default=None, help='Lautheit in LUFS angleichen (ohne Angabe: wie im Original)')
o = a.parse_args()

info = json.loads(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'stream=index,codec_type,codec_name,channels,sample_rate:format=duration',
                                  '-of', 'json', o.quelle], capture_output=True, check=True, text=True).stdout)
ton = [s for s in info.get('streams', []) if s.get('codec_type') == 'audio']
assert ton, 'Die Datei hat keine Tonspur.'
dauer = float(info['format']['duration'])
print(f"Quelle: {dauer:.2f} s, Ton {ton[0].get('codec_name')} {ton[0].get('channels')} Kanäle {ton[0].get('sample_rate')} Hz")
ende = min(dauer, o.bis) if o.bis else dauer
if ende - o.ab < 40:
    print(f'Achtung: Es sind nur {ende - o.ab:.2f} s Ton da; der Flug dauert 40 s.')

with tempfile.TemporaryDirectory() as tmp:
    mp3 = os.path.join(tmp, 'ton.mp3')
    filter = ['-af', f'loudnorm=I={o.pegel}:TP=-1.5:LRA=11'] if o.pegel is not None else []
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{o.ab}', '-i', o.quelle, '-t', f'{ende - o.ab}', '-vn', *filter,
                    '-ac', '2', '-ar', '48000', '-c:a', 'libmp3lame', '-b:a', f'{o.kbit}k', mp3], check=True)
    daten = open(mp3, 'rb').read()
os.makedirs(os.path.dirname(os.path.abspath(o.ziel)), exist_ok=True)
with open(o.ziel, 'w', encoding='ascii') as f:
    f.write('FILMTON("' + base64.b64encode(daten).decode('ascii') + '")\n')
print(f'{o.ziel}: MP3 {len(daten)} B, als ton.js {os.path.getsize(o.ziel)} B')
