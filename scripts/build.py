#!/usr/bin/env python3
"""Build the StateHopper site: writes the static HTML pages from the templates below.

Run from the repo root:  python3 scripts/build.py

The look comes only from the shared Hopper design system (assets/style.css and
assets/airmail.css, copied from ExpatHopper). Don't add new colors, fonts or styles
here; propose changes to the design system first so both sites stay matched.
"""
import datetime
import html
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = "https://statehopper.com"
ASSET_V = "20261215a"  # bump when assets/*.css or assets/*.js change (Cloudflare caches them)
PRELAUNCH = True  # True: every page is noindex and robots.txt blocks crawlers. Set False on launch day.
YEAR = datetime.date.today().year

PHOTOS = json.load(open(os.path.join(ROOT, "data", "photos.json")))

LOGO = """<svg viewBox="0 0 40 40" aria-hidden="true"><circle cx="20" cy="20" r="19" fill="#d2603a"/><path d="M8 27c3-13 21-13 24 0" fill="none" stroke="#fff" stroke-width="3" stroke-linecap="round" stroke-dasharray="1 5"/><circle cx="8" cy="27" r="3.2" fill="#fff"/><circle cx="32" cy="27" r="3.2" fill="#f2b441"/></svg>"""

# Tool names follow ExpatHopper (Alistair, December 15, 2026: "Same names").
NAV = [
    ("/find/", "Dream town finder"),
    ("/states/", "States"),
    ("/grandkid-index/", "Grandkid Index"),
    ("/cost-compare/", "Cost Compare"),
    ("/shortlist/", "Shortlist"),
    ("/about/", "About"),
]


def e(s):
    return html.escape(str(s), quote=True)


def layout(path, title, desc, body, jsonld=None):
    cur = ' aria-current="page"'
    nav = "".join(f'<a href="{href}"{cur if path.startswith(href) else ""}>{label}</a>' for href, label in NAV)
    canonical = SITE + path
    full_title = title if title.startswith("StateHopper") else f"{title} | StateHopper"
    robots = '<meta name="robots" content="noindex">\n' if PRELAUNCH else ""
    ld = f'<script type="application/ld+json">{json.dumps(jsonld)}</script>\n' if jsonld else ""
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(full_title)}</title>
<meta name="description" content="{e(desc)}">
{robots}<link rel="canonical" href="{canonical}">
<meta property="og:type" content="website">
<meta property="og:title" content="{e(full_title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{canonical}">
<meta name="theme-color" content="#fbf7f1">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="icon" href="/favicon-32.png" sizes="32x32" type="image/png">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=DM+Serif+Display&family=Atkinson+Hyperlegible:ital,wght@0,400;0,700;1,400&family=Caveat:wght@500&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/assets/style.css?v={ASSET_V}">
<link rel="stylesheet" href="/assets/airmail.css?v={ASSET_V}">
{ld}</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<header class="site-header">
  <div class="wrap">
    <a class="brand" href="/">{LOGO}<span>State<b>Hopper</b></span></a>
    <button class="nav-toggle" aria-expanded="false" aria-controls="nav">Menu</button>
    <nav class="nav" id="nav" aria-label="Main">{nav}</nav>
  </div>
</header>
<main id="main">
{body}
</main>
<footer class="site-footer">
  <div class="wrap">
    <div class="cols">
      <div>
        <h4>StateHopper</h4>
        <p>Hop, don't jump. Free tools that help Americans choose a new state and town, try it before moving, and always keep a way home.</p>
      </div>
      <div>
        <h4>Tools</h4>
        <ul>
          <li><a href="/find/">Dreamhop: find your town</a></li>
          <li><a href="/hop-planner/">Hop Planner</a></li>
          <li><a href="/grandkid-index/">Grandkid Index</a></li>
          <li><a href="/cost-compare/">Cost Compare</a></li>
        </ul>
      </div>
      <div>
        <h4>About</h4>
        <ul>
          <li><a href="/states/">All states</a></li>
          <li><a href="/guides/">Guides</a></li>
          <li><a href="/about/">About StateHopper</a></li>
          <li><a href="/about/#standards">How we check facts</a></li>
          <li><a href="/privacy/">Privacy</a></li>
        </ul>
      </div>
    </div>
    <p class="fine">StateHopper gives general information, not legal, tax or financial advice. Rules and costs change often: check the official source and talk to a licensed professional before you act. &copy; {YEAR} StateHopper.</p>
  </div>
