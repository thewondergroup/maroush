"""Builds the "refined" copy of the site into /refined, from the built pages in the repo root.

This version follows the look and layout of the live maroush.com site (dark utility bar with red
blocks, centred logo over a photo header, bold serif capitals, white cards overlapping photographs)
and tidies it up. Same inner pages and content as the other two versions; the homepage follows the
live homepage section by section. Look: assets/refined.css (on top of site.css and classic.css).
"""
import os, glob, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'refined'); os.makedirs(OUT, exist_ok=True)
UBER = 'https://www.ubereats.com/gb/brand-city/london-eng/maroush'
IG = '<svg viewBox="0 0 24 24" aria-hidden="true"><rect x="3.5" y="3.5" width="17" height="17" rx="4.5" fill="none" stroke="currentColor" stroke-width="1.7"/><circle cx="12" cy="12" r="4" fill="none" stroke="currentColor" stroke-width="1.7"/><circle cx="17.2" cy="6.8" r="1.1"/></svg>'
FB = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M14 8.5V7c0-.8.5-1 1-1h2V3h-2.5C11.9 3 10.5 4.7 10.5 7v1.5h-2v3h2V21H14v-9.5h2.6l.4-3H14z"/></svg>'

UBAR = f'''<div class="ubar">
  <div class="ub-soc"><a href="https://www.instagram.com/maroush/" target="_blank" rel="noopener" aria-label="Maroush on Instagram">{IG}</a><a href="https://www.facebook.com/maroushgroup" target="_blank" rel="noopener" aria-label="Maroush on Facebook">{FB}</a><b class="ub-since">Lebanese cuisine since 1981</b></div>
  <div class="ub-act"><a class="ub-link" href="{UBER}" target="_blank" rel="noopener">Delivery &amp; collection</a><button class="ub-red" type="button" data-book>Book a table</button></div>
</div>
'''

I = {'pin': '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 21s7-6.1 7-11.5a7 7 0 00-14 0C5 14.9 12 21 12 21z"/><circle cx="12" cy="9.5" r="2.5"/></svg>',
     'ppl': '<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="8" r="3.6"/><path d="M4.5 20c.6-3.8 3.6-6 7.5-6s6.9 2.2 7.5 6"/></svg>',
     'cal': '<svg viewBox="0 0 24 24" aria-hidden="true"><rect x="3.5" y="5" width="17" height="15" rx="1"/><path d="M3.5 10h17M8 3v4M16 3v4"/></svg>',
     'clk': '<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="8.5"/><path d="M12 7.5V12l3 2"/></svg>'}

SIT = [('crockers-folly', 'Crockers Folly', 'St John’s Wood'), ('beauchamp-place', 'Beauchamp Place', 'Knightsbridge'), ('earls-court', 'Earls Court', 'Earls Court')]
GO = [('edgware-road', 'Edgware Road', 'Marble Arch'), ('kings-road', 'Kings Road', 'Chelsea'), ('high-street-kensington', 'High Street Kensington', 'Kensington')]
POSTER = {'crockers-folly': 'crockers.jpg', 'beauchamp-place': 'beauchamp.jpg', 'earls-court': 'earls.jpg',
          'edgware-road': 'wraps.jpg', 'kings-road': 'kings.jpg', 'high-street-kensington': 'hsk.jpg'}

def links(rows): return ''.join(f'<a href="{s}.html">{n.replace("High Street", "High St")}</a>' for s, n, a in rows)

