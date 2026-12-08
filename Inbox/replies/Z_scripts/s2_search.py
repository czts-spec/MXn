#!/usr/bin/env python3
"""Литературный поиск через Semantic Scholar API (без ключа)."""
import subprocess, json, urllib.parse, sys

def s2(query, limit=8):
    url = ('https://api.semanticscholar.org/graph/v1/paper/search?query=' +
           urllib.parse.quote(query) +
           f'&fields=title,year,abstract,externalIds,venue,citationCount&limit={limit}')
    r = subprocess.run(['curl', '-s', '--max-time', '40', url],
                       capture_output=True, text=True, timeout=60)
    try:
        data = json.loads(r.stdout)
    except Exception:
        print('  (bad json)', r.stdout[:200]); return
    for p in data.get('data', []):
        doi = (p.get('externalIds') or {}).get('DOI', '-')
        ab = (p.get('abstract') or '')[:600].replace('\n', ' ')
        print(f"* {p.get('title')} | {p.get('venue','')} {p.get('year')} | DOI: {doi} | cited: {p.get('citationCount')}")
        if ab:
            print(f"    {ab}")

if __name__ == '__main__':
    queries = [
        'V2AlN MAX phase stability synthesis',
        'Ti3C2Cl2 halogen terminated MXene stability air XPS',
        'vanadium nitride VN thin film epitaxial growth substrate',
        'enthalpy of formation vanadium trichloride VCl3',
        'niobium nitride chloride NbNCl layered',
        'V2NTx vanadium nitride MXene synthesis molten salt',
    ]
    for q in queries:
        print('=' * 100)
        try:
            s2(q)
        except Exception as e:
            print('ERR', e)
