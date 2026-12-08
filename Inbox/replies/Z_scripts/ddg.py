#!/usr/bin/env python3
"""Поиск в интернете через браузер (DuckDuckGo html) без WebSearch-инструмента."""
import subprocess, json, sys, time, urllib.parse, html as htmlmod

def run(args, timeout=120):
    return subprocess.run(args, capture_output=True, text=True, timeout=timeout)

def ddg(query, top=8):
    url = 'https://html.duckduckgo.com/html/?q=' + urllib.parse.quote(query)
    run(['agent-browser', 'open', url])
    time.sleep(3.5)
    r = run(['agent-browser', 'eval', 'document.body.innerText'])
    raw = r.stdout.strip()
    try:
        txt = json.loads(raw)
    except Exception:
        txt = raw
    # Параллельно вытащим href ссылок
    r2 = run(['agent-browser', 'eval',
              "Array.from(document.querySelectorAll('a.result__a')).map(a=>a.href+' ||| '+a.innerText).join('\\n')"])
    raw2 = r2.stdout.strip()
    try:
        links = json.loads(raw2)
    except Exception:
        links = ''
    print('QUERY:', query)
    print('--- TEXT (first 2200) ---')
    print(txt[:2200])
    print('--- LINKS ---')
    print(links[:3000])

if __name__ == '__main__':
    ddg(sys.argv[1])
