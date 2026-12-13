#!/usr/bin/env python3
"""Gemini (Google AI Studio) runner for MXn. stdlib only. Runs in GitHub Actions (sandbox cannot reach Google).
usage:
  gemini_run.py --list-models
  gemini_run.py --task SEND/tasks/gemini/G1_x.md [--task DIR_OR_FILE ...] [--model M] [--search] [--attach a.pdf,b.pdf] [--out-dir Inbox/replies/gemini] [--dry-run]
Key: env GEMINI_API_KEY (never printed, never written). Limits: ENV/gemini/limits.json. Usage log: ENV/gemini/usage.jsonl.
"""
import argparse, base64, glob, json, os, re, sys, time, urllib.request, urllib.error, datetime as dt
from zoneinfo import ZoneInfo

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
API = "https://generativelanguage.googleapis.com/v1beta"
USAGE = os.path.join(HERE, "usage.jsonl")
PRIVATE = ["Inbox/LD"]          # unpublished author work: free tier lets Google train on / humans read prompts
MAX_INLINE = 18 * 1024 * 1024    # inline_data request cap is ~20 MB

def pacific_day(ts=None):
    return (ts or dt.datetime.now(dt.timezone.utc)).astimezone(ZoneInfo("America/Los_Angeles")).date().isoformat()

def load_limits(model):
    p = os.path.join(HERE, "limits.json")
    L = json.load(open(p)) if os.path.exists(p) else {}
    d = dict(L.get("default", {}))
    d.update(L.get("models", {}).get(model, {}))
    return d

def calls_today(model):
    n, day = 0, pacific_day()
    if os.path.exists(USAGE):
        for line in open(USAGE):
            try: r = json.loads(line)
            except Exception: continue
            if r.get("pt_day") == day and r.get("model") == model and r.get("status") == 200: n += 1
    return n

def is_private(path):
    rp = os.path.relpath(os.path.abspath(path), ROOT).replace(os.sep, "/")
    return any(rp == q or rp.startswith(q + "/") for q in PRIVATE)

def extract_prompt(path):
    txt = open(path, encoding="utf-8").read()
    blocks = re.findall(r"```[a-z]*\n(.*?)```", txt, flags=re.S)
    return max(blocks, key=len).strip() if blocks else txt.strip()   # largest fenced block = the ready prompt

