#!/usr/bin/env python3
"""Builds the launch copy of the refined site, with every page at the same address as the live maroush.com.

    python3 src/make_live.py [output folder]     (default: ../maroush2)

It takes the pages in /refined (built by build.py then make_refined.py), moves each one to its live address,
keeps the live page titles and descriptions, and adds the pages the live site has that the designs did not:
privacy policy, allergens and calories, reviews and press, the Maroush Feast, live entertainment and the blog.
All links are relative, so the result works at maroush.com and in a GitHub Pages sub-folder alike.
"""
import os, re, sys, json, glob, shutil, html, datetime

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SRC = os.path.join(ROOT, 'refined')
CONTENT = os.path.join(ROOT, 'content')
OUT = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else os.path.abspath(os.path.join(ROOT, '..', 'maroush2'))
SITE = 'https://www.maroush.com'

# page name in the designs -> address on the live site ('' is the homepage)
URLMAP = {
    'index': '', 'about': 'about/', 'restaurants': 'restaurants/',
    'crockers-folly': 'restaurants/maroush-at-crockers-folly/',
    'high-street-kensington': 'restaurants/high-street-kensington/',
    'beauchamp-place': 'restaurants/beauchamp-place/', 'earls-court': 'restaurants/earls-court/',
    'edgware-road': 'restaurants/edgware-road/', 'kings-road': 'restaurants/kings-road/',
    'menu': 'menu/', 'catering': 'catering/', 'contact': 'contact/', 'new-years-eve': 'new-years/',
    # pages the live site does not have: same style of address
    'christmas': 'christmas/', 'lunch': 'lunch/', 'private-dining': 'private-dining/',
    # pages the live site has that are built here
    'privacy-policy': 'privacy-policy/', 'allergen-and-calorie': 'allergen-and-calorie/',
    'reviews-press': 'reviews-press/', 'the-maroush-feast': 'the-maroush-feast/',
    'live-entertainment': 'live-entertainment/', 'blog': 'blog/',
}
# shared pages keep the live site's title and description, so search results do not change
KEEP_LIVE_META = ['index', 'about', 'restaurants', 'crockers-folly', 'high-street-kensington', 'beauchamp-place',
                  'earls-court', 'edgware-road', 'kings-road', 'menu', 'catering', 'contact']

LIVE_META = json.load(open(os.path.join(CONTENT, 'live_meta.json'), encoding='utf-8'))
LIVE_PATHS = json.load(open(os.path.join(CONTENT, 'live_paths.json')))
BLOG_FILE = os.path.join(CONTENT, 'blog.json')
POSTS = json.load(open(BLOG_FILE, encoding='utf-8')) if os.path.exists(BLOG_FILE) else []
for p in POSTS:
    URLMAP['blog--' + p['slug']] = 'blog/' + p['slug'] + '/'

unknown = set()
esc = lambda s: html.escape(s, quote=True)


def relink(doc, path):
    """Point every page link and asset at its new place, relative to this page."""
    pre = '../' * path.count('/')

    def page(m):
        slug, frag = m.group(1), m.group(2) or ''
        if slug not in URLMAP:
            unknown.add(slug); return m.group(0)
        return f'href="{(pre + URLMAP[slug]) or "./"}{frag}"'
    doc = re.sub(r'href="([\w-]+)\.html(#[^"]*)?"', page, doc)

    # files copied over from the live site (content/live_files) are linked from this site, at the same path
    def held(m):
        rel = m.group(2)
        return f'{m.group(1)}="{pre}{rel}"' if os.path.exists(os.path.join(LIVE_FILES, rel)) else m.group(0)
    doc = re.sub(r'(href|src)="' + re.escape(SITE) + r'/(wp-content/[^"]+)"', held, doc)
    return doc.replace('../assets/', pre + 'assets/')


def set_meta(doc, path, title=None, desc=None, image=None):
    if title:
        doc = re.sub(r'<title>.*?</title>', f'<title>{esc(title)}</title>', doc, count=1, flags=re.S)
        doc = re.sub(r'<meta property="og:title" content="[^"]*">', f'<meta property="og:title" content="{esc(title)}">', doc, count=1)
    if desc:
        doc = re.sub(r'<meta name="description" content="[^"]*">', f'<meta name="description" content="{esc(desc)}">', doc, count=1)
        doc = re.sub(r'<meta property="og:description" content="[^"]*">', f'<meta property="og:description" content="{esc(desc)}">', doc, count=1)
    extra = f'<link rel="canonical" href="{SITE}/{path}">\n<meta property="og:url" content="{SITE}/{path}">\n<meta property="og:type" content="website">\n'
    if image:
        extra += f'<meta property="og:image" content="{image if image.startswith("http") else SITE + "/assets/" + image}">\n'
    return doc.replace('<link rel="icon"', extra + '<link rel="icon"', 1)


