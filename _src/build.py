#!/usr/bin/env python3
"""Welli site at clubwelli.com (GitHub Pages from main /).
Pages are written to the repo root from the templates in this file. Run: python3 _src/build.py

2026-12-18 rebuild to the Welli Brand Development Handoff (heritage wellness direction) and the
Welli Partner Overview (Dec 2026):
  - One umbrella brand, four ways in: Welli Health (welli.health), Welli Method, Club Welli, Live Welli, plus the Shop.
  - Palette: heritage #214574, cornflower #7597C5, ivory #F7F2E8, sage #8C9F86, powder #CFDBF4, charcoal #303630.
  - Type: Manrope (UI and body) + Source Serif 4 (editorial headings), per the handoff's candidate pairing.
  - Copy uses the founder-approved lines (A life well lived. / Being well allows you to experience more of life.)
    plus handoff suggestions. Suggested slogans are not final; check before commercial use.
  - No prices, no clinical claims. Wellness practices complement clinical care; they never replace it.
Kit: each page posts to its own Kit form (KIT_FORMS). Old URLs /events /coaching /apparel redirect."""
import os, re
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# Kit form IDs (created 2026-12-17; the form names in Kit still say events/coaching/apparel).
KIT_FORMS = {"home": "10350922", "club": "10350927", "method": "10350930", "shop": "10350931", "journal": "10350922"}
HEALTH_URL = "https://welli.health"

def layout(root, title, desc, current, body, theme="ivory"):
    def nav(href, label, key, ext=False):
        cur = ' aria-current="page"' if key == current else ''
        cls = ' class="ext"' if ext else ''
        return f'<a{cls} href="{href}"{cur}>{label}</a>'
    return f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<meta name="robots" content="noindex, nofollow">
<meta name="theme-color" content="#F7F2E8">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<link rel="icon" href="{root}assets/brand/favicon.svg" type="image/svg+xml">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Manrope:wght@400;500;600;700;800&family=Source+Serif+4:ital,opsz,wght@0,8..60,400;0,8..60,500;0,8..60,600;1,8..60,400&display=swap" rel="stylesheet">
<link rel="stylesheet" href="{root}assets/club.css">
</head>
<body class="theme-{theme}">
<header class="site-header">
  <div class="wrap">
    <a class="badge-link" href="{root}" aria-label="Welli home"><img src="{root}assets/brand/badge-heritage.svg" alt="Club Welli" width="52" height="52"></a>
    <nav class="nav" aria-label="Main">
      {nav(HEALTH_URL, "Health", "health", True)}
      {nav(root + "method/", "Method", "method")}
      {nav(root + "club/", "Club", "club")}
      {nav(root + "journal/", "Journal", "journal")}
      {nav(root + "shop/", "Shop", "shop")}
    </nav>
  </div>
</header>
<main>
{body}
</main>
<footer class="site-footer">
  <div class="wrap">
    <div class="footer-grid">
      <div>
        <img src="{root}assets/brand/welli-ivory.svg" alt="Welli" width="180" height="77">
        <p class="footer-motto">A life well lived.</p>
      </div>
      <nav aria-label="Footer">
        <a href="{HEALTH_URL}">Welli Health</a><a href="{root}method/">Welli Method</a><a href="{root}club/">Club Welli</a><a href="{root}journal/">Live Welli</a><a href="{root}shop/">Shop</a>
      </nav>
    </div>
    <p class="fine">Starting in Park City, Heber Valley and greater Salt Lake City. Wellness practices and coaching complement clinical care; they never replace it. Clinical care is offered only through Welli Health. &copy; 2026 Welli. All rights reserved.</p>
  </div>
</footer>
<script>
document.querySelectorAll('form.signup-form').forEach(function (f) {{
  f.addEventListener('submit', function (e) {{
    e.preventDefault();
    var email = f.querySelector('input[type=email]').value.trim(); if (!email) return;
    var id = f.getAttribute('data-kit-form');
    var done = function () {{ f.outerHTML = '<p class="signup-done">Thank you. You are on the Welli List.</p>'; }};
    if (!id) return done();
    var body = new FormData(); body.append('email_address', email);
    fetch('https://app.kit.com/forms/' + id + '/subscriptions', {{ method: 'POST', body: body, mode: 'no-cors' }}).then(done, done);
  }});
}});
</script>
</body>
</html>
'''

def signup(tag, heading, text, button="Join the Welli List"):
    return f'''<section class="section signup" id="join">
  <div class="wrap">
    <span class="eyebrow">The Welli List</span>
    <h2>{heading}</h2>
    <p class="lead">{text}</p>
    <form class="signup-form" data-kit-form="{KIT_FORMS[tag]}"><input type="email" name="email" placeholder="Your email" aria-label="Email address" required><button class="btn btn-ivory" type="submit">{button}</button></form>
    <p class="signup-note">Free. Stories, discoveries, event news and first access to tickets.</p>
  </div>
