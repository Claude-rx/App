#!/usr/bin/env python3
"""Build the dog and the cat Mist Gun sales pages from the combined page (D-85).

Source:  theme/templates/product.mist-gun.json  (the 20-section dog + cat page, ?view=mist-gun)
Writes:  theme/templates/product.dog-odor-spray.json   (listing gailc-dog-odor-spray)
         theme/templates/product.cat-odor-spray.json   (listing gailc-refillable-pet-odor-sprayer)

The two listings already use these template suffixes, so the new pages go live only when the theme that
holds them is published (gate 1). No listing changes, no price changes.

Every override below is copy only. Facts stay the facts of the combined page (formula, 150 mL, the lab line,
the Promise terms, shipping). Quotes are verbatim from products/_reviews/reviews.json or the review master
used on the combined page. The cat page keeps the essential-oil care line and the Z-6 open point.

Also fixes the combined page: no promise of a refill plan in body copy (plans do not exist yet, Z-42).
FAQ items about a subscription carry only_with_plans, so they show only once the listing has a plan.

Run:  python3 scripts/build_odor_pet_pages.py
"""
import copy
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
TPL = ROOT / 'theme' / 'templates'
SRC = TPL / 'product.mist-gun.json'

CARE_ALL = ('<p>Mist surfaces, not pets. Keep pets away until the area is dry. The Reed refill contains essential oils '
            '(eucalyptus, clove leaf, lemon, tea tree, mugwort). Many cats are sensitive to them, so keep your cat out of '
            'the room until it is dry and ask your vet if you are unsure. Store refills upright, away from sunlight and out '
            'of reach of children and pets. Not intended to diagnose, treat, cure or prevent any disease. Ask your '
            'veterinarian about health concerns.</p>')
CARE_DOG = ('<p>Mist surfaces, not pets. Keep pets away until the area is dry. The Reed refill contains essential oils '
            '(eucalyptus, clove leaf, lemon, tea tree, mugwort). If a cat shares your home, keep it out of the room until '
            'the area is dry. Store refills upright, away from sunlight and out of reach of children and pets. Not intended '
            'to diagnose, treat, cure or prevent any disease. Ask your veterinarian about health concerns.</p>')

BODY_OFFER = ('<p>Start with the kit. When the bottles run low, add a three-pack of refills and keep the same gun. '
              'The price you see is the price you pay, with no made-up discount.</p>')
QA_STOP = {'type': 'qa', 'settings': {
    'q': 'Can I stop the subscription?',
    'a': '<p>Yes. Skip, pause or cancel from your account before the next delivery ships.</p>',
    'only_with_plans': True}}


def load():
    return json.loads(SRC.read_text())


def blocks(sec, items, prefix):
    """Replace a section's blocks with an ordered list of (type, settings)."""
    sec['blocks'] = {}
    order = []
    for i, (btype, st) in enumerate(items, 1):
        key = f'{prefix}-{i}'
        sec['blocks'][key] = {'type': btype, 'settings': st}
        order.append(key)
    sec['block_order'] = order


def points(sec, pts):
    blocks(sec, [('point', {'icon': ic, 'title': t, 'text': x}) for ic, t, x in pts], 'point')


def photos(sec, pics):
    blocks(sec, [('photo', {'cut': c, 'alt': a}) for c, a in pics], 'photo')


def faq(sec, qas):
    items = []
    for qa in qas:
        st = {'q': qa[0], 'a': qa[1]}
        if len(qa) > 2 and qa[2]:
            st['todo'] = qa[2]
        items.append(('qa', st))
    items.append(('qa', copy.deepcopy(QA_STOP['settings'])))
    blocks(sec, items, 'qa')


