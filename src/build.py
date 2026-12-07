#!/usr/bin/env python3
"""Builds the Cash For Cars Eire site: one folder per page, sharing
assets/style.css, assets/site.js and the partials in this folder.

Run from anywhere:  python3 src/build.py
Contact details live in assets/site.js (CONFIG).
"""
import json
import os
import re

SRC = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.dirname(SRC)


def _ver(rel):
    """Short content hash, added as ?v= so browsers fetch new CSS/JS after every change."""
    import hashlib
    with open(os.path.join(OUT, rel), 'rb') as f:
        return hashlib.sha1(f.read()).hexdigest()[:8]


CSS_V = _ver('assets/style.css')
JS_V = _ver('assets/site.js')


def part(name):
    with open(os.path.join(SRC, name + '.html')) as f:
        return f.read()


QUOTE_URL = '/get-a-quote/'

NAV = [
    ('/how-it-works/', 'How it works'),
    ('/what-we-buy/', 'What we buy'),
    ('/why-sell-to-us/', 'Why us'),
    ('/areas/', 'Areas'),
    ('/faqs/', 'FAQs'),
    ('/contact/', 'Contact'),
]

NAME = 'Cash For Cars Eire'
SOCIAL = [
    ('https://www.instagram.com/cashforcarseire/', 'i-ig', 'Instagram'),
    ('https://www.tiktok.com/@cashforcarseire', 'i-tt', 'TikTok'),
    ('https://www.facebook.com/profile.php?id=61597327439697', 'i-fb', 'Facebook'),
]
SOCIAL_ICONS = '<div class="social">' + ''.join(
    f'<a href="{u}" target="_blank" rel="noopener" aria-label="{n}"><svg aria-hidden="true"><use href="#{i}"/></svg></a>' for u, i, n in SOCIAL) + '</div>'
LOGO = '<img src="/logo.png" alt="Cash For Cars Eire, we buy cars in Ireland" width="1000" height="246"'

SPRITE = part('sprite')
HERO = part('hero')
_left, _quote = HERO.split('    <div class="quote" id="quote">', 1)
QUOTE_CARD = '<div class="quote" id="quote">' + _quote.rsplit('  </div>\n</section>', 1)[0]
HERO_LEFT = _left.split('<div class="wrap">', 1)[1].strip()
STRIP = part('strip')
HOW = part('how')
BUY = part('buy')
WHY = part('why')
FAQ = part('faq')
CTA = part('cta')
MBAR = part('mbar')


def inner(html, start, end_marker='</section>'):
    """Content of a section after its heading block (for reuse on inner pages)."""
    return html


SITE = 'https://www.cashforcarseire.ie'
PAGES = []  # filled by write(), used for sitemap.xml


def head(title, desc, extra='', path='/'):
    return f'''<!doctype html>
<html lang="en-IE">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{title}</title>
<meta name="description" content="{desc}">
<meta name="theme-color" content="#060c08">
<link rel="icon" type="image/png" sizes="96x96" href="/favicon-96.png">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<meta property="og:type" content="website">
<meta property="og:locale" content="en_IE">
<meta property="og:site_name" content="Cash For Cars Eire">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<link rel="canonical" href="{SITE}{path}">
<meta property="og:url" content="{SITE}{path}">
<meta property="og:image" content="{SITE}/og-image.jpg">
<meta name="twitter:card" content="summary_large_image">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Barlow+Condensed:ital,wght@0,700;1,700;1,800&family=Inter:wght@400;500;600;700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/assets/style.css?v={CSS_V}">
<script>/* Intro screen: once per visit. Waits for the logo (max 1.5s), then runs; the page animates in as it lifts. */
try{{if(!sessionStorage.getItem('cfce-intro')&&!matchMedia('(prefers-reduced-motion: reduce)').matches){{
var H=document.documentElement,started=0;H.classList.add('splash','lock','hold');sessionStorage.setItem('cfce-intro','1');
window.cfceGo=function(skip){{if(started&&!skip)return;started=1;H.classList.add('go');
setTimeout(function(){{H.classList.remove('hold')}},skip?0:1950);
setTimeout(function(){{H.classList.remove('lock');var s=document.getElementById('splash');if(s)s.remove()}},skip?500:2900)}};
var i=new Image();i.onload=i.onerror=function(){{(i.decode?i.decode():Promise.resolve()).catch(function(){{}}).then(function(){{cfceGo()}})}};i.src='/logo.png';
setTimeout(function(){{cfceGo()}},1500)}}}}catch(e){{}}</script>
{extra}</head>
<body>
'''