</section>'''

def page_hero(root, eyebrow, h1, sub, photo, alt, tone="cornflower"):
    return f'''<section class="page-hero tone-{tone}">
  <div class="wrap page-hero-grid">
    <div>
      <span class="eyebrow">{eyebrow}</span>
      <h1>{h1}</h1>
      <p class="lead">{sub}</p>
      <div class="cta-row"><a class="btn btn-heritage" href="#join">Join the Welli List</a></div>
    </div>
    <img src="{root}assets/photos/{photo}" alt="{alt}">
  </div>
</section>'''

def cards(items, cls="card-grid"):
    return f'<div class="{cls}">' + "".join(f'<article class="card"><h3>{t}</h3><p>{d}</p></article>' for t, d in items) + '</div>'

# ---------------------------------------------------------------- Home (Welli)
HOME = f'''<section class="intro" aria-label="A life well lived">
  <div class="wrap">
    <video id="intro" src="./assets/video/club-intro.mp4" poster="./assets/video/club-intro-start.jpg" muted playsinline autoplay preload="auto" aria-label="A Life Well Lived becomes the Welli logo"></video>
  </div>
  <div class="intro-copy">
    <h1>A life well lived.</h1>
    <p>Being well allows you to experience more of life.</p>
    <div class="cta-row"><a class="btn btn-heritage" href="#ways">Explore Welli</a><a class="btn btn-line" href="#join">Join the Welli List</a></div>
  </div>
</section>

<section class="section philosophy" aria-labelledby="phil-h">
  <div class="wrap phil-grid">
    <div>
      <span class="eyebrow">Our philosophy</span>
      <h2 id="phil-h">Life is meant to be lived, not just optimized.</h2>
      <p class="lead">Wellness is not the finish line, and you are not a project to finish. Health, movement, self-understanding and good company make more of life available to you. More joy, more presence, more play, more adventure.</p>
      <p class="lead">Take your health seriously. Take life a little less seriously.</p>
    </div>
    <div class="best-of-both">
      <article><span class="mini">Depth</span><p>Personal growth, honest conversation and finding out what lies underneath.</p></article>
      <article><span class="mini">Enjoyment</span><p>Moving, exploring, meeting interesting people, celebrating and making memories.</p></article>
      <p class="both-line">Welli lives where the two meet.</p>
    </div>
  </div>
</section>

<section class="section ways" id="ways" aria-labelledby="ways-h">
  <div class="wrap">
    <span class="eyebrow">One brand, four ways in</span>
    <h2 id="ways-h">Enter anywhere. Go as far as you like.</h2>
    <p class="lead">No one has to do everything. Start with whatever feels right.</p>
    <div class="way-grid">
      <a class="way" href="{HEALTH_URL}"><img src="./assets/photos/calm-woman.jpg" alt="Woman resting in a quiet garden" loading="lazy"><div><span class="mini">The science of living well</span><h3>Welli Health</h3><p>Physician-led care built around you, with a focus on prevention, metabolic health and hormones.</p><span class="go">Visit Welli Health &rarr;</span></div></a>
      <a class="way" href="./method/"><img src="./assets/photos/yoga-group.jpg" alt="Group stretching together outdoors" loading="lazy"><div><span class="mini">The practice of living well</span><h3>Welli Method</h3><p>Breathwork, meditation and coaching that give you tools for the ups and downs of life.</p><span class="go">Explore Welli Method &rarr;</span></div></a>
      <a class="way" href="./club/"><img src="./assets/photos/run-group.jpg" alt="Friends running together on a trail" loading="lazy"><div><span class="mini">The experience of living well</span><h3>Club Welli</h3><p>Run clubs, sauna and cold plunge, dinners, music and trips with people you will be glad you met.</p><span class="go">Explore Club Welli &rarr;</span></div></a>
      <a class="way" href="./journal/"><img src="./assets/photos/meal-group.jpg" alt="Friends sharing a meal outdoors" loading="lazy"><div><span class="mini">The exploration of living well</span><h3>Live Welli</h3><p>Stories, research made clear, good finds and conversations about living well.</p><span class="go">Read Live Welli &rarr;</span></div></a>
    </div>
  </div>
