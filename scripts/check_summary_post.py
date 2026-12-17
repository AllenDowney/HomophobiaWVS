"""Check the summary post's numbers against estimates/ 0.3.0 (Task 17).

Every number in jb/acceptance_most.md's prose must come from one of:
  - a fact below: a phrase built from table cells, which must appear in the post
    word for word (so a changed cell or a changed sentence fails the check);
  - EXTERNAL: the few numbers the brief sources outside the tables (the README's
    42%, 38% and 39-44%, the coverage counts and region table, Sweden's 54.6%);
  - STRUCTURAL: numbers that describe the question or the design, not a result.
The check removes each matched phrase, then lists any number left over.
It also checks the six fastest countries are the table's six largest medians,
that the post's links use anchors that exist in the local site build, and that
the four figures exist.

Usage: python scripts/check_summary_post.py
Reads only estimates/tables (aggregates), the post and site/ if built.
"""

import re
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
TAB = ROOT / "estimates" / "tables"
POST = ROOT / "jb" / "acceptance_most.md"
SITE = ROOT / "site"
LIVE = "https://allendowney.github.io/HomophobiaWVS/"

FAILS = []


def fail(msg):
    FAILS.append(msg)


def t(name):
    return pd.read_csv(TAB / f"{name}.csv")


def r0(x):
    """Whole number, formatted as the site formats it (so the post and the page agree)."""
    return f"{x:.0f}".replace("-", "−")


def r1(x):
    return f"{x:.1f}".replace("-", "−")


countries = t("countries").set_index("iso3")
trend = t("trend")
surveys = t("surveys")
details = t("survey_details")
age = t("age_latest")
who = t("who_changed")
within = t("within_cohort").set_index("scope")
calib = t("calibration").set_index("quantity")["value"]
turn = t("period_turn")
owid = t("owid_years")

NAME = countries["country"].to_dict()


def tr(iso, year, col="accept_med"):
    row = trend[(trend.iso3 == iso) & (trend.year == year)]
    assert len(row) == 1, (iso, year)
    return row[col].iloc[0]


def first_last(iso):
    c = countries.loc[iso]
    return int(c.first_year), int(c.last_year)


facts = []  # (label, phrase that must appear in the post)


def fact(label, phrase):
    facts.append((label, phrase))


# ---- The data -----------------------------------------------------------
used = surveys[surveys.used == 1]
n_w = int((used.program == "WVS").sum())
n_e = int((used.program == "EVS").sum())
fact("surveys used", f"with {len(used)} surveys ({n_w} WVS and {n_e} EVS) from "
     f"{countries.first_year.min()} to {countries.last_year.max()}, and "
     f"{int(used.respondents.sum()):,} people who answered")
fact("surveys per country", f"Each country has {countries.surveys.min()} to "
     f"{countries.surveys.max()} surveys")
span = (countries.last_year - countries.first_year).median()
fact("median span", f"series spans {r0(span)} years")
fact("55 countries", f"That leaves {len(countries)} countries")
fact("dk median", f"In the median survey they are about {r1(used.dk_pct.median())}% of respondents")

latest = details.sort_values("year").groupby("iso3").tail(1).set_index("iso3")
# Russia's footnote value is the WVS 2017 survey, the one the age gap uses.
rus = details[(details.iso3 == "RUS") & (details.program == "WVS")].sort_values("year").iloc[-1]
hp = {iso: (latest.loc[iso, "high_pct"], int(latest.loc[iso, "year"])) for iso in ["USA", "JPN", "ESP", "SWE", "NGA"]}
hp["RUS"] = (rus.high_pct, int(rus.year))
fact("7-10 shares", "the share answering 7–10 was "
     f"{r0(hp['USA'][0])}% in the United States ({hp['USA'][1]}), "
     f"{r0(hp['JPN'][0])}% in Japan ({hp['JPN'][1]}), "
     f"{r0(hp['ESP'][0])}% in Spain ({hp['ESP'][1]}), "
     f"{r0(hp['SWE'][0])}% in Sweden ({hp['SWE'][1]}), "
     f"{r0(hp['RUS'][0])}% in Russia ({hp['RUS'][1]}) and "
     f"{r0(hp['NGA'][0])}% in Nigeria ({hp['NGA'][1]})")

