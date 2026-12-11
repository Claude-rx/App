#!/usr/bin/env python3
"""Write the store-wide JSON templates for the GAILC v2 theme (home, collection, product, cart, search, 404, pages).

All copy on these templates lives here, in one place, so it can be scanned and changed in one pass.
Rules: facts only, no banned claims (Part 6), open questions carry a `todo` and appear in docs/LAUNCH_TODO.md.

Usage: python3 scripts/build_templates.py    ->  theme/templates/*.json
"""
import json
import os

OUT = os.path.join(os.path.dirname(__file__), '..', 'theme', 'templates')
DOG_ODOR, CAT_ODOR = 'gailc-dog-odor-spray', 'gailc-refillable-pet-odor-sprayer'
SAFETY = 'Mist surfaces, not pets. Keep pets away until the area is dry.'
LAB_Q = ('<p>An independent lab measured ammonia in a sealed gas sample. It went from 1.53 mg/m³ to 0.09 mg/m³ after 24 hours, '
         'which is 94% less. The report number is 2024ZD01151R01. The test did not measure odor on a floor or fabric at home.</p>')
REVIEW_Q = ("<p>They are real reviews from buyers on GAILC's Tmall and 1688 stores in China, translated into English. "
            'Each one is labelled with its source. The source has no star ratings, so we show none.</p>')


def template(sections, layout='gailc'):
    """sections: list of (key, type, settings, blocks) ; blocks: list of (type, settings)."""
    out = {'layout': layout, 'sections': {}, 'order': []}
    for key, typ, settings, blocks in sections:
        sec = {'type': typ, 'settings': settings or {}}
        if blocks:
            sec['blocks'], sec['block_order'] = {}, []
            for i, (btype, bsettings) in enumerate(blocks, 1):
                bid = f'{btype}-{i}'
                sec['blocks'][bid] = {'type': btype, 'settings': bsettings}
                sec['block_order'].append(bid)
        out['sections'][key] = sec
        out['order'].append(key)
    return out


def write(name, data):
    path = os.path.join(OUT, name)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
        f.write('\n')
    print('wrote', name)


GUARANTEE = ('guarantee', 'gailc-guarantee-band', {'surface': 'page'}, None)
EMAIL = ('email', 'gailc-email', {}, None)
ASSURE = [
    ('assure', {'icon': 'lock', 'text': 'Secure checkout'}),
    ('assure', {'icon': 'mail', 'text': 'Questions? Email support@gailcpet.com'}),
    ('assure', {'icon': 'truck', 'text': 'Shipping cost is shown at checkout before you pay', 'todo': 'US shipping zone, cost and delivery time'}),
]

