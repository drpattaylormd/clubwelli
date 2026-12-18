#!/usr/bin/env python3
"""Club Welli static site (clubwelli.com, GitHub Pages from main /).
Pages are written to the repo root from the templates in this file. Run: python3 _src/build.py
PLACEHOLDER COPY: every block marked <!-- placeholder --> is draft copy for Pat to replace (2026-12-17).
Kit: each page posts to its own Kit form (KIT_FORMS)."""
import os, re
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# Kit form IDs (Club Welli Kit account, created 2026-12-17). One form per page, so signups show which page they came from.
KIT_FORMS = {"club-welli": "10350922", "club-welli-events": "10350927", "club-welli-coaching": "10350930", "club-welli-apparel": "10350931"}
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
<meta name="theme-color" content="#F5F1E8">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<link rel="icon" href="{root}assets/brand/favicon.svg" type="image/svg+xml">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Nunito+Sans:opsz,wght@6..12,400;6..12,600;6..12,700;6..12,800&display=swap" rel="stylesheet">
<link rel="stylesheet" href="{root}assets/club.css">
</head>
<body>
<header class="site-header">
  <div class="wrap">
    <a class="badge-link" href="{root}" aria-label="Club Welli home"><img src="{root}assets/brand/badge-cobalt.svg" alt="Club Welli" width="52" height="52"></a>
    <nav class="nav" aria-label="Main">
      {nav(HEALTH_URL, "Health", "health", True)}
      {nav(root + "events/", "Events", "events")}
      {nav(root + "coaching/", "Coaching", "coaching")}
      {nav(root + "apparel/", "Apparel", "apparel")}
    </nav>
  </div>
</header>
<main>
{body}
</main>
<footer class="site-footer">
  <div class="wrap">
    <div class="footer-grid">
      <img src="{root}assets/brand/welli-cream.svg" alt="Welli" width="200" height="85">
      <nav aria-label="Footer">
        <a href="{HEALTH_URL}">Health</a><a href="{root}events/">Events</a><a href="{root}coaching/">Coaching</a><a href="{root}apparel/">Apparel</a>
      </nav>
    </div>
    <p class="fine">Club Welli. A life well lived. &copy; 2026 Club Welli. All rights reserved.</p>
  </div>
</footer>
<script>
document.querySelectorAll('form.signup-form').forEach(function (f) {{
  f.addEventListener('submit', function (e) {{
    e.preventDefault();
    var email = f.querySelector('input[type=email]').value.trim(); if (!email) return;
    var id = f.getAttribute('data-kit-form');
    var done = function () {{ f.outerHTML = '<p class="signup-done">Thanks. You are on the list.</p>'; }};
    if (!id) return done();
    var body = new FormData(); body.append('email_address', email);
    fetch('https://app.kit.com/forms/' + id + '/subscriptions', {{ method: 'POST', body: body, mode: 'no-cors' }}).then(done, done);
  }});
}});
</script>
</body>
</html>
'''

def signup(tag, heading, text, button="Join the list"):
    return f'''<section class="section signup on-dark" id="join">
  <div class="wrap">
    <span class="eyebrow">Stay in the loop</span>
    <h2>{heading}</h2>
    <p class="lead">{text}</p>
    <form class="signup-form" data-kit-form="{KIT_FORMS[tag]}"><input type="email" name="email" placeholder="Your email" aria-label="Email address" required><button class="btn btn-cream" type="submit">{button}</button></form>
  </div>
</section>'''

HOME = f'''<section class="intro" aria-label="A life well lived">
  <div class="wrap">
    <video id="intro" src="./assets/video/club-intro.mp4" poster="./assets/video/club-intro-start.jpg" muted playsinline autoplay preload="auto" aria-label="A Life Well Lived becomes the Welli logo"></video>
  </div>
  <div class="intro-copy">
    <!-- placeholder -->
    <h1 style="font-size:clamp(30px,4.6vw,52px);margin-bottom:16px">Better together, for life.</h1>
    <p>Club Welli brings together people who want to live well, in body, mind, spirit, and community. We train, eat, talk, and grow side by side, because healthy habits stick when you share them.</p>
    <div class="cta-row"><a class="btn btn-cobalt" href="#join">Join the list</a><a class="btn btn-cream" style="border:1px solid var(--line)" href="#ways">Explore the club</a></div>
  </div>
</section>

<section class="section pillars" aria-labelledby="pillars-h">
  <div class="wrap">
    <span class="eyebrow">What we focus on</span>
    <h2 id="pillars-h">Four kinds of health</h2>
    <!-- placeholder -->
    <p class="lead">A life well lived is more than a good blood test. We focus on four kinds of health that build on each other.</p>
    <div class="pillar-grid">
      <article class="pillar"><img src="./assets/photos/run-group.jpg" alt="Friends running together on a trail" loading="lazy"><div><h3>Physical</h3><p>Move, lift, sleep, and eat in ways that keep you strong for decades. Sweat is better with friends.</p></div></article>
      <article class="pillar"><img src="./assets/photos/calm-woman.jpg" alt="Woman sitting calmly in a garden" loading="lazy"><div><h3>Mental</h3><p>Build focus, calm, and resilience. Learn tools to handle stress instead of carrying it.</p></div></article>
      <article class="pillar"><img src="./assets/photos/yoga-group.jpg" alt="Group stretching outdoors together" loading="lazy"><div><h3>Spiritual</h3><p>Make room for purpose, gratitude, and quiet. Know what matters to you and live by it.</p></div></article>
      <article class="pillar"><img src="./assets/photos/meal-group.jpg" alt="Friends sharing a healthy meal outdoors" loading="lazy"><div><h3>Community</h3><p>Find your people. Show up for each other, share meals, and celebrate the wins together.</p></div></article>
    </div>
  </div>