def http(method, url, key, body=None, timeout=600):
    req = urllib.request.Request(url, method=method, data=None if body is None else json.dumps(body).encode(),
                                 headers={"x-goog-api-key": key, "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.status, json.loads(r.read())
    except urllib.error.HTTPError as e:
        try: return e.code, json.loads(e.read())
        except Exception: return e.code, {"error": {"message": str(e)}}

def retry_delay(err):
    for d in err.get("error", {}).get("details", []):
        m = re.match(r"(\d+(?:\.\d+)?)s", str(d.get("retryDelay", "")))
        if m: return float(m.group(1))
    return None

def generate(key, model, prompt, attach, search, lim, retries=5):
    parts = [{"text": prompt}]
    for a in attach:
        data = open(a, "rb").read()
        mime = "application/pdf" if a.lower().endswith(".pdf") else "text/plain"
        parts.append({"inline_data": {"mime_type": mime, "data": base64.b64encode(data).decode()}})
    body = {"contents": [{"role": "user", "parts": parts}]}
    if search: body["tools"] = [{"google_search": {}}]
    if lim.get("max_output_tokens"): body["generationConfig"] = {"maxOutputTokens": lim["max_output_tokens"]}
    url = f"{API}/models/{model}:generateContent"
    for i in range(retries):
        code, js = http("POST", url, key, body)
        if code == 200: return code, js
        msg = js.get("error", {}).get("message", "")
        if code == 429 and re.search(r"per ?day|daily|RPD", msg, re.I):
            return code, js                       # daily quota: retry is useless until midnight Pacific
        if code in (429, 503) and i < retries - 1:
            time.sleep(retry_delay(js) or (2 ** i * 4))
            continue
        return code, js
    return code, js

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--list-models", action="store_true")
    ap.add_argument("--task", action="append", default=[])
    ap.add_argument("--model", default=None)
    ap.add_argument("--search", action="store_true")
    ap.add_argument("--attach", default="")
    ap.add_argument("--out-dir", default=os.path.join(ROOT, "Inbox", "replies", "gemini"))
    ap.add_argument("--allow-private", action="store_true")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--chain", action="store_true", help="spill over to next model in limits.json chain when a model daily budget is spent")
    a = ap.parse_args()
    key = os.environ.get("GEMINI_API_KEY", "").strip()

    if a.list_models:
        if not key: print("GEMINI_API_KEY: MISSING"); return 0
        code, js = http("GET", f"{API}/models?pageSize=200", key)
        print("HTTP", code)
        for m in js.get("models", []):
            print(m["name"].split("/")[-1], "|", ",".join(m.get("supportedGenerationMethods", [])), "| in", m.get("inputTokenLimit"), "out", m.get("outputTokenLimit"))
        if code != 200: print(js.get("error", {}).get("message", "")[:300]); return 1
        return 0

    default_model = (json.load(open(os.path.join(HERE, "limits.json"))).get("default_model", "gemini-4-hydrogen")
                     if os.path.exists(os.path.join(HERE, "limits.json")) else "gemini-4-hydrogen")
    model = a.model or default_model
    lim = load_limits(model)
    tasks = []
    for t in a.task:
        t = t if os.path.isabs(t) else os.path.join(ROOT, t)
        tasks += sorted(glob.glob(os.path.join(t, "*.md"))) if os.path.isdir(t) else [t]
    attach = [x if os.path.isabs(x) else os.path.join(ROOT, x) for x in a.attach.split(",") if x.strip()]
    if not tasks: print("no tasks"); return 2

    if not a.allow_private:
        bad = [p for p in tasks + attach if is_private(p)]
        if bad: print("BLOCKED (private, free tier may train on it):", bad); return 3
    for p in attach:
        if os.path.getsize(p) > MAX_INLINE: print("attachment too big for inline:", p); return 4

    L = json.load(open(os.path.join(HERE, "limits.json"))) if os.path.exists(os.path.join(HERE, "limits.json")) else {}
    models = ([model] + [m for m in L.get("chain", []) if m != model]) if a.chain else [model]
    def budget(m):
        l = load_limits(m); r = l.get("rpd", 0)
        return max(0, int(r * l.get("daily_safety", 0.9)) - calls_today(m)) if r else 0
    cap = {m: budget(m) for m in models}
    print(f"tasks={len(tasks)} search={a.search} attach={len(attach)} PT-day={pacific_day()}")
    for m in models: print(f"  {m}: rpm={load_limits(m).get('rpm')} left_today={cap[m]}")
    def pdf_tokens(path):
        b = open(path, "rb").read()
        if not path.lower().endswith(".pdf"): return len(b) // 3
        pages = len(re.findall(rb"/Type\s*/Page(?![a-z])", b))
        return pages * 1000 if pages else len(b) // 50            # ~1000 tokens/page (text+image), rough, errs high
    est_in = lambda prompt: len(prompt) // 3 + sum(pdf_tokens(x) for x in attach)
    if a.dry_run:
        for t in tasks: print("DRY:", os.path.relpath(t, ROOT), "prompt_chars=", len(extract_prompt(t)), "est_tokens~", est_in(extract_prompt(t)))
        print("total capacity today:", sum(cap.values())); return 0
    if not key: print("GEMINI_API_KEY: MISSING, nothing sent"); return 0

    os.makedirs(a.out_dir, exist_ok=True); last = {}; rc = 0
    for t in tasks:
        prompt = extract_prompt(t); need = est_in(prompt)
        ok = [m for m in models if cap[m] > 0 and (not load_limits(m).get("tpm") or need <= load_limits(m)["tpm"])]
        if not ok:
            print("STOP: no model has budget/TPM for", os.path.basename(t), "(est tokens", need, ")"); rc = 5; break
        m = ok[0]; lim = load_limits(m); rpm = lim.get("rpm") or 5
        wait = 60.0 / rpm - (time.time() - last.get(m, 0))
        if wait > 0 and m in last: time.sleep(wait)
        last[m] = time.time()
        code, js = generate(key, m, prompt, attach, a.search, lim)
        now = dt.datetime.now(dt.timezone.utc)
        um = js.get("usageMetadata", {}) if code == 200 else {}
        rec = {"ts": now.isoformat(timespec="seconds"), "pt_day": pacific_day(now), "model": m, "task": os.path.relpath(t, ROOT),
               "status": code, "in": um.get("promptTokenCount"), "out": um.get("candidatesTokenCount"), "search": a.search}
        open(USAGE, "a").write(json.dumps(rec) + "\n")
        name = os.path.splitext(os.path.basename(t))[0]
        if code == 200:
            cand = (js.get("candidates") or [{}])[0]
            text = "".join(p.get("text", "") for p in cand.get("content", {}).get("parts", []))
            gm = cand.get("groundingMetadata", {})
            srcs = [c.get("web", {}) for c in gm.get("groundingChunks", [])]
            head = f"---\nagent: gemini\nmodel: {m}\ndate: {now.date()}\ntask: {rec['task']}\nattach: {",".join(os.path.relpath(x, ROOT) for x in attach)}\nfinish: {cand.get('finishReason')}\ntokens_in: {rec['in']}\ntokens_out: {rec['out']}\nverified: raw model output; see *.verified.md (mechanical check) before use\n---\n\n"
            tail = ("\n\n---\ngrounding_sources:\n" + "\n".join(f"- {s.get('title','')} {s.get('uri','')}" for s in srcs)) if srcs else ""
            open(os.path.join(a.out_dir, f"{name}.md"), "w", encoding="utf-8").write(head + text + tail + "\n")
            cap[m] -= 1; print("OK", name, m, rec["in"], "->", rec["out"], "tokens")
        else:
            msg = js.get("error", {}).get("message", "")
            print("FAIL", name, m, code, msg[:300]); rc = 6
            if code == 429 and a.chain: cap[m] = 0; continue     # this model is exhausted: next task tries the next model
            if code in (400, 403, 404): break
    return rc

if __name__ == "__main__":
    sys.exit(main())