# ---------------------------------------------------------------- home
write('index.json', template([
    ('hero', 'gailc-hero', {
        'eyebrow': 'Probiotic care for pets',
        'heading': 'The baby-grade standard for pets.',
        'text': 'Odor care for your home, plus oral care, grooming and litter for dogs and cats. One standard for all of it: plain formulas, clear labels and proof you can check.',
        'btn_label': 'Shop the Dog Odor Sprayer', 'btn_to': 'dog-odor',
        'btn2_label': 'Shop all products', 'btn2_to': 'all',
        'tick1': 'Independent lab test, report number shown',
        'tick2': 'One sprayer to keep, refills after that',
        'tick3': 'Real buyer reviews with the source named',
        'asset': 'gailc-life-home.jpg', 'alt': 'A dog and a cat resting on a rug in a bright living room',
        'dramatization': True, 'ratio': '1 / 1', 'surface': 'soft',
    }, None),
    ('trust', 'gailc-trust', {}, [
        ('item', {'icon': 'flask', 'text': 'Independent lab test, report number shown'}),
        ('item', {'icon': 'refill', 'text': 'Refills for the sprayer'}),
        ('item', {'icon': 'lock', 'text': 'Secure checkout'}),
        ('item', {'icon': 'mail', 'text': 'Help by email'}),
    ]),
    ('pets', 'gailc-tiles', {'eyebrow': 'Shop by pet', 'heading': 'Who are you shopping for?', 'layout': 'pet', 'surface': 'page'}, [
        ('tile', {'label': 'Shop dogs', 'note': 'Odor, oral care, coat and treats', 'to': 'dogs', 'asset': 'gailc-life-dog.jpg',
                  'alt': 'A golden retriever resting on a sofa', 'dramatization': True, 'color': 'soft'}),
        ('tile', {'label': 'Shop cats', 'note': 'Odor, oral care, litter and grooming', 'to': 'cats', 'asset': 'gailc-life-cat.jpg',
                  'alt': 'A tabby cat sitting on a cushion by a window', 'dramatization': True, 'color': 'soft'}),
    ]),
    ('feature', 'gailc-feature-product', {
        'product': DOG_ODOR, 'eyebrow': 'Where most homes start', 'heading': 'The Dog Odor Sprayer',
        'text': 'A powered handheld sprayer with refills. Press the button and it lays a fine mist on the places dog smells settle: floors, beds, sofas and the car.',
        'bullets': 'Fine mist for floors, fabric and pet beds\nNo pumping: one button\nKeep the sprayer, replace the refill',
        'show_lab': True, 'btn_label': 'Shop the Dog Odor Sprayer', 'safety': SAFETY,
        'product2': CAT_ODOR, 'link2_label': 'Have a cat? See the Cat Odor Sprayer', 'surface': 'card',
    }, None),
    ('needs', 'gailc-tiles', {'eyebrow': 'Shop by need', 'heading': 'What do you need today?', 'layout': 'need', 'surface': 'page'}, [
        ('tile', {'label': 'Home and odor care', 'to': 'home', 'product': DOG_ODOR, 'color': 'accent'}),
        ('tile', {'label': 'Oral care', 'to': 'oral', 'product': 'gailc-dog-dental-water', 'color': 'mint'}),
        ('tile', {'label': 'Grooming and coat', 'to': 'grooming', 'product': 'gailc-waterless-bath-spray', 'color': 'studio'}),
        ('tile', {'label': 'Litter', 'to': 'litter', 'product': 'gailc-mineral-clumping-cat-litter', 'color': 'soft'}),
        ('tile', {'label': 'Treats and nutrition', 'to': 'treats', 'product': 'gailc-baked-chicken-dog-treats', 'color': 'mint'}),
    ]),
    ('all', 'gailc-product-grid', {
        'eyebrow': 'The full range', 'heading': 'Everything GAILC makes', 'text': 'Filter by what you need today.',
        'collection_handle': 'shop-all', 'limit': 24, 'cols': '4', 'chips': True, 'skip_current': False, 'surface': 'soft',
    }, None),
    ('why', 'gailc-icon-cols', {'eyebrow': 'Why GAILC', 'heading': 'One standard, on every product', 'surface': 'dark',
                               'btn_label': 'Read our story', 'btn_to': 'about'}, [
        ('col', {'icon': 'award', 'title': 'One standard', 'text': 'Every product is held to the same bar, whether it goes on your floor or in a water bowl.'}),
        ('col', {'icon': 'flask', 'title': 'Proof with a number', 'text': 'When we quote a lab test we give the report number and say exactly what was measured.'}),
        ('col', {'icon': 'refill', 'title': 'Refill, not rebuy', 'text': 'The sprayer is made to keep. When a bottle runs out, a refill takes its place.'}),
        ('col', {'icon': 'eye', 'title': 'Plain words', 'text': 'We tell you what a product does, how to use it and where it does not belong.'}),
    ]),
    ('reviews', 'gailc-reviews', {
        'eyebrow': 'Real buyers', 'heading': 'What buyers say',
        'text': "Translated reviews from GAILC's stores in China, each with its source. No star ratings exist in the source, so we show none.",
        'mode': 'picked', 'products': [DOG_ODOR, 'gailc-dog-dental-water', 'gailc-pet-toothpaste-and-brush-set'], 'per_product': 2,
        'btn_label': 'Read more buyer reviews', 'surface': 'page',
    }, None),
    ('guarantee', 'gailc-guarantee-band', {'surface': 'card'}, None),
    ('faq', 'gailc-faq', {'eyebrow': 'Good to know', 'heading': 'Questions, answered', 'schema': True, 'surface': 'page'}, [
        ('qa', {'q': 'What does GAILC make?', 'a': '<p>Everyday care for dogs and cats: odor care for the home, oral care, grooming, litter and treats. The Dog Odor Sprayer is where most homes start.</p>'}),
        ('qa', {'q': 'What did the lab test measure?', 'a': LAB_Q, 'todo': 'English copy of report 2024ZD01151R01 on file (A8)'}),
        ('qa', {'q': 'Can I spray the odor sprayer on my pet?', 'a': '<p>No. Mist surfaces, not pets. Keep pets away until the area is dry.</p>'}),
        ('qa', {'q': 'Where do the reviews come from?', 'a': REVIEW_Q}),
        ('qa', {'q': 'How do I get help with an order?', 'a': '<p>Email support@gailcpet.com with your order number and we will look it up.</p>'}),
    ]),
    EMAIL,
]))

