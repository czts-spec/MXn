#!/usr/bin/env python3
"""Wikipedia-термоблоки (DeltaHf), Crossref: V2AlN 15.9K, M2AlN стабильность, нитрид-хлориды, V-Al-N покрытия, VN-плёнки."""
import subprocess, json, re, urllib.parse

def curl(url, timeout=45):
    r = subprocess.run(['curl', '-sL', '--max-time', str(timeout), '-A',
                        'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36', url],
                       capture_output=True, text=True, timeout=timeout + 15)
    return r.stdout

print('========== Wikipedia: термохимия (повтор, поля DeltaHf/Entropy/HeatCapacity) ==========')
pages = ['Vanadium(II)_chloride', 'Vanadium(III)_chloride', 'Vanadium(IV)_chloride',
         'Titanium(II)_chloride', 'Titanium_nitride', 'Vanadium_nitride',
         'Aluminium_chloride', 'Titanium_tetrachloride', 'Aluminium_nitride', 'Vanadium(III)_chloride']
for p in pages:
    w = curl('https://en.wikipedia.org/wiki/' + p + '?action=raw')
    print(f'--- {p}')
    if not w:
        print('    (пусто)')
        continue
    for m in re.finditer(r'\|\s*(DeltaHf\w*|Entropy\w*|HeatCapacity\w*)\s*=\s*([^\n|]+)', w):
        v = m.group(2).strip()
        if v:
            print(f'    {m.group(1)} = {v[:100]}')

print()
print('========== Crossref: V2AlN 15.9K (abstract) ==========')
d = json.loads(curl('https://api.crossref.org/works/10.1007/s10948-016-3837-z') or '{}')
it = d.get('message', {})
print('TITLE:', (it.get('title') or ['-'])[0])
print('AUTHORS:', ', '.join(a.get('family', '') for a in (it.get('author') or [])[:4]))
ab = it.get('abstract', '')
ab = re.sub(r'<[^>]+>', ' ', ab)
print('ABSTRACT:', ab[:900] if ab else '(нет в Crossref)')

print()
print('========== Crossref: библиографический поиск ==========')
def cr(q, rows=7):
    url = ('https://api.crossref.org/works?query.bibliographic=' + urllib.parse.quote(q) +
           f'&rows={rows}&select=title,DOI,container-title,published,is-referenced-by-count')
    try:
        d = json.loads(curl(url))
    except Exception:
        print('  (fail)'); return
    for it in d.get('message', {}).get('items', []):
        t = (it.get('title') or ['-'])[0][:125]
        v = (it.get('container-title') or ['-'])[0][:38]
        y = (it.get('published') or {}).get('date-parts', [[None]])[0][0]
        print(f"* {t} | {v} | {y} | {it.get('DOI')} | cited {it.get('is-referenced-by-count')}")

for q in ['M2AlN phase stability ab initio MAX phases nitride',
          'ZrNCl HfNCl TiNCl synthesis ammonolysis lattice',
          'vanadium nitride diffusion barrier copper interconnect film',
          'VN vanadium nitride coating aluminum alloy substrate',
          'V Al N solid solution metastable coating spinodal',
          'epitaxial VN MgO sputtering growth',
          'MXene iodine terminated I termination surface',
          'Nb2C superconductivity MXene surface groups']:
    print(f'--- Q: {q}')
    cr(q)