</section>

<section class="section band on-dark" aria-labelledby="why-h">
  <div class="wrap band-grid">
    <img src="./assets/photos/hike-group.jpg" alt="Group of friends hiking together" loading="lazy">
    <div>
      <span class="eyebrow">Why a club</span>
      <!-- placeholder -->
      <h2 id="why-h">Health is a team sport</h2>
      <p class="lead">Most people know what to do. The hard part is doing it week after week. Club Welli makes it easier with people who expect to see you.</p>
      <ul>
        <li>Group workouts, runs, and hikes</li>
        <li>Talks and workshops with doctors and coaches</li>
        <li>Shared meals and social events</li>
        <li>Coaching that keeps you on track</li>
      </ul>
    </div>
  </div>
</section>

<section class="section ways" id="ways" aria-labelledby="ways-h">
  <div class="wrap">
    <span class="eyebrow">Ways to join in</span>
    <h2 id="ways-h">Find your way in</h2>
    <div class="way-grid">
      <a class="way" href="{HEALTH_URL}"><span class="tag">Welli Health</span><h3>Health</h3><p>Physician-led care for longevity, metabolic health, and hormones.</p><span class="go">Visit Welli Health &rarr;</span></a>
      <a class="way" href="./events/"><span class="tag">Coming soon</span><h3>Events</h3><p>Group workouts, talks, retreats, and meetups.</p><span class="go">See events &rarr;</span></a>
      <a class="way" href="./coaching/"><span class="tag">Coming soon</span><h3>Coaching</h3><p>One-on-one and group coaching for habits that last.</p><span class="go">See coaching &rarr;</span></a>
      <a class="way" href="./apparel/"><span class="tag">Coming soon</span><h3>Apparel</h3><p>Gear for training, travel, and everyday life.</p><span class="go">See apparel &rarr;</span></a>
    </div>
  </div>
</section>

{signup("club-welli", "Be the first to know", "Club Welli is just getting started. Join the list for early news on events, coaching, and apparel.")}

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

def soon(key, title, photo, alt, h1, sub, items, tag, su_heading, su_text):
    cards = "\n".join(f'      <article><h3>{t}</h3><p>{d}</p></article>' for t, d in items)
    return f'''<section class="cs-hero on-dark">
  <img src="../assets/photos/{photo}" alt="{alt}">
  <div class="wrap">
    <span class="cs-soon">Coming soon</span>
    <!-- placeholder -->
    <h1>{h1}</h1>
    <p>{sub}</p>
    <div class="cta-row"><a class="btn btn-cream" href="#join">Get early access</a></div>
  </div>
</section>
<section class="section">
  <div class="wrap">
    <span class="eyebrow">What to expect</span>
    <h2>{title}</h2>
    <!-- placeholder -->
    <div class="cs-list">
{cards}
    </div>
  </div>
</section>
{signup(tag, su_heading, su_text, "Get early access")}'''

PAGES = {
  "events": dict(title="Events", photo="run-group.jpg", alt="Friends running together at sunrise",
    h1="Events", sub="Workouts, talks, and get-togethers that make healthy living social. Our first events are on the way.",
    items=[("Move together", "Group runs, hikes, strength sessions, and mobility classes for every level."),
           ("Learn together", "Talks and workshops with doctors, coaches, and experts on aging well."),
           ("Gather together", "Shared meals, socials, and retreats with people who get it.")],
    tag="club-welli-events", su_heading="Hear about events first", su_text="Join the list and we will send you dates and spots before anyone else."),
  "coaching": dict(title="Coaching", photo="mobility-group.jpg", alt="Group doing mobility work together",
    h1="Coaching", sub="Real support to build habits that last, for your body, mind, and life. Coaching opens soon.",
    items=[("One-on-one", "A coach in your corner to set goals, plan your week, and keep you honest."),
           ("Small groups", "Train and check in with a few people who share your goals."),
           ("Whole-life focus", "Sleep, food, movement, stress, and purpose, all in one plan.")],
    tag="club-welli-coaching", su_heading="Get first access to coaching", su_text="Spots will be limited. Join the list to hear when coaching opens."),
  "apparel": dict(title="Apparel", photo="hike-couple.jpg", alt="Couple hiking together on a mountain trail",
    h1="Apparel", sub="Comfortable gear made for training, travel, and everyday life. The first drop is coming soon.",
    items=[("Train", "Pieces that move with you, from the gym to the trail."),
           ("Travel", "Easy layers that look good wherever the day takes you."),
           ("Everyday", "Classic Welli basics you will reach for again and again.")],
    tag="club-welli-apparel", su_heading="Be first for the first drop", su_text="Join the list for early access when Club Welli apparel goes live."),
}

def write(rel, html):
    p = os.path.join(ROOT, rel); os.makedirs(os.path.dirname(p), exist_ok=True)
    if re.search("[\u2013\u2014]", html): raise SystemExit(f"{rel}: em or en dash in copy")
    open(p, "w").write(html)

write("index.html", layout("./", "Club Welli | A life well lived", "Club Welli brings like-minded people together for physical, mental, spiritual, and community health.", "home", HOME))
for key, d in PAGES.items():
    body = soon(key, d["title"], d["photo"], d["alt"], d["h1"], d["sub"], d["items"], d["tag"], d["su_heading"], d["su_text"])
    write(f"{key}/index.html", layout("../", f"{d['title']} | Club Welli", d["sub"], key, body))
write("robots.txt", "User-agent: *\nDisallow: /\n")
print("built index + " + ", ".join(PAGES))
