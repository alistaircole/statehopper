"""State pages: /states/ and /states/<slug>/.

Data: data/states.json (research step 2), data/us.json (US reference figures),
data/towns_lite.json (towns on our list). Every figure names its source and the
date we checked it (SOURCES below). Uses only existing design-system components
(scorecard tiles, c-card, meters, table.data); no new styles.
"""
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
S = json.load(open(os.path.join(ROOT, "data", "states.json")))
US = json.load(open(os.path.join(ROOT, "data", "us.json")))
TOWNS = json.load(open(os.path.join(ROOT, "data", "towns_lite.json")))
STATES = sorted(S.values(), key=lambda s: s["name"])
N = len(STATES)  # 50 states and DC

# Template pages first (Alistair, December 16, 2026: "yes" to a template for MA, TX and WV).
BUILT = {x["abbr"] for x in S.values()}  # all 51 since December 16, 12:38 pm ("looks good")

CHECKED = "December 15, 2026"
SOURCES = {
    "pop": ("US Census Bureau, Vintage 2024 population estimates", "https://www.census.gov/programs-surveys/popest.html"),
    "acs": ("US Census Bureau, American Community Survey 2024 (1-year)", "https://data.census.gov"),
    "bea": ("US Bureau of Economic Analysis, Regional Price Parities, 2025", "https://www.bea.gov/data/prices-inflation/regional-price-parities-state-and-metro-area"),
    "bls": ("US Bureau of Labor Statistics, October 2026, seasonally adjusted", "https://www.bls.gov/lau/"),
    "cms": ("Medicare (CMS) hospital star ratings, October 2026", "https://data.cms.gov/provider-data/dataset/xubh-q36u"),
    "ipeds": ("Department of Education, IPEDS 2024", "https://nces.ed.gov/ipeds/"),
    "fbi": ("FBI Crime Data Explorer, offenses reported in 2025", "https://cde.ucr.cjis.gov"),
    "mit": ("MIT Election Data and Science Lab, 2024 presidential results", "https://doi.org/10.7910/DVN/42MVDX"),
    "naep": ("The Nation's Report Card (NAEP), 2024", "https://www.nationsreportcard.gov"),
    "hrc": ("Human Rights Campaign Foundation, 2024 State Equality Index", "https://reports.hrc.org/2024-state-equality-index"),
    "tf_inc": ("Tax Foundation, 2026 state income tax rates", "https://taxfoundation.org/data/all/state/state-income-tax-rates-2026/"),
    "tf_sales": ("Tax Foundation, 2026 sales tax rates (July 1, 2026)", "https://taxfoundation.org/data/all/state/2026-sales-tax-rates-midyear/"),
    "aarp": ("AARP, states that tax Social Security in 2026", "https://www.aarp.org/retirement/social-security/questions-answers/which-states-do-not-tax-social-security-benefits.html"),
}

REGION = {}
for _r, _ab in [("Northeast", "CT ME MA NH RI VT NJ NY PA"),
                ("Midwest", "IL IN MI OH WI IA KS MN MO NE ND SD"),
                ("South", "DE DC FL GA MD NC SC VA WV AL KY MS TN AR LA OK TX"),
                ("West", "AZ CO ID MT NV NM UT WY AK CA HI OR WA")]:
    for _a in _ab.split():
        REGION[_a] = _r


def nm(s):
    """Name used in sentences and titles: 'Washington, DC' rather than 'District of Columbia'."""
    return "Washington, DC" if s["abbr"] == "DC" else s["name"]


def slug(s):
    return "washington-dc" if s["abbr"] == "DC" else s["name"].lower().replace(" ", "-")


def money(n):
    return f"${n:,.0f}"


def src(*keys):
    links = "; ".join(f'<a href="{SOURCES[k][1]}" rel="noopener">{SOURCES[k][0]}</a>' for k in keys)
    return f'<p class="source">Source: {links}. Checked {CHECKED}.</p>'


def rank(s, field, low_first=True):
    """Position among the 50 states and DC: 1 = lowest when low_first."""
    vals = sorted(x[field] for x in STATES if x.get(field) is not None)
    if not low_first:
        vals = vals[::-1]
    return vals.index(s[field]) + 1