# ---------------------------------------------------------------- catalogue
write('collection.json', template([
    ('main', 'gailc-collection', {'per_page': 24}, None),
    GUARANTEE,
    EMAIL,
]))
write('list-collections.json', template([('main', 'gailc-collections-list', {}, None), EMAIL]))
write('search.json', template([('main', 'gailc-search', {}, None)]))
write('404.json', template([
    ('main', 'gailc-404', {}, None),
    ('grid', 'gailc-product-grid', {'eyebrow': 'Start here', 'heading': 'Popular with GAILC homes', 'collection_handle': 'shop-all',
                                    'limit': 4, 'cols': '4', 'chips': False, 'skip_current': False, 'surface': 'soft'}, None),
]))
write('cart.json', template([
    ('main', 'gailc-cart-page', {}, None),
    ('grid', 'gailc-product-grid', {'eyebrow': 'Goes well with', 'heading': 'Add to your order', 'collection_handle': 'shop-all',
                                    'limit': 4, 'cols': '4', 'chips': False, 'skip_current': False, 'surface': 'soft'}, None),
]))

# ---------------------------------------------------------------- default product page (every product without its own sales page)
write('product.json', template([
    ('main', 'gailc-pdp', {'cta_label': 'Add to cart', 'pack_notes': True, 'show_details': True}, ASSURE),
    ('reviews', 'gailc-reviews', {'eyebrow': 'Real buyers', 'heading': 'What buyers say', 'mode': 'product', 'per_product': 6,
                                  'btn_label': 'Read reviews for every product', 'surface': 'page'}, None),
    GUARANTEE,
    ('related', 'gailc-product-grid', {'eyebrow': 'Goes well with', 'heading': 'More from GAILC', 'collection_handle': 'shop-all',
                                       'limit': 4, 'cols': '4', 'chips': False, 'skip_current': True, 'surface': 'soft'}, None),
]))

