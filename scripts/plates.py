"""State license plates as SVG, matched to each state's current standard plate (December 15, 2026).

References: the plate images in Wikipedia's "United States license plate designs and serial formats" table, and the
official images on flhsmv.gov (Florida) and dor.georgia.gov (Georgia). State outlines: US Census boundaries via us-atlas
(public domain). Fonts are close matches, not the states' own plate dies.

Not included: Kentucky (no clear image of its current standard plate yet), North Carolina and Wisconsin (state artwork).
Florida and Georgia: treated as public domain under their state laws, pending a legal check before launch.
Virginia: its "Virginia is for Lovers" tourism slogan and Virginia.org line are left off.
"""
import json
import os

OUT = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data", "state_outlines.json")))

SERIF = "Tinos, 'Times New Roman', serif"
SANS = "Barlow, Arial, sans-serif"
DIE = "'Barlow Condensed', 'Arial Narrow', sans-serif"
SCRIPT = "Damion, cursive"


def holes(fill="#d6d9dd", ring="#8b9096", ys=(15, 135), xs=(62, 238)):
    return "".join(f'<circle cx="{x}" cy="{y}" r="3.6" fill="{fill}" stroke="{ring}" stroke-width="1"/>' for x in xs for y in ys)


def shape(code, x, y, h, fill):
    # outline paths are fitted to a 100 x 100 box; place one at (x, y) with height h
    s = h / 100
    return f'<g transform="translate({x} {y}) scale({s})" fill="{fill}"><path d="{OUT[code]}"/></g>'


def serial(text, color, y=118, size=88, width=244, weight=600, font=DIE):
    return (f'<text x="150" y="{y}" font-family="{font}" font-weight="{weight}" font-size="{size}" fill="{color}" '
            f'text-anchor="middle" textLength="{width}" lengthAdjust="spacingAndGlyphs">{text}</text>')


def split_serial(left, right, code, color, y=118, size=88, half=104, sh=34, sy=86):
    return (f'<text x="136" y="{y}" font-family="{DIE}" font-weight="600" font-size="{size}" fill="{color}" text-anchor="end" '
            f'textLength="{half}" lengthAdjust="spacingAndGlyphs">{left}</text>'
            + shape(code, 150 - sh / 2, sy, sh, color) +
            f'<text x="164" y="{y}" font-family="{DIE}" font-weight="600" font-size="{size}" fill="{color}" '
            f'textLength="{half}" lengthAdjust="spacingAndGlyphs">{right}</text>')


def svg(body, defs=""):
    return f'<svg viewBox="0 0 300 150" aria-hidden="true"><defs>{defs}</defs>{body}</svg>'


def california():
    return svg(
        '<rect width="300" height="150" fill="#f3f3f2"/>' + holes(ys=(16, 134), xs=(68, 232)) +
        '<rect x="12" y="9" width="34" height="20" rx="2" fill="#fff" stroke="#c9ccd2"/><text x="29" y="24" font-family="Barlow, sans-serif" font-weight="800" font-size="13" fill="#23307a" text-anchor="middle">JAN</text>'
        '<rect x="252" y="9" width="36" height="20" rx="2" fill="#41b86a"/><text x="270" y="24" font-family="Barlow, sans-serif" font-weight="800" font-size="13" fill="#0d3b1f" text-anchor="middle">2027</text>'
        f'<text x="152" y="47" font-family="{SCRIPT}" font-size="44" fill="#c8102e" text-anchor="middle">California</text>'
        '<path d="M206 50 q40 2 74 -6" fill="none" stroke="#c8102e" stroke-width="2.4" stroke-linecap="round"/>'
        + serial("DREAMHOP", "#202572", y=121, size=86, width=252) +
        f'<text x="150" y="144" font-family="{SANS}" font-weight="700" font-size="15" fill="#c8102e" text-anchor="middle" letter-spacing="3">dmv.ca.gov</text>')


def connecticut():
    defs = ('<linearGradient id="ctg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#2c6dbd"/>'
            '<stop offset=".35" stop-color="#7fb0e2"/><stop offset=".7" stop-color="#e3edf7"/><stop offset="1" stop-color="#fff"/></linearGradient>')
    return svg(
        '<rect width="300" height="150" fill="url(#ctg)"/><rect x="4" y="4" width="292" height="142" rx="6" fill="none" stroke="#14295e" stroke-width="2.5"/>'
        + holes(fill="#0e1a33", ring="#0e1a33", ys=(15, 135), xs=(72, 228)) + shape("CT", 16, 8, 26, "#14295e") +
        f'<text x="160" y="37" font-family="{SERIF}" font-size="27" fill="#14295e" text-anchor="middle">Connecticut</text>'
        + serial("4 SEASONS", "#14295e", y=118, size=86, width=246) +
        f'<text x="150" y="140" font-family="{SERIF}" font-size="18" fill="#14295e" text-anchor="middle">Constitution State</text>', defs)


def delaware():
    return svg(
        '<rect width="300" height="150" fill="#0f2350"/><rect x="2" y="2" width="296" height="146" rx="7" fill="none" stroke="#c9a14a" stroke-width="3"/>'
        + holes(fill="#fff", ring="#fff", ys=(16, 134), xs=(72, 228)) +
        f'<text x="150" y="31" font-family="{SANS}" font-weight="700" font-size="17" fill="#d9ad4f" text-anchor="middle" letter-spacing="2">THE FIRST STATE</text>'
        + serial("1ST HOP", "#d9ad4f", y=117, size=92, width=236, weight=700) +
        f'<text x="150" y="142" font-family="{SANS}" font-weight="800" font-size="22" fill="#d9ad4f" text-anchor="middle" letter-spacing="2">DELAWARE</text>'
        '<rect x="262" y="120" width="30" height="24" rx="2" fill="#e0302c"/><text x="277" y="138" font-family="Barlow, sans-serif" font-weight="800" font-size="14" fill="#fff" text-anchor="middle">27</text>')


