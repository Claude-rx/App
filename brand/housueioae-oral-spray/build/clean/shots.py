"""Kie.ai shot list for the v7 store sales pages (7 products, 12 photos each).

Every prompt sent to Kie is assembled here by prompt(slug, key), so the log in art/kie-prompts.json
(generations_v7, written by build/clean/log_kie.py) holds exactly what was generated.

Model (bake-off 2026-12-06, art/kie-prompts.json bakeoff_v7): GPT Image 2.5 Sunburst at 2K, through Kie's
gpt_image_2 tool. Nano Banana 2 (2K) is the fallback when a Sunburst take is rejected.

Shot types
  hero    the product in its real home setting (still life, the real product from the reference)
  inuse   a real person using it (smartphone realism)
  problem the everyday moment that makes someone want it (no product)
  macro   the root problem, close up (no product)
  before  the same spot before (no product); after = an edit of before, same framing
  step1-3 tight hands-in-frame how-to close-ups, one action each
  dream   the outcome: a calm, lived-in moment
  plinth  the product alone on the travertine plinth (same set for all 7, so the store looks like one brand)
  detail  a macro of the product's working part
"""

PHONE = ("Shot on an iPhone 15 Pro main camera (24mm), handheld at eye level, natural available light, slightly imperfect "
         "everyday framing. Natural skin texture with pores and fine lines, realistic hands with five fingers and natural nails, "
         "real fabric wrinkles and lived-in surroundings. True-to-life colors, no beauty retouching, no CGI, no studio look. "
         "No added text, no watermark.")
CLOSE = ("Tight candid close-up shot on an iPhone 15 Pro 2x telephoto, only the hands and the task in frame, natural daylight, "
         "realistic hands with five fingers, natural skin texture and nails, real materials and small real-life imperfections. "
         "True-to-life colors, no CGI, no studio look. No added text, no watermark.")
STILL = ("Shot on a full-frame camera, 50mm lens, f/2.8, soft window daylight from the left, physically correct soft shadows "
         "falling to the right and a dark contact shadow where the product meets the surface. Photorealistic editorial "
         "still-life photography, true-to-life materials and colors, subtle film grain, no CGI look. No added text, no watermark.")
MACRO = ("Shot on a full-frame camera with a 100mm macro lens, f/4, soft natural window light, crisp focus on the detail with a "
         "gentle falloff. Photorealistic, true-to-life textures and colors, subtle grain, no CGI look. No added text, no watermark.")

PLINTH = ("Scene: the product stands alone, facing the camera, on a round travertine stone plinth in front of a seamless warm "
          "cream paper backdrop. A soft shadow of a window frame falls diagonally across the backdrop from the upper left. "
          "Out of focus behind it, a small stoneware vase with a sprig of dried pampas grass. Camera at plinth height, the product "
          "filling about half the frame height.")

CDN = "https://cdn.shopify.com/s/files/1/0849/3832/6232/files/"

