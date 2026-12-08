#!/usr/bin/env python3
"""PMC/PubMed/Crossref: полный текст V2NTx 2025, аннотация Kamysbayev, DOI-метаданные, поиск V2AlN/NbNCl/Ti3C2I2."""
import subprocess, json, re, urllib.parse, html as H

def curl(url, timeout=60):
    r = subprocess.run(['curl', '-sL', '--max-time', str(timeout), '-A',
                        'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36', url],
                       capture_output=True, text=True, timeout=timeout + 20)
    return r.stdout

def strip_html(t):
    t = re.sub(r'<script[\s\S]*?</script>', ' ', t)
    t = re.sub(r'<style[\s\S]*?</style>', ' ', t)
    t = re.sub(r'<[^>]+>', ' ', t)
    t = H.unescape(t)
    t = re.sub(r'\s+', ' ', t)
    return t

print('========== 1) PMC V2NTx 2025 (полный текст) ==========')
pmc = curl('https://pmc.ncbi.nlm.nih.gov/articles/PMC12490019/')
txt = strip_html(pmc)
open('/home/z/my-project/scripts/papers/v2ntx2025_pmc.txt', 'w').write(txt)
print('LEN:', len(txt))
print(txt[:1200])

print()
print('========== 2) PubMed Kamysbayev 2020 ==========')
kam = curl('https://pubmed.ncbi.nlm.nih.gov/32616671/')
kt = strip_html(kam)
m = re.search(r'Abstract(.{100,2400}?)(PMID|Publication types|MeSH)', kt, re.S)
print(m.group(1)[:2000] if m else kt[:1000])

print()
print('========== 3) Crossref DOI-метаданные ==========')
for doi in ['10.1021/acsnano.5c14516', '10.1126/science.add9204', '10.1126/science.aba8311']:
    d = json.loads(curl(f'https://api.crossref.org/works/{doi}') or '{}')
    it = d.get('message', {})
    print(f"--- {doi}")
    print('TITLE:', (it.get('title') or ['-'])[0])
    print('JOURNAL:', (it.get('container-title') or ['-'])[0], '| YEAR:', (it.get('published') or {}).get('date-parts'))
    ab = it.get('abstract', '')
    if ab:
        print('ABSTRACT:', strip_html(ab)[:1500])

print()
print('========== 4) Crossref поиск: V2AlN, NbNCl, Ti3C2I2 ==========')
def cr(q, rows=6):
    url = ('https://api.crossref.org/works?query.bibliographic=' + urllib.parse.quote(q) +
           f'&rows={rows}&select=title,DOI,container-title,published,is-referenced-by-count')
    try:
        d = json.loads(curl(url))
    except Exception:
        print('  (fail)'); return
    for it in d.get('message', {}).get('items', []):
        t = (it.get('title') or ['-'])[0][:120]
        v = (it.get('container-title') or ['-'])[0][:35]
        y = (it.get('published') or {}).get('date-parts', [[None]])[0][0]
        print(f"* {t} | {v} | {y} | {it.get('DOI')} | cited {it.get('is-referenced-by-count')}")

for q in ['V2AlN', 'V2AlN existence phase stability', 'NbNCl', 'Ti3C2I2',
          'MXene iodine termination thermal stability', 'Ti3C2Cl2', 'VCl2 enthalpy formation']:
    print(f'--- Q: {q}')
    cr(q)
