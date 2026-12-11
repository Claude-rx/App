#!/usr/bin/env python3
"""Summarize Lighthouse JSON reports in a folder as a markdown table.
Usage: python3 scripts/lh_summary.py qa/baseline/lighthouse"""
import json, sys, glob, os
rows = []
for f in sorted(glob.glob(os.path.join(sys.argv[1], "*.json"))):
    try:
        d = json.load(open(f))
    except Exception as e:
        rows.append((os.path.basename(f), "unreadable", "", "", "", "", "", "", "", "")); continue
    if d.get("runtimeError"):
        rows.append((os.path.basename(f)[:-5], "ERROR: " + d["runtimeError"].get("code", ""), "", "", "", "", "", "", "", "")); continue
    c = d["categories"]; a = d["audits"]
    sc = lambda k: "" if c.get(k, {}).get("score") is None else str(round(c[k]["score"] * 100))
    nv = lambda k: a.get(k, {}).get("numericValue")
    res = {i["resourceType"]: i for i in a.get("resource-summary", {}).get("details", {}).get("items", [])}
    kb = lambda t: "" if t not in res else f'{res[t]["transferSize"]/1024:.0f}'
    if not res:
        items = a.get("network-requests", {}).get("details", {}).get("items", [])
        agg = {}
        for i in items:
            agg[i.get("resourceType")] = agg.get(i.get("resourceType"), 0) + (i.get("transferSize") or 0)
        kb = lambda t: "" if {"script": "Script", "stylesheet": "Stylesheet", "image": "Image", "total": None}.get(t, t) not in agg and t != "total" else (
            f'{sum(agg.values())/1024:.0f}' if t == "total" else f'{agg.get({"script": "Script", "stylesheet": "Stylesheet", "image": "Image"}[t], 0)/1024:.0f}')
    rows.append((os.path.basename(f)[:-5], sc("performance"), sc("accessibility"), sc("seo"), sc("best-practices"),
                 f'{(nv("largest-contentful-paint") or 0)/1000:.1f}s', f'{nv("cumulative-layout-shift") or 0:.3f}',
                 f'{nv("total-blocking-time") or 0:.0f}ms', kb("script"), kb("stylesheet"), kb("image"), kb("total")))
print("| Page | Perf | A11y | SEO | Best pr. | LCP | CLS | TBT (lab proxy for INP) | JS kB | CSS kB | Img kB | Total kB |")
print("|---|---|---|---|---|---|---|---|---|---|---|---|")
for r in rows: print("| " + " | ".join(str(x) for x in r) + " |")