</footer>
<script src="/assets/site.js?v={ASSET_V}" defer></script>
</body>
</html>
"""


def write(path, text):
    out = os.path.join(ROOT, path.strip("/"), "index.html") if path.endswith("/") else os.path.join(ROOT, path.lstrip("/"))
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out, "w", encoding="utf-8") as f:
        f.write(text)


# What every town and state page will show. Each row: emoji, label, what we show, from where.
MEASURES = [
    ("💵", "Cost of living", "Prices against the US average, plus typical rent and home value", "BEA and the Census Bureau"),
    ("🧾", "Taxes", "State income tax, tax on Social Security and pensions, sales and property tax", "state revenue departments"),
    ("🛡️", "Crime", "Violent and property crime per 100,000 people", "the FBI"),
    ("🏫", "Schools", "District test scores on one national scale, so you can compare across states", "Stanford's Education Data Archive"),
    ("🏥", "Health care", "Hospitals nearby, their star ratings and the distance to the nearest", "Medicare's Care Compare"),
    ("💼", "Jobs and income", "Unemployment rate and median household income", "BLS and the Census Bureau"),
    ("🎓", "Colleges nearby", "Colleges within about 30 miles", "the Department of Education"),
    ("🌳", "Parks and trails", "Parks within a 10-minute walk, trail miles and bike lanes", "Trust for Public Land and OpenStreetMap"),
    ("🐕", "Dog parks", "Off-leash dog parks per 100,000 people", "Trust for Public Land and OpenStreetMap"),
    ("🎭", "Culture", "Museums, libraries, music and arts venues per person", "IMLS and the Census Bureau"),
    ("📈", "Growing or shrinking", "Population change over five years", "the Census Bureau"),
    ("☀️", "Climate", "Summer highs, winter lows and rainy days", "NOAA"),
    ("🗳️", "How the county votes", "Presidential results by county, 2016 to 2024", "MIT Election Data and Science Lab"),
    ("⚖️", "LGBTQ+ equality", "The city's score where HRC rates it, and state non-discrimination law", "HRC and state law"),
]


def home():
    ph = PHOTOS["hero/charleston"]
    tiles = "".join(
        f'<div class="tile muted"><div class="t-k"><span aria-hidden="true">{i}</span> {e(k)}</div>'
        f'<div class="t-s">{e(v)}. From {e(src)}.</div></div>'
        for i, k, v, src in MEASURES
    )
    body = f"""
<section class="am-hero" style="--img:url('/{ph['file']}')">
  <div class="wrap">
    <div class="am-intro">
      <h1>Hop, don't jump.</h1>
      <p>Find a town that fits, in a state that fits. Rent there for a season. Then decide.</p>
    </div>
    <div class="envelope"><div class="envelope-in">
      <div class="eyebrow">Dreamhop</div>
      <h2>Your dream town finder is on its way</h2>
      <p>Tell Dreamhop who's moving, your budget and what matters most. It will send back postcards of US towns that fit, each with real costs and where we found them.</p>
      <p>We're building it now, along with a page for every state.</p>
    </div></div>
  </div>
  <span class="am-credit">{e(ph['place'])}</span>
</section>

<section class="block am-band">
  <div class="wrap">
    <div class="am-letter"><h2>A gentler way to move to another state</h2><p>Most moving advice treats a new state as one big leap. We help you take it one reversible hop at a time.</p></div>
    <div class="am-promises">
      <div><h3>Real figures, with sources</h3><p>Every figure on the site links to where we found it, and says when we last checked.</p></div>
      <div><h3>Try it before you commit</h3><p>Plan a season in a new town with the <a href="/hop-planner/">Hop Planner</a>, before you sell up or sign a lease.</p></div>
      <div><h3>Always a way home</h3><p>The <a href="/grandkid-index/">Grandkid Index</a> shows how long the drive or flight back to family takes.</p></div>
    </div>
  </div>
</section>

<section class="block">
  <div class="wrap">
    <div class="section-head"><h2>Fourteen things we'll show for every town</h2><p>For singles, couples, families and retirees alike. You choose which ones matter to you.</p></div>
    <div class="grid four measures">{tiles}</div>
  </div>
</section>
"""
    return layout("/", "StateHopper: Hop, don't jump. Moving to another state",
                  "Free tools that help Americans choose a new state and town, try it before moving, and always keep a way home.",
                  body, jsonld={"@context": "https://schema.org", "@type": "Organization", "name": "StateHopper",
                                "url": SITE, "logo": SITE + "/logo-512.png",
                                "description": "Free tools that help Americans move to another state gradually."})


def about():
    body = """