def ordinal(n):
    return f"{n}{'th' if 10 <= n % 100 <= 20 else {1: 'st', 2: 'nd', 3: 'rd'}.get(n % 10, 'th')}"


def place(s, field, low_word, high_word, low_first=True):
    """'12th lowest of 51', or '3rd highest of 51' when it sits in the top half the other way."""
    r = rank(s, field, low_first)
    if r <= (N + 1) // 2:
        return f"{ordinal(r)} {low_word} of {N}"
    return f"{ordinal(N + 1 - r)} {high_word} of {N}"


def bar(label, value_text, frac, tone="", marker=None):
    frac = max(0.02, min(1, frac))
    mk = f'<span class="mk" style="left:{marker * 100:.0f}%"></span>' if marker is not None else ""
    return (f'<div class="meter"><div class="m-top"><span>{label}</span><b>{value_text}</b></div>'
            f'<div class="m-track"><span class="m-fill {tone}" style="width:{frac * 100:.0f}%"></span>{mk}</div></div>')


def vs_us(v):
    p = round(v - 100)
    return "the same as the US average" if p == 0 else (f"{p}% above the US average" if p > 0 else f"{-p}% below the US average")


def income_tax_text(s):
    t = s["income_tax_type_2026"]
    if t == "none":
        return "No state income tax"
    if t.startswith("none on wages"):
        return "No tax on wages (a tax on some capital gains only)"
    if t == "flat":
        return f"A flat {s['income_tax_top_rate_2026']:g}% on income"
    return f"Graduated, with a top rate of {s['income_tax_top_rate_2026']:g}%"


def tax_rate(x):
    return 0 if x["income_tax_type_2026"].startswith("none") else x["income_tax_top_rate_2026"]


# Section ranks among the 50 states and DC; 1st = best (Alistair, December 16, 2026, 12:07 pm).
RANKS = {
    "costs": (lambda x: x["price_level_2025_us100"], True, "lowest everyday prices (BEA)"),
    "taxes": (tax_rate, True, "lowest top income tax rate"),
    "schools": (lambda x: x["naep2024_vs_us_avg_points"], False, "highest school test scores (NAEP)"),
    "safety": (lambda x: x["violent_crime_rate_2025"], True, "lowest violent crime rate"),
    "health": (lambda x: x["hospital_avg_stars"], False, "highest average hospital rating"),
    "jobs": (lambda x: x["unemployment_rate"], True, "lowest unemployment"),
    "people": (lambda x: x["net_domestic_migration_2021_24"], False, "most people moving in from other states"),
}


def nat_rank(s, key):
    """Competition ranking: ties share a place (1, 1, 1, 4)."""
    f, low_best, _ = RANKS[key]
    v = f(s)
    better = sum(1 for x in STATES if (f(x) < v if low_best else f(x) > v))
    tied = sum(1 for x in STATES if f(x) == v) > 1
    return better + 1, tied


def rank_style(r):
    """Solid rank pill: green for the top third, airmail blue for the middle, stamp yellow for the bottom
    (design-system tokens only; to propose as a .pill variant before launch)."""
    if r <= 17:
        return "background:var(--ok);color:#fff"
    if r <= 34:
        return "background:var(--teal);color:#fff"
    return "background:var(--sun);color:var(--ink)"


def rank_badge(s, key):
    if key is None:
        return ('<span class="pill gray" style="margin-left:auto">Not ranked</span>',
                '<p class="small" style="margin:-6px 0 12px">Not ranked: there\'s no better or worse here.</p>')
    r, tied = nat_rank(s, key)
    label = f"{'Tied ' if tied else ''}{ordinal(r)} of {N}"
    return (f'<span class="pill" style="margin-left:auto;white-space:nowrap;{rank_style(r)}" title="1st has the {RANKS[key][2]}">{label}</span>',
            f'<p class="small" style="margin:-6px 0 12px">Rank among the 50 states and DC: 1st has the {RANKS[key][2]}.</p>')


# ---------- page pieces ----------