def footer_links(doc):
    """The launch site has more pages than the designs, so the footer gains their links."""
    more = '<a href="the-maroush-feast.html">The Maroush Feast</a><a href="reviews-press.html">Reviews &amp; press</a>'
    if POSTS:
        more += '<a href="blog.html">Blog</a>'
    a = '<a href="contact.html">Contact</a>\n      </div>\n      <div><h4>Contact</h4>'
    assert a in doc, 'footer changed'
    doc = doc.replace(a, '<a href="contact.html">Contact</a>' + more + '\n      </div>\n      <div><h4>Contact</h4>')
    b = ' · Halal · Vegetarian and gluten-free options</small>'
    assert b in doc, 'footer line changed'
    return doc.replace(b, b[:-len('</small>')] + ' · <a href="allergen-and-calorie.html">Allergens &amp; calories</a> · <a href="privacy-policy.html">Privacy policy</a></small>')


# ---------------------------------------------------------------- the pages built here
_donor = open(os.path.join(SRC, 'about.html'), encoding='utf-8').read()
CHROME_TOP = _donor[:_donor.index('<main')].replace(' aria-current="page"', '')
CHROME_END = _donor[_donor.index('</main>') + len('</main>'):]


def hero(label, line1, line2, sub, bg, kind='sharp', buttons=''):
    btns = f'\n        <div class="hero-btns">{buttons}</div>' if buttons else ''
    return f'''  <section class="hero solo">
    <div class="hero-bg {kind}"><img src="../assets/{bg}" alt="" aria-hidden="true"></div>
    <img class="hero-mark" src="../assets/mark-cream.png" alt="" aria-hidden="true">
    <div class="wrap">
      <div class="hero-copy">
        <div class="label">{label}</div>
        <h1><span class="ln"><span class="it">{line1}</span></span><span class="ln"><span>{line2}</span></span></h1>
        <p class="hero-sub">{sub}</p>{btns}
      </div>
    </div>
  </section>'''


def shell(main, cls=''):
    top = CHROME_TOP.replace('<body class="rf">', f'<body class="rf {cls}">') if cls else CHROME_TOP
    return top + '<main>\n' + main + '\n</main>' + CHROME_END


BOOK = '<button class="btn btn-cream" type="button" data-book>Book a table <span class="ar">→</span></button>'


def md_to_html(md):
    """The small subset the privacy policy uses: ## headings, ### headings, - lists and paragraphs."""
    out, lst = [], False

    def inline(t):
        t = re.sub(r'\s*<(https?://[^>]+)>', '', esc(t).replace('&lt;', '<').replace('&gt;', '>'))
        t = re.sub(r'([\w.+-]+@[\w-]+(?:\.[\w-]+)+)', r'<a href="mailto:\1">\1</a>', t)
        t = t.replace('www.ico.org.uk', '<a href="https://ico.org.uk" target="_blank" rel="noopener">www.ico.org.uk</a>')
        return t
    for line in md.strip().split('\n'):
        line = line.strip()
        if not line:
            continue
        if line.startswith('- '):
            if not lst:
                out.append('<ul>'); lst = True
            out.append(f'<li>{inline(line[2:])}</li>'); continue
        if lst:
            out.append('</ul>'); lst = False
        m = re.match(r'(#{2,4}) (.*)', line)
        out.append(f'<h{len(m.group(1))}>{inline(m.group(2))}</h{len(m.group(1))}>' if m else f'<p>{inline(line)}</p>')
    if lst:
        out.append('</ul>')
    return '\n      '.join(out)


def privacy_page():
    body = md_to_html(open(os.path.join(CONTENT, 'privacy.md'), encoding='utf-8').read())
    return shell(hero('Legal', 'Privacy', 'policy', 'How Maroush collects, uses and protects your personal information.', 'frontage.webp', 'soft') + f'''
  <section class="section">
    <div class="wrap">
      <div class="prose">
      {body}
      </div>
    </div>
  </section>''')


ALLERGEN_PDF = SITE + '/wp-content/uploads/2026/09/Maroush-Allergen-Calorie-Menu-Sep-26.pdf'
# Google Tag Manager, as supplied for maroush.com. The container loads Google Analytics, the Meta pixel and Clarity.
GTM_HEAD = """<!-- Google Tag Manager -->
<script>(function(w,d,s,l,i){w[l]=w[l]||[];w[l].push({'gtm.start':
new Date().getTime(),event:'gtm.js'});var f=d.getElementsByTagName(s)[0],
j=d.createElement(s),dl=l!='dataLayer'?'&l='+l:'';j.async=true;j.src=
'https://www.googletagmanager.com/gtm.js?id='+i+dl;f.parentNode.insertBefore(j,f);
})(window,document,'script','dataLayer','GTM-MHZR55W8');</script>
<!-- End Google Tag Manager -->
"""
GTM_BODY = """<!-- Google Tag Manager (noscript) -->
<noscript><iframe src="https://www.googletagmanager.com/ns.html?id=GTM-MHZR55W8"
height="0" width="0" style="display:none;visibility:hidden"></iframe></noscript>
<!-- End Google Tag Manager (noscript) -->
"""


