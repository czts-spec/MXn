#!/usr/bin/env python3
"""Build the GitHub wiki from the repo: python3 KB/tools/wiki_build.py [outdir=wiki]
Sources: ENV/README.md, ENV/STATE.json, KB/*, OUTPUT/*.md, SEND/*, Inbox/README.md. No PDF text is copied (links point to files in the repo)."""
import os, re, sys, json, glob, shutil
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
OUT = os.path.join(ROOT, sys.argv[1] if len(sys.argv) > 1 else 'wiki')
BLOB = 'https://github.com/czts-spec/MXn/blob/main/'
# Авторские неопубликованные материалы (Inbox/LD) в вики не выносим: вики индексируется заметнее репо.
EXCL = lambda rp: os.path.basename(rp).startswith('ld-') or rp.endswith('geometry-over-chemistry.md')
shutil.rmtree(OUT, ignore_errors=True); os.makedirs(OUT)
pages = {}  # wiki page name -> text

def rd(p): return open(os.path.join(ROOT, p), encoding='utf-8').read()
def nm(path):
    """repo-relative md path -> wiki page name (None if not a wiki page)"""
    path = path.replace('\\', '/')
    if path.startswith('KB/cards/'): return 'Card-' + os.path.basename(path)[:-3]
    if path.startswith('KB/topics/'): return 'Topic-' + os.path.basename(path)[:-3]
    return {'KB/README.md': 'Knowledge-Base', 'KB/INDEX.md': 'Literature-Index', 'KB/GAPS.md': 'Gaps',
            'KB/VERIFIED.md': 'Verified-Facts', 'SEND/README.md': 'External-Agents', 'SEND/REQUESTS.md': 'Requests',
            'OUTPUT/PLAN.md': 'Plan', 'OUTPUT/verification_ledger.md': 'Verification-Ledger',
            'OUTPUT/README.md': 'Results', 'ENV/README.md': 'Project-Setup', 'Inbox/README.md': 'Inbox-Guide'}.get(path)

def rewrite(text, src):
    base = os.path.dirname(src)
    def fix(m):
        label, url = m.group(1), m.group(2)
        if re.match(r'^(https?:|#|mailto:)', url): return m.group(0)
        anchor = ''
        if '#' in url: url, anchor = url.split('#', 1); anchor = '#' + anchor
        from urllib.parse import unquote
        rp = os.path.normpath(os.path.join(base, unquote(url))).replace('\\', '/')
        n = nm(rp) if rp.endswith('.md') else None
        if EXCL(rp): return label
        if n and n in pages_set: return f'[{label}]({n}{anchor})'
        return f'[{label}]({BLOB}{rp.replace(" ", "%20")}{anchor})'
    return re.sub(r'\[([^\]]*)\]\(([^)\s]+)\)', fix, text)

# ---------- collect sources
src = {}
for p in ['KB/README.md', 'KB/INDEX.md', 'KB/GAPS.md', 'KB/VERIFIED.md', 'SEND/README.md', 'SEND/REQUESTS.md',
          'OUTPUT/PLAN.md', 'OUTPUT/verification_ledger.md', 'OUTPUT/README.md', 'ENV/README.md', 'Inbox/README.md']:
    if os.path.exists(os.path.join(ROOT, p)): src[p] = rd(p)
for p in sorted(glob.glob(os.path.join(ROOT, 'KB/cards/*.md')) + glob.glob(os.path.join(ROOT, 'KB/topics/*.md'))):
    rp = os.path.relpath(p, ROOT).replace('\\', '/')
    if not EXCL(rp): src[rp] = rd(rp)
pages_set = {nm(p) for p in src if nm(p)}
pages_set |= {'Home', 'Computations', 'Agents-Prompts', '_Sidebar'}
for p, t in src.items():
    n = nm(p)
    if not n: continue
    t = re.sub(r'^\[← [^\n]*\n', '', t, flags=re.M)
    if p.startswith('KB/cards/'): t = re.sub(r'^---\n.*?\n---\n', '', t, flags=re.S)
    if p == 'KB/INDEX.md': t = '\n'.join(l for l in t.splitlines() if '(cards/ld-' not in l)
    if p == 'ENV/README.md': t = re.sub(r'(ghp_|github_pat_)[A-Za-z0-9_]+', r'\1***', t)
    pages[n] = rewrite(t, p)

