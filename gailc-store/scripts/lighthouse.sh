#!/bin/bash
# Mobile Lighthouse on a theme preview; one JSON per page in $1.
# scripts/lighthouse.sh qa/lighthouse-v3 home=/ dog=/products/gailc-dog-odor-spray   (THEME_ID=... to change theme)
OUT=$1; shift
mkdir -p "$OUT"
fails=0
LH=${LIGHTHOUSE:-npx --yes lighthouse@12}
for item in "$@"; do
  name=${item%%=*}; path=${item#*=}
  sep='?'; case "$path" in *\?*) sep='&';; esac
  CHROME_PATH=${CHROME_PATH:-/opt/pw-browsers/chromium} $LH "https://gailcpet.com${path}${sep}preview_theme_id=${THEME_ID:-187795144781}&pb=0" \
    --quiet --output=json --output-path="$OUT/$name.json" --only-categories=performance,accessibility,best-practices,seo \
    --chrome-flags="--headless=new --no-sandbox" --max-wait-for-load=60000 2> "$OUT/$name.err" || { echo "fail $name (see $OUT/$name.err)"; fails=$((fails+1)); }
  echo "done $name"
done
echo "exit=$fails"
exit $fails