# ---- Result 1 -----------------------------------------------------------
fy, ly = first_last("USA")
fact("USA", f"from about {r0(tr('USA', fy))}% in {fy} to about {r0(tr('USA', ly))}% in {ly}")
fy, ly = first_last("JPN")
fact("Japan", f"at about {r0(tr('JPN', fy))}% in {fy}, and rose faster, to about {r0(tr('JPN', ly))}% in {ly}")
fact("Japan, notes", f"Japan's curve ends at {r0(tr('JPN', ly))}% in {ly}, while the level its WVS "
     f"surveys read is {r0(tr('JPN', ly, 'accept_surveyed_med'))}%")
fy, ly = first_last("ESP")
fy2, ly2 = first_last("SWE")
fact("Spain, Sweden", f"Spain went from about {r0(tr('ESP', fy))}% in {fy} to {r0(tr('ESP', ly))}% in {ly}, "
     f"and Sweden from about {r0(tr('SWE', fy2))}% in {fy2} to {r0(tr('SWE', ly2))}% in {ly2}")
fy, ly = first_last("RUS")
fact("Russia", f"from about {r0(tr('RUS', fy))}% in {fy}, and was about {r0(tr('RUS', ly))}% in {ly}")
fy, ly = first_last("NGA")
ng = countries.loc["NGA"]
assert r0(tr("NGA", fy)) == r0(tr("NGA", ly))
assert ng.change_direction == "unclear"
fact("Nigeria", f"about {r0(tr('NGA', fy))}% in {fy} and in {ly}, with a change between "
     f"{r0(ng.change_pts_lo90)} and +{r0(ng.change_pts_hi90)} points")

dirs = countries.change_direction.value_counts()
assert dirs.get("fall", 0) == 0
fact("rises", f"acceptance increased in {dirs['rise']} of the {len(countries)} countries")
unclear = countries[countries.change_direction == "unclear"].country.sort_values().tolist()
fact("unclear count", f"In the other {dirs['unclear']}, the change")
fact("unclear list", ", ".join(unclear[:-1]) + " and " + unclear[-1])
fact("median change", f"The median change is about {r0(countries.change_per_decade_med.median())} points per decade")

fast = countries.sort_values("change_per_decade_med", ascending=False).head(6)
parts = []
for i, (iso, c) in enumerate(fast.iterrows()):
    med, lo, hi = r1(c.change_per_decade_med), r1(c.change_per_decade_lo90), r1(c.change_per_decade_hi90)
    if i == 0:
        parts.append(f"{c.country} ({med} points per decade, with a 90% interval from {lo} to {hi})")
    else:
        parts.append(f"{c.country} ({med}, from {lo} to {hi})")
fact("fastest six", "The fastest changes were in " + ", ".join(parts[:-1]) + " and " + parts[-1])
nxt = countries.sort_values("change_per_decade_med", ascending=False).iloc[6:9]
for iso, c in nxt.iterrows():  # "overlap ... those of the next few countries"
    for _, f6 in fast.iterrows():
        if not (c.change_per_decade_med >= f6.change_per_decade_lo90 and c.change_per_decade_med <= f6.change_per_decade_hi90):
            fail(f"next country {c.country} isn't inside {f6.country}'s interval")

GROUPS = [("Western Europe and Oceania", "western-europe-and-oceania"),
          ("The Americas", "the-americas"),
          ("Post-communist Europe and the Caucasus", "post-communist-europe-and-the-caucasus"),
          ("Asia and Africa", "asia-and-africa")]
g = {}
for name, _ in GROUPS:
    m = countries[countries.region == name]
    g[name] = (int((m.change_direction == "rise").sum()), len(m), r1(m.change_per_decade_med.median()))
w, a, p, s = (g[n] for n, _ in GROUPS)
assert w[0] == w[1]
fact("group WEO", f"acceptance rose in all {w[1]} countries, with a median change of {w[2]} points per decade")
fact("group Americas", f"it rose in {a[0]} of {a[1]}, with a median of {a[2]}")
fact("group PC", f"acceptance rose in {p[0]} of {p[1]}, with a median of {p[2]}")
fact("group AA", f"it rose in {s[0]} of {s[1]}, with a median of {s[2]}")
seq = countries[countries.programs_overlap == "sequential"]
fact("sequential", f"In {['zero','one','two','three','four','five','six'][len(seq)]} countries, all the surveys of one program")
assert countries.loc["ALB", "programs_overlap"] == "sequential" and countries.loc["ALB", "change_direction"] == "unclear"

