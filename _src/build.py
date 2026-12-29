#!/usr/bin/env python3
"""Club Welli site at clubwelli.com (GitHub Pages from main /).
Pages are written to the repo root from the templates in this file. Run: python3 _src/build.py
Preview unpublished journal posts locally (never in CI): python3 _src/build.py --drafts

2026-12-18 v3: luxury redesign (full-bleed photo heroes, thin uppercase nav, light headlines, photo mosaics,
  quote bands, slow fade-in), Welli Shop driven by _src/merch.json with a page per product, and the Live Welli
  editorial built from _src/journal/*.md (published daily by .github/workflows/daily-build.yml).
  - Brand: Club Welli Brand Guide (final). Palette heritage #214574, cornflower #7597C5, ivory #F7F2E8,
    sage #8C9F86, powder #CFDBF4, charcoal #303630. Small text only in heritage or charcoal (ivory on dark
    photo scrims and heritage fields). No cobalt, purple blue, yellow, terracotta, neon or decorative gradients.
  - Manifesto: "More present. More connected. More alive."
  - Type: Manrope; Source Serif 4 Italic only for short accent lines.
  - Photos: free stock from Unsplash only (Unsplash License), listed in _src/photos.json, which also writes
    assets/photos/CREDITS.md. No AI lifestyle images. Merch mockups live in assets/merch.
  - Copy: grade 8 or lower, no em or en dashes, no prices, no medical claims. write() refuses dashes and prices.
Signups: every form saves to Supabase (newsletter_signups), which passes them to Paubox. Older URLs redirect to the new pillar pages."""
import os, re, sys, json, html, hashlib, datetime
from email.utils import format_datetime

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "_src")
SITE = "https://clubwelli.com"
# Signup forms save here. The key is publishable and can only add signups, never read them.
SIGNUP_URL = "https://iobynkflurcwezavnptt.supabase.co/rest/v1/newsletter_signups"
SIGNUP_KEY = "sb_publishable_zkeyYxAtz5vhbvJb0aY18Q_IkVMd_Rh"
SIGNUP_TRAP = '<span class="sf-extra" aria-hidden="true"><input type="text" name="fax_line" tabindex="-1" autocomplete="off"></span>'
HEALTH_URL = "https://welli.health"
MANIFESTO = "More present. More connected. More alive."
DRAFTS = "--drafts" in sys.argv

PHOTOS = json.load(open(os.path.join(SRC, "photos.json")))
MERCH = json.load(open(os.path.join(SRC, "merch.json")))
SITEMAP = []  # (path, lastmod)

def esc(s):
    return html.escape(str(s), quote=True)

# ---------------------------------------------------------------- images
def img(root, key, alt, sizes="100vw", cls="", eager=False):
    m = PHOTOS[key]
    load = 'fetchpriority="high"' if eager else 'loading="lazy"'
    c = f' class="{cls}"' if cls else ""
    return (f'<img{c} src="{root}assets/photos/{key}.jpg" srcset="{root}assets/photos/{key}-900.jpg {m["w900"]}w, '
            f'{root}assets/photos/{key}.jpg {m["w"]}w" sizes="{sizes}" width="{m["w"]}" height="{m["h"]}" alt="{esc(alt)}" {load} decoding="async">')

HERO_SIZES = "(orientation: portrait) 140vh, 100vw"

# ---------------------------------------------------------------- layout
SCRIPT = r"""<script>
(function () {
  var d = document.documentElement, h = document.querySelector('.site-header');
  function onScroll() { if (h) h.classList.toggle('scrolled', window.scrollY > 40); }
  onScroll(); window.addEventListener('scroll', onScroll, {passive: true});
  var btn = document.querySelector('.menu-btn');
  if (btn) btn.addEventListener('click', function () {
    var open = d.classList.toggle('menu-open'); btn.setAttribute('aria-expanded', open ? 'true' : 'false');
    btn.textContent = open ? 'Close' : 'Menu';
  });
  document.querySelectorAll('.nav a').forEach(function (a) { a.addEventListener('click', function () { d.classList.remove('menu-open'); if (btn) { btn.setAttribute('aria-expanded', 'false'); btn.textContent = 'Menu'; } }); });
  var reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var els = [].slice.call(document.querySelectorAll('.reveal'));
  if (reduce) { els.forEach(function (e) { e.classList.add('in'); }); }
  else {
    var ticking = false;
    var check = function () {
      ticking = false; var h = window.innerHeight * 0.94;
      els = els.filter(function (e) { var r = e.getBoundingClientRect(); if (r.top < h) { e.classList.add('in'); return false; } return true; });
      if (!els.length) { window.removeEventListener('scroll', onS); window.removeEventListener('resize', onS); }
    };
    var onS = function () { if (!ticking) { ticking = true; requestAnimationFrame(check); } };
    window.addEventListener('scroll', onS, {passive: true}); window.addEventListener('resize', onS);
    requestAnimationFrame(function () { requestAnimationFrame(check); });
    setTimeout(check, 400);
  }
  document.querySelectorAll('form.signup-form').forEach(function (f) {
    f.addEventListener('submit', function (e) {
      e.preventDefault();
      var email = f.querySelector('input[type=email]').value.trim().toLowerCase(); if (!email) return;
      var msg = f.getAttribute('data-done') || 'Thank you. You are on the Welli List.', btn = f.querySelector('button');
      var done = function () { var p = document.createElement('p'); p.className = 'signup-done'; p.setAttribute('role', 'status'); p.textContent = msg; f.replaceWith(p); };
      var fail = function () {
        btn.disabled = false;
        var p = f.querySelector('.signup-error');
        if (!p) { p = document.createElement('p'); p.className = 'signup-error'; p.setAttribute('role', 'alert'); f.appendChild(p); }
        p.textContent = 'That did not go through. Please check your email address and try again.';
      };
      if (f.querySelector('[name=fax_line]').value) return done(); /* a bot filled the hidden field */
      btn.disabled = true;
      fetch('SIGNUP_URL', { method: 'POST', headers: { apikey: 'SIGNUP_KEY', 'Content-Type': 'application/json', Prefer: 'return=minimal' },
        body: JSON.stringify({ email: email, page: f.getAttribute('data-page') }) })
        .then(function (r) { if (r.ok || r.status === 409) done(); else fail(); }, fail); /* 409: already signed up */
    });
  });
})();
</script>""".replace("SIGNUP_URL", SIGNUP_URL).replace("SIGNUP_KEY", SIGNUP_KEY)

def layout(root, title, desc, current, body, hero=False, path=None, image=None, og_type="website", head_extra=""):
    def nav(href, label, key, ext=False):
        cur = ' aria-current="page"' if key == current else ''
        cls = ' class="ext"' if ext else ''
        rel = ' rel="noopener"' if ext else ''
        return f'<a{cls} href="{href}"{cur}{rel}>{label}</a>'
    canon = f'\n<link rel="canonical" href="{SITE}/{path}">\n<meta property="og:url" content="{SITE}/{path}">' if path is not None else ""
    og_img = f'\n<meta property="og:image" content="{SITE}/assets/photos/{image}.jpg">\n<meta name="twitter:card" content="summary_large_image">' if image else ""
    return f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<meta name="theme-color" content="#F7F2E8">
