#!/usr/bin/env python3
"""Club Welli site at clubwelli.com (GitHub Pages from main /).
Pages are written to the repo root from the templates in this file. Run: python3 _src/build.py

2026-12-18 v2: rebuilt to the Club Welli Brand Guide and Club Welli Partner Overview (Dec 2026, working drafts).
  - Club Welli is the umbrella brand. Four pillars: Welli Health (welli.health), Welli Mind, Welli Body,
    Welli Social. Two supporting branches: Live Welli and Welli Shop. "Welli" + branch name; Live Welli keeps its order.
  - Palette: heritage #214574, cornflower #7597C5, ivory #F7F2E8, sage #8C9F86, powder #CFDBF4, charcoal #303630.
    No cobalt, purple-leaning blue, yellow, terracotta, gradients or neon. Small text only in heritage or charcoal.
  - Pillar balance: Health ivory + heritage; Social cornflower; Mind and Live Welli ivory + powder; Body sage accent.
  - Type: Manrope for headlines and body; Source Serif 4 Italic for editorial accents (pending founder approval).
  - Copy: motto, manifesto and the guide's approved creative options. Full vision, not live services: everything
    is "coming soon", no prices, no clinical claims. Welli Mind is not clinical mental health treatment.
Kit: each page posts to a Kit form (KIT_FORMS). Older URLs redirect to the new pillar pages."""
import os, re
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# Kit form IDs (created 2026-12-17; their names in Kit still say club-welli/events/coaching/apparel).
KIT_FORMS = {"home": "10350922", "social": "10350927", "mind": "10350930", "shop": "10350931", "journal": "10350922", "body": "10350922"}
HEALTH_URL = "https://welli.health"

def layout(root, title, desc, current, body):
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
<link href="https://fonts.googleapis.com/css2?family=Manrope:wght@400;500;600;700;800&family=Source+Serif+4:ital,opsz,wght@1,8..60,400;1,8..60,500&display=swap" rel="stylesheet">
<link rel="stylesheet" href="{root}assets/club.css">
</head>
<body class="pg-{current}">
<header class="site-header">
  <div class="wrap">
    <a class="badge-link" href="{root}" aria-label="Club Welli home"><img src="{root}assets/brand/badge-heritage.svg" alt="Club Welli" width="52" height="52"></a>
    <nav class="nav" aria-label="Main">
      {nav(HEALTH_URL, "Health", "health", True)}
      {nav(root + "mind/", "Mind", "mind")}
      {nav(root + "body/", "Body", "body")}
      {nav(root + "social/", "Social", "social")}
      {nav(root + "journal/", "Live Welli", "journal")}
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
        <a href="{HEALTH_URL}">Welli Health</a><a href="{root}mind/">Welli Mind</a><a href="{root}body/">Welli Body</a><a href="{root}social/">Welli Social</a><a href="{root}journal/">Live Welli</a><a href="{root}shop/">Welli Shop</a>
      </nav>
    </div>
    <p class="fine">Starting in Park City, Heber Valley and greater Salt Lake City. Wellness practices complement clinical care; they never replace it. Medical care is offered only through Welli Health, and clinical information is never shared with our other programs without your consent. &copy; 2026 Club Welli. All rights reserved.</p>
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
    <p class="signup-note">Free. Stories, event news and first access to tickets.</p>
  </div>
</section>'''

def page_hero(root, eyebrow, h1, accent, sub, photo, alt, tone):
    return f'''<section class="page-hero tone-{tone}">
  <div class="wrap page-hero-grid">
    <div>
      <span class="eyebrow">{eyebrow}</span>
      <h1>{h1}</h1>
      <p class="accent">{accent}</p>
      <p class="lead">{sub}</p>
      <div class="cta-row"><a class="btn btn-heritage" href="#join">Join the Welli List</a></div>
    </div>
    <img src="{root}assets/photos/{photo}" alt="{alt}">
  </div>
</section>'''

def offerings(eyebrow, heading, items, cols="three", tone=""):
    cards = "".join(f'<article class="card"><h3>{t}</h3><p>{d}</p></article>' for t, d in items)
    return f'''<section class="section {tone}">
  <div class="wrap">
    <span class="eyebrow">{eyebrow}</span>
    <h2>{heading}</h2>
    <div class="card-grid {cols}">{cards}</div>
  </div>