# ---- Result 2 -----------------------------------------------------------
gr = details.age_gradient_pts_per_10y.dropna()
fact("age surveys", f"In {(gr < 0).sum()} of the {len(gr)} surveys that record ages, acceptance is lower "
     f"among older respondents, by a median of about {r1(-gr.median())} points per 10 years")
gap = countries[countries.gap_young_old_med.notna()]
clear = gap[gap.gap_young_old_lo90 > 0]
fact("gap clear", f"is clear in {len(clear)} of the {len(gap)} where it can be measured, and the median gap "
     f"is about {r0(gap.gap_young_old_med.median())} points")
notclear = set(gap[gap.gap_young_old_lo90 <= 0].country)
if notclear != {"Chile", "Netherlands", "United Kingdom"}:
    fail(f"no clear gap: {notclear}")
nogap = set(countries[countries.gap_young_old_med.isna()].country)
if nogap != {"China", "Nigeria", "Turkey"}:
    fail(f"no gap given: {nogap}")
n_neg = int((countries.age_gradient_hi90 < 0).sum())
fact("APC age", f"finds older people less accepting in all {n_neg} countries")
assert n_neg == len(countries)


def band(iso, b):
    row = age[(age.iso3 == iso) & (age.age_band == b)]
    return r0(row.accept_pct.iloc[0]) if len(row) else None


bands = sorted(age.age_band.unique())
young, old = bands[0], bands[-1]
assert young.startswith("18") and old.startswith("70"), bands
fact("Japan age", f"In Japan, {band('JPN', young)}% of people aged 18–29 are accepting, compared with {band('JPN', old)}% of people 70")
fact("others age", f"In the United States, it's {band('USA', young)}% compared with {band('USA', old)}%; "
     f"in Spain, {band('ESP', young)}% and {band('ESP', old)}%; in Sweden, {band('SWE', young)}% and "
     f"{band('SWE', old)}%; and in Russia, {band('RUS', young)}% and {band('RUS', old)}%")
if band("NGA", old) is not None:
    fail("Nigeria has a 70+ band now")

# ---- Result 3 -----------------------------------------------------------
cz = within.loc["CZE"]
assert cz.change_direction == "rise" and cz.change_stated == 1
fact("Czechia", f"by {r1(cz.change_per_decade_pts_med)} points per decade on average, with a 90% interval "
     f"from {r1(cz.change_per_decade_pts_lo90)} to {r1(cz.change_per_decade_pts_hi90)}")
cty = within[within.level == "country"] if "country" in set(within.level) else within[within.index.str.len() == 3]
stated = cty[cty.change_stated == 1]
assert (stated.change_direction == "fall").sum() == 0
fact("within count", f"In {(stated.change_direction == 'rise').sum()} of the {len(stated)} countries where we state a change")
fact("within unclear", f"In the other {(stated.change_direction == 'unclear').sum()}, the change is unclear")
fact("within 35 again", f"a few of the {(stated.change_direction == 'rise').sum()} may not be real rises")
fact("five unstated", f"We don't state a change for the {['', '', '', '', '', 'five'][len(cty) - len(stated)]} countries")
m55 = within.loc["equal_country_mean_55"]
fact("within 55", f"the rise was {r1(m55.change_per_decade_pts_med)} points per decade, with a 90% interval "
     f"from {r1(m55.change_per_decade_pts_lo90)} to {r1(m55.change_per_decade_pts_hi90)}")
fact("false claims", f"claimed in {calib['within_cohort_country_false_claim_s2'] * 100:.1f}% of countries")
fact("sixth to fifth", "overstated by about a sixth to a fifth")
if "a sixth to a fifth" not in (ROOT / "scripts" / "build_country_pages.py").read_text():
    fail("the site no longer says 'a sixth to a fifth'")
smax, smin = calib["within_cohort_country_slope_max"], calib["within_cohort_country_slope_min"]
if not (1 / 7 <= 1 - smax and 1 - smin <= 1 / 4):
    fail(f"calibration slopes {smin}-{smax} no longer fit 'a sixth to a fifth'")