def header():
    links = '\n'.join(f'      <a href="{u}">{t}</a>' for u, t in NAV)
    return f'''<div class="top">
  <div class="wrap">
    <span><svg><use href="#i-pin"/></svg>Buying cars in all 26 counties</span>
    <span class="hide-s"><svg><use href="#i-clock"/></svg>Open 7 days a week</span>
    <span><svg><use href="#i-cash"/></svg>Paid before your car leaves</span>
  </div>
</div>

<header class="nav" id="nav">
  <div class="wrap">
    <a class="brand" href="/" aria-label="{NAME}, home">{LOGO}></a>
    <nav class="links" id="links" aria-label="Main">
{links}
      <a class="btn" href="{QUOTE_URL}">Free quote</a>
    </nav>
    <button class="menu-btn" id="menuBtn" aria-label="Open menu" aria-expanded="false" aria-controls="links">
      <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round"><path d="M4 7h16M4 12h16M4 17h16"/></svg>
    </button>
  </div>
  <div class="nav-flag" aria-hidden="true"><i></i><i></i><i></i></div>
</header>
'''


def footer():
    explore = ''.join(f'<li><a href="{u}">{t if t != "Why us" else "Why sell to us"}</a></li>' for u, t in NAV)
    return f'''<footer>
  <div class="flag" aria-hidden="true"></div>
  <div class="wrap">
    <div>
      <div class="f-logo">{LOGO} loading="lazy"></div>
      <p>Car buyers paying fair prices for cars, vans and 4x4s in any condition, with free collection anywhere in the Republic of Ireland.</p>
      {SOCIAL_ICONS}
    </div>
    <div>
      <h3>Explore</h3>
      <ul><li><a href="/">Home</a></li>{explore}<li><a href="/privacy/">Privacy policy</a></li></ul>
    </div>
    <div>
      <h3>Get in touch</h3>
      <ul>
        <li class="js-call-li" hidden><a class="js-call-plain" href="/contact/"></a></li>
        <li class="js-wa-li" hidden><a class="js-wa-plain" href="/contact/">WhatsApp us</a></li>
        <li class="js-mail-li" hidden><a class="js-mail" href="/contact/"></a></li>
        <li><a href="{QUOTE_URL}">Request a free valuation</a></li>
        <li>Open 7 days, 8am to 8pm</li>
      </ul>
    </div>
  </div>
  <div class="f-bottom">
    <div class="wrap">
      <span>&copy; <span id="yr"></span> {NAME}. All rights reserved.</span>
      <a class="credit" href="https://almlabmarketing.com/" target="_blank" rel="noopener">Website by <img src="https://almlabmarketing.com/almlab-credit.png" alt="AlmLab" loading="lazy"></a>
    </div>
  </div>
</footer>
'''


def links_to_pages(html):
    """Section partials were written for one page; point them at real pages."""
    html = html.replace('href="#quote"', f'href="{QUOTE_URL}"')
    html = html.replace('href="#how"', 'href="/how-it-works/"')
    return html


def page_hero(eyebrow, h1, lead, crumb):
    return f'''<section class="page-hero">
  <div class="wrap">
    <nav class="crumbs" aria-label="Breadcrumb"><a href="/">Home</a><span aria-hidden="true">/</span><span aria-current="page">{crumb}</span></nav>
    <span class="eyebrow">{eyebrow}</span>
    <h1>{h1}</h1>
    <p>{lead}</p>
    <div class="hero-ctas">
      <a class="btn" href="{QUOTE_URL}">Get my free valuation <svg><use href="#i-arrow"/></svg></a>
      <a class="btn ghost-w js-call" href="/contact/" hidden><svg><use href="#i-phone"/></svg><span class="js-phone-text">Call us</span></a>
    </div>
  </div>
</section>
'''


def more(url, label):
    return f'<div class="more reveal"><a class="btn ghost" href="{url}">{label} <svg><use href="#i-arrow"/></svg></a></div>'