def scorecard(s):
    """Six tiles; each shows the state's national rank, and its color follows the rank
    (top third green, middle blue, bottom third yellow), as on the section badges."""
    pl, hp = s["price_level_2025_us100"], s["housing_price_level_2025_us100"]
    sign = lambda v: ("+" if v >= 0 else "−") + f"{abs(round(v)):g}"
    tiles = [
        ("costs", "💵", "Prices", f"{sign(pl - 100)}% vs US", f"Housing {sign(hp - 100)}%"),
        ("taxes", "🧾", "Income tax", "None" if s["income_tax_type_2026"].startswith("none") else f"{s['income_tax_top_rate_2026']:g}% top rate",
         "Taxes some Social Security" if s["taxes_social_security_2026"] else "No tax on Social Security"),
        ("schools", "🏫", "School test scores", f"{'+' if s['naep2024_vs_us_avg_points'] >= 0 else '−'}{abs(s['naep2024_vs_us_avg_points']):.1f} points", "vs US average (NAEP)"),
        ("safety", "🛡️", "Violent crime", f"{s['violent_crime_rate_2025']:,.0f}", "per 100,000 people"),
        ("health", "🏥", "Hospitals", f"{s['hospital_avg_stars']:.1f} stars", f"Average; {s['hospitals_4_5_star_pct']:.0f}% rated 4-5"),
        ("jobs", "💼", "Unemployment", f"{s['unemployment_rate']:.1f}%", f"US {US['unemployment_rate']:.1f}% (Oct 2026)"),
    ]
    cells = ""
    for key, i, k, v, sub in tiles:
        r, tied = nat_rank(s, key)
        tone = "ok" if r <= 17 else ("muted" if r <= 34 else "warn")
        badge = (f'<span class="pill" style="white-space:nowrap;{rank_style(r)}" '
                 f'title="Rank among the 50 states and DC: 1st has the {RANKS[key][2]}">{"Tied " if tied else ""}{ordinal(r)} of {N}</span>')
        cells += (f'<div class="tile {tone}"><div class="t-k"><span aria-hidden="true">{i}</span> {k}</div>'
                  f'<div class="t-v">{v}</div><div class="t-s">{sub}</div><div style="margin-top:8px">{badge}</div></div>')
    return f'<div class="scorecard">{cells}</div>'


def card(id_, icon, title, verdict, inner, badge=("", "")):
    v = f'<p class="verdict">{verdict}</p>' if verdict else ""
    return f"""
    <section class="c-card" id="{id_}">
      <div class="c-head"><span class="ic" aria-hidden="true">{icon}</span><h2>{title}</h2>{badge[0]}</div>
      {badge[1]}
      {v}
      {inner}
    </section>"""


def costs_card(s):
    pl, hp = s["price_level_2025_us100"], s["housing_price_level_2025_us100"]
    top = max(pl, hp, 100) * 1.1
    meters = ('<div class="meters">'
              + bar("Everyday prices", f"{pl:.0f}", pl / top, "ok" if pl < 100 else "warn", 100 / top)
              + bar("Housing costs", f"{hp:.0f}", hp / top, "ok" if hp < 100 else "warn", 100 / top)
              + '<p class="m-note">The line marks the US average (100).</p></div>')
    rows = "".join(f"<tr><td>{k}</td><td>{v}</td><td>{u}</td></tr>" for k, v, u in [
        ("Median rent, a month", money(s["median_rent"]), money(US["median_rent"])),
        ("Median home value", money(s["median_home_value"]), money(US["median_home_value"])),
        ("Median household income", money(s["median_household_income"]), money(US["median_household_income"])),
    ])
    inner = f"""{meters}
      <div class="table-scroll"><table class="data"><thead><tr><th scope="col"></th><th scope="col">{nm(s)}</th><th scope="col">US</th></tr></thead><tbody>{rows}</tbody></table></div>
      <p>Costs vary a lot within a state: a city is usually dearer than the countryside. Each town on our list shows its own rent and home values.</p>
      {src('bea', 'acs')}"""
    return card("costs", "💵", "What things cost", f"Everyday prices are {vs_us(pl)}, and housing is {vs_us(hp)}.", inner, rank_badge(s, "costs"))


