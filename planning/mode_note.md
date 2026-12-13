# Self-administered surveys and post 1's curves

Written 2026-12-13 by Claude (blue), for Allen's decision, and revised after a cold review (section 6).

**Decision (Allen, 2026-12-13): option (c).** Post 1's curves stay as they are, and the note from section 4 is added to post 1's methods notes, after "Flagged surveys". The review pages' caption says the hierarchical m mostly reflects the pooled curve lagging recent change, not the mode itself.

Scripts: [scripts/mode_evidence.py](../scripts/mode_evidence.py) and [scripts/mode_options.py](../scripts/mode_options.py). Outputs, gitignored: data/models/mode_within.json, mode_f2f.json, mode_placebo.json and mode_options.json.

## 1. The problem

The hierarchical time fit (model_results.md, "Hierarchical time fit and review figures") estimates that self-administered surveys read more accepting than interviewer surveys:

- m = −0.37 logits on the 1–4 share, 90% interval [−0.59, −0.15].
- A survey counts as self-administered when 20% or more of its respondents used web or mail (mode 3, 4 or 7).

**Where the self-administered surveys are.** There are 15 of them, in 13 countries.
- 11 are a country's latest survey: Australia, Canada, Denmark, Finland, Iceland, Japan, the Netherlands (WVS 2022), New Zealand, Switzerland, the United Kingdom and the United States.
- That includes the United States 2017 (web and phone) and Japan 2019 (web and mail), both named in post 1.
- Germany's and Sweden's self-administered surveys are earlier in their series.

**Why it matters for post 1.** The per-country fits have no mode term, so their curves end on these surveys. Several of the largest gaps between the two models are there: Finland 9.1 points, Japan 5.8. The largest of all are Chile (11.0) and Slovakia (8.2), which are late dips, not mode.

**The question.** Most mode switches come at the end of a series, so m is partly confounded with real recent change. How much of the −0.37 is mode?

## 2. What identifies m

| Source | What it compares | Estimate (logits) | Weight as evidence |
|---|---|---|---|
| EVS 2017 parallel samples, 6 countries | self-administered vs face-to-face respondents in the same survey, from separate or randomly split samples | adjusted −0.10 (SE 0.07) fixed effect, −0.07 (SE 0.10) random effects; raw −0.13 and −0.11 | strongest: mode assigned by design, same period, same frame |
| Face-to-face respondents in the same 6 surveys against the hierarchical curve | interviewer answers only, so no mode effect | mean −0.34 | shows that most of the hierarchical m is the curve lagging, not mode |
| Hierarchical time fit | self-administered surveys against curves pooled over 55 countries | −0.37 [−0.59, −0.15] | mostly not mode (row above) |
| Per-country fits with a mode term | the same, within one country | posterior equals the prior | none: not identified within one country |
| Other mixed surveys (UK WVS 2022, Latvia EVS 2021) | within-survey; design not documented | UK −0.19 (SE 0.17); Latvia −1.14 (SE 0.17) | weak: self-selection into mode is likely |

### EVS 2017 parallel samples

**Design.** The EVS codebook (pdt-evs, `mm_mixed_mode_EVS5`) names seven mixed-mode countries: Switzerland, Iceland, the Netherlands, Germany, Finland, Denmark and Latvia. Luijkx et al. (2021, European Sociological Review 37(2): 330–346, doi:10.1093/esr/jcaa049) document six of them:
- Five drew a separate random sample for the self-administered survey from the same register frame as the face-to-face sample.
- Denmark randomly split one register sample between the two modes.
- The Netherlands drew its web sample from the LISS panel, which is itself a probability sample from the population register.

The integrated file includes both modes. The self-administered share runs from 30% (Germany) to 79% (Switzerland).

**Results.**
- **By country.** The six adjusted estimates range from −0.35 (Switzerland) to +0.28 (Denmark). Germany and Iceland are near zero.
- **Pooled.** The fixed-effect estimate is −0.10 (SE 0.07), with heterogeneity Q = 8.2 on 5 df and τ = 0.14. The random-effects estimate is −0.07 (SE 0.10). The predictive SD for a new country is 0.17. The interval covers zero.
- **Adjustment.** The adjusted estimates control for age band, sex and education (X025, recorded for 98% or more of respondents in each of the six). Adjustment removes the part of differential nonresponse that shows up in those variables. Finland shows that part can be large: −0.32 raw against −0.07 adjusted. Which estimate fits a mode correction depends on whether a survey's weights already calibrate on education, so treat raw and adjusted as a range: −0.07 to −0.13.
- **Standard errors** use the Kish effective n without clustering. They are too small by the design effect, which also inflates Q.

**What else is documented.** The paper reports response rates, sample composition and item nonresponse, not differences in substantive answers. No published WVS mode experiment was found.

### Face-to-face respondents against the hierarchical curve

