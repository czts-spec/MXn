#!/usr/bin/env python3
"""PubMed eutils (V2AlN, NbNCl, Ti3C2Cl2) + Wikipedia-витрины термохимии + OQMD retry."""
import subprocess, json, re, urllib.parse, time

def curl(url, timeout=45):
    r = subprocess.run(['curl', '-sL', '--max-time', str(timeout), '-A',
                        'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36', url],
                       capture_output=True, text=True, timeout=timeout + 15)
    return r.stdout

print('========== PubMed: V2AlN ==========')
r = curl('https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi?db=pubmed&term=V2AlN&retmode=json&retmax=10')
ids = json.loads(r).get('esearchresult', {}).get('idlist', [])
print('IDs:', ids)
if ids:
    x = curl('https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pubmed&id=' +
             ','.join(ids) + '&rettype=abstract&retmode=text')
    print(x[:3500])

print('========== PubMed: NbNCl ==========')
r = curl('https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi?db=pubmed&term=NbNCl&retmode=json&retmax=8')
ids = json.loads(r).get('esearchresult', {}).get('idlist', [])
print('IDs:', ids)
if ids:
    x = curl('https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pubmed&id=' +
             ','.join(ids) + '&rettype=abstract&retmode=text')
    print(x[:2200])

print('========== PubMed: Ti3C2Cl2 ==========')
r = curl('https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi?db=pubmed&term=Ti3C2Cl2&retmode=json&retmax=8&sort=relevance')
ids = json.loads(r).get('esearchresult', {}).get('idlist', [])
print('IDs:', ids)
if ids:
    x = curl('https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pubmed&id=' +
             ','.join(ids) + '&rettype=abstract&retmode=text')
    print(x[:2500])

print('========== Wikipedia: термохимия (wikitext infobox) ==========')
pages = ['Vanadium(II)_chloride', 'Vanadium(III)_chloride', 'Vanadium(IV)_chloride',
         'Titanium(II)_chloride', 'Titanium_nitride', 'Vanadium_nitride',
         'Aluminium_chloride', 'Titanium_tetrachloride', 'Aluminium_nitride']
for p in pages:
    w = curl('https://en.wikipedia.org/wiki/' + p + '?action=raw')
    print(f'--- {p}')
    for m in re.finditer(r'\|\s*(Std[ _]enthalpy[ _]of[ _]formation|Std[ _]molar[ _]entropy|Heat[ _]capacity|Specific[ _]heat[ _]capacity|std[ _]enthalpy.*?|Standard[ _]molar[ _]entropy)\s*=\s*([^\n|]+)', w, re.I):
        print('   ', m.group(1), '=', m.group(2).strip()[:90])
    if 'Std_enthalpy' not in w and 'enthalpy' not in w.lower():
        print('    (нет термоблока)')

print('========== OQMD retry (curl) ==========')
for comp in ['VN', 'VNCl', 'TiNCl', 'NbNCl', 'VCl3', 'VCl2', 'VCl4', 'TiN']:
    h = curl('https://oqmd.org/materials/composition/' + comp, 40)
    key = re.findall(r'(ΔH[^<]{0,80}|No Calculated Phase|Ground State Phase[^\n]{0,60})', h)
    print(f'--- {comp}: {" ".join(key[:3]) if key else "нет данных/502"}')
    time.sleep(2)
