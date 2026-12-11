#!/usr/bin/env python3
"""Stage theme files for a push to Shopify without the CLI.

Route (see README "Pushing to the theme"):
  1. stagedUploadsCreate gives signed upload URLs ("slots").  They are kept OUTSIDE the repo, one per line,
     in the file named by $GAILC_SLOTS.  Never commit them.
  2. This script PUTs each local theme file into a slot and prints the `files` argument for themeFilesUpsert.
  3. themeFilesUpsert(themeId, files) copies each slot into the theme.  Wait for the job to finish before reusing slots.

  python3 scripts/stage_files.py theme/assets/a.css theme/snippets/b.liquid ...     (at most one file per slot)
"""
import json, os, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
slots_file = os.environ.get("GAILC_SLOTS")
if not slots_file:
    sys.exit("set GAILC_SLOTS to the file that holds the signed upload URLs")
slots = [l.strip() for l in Path(slots_file).read_text().splitlines() if l.strip()]
slots = slots[int(os.environ.get("GAILC_SLOT_OFFSET", "0")):]       # skip slots a running job may still be reading
files = sys.argv[1:]
if len(files) > len(slots):
    sys.exit(f"{len(files)} files but only {len(slots)} slots")
out = []
for f, slot in zip(files, slots):
    p = (ROOT / f) if not os.path.isabs(f) else Path(f)
    rel = p.resolve().relative_to((ROOT / "theme").resolve()).as_posix()       # e.g. assets/gailc-tokens.css
    code = subprocess.run(["curl", "-sS", "-o", "/dev/null", "-w", "%{http_code}", "-X", "PUT", "--max-time", "60",
                           "-H", "Content-Type: application/octet-stream", "--data-binary", f"@{p}", slot],
                          capture_output=True, text=True).stdout.strip()
    if code != "200":
        sys.exit(f"upload failed for {rel}: HTTP {code}")
    out.append({"filename": rel, "body": {"type": "URL", "value": slot.split("?")[0]}})
print(json.dumps(out))
