#!/usr/bin/env python3
"""Build web-ready product media from the GAILC product library (Google Drive) and the brand kit.

  LIB=/path/to/gdrive/files KIT=/path/to/GAILC_Brand_Kit_v1 python3 scripts/build_media.py [--only key,...]

Writes media/<name> (committed) and media/manifest.json (name -> source, op, product, use).
Sources: LIB = the shared "GAILC product library" Drive folder, KIT = GAILC_Brand_Kit_v1 (brand zip),
SHOP = product images exported from the Shopify store (<handle>__<n>.jpg).
Rules applied (see docs/DECISIONS.md D-38..):
  * only images with no Chinese text, no banned claims, no CNY prices and no "Made in China";
  * supplier kit shots are cut out (background removed) rather than shown with their text block;
  * buyer photos: EXIF rotation applied, then every byte of metadata dropped; no photo shows a pet being sprayed;
  * dog pages use dog photos only, cat pages cat photos only.
"""
import json, os, sys
from pathlib import Path
from PIL import Image
sys.path.insert(0, str(Path(__file__).parent))
import media_ops as M

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "media"
LIB = Path(os.environ.get("LIB", "")); KIT = Path(os.environ.get("KIT", "")); SHOP = Path(os.environ.get("SHOP", ""))
L1 = "GAILC_Library_by_Pet"
L2 = "GAILC_Library_by_Pet 2/3_CAT_and_DOG/Odor-Eliminator-Spray_Probiotic-BioEnzyme"
L3 = "GAILC_Library_by_Pet 3/3_CAT_and_DOG"
HERO1688 = f"{L2}/1_1688/Bioenzyme-Deodorizer-HERO_1048964009635/English_Images"
HEROTM = f"{L2}/2_Tmall/Odor-Eliminator-HERO-99_655893022160/English_Images"
OREV = f"{L2}/3_Reviews (364 photos)"
DDW = f"{L1}/2_DOG/Dog-Dental-Water"; CDW = f"{L1}/1_CAT/Cat-Dental-Water"; PDW = f"{L3}/Dental-Water_Cat-and-Dog"
TP = f"{L3}/Toothpaste-and-Toothbrush-Set"; EAR = f"{L3}/Ear-Cleaner"; ORAL = f"{L3}/Oral-Care-Spray"
MOU = f"{L3}/Pet-Bowl-Cleaning-Mousse"; WIPE = f"{L3}/Pocket-Wipes"; WB = f"{L3}/Waterless-Bath-Spray"
LIQ = f"{L3}/Liquid-Probiotic"; TB = f"{L3}/Toothbrush"; FLB = f"{L1}/1_CAT/Folding-Litter-Box"
LIT = f"{L1}/1_CAT/Cat-Litter_Probiotic"; PAD = f"{L1}/2_DOG/Dog-Pee-Pads"; SH = f"{L1}/2_DOG/Dog-Shampoo-and-Conditioner"
R = "Renders"

def rv(folder, prefix, nums):  # review photos
    return [f"{folder}/{prefix}_review_{n:03d}.jpg" for n in nums]

# (name, product key, use, op, source [, extra])   op: cut | kitcut | img | ugc | box
JOBS = []
def add(key, use, op, srcs, base=None, extra=None, patch=None, green=False):
    for i, s in enumerate(srcs if isinstance(srcs, list) else [srcs]):
        name = f"g-{key}-{use}-{i+1}" if isinstance(srcs, list) and len(srcs) > 1 else f"g-{key}-{use}"
        JOBS.append(dict(name=name + (".png" if op in ("cut", "kitcut") else ".jpg"), key=key, use=use, op=op,
                         src=s, base=base or "LIB", extra=extra, patch=patch, green=green))