def massachusetts():
    return svg(
        '<rect width="300" height="150" fill="#f1f1f0"/>' + holes(fill="#c7cacd", ring="#6f7377", ys=(17, 133), xs=(66, 234)) +
        '<text x="14" y="28" font-family="Barlow, sans-serif" font-weight="700" font-size="17" fill="#d0323a">JAN</text>'
        '<rect x="256" y="10" width="32" height="22" rx="2" fill="#16a085"/><text x="272" y="27" font-family="Barlow, sans-serif" font-weight="800" font-size="15" fill="#08372d" text-anchor="middle">27</text>'
        f'<text x="158" y="37" font-family="{SERIF}" font-style="italic" font-weight="700" font-size="30" fill="#2a63b8" text-anchor="middle">Massachusetts</text>'
        + serial("SHORTLST", "#c8102e", y=117, size=88, width=240) +
        f'<text x="150" y="141" font-family="{SERIF}" font-style="italic" font-weight="700" font-size="19" fill="#2a63b8" text-anchor="middle">The Spirit of America</text>')


def new_jersey():
    defs = ('<linearGradient id="njg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#e9d046"/>'
            '<stop offset=".5" stop-color="#efe39a"/><stop offset="1" stop-color="#f6f1d6"/></linearGradient>')
    return svg(
        '<rect width="300" height="150" fill="url(#njg)"/>' + holes(fill="#7d7a62", ring="#4e4c3c", ys=(16, 134), xs=(70, 230)) +
        f'<text x="150" y="36" font-family="{SERIF}" font-weight="700" font-size="31" fill="#111" text-anchor="middle">New Jersey</text>'
        + split_serial("MOVE", "DAY", "NJ", "#111", y=117, size=88, half=104, sh=40, sy=78) +
        f'<text x="150" y="142" font-family="{SERIF}" font-weight="700" font-size="25" fill="#111" text-anchor="middle">Garden State</text>', defs)


def texas():
    star = ('<g transform="translate(36 30)"><polygon points="0,-15 4.4,-4.6 15,-4.6 6.5,2.4 9.6,13 0,6.8 -9.6,13 -6.5,2.4 -15,-4.6 -4.4,-4.6" fill="#111"/>'
            '<polygon points="0,-8 2.3,-2.4 8,-2.4 3.4,1.3 5.1,7 0,3.6 -5.1,7 -3.4,1.3 -8,-2.4 -2.3,-2.4" fill="#f6f6f6"/></g>')
    return svg(
        '<rect width="300" height="150" fill="#f6f6f6"/>' + holes(fill="#c4c6c8", ring="#6d7175", ys=(15, 135), xs=(82, 218)) + star +
        f'<text x="160" y="38" font-family="{SANS}" font-weight="800" font-size="31" fill="#111" text-anchor="middle" letter-spacing="2">TEXAS</text>'
        + split_serial("RDY", "SET", "TX", "#111", y=119, size=88, half=100, sh=24, sy=86) +
        f'<text x="150" y="142" font-family="{SANS}" font-weight="700" font-size="12.5" fill="#111" text-anchor="middle">The Lone Star State</text>')


def virginia():
    return svg(
        '<rect width="300" height="150" fill="#f7f8fa"/>' + holes(fill="#dfe3e8", ring="#9aa1a8", ys=(16, 134), xs=(64, 236)) +
        '<rect x="12" y="9" width="34" height="24" rx="2" fill="#f39c12"/><text x="29" y="27" font-family="Barlow, sans-serif" font-weight="800" font-size="13" fill="#7a2e00" text-anchor="middle">JAN</text>'
        '<rect x="254" y="9" width="34" height="24" rx="2" fill="#1e88e5"/><text x="271" y="27" font-family="Barlow, sans-serif" font-weight="800" font-size="14" fill="#fff" text-anchor="middle">27</text>'
        f'<text x="152" y="36" font-family="{SERIF}" font-weight="700" font-size="29" fill="#1f4f9e" text-anchor="middle" letter-spacing="1">VIRGINIA</text>'
        f'<text x="150" y="116" font-family="{SERIF}" font-weight="700" font-size="84" fill="#1f4f9e" text-anchor="middle" textLength="248" lengthAdjust="spacingAndGlyphs">NEW STRT</text>')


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



PLATES = {"CA": california, "CT": connecticut, "DE": delaware, "MA": massachusetts, "NJ": new_jersey, "TX": texas, "VA": virginia, "FL": fl_svg, "GA": ga_svg}


# The home-page wall (agreed with Alistair, December 15, 2026, 7:23 pm): state, plate wording, link.
WALL = [("CA", "California", "DREAMHOP", "/find/"), ("FL", "Florida", "HOP IT", "/"), ("DE", "Delaware", "1ST HOP", "/"),
        ("MA", "Massachusetts", "SHORTLST", "/shortlist/"), ("GA", "Georgia", "NEW ZIP", "/states/"),
        ("CT", "Connecticut", "4 SEASONS", "/states/"), ("NJ", "New Jersey", "MOVE DAY", "/hop-planner/"),
        ("TX", "Texas", "RDY SET", "/"), ("VA", "Virginia", "NEW STRT", "/")]


def wall():
    return ('<div class="xp" role="list" aria-label="StateHopper tools, as state license plates">' + "".join(
        f'<a role="listitem" href="{u}" aria-label="{st} license plate reading {n}"><div class="xp-p xp-svgp">{PLATES[c]()}</div></a>'
        for c, st, n, u in WALL) + "</div>")


def hop_plate(i):
    return f'<span class="pl-mini">HOP {i}</span>'