PRODUCTS = {
    "lint-filter": {
        "ref": CDN + "clean-02-white.png",
        "kind": "filter",
        "desc": ("a floating laundry lint filter: a pale-pink bumpy ball on a short pink stem at the top, a white plastic ring with "
                 "a pink carrying bar, and a white fine-mesh cone-shaped bag hanging below the ring"),
        "text": "",
        "shots": {
            "hero": ("Scene: the filter lies on its side on top of a neat stack of freshly washed, folded dark-grey and navy T-shirts "
                     "in a woven seagrass laundry basket on a white laundry-room counter: the white ring and pink ball rest on the "
                     "fabric at the left, the mesh cone points to the right and its whole length lies on the folded shirts, which dip "
                     "slightly under its weight. It is lying down, never standing upright on the point of the cone. Beside the basket: "
                     "the open lid of a white top-loading washer, a glass jar of wooden clothespins. Morning light from a window on the "
                     "left. Camera slightly above counter height, the filter in sharp focus in the front third of the frame."),
            "inuse": ("Scene: a candid photo in a small, real home laundry room. A Black woman in her mid-50s with short natural "
                      "grey-streaked hair, reading glasses pushed up on her head and a soft oatmeal cardigan leans over an open "
                      "top-loading washer that is filled with water and dark clothes, and gently sets the filter onto the water "
                      "surface with one hand, looking down at it with a small satisfied smile. A detergent cup on the washer lid, a "
                      "basket of dark laundry on the floor, a small window on the left."),
            "problem": ("Scene: a candid photo in a real apartment laundry nook. A Latino man in his early 30s in a plain white T-shirt "
                        "holds up a freshly washed navy hoodie at arm's length, frowning in disbelief at the white and grey lint specks "
                        "and fuzz all over it. Behind him an open front-loading washer and a laundry basket of dark clothes. No lint filter "
                        "anywhere in the photo."),
            "macro": ("Scene: an extreme close-up of a freshly washed black cotton T-shirt lying flat, covered in tiny white lint "
                      "specks, loose fibres and a few small fuzz balls, the knit texture of the fabric clearly visible. No product in the photo."),
            "before": ("Scene: a pair of freshly washed black leggings and a black long-sleeve top laid flat side by side on a white "
                       "duvet, photographed straight down, covered in many white lint specks, loose fibres and fuzz. Soft daylight. "
                       "No product in the photo."),
            "step1": ("Scene: close-up of two hands holding the filter just above an open top-loading washer drum filled with water "
                      "and dark clothes, about to place it on the water surface; the open washer lid and its printed instruction label "
                      "softly out of focus at the top of the frame."),
            "step2": ("Scene: looking straight down into an open top-loading washer during a cycle: the filter floats on the water among "
                      "swirling dark clothes and a few soap bubbles, the pink ball on top, the mesh cone under the water line."),
            "step3": ("Scene: close-up over a kitchen trash can with the lid open: one hand holds the white ring of the filter while "
                      "the other pinches out a soft grey clump of collected lint from inside the mesh cone; a few strands of grey lint "
                      "on the fingers. A laundry room softly out of focus behind."),
            "dream": ("Scene: a candid photo in a sunlit bedroom. An East Asian man in his early 40s in a grey sweatshirt sits on the "
                      "edge of a neatly made bed folding a clean, fuzz-free black sweater, a small stack of folded dark clothes beside "
                      "him, relaxed half-smile. Afternoon light through sheer curtains on the left. No product in the photo."),
            "detail": ("Scene: a close-up of one hand holding the filter up by its pink carrying bar against soft window light, the "
                       "fingers wrapped around the bar, with a soft grey clump of collected lint and fibres visible inside the fine white "
                       "mesh cone; the pink ball beside the fingers at the top of the frame."),
            # the shared plinth set, with the cone lying down: a cone cannot stand on its point
            "plinth": ("Scene: the filter lies on its side on a round travertine stone plinth in front of a seamless warm cream paper "
                       "backdrop: the white ring and pink ball rest on the stone at the left, the white mesh cone points to the right "
                       "and lies along the plinth top with a soft contact shadow under its whole length. It is lying down, never "
                       "balanced upright on the point of the cone. A soft shadow of a window frame falls diagonally across the backdrop "
                       "from the upper left. Out of focus behind it, a small stoneware vase with a sprig of dried pampas grass. Camera "
                       "slightly above plinth height, the filter filling about two thirds of the frame width."),
        },
    },
    "frog-roller": {
        "ref": CDN + "clean-04-white.png",
        "kind": "roller",
        "desc": ("a frog-shaped manual lint roller: a pale-green cylindrical roller body on a darker green base, two small rounded "
                 "frog-eye bumps with grey centres on top, small clips on the sides, and a dark-green angled handle"),
        "text": "",
        "shots": {
            "hero": ("Scene: the roller lies on the seat cushion of a charcoal-grey fabric sofa, next to a folded oatmeal knit throw and a "
                     "small dog toy, in a warm, lived-in living room. Afternoon light from a window on the left, the sofa's woven fabric "
                     "texture visible. Camera low and close, at cushion height, the roller in sharp focus in the front third."),
            "inuse": ("Scene: a candid photo in a real living room. A white woman in her early 30s with freckles and a messy bun, in "
                      "leggings and a plain heather-grey crewneck sweatshirt with no print, logo or lettering, kneels on the floor and rolls the roller across a charcoal-grey sofa "
                      "cushion covered in light golden dog hair; behind the roller a clean stripe shows on the fabric. A golden retriever "
                      "lies on the rug beside the sofa watching her. She rolls only the sofa, not the dog."),
            "problem": ("Scene: a candid photo at the front door of a real home. A South Asian man in his early 40s in a charcoal wool "
                        "overcoat, car keys in hand, stops and looks down in dismay at his sleeve and the front of the coat, which are "
                        "covered in light cat hair; a fluffy cream cat sits on the hallway floor by his feet. No lint roller anywhere in the photo."),
            "macro": ("Scene: an extreme close-up of a charcoal-grey woven sofa cushion covered in light golden pet hair and a few bits "
                      "of fluff, the weave of the fabric visible between the hairs. No product in the photo."),
            "before": ("Scene: a straight-on photo of the seat cushion of a charcoal-grey fabric sofa covered in light golden dog hair "
                       "and fluff, a folded throw at the far end, soft afternoon light. No product in the photo."),
            "step1": ("Scene: close-up of hands lifting the front edge of a charcoal-grey sofa cushion and gently testing the roller "
                      "on the hidden underside of the cushion fabric."),
            "step2": ("Scene: close-up of one hand rolling the roller lightly across a charcoal-grey sofa cushion covered in light "
                      "golden dog hair, leaving a clean stripe behind it; motion is gentle, no pressing."),
            "step3": ("Scene: close-up over a small kitchen trash can: hands hold the roller with its collection compartment opened "
                      "and tip a soft wad of light golden pet hair and fluff out into the bin."),
            "dream": ("Scene: a candid photo in a warm living room in the evening. A couple in their 60s, a grey-haired white man in a "
                      "flannel shirt and a Black woman with silver locs in a soft sweater, sit close on a clean charcoal-grey sofa "
                      "sharing a laugh over mugs of tea, their golden retriever asleep on a dog bed on the rug. No product in the photo."),
            "detail": ("Scene: a close-up of the roller resting on a wooden side table with its collection compartment opened, a "
                       "neat wad of collected light golden pet hair and fluff visible inside, the green frog-eye bumps in soft focus."),
        },
    },
    "drain-cleaner": {
        "ref": CDN + "clean-05-white.png",
        "kind": "bottle",
        "desc": ("a white cylindrical bottle with a bright blue cap and a wide blue foaming nozzle, and the label reading "
                 "\"FOAMING DRAIN CLEANER\" with a small sink-and-pipe illustration"),
        "text": ", illustration and every word of label text",
        "shots": {
            # hero: the bake-off Sunburst take (bakeoff_v7 b1_sunburst) is used as the hero, so it is not regenerated.
            "inuse": ("Scene: a candid photo at a real kitchen sink. A Black man in his early 40s with a short beard, in a navy T-shirt "
                      "and yellow rubber gloves, holds the bottle upside down with the blue nozzle pressed into the sink drain, and "
                      "a small collar of thick white foam rises around the drain opening. A dish rack, a window above the sink on the "
                      "left, a few plants on the sill."),
            "problem": ("Scene: a candid photo in a real bathroom in the morning. A white woman in her early 30s in a waffle bathrobe, "
                        "toothbrush in hand, leans over the white bathroom sink and wrinkles her nose at a stale smell rising from the "
                        "drain. The basin is empty and dry, with a grey ring of soap scum and toothpaste spots around the dull chrome "
                        "drain. No standing water. No cleaning products anywhere in the photo."),
            "macro": ("Scene: an extreme close-up of a chrome bathroom sink drain with a dull grey film of soap scum, a few hairs and "
                      "dark grime around the drain opening and the stopper. Realistic but not disgusting. No product in the photo."),
            "before": ("Scene: a straight-down photo of a white ceramic bathroom sink basin around the drain: the chrome drain ring is "
                       "dull and spotted, with a grey ring of soap scum, toothpaste spots and dark grime around the opening. Soft daylight. "
                       "No product in the photo."),
            "step1": ("Scene: close-up of two hands pulling on a pair of yellow rubber gloves at a granite kitchen counter beside a "
                      "stainless-steel sink; the bottle stands upright on the counter next to the sink with its front label facing the "
                      "camera, slightly out of focus."),
            "step2": ("Scene: close-up of a hand in a yellow rubber glove holding the bottle completely upside down: the blue cap and "
                      "wide blue foaming nozzle point straight down and press onto a stainless-steel kitchen sink drain, the white bottom "
                      "of the bottle points up, and the label reads upside down because the bottle is inverted. Thick white foam spreads "
                      "out around the drain opening from under the nozzle."),
            "step3": ("Scene: close-up of a stainless-steel kitchen sink: one hand lifts the faucet lever and clear water runs straight "
                      "into the clean chrome drain, the last traces of white foam rinsing away; the bottle stands capped on the granite "
                      "counter at the edge of the frame. No phone, no timer, no clock."),
            "dream": ("Scene: a candid photo in a warm family kitchen in the evening. A Latina mom in her 40s and her teenage son dry the "
                      "last dishes together at a clean, empty sink, laughing at something he said, a dish towel over his shoulder. "
                      "No product in the photo."),
            "detail": ("Scene: a close-up of thick, fine white foam filling and bubbling around a chrome kitchen sink drain, small "
                       "bubbles catching the window light; the blue nozzle of the bottle at the top edge of the frame."),
        },
    },
    "pink-paste": {
        "ref": CDN + "clean-12-white.png",
        "kind": "tub",
        "desc": "a white round tub with a hot-pink lid and pink band, the lid reading \"PINK CLEANING PASTE 100 g\"",
        "text": " and every word of label text",
        "shots": {
            "hero": ("Scene: the tub stands open on a white quartz kitchen counter, its pink lid leaning against it, the pale-pink paste "
                     "visible inside; beside it a yellow-and-green kitchen sponge and a folded grey microfiber cloth. A stainless-steel "
                     "range and a window softly out of focus behind. Camera at counter height, slightly above."),
            # inuse: the bake-off Sunburst take (bakeoff_v7 b2_sunburst) is used, so it is not regenerated.
            "problem": ("Scene: a candid photo in a real kitchen. An Asian-American woman in her early 50s with a short bob and a striped "
                        "apron holds up a stainless-steel saucepan upside down and frowns at its bottom, which is covered in burnt-on brown "
                        "rings and dark stains. No cleaning products anywhere in the photo."),
            "macro": ("Scene: an extreme close-up of the bottom of a stainless-steel saucepan with burnt-on brown and black rings, "
                      "rainbow heat marks and baked-on spots. No product in the photo."),
            "before": ("Scene: a straight-on close photo of one burner area of a stainless-steel gas stovetop with a ring of burnt-on "
                       "brown grease and dark baked-on spots around the burner base, the black grate lifted off. Soft daylight. "
                       "No product in the photo."),
            "step1": ("Scene: close-up of a hand dabbing a small amount of pale-pink paste with the corner of a damp sponge onto a "
                      "small hidden spot on the inside rim of a stainless-steel pan, to patch-test it."),
            "step2": ("Scene: close-up of a damp yellow-and-green sponge scooping a small amount of pale-pink paste from the open tub "
                      "held in the other hand."),
            "step3": ("Scene: close-up of a hand wiping a stainless-steel stovetop with a damp grey microfiber cloth, lifting away "
                      "the last pale-pink residue and leaving a clean, shiny surface."),
            "dream": ("Scene: a candid photo in a bright, tidy kitchen on a Sunday morning. A man in his 30s with curly hair in a white "
                      "T-shirt pours coffee from a pour-over into a mug, relaxed, the clean stainless stovetop and counters behind him. "
                      "No product in the photo."),
            "detail": ("Scene: a macro close-up of a damp yellow sponge corner loaded with smooth pale-pink paste, a few tiny bubbles "
                       "in the paste, the open tub out of focus behind."),
        },
    },
    "dino-freshener": {
        "ref": CDN + "clean-18-white.png",
        "kind": "container",
        "desc": ("a pink dinosaur-shaped container: a glossy pink dome-shaped body with a smiling closed-eye cartoon face and blush "
                 "marks, a small spike on top of the head, a hot-pink cord loop on top, a lighter pink belly and two little clawed "
                 "feet printed on the front"),
        "text": " and its printed face and feet",
        "shots": {
            "hero": ("Scene: the dinosaur container stands on a white floating shelf above a toilet in a bright, clean small bathroom, "
                     "next to a stack of rolled peach and white hand towels and a small trailing pothos plant; white tile, soft morning "
                     "light from a window on the left. Camera at shelf height."),
            "inuse": ("Scene: a candid photo in a real home bathroom. A Latina woman in her mid-30s with long dark hair in a claw clip, "
                      "in a sage-green T-shirt, has lifted the white ceramic lid off the toilet tank and leans it against the wall, and "
                      "holds the dinosaur container by its pink cord loop, lowering it into the clear water of the tank and looking down "
                      "to set it clear of the flush valve and the float; her other hand rests on the edge of the tank. No paper, card "
                      "or leaflet in the photo."),
            "problem": ("Scene: a candid photo in a small home bathroom just before guests arrive. A white man in his early 50s in a "
                        "button-down shirt, the doorbell clearly just rung, opens the bathroom window with one hand and waves the air "
                        "with the other, wrinkling his nose. No cleaning products anywhere in the photo."),
            "macro": ("Scene: a close-up looking down into an open, clean white toilet tank: clear water, the flush valve, the fill "
                      "valve and the float, with the tank lid set aside. No product in the photo."),
            "before": ("Scene: a candid photo of a small home bathroom on a busy evening: a crumpled towel on the floor, the window "
                       "closed and fogged, a woman's hand hurriedly pressing an aerosol can toward the toilet. No dinosaur in the photo."),
            "step1": ("Scene: close-up of two hands lifting the white ceramic lid off a toilet tank and setting it down on a folded "
                      "towel on the bathroom floor; the dinosaur container waits on the closed toilet seat lid beside the tank. Only "
                      "one dinosaur container in the photo. No paper, card or leaflet."),
            "step2": ("Scene: close-up of a hand lowering the dinosaur container by its pink cord loop into the clear water of an open "
                      "white toilet tank, clear of the flush valve and the float."),
            "step3": ("Scene: close-up looking down into an open white toilet tank: the dinosaur container rests upright in the clear "
                      "water in a back corner, clear of the flush valve and the float, while two hands bring the white ceramic lid down "
                      "to close the tank. Only one dinosaur container in the photo, and it is inside the tank."),
            "dream": ("Scene: a candid photo at a relaxed dinner at home: four friends in their 30s and 40s laugh around a wooden table "
                      "with pasta and wine glasses, warm evening light, one guest getting up from the table, everyone at ease. "
                      "No product in the photo."),
            "detail": ("Scene: a close-up of the dinosaur container's smiling face and pink cord loop on a white tiled shelf, soft window "
                       "light, a peach rolled towel out of focus behind."),
        },
    },
    "wall-mold": {
        "ref": CDN + "clean-20-white.png",
        "kind": "bottle",
        "desc": ("a white plastic trigger spray bottle with a white trigger sprayer and a white label reading \"WALL MOLD\" and "
                 "\"STAIN REMOVER\" in dark-blue and blue letters, a small photo of a stained wall corner, a blue band and \"500 ml\""),
        "text": ", label photo and every word of label text",
        "shots": {
            "hero": ("Scene: the bottle stands on a white-painted bathroom windowsill beside a small potted fern and a folded white "
                     "hand towel, the window slightly open behind it, soft morning light from the left, a white-tiled wall. Camera at "
                     "sill height."),
            "inuse": ("Scene: a candid photo in a real bathroom with the window wide open. A Black woman in her early 40s with her hair "
                      "wrapped in a scarf, wearing clear safety goggles, a white disposable N95-style mask over her nose and mouth and long "
                      "yellow rubber gloves, holds the bottle about 20 cm "
                      "from a patch of black mold staining in the upper corner of a white-painted wall beside the window, spraying a "
                      "light mist; an old cotton cloth in her other hand."),
            "problem": ("Scene: a candid photo in a real bathroom. An East Asian man in his early 30s in a hoodie stands under the shower "
                        "light, looking up with concern at black mold spots spreading across the white-painted ceiling corner above the "
                        "shower, water droplets on the tile. No cleaning products anywhere in the photo."),
            "macro": ("Scene: an extreme close-up of black and grey mold spots on a white-painted wall beside a window frame, with tiny "
                      "condensation droplets on the frame and a slightly bubbled patch of paint. No product in the photo."),
            "before": ("Scene: a straight-on photo of the upper corner of a white-painted bathroom wall beside a window frame, with "
                       "clusters of black mold staining spreading from the corner, soft daylight. No product in the photo."),
            "step1": ("Scene: close-up of a hand in a yellow rubber glove testing a single light spray from the bottle on a small "
                      "hidden spot low on a white-painted wall behind a door, the bathroom window open in the background."),
            "step2": ("Scene: close-up of a hand in a yellow rubber glove holding the bottle about 20 cm from black mold staining in the "
                      "corner of a white-painted wall, a fine mist leaving the nozzle."),
            "step3": ("Scene: close-up of a hand in a yellow rubber glove wiping a white-painted wall corner with a damp white cloth, "
                      "the stain area now much lighter, and the window beside it propped open."),
            "dream": ("Scene: a candid photo in a bright, airy bedroom in the morning: a woman in her 60s with short silver hair reads in "
                      "an armchair by an open window, a mug of tea beside her, clean white walls, a light breeze in the curtain. "
                      "No product in the photo."),
            "detail": ("Scene: a close-up of the bottle's white trigger sprayer and nozzle releasing a fine mist into soft side light, "
                       "the top of the label visible below."),
        },
    },
    "fabric-mildew": {
        "ref": CDN + "clean-22-white.png",
        "kind": "bottle",
        "desc": ("a white spray bottle with a white trigger and an orange-and-blue sprayer head, and a label with a blue wave band "
                 "reading \"WHITE FABRIC MILDEW STAIN SPRAY\", an illustration of two white shirts in water splashes, and \"300 ml\""),
        "text": ", label illustration and every word of label text",
        "shots": {
            "hero": ("Scene: the bottle stands on a light-oak laundry-room shelf beside a neat stack of folded white towels and a "
                     "glass jar of wooden clothespins, a white front-loading washer softly out of focus below, morning light from the left."),
            "inuse": ("Scene: a candid photo in a real home laundry room. A white man in his early 30s with a short beard, in a grey "
                      "T-shirt and blue nitrile gloves, sprays a light mist onto grey-black mildew spots on the collar of a white "
                      "cotton button-down shirt laid flat on top of the washer, concentrating."),
            "problem": ("Scene: a candid photo in a real laundry room. A South Asian woman in her early 40s in a mustard cardigan pulls a "
                        "damp, forgotten white bath towel out of a front-loading washer and holds it up, grimacing at a patch of small "
                        "grey-black mildew spots on it. No cleaning products anywhere in the photo."),
            "macro": ("Scene: an extreme close-up of white cotton fabric with clusters of small grey-black mildew spots, the cotton "
                      "weave visible. No product in the photo."),
            "before": ("Scene: a straight-down photo of the collar and shoulder of a white cotton button-down shirt laid flat on a "
                       "white laundry counter, with clusters of small grey-black mildew spots on the collar and shoulder, soft daylight. "
                       "No product in the photo."),
            "step1": ("Scene: close-up of hands turning out the inside care label of a white cotton shirt to read the care symbols, "
                      "the white shirt filling the frame."),
            "step2": ("Scene: close-up of a gloved hand spraying a light mist from the bottle onto small grey-black mildew spots on the "
                      "collar of a white cotton shirt laid flat."),
            "step3": ("Scene: close-up of two hands placing a white cotton shirt into the drum of an open front-loading washer."),
            "dream": ("Scene: a candid photo in a sunny backyard: a mother in her 30s and her young daughter hang crisp white sheets "
                      "and white shirts on a clothesline, the sheets glowing in the sun, both laughing. No product in the photo."),
            "detail": ("Scene: a close-up of the bottle's orange-and-blue sprayer head and the top of the label, a fine mist leaving the "
                       "nozzle in soft side light, a white shirt out of focus behind."),
        },
    },
}

