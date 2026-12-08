#!/usr/bin/env python3
"""Поиск через Bing в headless-браузере."""
import subprocess, json, sys, time, urllib.parse

def run(args, timeout=120):
    return subprocess.run(args, capture_output=True, text=True, timeout=timeout)

def bing(query):
    url = 'https://www.bing.com/search?q=' + urllib.parse.quote(query) + '&count=15'
    run(['agent-browser', 'open', url])
    time.sleep(4.0)
    r2 = run(['agent-browser', 'eval',
              "Array.from(document.querySelectorAll('li.b_algo h2 a')).map(a=>a.href+' ||| '+a.innerText).join('\\n')"])
    raw2 = r2.stdout.strip()
    try:
        links = json.loads(raw2)
    except Exception:
        links = '(parse fail) ' + raw2[:300]
    print('QUERY:', query)
    print(links[:4000])

if __name__ == '__main__':
    bing(sys.argv[1])