mode = countries[countries.latest_selfadm == 1].country.sort_values().tolist()
fact("mode count", f"In the {len(mode)} countries whose latest surveys were answered mostly by web or mail")
fact("mode count, notes", f"In {len(mode)} countries, the latest survey was answered mostly")
names = [("the " + c if c in ("Netherlands", "United Kingdom", "United States") else c) for c in mode]
fact("mode list", f"The {len(mode)} countries are " + ", ".join(names[:-1]) + " and " + names[-1])

sl = turn[turn.quantity == "slope"].sort_values("year_start")
ratio = sl.per_decade_med.iloc[0] / sl.per_decade_med.iloc[1:].max()
if not 1.7 <= ratio <= 2.5:
    fail(f"1990s slope ratio {ratio:.2f} isn't 'about twice'")
lb = turn[turn.quantity == "largest_bend"].iloc[0]
assert lb.per_decade_hi90 < 0
fact("turn", f"about twice as fast in the 1990s as after, slowing around {int(lb.year_start)}")


def share(scope, f, fit="dated", interval="clustered", col="cohort_share_med"):
    row = who[(who.scope == scope) & (who.f == f) & (who.fit == fit) & (who.interval == interval)]
    assert len(row) == 1, (scope, f, fit, interval)
    return row[col].iloc[0] * (100 if row[col].iloc[0] <= 1.5 else 1)


E = "equal_country_mean_55"
fact("split", f"{r0(share(E, 0))}%, with a 90% interval from {r0(share(E, 0, col='cohort_share_lo90'))}% "
     f"to {r0(share(E, 0, col='cohort_share_hi90'))}%")
if r0(share(E, 0)) not in ("49", "50", "51", "52"):
    fail("the split is no longer 'about half'")
fact("sweep half", f"replacement accounts for {r0(share(E, 0.5))}% of the rise; if all of it does, about {r0(share(E, 1))}%")
fact("dk", f"Counting \"don't know\" as accepting gives about {r0(share(E, 0, fit='survey_year_dk'))}% instead of {r0(share(E, 0))}%")
gs = {n: r0(share(n, 0, interval="model")) for n, _ in GROUPS}
fact("group WEO 3", f"the {w[1]} countries of [Western Europe and Oceania]")
fact("group WEO 3b", f"became {r1(within.loc['Western Europe and Oceania'].change_per_decade_pts_med)} points per decade more "
     f"accepting, and if views change little with age, about {gs['Western Europe and Oceania']}% of the rise came from replacement")
fact("group Am 3", f"Across the {a[1]} countries of [the Americas]")
fact("group Am 3b", f"the figures are {r1(within.loc['The Americas'].change_per_decade_pts_med)} points and {gs['The Americas']}%")
fact("group PC 3", f"across the {p[1]} of [post-communist Europe and the Caucasus]")
fact("group PC 3b", f"{r1(within.loc['Post-communist Europe and the Caucasus'].change_per_decade_pts_med)} points and "
     f"{gs['Post-communist Europe and the Caucasus']}%")
fact("group AA 3", f"across the {s[1]} of [Asia and Africa]")
fact("group AA 3b", f"{r1(within.loc['Asia and Africa'].change_per_decade_pts_med)} points and {gs['Asia and Africa']}%")
fact("all 55 link", f"[all {len(countries)} together]")

# ---- Sidebar and notes --------------------------------------------------
swe = owid[owid.iso3 == "SWE"].set_index("year")
fact("OWID 20.6", f"where their chart shows {r1(swe.loc[1998, 'owid_reject_pct'])}%")
fact("OWID 20.6 again", f"gives {r1(swe.loc[1998, 'owid_reject_pct'])}%, matching")
fact("Sweden 1990/1999", f"was {r0(swe.loc[1993, 'owid_reject_pct'])}% in 1990 and "
     f"{r0(swe.loc[2004, 'owid_reject_pct'])}% in the EVS survey of 1999")
fact("sharp turns", f"it covered the true curve in {r0(calib['sharp_turn_band_coverage'] * 100)}% of years, not 90%")