<meta property="og:site_name" content="Club Welli">
<meta property="og:type" content="{og_type}">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}">{canon}{og_img}
<link rel="icon" href="{root}assets/brand/favicon.png" type="image/png" sizes="32x32">
<link rel="icon" href="{root}assets/brand/icon-512.png" type="image/png" sizes="512x512">
<link rel="apple-touch-icon" href="{root}assets/brand/apple-touch-icon.png">
<link rel="alternate" type="application/rss+xml" title="Live Welli" href="{root}journal/feed.xml">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Manrope:wght@300;400;500;600;700&family=Source+Serif+4:ital,opsz,wght@1,8..60,400&display=swap" rel="stylesheet">
<link rel="stylesheet" href="{root}assets/club.css">
<script>document.documentElement.className += ' js';</script>{head_extra}
</head>
<body class="pg-{current}{' has-hero' if hero else ''}">
<a class="skip" href="#main">Skip to content</a>
<header class="site-header">
  <div class="hwrap">
    <a class="brand" href="{root}" aria-label="Club Welli home"><img class="b-dark" src="{root}assets/brand/monogram-heritage.png" alt="" width="46" height="41"><img class="b-light" src="{root}assets/brand/monogram-white.png" alt="" width="46" height="41"></a>
    <nav class="nav" id="site-nav" aria-label="Main">
      {nav(HEALTH_URL, "Health", "health", True)}
      {nav(root + "mind/", "Mind", "mind")}
      {nav(root + "body/", "Body", "body")}
      {nav(root + "social/", "Social", "social")}
      {nav(root + "journal/", "Live Welli", "journal")}
      {nav(root + "shop/", "Shop", "shop")}
      <a class="nav-join" href="#join">Join the Welli List</a>
    </nav>
    <a class="hcta" href="#join">Join</a>
    <button class="menu-btn" type="button" aria-expanded="false" aria-controls="site-nav">Menu</button>
  </div>
</header>
<main id="main">
{body}
</main>
<footer class="site-footer">
  <div class="wrap">
    <div class="footer-grid">
      <div>
        <img src="{root}assets/brand/monogram-white.png" alt="Club Welli" width="64" height="57">
        <p class="footer-motto">A life well lived.</p>
        <p class="footer-contact"><strong>Contact us</strong><br><a href="mailto:team@clubwelli.com">team@clubwelli.com</a></p>
      </div>
      <nav aria-label="Footer">
        <a href="{HEALTH_URL}">Welli Health</a><a href="{root}mind/">Welli Mind</a><a href="{root}body/">Welli Body</a><a href="{root}social/">Welli Social</a><a href="{root}journal/">Live Welli</a><a href="{root}shop/">Welli Shop</a>
      </nav>
    </div>
    <p class="fine">Starting in Park City, Heber Valley and greater Salt Lake City. Wellness practices complement clinical care; they never replace it. Medical care is offered only through Welli Health, and clinical information is never shared with our other programs without your consent. &copy; 2026 Club Welli. All rights reserved. <a href="{root}assets/photos/CREDITS.md">Photo credits</a>.</p>
  </div>
</footer>
{SCRIPT}
</body>
</html>
'''

# ---------------------------------------------------------------- building blocks
def btn(href, label, kind="solid"):
    return f'<a class="btn btn-{kind}" href="{href}">{label}</a>'

def hero(root, key, alt, eyebrow, h1, sub="", accent="", ctas=None, size="", mark=""):
    ctas = ctas if ctas is not None else [("#join", "Join the Welli List", "ivory")]
    cta = "".join(btn(h, l, k) for h, l, k in ctas)
    acc = f'<p class="accent">{accent}</p>' if accent else ""
    sb = f'<p class="hero-sub">{sub}</p>' if sub else ""
    return f'''<section class="hero {size}">
  {img(root, key, alt, HERO_SIZES, "hero-img", eager=True)}
  <div class="hero-scrim" aria-hidden="true"></div>
  <div class="hero-inner">
    {mark}<span class="eyebrow">{eyebrow}</span>
    <h1>{h1}</h1>
    {acc}{sb}
    <div class="btn-row">{cta}</div>
  </div>
</section>'''

def sec_head(eyebrow, h2, lead="", center=False, hid=""):
    i = f' id="{hid}"' if hid else ""
    ld = f'<p class="lead">{lead}</p>' if lead else ""
    return f'<div class="sec-head{" center" if center else ""} reveal"><span class="eyebrow">{eyebrow}</span><h2{i}>{h2}</h2>{ld}</div>'

def mosaic(root, tiles, cls=""):
    """tiles: (href or None, photo key, alt, mini, title, text). First tile is the large one."""
    out = []
    for i, (href, key, alt, mini, title, text) in enumerate(tiles):
        tag, attr = ("a", f' href="{href}"') if href else ("div", "")
        sizes = "(max-width: 760px) 100vw, 46vw" if i == 0 else "(max-width: 760px) 100vw, 27vw"
        go = '<span class="go">Explore</span>' if href else ""
        out.append(f'<{tag} class="tile{" tile-big" if i == 0 else ""}"{attr}>{img(root, key, alt, sizes)}'
                   f'<div class="tile-text"><span class="mini">{mini}</span><h3>{title}</h3><p>{text}</p>{go}</div></{tag}>')
    return f'<div class="mosaic mosaic-{len(tiles)} {cls} reveal">' + "".join(out) + '</div>'

def quote_band(root, key, alt, line, small="", cite=""):
    sm = f'<p class="q-small">{small}</p>' if small else ""
    ct = f'<span class="eyebrow">{cite}</span>' if cite else ""
    return f'''<section class="quote-band" aria-label="{esc(re.sub("<[^>]+>", "", line))}">
  {img(root, key, alt, HERO_SIZES)}
  <div class="hero-scrim" aria-hidden="true"></div>
  <blockquote class="reveal">{ct}<p>{line}</p>{sm}</blockquote>
</section>'''

def split(root, key, alt, inner, reverse=False, tone=""):
    return f'''<section class="split{" reverse" if reverse else ""} {tone}">
  <div class="split-media">{img(root, key, alt, "(max-width: 900px) 100vw, 50vw")}</div>
  <div class="split-text reveal">{inner}</div>
</section>'''

def offer_list(items, cols=2):
    lis = "".join(f'<li><span class="num">{i + 1:02d}</span><div><h3>{t}</h3><p>{d}</p></div></li>' for i, (t, d) in enumerate(items))
    return f'<ol class="offer-list cols-{cols} reveal">{lis}</ol>'

def note(text):
    return f'<section class="note-band"><div class="wrap"><p>{text}</p></div></section>'

def signup(tag, heading, text, button="Join the Welli List", note_text="Free. Stories, event news and first access to tickets."):
    return f'''<section class="signup" id="join">
  <div class="wrap reveal">
    <span class="eyebrow">The Welli List</span>
    <h2>{heading}</h2>
    <p class="lead">{text}</p>
    <form class="signup-form" data-page="{tag}">{SIGNUP_TRAP}<input type="email" name="email" placeholder="Your email" aria-label="Email address" required><button class="btn btn-ivory" type="submit">{button}</button></form>
    <p class="signup-note">{note_text}</p>
  </div>
</section>'''

# ---------------------------------------------------------------- Home (Club Welli)
def home():
    r = "./"
    return f'''<section class="intro" aria-label="A life well lived">
  <video class="v-desk" src="./assets/video/club-intro.mp4" poster="./assets/video/club-intro-end.jpg" muted playsinline preload="none" aria-label="A life well lived becomes the Welli logo, with Club Welli beneath it"></video>
  <video class="v-mob" src="./assets/video/club-intro-mobile.mp4" poster="./assets/video/club-intro-mobile-end.jpg" muted playsinline preload="none" aria-label="A life well lived becomes the Welli logo, with Club Welli beneath it"></video>
  <a class="intro-down" href="#welcome" aria-label="Scroll to welcome"><span></span></a>
</section>

<section class="hero hero-tall" id="welcome">
  {img(r, "home-hero", "Friends hiking together toward a mountain lake", HERO_SIZES, "hero-img")}
  <div class="hero-scrim" aria-hidden="true"></div>
  <div class="hero-inner">
    <span class="eyebrow">Club Welli &middot; Park City, Heber Valley and Salt Lake City</span>
    <h1>A life well lived.</h1>
    <p class="accent">{MANIFESTO}</p>
    <div class="btn-row">{btn("#ways", "Explore Club Welli", "ivory")}{btn("#join", "Join the Welli List", "ivory-line")}</div>
  </div>