def with_more(section_html, url, label):
    """Append a 'read more' button inside a section's .wrap."""
    i = section_html.rindex('  </div>\n</section>')
    return section_html[:i] + '    ' + more(url, label) + '\n' + section_html[i:]


def strip_ids(html):
    return re.sub(r'(<section class="[^"]*") id="[^"]*"', r'\1', html)


SPLASH = '''<div id="splash" aria-hidden="true">
  <div class="sp-in">
    <div class="sp-logo"><img src="/logo.png" alt="" width="1000" height="246"></div>
    <div class="sp-road">
      <div class="sp-bar"></div>
      <div class="sp-track"><div class="sp-car"><svg viewBox="0 0 120 52"><path d="M3 38v-6c0-5 3-7 10-8l16-3c8-9 18-14 34-14h10c14 0 24 6 32 14l10 2c6 2 8 5 8 9v6z" fill="url(#gcar)" stroke="#eafbee" stroke-width="2.5" stroke-linejoin="round"/><path d="M36 21c7-7 15-10 27-10h3v10zM72 11h4c11 0 19 4 26 10H72z" fill="url(#gglass)"/><g class="wheel"><circle cx="30" cy="40" r="9" fill="#0b130d" stroke="#eafbee" stroke-width="2.5"/><path d="M30 33v14M23 40h14" stroke="#1fd13f" stroke-width="2"/></g><g class="wheel"><circle cx="96" cy="40" r="9" fill="#0b130d" stroke="#eafbee" stroke-width="2.5"/><path d="M96 33v14M89 40h14" stroke="#1fd13f" stroke-width="2"/></g></svg></div></div>
    </div>
    <span class="sp-tag">Buying cars in all 26 counties</span>
  </div>
</div>
'''


WA_FAB = '''
<a class="wa-fab" id="waFab" href="/contact/" target="_blank" rel="noopener" aria-label="Chat with us on WhatsApp" hidden>
  <svg aria-hidden="true"><use href="#i-wa"/></svg><span>WhatsApp us</span>
</a>'''


def write(path, title, desc, body, extra_head=''):
    url = '/' if path == '.' else '/' + path.strip('/') + '/'
    if 'noindex' not in extra_head:
        PAGES.append(url)
    html = (head(title, desc, extra_head, url) + SPRITE + '\n' + SPLASH + header() +
            '\n<main id="top">\n' + body + '\n' + links_to_pages(CTA) + '</main>\n\n' + footer() +
            '\n' + links_to_pages(MBAR) + WA_FAB + '\n<script src="/assets/site.js?v=' + JS_V + '"></script>\n</body>\n</html>\n')
    d = os.path.join(OUT, path)
    os.makedirs(d, exist_ok=True)
    with open(os.path.join(d, 'index.html'), 'w') as f:
        f.write(html)


LD = {
    "@context": "https://schema.org",
    "@type": "AutomotiveBusiness",
    "name": NAME,
    "description": "We buy cars, vans and 4x4s for cash across the Republic of Ireland, in any condition, with free collection in all 26 counties.",
    "image": SITE + "/og-image.jpg",
    "url": SITE + "/",
    "email": "cashforcarseire@gmail.com",
    "telephone": "+353851330436",
    "sameAs": [u for u, _, _ in SOCIAL],
    "logo": SITE + "/logo.png",
    "areaServed": {"@type": "Country", "name": "Ireland"},
    "openingHours": "Mo-Su 08:00-20:00",
}

# All 26 counties of the Republic, by province.
PROVINCES = [
    ('Leinster', ['Dublin', 'Kildare', 'Meath', 'Wicklow', 'Louth', 'Wexford', 'Kilkenny', 'Carlow',
                  'Laois', 'Offaly', 'Westmeath', 'Longford']),
    ('Munster', ['Cork', 'Kerry', 'Limerick', 'Tipperary', 'Clare', 'Waterford']),
    ('Connacht', ['Galway', 'Mayo', 'Sligo', 'Roscommon', 'Leitrim']),
    ('Ulster', ['Donegal', 'Cavan', 'Monaghan']),
]
assert sum(len(c) for _, c in PROVINCES) == 26