# --- Odor sprayer (hero): gun + probiotic refills -------------------------------------------------
add("odor", "cut-gun-refills", "cut", f"{HERO1688}/A_gallery_005.jpg")
add("odor", "cut-refills", "cut", f"{HERO1688}/A_gallery_010.jpg")
add("odor", "cut-refill", "cut", f"{HERO1688}/A_gallery_009.jpg")
add("odor", "cut-kit4", "kitcut", f"{HERO1688}/A_gallery_007.jpg")
add("odor", "cut-kit6", "kitcut", f"{HERO1688}/A_gallery_008.jpg")
add("odor", "scenes", "img", f"{HEROTM}/listing_004.jpg")
add("odor", "ugc-dog", "ugc", rv(OREV, "Tmall-655893022160", [24, 40, 125, 162, 34, 78]) + [f"{OREV}/1688-808441580448_review_004.jpg"])
add("odor", "ugc-cat", "ugc", rv(OREV, "Tmall-655893022160", [45, 44, 53, 74, 183, 13, 36, 26]))
add("odor", "ugc-home", "ugc", rv(OREV, "Tmall-655893022160", [90, 143, 172, 20]))
# --- Dental water: dog / cat / both -----------------------------------------------------------------
add("ddw", "cut", "kitcut", f"{DDW}/2_Tmall/English_Images/listing_022.jpg")
add("ddw", "cut-duo", "kitcut", f"{DDW}/2_Tmall/English_Images/listing_024.jpg")
add("ddw", "cut-trio", "kitcut", f"{DDW}/2_Tmall/English_Images/listing_027.jpg")
add("ddw", "ugc", "ugc", rv(f"{DDW}/3_Reviews (448 photos)", "Tmall-663629100403", [19, 31, 45, 48, 69, 80, 83, 99, 10, 22, 41, 26]))
add("cdw", "cut", "kitcut", f"{CDW}/2_Tmall/English_Images/listing_016.jpg")
add("cdw", "cut-duo", "kitcut", f"{CDW}/2_Tmall/English_Images/listing_019.jpg")
add("cdw", "ugc", "ugc", rv(f"{DDW}/3_Reviews (448 photos)", "Tmall-663629100403", [62, 63, 64, 66]) +
    rv(f"{CDW}/3_Reviews (21 photos)", "Tmall-884932268959", [4, 5, 7, 9, 10]))
add("pdw", "cut-dog", "kitcut", f"{PDW}/2_Tmall/Dental-Water_972137175878/English_Images/listing_022.jpg")
add("pdw", "cut-cat", "kitcut", f"{PDW}/2_Tmall/Dental-Water_972137175878/English_Images/listing_023.jpg")
add("pdw", "ugc", "ugc", rv(f"{PDW}/3_Reviews (108 photos)", "Tmall-972137175878", [15, 20, 22, 24, 29, 34, 40, 41, 53]) +
    rv(f"{PDW}/3_Reviews (108 photos)", "Tmall-1041956868164", [11, 12, 14, 20, 25, 41, 42]))
# --- Oral care --------------------------------------------------------------------------------------
add("tp", "cut", "cut", f"{TP}/2_Tmall/English_Images/listing_004.jpg")
add("tp", "cut-set", "kitcut", f"{TP}/2_Tmall/English_Images/listing_018.jpg")
# tp listing_020 kit shot dropped: background removal leaves a box fragment
add("tp", "ugc", "ugc", rv(f"{TP}/3_Reviews (235 photos)", "Tmall-728120404479", [10, 25, 32, 52, 53, 57, 58, 65, 70, 71, 86, 92, 44, 26]))
add("tb", "cut", "kitcut", f"{TB}/2_Tmall/English_Images/listing_005.jpg")
add("tb", "replaceable", "box", f"{TB}/2_Tmall/English_Images/listing_002.jpg", extra=(0, 0.05, 1, 1))  # drop supplier tape strip (carries Chinese type)
add("tb", "bristles", "box", f"{TB}/2_Tmall/English_Images/listing_003.jpg", extra=(0, 0.05, 1, 1))  # drop supplier tape strip (carries Chinese type)
add("oral", "cut", "cut", f"{ORAL}/2_Tmall/English_Images/listing_010.jpg", extra=(0.2, 0.42, 0.8, 1.0))
add("oral", "how", "img", f"{ORAL}/2_Tmall/English_Images/listing_001.jpg")
add("oral", "when", "img", f"{ORAL}/2_Tmall/English_Images/listing_003.jpg")
add("oral", "cut-duo", "kitcut", f"{ORAL}/2_Tmall/English_Images/listing_014.jpg")
add("oral", "ugc", "ugc", rv(f"{ORAL}/3_Reviews (33 photos)", "Tmall-1008698773065", [3, 5, 7, 11, 12, 16, 24, 27]))
# --- Grooming ---------------------------------------------------------------------------------------
# translucent vials defeat background removal: keep the supplier's sage studio plate, crop away the text block and shelf
add("ear", "plate", "box", f"{EAR}/2_Tmall/English_Images/listing_015.jpg", extra=(0.395, 0.42, 1.0, 0.815))
add("ear", "plate-grid", "box", f"{EAR}/2_Tmall/English_Images/listing_018.jpg", extra=(0.38, 0.15, 0.98, 0.815))
add("ear", "botanicals", "box", f"{EAR}/2_Tmall/English_Images/listing_003.jpg", extra=(0, 0.05, 1, 1))  # drop supplier tape strip (carries Chinese type)
add("ear", "how", "img", f"{EAR}/2_Tmall/English_Images/listing_012.jpg")
add("ear", "ugc", "ugc", rv(f"{EAR}/3_Reviews (46 photos)", "Tmall-809885582436", [11, 13, 16, 31, 39, 12]))
add("wipe", "cut", "cut", f"{WIPE}/2_Tmall/English_Images/listing_012.jpg", extra=(0.40, 0.31, 0.775, 0.90), green=True,
    patch=[(0.69, 0.755, 0.875, 0.835)])  # origin badge (Chinese + "Made in China") retouched out