# "after" is an edit of the "before" take: same framing, one change.
AFTER = {
    "lint-filter": "the black leggings and the black top now have far fewer lint specks and loose fibres: just a couple of tiny specks remain, the black fabric looks clean and dark",
    "frog-roller": "the sofa cushion is now clean: the dog hair and fluff are gone and the charcoal weave looks even, with only a stray hair or two left near the seam",
    "drain-cleaner": "the drain area is now clean: the grey scum ring and grime are gone and the chrome drain ring is brighter, with a few clear water droplets",
    "pink-paste": "the burnt-on grease ring is now gone and the steel around the burner is clean and shiny, with faint realistic micro-scratches and a little water streaking",
    "wall-mold": "the black mold staining is now much lighter, only a faint grey shadow left in the very corner, the paint looks clean",
    "dino-freshener": "the hand and the aerosol can are gone, the crumpled towel is picked up off the floor and hangs folded on the towel rail, the window is open a crack and no longer fogged, and calm morning light comes in",
    "fabric-mildew": "the grey-black mildew spots are now gone from the collar and shoulder, the cotton looks clean and white, still with natural creases",
}
AFTER_PEOPLE = {}  # every pair is now a same-frame edit (the dinosaur pair was a separate photo in take 1 planning)


def master(p):
    return (f"Use the product in the reference image exactly as it is: {p['desc']}. Reproduce its shape, colors, proportions"
            f"{p['text']} exactly as in the reference; do not redesign, restyle, translate or misspell anything, and do not add "
            f"any other {p['kind']}, brand or product.")