<section class="block">
  <div class="wrap narrow prose">
    <div class="eyebrow">About</div>
    <h1>About StateHopper</h1>
    <p class="lede">StateHopper helps Americans move to another state the gentle way: try a town first, compare the real costs, and always keep a way home.</p>
    <p>We're for anyone weighing a move: singles, couples, families and retirees. People move for work, family, lower costs, better weather, more space or a fresh start. All of those are good reasons.</p>
    <p>We don't take sides. Where we show how a county votes or how a city scores on LGBTQ+ equality, we show the figures and where they come from, and you decide what they mean to you.</p>

    <h2 id="money">How we make money</h2>
    <p>Our tools are free. Before we launch, we'll explain here how the site pays for itself.</p>

    <h2 id="standards">How we check facts</h2>
    <ul>
      <li>Every figure links to where we found it, and shows when we last checked.</li>
      <li>We prefer official sources: federal agencies, state revenue departments and state law. Where we use a ranking from a private group, we name the group and show its score as its own.</li>
      <li>We explain; we don't advise. For your own situation, talk to a licensed professional, such as a tax adviser or a lawyer.</li>
    </ul>
    <p>Spotted something wrong or out of date? Tell us at <a href="mailto:corrections@statehopper.com">corrections@statehopper.com</a>.</p>
  </div>
</section>"""
    return layout("/about/", "About StateHopper",
                  "Who we are, how we check every figure, and how StateHopper helps Americans move to another state.", body)


def privacy():
    body = """
<section class="block">
  <div class="wrap narrow prose">
    <div class="eyebrow">Privacy</div>
    <h1>Privacy</h1>
    <p class="lede">Right now StateHopper stores nothing about you: no accounts, no sign-ups, no cookies and no tracking.</p>
    <h2>What happens when you visit</h2>
    <ul>
      <li>Our web host, Cloudflare, receives your request and your IP address, as any web host does, to deliver the page.</li>
      <li>Our fonts load from Google Fonts, so Google also receives your IP address and the page you're on.</li>
    </ul>
    <h2>When this changes</h2>
    <p>If we add sign-ups, a shortlist you can save, or visitor statistics, we'll say here exactly what we store, why and for how long, before it goes live.</p>
    <p>Questions? Write to <a href="mailto:team@statehopper.com">team@statehopper.com</a>.</p>
  </div>
</section>"""
    return layout("/privacy/", "Privacy", "What StateHopper stores about you: right now, nothing.", body)


# Pages for tools that aren't built yet. Each says plainly what it will do.
STUBS = [
    ("/find/", "Dreamhop", "Dreamhop: your dream town finder",
     "Tell Dreamhop who's moving, your budget and what matters most, and it sends back postcards of US towns that fit."),
    ("/states/", "States", "All 50 states and DC",
     "A page for every state: taxes, cost of living, schools, safety, health care, the outdoors, and the rules for moving in."),
    ("/grandkid-index/", "Grandkid Index", "Grandkid Index: how far from family?",
     "See how long the drive or flight back to family takes from every town on our list."),
    ("/cost-compare/", "Cost Compare", "Cost Compare: what your life would cost there",
     "Compare what you spend now with what the same life would cost in a new town, as a receipt you can share."),
    ("/hop-planner/", "Hop Planner", "Hop Planner: try a town for a season",
     "Plan a trial season somewhere new, and see when a move makes you a resident for tax, your driver's license and your car."),
    ("/shortlist/", "Shortlist", "Your shortlist",
     "Save the towns and states you like, and compare up to three side by side."),
    ("/guides/", "Guides", "Guides",
     "Plain answers to common questions about moving to another state."),
]


def stub(path, eyebrow, h1, lede):
    body = f"""
<section class="block">
  <div class="wrap narrow prose">
    <div class="eyebrow">{e(eyebrow)}</div>
    <h1>{e(h1)}</h1>
    <p class="lede">{e(lede)}</p>
    <div class="alert warn">We're building this now. It will be ready before StateHopper launches.</div>
    <p><a href="/">Back to the home page</a></p>
  </div>
</section>"""
    return layout(path, h1, lede, body)


def not_found():
    body = """
<section class="block">
  <div class="wrap narrow prose">
    <h1>We couldn't find that page</h1>
    <p class="lede">It may have moved, or the link may be mistyped.</p>
    <p><a href="/">Go to the home page</a></p>
  </div>
</section>"""
    return layout("/404.html", "Page not found", "This page doesn't exist on StateHopper.", body)


def main():
    write("/", home())
    write("/about/", about())
    write("/privacy/", privacy())
    for path, eyebrow, h1, lede in STUBS:
        write(path, stub(path, eyebrow, h1, lede))
    write("/404.html", not_found())
    write("/robots.txt", "User-agent: *\nDisallow: /\n" if PRELAUNCH else f"User-agent: *\nAllow: /\nSitemap: {SITE}/sitemap.xml\n")
    print("built", 4 + len(STUBS), "pages; prelaunch" if PRELAUNCH else "")


if __name__ == "__main__":
    main()