This is the decisive check on the hierarchical m, and it was suggested by the review.

**The check.** In the six parallel-sample surveys, compare the interviewer respondents alone with the hierarchical curve at the interviewer level: alpha_c + T + D_c + (h + u_c)·evs, with no m and no shock. They read more accepting than the curve by:
- Germany −0.50;
- Iceland −0.32;
- Denmark −0.72;
- Finland −0.25;
- the Netherlands −0.22;
- Switzerland −0.04.

The mean is −0.34. The UK's interviewer respondents read −0.25.

**What it means.** People who answered an interviewer already sit about m below the curve. So in these countries the pooled curve lags the late rise, because σ_dev is small and country curves barely bend, and m absorbs the lag. Sweden EVS 2009, self-administered and mid-series, sits at m + ε = +0.09 in the hierarchical fit: no sign of a mode effect there either.

### The placebo

**The check.** The latest interviewer surveys sit on the hierarchical curve (mean survey shock +0.005, 47 surveys; "latest" is the latest year, so Romania, Russia and Ukraine contribute two each).

**Why it is weak.** In countries without a self-administered survey, only D_c and ε can fit the latest survey. In the 13 countries that have one, m competes for the same gap. So the placebo can't test for lag in those 13 countries. It is a sanity check only.

### Per-country fits with a mode term

**The test.** I refitted the 13 countries with m ~ N(−0.10, 0.07) or N(−0.37, 0.13). In every country, m's posterior matches its prior; for example, the United States gets −0.09 [−0.20, 0.01] and −0.31 [−0.52, −0.10].

**Why.** Within one country, a single survey's offset can't be told apart from a survey shock (σ_surv ≈ 0.2, Student-t), nor, at the end of a series, from a turn in the curve. For the same reason, the per-country shocks of the two mid-series self-administered surveys (Finland −0.06, Sweden +0.12) are weak evidence either way.

### Other mixed surveys

- **Latvia EVS 2021** (19% self-administered, so not flagged) shows 59% accepting on the web against 27% in interviews. That is too large for mode alone; its web respondents are probably a different population.
- **UK WVS 2022.** Its file has no education variable, so its "adjusted" estimate controls only for age and sex.
- **United States 2017.** It is 97% web, so it has no usable contrast.

### The scale of m

The flag gives a whole survey the full m when 20% or more of its respondents were self-administered. A per-respondent effect would shift a mixed survey by about share × m. So the hierarchical m (per survey) and the experimental estimate (per respondent) aren't on the same scale. Germany, Iceland and Denmark (30–50% self-administered) get the full m under option (a), which overcorrects them. Put per respondent, the hierarchical estimate would be even further from the experimental one.

### Reading

The only source where mode was assigned by design gives −0.07 to −0.13, uncertain and not clearly different from zero. It comes from countries at 75–96% acceptance, using web and paper. The US and Japan designs (a web panel; web and mail) are different, and the predictive SD for a new country, 0.17, leaves room for a larger effect there. The hierarchical −0.37 is mostly the pooled curve lagging recent change, not mode.

## 3. The options and what they do to post 1's numbers

Post 1 quotes:
- 46 of 55 countries rise (the 90% interval of the change is above zero);
- a median of 10.1 points per decade;
- the United States from 26% (1982) to 68% (2017), and Japan from 20% (1981) to 79% (2019);
- the fastest changes, 15–17 points per decade, in Taiwan, Iceland, Chile, Argentina, Japan and Spain.

| Option | Rise | Median per decade | United States (last %, per decade) | Japan (last %, per decade) |
|---|---|---|---|---|
| (c) keep the curves, as now | 46 | 10.1 | 68.1, 12.2 | 79.0, 15.3 |
| (a)+(d), m ~ N(−0.10, 0.07), interviewer level | 46 | 10.1 | 66.5, 11.7 | 77.6, 14.9 |
| (a)+(d), m ~ N(−0.37, 0.13), interviewer level | 46 | 9.7 | 63.1, 10.6 | 74.2, 13.9 |
| (b) hierarchical fit (no m, so also interviewer level) | 46 | 9.8 | 64.2, 11.4 | 73.1, 14.3 |

**(a) A mode term in the per-country fits.** Since the data don't identify m within a country, (a) amounts to choosing m.
- **With −0.10:**
  - The 13 countries' latest values drop 0.1–1.8 points (Finland most). Nothing quoted in the post changes at its stated precision except the US (68% to about 67%) and Japan (79% to about 78%).
  - Japan's rate, 14.9, still rounds into "15–17", but it falls from 5th to 7th.
  - If (a) were adopted, the prior should be the random-effects predictive one, about N(−0.08, 0.17), with the continuous self-administered share instead of the flag. That would leave the medians about where they are and widen the US and Japan end bands.
