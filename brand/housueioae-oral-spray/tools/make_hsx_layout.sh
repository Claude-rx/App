#!/bin/bash
# Derives layout/hsx.liquid from the theme's layout/theme.liquid. Run inside the theme root
# (e.g. via Shopify theme_bash). Two changes only: the store header group is swapped for
# sections/hsx-header-group.json (the Housueioae sales header) and the store footer group for
# sections/hsx-footer-group.json (the Housueioae footer). Everything else, including the cart drawer,
# the store's yx checkout scripts and app embeds, is kept, so templates/product.oral-care-spray.json
# ("layout": "hsx") behaves like any other product page.
set -e
f=${1:-layout/hsx.liquid}   # optional output path, used by the recipe check
n=$(grep -c "{% sections 'header-group' %}" layout/theme.liquid || true)
[ "$n" = "1" ] || { echo "expected exactly one header-group tag in layout/theme.liquid, found $n"; exit 1; }
m=$(grep -c "{% sections 'footer-group' %}" layout/theme.liquid || true)
[ "$m" = "1" ] || { echo "expected exactly one footer-group tag in layout/theme.liquid, found $m"; exit 1; }
cp layout/theme.liquid $f
sed -i "s#{% sections 'header-group' %}#{% sections 'hsx-header-group' %}#" $f
sed -i "s#{% sections 'footer-group' %}#{% sections 'hsx-footer-group' %}#" $f
grep -q "{% sections 'hsx-header-group' %}" $f && ! grep -q "{% sections 'header-group' %}" $f \
  && grep -q "{% sections 'hsx-footer-group' %}" $f && ! grep -q "{% sections 'footer-group' %}" $f \
  && grep -q "section 'cart-drawer'" $f && grep -q 'content_for_layout' $f && grep -q 'content_for_header' $f \
  && echo "hsx.liquid OK"
