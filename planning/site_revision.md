# Country site revision: making the pages accessible to their audience

Task 15. Started 2026-12-14, at Allen's request. The site is live at [allendowney.github.io/HomophobiaWVS](https://allendowney.github.io/HomophobiaWVS/), built from estimates 0.2.2 by `scripts/build_country_pages.py`. The plan it was built from is [country_pages.md](country_pages.md).

**Status:** sections 1 and 2 drafted; they need Allen's decision before anything else is written. Nothing is built.

## 1. Audience

The first plan ([country_pages.md](country_pages.md), section 1) named three readers: Our World in Data, the Williams Institute, and "a journalist or researcher looking up one country". It served all three on the same page. The result reads like a data appendix. The first screen of the United States page has the ISO3 code and the OWID entity name, and the tabs include "Program offset". Bracketed intervals such as "25 % [20, 32]" have no explanation. The chart's text lists every year as "trend 26% accepting [22, 33]; 1 years to the nearest survey".

The two data users don't need the pages to be friendly. They need the CSV files, the codebook and the methods page, which already exist. So the revision can choose one primary reader for the country pages and move the technical material out of that reader's way.

| Option | Primary reader | What follows |
|---|---|---|
| (a) | An interested reader with no training in statistics: someone who read a news story, or who wants to know about their own country or one they're moving to | Plain words only on the first screen; intervals explained in words ("probably between 20% and 32%"); technical sections collapsed or moved to the methods page |
| (b) | A journalist, advocate or student writing about one country | As (a), plus a quotable summary, a ready citation and the caveats in sentences they can reuse. Somewhat more detail can stay visible |
| (c) | Keep the three readers as now | Small fixes only: wording and labels. The pages stay data-first |

Recommendation: (b), written so that (a) can follow it. A journalist writing about one country is the reader most likely to pass the numbers on, and the place where misreading does the most harm. Writing for them in plain language also serves the general reader. OWID and the Williams Institute keep everything they use, one click away, in the downloads and on the methods page.

## 2. Goal

Proposed: a reader of type (b), with no statistics training, can answer these four questions from the first screen of a country page in under a minute, and can answer them correctly:

1. About what share of adults here say homosexuality can be justified, and how has that changed?
2. How sure are those numbers, in words?
3. Are younger people more accepting than older people?
4. What does this measure not tell me? It is not safety, rights or how LGBTI people are treated.

Everything else on the page is still there, but below the first screen, behind a heading that says what it is for.

How we'd check it:
- **Jargon:** a list of terms that may not appear on the first screen without a plain explanation, for example "program offset", "program-neutral", "ISO3", "OWID entity", "90% band", "cohort", "flagged for its level". A script checks the list.
- **Readers:** an agent with no project context answers the four questions from three or four pages, chosen to cover a clear rise, an unclear change and a sequential-program country such as Albania. Then Allen, or someone he chooses, does the same.
- **No change to the numbers:** the estimates stay at 0.2.2; the revision changes presentation only.

## 3. Allen's adjustments

To be filled in from Allen's list of what he wants changed, then sorted against the goal above.

## 4. Plan of changes

To follow, after sections 1–3 are settled, then a cold review and triage as usual.

## Decisions needed from Allen

1. Who is the primary reader of the country pages: (a), (b) or (c) in section 1? Recommended: (b).
2. Is the goal in section 2 the right test of success?
