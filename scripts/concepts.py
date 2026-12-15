#!/usr/bin/env python3
"""Concept pages for comparing three domestic looks (December 15, 2026). Writes /concepts/*.
Not the real site: delete the concepts/ folder, assets/concepts.css and this script once a look is chosen."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build  # noqa: E402

PHOTO = "/" + build.PHOTOS["hero/charleston"]["file"]
INTRO = """<div class="am-intro"><h1>Ready, set, hop.</h1><p>You know what you want. We know where it is.</p></div>"""
STEPS = [("Pick your state", "Taxes, costs, schools and safety for all 50 states and DC, side by side."),
         ("Find your town", "Dreamhop sends back postcards of towns that fit your budget and your must-haves."),
         ("Plan the move", "The Hop Planner lists what to do and when: driver's license, car, voter registration and taxes.")]


def page(slug, cls, name, hero_right, steps_html, note):
    body = f"""
<div class="cx-banner">Concept {name} · for comparing looks only, not the real site · <a href="/concepts/">all three concepts</a></div>
<section class="am-hero" style="--img:url('{PHOTO}')">
  <div class="wrap">{INTRO}{hero_right}</div>
  <span class="am-credit">Charleston, South Carolina</span>
</section>
<section class="block am-band">
  <div class="wrap">
    <div class="am-letter"><h2>Three hops to your new home</h2><p>{note}</p></div>
    {steps_html}
  </div>
</section>"""
    html = build.layout(f"/concepts/{slug}/", f"Concept: {name}", f"StateHopper look concept: {name}", body)
    html = html.replace("<body>", f'<body class="{cls}">', 1)
    html = html.replace("</head>", f'<link rel="stylesheet" href="/assets/concepts.css?v={build.ASSET_V}c">\n</head>', 1)
    build.write(f"/concepts/{slug}/", html)


def main():
    road_right = f"""<div class="rt-card"><span class="rt-sign">Next exit: Dreamhop</span>
<div class="rt-photo" style="background-image:url('{PHOTO}')"><div class="rt-greet"><small>Greetings from</small>Charleston</div></div>
<p class="rt-caption">Tell us what matters. Postcards of towns that fit are on their way.</p></div>"""
    road_steps = '<div class="rt-road" aria-hidden="true"></div><div class="cx-steps rt-steps">' + "".join(
        f'<div><span class="rt-mark">Hop {i}</span><h3>{h}</h3><p>{p}</p></div>' for i, (h, p) in enumerate(STEPS, 1)) + "</div>"
    page("road-trip", "c-road", "1, Road trip", road_right, road_steps,
         "The highway line replaces the airmail stripe. Road signs number the hops, and towns arrive as \"Greetings from\" postcards.")

    move_right = """<div class="mv-box"><span class="mv-up">This side up ↑</span>
<div class="mv-label"><div class="to">Deliver to</div><div class="addr">Your new home town</div>
<p style="margin:0">Tell Dreamhop who's moving, your budget and what matters most. We'll send back postcards of towns that fit.</p></div></div>"""
    move_steps = '<div class="cx-steps mv-steps">' + "".join(
        f'<div><div class="mv-n">Box {i} of 3</div><h3>{h}</h3><p>{p}</p></div>' for i, (h, p) in enumerate(STEPS, 1)) + "</div>"
    page("moving-day", "c-move", "2, Moving day", move_right, move_steps,
         "Packing tape replaces the airmail stripe. The finder is a moving box, and each hop is a box label. Adds one new color: cardboard tan.")

    atlas_right = """<div class="at-page"><div class="eyebrow">Dreamhop</div><h2 style="margin:0">Your route to a new home</h2>
<svg viewBox="0 0 460 150" role="img" aria-label="A dotted route through three map pins">
<path d="M40 110 C 120 20, 190 140, 250 70 S 380 30, 420 60" fill="none" stroke="#2b5daa" stroke-width="3" stroke-dasharray="2 8" stroke-linecap="round"/>
<g fill="#c8323a"><circle cx="40" cy="110" r="9"/><circle cx="250" cy="70" r="9"/><circle cx="420" cy="60" r="9"/></g>
<g font-family="Caveat, cursive" font-size="22" fill="#14273e"><text x="20" y="140">your state</text><text x="215" y="105">your town</text><text x="360" y="95">moving day</text></g>
</svg><p style="margin:0">Tell us what matters, and we'll plot the towns that fit.</p></div>"""
    atlas_steps = '<div class="at-line" aria-hidden="true"></div><div class="cx-steps at-steps">' + "".join(
        f'<div><span class="at-pin"><span>{i}</span></span><h3>{h}</h3><p>{p}</p></div>' for i, (h, p) in enumerate(STEPS, 1)) + "</div>"
    page("road-atlas", "c-atlas", "3, Road atlas", atlas_right, atlas_steps,
         "A plain navy rule replaces the airmail stripe. Pages look like a road atlas, and the hops are pins on a dotted route.")

    links = "".join(f'<li><a href="/concepts/{s}/">{n}</a></li>' for s, n in
                    [("road-trip", "1. Road trip"), ("moving-day", "2. Moving day"), ("road-atlas", "3. Road atlas")])
    idx = f"""<section class="block"><div class="wrap narrow prose"><div class="eyebrow">Concepts</div><h1>Three domestic looks</h1>
<p class="lede">The same home page in three styles, to replace the airmail stripe. Pick one, and we'll propose it to the Hopper design system.</p>
<ul>{links}</ul><p>The current version with the airmail stripe is the <a href="/">home page</a>.</p></div></section>"""
    build.write("/concepts/", build.layout("/concepts/", "Look concepts", "Three domestic look concepts for StateHopper.", idx))
    print("concepts built")


if __name__ == "__main__":
    main()