</section>

<section class="section philosophy" aria-labelledby="phil-h">
  <div class="wrap phil-grid">
    <div class="reveal">
      <span class="eyebrow">Our philosophy</span>
      <h2 id="phil-h">More of life, not more to do.</h2>
      <p class="lead">Wellness is not the destination, and your life is not a project to optimize. Health, movement, self-understanding and good company make more of life available to you: more joy, presence, play and adventure.</p>
    </div>
    <div class="both reveal">
      <article><span class="mini">Depth</span><p>Personal growth, honest conversation and finding out what lies underneath.</p></article>
      <article><span class="mini">Enjoyment</span><p>Moving, exploring, meeting interesting people, celebrating and making memories.</p></article>
      <p class="accent">Club Welli lives where the two meet.</p>
    </div>
  </div>
</section>

<section class="section ways" id="ways" aria-labelledby="ways-h">
  <div class="wrap">
    {sec_head("Four pillars, two branches", "Enter anywhere. Go as far as you like.", "No one has to do everything. Start with what feels right today.", True, "ways-h")}
    {mosaic(r, [
      ("./social/", "home-social", "Friends sharing a long table under a big tree", "Community and experiences", "Welli Social", "Run club, sauna and cold plunge, dinners, music and retreats with good people."),
      (HEALTH_URL, "home-health", "Woman with eyes closed, resting in soft light", "Medicine and longevity", "Welli Health", "Physician-led, personalized care for hormones, metabolic health and healthy aging."),
      ("./mind/", "home-mind", "Still lake at dusk below a pine forest", "Emotional well-being", "Welli Mind", "Shift Sessions, coaching, breathwork and meditation for the ups and downs of life."),
      ("./body/", "home-body", "Group doing yoga outdoors in evening sun", "Movement and vitality", "Welli Body", "Training, strength, mobility and recovery, so you can do more of what you love."),
      ("./journal/", "journal-hero", "Mountain lake with a calm reflection", "Editorial and storytelling", "Live Welli", "The Journal, The Science and The Welli Edit. Good reading for a good life."),
    ])}
  </div>
</section>

{quote_band(r, "home-quote", "Snowy mountain range under a cloudy sky", "Take your health seriously.<br>Take life a little less seriously.", cite="The Club Welli way")}

{split(r, "home-reset", "Friends relaxing together in a steamy sauna", f"""<span class="eyebrow">Welli Social presents</span>
      <h2 id="reset-h">The Reset Social</h2>
      <p class="accent">An afternoon well spent.</p>
      <p>Our first signature event. A small, hand-picked group, a little breathwork, optional sauna and cold plunge, good music and better conversation. Park City or Heber Valley, Utah.</p>
      <div class="btn-row">{btn("./social/", "See what to expect", "heritage")}</div>""")}

<section class="section shop-teaser" aria-labelledby="shop-h">
  <div class="wrap teaser-grid">
    <div class="reveal">
      <span class="eyebrow">Welli Shop</span>
      <h2 id="shop-h">More life, please.</h2>
      <p class="lead">Soft layers and caps with the Welli mark, for the trail, the table and everything between. The first pieces are on the way.</p>
      <div class="btn-row">{btn("./shop/", "Preview the collection", "heritage")}{btn("./shop/dreamglow-crewneck/", "Get notified", "line")}</div>
    </div>
    <a class="teaser-img reveal" href="./shop/dreamglow-crewneck/"><img src="./assets/merch/crew-women-chest.jpg" alt="Oatmeal crewneck with the welli wordmark across the chest" width="1200" height="1500" loading="lazy"></a>
  </div>
</section>

{signup("home", "Be the first to know", "Club Welli is just getting started in Park City, Heber Valley and greater Salt Lake City. Join the list for stories, invitations and first access to tickets.")}

<script>
/* Intro plays once, then holds on the logo (poster is the end frame). Under 640px the 4:5 mobile cut plays;
   if that file is missing, the 16:9 cut plays instead. Reduced motion shows the end frame only. */
(function () {{
  var mob = window.matchMedia('(max-width: 640px)').matches;
  var vd = document.querySelector('.intro .v-desk'), vm = document.querySelector('.intro .v-mob');
  if (!vd) return;
  if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) return;
  function run(v) {{ v.preload = 'auto'; var p = v.play(); if (p && p.catch) p.catch(function () {{}}); }}
  if (mob && vm) {{
    vm.addEventListener('error', function () {{ document.querySelector('.intro').classList.add('no-mobile-cut'); run(vd); }}, {{once: true}});
    run(vm);
  }} else run(vd);
}})();
</script>'''

# ---------------------------------------------------------------- Welli Mind
MIND_OFFERS = [
    ("Coaching", "Notice patterns, grow emotional awareness and make room for personal growth."),
    ("Breathwork", "Guided breathing in one-on-one, group and virtual sessions."),
    ("Energy work", "Reiki and other restful energetic practices."),
    ("Sound and meditation", "Sound healing and guided meditation for a busy mind."),
    ("Nervous system", "Simple regulation practices and the why behind them."),
    ("Workshops", "Intention setting, values, identity and relationships."),
    ("Digital programs", "Guided practices, workbooks and resources to use at home."),
]
def mind():
    r = "../"
    return hero(r, "mind-hero", "Fog drifting over a still lake at dawn", "Welli Mind &middot; Emotional well-being", "Make space for who you are becoming.",
        "Living well does not mean feeling calm all the time. It means having practices you can lean on when life gets full. Welli Mind brings together coaching and experiential wellness.") + f'''
{split(r, "mind-shift", "Woman writing in a notebook by a window", """<span class="eyebrow">A place to start</span>
      <h2 id="ss-h">Shift Sessions with Remi</h2>
      <p class="accent">Come as you are. Let us see what shifts.</p>
      <p class="lead">Personal one-on-one sessions with Remi Rae, Club Welli's founder. A blend of breathwork, reflection and coaching for anyone who wants to slow down and get curious about the life they are living.</p>""", tone="tone-powder")}

<section class="section" aria-labelledby="mo-h">
  <div class="wrap">
    {sec_head("What Welli Mind offers", "Practices for navigating life.", "", False, "mo-h")}
    {mosaic(r, [
      (None, "mind-circle", "Friends sitting together on a hilltop at dusk", "Together", "Breathwork", "Guided breathing in one-on-one, group and virtual sessions."),
      (None, "mind-bowl", "Hands holding a brass singing bowl", "Quiet", "Sound and meditation", "Sound healing and guided meditation for a busy mind."),
      (None, "mind-candles", "Candles glowing in a dim room", "Rest", "Energy work", "Reiki and other restful energetic practices."),
    ])}
    {offer_list(MIND_OFFERS)}
  </div>
</section>

{quote_band(r, "mind-quote", "Dark lake between mountains at dusk", "A little less fixing.<br>A little more living.")}
''' + note(f'<b>Please note.</b> Welli Mind offers coaching and experiential wellness. It is not clinical mental health treatment and does not replace care from your doctor or therapist. For medical care, visit <a href="{HEALTH_URL}">Welli Health</a>.') + signup("mind", "Get first access", "Shift Sessions and programs will open in small numbers. Join the Welli List to hear first.")

# ---------------------------------------------------------------- Welli Body
BODY_OFFERS = [
    ("Personal training", "One-on-one fitness coaching built around you."),
    ("Virtual training", "Remote coaching and workout plans you can do anywhere."),
    ("Strength", "Resistance training and functional fitness for everyday life."),
    ("Movement", "Mobility, flexibility and Pilates collaborations."),
    ("Recovery", "Practical recovery education and practices."),
    ("Nutrition", "General nutrition education, with support from qualified pros."),
    ("Performance", "Build endurance, strength and capacity for what you love."),
    ("Challenges", "Structured movement challenges to do together."),
]
def body():
    r = "../"
    return hero(r, "body-hero", "Woman running on a mountain trail", "Welli Body &middot; Movement and vitality", "Strong enough for the life you want.",
        "Welli Body is about building the physical capacity to experience more of life, beyond looks or weight. Train with qualified pros, in person and online.") + f'''