</section>'''

def note(text):
    return f'<section class="section note-band"><div class="wrap"><p>{text}</p></div></section>'

# ---------------------------------------------------------------- Home (Club Welli)
PILLARS = [
  (HEALTH_URL, "calm-woman.jpg", "Woman resting in a quiet garden", "Medicine and longevity", "Welli Health", "Physician-led, personalized care for hormones, metabolic health and healthy aging.", "Visit Welli Health"),
  ("./mind/", "yoga-group.jpg", "Group stretching together outdoors", "Emotional well-being", "Welli Mind", "Shift Sessions, coaching, breathwork and meditation for the ups and downs of life.", "Explore Welli Mind"),
  ("./body/", "strength-woman.jpg", "Woman strength training", "Movement and vitality", "Welli Body", "Training, strength, mobility and recovery, so you can do more of what you love.", "Explore Welli Body"),
  ("./social/", "run-group.jpg", "Friends running together on a trail", "Community and experiences", "Welli Social", "Run club, sauna and cold plunge, dinners, music and retreats with good people.", "Explore Welli Social"),
]
def pillar_cards(root="./"):
    return '<div class="way-grid">' + "".join(
        f'<a class="way" href="{h}"><img src="{root}assets/photos/{img}" alt="{alt}" loading="lazy"><div><span class="mini">{k}</span><h3>{t}</h3><p>{d}</p><span class="go">{go} &rarr;</span></div></a>'
        for h, img, alt, k, t, d, go in PILLARS) + '</div>'

HOME = f'''<section class="intro" aria-label="A life well lived">
  <div class="wrap">
    <video id="intro" src="./assets/video/club-intro.mp4" poster="./assets/video/club-intro-start.jpg" muted playsinline autoplay preload="auto" aria-label="A Life Well Lived becomes the Welli logo"></video>
  </div>
  <div class="intro-copy">
    <h1>A life well lived.</h1>
    <p>Being well allows you to experience more of life.</p>
    <div class="cta-row"><a class="btn btn-heritage" href="#ways">Explore Club Welli</a><a class="btn btn-line" href="#join">Join the Welli List</a></div>
  </div>
</section>

<section class="section philosophy" aria-labelledby="phil-h">
  <div class="wrap phil-grid">
    <div>
      <span class="eyebrow">Our philosophy</span>
      <h2 id="phil-h">More of life, not more to do.</h2>
      <p class="lead">Wellness is not the destination, and your life is not a project to optimize. Health, movement, self-understanding and good company make more of life available to you: more joy, presence, play and adventure.</p>
      <p class="accent">Take your health seriously. Take life a little less seriously.</p>
    </div>
    <div class="best-of-both">
      <article><span class="mini">Depth</span><p>Personal growth, honest conversation and finding out what lies underneath.</p></article>
      <article><span class="mini">Enjoyment</span><p>Moving, exploring, meeting interesting people, celebrating and making memories.</p></article>
      <p class="accent">Club Welli lives where the two meet.</p>
    </div>
  </div>
</section>

<section class="section ways" id="ways" aria-labelledby="ways-h">
  <div class="wrap">
    <span class="eyebrow">Four pillars</span>
    <h2 id="ways-h">Enter anywhere. Go as far as you like.</h2>
    <p class="lead">No one has to do everything. Start with what feels right today.</p>
    {pillar_cards()}
    <div class="branch-grid">
      <a class="branch" href="./journal/"><span class="mini">Editorial and storytelling</span><h3>Live Welli</h3><p>The Journal, The Science and The Welli Edit. Good reading for a good life.</p><span class="go">Read Live Welli &rarr;</span></a>
      <a class="branch" href="./shop/"><span class="mini">Merchandise and lifestyle</span><h3>Welli Shop</h3><p>Apparel, journals and everyday essentials made for living.</p><span class="go">Visit the shop &rarr;</span></a>
    </div>
  </div>
</section>

<section class="section feature" aria-labelledby="reset-h">
  <div class="wrap feature-grid">
    <img src="./assets/photos/hike-group.jpg" alt="Group of friends together outdoors" loading="lazy">
    <div>
      <span class="eyebrow">Welli Social presents</span>
      <h2 id="reset-h">The Reset Social</h2>
      <p class="accent">An afternoon well spent.</p>
      <p>Our first signature event. A small, hand-picked group, a little breathwork, optional sauna and cold plunge, good music and better conversation. Park City or Heber Valley, Utah.</p>
      <div class="cta-row"><a class="btn btn-heritage" href="./social/">See what to expect</a></div>
    </div>
  </div>
