#!/usr/bin/env python3
"""Сбор термохимии с NIST Chemistry WebBook (JANAF, Chase 1998) через agent-browser."""
import subprocess, json, os, time, sys

OUT = '/home/z/my-project/scripts/nist'
os.makedirs(OUT, exist_ok=True)

SPECIES = {
 'TiCl4_gas':   'https://webbook.nist.gov/cgi/cbook.cgi?ID=C7550450&Units=SI&Mask=1',
 'TiN_cond':    'https://webbook.nist.gov/cgi/cbook.cgi?ID=C25583204&Units=SI&Mask=2',
 'VN_cond':     'https://webbook.nist.gov/cgi/cbook.cgi?ID=C24646853&Units=SI&Mask=2',
 'VCl2_cond':   'https://webbook.nist.gov/cgi/cbook.cgi?ID=C10511756&Units=SI&Mask=2',
 'VCl3_cond':   'https://webbook.nist.gov/cgi/cbook.cgi?ID=C7718981&Units=SI&Mask=2',
 'VCl4_cond':   'https://webbook.nist.gov/cgi/cbook.cgi?ID=C7632511&Units=SI&Mask=2',
 'VCl4_gas':    'https://webbook.nist.gov/cgi/cbook.cgi?ID=C7632511&Units=SI&Mask=1',
 'TiCl2_cond':  'https://webbook.nist.gov/cgi/cbook.cgi?ID=C14275191&Units=SI&Mask=2',
 'AlCl3_cond':  'https://webbook.nist.gov/cgi/cbook.cgi?ID=C7446700&Units=SI&Mask=2',
 'AlCl3_gas':   'https://webbook.nist.gov/cgi/cbook.cgi?ID=C7446700&Units=SI&Mask=1',
 'N_atom_gas':  'https://webbook.nist.gov/cgi/cbook.cgi?ID=C17778835&Units=SI&Mask=1',
 'N2_gas':      'https://webbook.nist.gov/cgi/cbook.cgi?ID=C7727379&Units=SI&Mask=1',
 'AlN_cond':    'https://webbook.nist.gov/cgi/cbook.cgi?ID=C24304005&Units=SI&Mask=2',
}

def run(args, timeout=90):
    return subprocess.run(args, capture_output=True, text=True, timeout=timeout)

for name, url in SPECIES.items():
    try:
        run(['agent-browser', 'open', url])
        time.sleep(2.0)
        t = run(['agent-browser', 'get', 'title']).stdout.strip()
        r = run(['agent-browser', 'eval', 'document.body.innerText'])
        raw = r.stdout.strip()
        try:
            txt = json.loads(raw)
        except Exception:
            txt = raw
        with open(f'{OUT}/{name}.txt', 'w') as f:
            f.write(txt)
        print(f'{name:14s} | title: {t[:60]} | {len(txt)} chars')
    except Exception as e:
        print(f'{name:14s} | ERROR: {e}')
print('DONE')
