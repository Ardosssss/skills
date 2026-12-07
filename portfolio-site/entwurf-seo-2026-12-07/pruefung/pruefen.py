# Prüfungen für den Entwurf: Links, Titel, Canonicals, strukturierte Daten, Sitemap, robots.txt, Crawler-Zugriff.
# Aufruf aus dem Ordner entwurf-seo-2026-12-07:  python3 -I pruefung/pruefen.py
import json, re, sys, urllib.request, urllib.error, urllib.robotparser, xml.etree.ElementTree as ET
from html.parser import HTMLParser
from urllib.parse import urljoin, urldefrag

UA = 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36'
out = []
def say(*a):
    line = ' '.join(str(x) for x in a); out.append(line); print(line)

class P(HTMLParser):
    def __init__(s):
        super().__init__(); s.links = []; s.ids = set(); s.meta = {}; s.title = ''; s._t = False; s.h1 = 0; s.canon = []; s.robots = None
    def handle_starttag(s, tag, at):
        a = dict(at)
        if 'id' in a: s.ids.add(a['id'])
        if tag == 'title': s._t = True
        if tag == 'h1': s.h1 += 1
        if tag == 'a' and a.get('href'): s.links.append(('a', a['href']))
        if tag in ('img', 'source', 'video') and a.get('src'): s.links.append((tag, a['src']))
        if a.get('srcset'):
            for part in a['srcset'].split(','): s.links.append((tag + '[srcset]', part.strip().split(' ')[0]))
        if tag == 'link' and a.get('href'):
            s.links.append(('link ' + a.get('rel', ''), a['href']))
            if a.get('rel') == 'canonical': s.canon.append(a['href'])
        if tag == 'meta':
            k = a.get('name') or a.get('property')
            if k: s.meta[k] = a.get('content', '')
            if a.get('name') == 'robots': s.robots = a.get('content')
    def handle_endtag(s, tag):
        if tag == 'title': s._t = False
    def handle_data(s, d):
        if s._t: s.title += d

def parse(path):
    p = P(); txt = open(path, encoding='utf-8').read(); p.feed(txt); return p, txt

def status(url):
    for method in ('HEAD', 'GET'):
        try:
            req = urllib.request.Request(url, method=method, headers={'User-Agent': UA, 'Range': 'bytes=0-0'} if method == 'GET' else {'User-Agent': UA})
            with urllib.request.urlopen(req, timeout=25) as r: return r.status, r.geturl()
        except urllib.error.HTTPError as e:
            if method == 'HEAD' and e.code in (403, 405, 501): continue
            return e.code, url
        except Exception as e:
            if method == 'HEAD': continue
            return 'Fehler ' + type(e).__name__, url
    return '?', url

home, home_txt = parse('neu/index.html')
live_home, _ = parse('basis-live/index.html')
page, page_txt = parse('neu/projekte/qv-assistent/index.html')
PAGE_URL = 'https://ardit.ch/projekte/qv-assistent/'
fails = 0

say('## 1. Titel, Beschreibung, Canonical, Social-Vorschau')
for name, p, url in (('Startseite (Entwurf)', home, 'https://ardit.ch/'), ('Projektseite', page, PAGE_URL)):
    d = p.meta.get('description', '')
    ok = p.canon == [url] and p.meta.get('og:url') == url and p.robots is None and p.h1 == 1
    fails += not ok
    say(f'- {name}: Titel {len(p.title)} Zeichen «{p.title}»; Beschreibung {len(d)} Zeichen; Canonical {p.canon}; og:url {p.meta.get("og:url")}; og:image {p.meta.get("og:image")}; H1 {p.h1}; robots-Meta {p.robots or "keins (indexierbar)"} -> {"ok" if ok else "PRÜFEN"}')
say(f'- Titel verschieden: {home.title != page.title}; Beschreibungen verschieden: {home.meta.get("description") != page.meta.get("description")}')
say(f'- Startseite: Titel, Beschreibung und Canonical gegenüber live unverändert: {home.title == live_home.title and home.meta == live_home.meta and home.canon == live_home.canon}')

say('\n## 2. Strukturierte Daten (JSON-LD)')
def graph(txt): return json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>', txt, re.S).group(1))['@graph']
for name, txt in (('Startseite (Entwurf)', home_txt), ('Projektseite', page_txt)):
    g = graph(txt)
    persons = [n for n in g if n['@type'] == 'Person']
    say(f'- {name}: JSON gültig; Knoten {[n["@type"] for n in g]}; Person-@id {[n["@id"] for n in persons]}; sameAs an Person: {[n.get("sameAs") for n in persons]}')
    fails += any(n.get('sameAs') for n in persons) or any(n['@id'] != 'https://ardit.ch/#person' for n in persons)
def find(obj, key):
    if isinstance(obj, dict):
        for k, v in obj.items():
            if k == key: yield v
            yield from find(v, key)
    elif isinstance(obj, list):
        for v in obj: yield from find(v, key)