</section>

<section class="section shop-teaser" aria-labelledby="shop-h">
  <div class="wrap shop-teaser-grid">
    <div>
      <span class="eyebrow">Welli Shop</span>
      <h2 id="shop-h">More life, please.</h2>
      <p class="lead">Soft layers and caps with the Welli mark, for the trail, the table and everything between. The first pieces are on the way.</p>
      <div class="cta-row"><a class="btn btn-heritage" href="./shop/">Preview the collection</a></div>
    </div>
    <img src="./assets/merch/crew-women-chest.jpg" alt="Oatmeal crewneck with the welli wordmark across the chest" loading="lazy">
  </div>
</section>

{signup("home", "Be the first to know", "Club Welli is just getting started in Park City, Heber Valley and greater Salt Lake City. Join the list for stories, invitations and first access to tickets.")}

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

# ---------------------------------------------------------------- Welli Mind
MIND = page_hero("../", "Welli Mind &middot; Emotional well-being", "Make space for who you are becoming.", "A little less fixing. A little more living.",
  "Living well does not mean feeling calm all the time. It means having practices you can lean on when life gets full. Welli Mind brings together coaching and experiential wellness.",
  "yoga-group.jpg", "Group stretching together outdoors", "powder") + f'''
<section class="section" aria-labelledby="ss-h">
  <div class="wrap feature-grid">
    <img src="../assets/photos/calm-woman.jpg" alt="Woman sitting quietly in a garden" loading="lazy">
    <div>
      <span class="eyebrow">A place to start</span>
      <h2 id="ss-h">Shift Sessions with Remi</h2>
      <p class="accent">Come as you are. Let us see what shifts.</p>
      <p class="lead">Personal one-on-one sessions with Remi Rae, Club Welli's founder. A blend of breathwork, reflection and coaching for anyone who wants to slow down and get curious about the life they are living.</p>
    </div>
  </div>
</section>
''' + offerings("What Welli Mind offers", "Practices for navigating life.", [
    ("Coaching", "Notice patterns, grow emotional awareness and make room for personal growth."),
    ("Breathwork", "Guided breathing in one-on-one, group and virtual sessions."),
    ("Energy work", "Reiki and other restful energetic practices."),
    ("Sound and meditation", "Sound healing and guided meditation for a busy mind."),
    ("Nervous system", "Simple regulation practices and the why behind them."),
    ("Workshops", "Intention setting, values, identity and relationships."),
    ("Digital programs", "Guided practices, workbooks and resources to use at home."),
  ], "four", "tone-ivory2") + note(f'<b>Please note.</b> Welli Mind offers coaching and experiential wellness. It is not clinical mental health treatment and does not replace care from your doctor or therapist. For medical care, visit <a href="{HEALTH_URL}">Welli Health</a>.') + signup("mind", "Get first access", "Shift Sessions and programs will open in small numbers. Join the Welli List to hear first.")

# ---------------------------------------------------------------- Welli Body
BODY = page_hero("../", "Welli Body &middot; Movement and vitality", "Strong enough for the life you want.", "Feel well. Live fully.",
  "Welli Body is about building the physical capacity to experience more of life, beyond looks or weight. Train with qualified pros, in person and online.",
  "strength-woman.jpg", "Woman strength training", "sage") + offerings("What Welli Body offers", "Move more. Enjoy more.", [
    ("Personal training", "One-on-one fitness coaching built around you."),
    ("Virtual training", "Remote coaching and workout plans you can do anywhere."),
    ("Strength", "Resistance training and functional fitness for everyday life."),
    ("Movement", "Mobility, flexibility and Pilates collaborations."),
    ("Recovery", "Practical recovery education and practices."),
    ("Nutrition", "General nutrition education, with support from qualified pros."),
    ("Performance", "Build endurance, strength and capacity for what you love."),
    ("Challenges", "Structured movement challenges to do together."),
  ], "four") + f'''
<section class="section tone-sage-soft" aria-labelledby="mv-h">
  <div class="wrap feature-grid">
    <img src="../assets/photos/mobility-group.jpg" alt="Group doing mobility work together" loading="lazy">
    <div>
      <span class="eyebrow">How it works</span>
      <h2 id="mv-h">Come for the movement. Stay for the people.</h2>
      <p class="lead">Welli Body programs are led by qualified fitness and nutrition professionals, in person and online. Join a run with Welli Social, then keep the momentum going with a plan that fits your week.</p>
    </div>
  </div>
</section>
''' + signup("body", "Hear when training opens", "Welli Body programs are on the way. Join the Welli List to hear first.")