HOME = f'''<main>
  <section class="rhero">
    <div class="slide" style="background-image:url(../assets/mixed-grill.webp)"></div>
    <div class="slide" style="background-image:url(../assets/mezze-table.webp)"></div>
    <div class="slide" style="background-image:url(../assets/charcoal.webp)"></div>
    <div class="rhero-in">
      <div class="label">Lebanese cuisine · since 1981</div>
      <h1>The original Lebanese dining experience in London</h1>
      <div class="rrule" aria-hidden="true"></div>
      <form class="bkbar" id="bkbar" aria-label="Find a table">
        <label>{I['pin']}<select id="bkWhere" aria-label="Restaurant"><option value="">Select a restaurant</option><option value="105027">Crockers Folly, St John’s Wood</option><option value="245472">Beauchamp Place, Knightsbridge</option><option value="192396">Earls Court</option></select></label>
        <label>{I['ppl']}<select id="bkSize" aria-label="Guests"><option value="1">1 person</option><option value="2" selected>2 people</option><option value="3">3 people</option><option value="4">4 people</option><option value="5">5 people</option><option value="6">6 people</option><option value="7">7 people</option><option value="8">8 people</option><option value="9">9 people</option><option value="10">10 people</option></select></label>
        <label>{I['cal']}<input type="date" id="bkDate" aria-label="Date"></label>
        <label>{I['clk']}<select id="bkTime" aria-label="Time"><option>19:00</option><option>12:00</option><option>12:30</option><option>13:00</option><option>13:30</option><option>14:00</option><option>18:00</option><option>18:30</option><option>19:30</option><option>20:00</option><option>20:30</option><option>21:00</option><option>21:30</option><option>22:00</option></select></label>
        <button type="submit">Find a table</button>
      </form>
      <a class="btn btn-red" href="{UBER}" target="_blank" rel="noopener">Collection &amp; delivery</a>
    </div>
    <div class="rcue" aria-hidden="true"></div>
  </section>

  <section class="rsec">
    <div class="rwrap rintro rv">
      <p>Founded in 1981 by Marouf Abouzaki, Maroush prides itself on serving some of the finest Lebanese cuisine available in London.</p>
      <blockquote class="rquote">Everything is dazzlingly fresh, beguilingly fragrant, exotic yet earthy.<cite>AA Gill, on Maroush</cite></blockquote>
      <p>Our restaurants will stimulate and delight your senses. Close your eyes as you savour this fantastic food and drink, and you’ll feel you’ve stepped into the heart of Beirut.</p>
    </div>
  </section>

  <section class="rsec" style="padding-top:0">
    <div class="rwrap rduo rv">
      <div class="rduo-ph"><img src="../assets/kebab-platter.webp" alt="Mixed grill with rice and salad" loading="lazy"><img src="../assets/mezze-spread.webp" alt="A table of Lebanese mezze" loading="lazy"></div>
      <div class="rcard">
        <div class="label">Discover</div>
        <h2>Our restaurants</h2>
        <p>We have six restaurants across London. Select your favourite:</p>
        <div class="rlinks">{links(SIT + GO)}</div>
        <button class="btn btn-red" type="button" data-book>Book a table</button>
      </div>
    </div>
  </section>

  <section class="rsec" style="padding-top:0">
    <div class="rwrap">
      <div class="rhead rv"><div class="label">This season</div><h2>What’s on at Maroush</h2></div>
      <div class="rnow rv">
        <a href="lunch.html"><img src="../assets/mezze.webp" alt="" loading="lazy"><div><b>Lunch offer</b><small>Two courses £14.95, three for £19.95. Monday to Thursday.</small><em>See the lunch menu →</em></div></a>
        <a href="christmas.html"><img src="../assets/lamb-shank.webp" alt="" loading="lazy"><div><b>Christmas Day</b><small>Every Maroush is open. Festive set menu £55 a head.</small><em>See the Christmas menu →</em></div></a>
        <a href="new-years-eve.html"><img src="../assets/room-crockers.webp" alt="" loading="lazy"><div><b>New Year’s Eve</b><small>Dine and dance at Crockers Folly. From £120 a head.</small><em>See New Year’s Eve →</em></div></a>
      </div>
    </div>
  </section>

  <section class="rsec" style="padding-top:0">
    <div class="rwrap">
      <div class="rhead rv"><div class="label">Featured in</div></div>
      <div class="rpress rv">
        <div><b>Time Out London</b><q>It’s among the best meat-based meals I have ever eaten.</q></div>
        <div><b>The Times</b><q>Unbelievably good.</q></div>
        <div><b>The Guardian</b><q>Absolutely worth the journey.</q></div>
        <div><b>OpenTable Diners’ Choice</b><q>The best.</q></div>
      </div>
    </div>
  </section>

  <section class="rsec" style="padding-top:0">
    <div class="rwrap rduo flip rv">
      <div class="rcard">
        <div class="label">Serving since 1981</div>
        <h2>Our story</h2>
        <p>The original Maroush restaurant was opened by Marouf &amp; Houda Abouzaki back in 1981. This Edgware Road stalwart is even more popular today than it was back then.</p>
        <a class="btn btn-red" href="about.html">Read our story</a>
      </div>
      <div class="rduo-ph"><img src="../assets/shawarma-carving.webp" alt="Shawarma carved from the spit" loading="lazy"><img src="../assets/wraps.jpg" alt="A Maroush shawarma wrap" loading="lazy"></div>
    </div>
  </section>

  <div class="rstrip rv">
    <figure><img src="../assets/chef.webp" alt="A Maroush chef" loading="lazy"></figure>
    <figure><img src="../assets/shawarma-spit.webp" alt="Shawarma on the spit" loading="lazy"></figure>
    <figure><img src="../assets/mezze-table.webp" alt="Cold and hot mezze" loading="lazy"></figure>
    <figure><img src="../assets/wine.webp" alt="Lebanese wine" loading="lazy"></figure>
    <figure><img src="../assets/kibbeh.webp" alt="Kibbeh" loading="lazy"></figure>
    <figure><img src="../assets/lamb-shank.webp" alt="Lamb shank with rice" loading="lazy"></figure>
    <figure><img src="../assets/moutabal.webp" alt="Moutabal" loading="lazy"></figure>
  </div>

  <section class="rsec">
    <div class="rwrap rmenus rv">
      <h2>Our menus</h2>
      <div>
        <a class="btn btn-red" href="menu.html">Main menu</a>
        <a class="btn btn-red" href="lunch.html">Lunch offer</a>
        <a class="btn btn-red" href="https://www.maroush.com/wp-content/uploads/2024/07/Cocktail-menu-October-23-1.pdf" target="_blank" rel="noopener">Drinks</a>
        <a class="btn btn-red" href="https://www.maroush.com/wp-content/uploads/2026/02/V2-Wine-List-Feb-2026.pdf" target="_blank" rel="noopener">Wine list</a>
      </div>
    </div>
  </section>

  <section class="rsec" style="padding-top:0">
    <div class="rwrap rduo rv">
      <div class="rloc">{''.join(f'<a href="{s}.html"><img src="../assets/{POSTER[s]}" alt="" loading="lazy"><span>{n}</span></a>' for s, n, a in SIT + GO)}</div>
      <div class="rcard dark">
        <div class="label">Discover</div>
        <h2>Our locations</h2>
        <p>Three restaurants to sit down in and three shawarma and juice bars. Just pick your favourite.</p>
        <a class="btn btn-red" href="restaurants.html">All locations</a>
      </div>
    </div>
  </section>

  <section class="rsplit bw rv">
    <figure><img src="../assets/founder.webp" alt="Marouf Abouzaki, founder of Maroush, at work in the kitchen" loading="lazy"></figure>
    <div>
      <h2>A word from our founder</h2>
      <div class="rrule" aria-hidden="true"></div>
      <p>“Welcome to Maroush. It is with great pride and pleasure that I invite you to experience the heart and soul of Lebanon through our cuisine. Our journey began with a simple passion for sharing the authentic flavours of our homeland, and it is a privilege to continue this tradition with you.</p>
      <p>We have carefully crafted an ambiance that reflects the warm hospitality of Lebanon, where every dish tells a story. Thank you for choosing Maroush. We hope your dining experience is unforgettable.”</p>
      <div class="rsign">Marouf Abouzaki, Founder</div>
      <button class="btn btn-red" type="button" data-book>Book a table</button>
    </div>
  </section>

  <section class="rsplit flip rv">
    <figure><img src="../assets/lunch-outdoor.webp" alt="A Maroush table laid for a party" loading="lazy"></figure>
    <div>
      <h2>Events &amp; catering</h2>
      <div class="rrule" aria-hidden="true"></div>
      <p>Maroush brings the authentic taste of Lebanon to your special occasion. From lavish weddings and corporate events to private parties and product launches, we tailor our menus to suit every palate and preference.</p>
      <p>Our chefs prepare each dish using the finest ingredients. Let Maroush elevate your event to extraordinary heights.</p>
      <a class="btn btn-red" href="catering.html">Enquire now</a>
    </div>
  </section>
</main>
<a id="bkGo" target="_blank" rel="noopener" hidden></a>
<script>
/* Find a table: sends the choice straight to OpenTable, the same booking system the live site uses */
(function(){{
  var d=document.getElementById('bkDate'),f=document.getElementById('bkbar');
  if(d){{var t=new Date();d.value=t.getFullYear()+'-'+('0'+(t.getMonth()+1)).slice(-2)+'-'+('0'+t.getDate()).slice(-2);d.min=d.value}}
  if(f)f.addEventListener('submit',function(e){{e.preventDefault();
    var w=document.getElementById('bkWhere');
    if(!w.value){{w.parentNode.classList.add('need');w.focus();return}}
    var u='https://www.opentable.co.uk/restref/client/?rid='+w.value+'&restref='+w.value+'&partysize='+document.getElementById('bkSize').value+
      '&datetime='+encodeURIComponent(d.value+'T'+document.getElementById('bkTime').value)+'&lang=en-GB&ot_source=Restaurant%20website';
    var a=document.getElementById('bkGo');a.href=u;a.click();
  }});
  var w=document.getElementById('bkWhere');if(w)w.addEventListener('change',function(){{w.parentNode.classList.remove('need')}});
}})();
</script>

'''