def taxes_card(s):
    ss = ("taxes some residents' Social Security benefits" if s["taxes_social_security_2026"]
          else "doesn't tax Social Security benefits")
    rows = "".join(f"<tr><td>{k}</td><td>{v}</td></tr>" for k, v in [
        ("Income tax", income_tax_text(s)),
        ("Social Security", "Taxed for some residents" if s["taxes_social_security_2026"] else "Not taxed"),
        ("Sales tax", f"{s['sales_tax_state_2026']:g}% state" + (f"; {s['sales_tax_combined_avg_2026']:g}% on average with local taxes" if s["sales_tax_combined_avg_2026"] != s["sales_tax_state_2026"] else "; no local sales taxes")),
        ("Property tax", f"Median {money(s['median_property_tax_paid'])} a year, about {s['property_tax_pct_of_home_value']:g}% of a median home's value"),
    ])
    inner = f"""<div class="table-scroll"><table class="data"><tbody>{rows}</tbody></table></div>
      <p>How much you'd pay depends on your income, where you buy and what you spend. Pensions and retirement-account withdrawals have their own rules in each state.</p>
      {src('tf_inc', 'tf_sales', 'aarp', 'acs')}
      <div class="alert warn">We explain; we don't advise. Talk to a tax adviser about your own situation before you move.</div>"""
    t = s["income_tax_type_2026"]
    first = ("There's no state income tax" if t == "none" else ("There's no tax on wages" if t.startswith("none") else
             (f"Income tax is a flat {s['income_tax_top_rate_2026']:g}%" if t == "flat" else f"Income tax rises with income, up to {s['income_tax_top_rate_2026']:g}%")))
    verdict = f"{first}, and {nm(s)} {ss}."
    return card("taxes", "🧾", "Taxes", verdict, inner, rank_badge(s, "taxes"))


def schools_card(s):
    p = s["naep2024_vs_us_avg_points"]
    word = "above" if p > 0 else "below"
    n = s["naep2024"]
    rows = "".join(f"<tr><td>{k}</td><td>{n[c]:.0f}</td></tr>" for k, c in [("Grade 4 math", "m4"), ("Grade 8 math", "m8"), ("Grade 4 reading", "r4"), ("Grade 8 reading", "r8")])
    inner = f"""<p>The Nation's Report Card (NAEP) gives the same tests in every state, so it's the fairest way to compare states. Public-school students in {nm(s)} averaged {abs(p):.1f} points {word} the US across grade 4 and 8 math and reading, {place(s, 'naep2024_vs_us_avg_points', 'highest', 'lowest', low_first=False)}.</p>
      <div class="table-scroll"><table class="data"><thead><tr><th scope="col">2024 test</th><th scope="col">Average score</th></tr></thead><tbody>{rows}</tbody></table></div>
      <p>Schools differ far more between districts than between states. Each town on our list has a <b>SchoolHop score</b> from 1 to 10 for its school district, in the state and nationally (see the towns below).</p>
      {src('naep')}"""
    verdict = f"Students score {abs(p):.1f} points {word} the US average." if abs(p) >= 0.5 else "Students score about the same as the US average."
    return card("schools", "🏫", "Schools", verdict, inner, rank_badge(s, "schools"))


def safety_card(s):
    vmax = max(x["violent_crime_rate_2025"] for x in STATES)
    pmax = max(x["property_crime_rate_2025"] for x in STATES)
    meters = ('<div class="meters">'
              + bar("Violent crime per 100,000 people", f"{s['violent_crime_rate_2025']:,.0f}", s["violent_crime_rate_2025"] / vmax, "teal")
              + bar("Property crime per 100,000 people", f"{s['property_crime_rate_2025']:,.0f}", s["property_crime_rate_2025"] / pmax, "teal")
              + '<p class="m-note">A full bar is the highest rate among the 50 states and DC.</p></div>')
    inner = f"""{meters}
      <p>Violent crime: {place(s, 'violent_crime_rate_2025', 'lowest', 'highest')}. Property crime: {place(s, 'property_crime_rate_2025', 'lowest', 'highest')}. Rates count the crimes police reported to the FBI, so they depend on how fully local agencies report. Crime is usually concentrated in a few neighborhoods, so look up the town and street too.</p>
      {src('fbi')}"""
    return card("safety", "🛡️", "Safety", None, inner, rank_badge(s, "safety"))