ids_home = set(find(graph(home_txt), '@id')); ids_page = set(find(graph(page_txt), '@id'))
say(f'- Gemeinsame @id beider Seiten: {sorted(ids_home & ids_page)}')
app = [n for n in graph(page_txt) if n['@type'] == 'WebApplication'][0]
say(f'- WebApplication: url {app["url"]}, creator {app["creator"]}, ohne Preis, Bewertung, Nutzerzahlen oder Partner: {not any(k in app for k in ("offers", "aggregateRating", "review", "interactionStatistic", "sponsor", "funder"))}')

say('\n## 3. Links und Dateien (HTTP-Status vom Live-Server)')
def check_links(name, p, base):
    seen = {}
    for kind, href in p.links:
        if href.startswith(('mailto:', 'tel:', 'javascript:')): continue
        full = urljoin(base, href); u, frag = urldefrag(full)
        if 'sharing/share-offsite' in u or 'wa.me' in u or 'facebook.com/sharer' in u: continue
        seen.setdefault((u, frag), kind)
    bad = 0
    for (u, frag), kind in sorted(seen.items()):
        st, final = status(u)
        anchor = ''
        if frag:
            ids = home.ids if u == 'https://ardit.ch/' else (page.ids if u == PAGE_URL else set())
            anchor = f' #{frag} {"vorhanden" if frag in ids else "FEHLT"}'
            bad += frag not in ids
        expected404 = u == PAGE_URL
        if st != 200 and st != 206 and not expected404: bad += 1
        if st != 200 or anchor or expected404 or final != u:
            say(f'  - {kind}: {u} -> {st}{" (erwartet bis zum Upload)" if expected404 else ""}{" -> " + final if final != u else ""}{anchor}')
    say(f'- {name}: {len(seen)} Ziele geprüft, Probleme: {bad}')
    return bad
fails += check_links('Projektseite', page, PAGE_URL)
fails += check_links('Startseite (Entwurf)', home, 'https://ardit.ch/')

say('\n## 4. Sitemap')
root = ET.parse('neu/sitemap.xml').getroot(); ns = {'s': 'http://www.sitemaps.org/schemas/sitemap/0.9'}
locs = [(u.find('s:loc', ns).text, u.find('s:lastmod', ns).text) for u in root.findall('s:url', ns)]
say(f'- XML gültig, Namensraum {root.tag.split("}")[0][1:]}; Einträge: {locs}')
canon = {home.canon[0], page.canon[0]}
say(f'- Sitemap-Adressen = Canonicals: {set(l for l, _ in locs) == canon}; Datumsformat JJJJ-MM-TT: {all(re.fullmatch(r"\d{4}-\d{2}-\d{2}", m) for _, m in locs)}')
fails += set(l for l, _ in locs) != canon

say('\n## 5. robots.txt (unverändert) und Zugriff von Suchmaschinen und KI-Crawlern')
rp = urllib.robotparser.RobotFileParser(); rp.parse(open('basis-live/robots.txt').read().splitlines())
bots = {'Googlebot': 'Mozilla/5.0 (compatible; Googlebot/2.1; +http://www.google.com/bot.html)',
        'Bingbot': 'Mozilla/5.0 (compatible; bingbot/2.0; +http://www.bing.com/bingbot.htm)',
        'GPTBot': 'Mozilla/5.0 AppleWebKit/537.36 (KHTML, like Gecko; compatible; GPTBot/1.2; +https://openai.com/gptbot)',
        'OAI-SearchBot': 'Mozilla/5.0 AppleWebKit/537.36 (KHTML, like Gecko); compatible; OAI-SearchBot/1.0; +https://openai.com/searchbot',
        'ClaudeBot': 'Mozilla/5.0 AppleWebKit/537.36 (KHTML, like Gecko; compatible; ClaudeBot/1.0; +claudebot@anthropic.com)',
        'PerplexityBot': 'Mozilla/5.0 AppleWebKit/537.36 (KHTML, like Gecko; compatible; PerplexityBot/1.0; +https://perplexity.ai/perplexitybot)'}
for b, ua in bots.items():
    allowed = rp.can_fetch(b, PAGE_URL) and rp.can_fetch(b, 'https://ardit.ch/')
    try:
        with urllib.request.urlopen(urllib.request.Request('https://ardit.ch/', headers={'User-Agent': ua}), timeout=25) as r: st = r.status
    except urllib.error.HTTPError as e: st = e.code
    say(f'- {b}: robots.txt erlaubt {allowed}; Server antwortet auf ardit.ch mit {st}')
    fails += (not allowed) or st != 200

say(f'\nErgebnis: {"keine Auffälligkeiten" if fails == 0 else str(fails) + " Punkte prüfen"}')
open('pruefung/ergebnis-pruefen.md', 'w', encoding='utf-8').write('# Prüfresultate (automatisch, Stand 7.12.2026)\n\n' + '\n'.join(out) + '\n')
sys.exit(0 if fails == 0 else 1)
