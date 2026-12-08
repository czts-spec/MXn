#!/usr/bin/env python3
"""KB tool for the MXn knowledge base (FOR CLAUDE).
  python3 KB/tools/kb.py build            # extract page-split text cache -> KB/.cache/ (gitignored) + KB/index.json (no text)
  python3 KB/tools/kb.py find "regex" [-d ID] [-n 5] [-w 160]   # search cache, prints id:page: context
  python3 KB/tools/kb.py page ID PAGE     # print one page (for verifying a claim)
  python3 KB/tools/kb.py check            # every PDF has a card, every card has a PDF
Full text is NOT committed (copyright): rebuilt on demand from Inbox/refDoc by `build` (~1 min, pdftotext).
"""
import os, re, sys, json, subprocess, argparse, hashlib
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
REF = os.path.join(ROOT, 'Inbox', 'refDoc')
KB = os.path.join(ROOT, 'KB')
CACHE = os.path.join(KB, '.cache')

def pdfs():
    return sorted(os.path.relpath(os.path.join(d, f), ROOT)
                  for d, _, fs in os.walk(REF) for f in fs if f.lower().endswith('.pdf'))

def cards():
    out = {}
    cd = os.path.join(KB, 'cards')
    for f in sorted(os.listdir(cd)) if os.path.isdir(cd) else []:
        if not f.endswith('.md'): continue
        txt = open(os.path.join(cd, f), encoding='utf-8').read()
        m = re.search(r'^---\n(.*?)\n---', txt, re.S)
        fm = {}
        if m:
            for line in m.group(1).splitlines():
                if ':' in line:
                    k, v = line.split(':', 1); fm[k.strip()] = v.strip().strip('"')
        fm['_file'] = f
        out[fm.get('id', f[:-3])] = fm
    return out

def id_for_path(path, cs):
    for i, c in cs.items():
        if c.get('pdf') == path: return i
    return None

def build(_a):
    os.makedirs(CACHE, exist_ok=True)
    cs = cards(); idx = {}
    for p in pdfs():
        i = id_for_path(p, cs) or hashlib.md5(p.encode()).hexdigest()[:8]
        out = os.path.join(CACHE, i + '.txt')
        if not os.path.exists(out):
            subprocess.run(['pdftotext', '-layout', os.path.join(ROOT, p), out], capture_output=True)
        pages = open(out, errors='ignore').read().split('\f')
        words = {}
        for n, pg in enumerate(pages, 1):
            for w in set(re.findall(r'[A-Za-z][A-Za-z0-9\-]{3,}', pg.lower())):
                words.setdefault(w, []).append(n)
        idx[i] = dict(pdf=p, pages=len(pages), chars=sum(map(len, pages)))
    json.dump(idx, open(os.path.join(KB, 'index.json'), 'w'), indent=1, ensure_ascii=False)
    print(f'built {len(idx)} docs -> KB/.cache, KB/index.json')

def pages_of(i):
    return open(os.path.join(CACHE, i + '.txt'), errors='ignore').read().split('\f')

def find(a):
    rx = re.compile(a.pattern, re.I); cs = cards(); n_tot = 0
    for f in sorted(os.listdir(CACHE)):
        i = f[:-4]
        if a.d and i != a.d: continue
        hits = 0
        for n, pg in enumerate(pages_of(i), 1):
            flat = re.sub(r'\s+', ' ', pg)
            for m in rx.finditer(flat):
                s = max(0, m.start() - a.w); e = min(len(flat), m.end() + a.w)
                print(f'{i}:p{n}: ...{flat[s:e]}...'); hits += 1; n_tot += 1
                if hits >= a.n: break
            if hits >= a.n: break
    print(f'-- {n_tot} hits')

def page(a):
    print(pages_of(a.id)[a.page - 1])

def check(_a):
    cs = cards(); have = {c.get('pdf') for c in cs.values()}
    miss = [p for p in pdfs() if p not in have]
    dang = [i for i, c in cs.items() if c.get('pdf') and not os.path.exists(os.path.join(ROOT, c['pdf']))]
    print('PDF without card:', miss or 'none'); print('card without PDF:', dang or 'none')
    sys.exit(1 if miss or dang else 0)

if __name__ == '__main__':
    ap = argparse.ArgumentParser(); sp = ap.add_subparsers(dest='cmd', required=True)
    sp.add_parser('build'); sp.add_parser('check')
    f = sp.add_parser('find'); f.add_argument('pattern'); f.add_argument('-d'); f.add_argument('-n', type=int, default=5); f.add_argument('-w', type=int, default=160)
    p = sp.add_parser('page'); p.add_argument('id'); p.add_argument('page', type=int)
    a = ap.parse_args(); {'build': build, 'find': find, 'page': page, 'check': check}[a.cmd](a)