NEWS = '''<section class="rnews">
  <img src="../assets/bar-glass.webp" alt="" aria-hidden="true" loading="lazy">
  <div class="rwrap">
    <h2>Join our newsletter</h2>
    <p>Find out about exclusive events and specials.</p>
    <form class="form" data-endpoint="" data-fallback="hello@maroush.com" novalidate>
      <input type="email" name="email" id="newsEmail" placeholder="Email address" aria-label="Email address" required>
      <button type="submit">Sign up</button>
    </form>
    <p class="form-msg" role="status"></p>
  </div>
</section>
'''

FOOT = f'''<footer class="rfoot">
  <div class="rwrap">
    <div class="rfoot-g">
      <div><h4>Locations</h4>
        <a href="restaurants.html">Restaurants</a><a href="crockers-folly.html">St John’s Wood</a><a href="beauchamp-place.html">Beauchamp Place</a><a href="earls-court.html">Earls Court</a><a href="edgware-road.html">Edgware Road</a><a href="kings-road.html">Kings Road</a><a href="high-street-kensington.html">High Street Kensington</a>
      </div>
      <div><h4>Site</h4>
        <a href="about.html">About</a><a href="menu.html">Menu</a><a href="lunch.html">Lunch offer</a><a href="christmas.html">Christmas Day</a><a href="new-years-eve.html">New Year’s Eve</a><a href="private-dining.html">Private dining</a><a href="catering.html">Events &amp; catering</a><a href="contact.html">Contact</a>
      </div>
      <div><h4>Contact</h4>
        <a href="tel:+442077233666">020 7723 3666</a><a href="mailto:hello@maroush.com">hello@maroush.com</a><a href="{UBER}" target="_blank" rel="noopener">Delivery &amp; collection</a>
      </div>
      <div><h4>Follow</h4>
        <div class="soc"><a href="https://www.instagram.com/maroush/" target="_blank" rel="noopener" aria-label="Instagram">{IG}</a><a href="https://www.facebook.com/maroushgroup" target="_blank" rel="noopener" aria-label="Facebook">{FB}</a></div>
      </div>
    </div>
    <div class="rfoot-b"><img src="../assets/logo-cream.png" alt="Maroush, Lebanese cuisine since 1981"><small>© Maroush 1981–2026 · Halal · Vegetarian and gluten-free options</small></div>
  </div>
</footer>'''

