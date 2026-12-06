"""Download finished Kie takes listed in kie-ledger.json.  usage: fetch.py URLS_JSON OUTDIR
URLS_JSON maps task_id -> result_url (from Kie's list_tasks)."""
import json, os, sys, urllib.request
led = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "kie-ledger.json")))
urls = json.load(open(sys.argv[1])); out = sys.argv[2]; os.makedirs(out, exist_ok=True)
for r in led:
    u = urls.get(r["task_id"])
    if not u: continue
    ext = os.path.splitext(u.split("?")[0])[1] or ".png"
    f = os.path.join(out, f"{r['slug']}__{r['key']}__t{r['take']}{ext}")
    if not os.path.exists(f):
        urllib.request.urlretrieve(u, f); print("got", os.path.basename(f))
    r["result_url"] = u
json.dump(led, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "kie-ledger.json"), "w"), indent=1)