def add_tracking(doc):
    """Tag Manager on every page: the script first thing in the head, the noscript part first thing in the body."""
    assert '<meta charset="utf-8">\n' in doc and '<body' in doc
    doc = doc.replace('<meta charset="utf-8">\n', '<meta charset="utf-8">\n' + GTM_HEAD, 1)
    doc = re.sub(r'(<body[^>]*>)\n?', lambda m: m.group(1) + '\n' + GTM_BODY, doc, count=1)
    # The container's booking trigger fires on a click whose class contains "elementor-button" (the old site's
    # button class). Putting that class on the OpenTable links keeps "book_now_click" and the Meta
    # "BookingStarted" event working with no change in Tag Manager. See .elementor-button in refined.css.
    doc = re.sub(r'<a class="([^"]*)"( href="https://www\.opentable\.)', r'<a class="\1 elementor-button"\2', doc)
    doc = doc.replace('<a id="bkGo"', '<a id="bkGo" class="elementor-button"')
    return doc


# Files copied from the live site, kept at their live paths so old links and printed QR codes keep working.
LIVE_FILES = os.path.join(ROOT, 'content', 'live_files')


def allergen_page():
    secs = json.load(open(os.path.join(CONTENT, 'allergen.json'), encoding='utf-8'))
    chips = ''.join(f'<a href="#{s["id"]}">{esc(s["name"])}</a>' for s in secs)

    def cell(i, v):
        if i == 1 and v in ('V', 'VVG'):
            return f'<td><span class="atag">{v}</span></td>'
        return f'<td>{esc(v) if v != "-" else "<span class=dash>–</span>"}</td>'
    blocks = ''
    for s in secs:
        rows = ''.join('<tr>' + ''.join(cell(i, v) for i, v in enumerate(r)) + '</tr>' for r in s['rows'])
        blocks += f'''
      <div class="asec" id="{s['id']}">
        <h2>{esc(s['name'])}</h2>
        <div class="tablewrap"><table class="atable"><thead><tr>{''.join(f'<th>{esc(h)}</th>' for h in s['head'])}</tr></thead><tbody>{rows}</tbody></table></div>
      </div>'''
    btn = f'<a class="btn btn-cream" href="{ALLERGEN_PDF}" target="_blank" rel="noopener">Open the menu as a PDF ↗</a><a class="btn btn-ghost" href="menu.html">See the menu</a>'
    return shell(hero('Authentic Lebanese cuisine', 'Allergens', '&amp; calories', 'Calorie and allergen information for the Maroush menu, dish by dish.', 'mezze-table.webp', 'sharp', btn) + f'''
  <section class="section">
    <div class="wrap">
      <div class="head"><div><div class="label">Information guide</div><h2>Maroush allergen<br><span class="it">&amp; calorie menu</span></h2></div>
        <p><span class="atag">V</span> vegetarian &nbsp; <span class="atag">VVG</span> vegetarian and vegan. Please tell your server about any allergy before you order.</p></div>
      <nav class="achips" aria-label="Menu sections">{chips}</nav>{blocks}
    </div>
  </section>''')


PRESS = [
    ('London Evening Standard', '“Maroush is a chain of upmarket Lebanese restaurants with authentic atmospheres that serve traditional dishes. They also offer a takeaway and delivery service.”'),
    ('Harden’s', '“Excellent range of ‘super-fresh’ mezze, and succulent charcoal-grills.”'),
    ('OpenTable', 'Diners’ Choice Award.'),
    ('The Times', 'The Times recommended Randa by Maroush for an authentic Lebanese working lunch.'),
    ('Tatler', '“Randa by Maroush is bright, modern Lebanese set over two floors. The food is on point: really fresh mezzes with the zingiest herbs and spices; wonderful roast lamb and baby chicken. Service is sweet.”'),
    ('The Guardian', 'You don’t have to get a table at the Ivy to watch Tom Cruise eat wings! Björk orders ribs, Jarvis Cocker likes his cheese fondue to come with a yodel. Sue Webster reveals her secret ‘celebrity’ restaurant list.'),
    ('The Times', '“Service is great, and the food is very tasty.”'),
    ('Time Out London', 'Maroush is a big name on the London Lebanese restaurant scene.'),
    ('Tripadvisor', 'Certificate of Excellence.'),
    ('View London', '“Whichever branch of Maroush that you choose to go to it is guaranteed to be a luxurious dining experience and, if you can’t get enough of the Maroush magic, outside catering for private parties in your home is available.”'),
]


def press_page():
    cards = ''.join(f'<div class="presscard"><b>{n}</b><p>{q}</p></div>' for n, q in PRESS)
    return shell(hero('What they say', 'Reviews', '&amp; press', 'Press highlights, awards and what diners say about Maroush.', 'room-crockers.webp', 'soft', BOOK) + f'''
  <section class="section">
    <div class="wrap">
      <div class="head"><div><div class="label">Selected press</div><h2>In the<br><span class="it">papers</span></h2></div></div>
      <div class="pressgrid">{cards}</div>
    </div>
  </section>

  <section class="section lords">
    <div class="wrap" style="display:block">
      <div class="lords-copy" style="margin-bottom:28px"><div class="label">Discover</div><h2>Our<br><span class="it">locations</span></h2><p>We have a number of restaurants across London. Just pick your favourite.</p></div>
      <div class="btns"><a class="btn btn-cream" href="restaurants.html">Our restaurants <span class="ar">→</span></a>{BOOK.replace('btn-cream', 'btn-ghost')}</div>
    </div>
  </section>''')


