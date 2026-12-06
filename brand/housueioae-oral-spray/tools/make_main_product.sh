#!/bin/bash
# Derives sections/hsx-main-product.liquid from Shrine Pro's sections/main-product.liquid.
# Run inside the theme root (e.g. via Shopify theme_bash). Keeps every native product block
# (variant picker / quantity breaks, buy buttons, sticky ATC, the store's yx subscription
# widget and itcs pay buttons rendered by snippets/buy-buttons.liquid) and swaps the
# product-media gallery for the editable hsx-gallery snippet (12 image pickers).
# Also renders hsx-one-time-default behind a section checkbox: when ticked it starts the hero on one-time
# purchase. The sales page leaves it off, so the store's yx widget opens on Subscribe & save (its default).
set -e
f=${1:-sections/hsx-main-product.liquid}   # optional output path, used by the recipe check
cp sections/main-product.liquid $f
sed -i "s#{% render 'product-media-gallery', variant_images: variant_images, has_filtering: has_filtering %}#{% render 'hsx-gallery' %}#" $f
awk -v r="{% render 'hsx-one-time-default' %}" '{print} /render .hsx-gallery. %}/{match($0,/^ */); print substr($0,1,RLENGTH) r}' $f > $f.tmp && mv $f.tmp $f
sed -i 's#<div class="product__info-wrapper grid__item#<div id="hsx-buy" class="product__info-wrapper grid__item#' $f
sed -i 's#class="color-{{ section.settings.color_scheme }} gradient section-{{ section.id }}-padding"#class="hsx hsx-pdp color-{{ section.settings.color_scheme }} gradient section-{{ section.id }}-padding"#' $f
sed -i "1i {{ 'hsx-pdp.css' | asset_url | stylesheet_tag }}" $f
sed -i 's#"name": "t:sections.main-product.name",#"name": "Housueioae product hero",#' $f
awk 'BEGIN{b=0;s=0;sc=0}
/{% schema %}/{sc=1}
{print}
sc==1 && b==0 && /"blocks": \[/ {print "    { \"type\": \"hsx-pdp-intro\" },"; print "    { \"type\": \"hsx-pdp-assurance\" },"; print "    { \"type\": \"hsx-pdp-gifts\" },"; b=1; next}
sc==1 && b==1 && s==0 && /"settings": \[/ {
  print "    { \"type\": \"header\", \"content\": \"Housueioae gallery\" },";
  for(i=1;i<=12;i++) printf "    { \"type\": \"image_picker\", \"id\": \"gallery_%d\", \"label\": \"Gallery image %d\" },\n", i, i;
  print "    { \"type\": \"checkbox\", \"id\": \"hsx_one_time_default\", \"label\": \"Start with one-time purchase selected\", \"info\": \"Off: the page opens on Subscribe & save, the store default.\", \"default\": false },";
  s=1}' $f > $f.tmp && mv $f.tmp $f
grep -q "render 'hsx-gallery'" $f && grep -q "render 'hsx-one-time-default'" $f && grep -q '"hsx_one_time_default"' $f && echo "hsx-main-product.liquid OK"