add("wipe", "ugc", "ugc", rv(f"{WIPE}/3_Reviews (7 photos)", "Tmall-669887848572", [1, 3, 7]))
add("wb", "cut", "cut", f"{WB}/2_Tmall/English_Images/listing_005.jpg", extra=(0.2, 0.22, 0.8, 0.92))
add("wb", "life", "img", [f"{WB}/2_Tmall/English_Images/listing_00{n}.jpg" for n in (2, 3, 4)])
add("sh", "cut", "kitcut", f"{SH}/2_Tmall/English_Images/listing_027.jpg")
add("sh", "cut-shampoo", "kitcut", f"{SH}/2_Tmall/English_Images/listing_021.jpg")
add("sh", "cut-conditioner", "kitcut", f"{SH}/2_Tmall/English_Images/listing_025.jpg")
# --- Home and odor (other) --------------------------------------------------------------------------
add("mou", "cut", "kitcut", f"{MOU}/2_Tmall/English_Images/listing_011.jpg")
add("mou", "cut-trio", "kitcut", f"{MOU}/2_Tmall/English_Images/listing_013.jpg")
add("mou", "botanicals", "box", f"{MOU}/2_Tmall/English_Images/listing_003.jpg", extra=(0, 0.05, 1, 1))  # drop supplier tape strip (carries Chinese type)
add("mou", "ugc", "ugc", rv(f"{MOU}/3_Reviews (8 photos)", "Tmall-987048189659", [2, 4, 8, 5]))
add("pad", "cut", "cut", f"{PAD}/2_Tmall/Pee-Pads_736072176452/English_Images/listing_004.jpg",
    patch=[(0.515, 0.335, 0.685, 0.405)])  # "Made in China" badge retouched out
add("pad", "cut-stack", "kitcut", f"{PAD}/2_Tmall/Pee-Pads_736072176452/English_Images/listing_012.jpg",
    patch=[(0.630, 0.330, 0.770, 0.405), (0.825, 0.428, 0.950, 0.495)])  # two "Made in China" badges
add("pad", "ugc", "ugc", [f"{PAD}/3_Reviews (1 photos)/Tmall-736072176452_review_001.jpg"])
add("liq", "cut", "cut", f"{LIQ}/2_Tmall/English_Images/listing_003.jpg")
add("liq", "cut-dog", "kitcut", f"{LIQ}/2_Tmall/English_Images/listing_018.jpg")
add("liq", "cut-cat", "kitcut", f"{LIQ}/2_Tmall/English_Images/listing_017.jpg")
# --- Litter -----------------------------------------------------------------------------------------
add("flb", "cut", "cut", f"10_Packaging/{R}/pack-folding-litter-box-yellow.jpg", base="KIT",
    patch=[(0.69, 0.60, 0.81, 0.725)])  # Chinese brand line on the box face
add("flb", "interior", "img", f"{FLB}/2_Tmall/English_Images/listing_003.jpg")
add("flb", "folds", "img", f"{FLB}/2_Tmall/English_Images/listing_009.jpg")
add("flb", "pour", "img", f"{FLB}/2_Tmall/English_Images/listing_011.jpg")
add("flb", "ugc", "ugc", rv(f"{FLB}/3_Reviews (7 photos)", "Tmall-694162454342", [3, 4, 6, 7]))
add("lit", "cut", "cut", f"10_Packaging/{R}/pack-litter-bag-yellow-cross.jpg", base="KIT",
    patch=[(0.19, 0.825, 0.47, 0.885), (0.0, 0.80, 0.14, 0.955)])  # origin badge + stray side-gusset type