def section(cls, eyebrow, h2, lead, content, center=True):
    c = ' center' if center else ''
    lead_html = f'<p>{lead}</p>' if lead else ''
    return f'''<section class="sec {cls}">
  <div class="wrap">
    <div class="sec-head{c} reveal">
      <span class="eyebrow">{eyebrow}</span>
      <h2>{h2}</h2>
      {lead_html}
    </div>
    {content}
  </div>
</section>
'''


def body_of(html):
    """Return what follows the .sec-head block in a partial (the main content)."""
    after = html.split('</div>', 1)[1]  # end of sec-head
    return after.rsplit('  </div>\n</section>', 1)[0]


def checklist(items):
    li = ''.join(f'<li><svg><use href="#i-check"/></svg><span>{i}</span></li>' for i in items)
    return f'<ul class="checklist">{li}</ul>'


def tiles(items):
    out = ''.join(f'<div class="tile reveal"><div class="ic"><svg><use href="#{ic}"/></svg></div><h3>{t}</h3><p>{d}</p></div>' for ic, t, d in items)
    return f'<div class="tiles">{out}</div>'

# ---------------------------------------------------------------- Home
home_hero = f'''<section class="hero">
  <div class="wrap">
    {HERO_LEFT.replace('href="#how"', 'href="/how-it-works/"')}
    {QUOTE_CARD}
  </div>
</section>
'''
county_chips = ''.join(f'<span>{c}</span>' for c in sorted(c for _, cs in PROVINCES for c in cs))
home_areas = section('', 'Where we buy', 'All 26 counties, one free collection',
                     'From Malin Head to Mizen Head. Wherever your car is in the Republic of Ireland, we come to you.',
                     '<div class="area-list makes reveal">' + county_chips + '</div>' + more('/areas/', 'See the areas we cover'))
home = (home_hero + '\n' + STRIP + '\n' +
        with_more(HOW, '/how-it-works/', 'How it works in detail') +
        with_more(BUY, '/what-we-buy/', 'See everything we buy') +
        with_more(WHY, '/why-sell-to-us/', 'Why sell to us') +
        home_areas +
        with_more(FAQ, '/faqs/', 'Read all FAQs'))
write('.', 'Sell My Car for Cash | We Buy Cars in Ireland | Cash For Cars Eire',
      'Sell your car, van or 4x4 for cash anywhere in the Republic of Ireland. Free valuation, free collection in all 26 counties and payment before your car leaves.',
      strip_ids(home),
      '<script type="application/ld+json">' + json.dumps(LD) + '</script>\n')

# ---------------------------------------------------------------- How it works
how = (page_hero('How it works', 'Selling your car, step by step',
                 'From your first message to money in your hand, usually within a couple of days. Here\'s exactly what happens.',
                 'How it works') +
       section('', 'Three simple steps', 'Quote, agree, get paid', '', body_of(HOW)) +
       section('buy-sec', 'Before we arrive', 'What to have ready', 'Nothing here is essential to get a quote, but having it to hand on collection day makes things quicker.',
               '<div class="two reveal">' + checklist([
                   'Your Vehicle Registration Certificate (the logbook)',
                   'Photo ID, such as a driving licence or passport',
                   'All keys, including spares and the locking wheel nut key',
                   'The NCT cert and disc, if the car has one',
                   'Service history, receipts and the owner\'s manual',
                   'Your finance agreement number, if there\'s money still owed',
               ]) + '<div class="note"><h3>Missing something?</h3><p>A lost logbook or spare key doesn\'t usually stop a sale. Just mention it when you ask for a quote so there are no surprises on the day.</p></div></div>') +
       section('', 'On the day', 'What happens on collection day', '',
               tiles([
                   ('i-clock', 'We arrive on time', 'We turn up at the time we agreed, at your home, your work or wherever the car is kept.'),
                   ('i-shield', 'Quick inspection', 'A short look over the car to check it matches the description. No surprises, no haggling over small things.'),
                   ('i-euro', 'You get paid', 'We pay you on the spot. You have your money before the car goes anywhere.'),
                   ('i-doc', 'Paperwork sorted', 'We complete the change of ownership with you, then drive or transport the car away.'),
               ])))
write('how-it-works', 'How It Works | Sell Your Car for Cash | Cash For Cars Eire',
      'How selling your car to Cash For Cars Eire works: free quote, agreed price, free collection anywhere in Ireland and payment before your car leaves.',
      how)

