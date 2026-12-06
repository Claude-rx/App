"""Upload local files to Shopify staged-upload targets.

Take the JSON array returned by stagedUploadsCreate (url, resourceUrl, parameters)
and POST each file to its target with curl. Parameters go through --form-string so
no value is ever read as a file path.

usage: staged_upload.py targets.json file1 [file2...]  (targets in the same order as files)
"""
import json, sys, subprocess
targets = json.load(open(sys.argv[1]))
files = sys.argv[2:]
assert len(targets) == len(files), (len(targets), len(files))
for t, f in zip(targets, files):
    cmd = ["curl", "-s", "-o", "/dev/null", "-w", "%{http_code}", "-X", "POST", t["url"]]
    for p in t["parameters"]:
        cmd += ["--form-string", f'{p["name"]}={p["value"]}']
    cmd += ["-F", f"file=@{f}"]
    code = subprocess.run(cmd, capture_output=True, text=True).stdout
    print(code, f, t["resourceUrl"])
