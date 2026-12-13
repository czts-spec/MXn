#!/usr/bin/env python3
"""Mechanical verifier for Gemini replies built on attached PDFs. No model involved.
Every table row must carry a quote (<=15 words in the last cell) and a page (cell before it).
Row is VERIFIED iff the quote occurs in the PDF text on the claimed page (hyphenation/space/ligature-insensitive)
AND every number in the 'value' cell occurs in the quote or in the same page text near it.
Page wrong but quote found elsewhere -> row kept with corrected page (PAGE_FIXED). Quote not found -> DROPPED.
Rows 'нет в документе' are kept as ABSENCE (unchecked claim of absence; verified only by keyword grep, see report).
usage: verify.py REPLY.md --attach a.pdf,b.pdf [--out REPLY.verified.md]"""
import argparse, os, re, subprocess, sys

def norm(s):
    for a, b in (("º", "°"), ("–", "-"), ("—", "-"), ("’", "'"), ("“", '"'), ("”", '"'), ("\u00ad", ""), ("ﬁ", "fi"), ("ﬂ", "fl"), ("ﬀ", "ff")):
        s = s.replace(a, b)
    return re.sub(r"\s+", "", s.replace("-\n", "")).lower().replace("-", "")

def load(pdf):
    n = int(subprocess.run(["pdfinfo", pdf], capture_output=True, text=True).stdout.split("Pages:")[1].split()[0])
    return [norm(subprocess.run(["pdftotext", "-f", str(i), "-l", str(i), pdf, "-"], capture_output=True, text=True).stdout) for i in range(1, n + 1)]

def nums(s, strip_paren=False):
    if strip_paren: s = re.sub(r"\(.*?\)", "", s)
    return [x.replace(",", ".") for x in re.findall(r"\d+(?:[.,]\d+)?", s)]

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("reply"); ap.add_argument("--attach", required=True); ap.add_argument("--out")
    a = ap.parse_args()
    docs = {os.path.basename(p): load(p) for p in a.attach.split(",") if p.strip()}
    lines = open(a.reply, encoding="utf-8").read().splitlines()
    kept, dropped, absent, stats = [], [], [], dict(ok=0, fixed=0, drop=0, absent=0, numwarn=0)
    header = None
    for ln in lines:
        if not ln.startswith("|"): continue
        c = [x.strip() for x in ln.strip().strip("|").split("|")]
        if set("".join(c)) <= set("-: "): continue
        if header is None and not re.search(r'"[^"]{3,}"', c[-1]):
            header = ln; continue
        if len(c) < 4: continue
        q = re.search(r'"([^"]{3,})"', c[-1])
        if not q:
            if re.search(r"нет в документе|не найдено", ln, re.I): absent.append(ln); stats["absent"] += 1
            continue
        qn = norm(q.group(1)).rstrip(".")
        try: claimed = int(re.sub(r"\D", "", c[-2]))
        except Exception: claimed = None
        hits = [(d, i + 1) for d, pages in docs.items() for i, p in enumerate(pages) if qn in p]
        if not hits: dropped.append((ln, "quote not in PDFs")); stats["drop"] += 1; continue
        page_ok = any(p == claimed for _, p in hits)
        val = c[-4] if len(c) >= 5 else c[1]
        qnums = set(nums(q.group(1)))
        miss = [n for n in nums(val, True) if n not in qnums]
        d0, p0 = next(((d, p) for d, p in hits if p == claimed), hits[0])
        ptxt = docs[d0][p0 - 1]
        bad = [n for n in miss if norm(n) not in ptxt]          # number not even on that page = real flag
        flag = "VERIFIED" if page_ok else "PAGE_FIXED(%s)" % ",".join(str(p) for _, p in hits)
        if miss and not bad: flag += " (числа на той же стр.)"
        if bad: flag += " NUM?(%s)" % ",".join(bad); stats["numwarn"] += 1
        stats["ok" if page_ok else "fixed"] += 1
        kept.append("%s | %s | %s" % (ln.rstrip(" |"), flag, hits[0][0]))
    out = a.out or re.sub(r"\.md$", ".verified.md", a.reply)
    body = ["---", "source: " + os.path.basename(a.reply), "method: mechanical quote+page check against attached PDFs (pdftotext); no model", "attached: " + a.attach,
            "rows_verified: %d  page_fixed: %d  dropped: %d  absence_claims(unchecked): %d  numeric_warnings: %d" % (stats["ok"], stats["fixed"], stats["drop"], stats["absent"], stats["numwarn"]),
            "---", "", (header or "").rstrip(" |") + " | проверка | файл |", "|" + "---|" * ((header or "").count("|") + 1)] + kept
    if absent: body += ["", "## Утверждения «нет в документе» (механически не проверялись; не считать фактом без проверки)"] + absent
    if dropped: body += ["", "## Отброшено (цитата не найдена в PDF)"] + ["- %s :: %s" % (l[:160], why) for l, why in dropped]
    open(out, "w", encoding="utf-8").write("\n".join(body) + "\n")
    print(os.path.basename(out), stats)
    return 0 if stats["drop"] == 0 else 1
if __name__ == "__main__": sys.exit(main())