add("lit", "cut-trio", "kitcut", f"{LIT}/2_Tmall/English_Images/listing_013.jpg",
    patch=[(0.07, 0.815, 0.25, 0.885)])  # Chinese + "Made in China" badge
add("lit", "texture", "img", f"{LIT}/1_1688/English_Images/A_gallery_002.jpg")
# odor mist sprayer: the store's own clean product photo (Shopify product media, SHOP = export folder)
add("ps", "cut-hd", "cut", f"{L2}/1_1688/Odor-Spray-C_830836602233/English_Images/A_gallery_002.jpg", extra=(0.545, 0.19, 0.69, 0.72))   # 1920 px studio shot: the pump bottle with its pump fitted
add("mist", "cut", "cut", "gailc-pet-odor-mist-sprayer__1.jpg", base="SHOP")
# litter companion: the only pack render carries large Chinese type -> [IMAGE NEEDED] (docs/LAUNCH_TODO.md)
# --- Brand-kit renders for products with no Drive folder ---------------------------------------------
add("trc", "cut", "cut", f"10_Packaging/{R}/pack-treat-canister-rooster.jpg", base="KIT")
add("trd", "cut", "cut", f"10_Packaging/{R}/pack-treat-canister-duck.jpg", base="KIT")
add("trs", "cut", "cut", f"10_Packaging/{R}/pack-treat-canister-bear-sweet-potato.jpg", base="KIT")
add("fw", "cut", "cut", f"10_Packaging/{R}/pack-yellow-pentagon-box-sachet.jpg", base="KIT")
add("ps", "cut", "cut", f"10_Packaging/{R}/pack-gold-pump-bottle-slim.jpg", base="KIT")

def run(only=None):
    OUT.mkdir(exist_ok=True)
    jobs = [j for j in JOBS if not only or j["key"] in only]
    session = None; man = {}
    mf = OUT / "manifest.json"
    if mf.exists(): man = json.loads(mf.read_text())
    for j in jobs:
        src = {"LIB": LIB, "KIT": KIT, "SHOP": SHOP}[j["base"]] / j["src"]
        if not src.exists():
            print("MISSING", j["name"], src); continue
        dst = OUT / j["name"]
        im = Image.open(src)
        if j["op"] in ("cut", "kitcut"):
            if session is None:
                from rembg import new_session; session = new_session("isnet-general-use")
            from rembg import remove
            from PIL import ImageDraw
            im = M._rgb(im)
            if j.get("extra"): im = M.box(im, j["extra"])          # pre-crop away headline text
            if j["op"] == "kitcut":          # blank the text block and the top symbol so only the product is kept
                w, h = im.size; st = M.shelf_top(im); d = ImageDraw.Draw(im)
                r = M.text_block_right(im); r = min(r, int(w * .40)) if r else int(w * .40)
                d.rectangle((0, int(h * .12), r, h), fill=(245, 246, 244)); d.rectangle((0, 0, w, int(h * .14)), fill=(245, 246, 244))
                if st: d.rectangle((0, st - 1, w, h), fill=(245, 246, 244))
            out = remove(im, session=session, post_process_mask=True)
            out = out.crop(out.getbbox())
            if j["op"] == "kitcut": out = M.drop_shelf(out)
            if j.get("green"): out = M.degreen(out)
            out = M.despeckle(out)
            if j.get("patch"): out = M.patch(out, j["patch"])
            out = M.fit(out, 1400); out.save(dst, optimize=True)
        elif j["op"] == "ugc":
            M.fit(M.ugc(im), 1400).save(dst, quality=82, optimize=True, progressive=True)
        elif j["op"] == "box":
            M.fit(M.box(im, j["extra"]), 1400).save(dst, quality=85, optimize=True, progressive=True)
        else:
            M.fit(M._rgb(im), 1600).save(dst, quality=85, optimize=True, progressive=True)
        o = Image.open(dst)
        man[j["name"]] = dict(product=j["key"], use=j["use"], op=j["op"], source=f'{j["base"]}:{j["src"]}', size=list(o.size))
        print(j["name"], o.size)
    mf.write_text(json.dumps(man, indent=1, sort_keys=True))

if __name__ == "__main__":
    only = sys.argv[sys.argv.index("--only") + 1].split(",") if "--only" in sys.argv else None
    run(only)