FEAST_PHOTOS = [('mezze-spread.webp', 'A spread of Lebanese mezze'), ('mezze.webp', 'Hommos and cold mezze'),
                ('kebab-platter.webp', 'Charcoal-grilled kebabs'), ('wine.webp', 'Lebanese wine at the table')]
FEAST_SAID = [
    ('@travellingappetite', 'This was one of the best value lunches I’ve ever had in London! This Lebanese feast is absolutely incredible! It is 100% worth a visit!'),
    ('@londonkuisine', 'Everything that came with the feast was absolutely brilliant. The hommous was perfect, and with the bread it was even better! The decor was gorgeous and the staff were so nice and friendly. I truly had the best time and would 100% come back. 5 stars!'),
    ('@dinewithfarah', '10/10. There was so much variety and it was so flavourful! Highly recommend.'),
]


def feast_page():
    photos = ''.join(f'<div class="ph"><img src="../assets/{f}" alt="{a}" loading="lazy"></div>' for f, a in FEAST_PHOTOS)
    said = ''.join(f'<div class="presscard"><p>“{q}”</p><b>{n}</b></div>' for n, q in FEAST_SAID)
    return shell(hero('The ultimate Lebanese dining experience', 'The Maroush', 'Feast', 'The ultimate mezze tasting experience. Just £19.50 per person.', 'mezze-spread.webp', 'sharp', BOOK) + f'''
  <section class="section">
    <div class="wrap">
      <div class="head"><div><div class="label">Just £19.50 per person</div><h2>The Maroush<br><span class="it">Feast</span></h2></div>
        <p>The Maroush Feast is the ultimate mezze tasting experience for Lebanese food enthusiasts in London. Diners are treated to an exquisite array of traditional Lebanese dishes, crafted with the finest ingredients and rich in authentic flavours. From savoury hommos and baba ghanoush to succulent kebabs and fresh tabbouleh, the feast offers a diverse selection that captures the essence of Lebanese cuisine. Perfect for sharing, it promises to delight the senses and provide an unforgettable dining experience in the heart of London.</p></div>
      <div class="pgrid">{photos}</div>
    </div>
  </section>

  <section class="section lords">
    <div class="wrap" style="display:block">
      <div class="lords-copy" style="max-width:860px"><div class="label">A word from our chef</div>
        <blockquote class="chefq">“Lebanese cuisine is a celebration of flavours and community. Each dish, from mezze to mains, tells a story of our heritage, bringing people together through shared, vibrant experiences. It’s about fresh ingredients, balanced spices, and the joy of eating with family and friends. At Maroush, we cherish these traditions, taking extra care in our cooking methods and using only the finest ingredients. My team and I look forward to welcoming you to Maroush.”</blockquote>
        <p class="chefn">Chef Georges Saidy</p></div>
    </div>
  </section>

  <section class="section">
    <div class="wrap">
      <div class="head"><div><div class="label">What people think</div><h2>From the<br><span class="it">table</span></h2></div></div>
      <div class="pressgrid three">{said}</div>
      <div class="xbook" style="margin-top:44px">
        <div><span class="label">Book the set menu</span><b>The Maroush Feast</b><span>£19.50 per person</span></div>
        <div class="btns">{BOOK}<a class="btn btn-ghost" href="menu.html">See the menu</a></div>
      </div>
    </div>
  </section>''')


def live_page():
    """Maroush Park Royal, which the live site's version of this page advertises, has closed.
    The address is kept, and the page points to the next night with live music instead."""
    btn = '<a class="btn btn-cream" href="new-years-eve.html">New Year’s Eve <span class="ar">→</span></a><a class="btn btn-ghost" href="private-dining.html">Private dining</a>'
    return shell(hero('Music &amp; dancing', 'Live', 'entertainment', 'The next night of live music and dancing at Maroush is New Year’s Eve at Crockers Folly, St John’s Wood.', 'party.jpg', 'soft', btn) + '''
  <section class="section">
    <div class="wrap">
      <div class="head"><div><div class="label">31 December · Crockers Folly</div><h2>New Year’s Eve<br><span class="it">Dine &amp; Dance</span></h2></div>
        <p>See in 2027 with a Lebanese feast, a live singer and two ballet dancers, from 8pm until 3am. £120 a head in the bar, £140 in the Lords Room and the Marble Room.</p></div>
      <p style="margin:0;text-align:center"><a class="btn btn-red" href="new-years-eve.html">See the night and the menu <span class="ar">→</span></a></p>
    </div>
  </section>

  <section class="section lords">
    <div class="wrap" style="display:block">
      <div class="lords-copy" style="margin-bottom:28px"><div class="label">Your own celebration</div><h2>Private dining<br><span class="it">at Crockers Folly</span></h2><p>Planning a party? Tell us about it and the team will help you plan the evening.</p></div>
      <div class="xbook">
        <div><span class="label">Call or email</span><b class="sel"><a href="tel:+442072899898">020 7289 9898</a></b><span class="sel"><a href="mailto:hello@maroush.com">hello@maroush.com</a></span></div>
        <div class="btns"><a class="btn btn-cream" href="private-dining.html">Private dining <span class="ar">→</span></a><a class="btn btn-ghost" href="contact.html">Contact us</a></div>
      </div>
    </div>
  </section>''')


