#!/usr/bin/env python3
"""Повтор OQMD с длинными ожиданиями + Materials Project через браузер."""
import subprocess, json, os, time

OUT = '/home/z/my-project/scripts/nist'
os.makedirs(OUT, exist_ok=True)

PAGES = {
 'oqmd_VN':      'https://oqmd.org/materials/composition/VN',
 'oqmd_VNCl':    'https://oqmd.org/materials/composition/VNCl',
 'oqmd_TiNCl':   'https://oqmd.org/materials/composition/TiNCl',
 'oqmd_NbNCl':   'https://oqmd.org/materials/composition/NbNCl',
 'oqmd_VCl3':    'https://oqmd.org/materials/composition/VCl3',
 'oqmd_VCl2':    'https://oqmd.org/materials/composition/VCl2',
 'oqmd_VCl4':    'https://oqmd.org/materials/composition/VCl4',
 'oqmd_TiN':     'https://oqmd.org/materials/composition/TiN',
 'oqmd_VN2':     'https://oqmd.org/materials/composition/V3N2',
}

def run(args, timeout=150):
    return subprocess.run(args, capture_output=True, text=True, timeout=timeout)

for name, url in PAGES.items():
    for attempt in range(2):
        try:
            run(['agent-browser', 'open', url])
            time.sleep(6.0)
            t = run(['agent-browser', 'get', 'title']).stdout.strip()
            r = run(['agent-browser', 'eval', 'document.body.innerText'])
            raw = r.stdout.strip()
            try:
                txt = json.loads(raw)
            except Exception:
                txt = raw
            if len(txt) > 300 and '502' not in t:
                break
        except Exception as e:
            txt = str(e)
            t = 'ERR'
    with open(f'{OUT}/{name}.txt', 'w') as f:
        f.write(txt)
    print(f'{name:14s} | title: {t[:40]} | {len(txt)} chars')
print('DONE')