STYLE = {"hero": STILL, "inuse": PHONE, "problem": PHONE, "macro": MACRO, "before": PHONE, "step1": CLOSE, "step2": CLOSE,
         "step3": CLOSE, "dream": PHONE, "plinth": STILL, "detail": MACRO}
USES_PRODUCT = {"hero", "inuse", "step1", "step2", "step3", "plinth", "detail"}
ASPECT = {"hero": "1:1", "plinth": "1:1"}  # everything else 3:4


def prompt(slug, key):
    p = PRODUCTS[slug]
    if key == "after":
        if slug in AFTER_PEOPLE:
            return AFTER_PEOPLE[slug] + " " + PHONE
        return ("Edit the reference photo. Keep everything exactly the same: the same framing, camera angle, light, surface, "
                f"surroundings and objects. Change only one thing: {AFTER[slug]}. Keep it realistic, not retouched or brand new. "
                "No added text, no watermark.")
    scene = p["shots"].get("plinth", PLINTH) if key == "plinth" else p["shots"][key]
    body = scene + "\n\n" + STYLE[key]
    return (master(p) + "\n\n" + body) if key in USES_PRODUCT else body


def plan():
    """(slug, key, aspect, refs) for every shot to generate; refs for 'after' is filled in from the before take."""
    out = []
    for slug, p in PRODUCTS.items():
        for key in ["hero", "inuse", "problem", "macro", "before", "after", "step1", "step2", "step3", "dream", "plinth", "detail"]:
            if key != "after" and key != "plinth" and key not in p["shots"]:
                continue  # taken from the bake-off
            refs = [p["ref"]] if key in USES_PRODUCT else []
            out.append((slug, key, ASPECT.get(key, "3:4"), refs))
    return out


if __name__ == "__main__":
    import sys
    if len(sys.argv) == 3:
        print(prompt(sys.argv[1], sys.argv[2]))
    else:
        for row in plan():
            print(*row[:3], len(prompt(row[0], row[1])))