def fix_combined(j):
    """The combined page: neutral offer copy, refill rhythm without a plan, subscription FAQ gated."""
    s = j['sections']
    s['sp16']['settings']['body'] = BODY_OFFER
    for b in s['sp19']['blocks'].values():
        st = b['settings']
        if st.get('q') == 'How long does a bottle last?':
            st['a'] = ('<p>Each refill holds 150 mL. A litter corner takes a few presses; a whole dog bed takes more. '
                       'Most owners learn their rhythm in the first week, and a three-pack of refills keeps you covered.</p>')
        if st.get('q') == 'Can I stop the subscription?':
            st['only_with_plans'] = True
        if st.get('q') == 'I have a dog and a cat. Do I need two products?':
            st['a'] = ('<p>No. One Mist Gun and one Reed refill cover the dog\'s spots and the cat\'s spots: the dog bed, '
                       'the litter corner, rugs, the sofa and hard floors. Keep pets away until the area is dry, and keep cats '
                       'out of the room until it is dry. Only one pet? See the <a href="/products/gailc-dog-odor-spray">dog '
                       'page</a> or the <a href="/products/gailc-refillable-pet-odor-sprayer">cat page</a>.</p>')
    return j


def common(j, offer_name):
    """Shared by both pet pages."""
    s = j['sections']
    s['sp16']['settings']['body'] = BODY_OFFER
    s['sp16']['settings']['offer_name'] = offer_name
    s['sp16']['settings']['heading'] = offer_name
    return j