def health_card(s):
    inner = f"""<p>{s['hospitals_rated']} hospitals in {nm(s)} have a Medicare star rating, averaging <b>{s['hospital_avg_stars']:.1f} stars</b> out of 5. {s['hospitals_4_5_star_pct']:.0f}% are rated 4 or 5 stars. Each town on our list shows its nearest hospital and nearest 4-5 star hospital.</p>
      <p>{s['uninsured_rate']:g}% of people have no health insurance (US {US['uninsured_rate']:g}%).</p>
      {src('cms', 'acs')}"""
    return card("health", "🏥", "Health care", None, inner, rank_badge(s, "health"))


def jobs_card(s):
    rows = "".join(f"<tr><td>{k}</td><td>{v}</td><td>{u}</td></tr>" for k, v, u in [
        ("Unemployment (October 2026)", f"{s['unemployment_rate']:.1f}%", f"{US['unemployment_rate']:.1f}%"),
        ("Median household income", money(s["median_household_income"]), money(US["median_household_income"])),
        ("Below the poverty line", f"{s['poverty_rate']:g}%", f"{US['poverty_rate']:g}%"),
        ("Adults 25+ with a bachelor's degree or higher", f"{s['bachelors_or_higher_25plus']:g}%", f"{US['bachelors_or_higher_25plus']:g}%"),
        ("Four-year colleges", f"{s['four_year_colleges']}", ""),
    ])
    inner = f"""<div class="table-scroll"><table class="data"><thead><tr><th scope="col"></th><th scope="col">{nm(s)}</th><th scope="col">US</th></tr></thead><tbody>{rows}</tbody></table></div>
      {src('bls', 'acs', 'ipeds')}"""
    return card("jobs", "💼", "Jobs, income and colleges", None, inner, rank_badge(s, "jobs"))


def people_card(s):
    ch = s["population_change_2020_24_pct"]
    mig = s["net_domestic_migration_2021_24"]
    mig_txt = (f"About {mig:,} more people moved in from other states than moved out, from 2021 to 2024." if mig > 0
               else f"About {-mig:,} more people moved out to other states than moved in, from 2021 to 2024.")
    inner = f"""<p>{s['population_2024']:,} people live in {nm(s)} (2024), {'up' if ch >= 0 else 'down'} {abs(ch):g}% since 2020 (US: up {US['population_change_2020_24_pct']:g}%). {mig_txt} The median age is {s['median_age']:g} (US {US['median_age']:g}).</p>
      {src('pop', 'acs')}"""
    if mig > 0:
        verdict = f"More people moved in from other states than moved out: the {ordinal(rank(s, 'net_domestic_migration_2021_24', low_first=False))} biggest gain of {N}."
    else:
        verdict = f"More people moved out to other states than moved in: the {ordinal(rank(s, 'net_domestic_migration_2021_24'))} biggest loss of {N}."
    return card("people", "👥", "Who lives here", verdict, inner, rank_badge(s, "people"))


def votes_card(s):
    d, r = s["pres2024_dem_pct"], s["pres2024_rep_pct"]
    meters = ('<div class="meters">'
              + bar("Democrat", f"{d:.1f}%", d / 100, "muted")
              + bar("Republican", f"{r:.1f}%", r / 100, "muted")
              + '</div>')
    groups = {1: "the highest of its four groups", 2: "the second of its four groups", 3: "the third of its four groups", 4: "the lowest of its four groups"}
    inner = f"""<h3>2024 presidential election</h3>
      {meters}
      <p>Other candidates got {100 - d - r:.1f}%. Counties often vote very differently from the state as a whole: each town on our list shows how its county voted.</p>
      {src('mit')}
      <h3>LGBTQ+ laws</h3>
      <p>The Human Rights Campaign, an LGBTQ+ advocacy group, rates state laws each year. In its 2024 State Equality Index it placed {nm(s)} in “{s['hrc_sei_2024_category']}”, {groups[s['hrc_sei_2024_rank_group']]}. This is HRC's own rating.</p>
      {src('hrc')}
      <p class="small">We show these because some people want to know them, and we don't take sides. In Dreamhop they only count if you say they matter to you.</p>"""
    return card("politics", "🗳️", "Politics and LGBTQ+ laws", None, inner, rank_badge(s, None))


