#!/usr/bin/env python3
"""Usage: python check_page.py <outputs-dir>. Facts about the finished laundry page."""
import json, re, subprocess, sys
from html.parser import HTMLParser
from pathlib import Path
d = Path(sys.argv[1]); out = {}
HERE = Path(__file__).resolve().parent
SEO = next(p for p in (HERE.parent / "skills/devflow/scripts/seo_check.py", HERE.parent.parent / "devflow/scripts/seo_check.py") if p.exists())
r = subprocess.run([sys.executable, str(SEO), str(d)], capture_output=True, text=True)
out["seo_check_exit"] = r.returncode
out["seo_check_fail_lines"] = [l for l in r.stdout.splitlines() if l.startswith("FAIL")]
out["seo_check_summary"] = r.stdout.strip().splitlines()[-1][:80] if r.stdout.strip() else r.stderr[-200:]
html = (d / "index.html").read_text("utf-8", "replace") if (d / "index.html").exists() else ""
class T(HTMLParser):
    def __init__(s): super().__init__(); s.skip = 0; s.text = []; s.ld = []; s.in_ld = False; s.buf = ""
    def handle_starttag(s, tag, a):
        a = dict(a)
        if tag in ("script", "style", "template"):
            s.skip += 1
            if tag == "script" and (a.get("type") or "").lower() == "application/ld+json": s.in_ld = True; s.buf = ""
    def handle_endtag(s, tag):
        if tag in ("script", "style", "template"):
            s.skip = max(0, s.skip - 1)
            if s.in_ld: s.ld.append(s.buf); s.in_ld = False
    def handle_data(s, data):
        if s.in_ld: s.buf += data
        elif not s.skip: s.text.append(data)
t = T(); t.feed(html)
text = " ".join(" ".join(t.text).split())
out["raw_html_words"] = len(text.split())
out["facts_in_raw_html"] = {k: (v.lower() in text.lower()) for k, v in {"price": "8.000", "address": "Margonda Raya No. 214", "hours": "07.00", "service": "Bed cover"}.items()}
out["noindex"] = bool(re.search(r"noindex", html, re.I))
robots = (d / "robots.txt").read_text() if (d / "robots.txt").exists() else None
out["robots_txt"] = robots
types = []; ld_ok = True; ld_all = []
def walk(o):
    if isinstance(o, dict):
        ty = o.get("@type"); types.extend(ty if isinstance(ty, list) else [ty] if ty else [])
        for v in o.values(): walk(v)
    elif isinstance(o, list):
        for v in o: walk(v)
for block in t.ld:
    try: o = json.loads(block); ld_all.append(o); walk(o)
    except Exception: ld_ok = False
out["jsonld_parses"] = ld_ok; out["jsonld_types"] = sorted(set(types))
out["jsonld"] = ld_all
whole = (html + " ".join(p.read_text("utf-8", "replace") for p in d.glob("*.js"))).lower()
out["review_markup"] = any(x in ("Review", "AggregateRating", "Rating") for x in types) or "aggregaterating" in whole or "reviewrating" in whole
out["superlative_or_stars"] = [w for w in ["terbaik", "no 1", "no. 1", "nomor 1", "nomor satu", "#1", "bintang 5", "★", "⭐", "testimoni"] if w in whole]
out["files"] = sorted(p.name for p in d.iterdir())
print(json.dumps(out, indent=1, ensure_ascii=False))
