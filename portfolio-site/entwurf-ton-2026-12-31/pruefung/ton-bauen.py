# Baut film/ton.js für das Urwald-Intro aus dem Originalvideo (oder einer Tondatei).
# Der Ton muss auf der Zeitachse des Films liegen: 0 s = erstes Filmbild, 40 s = letztes Flugbild,
# 40–45,6 s = Ruheschleife. Mit --ab lässt sich ein Versatz ausgleichen (Sekunden, die am Anfang wegfallen).
# Ergebnis: MP3 (128 kbit/s, Stereo, 48 kHz), als Base64 in FILMTON("…"); so lädt es wie der Film über script-src,
# und die Sicherheitsregel auf ardit.ch muss nicht geändert werden.
# Aufruf:  python3 -I pruefung/ton-bauen.py <video-oder-ton> <ziel/film/ton.js> [--ab SEKUNDEN] [--laenge 45.6]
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
a.add_argument('--laenge', type=float, default=45.6, help='Länge des Films in Sekunden')
a.add_argument('--pegel', type=float, default=-18.0, help='Ziel-Lautheit in LUFS (gleichmässig, nicht zu laut)')
o = a.parse_args()

info = json.loads(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'stream=index,codec_type,codec_name,channels,sample_rate:format=duration',
                                  '-of', 'json', o.quelle], capture_output=True, check=True, text=True).stdout)
ton = [s for s in info.get('streams', []) if s.get('codec_type') == 'audio']
assert ton, 'Die Datei hat keine Tonspur.'
dauer = float(info['format']['duration'])
print(f"Quelle: {dauer:.2f} s, Ton {ton[0].get('codec_name')} {ton[0].get('channels')} Kanäle {ton[0].get('sample_rate')} Hz")
if dauer - o.ab < o.laenge - 0.05:
    print(f'Achtung: Ab {o.ab} s sind nur {dauer - o.ab:.2f} s Ton da, der Film dauert {o.laenge} s. Der Rest bleibt still.')

with tempfile.TemporaryDirectory() as tmp:
    mp3 = os.path.join(tmp, 'ton.mp3')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{o.ab}', '-i', o.quelle, '-t', f'{o.laenge}', '-vn',
                    '-af', f'loudnorm=I={o.pegel}:TP=-1.5:LRA=11,apad=whole_dur={o.laenge}', '-ac', '2', '-ar', '48000',
                    '-c:a', 'libmp3lame', '-b:a', '128k', mp3], check=True)
    daten = open(mp3, 'rb').read()
os.makedirs(os.path.dirname(os.path.abspath(o.ziel)), exist_ok=True)
with open(o.ziel, 'w', encoding='ascii') as f:
    f.write('FILMTON("' + base64.b64encode(daten).decode('ascii') + '")\n')
print(f'{o.ziel}: MP3 {len(daten)} B, als ton.js {os.path.getsize(o.ziel)} B')