# Photo for each inner-page header. Landscape photographs stay sharp across a wide screen;
# pages not listed keep their own picture with a slight soft focus.
BG = {'crockers-folly': 'crockers-hero.webp', 'beauchamp-place': 'mezze-table.webp', 'earls-court': 'pastries.webp',
      'edgware-road': 'charcoal.webp', 'kings-road': 'grill-flames.webp', 'high-street-kensington': 'lunch-outdoor.webp',
      'menu': 'mezze-table.webp', 'restaurants': 'frontage.webp', 'contact': 'lunch-outdoor.webp',
      'about': 'frontage.webp', 'catering': 'mezze-table.webp', 'lunch': 'fattoush.webp'}

def inner_hero(s, slug):
    m = re.search(r'<section class="hero (rest|solo)">', s)
    if not m: return s
    b = s.index('</section>', m.end())
    if slug in BG:
        bg, kind = f'<img src="../assets/{BG[slug]}" alt="" aria-hidden="true">', 'sharp'
    else:
        art = re.search(r'<div class="hero-art">.*?<img[^>]*?src="([^"]+)"', s[m.end():b], re.S)
        bg, kind = f'<img src="{art.group(1) if art else "../assets/mezze-table.webp"}" alt="" aria-hidden="true">', 'soft'
    return s[:m.end()] + f'\n    <div class="hero-bg {kind}">{bg}</div>' + s[m.end():]

