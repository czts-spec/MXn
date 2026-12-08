#!/usr/bin/env python3
"""Точечный библиографический поиск через Crossref API."""
import subprocess, json, urllib.parse

def cr(query, rows=8, flt=''):
    url = ('https://api.crossref.org/works?query.bibliographic=' + urllib.parse.quote(query) +
           f'&rows={rows}&select=title,DOI,container-title,published,is-referenced-by-count,type' +
           ('&filter=' + flt if flt else ''))
    r = subprocess.run(['curl', '-s', '--max-time', '40', '-H',
                        'User-Agent: research/1.0 (mailto:r@example.org)'],
                       capture_output=True, text=True, timeout=60)
    # повторная сборка args потерялась — исправлено ниже
    r = subprocess.run(['curl', '-s', '--max-time', '40', '-H',
                        'User-Agent: research/1.0 (mailto:r@example.org)', url],
                       capture_output=True, text=True, timeout=60)
    try:
        data = json.loads(r.stdout)
    except Exception:
        print('  bad json', r.stdout[:150]); return
    for it in data.get('message', {}).get('items', []):
        t = (it.get('title') or ['-'])[0][:110]
        v = (it.get('container-title') or ['-'])[0][:40]
        y = (it.get('published') or {}).get('date-parts', [[None]])[0][0]
        print(f"* {t} | {v} | {y} | DOI: {it.get('DOI')} | cited: {it.get('is-referenced-by-count')}")

QUERIES = [
    'V2AlN MAX phase vanadium aluminum nitride',
    'Ti3C2Cl2 Ti3C2Br2 surface terminations MXene molten salt',
    'iodine terminated MXene Ti3C2I2',
    'vanadium nitride chloride VNCl',
    'NbNCl niobium nitride chloride',
    'enthalpy formation vanadium nitride V2N calorimetry',
    'vanadium nitride thin film epitaxial sputtering substrate',
    'V Al N ternary coating aluminum nitride thermodynamics',
    'TiNCl titanium nitride chloride layered',
    'V2GaN MAX phase vanadium nitride MXene fluoride melt',
]
for q in QUERIES:
    print('=' * 105)
    print('Q:', q)
    cr(q)
