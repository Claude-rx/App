"""Append Kie task ids to build/clean/kie-ledger.json.  usage: ledger.py slug key task_id [model] [take]"""
import json, os, sys
P = os.path.join(os.path.dirname(os.path.abspath(__file__)), "kie-ledger.json")
d = json.load(open(P)) if os.path.exists(P) else []
slug, key, tid = sys.argv[1:4]
model = sys.argv[4] if len(sys.argv) > 4 else "gpt-image-2.5-sunburst"
take = int(sys.argv[5]) if len(sys.argv) > 5 else 1 + sum(1 for r in d if r["slug"] == slug and r["key"] == key)
d.append({"slug": slug, "key": key, "take": take, "task_id": tid, "model": model})
json.dump(d, open(P, "w"), indent=1)