</section>

<section class="section feature" aria-labelledby="reset-h">
  <div class="wrap feature-grid">
    <img src="./assets/photos/hike-group.jpg" alt="Group of friends together outdoors" loading="lazy">
    <div>
      <span class="eyebrow">Club Welli presents</span>
      <h2 id="reset-h">The Reset Social</h2>
      <p class="feature-sub">An afternoon well spent.</p>
      <p>Our first signature event. A small, hand-picked group, a little breathwork, optional sauna and cold plunge, good music and better conversation. Park City or Heber Valley, Utah.</p>
      <div class="cta-row"><a class="btn btn-heritage" href="./club/">See what to expect</a></div>
    </div>
  </div>
</section>

<section class="section shop-teaser" aria-labelledby="shop-h">
  <div class="wrap shop-teaser-grid">
    <div>
      <span class="eyebrow">The Welli Shop</span>
      <h2 id="shop-h">More life, please.</h2>
      <p class="lead">Soft layers and caps with the Welli mark, made for the trail, the table and everything between. The first pieces are on the way.</p>
      <div class="cta-row"><a class="btn btn-heritage" href="./shop/">Preview the shop</a></div>
    </div>
    <img src="./assets/merch/crew-women-chest.jpg" alt="Oatmeal crewneck with the Welli wordmark across the chest" loading="lazy">
  </div>
</section>

{signup("home", "Be the first to know", "Welli is just getting started in Park City, Heber Valley and greater Salt Lake City. Join the list for stories, event invitations and first access to tickets.")}

<script>
/* Intro plays once, then holds on the logo. Reduced motion shows the logo frame. */
(function () {{
  var v = document.getElementById('intro'); if (!v) return;
  var end = './assets/video/club-intro-end.jpg';
  function showEnd() {{ v.pause(); v.poster = end; if (v.readyState >= 1) v.currentTime = Math.max(0, v.duration - 0.05); else v.addEventListener('loadedmetadata', function () {{ v.currentTime = Math.max(0, v.duration - 0.05); }}, {{once: true}}); }}
  if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) {{ v.removeAttribute('autoplay'); showEnd(); return; }}
  var p = v.play(); if (p && p.catch) p.catch(showEnd);
}})();
</script>'''

# ---------------------------------------------------------------- Club Welli
CLUB = page_hero("../", "Club Welli &middot; The experience of living well", "A club for living well.",
  "Life is better in good company. Club Welli brings people together to move, reset, eat, dance and explore, so living well feels like something you get to do, not something you have to do.",
  "run-group.jpg", "Friends running together at sunrise") + f'''
<section class="section" aria-labelledby="exp-h">
  <div class="wrap">
    <span class="eyebrow">What we do</span>
    <h2 id="exp-h">Come for the movement. Stay for the people.</h2>
    {cards([
      ("Socials", "The Reset Social and other member gatherings, where meeting people feels easy."),
      ("Movement", "Run clubs, strength, Pilates and mobility, led by qualified fitness pros."),
      ("Reset", "Sauna, cold plunge and breathwork, done together."),
      ("The Welli Table", "Dinners with good food and real conversation about living well."),
      ("Music and dance", "DJ nights and dance gatherings. A little more play, please."),
      ("Outdoors and retreats", "Hikes, adventures and Welli retreats in beautiful places."),
      ("Couples", "Experiences made for two."),
      ("Giving back", "Community service, together."),
    ], "card-grid four")}
  </div>
</section>

<section class="section reset tone-cornflower" aria-labelledby="rs-h">
  <div class="wrap reset-grid">
    <div>
      <span class="eyebrow">The first signature event</span>
      <h2 id="rs-h">The Reset Social</h2>
      <p class="feature-sub">An afternoon well spent.</p>
      <ul class="facts">
        <li><b>Where</b> Park City or Heber Valley, Utah</li>
        <li><b>Who</b> 24 to 30 guests, thoughtfully curated</li>
        <li><b>How long</b> About two and a half to three hours</li>
      </ul>
    </div>
    <ol class="timeline">
      <li><span>Arrive</span>Welcome drinks and introductions.</li>
      <li><span>Breathe</span>A short guided breathwork or grounding practice.</li>
      <li><span>Reset</span>Optional sauna and cold plunge rounds.</li>
      <li><span>Connect</span>Music, food and drinks, and time to talk.</li>
      <li><span>Linger</span>Last conversations, photos and a look at what is next.</li>
    </ol>
    <p class="reset-note">Every wellness part is optional, with trained staff and safety steps in place.</p>
  </div>