# ---------------------------------------------------------------- Welli Social
SOCIAL = page_hero("../", "Welli Social &middot; Community and experiences", "Life is better in good company.", "Fun is medicine. (The figurative kind.)",
  "Welli Social brings people together to run, reset, eat, dance and explore, so living well feels like something you get to do, not something you have to do.",
  "run-group.jpg", "Friends running together at sunrise", "cornflower") + offerings("What we do", "The good kind of together.", [
    ("Run club", "Community runs with music and time to hang out after."),
    ("Contrast therapy", "Social sauna and cold plunge sessions."),
    ("Music and movement", "DJ-led events and dancing."),
    ("The Welli Table", "Dinners, conversation and meeting new people."),
    ("Curated experiences", "Wellness experiences that bring many practices together."),
    ("Retreats", "Local and destination trips."),
    ("Collaborations", "Events with businesses that share our values."),
    ("Giving back", "Community service, together."),
  ], "four") + f'''
<section class="section reset tone-cornflower" aria-labelledby="rs-h">
  <div class="wrap reset-grid">
    <div>
      <span class="eyebrow">The first signature event</span>
      <h2 id="rs-h">The Reset Social</h2>
      <p class="accent">An afternoon well spent.</p>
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
      <p class="accent">You leave with a new friend, a great conversation, a future invitation and a reason to come back.</p>
    </div>
  </div>
</section>

<section class="section join-levels" aria-labelledby="lvl-h">
  <div class="wrap">
    <span class="eyebrow">How to join</span>
    <h2 id="lvl-h">Open front door. Intentional inner circle.</h2>
    <div class="level-grid">
      <article><span class="mini">Free</span><h3>The Welli List</h3><p>The newsletter, good finds, event news and first access to ticket releases.</p></article>
      <article><span class="mini">Ticketed</span><h3>Welli Social Events</h3><p>Public events and signature gatherings across wellness, social and culture.</p></article>
      <article><span class="mini">Coming later</span><h3>Welli Circle</h3><p>A future membership with priority booking, members-only gatherings, guest passes and curated introductions.</p></article>
    </div>
    <p class="founding">The Founding 30: our first guests are chosen to set the culture. Welcoming, curious and drawn from beyond any one circle.</p>
  </div>
</section>
''' + signup("social", "Hear about events first", "Spots are small on purpose. Join the Welli List and we will send dates and tickets before anyone else.")

# ---------------------------------------------------------------- Live Welli
JOURNAL = page_hero("../", "Live Welli &middot; Editorial and storytelling", "Be curious about the life you are living.", "Good reading for a good life.",
  "Live Welli is our open front door, for everyone, including people not ready to book or attend. Stories, research made clear and conversations about living well.",
  "hike-couple.jpg", "Couple hiking together on a mountain trail", "powder") + offerings("What you will find", "Read, listen and learn.", [
    ("The Journal", "Articles, essays and personal stories."),
    ("The Science", "Research broken down in plain language, clear about what is proven and what is still new."),
    ("The Welli Edit", "Our newsletter of discoveries, good reads and upcoming events."),
    ("The Library", "Books, podcasts and resources we love."),
    ("Conversations", "Interviews with experts and interesting people."),
    ("Guides", "Practical resources for living well."),
    ("Recommendations", "Products, places and experiences we would send a friend to."),
    ("Podcast", "A future Club Welli show. Stay tuned."),
  ], "four") + note("<b>Our promise.</b> Live Welli is for learning, not medical advice. Partner content and recommendations are always clearly labeled, and our recommendations are never for sale.") + signup("journal", "Get The Welli Edit", "Join the Welli List and the first issue lands in your inbox.", "Subscribe")

