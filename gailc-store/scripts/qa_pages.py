#!/usr/bin/env python3
"""Shoot a list of storefront paths on a preview theme at 390 and 1440 and print one line per page and width.

  python3 scripts/qa_pages.py <theme_id> <out_dir> name=/path [name=/path?x=y ...]
Each page must be served by <theme_id>; a page served by another theme is reported as WRONG-THEME.
"""
import json, subprocess, sys
from pathlib import Path
theme, out = sys.argv[1], sys.argv[2]
root = Path(__file__).resolve().parent.parent
fail = 0
for item in sys.argv[3:]:
    name, path = item.split("=", 1)
    url = f"https://gailcpet.com{path}{'&' if '?' in path else '?'}preview_theme_id={theme}&pb=0"
    r = subprocess.run(["node", str(root / "scripts/shoot.cjs"), url, out, name], capture_output=True, text=True)
    try:
        d = json.load(open(Path(out) / f"{name}-checks.json"))
    except Exception:
        print(name, "NO REPORT", r.stderr[-300:]); fail += 1; continue
    for w, v in d.items():
        flags = [x for x in ("hscroll", "liquidError", "nan", "zero") if v.get(x)]
        if str(v.get("theme")) != str(theme): flags.append(f"WRONG-THEME:{v.get('theme')}")
        if flags or v["broken"] or v["jsErrors"]: fail += 1
        print(f"{name:22s} {w:>4} h={v['height']:<6} h1={v['h1']} todos={v.get('todos')} flags={flags} broken={v['broken'][:3]} js={v['jsErrors'][:2]} over={v['overflowing'][:4]} sp=[{v.get('sp','')}]")
sys.exit(1 if fail else 0)