# ---- Outside the tables, as the brief allows ---------------------------
EXTERNAL = [
    "42%, with a 90% interval from 24% to 54%",   # README, model_plan 11.4
    "the share is about 38%",                      # README, "Who changed"
    "puts 39–44% of the change",                   # README, descriptive accounting
    "in 449 surveys in 116 countries",             # coverage.md
    "I got 54.6% saying",                          # owid_reproduction.md
    "the Sweden figure of 54.6%",
    "increased quickly since about 1990",          # Allen's intro, about the GSS
    "(Ekstam 2022)",                                # citations in the text
    "Danigelis, Hardy and Cutler (2007)", "General Social Surveys from 1972 to 2004",
    "54.6% doesn't fit between them, and 20.6% does",
]
REGION_TABLE = re.compile(r"^\| [A-Z][A-Za-z ]+ \| \d+ \| \d+ \|$", re.M)

# ---- Numbers that describe the question or the design ------------------
STRUCTURAL = [
    "since 1981, most recently in 2017–2023", "since 1981, most recently in 2017–2018",
    "from 1, \"Never justifiable\", to 10, \"Always justifiable\"", "runs from 1",
    "at least four surveys, spread over at least 20 years", "answered 5 or higher",
    "5 and 6 are in the middle", "Reversing the 1–10 scale",
    "Sweden's 1996 WVS survey (which their chart shows as 1998)", "Sweden 1996", "Sweden in 1996",
    "EVS survey of Hungary in 1999", "on December 9, 2026", "Intervals are 90%", "90% interval",
    "aged 18–29", "18–29-year-olds", "70 and over", "70 and older", "people 70", "per 10 years of age",
    "four to ten surveys per country", "in the 1990s", "1990s", "the four groups", "four groups",
    "WVS-7 master questionnaire (2017–2021), question Q182, page 14",
    "ZA7503, variable F118, p. 537", "Trend File 1981–2017", "the four",
    "one country at a time", "one sentence",
]


def prose(text):
    """The post without front notes, references, links' targets and image paths."""
    text = re.sub(r":::\{admonition\}.*?\n:::\n", "", text, flags=re.S)
    text = text.split("**References.**")[0]
    text = re.sub(r"\]\([^)]*\)", "]", text)  # link targets
    text = re.sub(r"!\[[^\]]*\]", "", text)
    return text


raw = POST.read_text()
body = prose(raw)
work = body
for label, phrase in facts:
    if phrase not in work:
        if phrase in body:
            continue  # already removed by an overlapping fact
        fail(f"{label}: not in the post: {phrase!r}")
    else:
        work = work.replace(phrase, " ")
for phrase in EXTERNAL:
    if phrase not in work:
        fail(f"external phrase missing: {phrase!r}")
    work = work.replace(phrase, " ")
regions = REGION_TABLE.findall(work)
if len(regions) != 6:
    fail(f"region table: {len(regions)} rows")
work = REGION_TABLE.sub(" ", work)
for phrase in sorted(STRUCTURAL, key=len, reverse=True):
    work = work.replace(phrase, " ")
work = re.sub(r"\[\^\w+\]:?", " ", work)  # footnote markers
# The country count, used throughout ("these 55 countries"), is the countries table's length.
assert len(countries) == 55
work = re.sub(r"\b55\b", " ", work)
left = [m.group(0) for m in re.finditer(r"[−+-]?\d[\d,.]*%?", work)]
for tok in left:
    i = work.find(tok)
    fail(f"number not traced to a table: {tok!r} in ...{work[max(0, i - 50):i + 30]!r}")

# ---- Links ---------------------------------------------------------------
links = re.findall(re.escape(LIVE) + r"([^)\s]*)", raw)
if not SITE.exists():
    fail("site/ isn't built; can't check anchors (run scripts/build_country_pages.py)")
else:
    for link in set(links):
        page, _, anchor = link.partition("#")
        f = SITE / (page or "index.html")
        if not f.exists():
            fail(f"link to a missing page: {link}")
        elif anchor and not re.search(f"id=[\"']{re.escape(anchor)}[\"']", f.read_text()):
            fail(f"link to a missing anchor: {link}")

# ---- Figures -------------------------------------------------------------
for fig in re.findall(r"!\[[^\]]*\]\((figs/[^)]+)\)", raw):
    if not (ROOT / "jb" / fig).exists():
        fail(f"missing figure {fig}")

print(f"{len(facts)} facts, {len(EXTERNAL)} external phrases, {len(set(links))} links checked")
if FAILS:
    print("\n".join("FAIL: " + f for f in FAILS))
    sys.exit(1)
print("all checks pass")