# ---------------------------------------------------------------- Welli Shop
MERCH = [
  ("crew-women-chest", "DreamGlow Crewneck, Oatmeal", "Women's crewneck with the welli wordmark across the chest."),
  ("crew-women-left", "DreamGlow Crewneck, Oatmeal", "Women's crewneck with a small W on the left chest."),
  ("halfzip-women-left", "DreamGlow Track Half Zip, Mahogany", "Women's half zip with an ivory W on the chest."),
  ("sportzip-men-left", "DreamState Sport Quarter Zip, Navy", "Men's sport zip with an ivory W on the left chest."),
  ("golfzip-men-left", "Founders Golf Quarter Zip, Cadet Blue", "Men's golf zip with a heritage blue W on the left chest."),
  ("hat-w", "Peak Hat, W", "Cap with the W monogram."),
  ("hat-badge", "Peak Hat, Club Welli seal", "Cap with the round Club Welli seal."),
]
def merch_grid():
    return '<div class="merch-grid">' + "".join(
        f'<figure class="merch"><img src="../assets/merch/{s}.jpg" alt="{alt}" loading="lazy"><figcaption><b>{t}</b><span>Coming soon</span></figcaption></figure>'
        for s, t, alt in MERCH) + '</div>'

SHOP = page_hero("../", "Welli Shop &middot; Merchandise and lifestyle", "Made for living.", "More life, please.",
  "Washed cotton, premium embroidery and tonal blues. Things you will want to wear and carry, from the run to the dinner to the slow morning after.",
  "hike-group.jpg", "Friends together on a trail", "ivory") + f'''
<section class="section" aria-labelledby="col-h">
  <div class="wrap">
    <span class="eyebrow">First look</span>
    <h2 id="col-h">The first collection</h2>
    <p class="lead">Early previews. Final colors, fits and embroidery may change before launch.</p>
    {merch_grid()}
  </div>
</section>
''' + offerings("Also on the way", "More to carry and keep.", [
    ("Accessories", "Tote bags, water bottles and everyday essentials."),
    ("Journals", "For setting intentions and reflecting on the week."),
    ("Workbooks", "Goal setting for one, or for two."),
    ("Digital", "Meditations, breathwork recordings and guides."),
    ("Limited collections", "Event pieces and seasonal collaborations."),
    ("Curated essentials", "Things we use and love."),
  ], "three", "tone-ivory2") + signup("shop", "Be first for the first drop", "Join the Welli List for early access when the collection goes live.", "Get early access")

def redirect(to):
    return f'<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="robots" content="noindex, nofollow"><meta http-equiv="refresh" content="0; url={to}"><link rel="canonical" href="{to}"><title>Moved</title></head><body><a href="{to}">This page has moved.</a></body></html>\n'

def write(rel, html):
    p = os.path.join(ROOT, rel); os.makedirs(os.path.dirname(p), exist_ok=True)
    if re.search("[\u2013\u2014]", html): raise SystemExit(f"{rel}: em or en dash in copy")
    if re.search(r"\$\d", html): raise SystemExit(f"{rel}: price in copy")
    open(p, "w").write(html)

write("index.html", layout("./", "Club Welli | A life well lived", "Being well allows you to experience more of life. Welli Health, Welli Mind, Welli Body, Welli Social, Live Welli and Welli Shop.", "home", HOME))
write("mind/index.html", layout("../", "Welli Mind | Club Welli", "Shift Sessions with Remi, coaching, breathwork and meditation.", "mind", MIND))
write("body/index.html", layout("../", "Welli Body | Club Welli", "Training, strength, mobility and recovery to experience more of life.", "body", BODY))
write("social/index.html", layout("../", "Welli Social | Club Welli", "Run club, sauna and cold plunge, dinners, music and retreats. Life is better in good company.", "social", SOCIAL))
write("journal/index.html", layout("../", "Live Welli | Club Welli", "The Journal, The Science and The Welli Edit. Good reading for a good life.", "journal", JOURNAL))
write("shop/index.html", layout("../", "Welli Shop | Club Welli", "Apparel and everyday essentials with the Welli mark. The first collection is on the way.", "shop", SHOP))
for old, new in {"events": "../social/", "club": "../social/", "coaching": "../mind/", "method": "../mind/", "apparel": "../shop/"}.items():
    write(f"{old}/index.html", redirect(new))
write("robots.txt", "User-agent: *\nDisallow: /\n")
print("built index, mind, body, social, journal, shop + redirects")