<section class="section" aria-labelledby="bo-h">
  <div class="wrap">
    {sec_head("What Welli Body offers", "Move more. Enjoy more.", "", False, "bo-h")}
    {mosaic(r, [
      (None, "body-run", "Woman hiking toward snowy peaks", "Outside", "Performance", "Build endurance, strength and capacity for what you love."),
      (None, "body-yoga", "Women doing yoga outdoors in a park", "Mobility", "Movement", "Mobility, flexibility and Pilates collaborations."),
      (None, "body-strength", "Group training with dumbbells on a grass field", "Together", "Strength", "Resistance training and functional fitness for everyday life."),
    ])}
    {offer_list(BODY_OFFERS)}
  </div>
</section>

{split(r, "body-paddle", "Two people paddleboarding below snowy mountains", """<span class="eyebrow">How it works</span>
      <h2 id="mv-h">Come for the movement. Stay for the people.</h2>
      <p class="lead">Welli Body programs are led by qualified fitness and nutrition professionals, in person and online. Join a run with Welli Social, then keep the momentum going with a plan that fits your week.</p>""", reverse=True, tone="tone-sage")}

{quote_band(r, "body-quote", "Two hikers on a green mountain ridge", "Feel well. Live fully.")}
''' + signup("body", "Hear when training opens", "Welli Body programs are on the way. Join the Welli List to hear first.")

# ---------------------------------------------------------------- Welli Social
SOCIAL_OFFERS = [
    ("Run club", "Community runs with music and time to hang out after."),
    ("Contrast therapy", "Social sauna and cold plunge sessions."),
    ("Music and movement", "DJ-led events and dancing."),
    ("The Welli Table", "Dinners, conversation and meeting new people."),
    ("Curated experiences", "Wellness experiences that bring many practices together."),
    ("Retreats", "Local and destination trips."),
    ("Collaborations", "Events with businesses that share our values."),
    ("Giving back", "Community service, together."),
]
def social():
    r = "../"
    return hero(r, "social-hero", "Friends jumping off a dock into a mountain lake", "Welli Social &middot; Community and experiences", "Life is better in good company.",
        "Welli Social brings people together to run, reset, eat, dance and explore, so living well feels like something you get to do, not something you have to do.",
        ctas=[("#join", "Hear about events first", "ivory"), ("#reset", "The Reset Social", "ivory-line")]) + f'''
<section class="section" aria-labelledby="so-h">
  <div class="wrap">
    {sec_head("What we do", "The good kind of together.", "", False, "so-h")}
    {mosaic(r, [
      (None, "social-run", "Friends running together on a dirt road", "Weekly", "Run club", "Community runs with music and time to hang out after."),
      (None, "social-sauna", "Friends sharing a warm sauna", "Hot and cold", "Contrast therapy", "Social sauna and cold plunge sessions."),
      (None, "social-table", "Friends talking over dinner", "Dinners", "The Welli Table", "Dinners, conversation and meeting new people."),
      (None, "social-overlook", "Three friends sitting above a mountain lake", "Getaways", "Retreats", "Local and destination trips."),
      (None, "social-swim", "People swimming in a forest lake", "Experiences", "Curated experiences", "Wellness experiences that bring many practices together."),
    ])}
    {offer_list(SOCIAL_OFFERS)}
  </div>
</section>

<section class="section reset tone-cornflower" id="reset" aria-labelledby="rs-h">
  <div class="wrap reset-grid">
    <div class="reveal">
      <span class="eyebrow">The first signature event</span>
      <h2 id="rs-h">The Reset Social</h2>
      <p class="accent">An afternoon well spent.</p>
      <ul class="facts">
        <li><b>Where</b> Park City or Heber Valley, Utah</li>
        <li><b>Who</b> 24 to 30 guests, thoughtfully curated</li>
        <li><b>How long</b> About two and a half to three hours</li>
      </ul>
    </div>
    <ol class="timeline reveal">
      <li><span>Arrive</span>Welcome drinks and introductions.</li>
      <li><span>Breathe</span>A short guided breathwork or grounding practice.</li>
      <li><span>Reset</span>Optional sauna and cold plunge rounds.</li>
      <li><span>Connect</span>Music, food and drinks, and time to talk.</li>
      <li><span>Linger</span>Last conversations, photos and a look at what is next.</li>
    </ol>
    <p class="reset-note">Every wellness part is optional, with trained staff and safety steps in place.</p>
  </div>
</section>

{split(r, "social-toast", "Friends raising glasses at a dinner", """<span class="eyebrow">A signature tradition</span>
      <h2 id="intro-h">The Welli Introduction</h2>
      <p class="lead">Before each event we learn a little about every guest. During it, our hosts introduce people who will truly enjoy meeting. No forced networking, no awkward icebreakers and no pressure to share.</p>
      <p class="accent">You leave with a new friend, a great conversation, a future invitation and a reason to come back.</p>""")}

{quote_band(r, "social-fire", "Friends gathered around a fire pit", "Fun is medicine.", "(The figurative kind.)")}

<section class="section join-levels" aria-labelledby="lvl-h">
  <div class="wrap">
    <img class="seal-mark reveal" src="{r}assets/brand/club-seal-heritage.png" alt="Club Welli" width="96" height="96" loading="lazy">
    {sec_head("How to join", "Open front door. Intentional inner circle.", "", False, "lvl-h")}
    <div class="level-grid reveal">
      <article><span class="mini">Free</span><h3>The Welli List</h3><p>The newsletter, good finds, event news and first access to ticket releases.</p></article>
      <article><span class="mini">Ticketed</span><h3>Welli Social Events</h3><p>Public events and signature gatherings across wellness, social and culture.</p></article>
      <article><span class="mini">Coming later</span><h3>Welli Circle</h3><p>A future membership with priority booking, members-only gatherings, guest passes and curated introductions.</p></article>
    </div>
    <p class="founding reveal">The Founding 30: our first guests are chosen to set the culture. Welcoming, curious and drawn from beyond any one circle.</p>
  </div>
