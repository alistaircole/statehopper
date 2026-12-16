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
<div class="cx-banner">Concept {name} · for comparing looks only, not the real site · <a href="/concepts/">all concepts</a></div>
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

    plate_right = """<div class="pl-wrap"><div class="pl-plate"><div class="pl-in"><div class="pl-state">Your next state</div>
<div class="pl-num">HOP 2 IT</div><div class="pl-tag">Ready, set, hop.</div></div></div>
<div class="pl-note">Tell Dreamhop who's moving and what matters. We'll send back towns that fit, in states that fit.</div></div>"""
    plate_steps = '<div class="cx-steps pl-steps">' + "".join(
        f'<div><span class="pl-mini">HOP {i}</span><h3>{h}</h3><p>{p}</p></div>' for i, (h, p) in enumerate(STEPS, 1)) + "</div>"
    page("license-plates", "c-plate", "4, License plates", plate_right, plate_steps,
         "Every state has a plate, so plates become the badges: a screw-dot edge replaces the airmail stripe, and each hop is a little plate. Our own plate design, not any real state's.")

    ticket_right = """<div class="tk"><div class="tk-main"><div class="tk-k">One way · Dreamhop line</div>
<div class="tk-big">To: your next hometown</div><p style="margin:0">Tell us who's moving and what matters. We'll find the towns that fit.</p>
<div class="tk-row"><div><span class="tk-k">From</span><b>Where you live now</b></div><div><span class="tk-k">Stops</span><b>3 hops</b></div></div></div>
<div class="tk-stub"><span class="tk-admit">Admit one</span></div></div>"""
    ticket_steps = '<div class="cx-steps tk-steps">' + "".join(
        f'<div><div class="tk-k">Stop {i}</div><h3>{h}</h3><p>{p}</p></div>' for i, (h, p) in enumerate(STEPS, 1)) + "</div>"
    page("train-ticket", "c-ticket", "5, Train ticket", ticket_right, ticket_steps,
         "A ticket perforation replaces the airmail stripe. The finder is a one-way ticket to your next hometown, and each hop is a stop on the line.")

    journal_right = """<div class="jr"><h2>Our big move</h2><ul><li>pick a state</li><li>find our town</li><li>plan the move</li></ul>
<p>Tell Dreamhop what matters. We'll fill in the rest.</p></div>"""
    journal_steps = '<div class="cx-steps jr-steps">' + "".join(
        f'<div><div class="jr-n">step {i}</div><h3>{h}</h3><p>{p}</p></div>' for i, (h, p) in enumerate(STEPS, 1)) + "</div>"
    page("travel-journal", "c-journal", "6, Travel journal", journal_right, journal_steps,
         "Washi tape replaces the airmail stripe. The finder is a page from your moving journal, with a handwritten checklist. Adds one soft blue for the tape.")

    street_right = """<div class="st-post"><div class="st-sign a">Pick Your State <small>AVE</small></div>
<div class="st-sign b">Find Your Town <small>ST</small></div><div class="st-sign c">Moving Day <small>LN</small></div></div>"""
    street_steps = '<div class="cx-steps st-steps">' + "".join(
        f'<div><span class="st-sign">Hop {i}</span><h3>{h}</h3><p>{p}</p></div>' for i, (h, p) in enumerate(STEPS, 1)) + "</div>"
    page("street-signs", "c-street", "7, Street signs", street_right, street_steps,
         "A curb line replaces the airmail stripe. The three hops are street signs on a corner post, in navy and airmail red.")

    # Our own plate design in Hopper colors; only the state's name is real (no real plate art or state slogans).
    PLATES = [("Florida", "DREAMHOP", "find your town", "/find/", "v1"),
              ("Texas", "HOP 2 IT", "ready, set, hop", "/", "v2"),
              ("Colorado", "NEW ZIP", "pick your state", "/states/", "v3"),
              ("North Carolina", "SHORTLST", "save the best ones", "/shortlist/", "v4"),
              ("Arizona", "MOVE DAY", "plan the move", "/hop-planner/", "v1"),
              ("Maine", "GRNDKID", "close to family", "/grandkid-index/", "v5"),
              ("Tennessee", "COST CMP", "what life costs", "/cost-compare/", "v3"),
              ("Oregon", "3 HOPS", "to your new home", "/", "v2"),
              ("Georgia", "HOME SWT", "home sweet home", "/", "v4")]
    wall = '<div class="pw" aria-label="StateHopper tools, as license plates">' + "".join(
        f'<a class="pw-p {v}" href="{u}"><span class="pw-in"><span class="pw-s">{st}</span><span class="pw-n">{n}</span><span class="pw-t">{t}</span></span></a>'
        for st, n, t, u, v in PLATES) + "</div>"
    wall_steps = '<div class="cx-steps pl-steps">' + "".join(
        f'<div><span class="pl-mini">HOP {i}</span><h3>{h}</h3><p>{p}</p></div>' for i, (h, p) in enumerate(STEPS, 1)) + "</div>"
    page("plate-wall", "c-plate", "8, Plate wall", wall, wall_steps,
         "A wall of plates from different states, each carrying a StateHopper tool or idea, and each one a link. Our own plate design in Hopper colors; only the state names are real.")

    # Exact current standard plates (December 15, 2026). Eight are lettering, colors and simple shapes; Florida and Georgia are
    # treated as public domain under their state laws (pending legal check). North Carolina and Wisconsin are left out. Virginia's tourism
    # slogan is left off its plate. Outlines: US Census boundaries via us-atlas (public domain).
    import json as _json
    OUT = _json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data", "state_outlines.json")))
    def shape(code, cls):
        return f'<svg class="{cls}" viewBox="0 0 100 100" aria-hidden="true"><path d="{OUT[code]}"/></svg>'
    XP = [
        ("/find/", "xp-ca", "California", '<div class="xp-top">California</div>', "DREAMHOP", '<div class="xp-bot">dmv.ca.gov</div>'),
        ("/", "xp-fl xp-svgp", "Florida", "SVG:FL", "HOP IT", ""),
        ("/grandkid-index/", "xp-de", "Delaware", '<div class="xp-top">THE FIRST STATE</div>', "GRNDKID", '<div class="xp-bot">DELAWARE</div>'),
        ("/shortlist/", "xp-ma", "Massachusetts", '<div class="xp-top">Massachusetts</div>', "SHORTLST", '<div class="xp-bot">The Spirit of America</div>'),
        ("/states/", "xp-ga xp-svgp", "Georgia", "SVG:GA", "NEW ZIP", ""),
        ("/cost-compare/", "xp-ct", "Connecticut", shape("CT", "xp-shape") + '<div class="xp-top">Connecticut</div>', "COST CMP", '<div class="xp-bot">Constitution State</div>'),
        ("/hop-planner/", "xp-ky", "Kentucky", shape("KY", "xp-shape") + '<div class="xp-top">Kentucky</div>', "HOPPLAN", ""),
        ("/hop-planner/", "xp-nj", "New Jersey", '<div class="xp-top">New Jersey</div>', "MOVE|NJ|DAY", '<div class="xp-bot">Garden State</div>'),
        ("/", "xp-tx", "Texas", '<span class="xp-star" aria-hidden="true">★</span><div class="xp-top">TEXAS</div>', "RDY|TX|SET", '<div class="xp-bot">The Lone Star State</div>'),
        ("/", "xp-va", "Virginia", '<div class="xp-top">VIRGINIA</div>', "HOME SWT", ""),
    ]
    def fl_svg():
        # Florida standard plate: faint state outline, arched MYFLORIDA.COM, oranges with leaves and blossom, SUNSHINE STATE.
        orange = ('<g transform="translate(150 78)">'
                  '<path d="M-6 -22c-8-10-24-10-30-2 9 3 18 5 30 2z" fill="#2f7d32"/><path d="M4 -22c8-12 26-12 32-3-10 4-20 6-32 3z" fill="#3b8f3c"/>'
                  '<circle cx="-14" cy="2" r="17" fill="#f57c00"/><circle cx="-14" cy="2" r="17" fill="url(#flo)"/>'
                  '<circle cx="14" cy="4" r="17" fill="#f57c00"/><circle cx="14" cy="4" r="17" fill="url(#flo)"/>'
                  '<g fill="#fff" stroke="#c9d6b8" stroke-width=".6">' + "".join(
                      f'<ellipse cx="{x}" cy="{y}" rx="3.2" ry="2" transform="rotate({r} {x} {y})"/>'
                      for x, y, r in [(0, 12, 0), (3, 15, 72), (1, 19, 144), (-3, 18, 216), (-4, 14, 288)]) +
                  '</g><circle cx="-0.5" cy="15.5" r="1.4" fill="#e8b93a"/></g>')
        return ('<svg viewBox="0 0 300 150" aria-hidden="true"><defs>'
                '<radialGradient id="flo" cx=".35" cy=".3" r=".75"><stop offset="0" stop-color="#ffb74d" stop-opacity=".9"/><stop offset="1" stop-color="#e65100" stop-opacity="0"/></radialGradient>'
                '<path id="flarc" d="M62 40 Q150 2 238 40"/></defs>'
                f'<g transform="translate(70 4) scale(1.6 1.3)" fill="#d9e6d6"><path d="{OUT["FL"]}"/></g>'
                '<text font-family="Atkinson Hyperlegible, sans-serif" font-weight="700" font-size="21" fill="#17603a" letter-spacing="1"><textPath href="#flarc" startOffset="50%" text-anchor="middle">MYFLORIDA.COM</textPath></text>'
                '<rect x="246" y="12" width="40" height="15" rx="2" fill="none" stroke="#17603a" stroke-width="1.5"/><text x="266" y="23.5" font-family="Atkinson Hyperlegible, sans-serif" font-size="9" font-weight="700" fill="#17603a" text-anchor="middle">DECAL</text>'
                '<g font-family="Atkinson Hyperlegible, sans-serif" font-weight="700" font-size="72" fill="#17603a">'
                '<text x="100" y="110" text-anchor="end" textLength="92" lengthAdjust="spacingAndGlyphs">HOP</text>'
                '<text x="200" y="110" textLength="56" lengthAdjust="spacingAndGlyphs">IT</text></g>' + orange +
                '<text x="150" y="138" font-family="Atkinson Hyperlegible, sans-serif" font-weight="700" font-size="22" fill="#17603a" text-anchor="middle" letter-spacing="1.5">SUNSHINE STATE</text></svg>')
    def ga_svg():
        # Georgia standard plate: GEORGIA at top, peach behind the plate number, county name at the bottom.
        return ('<svg viewBox="0 0 300 150" aria-hidden="true"><defs>'
                '<radialGradient id="gap" cx=".38" cy=".35" r=".7"><stop offset="0" stop-color="#ffd3a8"/><stop offset=".55" stop-color="#f6a06e"/><stop offset="1" stop-color="#e2714a"/></radialGradient></defs>'
                '<text x="150" y="34" font-family="DM Serif Display, Georgia, serif" font-size="30" fill="#111" text-anchor="middle" letter-spacing="3">GEORGIA</text>'
                '<g transform="translate(160 82)"><path d="M-2 -27c10-12 26-10 30-2-11 5-21 6-30 2z" fill="#4a9a3f"/>'
                '<path d="M0 -24c-22 0-30 18-28 32 2 15 14 22 28 22s26-7 28-22c2-14-6-32-28-32z" fill="url(#gap)"/>'
                '<path d="M0 -22c-4 12-4 30 2 50" fill="none" stroke="#d2694a" stroke-width="1.5" opacity=".6"/></g>'
                '<text x="150" y="116" font-family="Atkinson Hyperlegible, sans-serif" font-weight="700" font-size="82" fill="#111" text-anchor="middle" transform="translate(150 0) scale(.74 1) translate(-150 0)" letter-spacing="1">NEW ZIP</text>'
                '<text x="150" y="139" font-family="Atkinson Hyperlegible, sans-serif" font-weight="700" font-size="17" fill="#111" text-anchor="middle" letter-spacing="1">HOPPER COUNTY</text></svg>')

    def xp_plate(u, cls, st, top, num, bot):
        if top.startswith("SVG:"):
            art = fl_svg() if top == "SVG:FL" else ga_svg()
            return f'<a href="{u}" aria-label="{st} plate: {num}"><div class="xp-p {cls}">{art}</div></a>'
        if "|" in num:
            a, code, b = num.split("|")
            num = f'{a}{shape(code, "")}{b}'
        return (f'<a href="{u}" aria-label="{st} plate: {num.split("<")[0]}"><div class="xp-p {cls}">{top}'
                f'<div class="xp-num">{num}</div>{bot}</div></a>')
    spwall = '<div class="xp">' + "".join(xp_plate(*x) for x in XP) + "</div>"
    page("state-plates", "c-plate", "9, State plates", spwall, wall_steps,
         "Ten states' real current standard plates, each with a StateHopper tool name as a vanity plate, linking to the tool. Florida and Georgia are included as public domain under their state laws, pending a legal check. North Carolina and Wisconsin are left out. Virginia's tourism slogan is left off.")

    links = "".join(f'<li><a href="/concepts/{s}/">{n}</a></li>' for s, n in
                    [("road-trip", "1. Road trip"), ("moving-day", "2. Moving day"), ("road-atlas", "3. Road atlas"), ("license-plates", "4. License plates"), ("train-ticket", "5. Train ticket"), ("travel-journal", "6. Travel journal"), ("street-signs", "7. Street signs"), ("plate-wall", "8. Plate wall"), ("state-plates", "9. State plates")])
    idx = f"""<section class="block"><div class="wrap narrow prose"><div class="eyebrow">Concepts</div><h1>Nine domestic looks</h1>
<p class="lede">The same home page in nine styles, to replace the airmail stripe. Pick one, and we'll propose it to the Hopper design system.</p>
<ul>{links}</ul><p>The current version with the airmail stripe is the <a href="/">home page</a>.</p></div></section>"""
    build.write("/concepts/", build.layout("/concepts/", "Look concepts", "Three domestic look concepts for StateHopper.", idx))
    print("concepts built")


if __name__ == "__main__":
    main()