def dog(base):
    j = common(copy.deepcopy(base), 'The Dog Home Mist Kit')
    s = j['sections']
    m = s['main']['settings']
    m.update({
        'headline': 'The dog keeps the sofa. The smell doesn\'t.',
        'display_name': 'GAILC Mist Gun for Dogs',
        'pet_label': 'For dog homes',
        'cta_label': 'Get the Mist Gun',
        'subhead': ('A powered Mist Gun for the dog bed, the crate, the pad corner and the rug. A fine probiotic mist '
                    'breaks down the residue dog smell comes from. Light scent, no heavy perfume.'),
        'summary': ('You love having the dog on the sofa. You don\'t love the smell that meets you at the door, or the '
                    'half-second pause when a friend walks in. The GAILC Mist Gun is a rechargeable mist sprayer with a '
                    'refill made of two probiotics and protease, an enzyme that breaks down protein residue. Point it at the '
                    'dog bed, the crate, the pad corner or the rug, press, and a fine mist covers the whole spot without '
                    'soaking it.'),
        'benefits': ('Made for the dog\'s spots: bed, crate, pad corner, rug and car seat\n'
                     'A fine powered mist covers a whole dog bed, no puddles\n'
                     'Two probiotics and protease break down protein residue, where dog smell starts\n'
                     'Light Reed scent, no heavy perfume. Refill the bottle, keep the gun'),
        'gallery': '\n'.join(['g-mg-ai-dogbed', 'g-odor-cut-gun-refills', 'g-odor-ugc-dog-2', 'g-odor-ugc-dog-3',
                              'g-mg-ai-sofa', 'g-odor-ugc-dog-1', 'g-mg-cut-gun', 'g-odor-cut-refills']),
        'safety': ('Mist surfaces, not pets. Keep pets away until the area is dry. The Reed refill contains essential oils, '
                   'so if a cat shares your home, keep it out of the room until the area is dry.'),
    })

    st = s['sp06']['settings']
    st.update({
        'heading': 'You stopped smelling the dog. Your guests didn\'t.',
        'lead': 'Every dog home has a smell its owner can\'t notice any more.',
        'body': ('<p>You wash the bed. You open windows. You light a candle before people come over. Then a friend steps '
                 'inside, pauses for half a second, and you know.</p><p>It is never one place. It is the dog bed, the crate, '
                 'the pad corner, the rug by the back door and the end of the sofa your dog has claimed. As one owner '
                 'wrote: "My dog uses the bathroom as his toilet; even after rinsing there\'s still a smell."</p>'),
    })
    points(s['sp06'], [
        ('dog', 'The bed and the crate', 'Where your dog sleeps, the smell settles.'),
        ('droplets', 'The pad corner', 'A few drops always land past the pad.'),
        ('home', 'The sofa and the rug', 'Paws, fur and the spot they love.'),
    ])

    st = s['sp07']['settings']
    st.update({
        'heading': 'Dog smell lives in residue you can\'t see',
        'lead': 'It is not in the air. It comes from what is left in the bed, the rug and the grout.',
        'body': ('<p>A few drops of urine soak past the pad. Paws, fur and saliva leave protein on bedding and fabric. '
                 'As that residue sits, it gives off ammonia, the sharp note you smell when you walk in.</p><p>Fragrance '
                 'sprays add a perfume on top and the residue stays. A trigger bottle wets one patch and misses the rest '
                 'of the bed. Washing the bed works until your dog lies on it again. So the smell comes back, usually by '
                 'the evening.</p>'),
    })

    s['sp08']['settings']['body'] = (
        '<p><strong>The mist covers.</strong> The powered head turns the refill into a fine, even mist. One press covers '
        'a whole dog bed or the floor around the pad lightly, without puddles or a soaked patch.</p><p><strong>The '
        'enzyme works.</strong> Each Reed refill holds two probiotics and protease, an enzyme that breaks down protein '
        'residue. Breaking down the residue is what neutralizes odor at the source, instead of covering it with '
        'perfume.</p>')

    for b in s['sp09']['blocks'].values():
        if b['settings'].get('label') == 'One tool for the dog\'s and the cat\'s spots':
            b['settings']['label'] = 'One tool for the bed, the crate, the rug and the car'
        if b['settings'].get('label') == 'Covers a whole bed or rug lightly':
            b['settings']['label'] = 'Covers a whole dog bed or rug lightly'
    s['sp09']['settings']['lead'] = 'Most dog homes have tried all three. Here is why the smell comes back.'

    st = s['sp10']['settings']
    st.update({'asset': 'g-odor-ugc-dog-3.webp',
               'alt': 'A buyer mists the floor beside a small dog on its bed, a refill fitted to the Mist Gun'})
    for b in s['sp10']['blocks'].values():
        if b['settings'].get('title') == 'Dog spots and cat spots':
            b['settings'].update({'title': 'Bed, crate, pad, rug', 'text': 'Every dog spot, one gun.'})

    s['sp11']['settings'].update({
        'before': ('You sniff the dog bed before a friend arrives\n'
                   'A candle, a plug-in and the windows open\n'
                   'The bed in the wash again, the smell back by bedtime\n'
                   'A trigger bottle, a sore finger, a wet patch'),
        'after': ('Ten seconds on the dog bed and the pad corner\n'
                  'A fine mist, then let it dry\n'
                  'A light scent, nothing heavy\n'
                  'You open the door without thinking about it'),
    })

    st = s['sp13']['settings']
    st.update({
        'heading': 'Let the dog have the sofa. Keep the home that smells like home.',
        'body': ('<p>The dog is asleep on the rug and nobody pauses on the way in. You did a ten-second round with the '
                 'Mist Gun after dinner: the dog bed, the pad corner, the end of the sofa. That is the whole routine. As one '
                 'buyer wrote: "Friends who visit can\'t smell the dog anymore."</p>'),
    })

    st = s['sp14']['settings']
    st.update({'care': CARE_DOG, 'asset': 'g-odor-ugc-dog-6.webp',
               'alt': 'A buyer holds the Mist Gun with a Reed refill fitted', 'dramatization': False,
               'caption': 'Buyer photo · Tmall, China'})
    st.pop('todo', None)
    st.pop('todo_kind', None)
    blocks(s['sp14'], [
        ('step', {'title': 'Charge it, then twist on a refill',
                  'text': 'Charge fully before the first use; the bottle should sit snugly with the tube inside.',
                  'todo': 'charge time and cable'}),
        ('step', {'title': 'Dog beds, crate pads and blankets',
                  'text': 'Mist the spot and leave it for an hour, then air-dry or wash as usual. Wash white fabrics after misting.'}),
        ('step', {'title': 'The pad corner and hard floors',
                  'text': 'Mist 3 to 5 times around the area, then wipe hard floors with a damp cloth after 1 to 2 minutes.'}),
        ('step', {'title': 'Rugs, carpet and the car seat',
                  'text': 'Mist lightly, wait about 2 minutes, then blot. Repeat if needed and let it air-dry. Test a hidden spot first.'}),
        ('step', {'title': 'Set it down standing up',
                  'text': 'Always stand the gun upright when you put it down, so the refill can\'t leak.'}),
    ], 'step')

    s['sp16']['settings']['lead'] = 'Everything you need for the bed, the crate and the pad corner, in one box.'
    for b in s['sp16']['blocks'].values():
        if b['settings'].get('title') == 'The where-to-mist guide':
            b['settings']['text'] = 'Dog bed, crate, pad corner, rug and hard floors, step by step.'

    s['sp18']['settings'].update({
        'heading': 'What dog owners say',
        'text': ('Real buyers of the Mist Gun and its refills, in their own words. Each review shows where it came from '
                 'and when it was written. The source has no star ratings, so we show none.'),
        'products': ['gailc-dog-odor-spray', 'gailc-pet-odor-mist-sprayer'],
    })

    s['sp18p']['settings']['heading'] = 'From dog homes'
    photos(s['sp18p'], [
        ('g-odor-ugc-dog-2', 'A corgi on its dog bed with the Mist Gun beside it'),
        ('g-odor-ugc-dog-3', 'A buyer mists the floor beside a small dog on its bed'),
        ('g-odor-ugc-dog-1', 'A white poodle on its bed next to the Mist Gun'),
        ('g-odor-ugc-dog-6', 'A buyer holds the Mist Gun with a refill fitted'),
        ('g-odor-ugc-dog-7', 'A curly dog sitting on a rug'),
        ('g-odor-ugc-dog-4', 'A white poodle sitting on a sofa'),
        ('g-odor-ugc-dog-5', 'Two small dogs asleep in a pen with a pee pad'),
        ('g-odor-ugc-home-3', 'The Mist Gun and refill bottles on a table'),
        ('g-odor-ugc-home-2', 'The Mist Gun beside a refill bottle on a counter'),
        ('g-odor-ugc-home-1', 'Close-up of the Mist Gun next to a refill bottle'),
    ])

    faq(s['sp19'], [
        ('Will it work on the pad corner and the crate?',
         '<p>Yes. Mist 3 to 5 times around the pad area or over the crate pad, then wipe hard floors with a damp cloth '
         'after 1 to 2 minutes. Keep your dog away until the area is dry.</p>'),
        ('Is it just an air freshener?',
         '<p>No. Air fresheners add perfume to the air. The Reed refill goes onto the surface, where two probiotics and '
         'protease break down protein residue, which neutralizes odor at the source. The scent is light.</p>'),
        ('Can I use it around my dog?',
         '<p>Mist surfaces, never your dog. Keep your dog away until the area is dry, then let them back in. The scent '
         'is light. If you are unsure about anything, ask your vet.</p>'),
        ('Do I spray it on my dog?',
         '<p>No. Mist surfaces, not pets. It is not a coat spray. Keep pets away until the area is dry.</p>'),
        ('I also have a cat. Can I use it on the litter corner?',
         '<p>Yes, the same gun and refill cover the litter corner. The Reed refill contains essential oils (eucalyptus, '
         'clove leaf, lemon, tea tree, mugwort), and many cats are sensitive to them, so keep your cat out of the room '
         'until the area is dry. The <a href="/products/gailc-refillable-pet-odor-sprayer">cat page</a> has the '
         'litter-corner routine.</p>', 'Z-6 decision on cat use'),
        ('Will it leak?',
         '<p>Stand the gun upright whenever you put it down; laid on its side, the refill can leak. Twist the bottle on '
         'snugly with the tube inside. If a fully charged gun sputters or drips, email us with your order number.</p>'),
        ('How long does a bottle last?',
         '<p>Each refill holds 150 mL. The pad corner takes a few presses; a whole dog bed takes more. Most owners learn '
         'their rhythm in the first week, and a three-pack of refills keeps you covered.</p>',
         'presses per bottle, measured on a real unit'),
        ('How do I charge it?', '<p>Charge it fully before the first use with the cable in the box.</p>',
         'charging cable, charge time and runtime'),
        ('What if it does not work in my home?',
         '<p>Then you should not pay for it. Email support@gailcpet.com within 30 days of delivery and we refund you. '
         'No need to send it back. A person reads every message.</p>'),
        ('Where do the reviews come from?',
         '<p>They are real reviews from buyers on GAILC\'s own Tmall and 1688 stores in China, translated into English. '
         'Each one shows its source and date. The source has no star ratings, so we show none.</p>'),
    ])
    return j