</section>
''' + signup("social", "Hear about events first", "Spots are small on purpose. Join the Welli List and we will send dates and tickets before anyone else.")

# ---------------------------------------------------------------- Live Welli journal
CATEGORIES = [
    ("Mind and Spirit", "mind-and-spirit", "ms"),
    ("Rituals and Recovery", "rituals-and-recovery", "rr"),
    ("Trauma and Healing", "trauma-and-healing", "th"),
    ("Energy and Breath", "energy-and-breath", "eb"),
]
CAT_POOL = {name: prefix for name, _, prefix in CATEGORIES}
CAT_SLUG = {name: slug for name, slug, _ in CATEGORIES}
def pool(prefix):
    return sorted(k for k in PHOTOS if k.startswith(prefix + "-"))

def denver_today():
    try:
        from zoneinfo import ZoneInfo
        return datetime.datetime.now(ZoneInfo("America/Denver")).date()
    except Exception:
        return (datetime.datetime.utcnow() - datetime.timedelta(hours=7)).date()

def inline(text):
    """Markdown inline subset: links, citations [n], **bold**, *italic*, bare URLs. Input is raw text."""
    t = esc(text).replace("&#x27;", "'")
    links = []
    def keep(m):
        links.append(f'<a href="{m.group(2)}">{m.group(1)}</a>'); return f"\x00{len(links) - 1}\x00"
    t = re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)", keep, t)
    def bare(m):
        u = m.group(1).rstrip(".,;"); tail = m.group(1)[len(u):]
        links.append(f'<a href="{u}">{u}</a>'); return f"\x00{len(links) - 1}\x00{tail}"
    t = re.sub(r"(https?://[^\s<]+)", bare, t)
    t = re.sub(r"\[(\d+(?:\s*,\s*\d+)*)\]", lambda m: "<sup>" + ", ".join(f'<a href="#src-{n.strip()}">{n.strip()}</a>' for n in m.group(1).split(",")) + "</sup>", t)
    t = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", t)
    t = re.sub(r"(?<![\w*])\*(?!\s)(.+?)(?<!\s)\*(?![\w*])", r"<em>\1</em>", t)
    return re.sub("\x00(\\d+)\x00", lambda m: links[int(m.group(1))], t)

def md_blocks(text):
    """Returns (body_html, sources_html). Subset: ##, ###, paragraphs, - lists, 1. lists, > quotes, final ## Sources."""
    out, src, cur = [], [], None
    para, lst, ltype, quote = [], [], None, []
    target = out
    def flush():
        nonlocal para, lst, ltype, quote
        if para: target.append(f"<p>{inline(' '.join(para))}</p>"); para = []
        if lst:
            if target is src and ltype == "ol":
                target.append(f'<ol class="src-list" start="{lst[0][0]}">' + "".join(f'<li id="src-{n}" value="{n}">{inline(x)}</li>' for n, x in lst) + "</ol>")
            else:
                st = f' start="{lst[0][0]}"' if ltype == "ol" and lst[0][0] != "1" else ""
                target.append(f"<{ltype}{st}>" + "".join(f"<li>{inline(x)}</li>" for _, x in lst) + f"</{ltype}>")
            lst, ltype = [], None
        if quote: target.append(f"<blockquote><p>{inline(' '.join(quote))}</p></blockquote>"); quote = []
    for raw in text.split("\n"):
        line = raw.rstrip()
        s = line.strip()
        if not s: flush(); continue
        if s.startswith("### "): flush(); target.append(f"<h3>{inline(s[4:])}</h3>"); continue
        if s.startswith("## "):
            flush()
            if s[3:].strip().lower() == "sources": target = src; continue
            target.append(f"<h2>{inline(s[3:])}</h2>"); continue
        m_ul, m_ol = re.match(r"^[-*]\s+(.*)", s), re.match(r"^(\d+)[.)]\s+(.*)", s)
        if m_ul or m_ol:
            kind = "ul" if m_ul else "ol"
            if para or quote or (ltype and ltype != kind): flush()
            ltype = kind; lst.append(("", m_ul.group(1)) if m_ul else (m_ol.group(1), m_ol.group(2))); continue
        if s.startswith(">"):
            if para or lst: flush()
            quote.append(s.lstrip("> ").strip()); continue
        if lst and raw.startswith(("  ", "\t")): lst[-1] = (lst[-1][0], lst[-1][1] + " " + s); continue
        if lst or quote: flush()
        para.append(s)
    flush()
    return "\n".join(out), "\n".join(src)

def read_posts():
    jdir = os.path.join(SRC, "journal")
    today = denver_today()
    posts = []
    for fn in sorted(os.listdir(jdir)) if os.path.isdir(jdir) else []:
        if not fn.endswith(".md"): continue
        raw = open(os.path.join(jdir, fn), encoding="utf-8").read().replace("\r\n", "\n")
        m = re.match(r"^---\n(.*?)\n---\n(.*)$", raw, re.S)
        if not m: print(f"  skip {fn}: no front matter"); continue
        meta = {}
        for line in m.group(1).split("\n"):
            if ":" in line:
                k, v = line.split(":", 1); meta[k.strip().lower()] = v.strip().strip('"').strip("'")
        body_md = m.group(2)
        # Sources: page ranges may use an en dash; make them plain hyphens so the dash guard passes.
        if "## Sources" in body_md:
            a, b = body_md.split("## Sources", 1); body_md = a + "## Sources" + b.replace("\u2013", "-").replace("\u2014", "-")
        ds = meta.get("date", "TBD")
        try: d = datetime.date.fromisoformat(ds)
        except ValueError: d = None
        if not DRAFTS and (d is None or d > today): continue
        if d is None: d = today
        bad = re.search("[\u2013\u2014]", body_md + meta.get("title", "") + meta.get("description", "")) or re.search(r"\$\d", body_md)
        if bad: print(f"  skip {fn}: em or en dash, or a price, in the copy"); continue
        body_html, src_html = md_blocks(body_md)
        words = len(re.findall(r"\w+", re.sub(r"## Sources.*", "", body_md, flags=re.S)))
        posts.append({
            "slug": re.sub(r"[^a-z0-9-]+", "-", fn[:-3].lower()).strip("-"),
            "title": meta.get("title", fn[:-3]), "date": d, "draft": ds == "TBD" or d > today,
            "cornerstone": meta.get("cornerstone", "no").lower() in ("yes", "true", "y"),
            "category": meta.get("category", "Mind and Spirit"), "description": meta.get("description", ""),
            "author": meta.get("author", "Club Welli"), "image": meta.get("image", ""),
            "body": body_html, "sources": src_html, "minutes": max(1, round(words / 220)),
        })
    # Hero photo: category pool + stable hash of the slug; oldest first so new posts never change older ones,
    # and a post never repeats the photo of the post published just before it.
    posts.sort(key=lambda p: (p["date"], p["slug"]))
    prev = None
    for p in posts:
        if p["image"] and p["image"] in PHOTOS: p["photo"] = p["image"]
        else:
            pl = pool(CAT_POOL.get(p["category"], "ms"))
            i = int(hashlib.sha1(p["slug"].encode()).hexdigest(), 16) % len(pl)
            if pl[i] == prev: i = (i + 1) % len(pl)
            p["photo"] = pl[i]
        prev = p["photo"]
    posts.sort(key=lambda p: (p["date"], p["slug"]), reverse=True)
    return posts

def nice_date(d):
    return f"{d.strftime('%B')} {d.day}, {d.year}"

def post_card(root, p, big=False):
    sizes = "(max-width: 900px) 100vw, 58vw" if big else "(max-width: 700px) 100vw, 33vw"
    return (f'<a class="{"feat-card" if big else "post-card"} reveal" href="{root}journal/{p["slug"]}/" data-cat="{CAT_SLUG.get(p["category"], "other")}">'
            f'<div class="pc-img">{img(root, p["photo"], "", sizes)}</div>'
            f'<div class="pc-text"><span class="mini">{esc(p["category"])}</span><h3>{esc(p["title"])}</h3>'
            f'<p>{esc(p["description"])}</p><span class="meta">{nice_date(p["date"])} &middot; {p["minutes"]} min read</span></div></a>')

JOURNAL_COVERS = [
    ("The Journal", "Articles, essays and personal stories."),
    ("The Science", "Research broken down in plain language, clear about what is proven and what is still new."),
    ("The Welli Edit", "Our newsletter. The best of Live Welli in your inbox: new Journal pieces, research breakdowns, recommendations and event news. It is also the Welli List, the free first level of Welli Social."),
    ("The Library", "Books, podcasts and resources we love."),
    ("Conversations", "Interviews with experts and interesting people."),
    ("Guides", "Practical resources for living well."),
    ("Recommendations", "Products, places and experiences we would send a friend to."),
    ("Podcast", "A future Club Welli show. Stay tuned."),
    ("Substack", "Longer reads and letters from the founders."),
    ("Research digest", "The newest studies on living well, summed up."),
    ("Book clubs", "Read together, then talk it through."),
]
def journal_index(posts):
    r = "../"
    featured = [p for p in posts if p["cornerstone"]][:2]
    rest = [p for p in posts if p not in featured]
    used = {p["category"] for p in posts}
    chips = '<button class="chip" type="button" aria-pressed="true" data-filter="all">All</button>' + "".join(
        f'<button class="chip" type="button" aria-pressed="false" data-filter="{slug}">{name}</button>' for name, slug, _ in CATEGORIES)
    if posts:
        feat = "".join(post_card(r, p, True) for p in featured)
        grid = f'<div class="post-grid">{"".join(post_card(r, p) for p in rest)}</div>' if rest else ""
        listing = f'''<div class="chips reveal" role="group" aria-label="Filter by topic">{chips}</div>
    <div class="featured">{feat}</div>
    {grid}
    <p class="empty-filter" hidden>No stories in this topic yet. More are on the way.</p>'''
    else:
        listing = f'''<div class="empty reveal"><p class="accent">The first stories are on the way.</p><p>Essays, research made clear and conversations about living well, starting soon. Join the Welli List to get The Welli Edit when it lands.</p>{btn("#join", "Get The Welli Edit", "heritage")}</div>'''
    covers = "".join(f'<li><h3>{t}</h3><p>{d}</p></li>' for t, d in JOURNAL_COVERS)
    return hero(r, "journal-hero", "Calm mountain lake with a mirror reflection", "Live Welli &middot; Editorial and storytelling", "Be curious about the life you are living.",
        "Live Welli is our open front door, for everyone, including people not ready to book or attend. Stories, research made clear and conversations about living well.",
        "Good reading for a good life.", ctas=[("#stories", "Read the Journal", "ivory"), ("#join", "Get The Welli Edit", "ivory-line")],
        mark=f'<img class="hero-seal" src="{r}assets/brand/live-seal-outline-white.png" alt="Live Welli" width="80" height="80">\n    ') + f'''