# ---------------------------------------------------------------- What we buy
what = (page_hero('What we buy', 'Any car, any condition',
                  'Cars, vans and 4x4s, from nearly new to well past their best.',
                  'What we buy') +
        section('buy-sec', 'Vehicles we buy', 'Cars, vans and 4x4s', '', body_of(BUY)) +
        section('', 'Makes we buy', 'All the popular makes, and the rest', 'If your make isn\'t listed, get in touch anyway. We\'ll still make you an offer.',
                '<div class="area-list makes reveal">' + ''.join(f'<span>{m}</span>' for m in [
                    'Toyota', 'Volkswagen', 'Ford', 'Hyundai', 'Nissan', 'Skoda', 'Kia', 'Renault', 'Opel',
                    'Peugeot', 'BMW', 'Audi', 'Mercedes-Benz', 'Dacia', 'SEAT', 'Honda', 'Mazda', 'Citroen',
                    'Suzuki', 'Volvo', 'Mitsubishi', 'Land Rover', 'Fiat', 'MINI', 'Lexus', 'Tesla']) + '</div>') +
        section('buy-sec', 'Your price', 'What affects what we pay', 'Every car is different. These are the things that make the biggest difference to our offer.',
                tiles([
                    ('i-clock', 'Age and mileage', 'Newer cars with lower mileage are always in demand.'),
                    ('i-shield', 'Condition', 'Bodywork, interior, engine and gearbox all play a part.'),
                    ('i-check', 'NCT and tax', 'A long NCT adds value, but we buy cars without one too.'),
                    ('i-doc', 'Service history', 'A stamped book or a folder of receipts helps the price.'),
                    ('i-bolt', 'Fuel and spec', 'Fuel type, gearbox and extras all feed into the valuation.'),
                    ('i-cash', 'Finance owed', 'We settle it with your lender and pay you the difference.'),
                ])))
write('what-we-buy', 'What We Buy | Cars, Vans & 4x4s in Any Condition | Cash For Cars Eire',
      'We buy cars, vans and 4x4s in any condition across the Republic of Ireland, including failed NCT, non-runners, damaged cars and cars with finance owed.',
      what)

# ---------------------------------------------------------------- Why sell to us
why = (page_hero('Why sell to us', 'Quicker than a dealer. Easier than a private sale.',
                 'Selling privately can take weeks of messages and no-shows. A trade-in often means a low price. We\'re the fast, fair middle ground.',
                 'Why sell to us') +
       section('', 'Our promise', 'What you can count on', '',
               tiles([
                   ('i-bolt', 'Fast quote', 'Usually the same day you get in touch.'),
                   ('i-truck', 'Free collection', 'From your home or work, in every one of the 26 counties.'),
                   ('i-euro', 'Paid before it leaves', 'You have your money before your car goes anywhere.'),
                   ('i-shield', 'No fees', 'No adverts to pay for and no deductions. The price we agree is what you get.'),
                   ('i-chat', 'Honest and direct', 'You deal with us directly. No brokers, no middlemen.'),
                   ('i-check', 'Any condition', 'No NCT, damaged, not running or just unwanted. We\'ll still make you an offer.'),
               ])) +
       section('buy-sec', 'Compare', 'Your options, side by side', '', body_of(WHY)))
write('why-sell-to-us', 'Why Sell Your Car to Us | Cash For Cars Eire',
      'Compare selling your car to Cash For Cars Eire with a private sale or dealer trade-in: paid on the day, free collection, no fees.',
      why)

# ---------------------------------------------------------------- Areas
province_cards = ''.join(
    f'<div class="province reveal"><div class="p-head"><svg><use href="#i-pin"/></svg><div><h3>{p}</h3><small>{len(cs)} counties</small></div></div>'
    f'<div class="area-list">{"".join(f"<span>{c}</span>" for c in cs)}</div></div>' for p, cs in PROVINCES)