def cat(base):
    j = common(copy.deepcopy(base), 'The Cat Home Mist Kit')
    s = j['sections']
    m = s['main']['settings']
    m.update({
        'headline': 'The litter box stays. The smell doesn\'t have to.',
        'display_name': 'GAILC Mist Gun for Cats',
        'pet_label': 'For cat homes',
        'cta_label': 'Get the Mist Gun',
        'subhead': ('A powered Mist Gun for the litter corner, the rug and the cat bed. A fine probiotic mist breaks down '
                    'the residue litter smell comes from. Light scent, no heavy perfume.'),
        'summary': ('You love the cat. You don\'t love walking past the litter corner, or the moment a guest notices it '
                    'before you do. The GAILC Mist Gun is a rechargeable mist sprayer with a refill made of two probiotics '
                    'and protease, an enzyme that breaks down protein residue. Mist the floor around the litter box, the rug '
                    'or the cat bed, press, and a fine mist covers the spot without soaking it. Mist surfaces, never your '
                    'cat, and keep your cat out of the room until it is dry.'),
        'benefits': ('Made for the cat\'s spots: litter corner, mat, rug, cat bed and floor drain\n'
                     'A fine powered mist covers the floor around the box, no puddles\n'
                     'Two probiotics and protease break down protein residue, where litter smell starts\n'
                     'Light Reed scent, no heavy perfume. Refill the bottle, keep the gun'),
        'gallery': '\n'.join(['g-mg-ai-litter', 'g-odor-cut-gun-refills', 'g-odor-ugc-cat-6', 'g-odor-ugc-cat-8',
                              'g-odor-ugc-cat-4', 'g-odor-ugc-cat-7', 'g-mg-cut-gun', 'g-odor-cut-refills']),
        'safety': ('Mist surfaces, not pets. Keep pets away until the area is dry. The Reed refill contains essential oils, '
                   'so keep your cat out of the room until it is dry.'),
    })

    st = s['sp06']['settings']
    st.update({
        'heading': 'You stopped smelling the litter box. Your guests didn\'t.',
        'lead': 'Every cat home has a corner its owner can\'t smell any more.',
        'body': ('<p>You scoop every day. You change the litter, open a window and light a candle before people come over. '
                 'Then a friend steps inside, pauses for half a second, and you know.</p><p>It is never only the box. It is '
                 'the floor around it, the mat, the rug the cat chose instead, the floor drain and the cat bed. As one owner '
                 'wrote: "My cat likes peeing near the floor drain."</p>'),
        'asset': 'g-odor-ugc-cat-5.webp',
        'alt': 'A cat sits in its covered litter box on a tiled floor',
    })
    points(s['sp06'], [
        ('cat', 'The litter corner', 'The floor and the mat around the box.'),
        ('droplets', 'The rug they picked', 'An accident soaks in and stays.'),
        ('home', 'The cat bed and the drain', 'Where they sleep and where they sneak off to.'),
    ])

    st = s['sp07']['settings']
    st.update({
        'heading': 'Litter smell lives in residue you can\'t see',
        'lead': 'It is not in the box alone. It comes from what is left on the floor, the mat and the rug.',
        'body': ('<p>Litter scatters, paws track it out and a few drops land outside the box. Urine leaves residue in grout, '
                 'mats and rug fibres. As that residue sits, it gives off ammonia, the sharp note you smell when you walk '
                 'past the corner.</p><p>Scented litter and plug-ins add a perfume on top and the residue stays. A trigger '
                 'bottle wets one patch of floor and misses the rest. So the smell comes back, usually by the evening.</p>'),
        'asset': 'g-odor-ugc-home-4.webp',
        'alt': 'A buyer points the Mist Gun at a litter tray in a dim room, the nozzle light on',
        'caption': 'Buyer photo · Tmall, China',
        'dramatization': False,
        'ratio': '3 / 4',
    })
    points(s['sp07'], [
        ('check-circle', 'Litter scatters', 'Onto the floor and the mat.'),
        ('check-circle', 'It gives off ammonia', 'The sharp smell by the box.'),
        ('check-circle', 'Perfume sits on top', 'The residue stays underneath.'),
        ('check-circle', 'One wet patch', 'The rest of the floor gets missed.'),
    ])

    s['sp08']['settings']['body'] = (
        '<p><strong>The mist covers.</strong> The powered head turns the refill into a fine, even mist. One press covers '
        'the floor around a litter box or a whole cat bed lightly, without puddles or a soaked patch.</p><p><strong>The '
        'enzyme works.</strong> Each Reed refill holds two probiotics and protease, an enzyme that breaks down protein '
        'residue. Breaking down the residue is what neutralizes odor at the source, instead of covering it with '
        'perfume.</p>')

    s['sp09']['settings'].update({'col1': 'Scented litter and plug-ins',
                                  'lead': 'Most cat homes have tried all three. Here is why the smell comes back.'})
    for b in s['sp09']['blocks'].values():
        st = b['settings']
        if st.get('label') == 'One tool for the dog\'s and the cat\'s spots':
            st.update({'label': 'Works off the box too: rug, bed, floor drain', 'c1': 'no', 'c1_note': 'box or air only'})
        if st.get('label') == 'Covers a whole bed or rug lightly':
            st['label'] = 'Covers the floor around the box lightly'

    for b in s['sp10']['blocks'].values():
        if b['settings'].get('title') == 'Dog spots and cat spots':
            b['settings'].update({'title': 'Litter corner, rug, bed', 'text': 'Every cat spot, one gun.'})

    s['sp11']['settings'].update({
        'before': ('You hold your breath walking past the litter corner\n'
                   'Scented litter, a plug-in and the window open\n'
                   'A trigger bottle, a sore finger, a wet patch\n'
                   'The smell is back by bedtime'),
        'after': ('Ten seconds on the floor around the box\n'
                  'A fine mist, then keep the cat out until it is dry\n'
                  'A light scent, nothing heavy\n'
                  'You open the door without thinking about it'),
    })

    s['sp13']['settings'].update({
        'heading': 'Keep the cat close. Keep the home that smells like home.',
        'body': ('<p>The cat has the armrest and nobody pauses on the way in. You did a ten-second round with the Mist Gun '
                 'after scooping: the floor around the box, the mat, the rug by the window. That is the whole routine. As '
                 'one buyer wrote: "After spraying, the litter box smell clears quickly — not a harsh fragrance, a very '
                 'light freshness."</p>'),
    })

    st = s['sp14']['settings']
    st.update({'care': CARE_ALL, 'asset': 'g-odor-ugc-cat-7.webp',
               'alt': 'A buyer mists the edge of a litter tray with the Mist Gun', 'dramatization': False,
               'caption': 'Buyer photo · Tmall, China'})
    blocks(s['sp14'], [
        ('step', {'title': 'Charge it, then twist on a refill',
                  'text': 'Charge fully before the first use; the bottle should sit snugly with the tube inside.',
                  'todo': 'charge time and cable'}),
        ('step', {'title': 'The litter corner',
                  'text': 'Take the cat out of the room. Mist 3 to 5 times over the floor and mat around the box, then wipe hard floors with a damp cloth after 1 to 2 minutes.'}),
        ('step', {'title': 'The cat bed and blankets',
                  'text': 'Mist the spot and leave it for an hour, then air-dry or wash as usual. Wash white fabrics after misting.'}),
        ('step', {'title': 'Rugs and carpet',
                  'text': 'Mist lightly, wait about 2 minutes, then blot. Repeat if needed and let it air-dry. Test a hidden spot first.'}),
        ('step', {'title': 'Let it dry, then open the door',
                  'text': 'Keep the cat out until every misted spot is dry. Stand the gun upright when you put it down, so the refill can\'t leak.'}),
    ], 'step')

    s['sp16']['settings']['lead'] = 'Everything you need for the litter corner, the rug and the cat bed, in one box.'
    for b in s['sp16']['blocks'].values():
        if b['settings'].get('title') == 'The where-to-mist guide':
            b['settings']['text'] = 'Litter corner, mat, rug, cat bed and hard floors, step by step.'

    s['sp18']['settings'].update({
        'heading': 'What cat owners say',
        'text': ('Real buyers of the Mist Gun and its refills, in their own words. Each review shows where it came from '
                 'and when it was written. The source has no star ratings, so we show none.'),
        'products': ['gailc-refillable-pet-odor-sprayer', 'gailc-pet-odor-mist-sprayer'],
    })

    s['sp18p']['settings']['heading'] = 'From cat homes'
    photos(s['sp18p'], [
        ('g-odor-ugc-cat-8', 'A buyer mists a litter box, the nozzle light on'),
        ('g-odor-ugc-cat-6', 'A buyer mists green litter, the blue nozzle light on'),
        ('g-odor-ugc-cat-7', 'A buyer mists the edge of a litter tray'),
        ('g-odor-ugc-cat-4', 'A white cat beside the Mist Gun on a shelf'),
        ('g-odor-ugc-cat-5', 'A cat sits in its covered litter box'),
        ('g-odor-ugc-home-4', 'A buyer points the Mist Gun at a litter tray in a dim room'),
        ('g-odor-ugc-cat-1', 'A white long-haired cat resting in its pen'),
        ('g-odor-ugc-cat-2', 'Two cats on a shelf in a cat cage'),
        ('g-odor-ugc-cat-3', 'A cat stretched out on a sofa blanket'),
        ('g-odor-ugc-home-3', 'The Mist Gun and refill bottles on a table'),
    ])

    faq(s['sp19'], [
        ('Can I use it around my cat?',
         '<p>Mist surfaces, never your cat. The Reed refill contains essential oils (eucalyptus, clove leaf, lemon, tea '
         'tree, mugwort), and many cats are sensitive to them. Keep your cat out of the room until the area is dry, and '
         'ask your vet if you are unsure.</p>', 'Z-6 decision on cat use'),
        ('How do I use it around the litter box?',
         '<p>Take the cat out of the room, mist 3 to 5 times over the floor and mat around the box, and wipe hard floors '
         'with a damp cloth after 1 to 2 minutes. Keep the cat out until it is dry.</p>'),
        ('Is it just an air freshener?',
         '<p>No. Air fresheners add perfume to the air. The Reed refill goes onto the surface, where two probiotics and '
         'protease break down protein residue, which neutralizes odor at the source. The scent is light.</p>'),
        ('Do I spray it on my cat?',
         '<p>No. Mist surfaces, not pets. Keep your cat out of the room until the area is dry.</p>'),
        ('I also have a dog. Do I need two products?',
         '<p>No. The same gun and refill cover the dog bed, the crate and the pad corner. The '
         '<a href="/products/gailc-dog-odor-spray">dog page</a> has that routine, and the '
         '<a href="/products/gailc-dog-odor-spray?view=mist-gun">dog-and-cat page</a> covers both.</p>'),
        ('Will it leak?',
         '<p>Stand the gun upright whenever you put it down; laid on its side, the refill can leak. Twist the bottle on '
         'snugly with the tube inside. If a fully charged gun sputters or drips, email us with your order number.</p>'),
        ('How long does a bottle last?',
         '<p>Each refill holds 150 mL. The litter corner takes a few presses a day. Most owners learn their rhythm in the '
         'first week, and a three-pack of refills keeps you covered.</p>', 'presses per bottle, measured on a real unit'),
        ('How do I charge it?', '<p>Charge it fully before the first use with the cable in the box.</p>',
         'charging cable, charge time and runtime'),
        ('What does the blue light do?',
         '<p>A blue light on the nozzle helps you aim in dim corners, like behind the litter box or under the sofa.</p>',
         'what the blue light shows on a real unit before saying more'),
        ('What if it does not work in my home?',
         '<p>Then you should not pay for it. Email support@gailcpet.com within 30 days of delivery and we refund you. '
         'No need to send it back. A person reads every message.</p>'),
        ('Where do the reviews come from?',
         '<p>They are real reviews from buyers on GAILC\'s own Tmall and 1688 stores in China, translated into English. '
         'Each one shows its source and date. The source has no star ratings, so we show none.</p>'),
    ])
    return j


def write(path, j):
    path.write_text(json.dumps(j, indent=2, ensure_ascii=False) + '\n')
    print('wrote', path.relative_to(ROOT), len(path.read_bytes()), 'bytes')


def main():
    base = fix_combined(load())
    write(SRC, base)
    write(TPL / 'product.dog-odor-spray.json', dog(base))
    write(TPL / 'product.cat-odor-spray.json', cat(base))
    return 0


if __name__ == '__main__':
    sys.exit(main())