</section>

<section class="section" aria-labelledby="intro-h">
  <div class="wrap intro-grid">
    <img src="../assets/photos/meal-group.jpg" alt="Friends laughing around a table outdoors" loading="lazy">
    <div>
      <span class="eyebrow">A signature tradition</span>
      <h2 id="intro-h">The Welli Introduction</h2>
      <p class="lead">Before each event we learn a little about every guest. During it, our hosts introduce people who will truly enjoy meeting. No forced networking, no awkward icebreakers and no pressure to share.</p>
      <p class="mini-list">You leave with a new friend, a great conversation, a future invitation and a reason to come back.</p>
    </div>
  </div>
</section>

<section class="section join-levels" aria-labelledby="lvl-h">
  <div class="wrap">
    <span class="eyebrow">How to join</span>
    <h2 id="lvl-h">Open front door. Intentional inner circle.</h2>
    <div class="level-grid">
      <article><span class="mini">Free</span><h3>The Welli List</h3><p>The newsletter, good finds, event news and first access to ticket releases.</p></article>
      <article><span class="mini">Ticketed</span><h3>Club Welli Events</h3><p>Public events and signature gatherings across wellness, social and culture.</p></article>
      <article><span class="mini">Coming later</span><h3>Welli Circle</h3><p>A future membership with priority booking, members-only gatherings, guest passes and curated introductions.</p></article>
    </div>
  </div>
</section>
''' + signup("club", "Hear about events first", "Spots will be small on purpose. Join the Welli List and we will send dates and tickets before anyone else.")

# ---------------------------------------------------------------- Welli Method
METHOD = page_hero("../", "Welli Method &middot; The practice of living well", "Make space for who you are becoming.",
  "Living well does not mean feeling calm all the time. It means having practices you can lean on when life gets full. Welli Method is a home for breathwork, reflection and coaching.",
  "yoga-group.jpg", "Group stretching together outdoors", tone="powder") + f'''
<section class="section" aria-labelledby="prac-h">
  <div class="wrap">
    <span class="eyebrow">The practices</span>
    <h2 id="prac-h">A little less fixing. A little more living.</h2>
    {cards([
      ("Breathwork", "Guided breathing to slow down, reset and feel more present."),
      ("Meditation", "Simple, steady practices for a busy mind."),
      ("Reiki and sound", "Quiet, restful sessions that make room to unwind."),
      ("Embodiment", "Reconnect with how you feel in your body."),
      ("Stress and the nervous system", "Practical tools for calmer days and better recovery."),
      ("Coaching", "Personal growth, intention setting and room to explore who you are."),
    ], "card-grid three")}
  </div>
</section>

<section class="section tone-cornflower" aria-labelledby="ss-h">
  <div class="wrap feature-grid">
    <img src="../assets/photos/calm-woman.jpg" alt="Woman sitting quietly in a garden" loading="lazy">
    <div>
      <span class="eyebrow">A place to start</span>
      <h2 id="ss-h">Shift Sessions</h2>
      <p class="feature-sub">Come as you are. Let us see what shifts.</p>
      <div class="ivory-card">
        <p>Private one-on-one sessions that blend breathwork, reflection and coaching. A good first step if you want to slow down and get curious about the life you are living.</p>
        <p class="formats"><b>Ways to join</b> One-on-one sessions, small group programs and virtual workshops.</p>
      </div>
    </div>
  </div>
</section>

<section class="section note-band">
  <div class="wrap">
    <p><b>Please note.</b> Welli Method offers coaching and complementary practices. It is not medical or psychological treatment, and it does not replace care from your doctor or therapist. For medical care, visit <a href="{HEALTH_URL}">Welli Health</a>.</p>
  </div>
</section>
''' + signup("method", "Get first access", "Sessions and programs will open in small numbers. Join the Welli List to hear first.")

# ---------------------------------------------------------------- Live Welli
JOURNAL = page_hero("../", "Live Welli &middot; The exploration of living well", "Be curious about the life you are living.",
  "Live Welli is our open front door. Stories, research made clear, good finds and conversations about health, wellness and culture. Free for anyone.",
  "hike-couple.jpg", "Couple hiking together on a mountain trail", tone="powder") + f'''