# pages whose live title and description no longer fit
OWN_META = {
    'live-entertainment': ('Live entertainment at Maroush London | Music and dancing',
                           'Live music and dancing at Maroush in London. Next: New Year’s Eve at Crockers Folly, with a live singer and two ballet dancers from 8pm until 3am.'),
}

FESTIVE = """
<!-- Festive pop-up, home page only. The Christmas card stops showing after 25 December, the New Year card after
     31 December, and the pop-up stops altogether once both dates have passed. Closing it hides it for three days. -->
<style>
#festive{position:fixed;inset:0;z-index:120;display:grid;place-items:center;padding:max(16px,env(safe-area-inset-top,0px)) max(16px,env(safe-area-inset-right,0px)) max(16px,env(safe-area-inset-bottom,0px)) max(16px,env(safe-area-inset-left,0px));opacity:0;visibility:hidden;transition:opacity .35s,visibility .35s}
#festive.on{opacity:1;visibility:visible}
#festive .fs-scrim{position:absolute;inset:0;background:rgba(12,12,16,.74)}
#festive .fs-box{position:relative;width:min(880px,100%);max-height:100%;overflow:auto;background:#17171d;color:#fff;border:1px solid rgba(207,166,112,.4);box-shadow:0 30px 90px rgba(0,0,0,.55);transform:translateY(16px);transition:transform .5s cubic-bezier(.2,.7,.2,1)}
#festive.on .fs-box{transform:none}
#festive .fs-head{display:flex;align-items:center;justify-content:space-between;gap:16px;padding:14px 14px 14px 26px}
#festive .fs-head .label{margin:0}
#festive .fs-x{flex:none;width:42px;height:42px;display:grid;place-items:center;border:1px solid rgba(255,255,255,.28);background:none;color:#fff;font:400 24px/1 var(--body);cursor:pointer;transition:background .2s,border-color .2s}
#festive .fs-x:hover,#festive .fs-x:focus-visible{background:var(--red);border-color:var(--red)}
#festive .fs-grid{display:grid;grid-template-columns:1fr 1fr;gap:1px;background:rgba(207,166,112,.35);border-top:1px solid rgba(207,166,112,.35)}
#festive .fs-grid.one{grid-template-columns:1fr}
#festive .fs-card{position:relative;isolation:isolate;display:grid;align-content:end;justify-items:start;min-height:min(440px,62vh);padding:30px 28px;color:#fff;text-decoration:none;overflow:hidden}
#festive .fs-card>img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;z-index:-2;transition:transform 1.2s cubic-bezier(.2,.7,.2,1)}
#festive .fs-card::before{content:"";position:absolute;inset:0;z-index:-1;background:linear-gradient(180deg,rgba(15,15,20,.18) 15%,rgba(15,15,20,.9) 74%)}
#festive .fs-card:hover>img,#festive .fs-card:focus-visible>img{transform:scale(1.045)}
#festive .fs-card .label{margin:0 0 10px}
#festive .fs-card h3{margin:0 0 10px;font-family:var(--display);font-weight:400;font-size:clamp(26px,3.4vw,38px);line-height:1.08;letter-spacing:.05em;text-transform:uppercase;color:#fff;text-wrap:balance}
#festive .fs-card p{margin:0 0 20px;max-width:34ch;font-size:15.5px;line-height:1.5;color:rgba(255,255,255,.9)}
#festive .fs-card .btn{pointer-events:none}
#festive .fs-card:hover .btn{background:#fff;border-color:#fff;color:var(--red)}
#festive .fs-card:focus-visible{outline:2px solid var(--gold);outline-offset:-4px}
@media (max-width:680px){
  #festive .fs-grid{grid-template-columns:1fr}
  #festive .fs-card{min-height:0;padding:74px 20px 20px}
  #festive .fs-card::before{background:linear-gradient(180deg,rgba(15,15,20,.5) 0%,rgba(15,15,20,.9) 62%)}
  #festive .label{font-size:12px;letter-spacing:.22em}
  #festive .fs-card p{margin-bottom:14px;font-size:15px}
  #festive .fs-head{padding:10px 10px 10px 20px}
  .rf #festive .fs-card .btn{padding:13px 20px}
}
@media (prefers-reduced-motion:reduce){#festive,#festive .fs-box,#festive .fs-card>img{transition:none}}
</style>
<div id="festive" hidden>
  <div class="fs-scrim" data-fs-close></div>
  <div class="fs-box" role="dialog" aria-modal="true" aria-labelledby="fsT">
    <div class="fs-head"><div class="label" id="fsT">The festive season at Maroush</div><button class="fs-x" type="button" data-fs-close aria-label="Close">×</button></div>
    <div class="fs-grid">
      <a class="fs-card" href="christmas/" data-fs="christmas" data-until="2026-12-25">
        <img src="assets/lamb-shank.webp" alt="" loading="lazy" style="object-position:50% 82%">
        <div class="label">25 December</div>
        <h3>Christmas Day</h3>
        <p>A Lebanese Christmas feast at Crockers Folly and Beauchamp Place. Set menu £55 per person.</p>
        <span class="btn btn-red">Christmas Day <span class="ar">→</span></span>
      </a>
      <a class="fs-card" href="new-years/" data-fs="new_year" data-until="2026-12-31">
        <img src="assets/room-crockers.webp" alt="" loading="lazy">
        <div class="label">31 December · Crockers Folly</div>
        <h3>New Year’s Eve</h3>
        <p>Dine and dance with a live singer and two ballet dancers, 8pm until 3am. From £120 per person.</p>
        <span class="btn btn-red">New Year’s Eve <span class="ar">→</span></span>
      </a>
    </div>
  </div>
</div>
<script>
(function(){
  var el=document.getElementById('festive');if(!el)return;
  var KEY='maroushFestive',DAYS=3,now=new Date();
  var today=now.getFullYear()+'-'+('0'+(now.getMonth()+1)).slice(-2)+'-'+('0'+now.getDate()).slice(-2);
  var cards=[].slice.call(el.querySelectorAll('.fs-card')),live=0;
  cards.forEach(function(c){if(today>c.getAttribute('data-until')){c.parentNode.removeChild(c)}else live++});
  if(!live)return;
  if(live===1)el.querySelector('.fs-grid').className+=' one';
  try{var t=+localStorage.getItem(KEY);if(t&&now.getTime()-t<DAYS*864e5)return}catch(e){}
  function track(a){try{(window.dataLayer=window.dataLayer||[]).push({event:'festive_popup',festive_action:a})}catch(e){}}
  var last=null;
  function open(){
    var bk=document.getElementById('booking'),mn=document.getElementById('mnav');
    if((bk&&bk.classList.contains('open'))||(mn&&mn.classList.contains('show')))return;
    last=document.activeElement;el.hidden=false;el.offsetWidth;el.classList.add('on');
    document.documentElement.style.overflow='hidden';
    setTimeout(function(){try{el.querySelector('.fs-x').focus({preventScroll:true})}catch(e){}},120);track('view');
  }
  function close(a){
    if(!el.classList.contains('on'))return;
    el.classList.remove('on');document.documentElement.style.overflow='';
    try{localStorage.setItem(KEY,String(Date.now()))}catch(e){}
    setTimeout(function(){el.hidden=true},400);
    if(last&&last.focus)try{last.focus({preventScroll:true})}catch(e){}
    track(a||'close');
  }
  el.addEventListener('click',function(e){
    var c=e.target.closest('.fs-card');
    if(c){try{localStorage.setItem(KEY,String(Date.now()))}catch(x){}track(c.getAttribute('data-fs'));return}
    if(e.target.closest('[data-fs-close]'))close();
  });
  document.addEventListener('keydown',function(e){
    if(!el.classList.contains('on'))return;
    if(e.key==='Escape'){close();return}
    if(e.key==='Tab'){var f=el.querySelectorAll('button,a[href]'),a=f[0],z=f[f.length-1];
      if(e.shiftKey&&document.activeElement===a){e.preventDefault();z.focus()}
      else if(!e.shiftKey&&document.activeElement===z){e.preventDefault();a.focus()}}
  });
  setTimeout(open,1400);
})();
</script>
"""