areas = (page_hero('Areas we cover', 'We cover all of the Republic of Ireland',
                   'Wherever your car is, from Donegal to Cork and Dublin to Galway, we\'ll come to you and collect it for free.',
                   'Areas') +
         section('', 'Nationwide collection', 'All 26 counties, all four provinces', 'Cities, towns and the countryside in between. If your car is in the Republic of Ireland, we can collect it.',
                 '<div class="provinces">' + province_cards + '</div>') +
         section('buy-sec', 'Good to know', 'Collection anywhere, at no cost', '',
                 '<div class="note wide reveal"><p>Collection is free wherever you are in the Republic of Ireland. Just add your county and town to the quote form so we can plan the trip. We don\'t currently collect in Northern Ireland.</p><div class="hero-ctas"><a class="btn" href="/get-a-quote/">Get my free valuation <svg><use href="#i-arrow"/></svg></a></div></div>'))
write('areas', 'Areas We Cover | Cars Bought in All 26 Counties | Cash For Cars Eire',
      'We buy cars anywhere in the Republic of Ireland, from Dublin, Cork, Galway and Limerick to Donegal, Kerry and every county in between, with free collection.',
      areas)

# ---------------------------------------------------------------- FAQs
extra_faq = ''.join(f'<details><summary>{q}</summary><p>{a}</p></details>' for q, a in [
    ('Which parts of Ireland do you cover?', 'All 26 counties of the Republic of Ireland, from Donegal to Cork and Dublin to Galway. Collection is free wherever you are.'),
    ('Do I need to be there on collection day?', 'Ideally, yes, so we can complete the paperwork and payment with you. If that\'s difficult, talk to us and we\'ll find a way that works.'),
    ('Do you check the car\'s history?', 'Yes. We run a history check on every car using its registration, covering outstanding finance and previous write-offs. It protects you as well as us.'),
    ('Do you buy UK and Northern Ireland imports?', 'Yes, as long as the car is now registered in Ireland. Tell us it\'s an import when you ask for a quote.'),
    ('Who looks after the change of ownership?', 'We go through it with you on collection day, so the car is out of your name and you\'re not left chasing paperwork.'),
    ('Will you buy my car if it\'s very old or has high mileage?', 'Very likely. Older and high-mileage cars can still have value, and we buy plenty that dealers won\'t take. Tell us about it and we\'ll give you an honest answer.'),
])
faq_body = body_of(FAQ).replace('</details>\n    </div>', '</details>' + extra_faq + '\n    </div>', 1)
faqs = (page_hero('FAQs', 'Your questions, answered',
                  'Everything you need to know about selling your car to us. Can\'t find your answer? Get in touch.',
                  'FAQs') +
        section('faq-sec', 'FAQs', 'Common questions', '', faq_body))
write('faqs', 'FAQs | Selling Your Car in Ireland | Cash For Cars Eire',
      'Answers to common questions about selling your car in Ireland: valuations, collection, payment, NCT, finance and paperwork.',
      faqs)

# ---------------------------------------------------------------- Get a quote
quote = f'''<section class="page-hero slim">
  <div class="wrap">
    <nav class="crumbs" aria-label="Breadcrumb"><a href="/">Home</a><span aria-hidden="true">/</span><span aria-current="page">Get a quote</span></nav>
    <span class="eyebrow">Free valuation</span>
    <h1>Get your free car quote</h1>
    <p>Takes about 60 seconds. No obligation, no hard sell.</p>
  </div>
</section>
<section class="sec quote-page">
  <div class="wrap">
    {QUOTE_CARD}
    <aside class="quote-aside reveal">
      <h2>What happens next?</h2>
      <ol class="next">
        <li><b>We review your details</b><span>Usually within a few hours, 7 days a week.</span></li>
        <li><b>We call you with an offer</b><span>A fair, no-obligation price for your car.</span></li>
        <li><b>We collect and pay</b><span>At a time to suit you, paid before it leaves.</span></li>
      </ol>
      <div class="note js-talk" hidden>
        <h3>Prefer to talk?</h3>
        <p>Give us a call or send a WhatsApp with a few photos.</p>
        <div class="hero-ctas">
          <a class="btn js-call" href="/contact/" hidden><svg><use href="#i-phone"/></svg><span class="js-phone-text">Call us</span></a>
          <a class="btn ghost-w js-wa" href="/contact/" hidden><svg><use href="#i-wa"/></svg>WhatsApp</a>
        </div>
      </div>
    </aside>
  </div>
</section>
'''
write('get-a-quote', 'Get a Free Car Valuation | Cash For Cars Eire',
      'Get a free, no-obligation valuation for your car, van or 4x4. Free collection across the Republic of Ireland.',
      quote)