<section class="section journal" id="stories" aria-labelledby="st-h">
  <div class="wrap">
    {sec_head("The Journal", "Stories for a life well lived.", "", False, "st-h")}
    {listing}
  </div>
</section>

<section class="section covers tone-powder" aria-labelledby="cv-h">
  <div class="wrap">
    {sec_head("What Live Welli covers", "Read, listen and learn.", "", False, "cv-h")}
    <ul class="cover-list reveal">{covers}</ul>
  </div>
</section>
''' + note("<b>Our promise.</b> Live Welli is for learning, not medical advice. Partner content and recommendations are always clearly labeled, and our recommendations are never for sale.") + signup("journal", "Get The Welli Edit", "The best of Live Welli in your inbox: new Journal pieces, research breakdowns, recommendations and event news. Subscribing puts you on the Welli List, the free first level of Welli Social.", "Subscribe") + r'''
<script>
(function () {
  var chips = document.querySelectorAll('.chips .chip'); if (!chips.length) return;
  var cards = document.querySelectorAll('[data-cat]'), empty = document.querySelector('.empty-filter');
  chips.forEach(function (c) { c.addEventListener('click', function () {
    var f = c.getAttribute('data-filter'), n = 0;
    chips.forEach(function (x) { x.setAttribute('aria-pressed', x === c ? 'true' : 'false'); });
    cards.forEach(function (el) { var show = f === 'all' || el.getAttribute('data-cat') === f; el.hidden = !show; if (show) { n++; el.classList.add('in'); } });
    if (empty) empty.hidden = n > 0;
  }); });
})();
</script>'''

def post_page(p, posts):
    r = "../../"
    related = [x for x in posts if x is not p and x["category"] == p["category"]]
    related += [x for x in posts if x is not p and x not in related]
    related = related[:3]
    ph = PHOTOS[p["photo"]]
    authors = ["Remi Rae", "Dr. Pat Taylor"] if "Club Welli Founders" in p["author"] else [a.strip() for a in re.split(r"\s+and\s+|,", p["author"]) if a.strip()]
    ld = {
        "@context": "https://schema.org", "@type": "Article", "headline": p["title"], "description": p["description"],
        "datePublished": p["date"].isoformat(), "dateModified": p["date"].isoformat(),
        "author": [{"@type": "Person", "name": a} for a in authors],
        "image": f"{SITE}/assets/photos/{p['photo']}.jpg", "articleSection": p["category"],
        "mainEntityOfPage": f"{SITE}/journal/{p['slug']}/",
        "publisher": {"@type": "Organization", "name": "Club Welli", "url": SITE, "logo": {"@type": "ImageObject", "url": f"{SITE}/assets/brand/logo-512.png"}},
    }
    head = f'\n<meta property="article:published_time" content="{p["date"].isoformat()}">\n<meta property="article:section" content="{esc(p["category"])}">\n<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>'
    rel = f'''<section class="section related" aria-labelledby="rel-h"><div class="wrap">{sec_head("Keep reading", "More from Live Welli", "", False, "rel-h")}<div class="post-grid">{"".join(post_card(r, x) for x in related)}</div></div></section>''' if related else ""
    srcs = f'<section class="sources" aria-labelledby="src-h"><h2 id="src-h">Sources</h2>{p["sources"]}</section>' if p["sources"] else ""
    body = f'''<article class="post">
  <header class="post-head">
    <div class="wrap-narrow reveal">
      <nav class="crumbs" aria-label="Breadcrumb"><a href="{r}journal/">Live Welli</a><span aria-hidden="true">/</span><span>{esc(p["category"])}</span></nav>
      <h1>{esc(p["title"])}</h1>
      <p class="lead">{esc(p["description"])}</p>
      <p class="meta">By {esc(p["author"])} &middot; <time datetime="{p["date"].isoformat()}">{nice_date(p["date"])}</time> &middot; {p["minutes"]} min read</p>
    </div>
  </header>
  <figure class="post-hero">{img(r, p["photo"], "", "(max-width: 1240px) 100vw, 1240px", eager=True)}<figcaption>Photo by <a href="{ph["page"]}">{esc(ph["photographer"])}</a> on Unsplash</figcaption></figure>
  <div class="prose wrap-narrow">
{p["body"]}
    {srcs}
    <p class="post-note">Live Welli is for learning, not medical advice. Wellness practices complement medical care and never replace it. Talk with your own clinician about your health.</p>
  </div>