def add_festive_popup(doc):
    """Home page only: a pop-up for Christmas Day and New Year's Eve. It retires itself after the dates pass."""
    assert '</body>' in doc
    return doc.replace('</body>', FESTIVE + '</body>', 1)


def notfound_page():
    """Shown by the host for any address that does not exist."""
    btn = '<a class="btn btn-cream" href="index.html">Back to the home page <span class="ar">→</span></a><a class="btn btn-ghost" href="menu.html">See the menu</a>'
    return shell(hero('Page not found', 'Sorry, that', 'page has moved', 'The page you were looking for is not here. Try one of these instead.', 'mezze-table.webp', 'soft', btn) + '''
  <section class="section">
    <div class="wrap">
      <div class="head"><div><div class="label">Looking for something?</div><h2>Find your way<br><span class="it">around Maroush</span></h2></div>
        <p>Book a table, see the menu, or find your nearest Maroush.</p></div>
      <p style="margin:0;text-align:center;display:flex;gap:12px;justify-content:center;flex-wrap:wrap"><a class="btn btn-red" href="restaurants.html">Our restaurants <span class="ar">→</span></a><a class="btn btn-ghost" href="menu.html">Menu</a><a class="btn btn-ghost" href="catering.html">Catering</a><a class="btn btn-ghost" href="contact.html">Contact</a></p>
    </div>
  </section>''')


def hide_unconnected_newsletter(doc):
    """The sign-up box is left off the launch site until it has somewhere to send addresses (Mailchimp).
    Give the form in make_refined.py a data-endpoint and it comes back by itself."""
    return re.sub(r'<section class="rnews">(?:(?!</section>).)*data-endpoint=""(?:(?!</section>).)*</section>\n?', '', doc, flags=re.S)