# ---------------------------------------------------------------- Contact
contact = (page_hero('Contact us', 'Get in touch',
                     'Call, WhatsApp or send us your car details. We\'re open 7 days a week.',
                     'Contact') +
           '''<section class="sec">
  <div class="wrap">
    <div class="contact-grid">
      <div class="ccard reveal js-call-card" hidden><div class="ic"><svg><use href="#i-phone"/></svg></div><h3>Call us</h3><p>The quickest way to get a price.</p><a class="big js-call-plain" href="/contact/"></a></div>
      <div class="ccard reveal js-wa-card" hidden><div class="ic"><svg><use href="#i-wa"/></svg></div><h3>WhatsApp</h3><p>Send a few photos and we'll reply with an offer.</p><a class="big js-wa-plain" href="/contact/">Message us</a></div>
      <div class="ccard reveal js-mail-card" hidden><div class="ic"><svg><use href="#i-chat"/></svg></div><h3>Email</h3><p>We'll get back to you the same day.</p><a class="big js-mail" href="/contact/"></a></div>
      <div class="ccard reveal"><div class="ic"><svg><use href="#i-clock"/></svg></div><h3>Opening hours</h3><p>Monday to Sunday</p><span class="big">8am to 8pm</span></div>
      <div class="ccard reveal"><div class="ic"><svg><use href="#i-pin"/></svg></div><h3>Where we cover</h3><p>All 26 counties, with free collection.</p><a class="big" href="/areas/">Areas we cover</a></div>
      <div class="ccard reveal"><div class="ic"><svg><use href="#i-euro"/></svg></div><h3>Free quote</h3><p>Fill in our 60-second form and we'll call you back.</p><a class="big" href="/get-a-quote/">Get a quote</a></div>
      <div class="ccard reveal follow"><div class="ic"><svg><use href="#i-ig"/></svg></div><h3>Follow us</h3><p>See the cars we buy on Instagram, TikTok and Facebook.</p>''' + SOCIAL_ICONS + '''</div>
    </div>
  </div>
</section>
''')
write('contact', 'Contact Us | Cash For Cars Eire',
      'Contact Cash For Cars Eire to sell your car anywhere in Ireland. Open 7 days a week, 8am to 8pm.',
      contact)

# ---------------------------------------------------------------- Privacy
with open(os.path.join(SRC, 'privacy-body.html')) as f:
    privacy_body = f.read()
privacy = (f'''<section class="page-hero slim">
  <div class="wrap">
    <nav class="crumbs" aria-label="Breadcrumb"><a href="/">Home</a><span aria-hidden="true">/</span><span aria-current="page">Privacy policy</span></nav>
    <h1>Privacy policy</h1>
    <p>Last updated: December 2026</p>
  </div>
</section>
<section class="sec"><div class="wrap prose">
''' + privacy_body + '</div></section>\n')
write('privacy', 'Privacy Policy | Cash For Cars Eire',
      'How Cash For Cars Eire collects, uses and protects your personal information.',
      privacy, '<meta name="robots" content="noindex">\n')

# ---------------------------------------------------------------- 404
write('404', 'Page not found | Cash For Cars Eire', 'Page not found.',
      page_hero('Page not found', 'Sorry, that page has moved', 'The page you were looking for isn\'t here. Try the home page or get a quote below.', '404'),
      '<meta name="robots" content="noindex">\n')
import shutil
shutil.copy(os.path.join(OUT, '404', 'index.html'), os.path.join(OUT, '404.html'))  # Vercel / Cloudflare Pages 404
with open(os.path.join(OUT, 'sitemap.xml'), 'w') as f:
    f.write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' +
            ''.join(f'  <url><loc>{SITE}{u}</loc></url>\n' for u in PAGES) + '</urlset>\n')
with open(os.path.join(OUT, 'robots.txt'), 'w') as f:
    f.write(f'User-agent: *\nAllow: /\n\nSitemap: {SITE}/sitemap.xml\n')
print('built', [p for p, _ in NAV] + ['/', '/get-a-quote/', '/privacy/', '/404/'])
