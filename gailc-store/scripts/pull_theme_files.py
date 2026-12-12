#!/usr/bin/env python3
"""Pull theme files from Shopify into the repo overlay (theme/), so every change is diffable (D-14).

Usage:
    python3 scripts/pull_theme_files.py                # pulls the Part 8 odor-page files from the build theme
    python3 scripts/pull_theme_files.py --theme 187795144781 sections/gailc-product.liquid snippets/x.liquid

Needs SHOPIFY_ADMIN_TOKEN (custom-app Admin token, read_themes scope) in the environment or in .env.
The token is read, never printed, logged or written anywhere.
"""
import argparse
import json
import os
import pathlib
import sys
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parent.parent
SHOP = "tqb0nn-fy.myshopify.com"
API = "2025-10"
BUILD_THEME = "187795144781"  # GAILC Brand v3 (build) — 2026-12-12

# Files changed on the build theme during Part 8 (see docs/ODOR_PAGES_CHANGELOG.md).
PART8_FILES = [
    "templates/product.dog-odor-spray.json",
    "templates/product.cat-odor-spray.json",
    "locales/en.default.json",
    "sections/gailc-dog-pdp.liquid",
    "sections/gailc-reed-care.liquid",
    "sections/gailc-product.liquid",
    "snippets/gailc-odor-compare.liquid",
    "snippets/gailc-dog-compare.liquid",
    "snippets/gailc-rev-filter.liquid",
    "snippets/gailc-dramatization-labels.liquid",
    "snippets/gailc-reed-buyer-reviews.liquid",
    "snippets/gailc-dog-reviews.liquid",
    "snippets/gailc-reed-launch-offer.liquid",
    "snippets/gailc-cat-chapters.liquid",
    "snippets/gailc-cat-care-proof.liquid",
    "snippets/gailc-cat-subscribe.liquid",
    "snippets/gailc-dog-hero.liquid",
    "snippets/gailc-pets-hero.liquid",
    "snippets/gailc-sprayer-quotes.liquid",
    # QA sweep fixes, 12 Dec 2026 (D-55)
    "sections/dgw15-home.liquid",
    "sections/gcw23-home.liquid",
    "templates/product.dog.json",
    "templates/product.pets.json",
    "snippets/gailc-dog-chapters.liquid",
    "snippets/gailc-pets-chapters.liquid",
    "sections/gailc-header.liquid",
]

QUERY = """
query($id: ID!, $names: [String!]!) {
  theme(id: $id) {
    name role
    files(filenames: $names, first: 50) {
      nodes {
        filename
        body {
          ... on OnlineStoreThemeFileBodyText { content }
          ... on OnlineStoreThemeFileBodyBase64 { contentBase64 }
        }
      }
      userErrors { code filename }
    }
  }
}
"""


def token() -> str:
    tok = os.environ.get("SHOPIFY_ADMIN_TOKEN", "").strip()
    env = ROOT / ".env"
    if not tok and env.exists():
        for line in env.read_text().splitlines():
            if line.strip().startswith("SHOPIFY_ADMIN_TOKEN="):
                tok = line.split("=", 1)[1].strip().strip('"').strip("'")
    return tok


def safe_path(name: str) -> pathlib.Path:
    """Map a theme filename to theme/<name>, refusing anything that escapes the folder."""
    base = (ROOT / "theme").resolve()
    out = (base / name).resolve()
    if base not in out.parents:
        raise ValueError(f"refusing path outside theme/: {name}")
    return out


def pull(theme_id: str, names: list[str], tok: str) -> int:
    req = urllib.request.Request(
        f"https://{SHOP}/admin/api/{API}/graphql.json",
        data=json.dumps({"query": QUERY, "variables": {
            "id": f"gid://shopify/OnlineStoreTheme/{theme_id}", "names": names}}).encode(),
        headers={"Content-Type": "application/json", "X-Shopify-Access-Token": tok},
    )
    with urllib.request.urlopen(req, timeout=60) as r:
        data = json.load(r)
    if data.get("errors"):
        print("API errors:", json.dumps(data["errors"])[:500], file=sys.stderr)
        return 1
    theme = data["data"]["theme"]
    if theme is None:
        print(f"theme {theme_id} not found", file=sys.stderr)
        return 1
    if theme["role"] == "MAIN":
        print(f"note: theme {theme_id} is the live theme (read only here)")
    got = 0
    for node in theme["files"]["nodes"]:
        body = node["body"] or {}
        out = safe_path(node["filename"])
        out.parent.mkdir(parents=True, exist_ok=True)
        if "content" in body:
            out.write_text(body["content"])
        elif "contentBase64" in body:
            import base64
            out.write_bytes(base64.b64decode(body["contentBase64"]))
        else:
            print(f"skip {node['filename']}: no body", file=sys.stderr)
            continue
        got += 1
        print(f"pulled {node['filename']} ({out.stat().st_size:,} bytes)")
    for err in theme["files"]["userErrors"]:
        print(f"error {err['filename']}: {err['code']}", file=sys.stderr)
    missing = set(names) - {n["filename"] for n in theme["files"]["nodes"]}
    for m in sorted(missing):
        print(f"missing on theme: {m}", file=sys.stderr)
    print(f"{got} of {len(names)} files written to theme/")
    return 0 if got == len(names) else 1


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--theme", default=BUILD_THEME, help="numeric theme ID (default: the v3 build theme)")
    ap.add_argument("files", nargs="*", help="theme filenames; default: the Part 8 file list")
    a = ap.parse_args()
    tok = token()
    if not tok:
        print("SHOPIFY_ADMIN_TOKEN is not set (environment or .env). Nothing pulled.", file=sys.stderr)
        return 2
    names = a.files or PART8_FILES
    for n in names:
        safe_path(n)
    return pull(a.theme, names, tok)


if __name__ == "__main__":
    sys.exit(main())
