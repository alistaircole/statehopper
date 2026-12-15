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

    # Alistair's 12 states (December 15, 2026). Colors and layout only: no slogans, scenes or plate artwork.
    ORANGE, PEACH, STAR = '<span class="sp-ic sp-orange" aria-hidden="true"></span>', '<span class="sp-ic sp-peach" aria-hidden="true"></span>', '<span class="sp-ic sp-star" aria-hidden="true">★</span>'
    SP = [  # state, header class, vanity, link, css vars, icon, bar
        ("California", "script", "DREAMHOP", "/find/", "--bg:#fff;--hd:#c8102e;--fg:#1c2f7a", "", ""),
        ("Florida", "", "HOP {i} IT", "/", "--bg:#fff;--hd:#0b6b3a;--fg:#0b6b3a", ORANGE, ""),
        ("Georgia", "", "NEW ZIP", "/states/", "--bg:#fff;--hd:#1d2733;--fg:#1d2733", PEACH, ""),
        ("Massachusetts", "serif", "SHORTLST", "/shortlist/", "--bg:#fff;--hd:#1f3f8f;--fg:#c8102e", "", ""),
        ("Connecticut", "", "COST CMP", "/cost-compare/", "--bg:linear-gradient(#bcd3ee,#fff 70%);--hd:#14306b;--fg:#14306b", "", ""),
        ("Delaware", "", "GRNDKID", "/grandkid-index/", "--bg:#122a57;--hd:#e3b23c;--fg:#e3b23c;--edge:#e3b23c", "", ""),
        ("Kentucky", "", "HOP PLAN", "/hop-planner/", "--bg:linear-gradient(#fff 40%,#c9daf0);--hd:#13306a;--fg:#13306a", "", ""),
        ("New Jersey", "", "MOVE DAY", "/hop-planner/", "--bg:linear-gradient(#f7e9a6,#fffbe6);--hd:#111;--fg:#111", "", ""),
        ("North Carolina", "", "3 HOPS", "/", "--bg:#fff;--hd:#c8102e;--fg:#1f3f8f", "", ""),
        ("Texas", "", "RDY SET", "/", "--bg:#fff;--hd:#111;--fg:#111", STAR, ""),
        ("Virginia", "serif", "HOME SWT", "/", "--bg:#fff;--hd:#1f3f8f;--fg:#1f3f8f", "", ""),
        ("Wisconsin", "", "ALL 50", "/states/", "--bg:#fff;--hd:#c8102e;--fg:#111;--bar:#c8102e", "", "1"),
    ]
    def sp_plate(st, hc, n, u, css, ic, bar):
        if "{i}" in n:
            n = n.replace(" {i} ", f" {ic} ") ; ic = ""
        num = (ic + n) if ic else n
        return (f'<a class="sp-p" href="{u}" style="{css}"><span class="sp-in"><span class="sp-h {hc}">{st}</span>'
                f'<span class="sp-n">{num}</span>' + ('<span class="sp-bar"></span>' if bar else '') + '</span></a>')
    spwall = '<div class="sp" aria-label="StateHopper tools, as state license plates">' + "".join(sp_plate(*x) for x in SP) + "</div>"
    page("state-plates", "c-plate", "9, State plate wall", spwall, wall_steps,
         "Twelve states' plates, recognizable by their colors and layout, each carrying a StateHopper tool name and linking to it. No state slogans or plate artwork: the orange, peach and star are our own simple icons.")

    links = "".join(f'<li><a href="/concepts/{s}/">{n}</a></li>' for s, n in
                    [("road-trip", "1. Road trip"), ("moving-day", "2. Moving day"), ("road-atlas", "3. Road atlas"), ("license-plates", "4. License plates"), ("train-ticket", "5. Train ticket"), ("travel-journal", "6. Travel journal"), ("street-signs", "7. Street signs"), ("plate-wall", "8. Plate wall"), ("state-plates", "9. State plate wall")])
    idx = f"""<section class="block"><div class="wrap narrow prose"><div class="eyebrow">Concepts</div><h1>Nine domestic looks</h1>
<p class="lede">The same home page in nine styles, to replace the airmail stripe. Pick one, and we'll propose it to the Hopper design system.</p>
<ul>{links}</ul><p>The current version with the airmail stripe is the <a href="/">home page</a>.</p></div></section>"""
    build.write("/concepts/", build.layout("/concepts/", "Look concepts", "Three domestic look concepts for StateHopper.", idx))
    print("concepts built")


if __name__ == "__main__":
    main()