<section class="section" aria-labelledby="lw-h">
  <div class="wrap">
    <span class="eyebrow">What you will find</span>
    <h2 id="lw-h">Good reading for a good life.</h2>
    {cards([
      ("The Welli Edit", "Our newsletter of discoveries, good reads, places and upcoming events."),
      ("The Welli Library", "A plain-language research digest that is clear about what is proven and what is still new."),
      ("The podcast", "Conversations with experts across health, wellness and culture."),
      ("Stories", "Interviews, lifestyle stories and recaps from Club Welli events."),
      ("Book clubs and workshops", "Reading and learning together, online and in person."),
      ("The Welli Shop", "Curated products and helpful resources, when they are ready."),
    ], "card-grid three")}
  </div>
</section>

<section class="section note-band">
  <div class="wrap">
    <p><b>Our promise.</b> Live Welli is for learning, not medical advice. Partner stories are always clearly labeled, and our recommendations are never for sale.</p>
  </div>
</section>
''' + signup("journal", "Get The Welli Edit", "Join the Welli List and the first issue lands in your inbox.", "Subscribe")

# ---------------------------------------------------------------- Shop
MERCH = [
  ("crew-women-chest", "DreamGlow Crewneck, Oatmeal", "Women's crewneck with the welli wordmark across the chest."),
  ("crew-women-left", "DreamGlow Crewneck, Oatmeal", "Women's crewneck with a small W on the left chest."),
  ("halfzip-women-left", "DreamGlow Track Half Zip, Mahogany", "Women's half zip with an ivory W on the left chest."),
  ("sportzip-men-left", "DreamState Sport Quarter Zip, Navy", "Men's sport zip with an ivory W on the left chest."),
  ("golfzip-men-left", "Founders Golf Quarter Zip, Cadet Blue", "Men's golf zip with a heritage blue W on the left chest."),
  ("hat-w", "Peak Hat, W", "Cap with the W monogram."),
  ("hat-badge", "Peak Hat, Club Welli badge", "Cap with the round Club Welli badge."),
]
def merch_grid():
    return '<div class="merch-grid">' + "".join(
        f'<figure class="merch"><img src="../assets/merch/{s}.jpg" alt="{alt}" loading="lazy"><figcaption><b>{t}</b><span>Coming soon</span></figcaption></figure>'
        for s, t, alt in MERCH) + '</div>'

SHOP = page_hero("../", "The Welli Shop", "Made for living.",
  "Soft, well-made layers and caps with the Welli mark, for the run, the dinner, the trip and the slow morning after. The first collection is on the way.",
  "hike-group.jpg", "Friends together on a trail") + f'''
<section class="section" aria-labelledby="col-h">
  <div class="wrap">
    <span class="eyebrow">First look</span>
    <h2 id="col-h">The first collection</h2>
    <p class="lead">Early previews. Final colors, fits and embroidery may change before launch.</p>
    {merch_grid()}
  </div>
</section>
''' + signup("shop", "Be first for the first drop", "Join the Welli List for early access when the collection goes live.", "Get early access")

def redirect(to):
    return f'<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="robots" content="noindex, nofollow"><meta http-equiv="refresh" content="0; url={to}"><link rel="canonical" href="{to}"><title>Moved</title></head><body><a href="{to}">This page has moved.</a></body></html>\n'

def write(rel, html):
    p = os.path.join(ROOT, rel); os.makedirs(os.path.dirname(p), exist_ok=True)
    if re.search("[\u2013\u2014]", html): raise SystemExit(f"{rel}: em or en dash in copy")
    if re.search(r"\$\d", html): raise SystemExit(f"{rel}: price in copy")
    open(p, "w").write(html)

write("index.html", layout("./", "Welli | A life well lived", "Being well allows you to experience more of life. Welli Health, Welli Method, Club Welli and Live Welli.", "home", HOME))
write("club/index.html", layout("../", "Club Welli | A club for living well", "Run clubs, sauna and cold plunge, dinners, music and retreats. Life is better in good company.", "club", CLUB))
write("method/index.html", layout("../", "Welli Method | The practice of living well", "Breathwork, meditation and coaching for navigating life.", "method", METHOD))
write("journal/index.html", layout("../", "Live Welli | The exploration of living well", "Stories, research made clear and conversations about living well.", "journal", JOURNAL))
write("shop/index.html", layout("../", "The Welli Shop | Made for living", "Layers and caps with the Welli mark. The first collection is on the way.", "shop", SHOP))
for old, new in {"events": "../club/", "coaching": "../method/", "apparel": "../shop/"}.items():
    write(f"{old}/index.html", redirect(new))
write("robots.txt", "User-agent: *\nDisallow: /\n")
print("built index, club, method, journal, shop + redirects")
