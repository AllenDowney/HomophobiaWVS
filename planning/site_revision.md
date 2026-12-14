# Country site revision: making the pages accessible to their audience

Task 15. Started 2026-12-14, at Allen's request. The site is live at [allendowney.github.io/HomophobiaWVS](https://allendowney.github.io/HomophobiaWVS/), built from estimates 0.2.2 by `scripts/build_country_pages.py`. The plan it was built from is [country_pages.md](country_pages.md).

**Status:** audience, goal and structure decided (Allen, 2026-12-14). Next: the plan of changes (section 5). Nothing is built.

## 1. Audience

The first plan ([country_pages.md](country_pages.md), section 1) named three readers: Our World in Data, the Williams Institute, and "a journalist or researcher looking up one country". It served all three on the same page. The result reads like a data appendix. The first screen of the United States page has the ISO3 code and the OWID entity name, and the tabs include "Program offset". Bracketed intervals such as "25 % [20, 32]" have no explanation. The chart's text lists every year as "trend 26% accepting [22, 33]; 1 years to the nearest survey".

**Decided (Allen, 2026-12-14):** the pages are for a reader with some knowledge of basic statistics vocabulary. A page can say that the estimates come from a Bayesian model and are reported with 90% credible intervals, and use words like "median", "interval", "trend" and "sample", without explaining them. It doesn't assume knowledge of the model's internals: terms such as "program offset", "program-neutral", "RW2", "logit", "cohort share at f = 0" or "Kish-effective n" don't appear on a country page. OWID and the Williams Institute keep everything they use in the downloads, the codebook and the methods pages.

## 2. Goal

A reader with basic statistics vocabulary can answer these questions from a country page, correctly and quickly:

1. About what share of adults here say homosexuality can be justified, and how has that changed?
2. How sure are those numbers?
3. Are younger people more accepting than older people?
4. What does this measure not tell me? It is not safety, rights or how LGBTI people are treated.

How we'd check it:
- **Jargon:** a list of terms that may not appear on a country page, for example "program offset", "program-neutral", "ISO3", "OWID entity", "flagged for its level", "logit". A script checks the list.
- **Readers:** an agent with no project context, told it has basic statistics vocabulary, answers the questions from three or four pages, chosen to cover a clear rise, an unclear change and a sequential-program country such as Albania. Then Allen, or someone he chooses, does the same.
- **No change to the numbers:** the estimates stay at 0.2.2; the revision changes presentation only.

## 3. Structure (Allen, 2026-12-14)

The current pages mix results and methodology. The revision separates them.

- **Methods once, on country-independent pages.** Each method is explained in one place: how acceptance is measured, the Bayesian trend model and its credible intervals, combining the WVS and the EVS (what the pages now call the program offset), survey flags, the age comparison, who changed, and the comparison with OWID. Each gets a section with a stable anchor, so country pages can link to it.
- **Country pages explain methods only at a high level,** in a sentence or two, with a link to the methods section.
- **Every section of a country page has the same four parts, in order:**
  1. the question it answers, as its heading or first line;
  2. a gloss of the method, in a sentence, linking to the methods page;
  3. the result, as a number, chart or table;
  4. the interpretation, as an answer to the question.
- **The program offset section goes from the country pages.** What a reader needs from it becomes part of the answer to "how sure are those numbers?", for example "part of this rise rests on an assumption about how the two survey programs compare". The detail moves to the methods page.

## 4. Allen's other adjustments

To be filled in from Allen's list, if there is more than section 3, then sorted against the goal.

## 5. Plan of changes

To follow: a page-by-page outline of the methods pages and the country-page sections in the four-part form, then a cold review and triage as usual.

## Decisions needed from Allen

None open. Audience and structure decided 2026-12-14 (sections 1 and 3).