EXTRA = {
    'privacy-policy': (privacy_page, 'frontage.webp'),
    'allergen-and-calorie': (allergen_page, 'mezze-table.webp'),
    'reviews-press': (press_page, 'room-crockers.webp'),
    'the-maroush-feast': (feast_page, 'mezze-spread.webp'),
    'live-entertainment': (live_page, 'party.jpg'),
}

# ---------------------------------------------------------------- blog
MONTHS = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December']


def nice_date(iso):
    d = datetime.date.fromisoformat(iso[:10])
    return f'{d.day} {MONTHS[d.month - 1]} {d.year}'


def post_links(body):
    """Links inside articles point at the live site: make them page links so relink() can place them."""
    def one(m):
        path = m.group(1)
        for slug, target in URLMAP.items():
            if target == path:
                return f'href="{slug}.html{m.group(2) or ""}"'
        if path == '':
            return f'href="index.html{m.group(2) or ""}"'
        return m.group(0)
    return re.sub(r'href="https?://(?:www\.)?maroush\.com/([^"#?]*)(#[^"]*)?"', one, body)


def blog_card(p):
    # article photos still load from the live site's own upload folder: see MIRROR below
    return f'''<a class="bcard" href="blog--{p['slug']}.html"><div class="ph"><img src="{esc(p['img'])}" alt="{esc(p['title'])}" loading="lazy"></div><span class="label">{nice_date(p['pub'])}</span><h3>{esc(p['title'])}</h3><p>{esc(p['desc'])}</p><em>Read more →</em></a>'''


def blog_index():
    cards = ''.join(blog_card(p) for p in POSTS)
    return shell(hero('The Maroush blog', 'Stories', 'from the table', 'Lebanese food stories, dining guides and recipes from London’s original Lebanese restaurant.', 'mezze-table.webp', 'sharp') + f'''
  <section class="section">
    <div class="wrap">
      <div class="bloggrid">{cards}</div>
    </div>
  </section>''')


def blog_post(p, i):
    others = [q for q in POSTS if q['slug'] != p['slug']]
    more = ''.join(blog_card(q) for q in (others[i % len(others):] + others)[:3]) if others else ''
    lead = '' if p.get('imgInBody') else f'<div class="ph postimg"><img src="{esc(p["img"])}" alt="{esc(p["title"])}"></div>'
    return shell(f'''  <section class="hero solo post-hero">
    <div class="hero-bg soft"><img src="{esc(p['img'])}" alt="" aria-hidden="true"></div>
    <div class="wrap">
      <div class="hero-copy">
        <div class="label"><a href="blog.html">Blog</a> · {nice_date(p['pub'])}</div>
        <h1 class="post-title">{esc(p['title'])}</h1>
      </div>
    </div>
  </section>

  <article class="section">
    <div class="wrap">
      <div class="prose">
      {lead}
      {post_links(p['html'])}
      </div>
      <div class="xbook post-cta">
        <div><span class="label">Hungry?</span><b>Book a table at Maroush</b><span>Lebanese cuisine in London since 1981</span></div>
        <div class="btns">{BOOK}<a class="btn btn-ghost" href="menu.html">See the menu</a></div>
      </div>
    </div>
  </article>

  <section class="section" style="padding-top:0">
    <div class="wrap">
      <div class="head"><div><div class="label">Keep reading</div><h2>More from<br><span class="it">the blog</span></h2></div></div>
      <div class="bloggrid">{more}</div>
    </div>
  </section>''')


# ---------------------------------------------------------------- write
def write(path, doc):
    d = os.path.join(OUT, path)
    os.makedirs(d, exist_ok=True)
    open(os.path.join(d, 'index.html'), 'w', encoding='utf-8').write(doc)