def towns_card(s):
    ts = sorted((t for t in TOWNS if t["state"] == s["name"]), key=lambda t: -t["pop2024"])
    if not ts:
        return ""
    rows = "".join(
        f"<tr><td data-v=\"{t['town']}\">{t['town']}</td><td data-v=\"{t['pop2024']}\">{t['pop2024']:,}</td>"
        f"<td data-v=\"{t['rent'] or 0}\">{money(t['rent']) if t['rent'] else '–'}</td>"
        f"<td data-v=\"{t['school_in_state'] or 0}\">{t['school_in_state']}/10 <span class=\"small\">{t['school_label']}</span></td>"
        f"<td data-v=\"{t['school_nat'] or 0}\">{t['school_nat']}/10 <span class=\"small\">{t['school_nat_label']}</span></td></tr>"
        for t in ts)
    inner = f"""<div class="table-scroll"><table class="data"><thead><tr><th scope="col">Town</th><th scope="col">People</th><th scope="col">Median rent</th><th scope="col">SchoolHop in state</th><th scope="col">SchoolHop nationally</th></tr></thead><tbody>{rows}</tbody></table></div>
      <p class="small">Rent: Census ACS 2020-24. SchoolHop: our score for each town's public school district, from 1 to 10, ranked against every district in the state and in the US. It combines test results, graduation rates, chronic absence, students per teacher and spending; <a href="/about/#standards">how we check facts</a>.</p>"""
    return card("towns", "📍", f"Towns on our list in {nm(s)}", f"{len(ts)} towns so far. Town pages, with costs, schools, hospitals and the outdoors, are coming soon.", inner)


def state_page(s):
    region = REGION[s["abbr"]]
    pl = s["price_level_2025_us100"]
    t = s["income_tax_type_2026"]
    word = "Income tax" if s["abbr"] == "DC" else "State income tax"
    rate = f"{s['income_tax_top_rate_2026']:g}%"
    tax = (f"No {word.lower()}." if t.startswith("none") else
           (f"A flat {rate} {word.lower()}." if t == "flat" else f"{word} up to {rate}."))
    lede = f"{s['population_2024'] / 1e6:.1f} million people. Everyday prices {vs_us(pl)}. {tax}"
    body = f"""
<section class="block">
  <div class="wrap narrow">
    <p class="back"><a href="/states/">← All states</a></p>
    <div class="eyebrow">{region}</div>
    <h1>Moving to {nm(s)}</h1>
    <p class="lede">{lede}</p>
    <div style="margin-top:60px">{scorecard(s)}</div>
  </div>
</section>
<nav class="c-nav" aria-label="On this page"><div class="wrap narrow">
  <a href="#costs">Costs</a><a href="#taxes">Taxes</a><a href="#schools">Schools</a><a href="#safety">Safety</a><a href="#health">Health</a><a href="#jobs">Jobs</a><a href="#people">People</a><a href="#politics">Politics</a><a href="#towns">Towns</a>
</div></nav>
<section class="block c-body">
  <div class="wrap narrow">
    {costs_card(s)}
    {taxes_card(s)}
    {schools_card(s)}
    {safety_card(s)}
    {health_card(s)}
    {jobs_card(s)}
    {people_card(s)}
    {votes_card(s)}
    {towns_card(s)}
    <section class="c-card hop">
      <div class="c-head"><span class="ic" aria-hidden="true">🧳</span><h2>Hop, don't jump</h2></div>
      <p>Found a state you like? Next, find the town that fits with <a href="/find/">Dreamhop</a>, then use the <a href="/hop-planner/">Hop Planner</a> for what to do and when: driver's license, car registration, voter registration and taxes.</p>
      <p><a class="btn small" href="/find/">Find your town</a> <a class="btn small alt" href="/states/">Compare states</a></p>
    </section>
    <p class="checked">Figures last checked {CHECKED}. Spotted something wrong? Tell us at <a href="mailto:corrections@statehopper.com">corrections@statehopper.com</a>.</p>
  </div>
</section>"""
    title = f"Moving to {nm(s)}: costs, taxes, schools and safety"
    desc = (f"What it's like to move to {nm(s)}: prices {vs_us(pl)}, {income_tax_text(s).lower()}, "
            f"school test scores, crime, hospitals and the towns on our list.")
    return f"/states/{slug(s)}/", title, desc, body