def split_header(s, slug=''):
    """Logo in the centre with the menu either side: Restaurants, Menu, Christmas, New Year's Eve | logo | the rest, then Contact."""
    a = s.index('<header class="top"'); b = s.index('</header>', a)
    h = s[a:b]
    logo = re.search(r'\s*<a class="logo".*?</a>', h, re.S).group(0)
    n0 = h.index('<nav class="nav"'); n1 = h.index('</nav>', n0) + len('</nav>')
    inner = h[h.index('>', n0) + 1:n1 - len('</nav>')]
    cut = inner.rfind('<a href="private-dining.html"')
    left, right = inner[:cut].rstrip(), inner[cut:].rstrip()
    cur = ' aria-current="page"' if slug == 'contact' else ''
    right += f'\n      <a href="contact.html"{cur}>Contact</a>'
    new = (f'<nav class="nav nav-l" aria-label="Main">{left}\n    </nav>{logo}\n'
           f'    <nav class="nav nav-r" aria-label="More">\n      {right}\n    </nav>')
    h = h.replace(logo, '', 1)
    n0 = h.index('<nav class="nav"'); n1 = h.index('</nav>', n0) + len('</nav>')
    h = h[:n0] + new + h[n1:]
    # the Menu button sits on the left on phones; the bar's own button just says Book
    mb = re.search(r'\s*<button class="menu-btn".*?</button>', h, re.S).group(0)
    h = h.replace(mb, '', 1).replace('<nav class="nav nav-l"', mb.strip() + '\n    <nav class="nav nav-l"', 1)
    h = h.replace('data-book>Book a table</button>', 'data-book>Book</button>', 1)
    return s[:a] + h + s[b:]

FONTS = '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Gloock&family=Nunito+Sans:ital,opsz,wght@0,6..12,400;0,6..12,600;0,6..12,700;1,6..12,400&display=swap">'

for f in glob.glob(os.path.join(ROOT, '*.html')):
    name = os.path.basename(f); slug = name[:-5]
    s = open(f).read()
    s = re.sub(r'(src|href|poster)="assets/', r'\1="../assets/', s)
    s = s.replace('<link rel="stylesheet" href="../assets/site.css">',
                  '<link rel="stylesheet" href="../assets/site.css">\n<link rel="stylesheet" href="../assets/classic.css">\n' + FONTS + '\n<link rel="stylesheet" href="../assets/refined.css">')
    s = re.sub(r'<a class="announce".*?</a>\s*', '', s, count=1, flags=re.S)
    s = re.sub(r'(<a class="mfeat"[^>]*>\s*<div class="ph">)<video[^>]*></video>', r'\1<img src="../assets/room-crockers.webp" alt="The Lords Dining Room at Crockers Folly">', s)
    s = split_header(s, slug)
    s = s.replace('<header class="top"', UBAR + '<header class="top"', 1)
    s = re.sub(r'<footer>.*?</footer>', lambda m: NEWS + FOOT, s, count=1, flags=re.S)
    if name == 'index.html':
        a = s.index('<main>'); b = s.index('</main>') + len('</main>')
        s = s[:a] + HOME + s[b:]
        s = s.replace('<body>', '<body class="rf rf-home">', 1)
    else:
        s = inner_hero(s, slug).replace('<body>', '<body class="rf">', 1)
    assert 'class="rf' in s, name
    open(os.path.join(OUT, name), 'w').write(s)
print('refined pages:', len(glob.glob(os.path.join(OUT, '*.html'))))