def build():
    # SAFETY: since launch (1 December 2026) the live repo, thewondergroup/maroush2, has been edited directly:
    # cookie consent banner, structured data, breadcrumbs, new blog posts and menu PDFs. None of that is in this
    # generator, so rebuilding over the live repo would wipe it. Edit the live repo's files directly instead.
    # Building into another folder (for a preview) is fine.
    if os.path.exists(os.path.join(OUT, 'assets', 'consent.js')) and '--overwrite-live' not in sys.argv:
        sys.exit('STOPPED: ' + OUT + ' holds work made directly on the live site since launch (consent banner, structured '
                 'data, newer blog posts). Rebuilding would wipe it. Edit that repo directly, or build into another folder.')
    os.makedirs(OUT, exist_ok=True)
    # clear what a previous build wrote (keeps .git, README and anything else)
    for f in glob.glob(os.path.join(OUT, '*.html')):
        os.remove(f)
    for d in set(p.split('/')[0] for p in URLMAP.values() if p) | {'assets'}:
        shutil.rmtree(os.path.join(OUT, d), ignore_errors=True)
    built = {}

    # 1. the designed pages, moved to their live addresses
    for f in sorted(glob.glob(os.path.join(SRC, '*.html'))):
        slug = os.path.basename(f)[:-5]
        path = URLMAP[slug]
        doc = footer_links(open(f, encoding='utf-8').read())
        live = LIVE_META.get('/' + path) if slug in KEEP_LIVE_META else None
        doc = set_meta(doc, path, live and live['title'], live and live['desc'])
        built[path] = relink(doc, path)

    # 2. the pages only the live site had
    for slug, (fn, image) in EXTRA.items():
        path = URLMAP[slug]
        title, desc = OWN_META.get(slug) or (LIVE_META['/' + path]['title'], LIVE_META['/' + path]['desc'])
        doc = set_meta(footer_links(fn()), path, title, desc, image)
        built[path] = relink(doc, path)

    # 3. the blog
    if POSTS:
        live = LIVE_META['/blog/']
        built['blog/'] = relink(set_meta(footer_links(blog_index()), 'blog/', live['title'], live['desc']), 'blog/')
        for i, p in enumerate(POSTS):
            path = URLMAP['blog--' + p['slug']]
            doc = set_meta(footer_links(blog_post(p, i)), path, p.get('seoTitle') or p['title'], p['desc'], p['img'])
            doc = doc.replace('<meta property="og:type" content="website">', f'<meta property="og:type" content="article">\n<meta property="article:published_time" content="{p["pub"]}">')
            built[path] = relink(doc, path)

    for path, doc in built.items():
        doc = add_tracking(hide_unconnected_newsletter(doc))
        built[path] = add_festive_popup(doc) if path == '' else doc
        write(path, built[path])

    # the "page not found" page. It can be shown at any address, so its links are worked out from the site root.
    nf = relink(set_meta(footer_links(notfound_page()), '', 'Page not found | Maroush', 'Sorry, that page is not here. Book a table, see the menu or find your nearest Maroush.'), '')
    nf = re.sub(r'<link rel="canonical"[^>]*>\n|<meta property="og:url"[^>]*>\n', '', nf)
    nf = nf.replace('<meta charset="utf-8">\n', '<meta charset="utf-8">\n<base href="/">\n<meta name="robots" content="noindex">\n', 1)
    nf = add_tracking(hide_unconnected_newsletter(nf))
    open(os.path.join(OUT, '404.html'), 'w', encoding='utf-8').write(nf)
    extra_docs = [nf]

    # assets: only what the pages use
    used = set()
    for doc in list(built.values()) + extra_docs:
        used |= set(re.findall(r'assets/([\w\-./]+\.\w+)', doc))
    for css in [u for u in list(used) if u.endswith(('.css', '.js'))]:
        t = open(os.path.join(ROOT, 'assets', css), encoding='utf-8').read()
        used |= set(re.findall(r'url\(["\']?([\w\-.]+\.(?:woff2?|png|jpg|webp|svg))', t))
    missing = []
    for u in sorted(used):
        s = os.path.join(ROOT, 'assets', u)
        if not os.path.exists(s):
            missing.append(u); continue
        os.makedirs(os.path.dirname(os.path.join(OUT, 'assets', u)), exist_ok=True)
        shutil.copy(s, os.path.join(OUT, 'assets', u))

    # sitemap and robots, as the live site has
    today = datetime.date.today().isoformat()
    urls = ''.join(f'  <url><loc>{SITE}/{p}</loc><lastmod>{today}</lastmod></url>\n' for p in sorted(built))
    open(os.path.join(OUT, 'sitemap.xml'), 'w', encoding='utf-8').write(
        '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + urls + '</urlset>\n')
    open(os.path.join(OUT, 'robots.txt'), 'w').write(f'User-agent: *\nAllow: /\n\nSitemap: {SITE}/sitemap.xml\n')
    open(os.path.join(OUT, '.nojekyll'), 'w').close()

    have = set('/' + p for p in built)
    gone = [p for p in LIVE_PATHS if p not in have]
    print(f'pages written: {len(built)}  assets: {len(used) - len(missing)}')
    print(f'live addresses covered: {len(LIVE_PATHS) - len(gone)} of {len(LIVE_PATHS)}')
    if gone:
        print('  not yet built:', len([g for g in gone if g.startswith("/blog/")]), 'blog addresses,', [g for g in gone if not g.startswith('/blog/')])
    # files copied from the live site go in at the same paths
    held = 0
    for d, _, files in os.walk(LIVE_FILES):
        for f in files:
            rel = os.path.relpath(os.path.join(d, f), LIVE_FILES)
            os.makedirs(os.path.dirname(os.path.join(OUT, rel)), exist_ok=True)
            shutil.copy(os.path.join(d, f), os.path.join(OUT, rel)); held += 1
    print('files kept at their live addresses:', held)
    # the allergen PDF: printed QR codes in the restaurants open this exact address, so it has to sit at the same path
    pdf = ALLERGEN_PDF.replace(SITE + '/', '')
    print('allergen PDF for the QR codes:', 'in place' if os.path.exists(os.path.join(OUT, pdf)) else 'NOT YET COPIED to ' + pdf)
    if missing:
        print('  MISSING ASSETS:', missing)
    if unknown:
        print('  UNKNOWN PAGE LINKS:', sorted(unknown))


if __name__ == '__main__':
    build()
