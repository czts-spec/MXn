#!/usr/bin/env python3
"""PMC Yun 2017 (ZrNCl/HfNCl), npj Ti3C2Cl2 фононы, Crossref: V-Al-N, V2AlN фазовая диаграмма, Dahlqvist, иод-терминации."""
import subprocess, json, re, urllib.parse

def curl(url, timeout=50):
    r = subprocess.run(['curl', '-sL', '--max-time', str(timeout), '-A',
                        'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36', url],
                       capture_output=True, text=True, timeout=timeout + 15)
    return r.stdout

def strip_html(t):
    t = re.sub(r'<script[\s\S]*?</script>', ' ', t)
    t = re.sub(r'<style[\s\S]*?</style>', ' ', t)
    t = re.sub(r'<[^>]+>', ' ', t)
    t = re.sub(r'&nbsp;|&#160;', ' ', t)
    t = re.sub(r'\s+', ' ', t)
    return t

print('========== PMC5725492: Yun 2017 ZrNCl/HfNCl ==========')
t = strip_html(curl('https://pmc.ncbi.nlm.nih.gov/articles/PMC5725492/'))
open('/home/z/my-project/scripts/papers/yun2017_zrncl.txt', 'w').write(t)
print('LEN:', len(t))
for kw in ['lattice constant', 'a =', 'bulk', 'monolayer', 'stable', 'synthesized']:
    m = re.search(re.escape(kw), t)
    if m:
        s = max(0, m.start() - 150); e = min(len(t), m.end() + 250)
        print(f'[{kw}] ...{t[s:e]}...')
        print()

print('========== npj Ti3C2Cl2 фононы (2025) ==========')
t2 = strip_html(curl('https://www.nature.com/articles/s41699-025-00625-6'))
open('/home/z/my-project/scripts/papers/npj_ti3c2cl2.txt', 'w').write(t2)
print('LEN:', len(t2))
for kw in ['phonon', 'stable', 'imaginary', 'Cl termination', 'synthesiz']:
    m = re.search(re.escape(kw), t2, re.I)
    if m:
        s = max(0, m.start() - 120); e = min(len(t2), m.end() + 260)
        print(f'[{kw}] ...{t2[s:e]}...')
        print()

print('========== Crossref: ещё поиски ==========')
def cr(q, rows=7):
    url = ('https://api.crossref.org/works?query.bibliographic=' + urllib.parse.quote(q) +
           f'&rows={rows}&select=title,DOI,container-title,published,is-referenced-by-count')
    try:
        d = json.loads(curl(url))
    except Exception:
        print('  (fail)'); return
    for it in d.get('message', {}).get('items', []):
        t_ = (it.get('title') or ['-'])[0][:125]
        v = (it.get('container-title') or ['-'])[0][:38]
        y = (it.get('published') or {}).get('date-parts', [[None]])[0][0]
        print(f"* {t_} | {v} | {y} | {it.get('DOI')} | cited {it.get('is-referenced-by-count')}")

for q in ['vanadium aluminum nitride V-Al-N hard coatings deposition',
          'ternary V-Al-N phase diagram vanadium aluminium nitride system',
          'Dahlqvist Rosen theoretical stability MAX phases',
          'Lewis acid molten salt etching MXene chloride termination',
          'MXene halogen termination desorption temperature vacuum',
          'V2AlC MAX phase synthesis vanadium aluminum carbide']:
    print(f'--- Q: {q}')
    cr(q)