# ---------- Home
state = json.load(open(os.path.join(ROOT, 'ENV/STATE.json'), encoding='utf-8'))
goal = re.search(r'## Project in one paragraph\n(.*?)\n\n', src['ENV/README.md'], re.S).group(1)
ncards = len([p for p in src if p.startswith('KB/cards/')])
home = f"""# MXn — рост V–N-MXene снизу вверх

{goal}

> Вики генерируется автоматически из репозитория (`KB/tools/wiki_build.py`, workflow `wiki.yml`). Править страницы здесь бессмысленно — они перезапишутся; правки вносятся в файлы репо.

## С чего начать
| Нужно | Страница |
|---|---|
| Что сделано и что дальше | [Plan](Plan) · [Results](Results) |
| Что проверено первоисточниками, а что нет | [Verified-Facts](Verified-Facts) · [Verification-Ledger](Verification-Ledger) |
| Чего не хватает проекту | [Gaps](Gaps) |
| Литература ({ncards} карточек) | [Literature-Index](Literature-Index) · [Knowledge-Base](Knowledge-Base) |
| Расчёты (DFT, KMC, DDE) | [Computations](Computations) |
| Внешние агенты и запросы | [External-Agents](External-Agents) · [Requests](Requests) · [Agents-Prompts](Agents-Prompts) |
| Как устроен репозиторий / запуск | [Project-Setup](Project-Setup) · [Inbox-Guide](Inbox-Guide) |

## Темы литературы
""" + '\n'.join(f"- [{n[6:]}]({n})" for n in sorted(pages) if n.startswith('Topic-')) + "\n"
pages['Home'] = home

# ---------- Computations (from OUTPUT/* results)
comp = ['# Расчёты (OUTPUT)\n', 'Сводка по подпапкам `OUTPUT/`; сырые файлы QE (`raw/`) лежат в репозитории.\n']
for d in sorted(glob.glob(os.path.join(ROOT, 'OUTPUT/*/'))):
    name = os.path.basename(d.rstrip('/'))
    mds = [f for f in glob.glob(d + '*.md')]
    comp.append(f'\n## {name}\n')
    comp.append(f'Папка: [{BLOB}OUTPUT/{name}]({BLOB}OUTPUT/{name})\n')
    for f in sorted(mds):
        t = open(f, encoding='utf-8').read()
        comp.append(f'### {os.path.basename(f)}\n\n' + t[:6000] + ('\n\n*(сокращено; полный файл в репо)*' if len(t) > 6000 else '') + '\n')
pages['Computations'] = rewrite('\n'.join(comp), 'OUTPUT/x.md')

# ---------- Agents prompts (links only)
ap = ['# Промпты внешним агентам\n', 'Готовые тексты — в репозитории (`SEND/prompts`, `SEND/tasks`).\n']
for f in sorted(glob.glob(os.path.join(ROOT, 'SEND/**/*.md'), recursive=True)):
    rp = os.path.relpath(f, ROOT).replace('\\', '/')
    ap.append(f'- [{rp}]({BLOB}{rp})')
pages['Agents-Prompts'] = '\n'.join(ap) + '\n'

# ---------- Sidebar
side = ['**[Home](Home)**', '', '**Проект**', '- [Plan](Plan)', '- [Results](Results)', '- [Computations](Computations)', '- [Verified-Facts](Verified-Facts)', '- [Verification-Ledger](Verification-Ledger)', '- [Gaps](Gaps)', '',
        '**Литература**', '- [Literature-Index](Literature-Index)', '- [Knowledge-Base](Knowledge-Base)'] + [f"- [{n[6:]}]({n})" for n in sorted(pages) if n.startswith('Topic-')] + \
       ['', '**Агенты**', '- [External-Agents](External-Agents)', '- [Requests](Requests)', '- [Agents-Prompts](Agents-Prompts)', '', '**Служебное**', '- [Project-Setup](Project-Setup)', '- [Inbox-Guide](Inbox-Guide)']
pages['_Sidebar'] = '\n'.join(side) + '\n'
pages['_Footer'] = f"Сгенерировано из репозитория czts-spec/MXn. Состояние: ENV/STATE.json (updated {state.get('MACHINE_TRUTH', {}).get('updated', '?')}).\n"

# ---------- write + link check
for n, t in pages.items(): open(os.path.join(OUT, n + '.md'), 'w', encoding='utf-8').write(t)
bad = []
for n, t in pages.items():
    for m in re.finditer(r'\]\(([A-Za-z0-9_\-]+)(#[^)]*)?\)', t):
        if m.group(1) not in pages: bad.append((n, m.group(1)))
print(f'wiki pages: {len(pages)} -> {os.path.relpath(OUT, ROOT)}; broken internal links: {len(bad)}')
for b in bad[:15]: print('  BROKEN', b)