</article>
{rel}
''' + signup("journal", "Get The Welli Edit", "Join the Welli List and new stories land in your inbox.", "Subscribe")
    return body, head

# ---------------------------------------------------------------- Welli Shop
CATS = {c["slug"]: c for c in MERCH["categories"]}
PRODUCTS = MERCH["products"]

def merch_img(root, file, alt, cls="", eager=False):
    load = "" if eager else ' loading="lazy"'
    c = f' class="{cls}"' if cls else ""
    return f'<img{c} src="{root}assets/merch/{file}" alt="{esc(alt)}" width="1200" height="1500"{load} decoding="async">'

def p_card(root, p):
    im = p["images"][0]
    return (f'<a class="p-card" href="{root}shop/{p["slug"]}/"><div class="p-img">{merch_img(root, im["file"], im["label"])}</div>'
            f'<span class="p-brand">{esc(p.get("brand", "Welli"))}</span><h3 class="p-name">{esc(p["name"])}</h3><span class="p-status">Coming soon</span></a>')

def soon_card(root, s):
    return (f'<div class="p-card soon"><div class="p-img"><img src="{root}assets/brand/club-seal-heritage.png" alt="" width="96" height="96" loading="lazy"></div>'
            f'<span class="p-brand">{esc(s.get("brand", "Welli"))}</span><h3 class="p-name">{esc(s["name"])}</h3><span class="p-status">Coming soon</span></div>')

def cat_cards(root, slug, limit=None):
    ps = [p for p in PRODUCTS if p["category"] == slug]
    cards = [p_card(root, p) for p in ps] + [soon_card(root, s) for s in MERCH.get("coming_soon", []) if s.get("category") == slug]
    return cards[:limit] if limit else cards

def shop_row(root, c, limit=4):
    cards = cat_cards(root, c["slug"], limit)
    if not cards: return ""
    return f'''<section class="shop-row reveal" aria-labelledby="row-{c["slug"]}">
    <div class="row-head"><div><h2 id="row-{c["slug"]}">{esc(c["name"])}</h2><p>{esc(c["blurb"])}</p></div><a class="pill" href="{root}shop/category/{c["slug"]}/">See more</a></div>
    <div class="product-grid">{"".join(cards)}</div>
  </section>'''

def discover_strip(root, posts):
    cards = []
    for p in posts[:3]:
        cards.append((f'{root}journal/{p["slug"]}/', p["photo"], p["category"], p["title"]))
    fill = [("The Journal", "Articles, essays and personal stories.", "ms-1"), ("The Science", "Research made clear, in plain language.", "eb-1"), ("The Welli Edit", "Our newsletter of good finds and events.", "rr-4")]
    for t, d, k in fill[: 3 - len(cards)]:
        cards.append((f"{root}journal/", k, "Live Welli", t))
    items = "".join(f'<a class="disc-card" href="{h}"><div class="pc-img">{img(root, k, "", "(max-width: 700px) 100vw, 33vw")}</div><span class="mini">{esc(c)}</span><h3>{esc(t)}</h3></a>' for h, k, c, t in cards)
    return f'''<section class="section discover" aria-labelledby="dc-h"><div class="wrap">
    <div class="sec-head center reveal"><span class="eyebrow">Live Welli</span><h2 id="dc-h">Shop, read and discover.</h2></div>
    <div class="disc-grid reveal">{items}</div>
    <div class="center-row">{btn(root + "journal/", "Visit Live Welli", "line")}</div>
  </div></section>'''

def shop(posts):
    r = "../"
    rows = [shop_row(r, c) for c in MERCH["categories"]]
    banner = f'''<section class="ed-banner reveal">
    {img(r, "shop-banner", "Two friends walking into snowy hills", "100vw")}
    <div class="hero-scrim" aria-hidden="true"></div>
    <div class="ed-text"><span class="eyebrow">The Welli Edit</span><p class="ed-line">Made for living.</p><p>Washed cotton, premium embroidery and tonal blues. Things you will want to wear and carry, from the run to the dinner to the slow morning after.</p></div>
  </section>'''
    also = offer_list([
        ("Accessories", "Tote bags, water bottles and everyday essentials."),
        ("Journals", "For setting intentions and reflecting on the week."),
        ("Workbooks", "Goal setting for one, or for two."),
        ("Digital", "Meditations, breathwork recordings and guides."),
        ("Limited collections", "Event pieces and seasonal collaborations."),
        ("Curated essentials", "Things we use and love."),
    ], 3)
    return hero(r, "shop-hero", "Friends relaxing in camp chairs in the snow", "Welli Shop &middot; Merchandise and lifestyle", "Made for living.",
        "", "More life, please.", ctas=[("#collection", "Shop the first look", "ivory"), ("#join", "Get early access", "ivory-line")], size="hero-short") + f'''
<section class="section shop" id="collection" aria-labelledby="col-h">
  <div class="wrap">
    <div class="sec-head reveal"><span class="eyebrow">First look</span><h2 id="col-h">The first collection</h2><p class="lead">Early previews. Final colors, fits and embroidery may change before launch.</p></div>
    {rows[0]}
  </div>
  {banner}
  <div class="wrap">
    {"".join(rows[1:])}
  </div>
</section>
{discover_strip(r, posts)}
<section class="section tone-ivory2" aria-labelledby="also-h"><div class="wrap">{sec_head("Also on the way", "More to carry and keep.", "", False, "also-h")}{also}</div></section>
''' + signup("shop", "Be first for the first drop", "Join the Welli List for early access when the collection goes live.", "Get early access")

def shop_category(c):
    r = "../../../"
    cards = cat_cards(r, c["slug"])
    return f'''<section class="section shop page-top">
  <div class="wrap">
    <nav class="crumbs reveal" aria-label="Breadcrumb"><a href="{r}shop/">Welli Shop</a><span aria-hidden="true">/</span><span>{esc(c["name"])}</span></nav>
    <div class="sec-head reveal"><span class="eyebrow">Welli Shop</span><h1>{esc(c["name"])}</h1><p class="lead">{esc(c["blurb"])} Early previews. Final colors, fits and embroidery may change before launch.</p></div>
    <div class="product-grid reveal">{"".join(cards)}</div>
  </div>
</section>''' + signup("shop", "Be first for the first drop", "Join the Welli List for early access when the collection goes live.", "Get early access")

def product_page(p):
    r = "../../"
    ims = p["images"]
    thumbs = "".join(f'<button class="g-thumb" type="button" data-i="{i}" aria-pressed="{"true" if i == 0 else "false"}" aria-label="Show {esc(im["label"])}">{merch_img(r, im["file"], "")}</button>' for i, im in enumerate(ims))
    data = json.dumps([{"src": f'{r}assets/merch/{im["file"]}', "alt": im["label"], "c": im.get("colorway", ""), "p": im.get("placement", "")} for im in ims])
    colorways = list(dict.fromkeys(im["colorway"] for im in ims if im.get("colorway")))
    placements = list(dict.fromkeys(im["placement"] for im in ims if im.get("placement")))
    sw = MERCH.get("swatches", {})
    sw_html = ""
    if colorways:
        sw_html = f'<div class="opt"><span class="opt-label">Colorway: <b class="opt-c">{esc(colorways[0])}</b></span><div class="swatches">' + "".join(
            f'<button class="swatch" type="button" data-c="{esc(c)}" aria-pressed="{"true" if i == 0 else "false"}" aria-label="{esc(c)}" style="--sw:{sw.get(c, "#CFC8BA")}"></button>' for i, c in enumerate(colorways)) + "</div></div>"
    pl_html = ""
    if placements:
        pl_html = f'<div class="opt"><span class="opt-label">Logo placement</span><div class="chips">' + "".join(
            f'<button class="chip" type="button" data-p="{esc(x)}" aria-pressed="{"true" if i == 0 else "false"}">{esc(x)}</button>' for i, x in enumerate(placements)) + "</div></div>"
    more = [x for x in PRODUCTS if x is not p][:4]
    return f'''<section class="pdp page-top">
  <div class="wrap">
    <nav class="crumbs" aria-label="Breadcrumb"><a href="{r}shop/">Welli Shop</a><span aria-hidden="true">/</span><a href="{r}shop/category/{p["category"]}/">{esc(CATS[p["category"]]["name"])}</a></nav>
    <div class="pdp-grid">
      <div class="gallery">
        <div class="g-main">{merch_img(r, ims[0]["file"], ims[0]["label"], "g-main-img", eager=True)}</div>
        {f'<div class="g-thumbs">{thumbs}</div>' if len(ims) > 1 else ""}
      </div>
      <div class="pdp-info">
        <span class="p-brand">{esc(p.get("brand", "Welli"))}</span>
        <h1 class="p-title">{esc(p["name"])}</h1>
        <p class="p-status">Coming soon{f' <span class="p-credit">&middot; {esc(p["credit"])}</span>' if p.get("credit") else ""}</p>
        <p class="lead">{esc(p["description"])}</p>
        {sw_html}{pl_html}
        <div class="pdp-form" id="join">
          <p class="opt-label">Notify me when it drops</p>
          <form class="signup-form" data-page="shop" data-done="Thank you. We will email you when it drops.">{SIGNUP_TRAP}<input type="email" name="email" placeholder="Your email" aria-label="Email address" required><button class="btn btn-heritage" type="submit">Notify me</button></form>
          <p class="small">Free. You will also join the Welli List. Unsubscribe any time.</p>
        </div>
        <div class="pdp-story">
          <h2>The story</h2><p>{esc(p["story"])}</p>
          <h2>Materials</h2><p>{esc(p["materials"])}</p>
        </div>
      </div>
    </div>
  </div>
</section>
<section class="section more-products"><div class="wrap">
  <div class="row-head"><div><h2>More from the first collection</h2></div><a class="pill" href="{r}shop/">See more</a></div>
  <div class="product-grid">{"".join(p_card(r, x) for x in more)}</div>