# ---------------------------------------------------------------- pages
write('page.json', template([('main', 'gailc-page', {}, None)]))
write('page.contact.json', template([
    ('main', 'gailc-contact-form', {}, None),
    ('faq', 'gailc-faq', {'heading': 'Before you write', 'surface': 'soft'}, [
        ('qa', {'q': 'Where is my order?', 'a': '<p>Send us your order number and the email you used at checkout. We will check the status and reply.</p>', 'todo': 'tracking page or carrier link'}),
        ('qa', {'q': 'Can I return a product?', 'a': '<p>Write to support@gailcpet.com and tell us what went wrong. We will sort it out with you.</p>', 'todo': 'return window and refund terms (no refund policy is published)'}),
        ('qa', {'q': 'How do I use the odor sprayer?', 'a': '<p>Mist the surface where the smell sits and let it dry. Mist surfaces, not pets. Keep pets away until the area is dry.</p>'}),
    ]),
]))
write('page.about.json', template([
    ('hero', 'gailc-rich', {
        'eyebrow': 'Our story', 'heading': 'The baby-grade standard for pets.', 'level': 'h1',
        'lead': 'GAILC makes everyday care for dogs and cats: odor care for the home, oral care, grooming, litter and treats.',
        'body': '<p>The idea is simple. A pet shares your floor, your sofa and often your bed. What you use around them should be held to the bar you would set for a small child: a plain formula, a clear label and proof you can check.</p><p>That is what we mean by baby-grade. It is a standard for how we make and describe a product. It is not a medical claim.</p>',
        'todo': 'founding story, who is behind GAILC, where products are made (A6)',
        'asset': 'gailc-life-dog.jpg', 'alt': 'A golden retriever resting on a sofa', 'dramatization': True, 'media_right': True, 'ratio': '4 / 5', 'surface': 'soft',
    }, None),
    ('why', 'gailc-icon-cols', {'eyebrow': 'How we work', 'heading': 'Four rules we keep', 'surface': 'page'}, [
        ('col', {'icon': 'award', 'title': 'One standard', 'text': 'The same bar for every product, from the sprayer to the treats.'}),
        ('col', {'icon': 'flask', 'title': 'Proof with a number', 'text': 'A lab result comes with its report number and what was measured.'}),
        ('col', {'icon': 'eye', 'title': 'Plain words', 'text': 'What it does, how to use it, where it does not belong.'}),
        ('col', {'icon': 'refill', 'title': 'Made to refill', 'text': 'Keep the sprayer. Replace the bottle.'}),
    ]),
    ('proof', 'gailc-rich', {
        'eyebrow': 'Proof', 'heading': 'What our lab test shows, and what it does not',
        'body': LAB_Q + '<p>We quote it that way everywhere. If a number on this site has no source next to it, tell us and we will fix it.</p>',
        'todo': 'English copy of report 2024ZD01151R01 on file (A8)', 'center': True, 'surface': 'card',
    }, None),
    ('feature', 'gailc-feature-product', {
        'product': DOG_ODOR, 'eyebrow': 'Where most homes start', 'heading': 'The Dog Odor Sprayer',
        'text': 'A powered handheld sprayer with refills, for the places dog smells settle.',
        'bullets': 'Fine mist for floors, fabric and pet beds\nNo pumping: one button\nKeep the sprayer, replace the refill',
        'btn_label': 'Shop the Dog Odor Sprayer', 'safety': SAFETY, 'product2': CAT_ODOR, 'link2_label': 'Have a cat? See the Cat Odor Sprayer', 'surface': 'page',
    }, None),
    EMAIL,
]))
write('page.help.json', template([
    ('hero', 'gailc-rich', {'eyebrow': 'Help', 'heading': 'Care and order help', 'level': 'h1',
                            'lead': 'Answers to the questions we hear most. For anything else, email support@gailcpet.com.',
                            'center': True, 'tight': True, 'surface': 'soft'}, None),
    ('orders', 'gailc-faq', {'eyebrow': 'Orders', 'heading': 'Orders, shipping and returns', 'surface': 'page'}, [
        ('qa', {'q': 'How much is shipping and how long does it take?', 'a': '<p>The shipping cost is shown at checkout before you pay.</p>', 'todo': 'US shipping zone, cost and delivery time (no shipping policy is published)'}),
        ('qa', {'q': 'Where is my order?', 'a': '<p>Email support@gailcpet.com with your order number and the email you used at checkout. We will check the status and reply.</p>', 'todo': 'tracking page or carrier link'}),
        ('qa', {'q': 'Can I return a product?', 'a': '<p>Write to support@gailcpet.com and tell us what went wrong. We will sort it out with you.</p>', 'todo': 'return window and refund terms (no refund policy is published)'}),
        ('qa', {'q': 'Which payment methods do you accept?', 'a': '<p>The payment methods available to you are shown at checkout and in the footer of this site.</p>'}),
    ]),
    ('use', 'gailc-faq', {'eyebrow': 'Using the products', 'heading': 'Odor sprayer', 'schema': True, 'surface': 'card'}, [
        ('qa', {'q': 'How do I use the odor sprayer?', 'a': '<p>Mist the surface where the smell sits and let it dry. Start with a light mist and add more if needed.</p>'}),
        ('qa', {'q': 'Can I spray it on my pet?', 'a': '<p>No. Mist surfaces, not pets. Keep pets away until the area is dry.</p>'}),
        ('qa', {'q': 'What did the lab test measure?', 'a': LAB_Q, 'todo': 'English copy of report 2024ZD01151R01 on file (A8)'}),
        ('qa', {'q': 'Where do the reviews on this site come from?', 'a': REVIEW_Q}),
    ]),
    ('contact', 'gailc-rich', {'heading': 'Still stuck?', 'lead': 'Send us a message with your order number. A person reads every email.',
                               'btn_label': 'Contact us', 'btn_to': 'contact', 'center': True, 'tight': True, 'surface': 'soft'}, None),
]))
write('page.reviews.json', template([
    ('hero', 'gailc-rich', {'eyebrow': 'Reviews', 'heading': 'What buyers say', 'level': 'h1',
                            'lead': 'Real reviews, shown with their source. We leave out reviews that make health claims, and we keep critical ones in.',
                            'center': True, 'tight': True, 'surface': 'soft'}, None),
    ('reviews', 'gailc-reviews', {'eyebrow': '', 'heading': 'Reviews by product', 'mode': 'all', 'collection_handle': 'shop-all', 'per_product': 12, 'surface': 'page'}, None),
    GUARANTEE,
]))