- **With −0.37:**
  - The latest values drop 0.5–5.4 points, and the median becomes 9.7.
  - Japan's rate, 13.9, leaves the "15–17" list.
  - The face-to-face check says this mostly isn't mode.

**(b) The hierarchical fit for post 1's curves.**
- The count stays at 46, but two countries change places: North Macedonia drops out and Ukraine comes in.
- It changes more than mode. The median gap between the two models' latest values is 1.6 points. The largest gaps are where the hierarchical curve doesn't follow a country's own late surveys: Chile 11.0, Finland 9.1, Slovakia 8.2, and outside the mode countries Italy 4.9 and South Africa 4.4.
- The face-to-face check shows the hierarchical curve sits below late interviewer data in the mode countries too.
- It would also undo post 1's note "The latest surveys", which was written around the per-country curves.

**(c) Keep the curves and add a note.** No numbers change. The note says which latest surveys were self-administered, what the experimental evidence says, and what it would do to the US and Japan.

**(d) Draw the curves at the interviewer level.** This needs a mode term, so it goes with (a), or comes free with (b). The (a) and (b) rows above are already at the interviewer level. Under (d) the curve no longer passes through a self-administered latest survey, and the post would have to explain why the US curve ends below the US point.

## 4. Recommendation

**Option (c):** keep the curves, and add a short note to post 1.

- The best-identified estimate is small and uncertain, about −0.1 logits. It moves the US and Japan endpoints by about 1.5 points, less than the width of their bands, and changes nothing else quoted.
- The larger estimate, −0.37, is mostly not mode: interviewer respondents in the same surveys read the same way. Building it into the curves would subtract real change.
- Post 1 describes acceptance as surveyed. A note is honest about what the endpoints measure, without replacing data with a correction.
- (b) answers a different question, pooling, and reverses the post's own treatment of late surveys.

**Proposed text for the note**, under the existing methods notes:

> **Self-administered surveys.** In 11 countries, including the United States (2017) and Japan (2019), the latest survey was answered mostly by web or mail rather than in an interview. People sometimes give more accepting answers when no interviewer is present. In 2017, six EVS countries interviewed one random sample and gave another a web or paper questionnaire. On average, the self-administered answers were a little more accepting, though not in every country, and the difference is not clearly above zero. A difference of that size would lower the latest value for the United States from 68% to about 67%, and Japan's from 79% to about 78%.

**If Allen prefers a correction in the curves,** the alternative is (a)+(d) with the predictive prior and the continuous share. That needs 13 refits, which are cheap. The fits with N(−0.10, 0.07) and the flag already exist (time_<Country>_modeexp.nc), but they overcorrect the mixed surveys.

## 5. Limits

- The experimental estimate pools six countries at high acceptance, using web and paper. The US and Japan used other designs.
- The within-survey standard errors ignore clustering, so they are too small by the design effect.
- The face-to-face check compares interviewer subsamples with a curve the same surveys helped fit. That pulls the curve toward the surveys, so the lag may be understated, not overstated.
- Three of the 26 mode refits missed the bar at 4,000 tuning and 2,000 draws: the Netherlands and Sweden with the −0.10 prior, and the United Kingdom with −0.37. They were refitted with longer sampling (slurm/time_mode_rerun.txt), and all 26 pass.

## 6. Review triage

A cold review (agent, Opus) read the note, the scripts and the outputs, and spot-checked the numbers; all the quoted numbers matched. Its findings, and what changed:

| # | Finding | Decision |
|---|---|---|
| 1 | Missing check: the face-to-face respondents alone sit about m below the hierarchical curve, so −0.37 is mostly lag | Adopted. Added `mode_evidence.py f2f`, reproduced the numbers, and rewrote section 2 and the recommendation around it |
| 2 | The placebo can't test lag in the mode countries; "latest" double-counts three countries | Adopted: demoted to a sanity check, and the double count is stated |
| 3 | The reader note said 13 countries; it is 11 | Fixed |
| 4 | The reader note said the median stays the same under −0.37; it moves 10.1 → 9.7 | Fixed: the −0.37 numbers are dropped from the reader note (finding 5) |
| 5 | The reader note gave −0.37 too much standing, overstated the direction, and misdescribed the designs | Adopted: the note now says "not clearly above zero" and "one random sample … another" |
| 6 | Fixed-effect pooling and a prior too tight for a new country | Adopted: random effects and the predictive SD are added, and the (a) prior is revised to about N(−0.08, 0.17) |
| 7 | The 20% flag gives mixed surveys the full m | Adopted: stated in section 2; any future (a) would use the continuous share |
| 8 | Adjustment removes part of what the flag captures; check X025 coverage | Adopted: raw and adjusted are given as a range. X025 is 98% or more complete in the six; the UK 2022 file has none |
| 9 | Within a country, the survey shock is what absorbs the offset | Adopted: the wording is fixed |
| 10 | Wording: "differ most", 0.2–1.8, Japan's rank | Fixed |