</div></section>
<script>
(function () {{
  var D = {data}, main = document.querySelector('.g-main-img'), cur = 0;
  var thumbs = document.querySelectorAll('.g-thumb'), sws = document.querySelectorAll('.swatch'), pls = document.querySelectorAll('[data-p]'), cl = document.querySelector('.opt-c');
  function show(i) {{
    cur = i; main.src = D[i].src; main.alt = D[i].alt;
    thumbs.forEach(function (t) {{ t.setAttribute('aria-pressed', +t.getAttribute('data-i') === i ? 'true' : 'false'); }});
    sws.forEach(function (s) {{ s.setAttribute('aria-pressed', s.getAttribute('data-c') === D[i].c ? 'true' : 'false'); }});
    pls.forEach(function (s) {{ s.setAttribute('aria-pressed', s.getAttribute('data-p') === D[i].p ? 'true' : 'false'); }});
    if (cl) cl.textContent = D[i].c;
  }}
  function pick(c, p) {{
    var best = -1;
    D.forEach(function (d, i) {{ if (best < 0 && d.c === c && d.p === p) best = i; }});
    if (best < 0) D.forEach(function (d, i) {{ if (best < 0 && (c ? d.c === c : d.p === p)) best = i; }});
    if (best >= 0) show(best);
  }}
  thumbs.forEach(function (t) {{ t.addEventListener('click', function () {{ show(+t.getAttribute('data-i')); }}); }});
  sws.forEach(function (s) {{ s.addEventListener('click', function () {{ pick(s.getAttribute('data-c'), D[cur].p); }}); }});
  pls.forEach(function (s) {{ s.addEventListener('click', function () {{ var c = D[cur].c, p = s.getAttribute('data-p'), ok = D.some(function (d) {{ return d.c === c && d.p === p; }}); pick(ok ? c : null, p); }}); }});
}})();
</script>'''

# ---------------------------------------------------------------- feeds, credits, writing
def redirect(to):
    return f'<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="robots" content="noindex, nofollow"><meta http-equiv="refresh" content="0; url={to}"><link rel="canonical" href="{to}"><title>Moved</title></head><body><a href="{to}">This page has moved.</a></body></html>\n'

def write(rel, text):
    p = os.path.join(ROOT, rel); os.makedirs(os.path.dirname(p), exist_ok=True)
    if re.search("[\u2013\u2014]", text): raise SystemExit(f"{rel}: em or en dash in copy")
    if re.search(r"\$\d", text): raise SystemExit(f"{rel}: price in copy")
    open(p, "w", encoding="utf-8").write(text)

def page(rel, path, *a, **k):
    write(rel, layout(*a, path=path, **k))
    SITEMAP.append((path, None))

def rss(posts):
    items = "".join(f'''
  <item>
    <title>{esc(p["title"])}</title>
    <link>{SITE}/journal/{p["slug"]}/</link>
    <guid isPermaLink="true">{SITE}/journal/{p["slug"]}/</guid>
    <pubDate>{format_datetime(datetime.datetime(p["date"].year, p["date"].month, p["date"].day, 6, 0, tzinfo=datetime.timezone(datetime.timedelta(hours=-7))))}</pubDate>
    <category>{esc(p["category"])}</category>
    <description>{esc(p["description"])}</description>
  </item>''' for p in posts[:30])
    return f'''<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom">
<channel>
  <title>Live Welli</title>
  <link>{SITE}/journal/</link>
  <atom:link href="{SITE}/journal/feed.xml" rel="self" type="application/rss+xml"/>
  <description>Good reading for a good life. Stories, research made clear and conversations about living well from Club Welli.</description>
  <language>en-us</language>{items}
</channel>
</rss>
'''

def credits():
    rows = "\n".join(f"| `{k}.jpg` (+ `{k}-900.jpg`) | {m['photographer']} ([@{m['handle']}](https://unsplash.com/@{m['handle']})) | {m['page']} | Unsplash License |" for k, m in sorted(PHOTOS.items()))
    return f"""# Photo credits

All lifestyle photos on clubwelli.com are free stock photos from Unsplash, used under the Unsplash License
(https://unsplash.com/license): free to use, no permission needed, attribution appreciated. No AI images.
Each photo has a full size (up to 2400 px wide) and a 900 px wide version for phones.
This file is written by `_src/build.py` from `_src/photos.json`. Merch mockups in `assets/merch` are not stock photos.

| File | Photographer | Source | License |
|---|---|---|---|
{rows}
"""

# ---------------------------------------------------------------- build
POSTS = read_posts()
page("index.html", "", "./", "Club Welli | A life well lived", f"{MANIFESTO} Welli Health, Welli Mind, Welli Body, Welli Social, Live Welli and Welli Shop.", "home", home(), image="home-hero")
page("mind/index.html", "mind/", "../", "Welli Mind | Club Welli", "Shift Sessions with Remi, coaching, breathwork and meditation.", "mind", mind(), hero=True, image="mind-hero")
page("body/index.html", "body/", "../", "Welli Body | Club Welli", "Training, strength, mobility and recovery to experience more of life.", "body", body(), hero=True, image="body-hero")
page("social/index.html", "social/", "../", "Welli Social | Club Welli", "Run club, sauna and cold plunge, dinners, music and retreats. Life is better in good company.", "social", social(), hero=True, image="social-hero")
page("journal/index.html", "journal/", "../", "Live Welli | Club Welli", "The Journal, The Science and The Welli Edit. Good reading for a good life.", "journal", journal_index(POSTS), hero=True, image="journal-hero")
for p in POSTS:
    b, h = post_page(p, POSTS)
    write(f"journal/{p['slug']}/index.html", layout("../../", f"{p['title']} | Live Welli", p["description"], "journal", b, path=f"journal/{p['slug']}/", image=p["photo"], og_type="article", head_extra=h))
    SITEMAP.append((f"journal/{p['slug']}/", p["date"].isoformat()))
write("journal/feed.xml", rss(POSTS))
# journal/ is fully generated: drop pages for posts that are no longer published (or were only previewed with --drafts).
import shutil
for d in os.listdir(os.path.join(ROOT, "journal")):
    full = os.path.join(ROOT, "journal", d)
    if os.path.isdir(full) and d not in {p["slug"] for p in POSTS} and os.path.exists(os.path.join(full, "index.html")):
        shutil.rmtree(full)
page("shop/index.html", "shop/", "../", "Welli Shop | Club Welli", "Apparel and everyday essentials with the Welli mark. The first collection is on the way.", "shop", shop(POSTS), hero=True, image="shop-hero")
for c in MERCH["categories"]:
    page(f"shop/category/{c['slug']}/index.html", f"shop/category/{c['slug']}/", "../../../", f"{c['name']} | Welli Shop", c["blurb"], "shop", shop_category(c))
for p in PRODUCTS:
    page(f"shop/{p['slug']}/index.html", f"shop/{p['slug']}/", "../../", f"{p['name']} | Welli Shop", p["description"], "shop", product_page(p))
for old, new in {"events": "../social/", "club": "../social/", "coaching": "../mind/", "method": "../mind/", "apparel": "../shop/"}.items():
    write(f"{old}/index.html", redirect(new))
today = denver_today().isoformat()
write("sitemap.xml", '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "".join(
    f"  <url><loc>{SITE}/{pth}</loc><lastmod>{lm or today}</lastmod></url>\n" for pth, lm in SITEMAP) + "</urlset>\n")
# Public since 2026-12-18 (owner approved indexing).
write("robots.txt", "User-agent: *\nAllow: /\nSitemap: https://clubwelli.com/sitemap.xml\n")
write("assets/photos/CREDITS.md", credits())
print(f"built index, mind, body, social, journal ({len(POSTS)} posts{', drafts shown' if DRAFTS else ''}), shop ({len(PRODUCTS)} products), sitemap, feed + redirects")