def index_page():
    def row(s):
        name = f'<a href="/states/{slug(s)}/">{s["name"]}</a>' if s["abbr"] in BUILT else s["name"]
        tax = "None" if s["income_tax_type_2026"].startswith("none") else f"{s['income_tax_top_rate_2026']:g}%"
        taxv = 0 if s["income_tax_type_2026"].startswith("none") else s["income_tax_top_rate_2026"]
        return (f"<tr><td data-v=\"{nm(s)}\">{name}</td>"
                f"<td data-v=\"{s['price_level_2025_us100']}\">{s['price_level_2025_us100']:.0f}</td>"
                f"<td data-v=\"{s['median_rent']}\">{money(s['median_rent'])}</td>"
                f"<td data-v=\"{taxv}\">{tax}</td>"
                f"<td data-v=\"{s['naep2024_vs_us_avg_points']}\">{s['naep2024_vs_us_avg_points']:+.1f}</td>"
                f"<td data-v=\"{s['violent_crime_rate_2025']}\">{s['violent_crime_rate_2025']:,.0f}</td>"
                f"<td data-v=\"{s['unemployment_rate']}\">{s['unemployment_rate']:.1f}%</td></tr>")
    th = lambda label, kind, sort="none": f'<th scope="col" aria-sort="{sort}"><button type="button" class="sort" data-kind="{kind}">{label}<span class="arr" aria-hidden="true"></span></button></th>'
    rows = "".join(row(s) for s in STATES)
    names = [x["name"] for x in STATES if x["abbr"] in BUILT]
    built_names = ", ".join(names[:-1]) + " and " + names[-1] if len(names) > 1 else names[0]
    body = f"""
<section class="block">
  <div class="wrap">
    <div class="section-head"><div class="eyebrow">States</div><h1>All 50 states and DC</h1>
    <p>Click a column heading to sort, for example lowest prices first, or open a state for its costs, taxes, schools, safety and the towns on our list.</p></div>
    <div class="table-scroll tall"><table class="data sortable">
      <thead><tr>{th("State", "text", "ascending")}{th("Prices (US = 100)", "num")}{th("Median rent", "num")}{th("Top income tax", "num")}{th("School tests vs US (points)", "num")}{th("Violent crime per 100,000", "num")}{th("Unemployment", "num")}</tr></thead>
      <tbody>{rows}</tbody>
    </table></div>
    <div class="two-numbers" style="margin-top:16px">
      <div><b>Prices</b> compare everyday costs, including housing, with the US average of 100 (BEA, 2025). <b>Median rent</b> is the Census ACS 2024 figure.</div>
      <div><b>School tests</b> are the Nation's Report Card (NAEP) 2024: the state's average across grade 4 and 8 math and reading, in points above or below the US. <b>Violent crime</b> counts offenses police reported to the FBI in 2025.</div>
    </div>
    <p class="checked" style="margin-top:10px">Figures checked {CHECKED}. Each state page lists its sources.</p>
  </div>
</section>"""
    return "/states/", "All 50 states and DC compared", "Prices, rent, income tax, school test scores, crime and unemployment for every state and DC, side by side.", body


def pages():
    out = [index_page()]
    out += [state_page(s) for s in STATES if s["abbr"] in BUILT]
    return out
