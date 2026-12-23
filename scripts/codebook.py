"""The codebook of the estimates dataset: every column of every table (planning/estimates_v01.md, section 6 check 8).

Each entry: type (string, integer, number, boolean-as-0/1 integer), unit, range or values, definition, source.
scripts/build_estimates.py writes it to estimates/codebook.yaml; scripts/check_estimates.py checks the tables against it.
"""

TIME = "per-country time fits, data/models/time_<Country>.nc (ivs/models/time.py; the fits behind post 1)"
APC = "production APC fit on interview dates, data/models/APC_real_t4000_ss0_dated.nc (ivs/models/binary.py)"
HIER = "hierarchical time fit, data/models/time_hier.nc (ivs/models/time_hier.py)"
CELLS = "survey cells, data/cells_time.parquet (scripts/make_time_cells.py)"
DRIFT = "ivs/drift.py (purple), from the production APC fit"
PCT = {"type": "number", "unit": "percent", "range": [0, 100]}
COH = "ivs/cohorts.py, from the production APC fit on interview dates, data/models/APC_real_t4000_ss0_dated.nc"
RESP = "the respondent data via ivs/build.py and ivs/explore.py analysis_frame()"
MODE_NOTE = ("as surveyed: in the 11 countries whose surveys switched to web or mail for good (Australia, Canada, Denmark, Finland, "
             "Iceland, Japan, the Netherlands, New Zealand, Switzerland, the United Kingdom and the United States) the mode term "
             "ramps in linearly between the last interviewer survey and the first self-administered one, so the change includes "
             "the switch to web or mail")
BIRTH = ("respondents with a valid answer (1-10) born in the decade, counted by single birth year (the recorded birth year, "
         "else interview year - age - 0.5), summed over the country's surveys whose main interview year is that year")


def col(type_, unit, definition, source="", range_=None, values=None, nullable=False):
    e = {"type": type_, "unit": unit, "definition": definition}
    if source:
        e["source"] = source
    if range_ is not None:
        e["range"] = range_
    if values is not None:
        e["values"] = values
    if nullable:
        e["nullable"] = True
    return e


def triple(name, unit, what, source, range_=None, nullable=False, type_="number"):
    """name_med, name_lo90, name_hi90."""
    return {f"{name}_{s}": col(type_, unit, f"{what}: {lab}", source, range_, nullable=nullable)
            for s, lab in (("med", "posterior median"), ("lo90", "lower end of the 90% interval (5th percentile)"),
                           ("hi90", "upper end of the 90% interval (95th percentile)"))}


KEYS = {
    "iso3": col("string", "", "ISO 3166-1 alpha-3 code, from WPP 2024's ISO3_code joined on the ISO numeric code (S003 = WPP LocID)", "UN WPP 2024"),
    "owid_entity": col("string", "", "Our World in Data's entity name for the country", "planning/owid_entities.csv"),
    "country": col("string", "", "display name used in this project", "planning/coverage_countries.csv"),
}

CODEBOOK = {
    "trend": {
        **KEYS,
        "year": col("integer", "calendar year", "year of fieldwork (S020); one row per year from the country's first to last survey", CELLS, [1981, 2023]),
        **triple("accept", "percent", "percent accepting (5-10 on the 1-10 scale, among valid answers) at the program-neutral level, midway between WVS and EVS", TIME, [0, 100]),
        **triple("accept_surveyed", "percent", "percent accepting at the country's own program level (program_level), as post 1 draws it", TIME, [0, 100]),
        "program_level": col("string", "", "the level accept_surveyed is drawn at: WVS or EVS where one program surveyed the country, both (midway) where both did", CELLS, values=["WVS", "EVS", "both"]),
        **triple("slope", "points per decade", "local change of the neutral curve: 10 x (A(year+1) - A(year-1)) / 2, one-sided at the ends", TIME, [-100, 100]),
        "nearest_survey_years": col("integer", "years", "years to the nearest survey of the country", CELLS, [0, 42]),
        "surveys_in_year": col("integer", "count", "surveys of the country fielded that year", CELLS, [0, 3]),
        "near_turn": col("integer", "0/1", "1 where the curve turns sharply at or near this year, so the 90% band is too narrow there (plan section 3.9); NA where the span is under 6 years", TIME + "; threshold from data/models/time_Synthetic10.nc", [0, 1], nullable=True),
    },
    "countries": {
        **KEYS,
        "region": col("string", "", "the country's group, as in who_changed.csv's regional rows and the project's first post: post-communist countries (China excepted) and the Caucasus first; then by OWID region, Europe and Oceania, North and South America, and the rest (ivs/drift.py region4())", "planning/coverage_countries.csv (OWID region) and ivs/models/cells.py POST_COMMUNIST", values=["Western Europe and Oceania", "Post-communist Europe and the Caucasus", "The Americas", "Asia and Africa"]),
        "first_year": col("integer", "calendar year", "first survey year", CELLS, [1981, 2023]),
        "last_year": col("integer", "calendar year", "last survey year", CELLS, [1981, 2023]),
        "surveys": col("integer", "count", "surveys used", CELLS, [1, 20]),
        "surveys_wvs": col("integer", "count", "WVS surveys used", CELLS, [0, 20]),
        "surveys_evs": col("integer", "count", "EVS surveys used", CELLS, [0, 20]),
        "program_level": col("string", "", "WVS, EVS or both: which programs surveyed the country", CELLS, values=["WVS", "EVS", "both"]),
        "programs_overlap": col("string", "", "one_program: only WVS or only EVS surveyed the country; close: some WVS and some EVS survey were close in time, meaning their S020 years differ by 0 or 1 (the rule of the close-overlap offset estimate); interleaved: both programs, none close in time, but their surveys alternate in time; sequential: both programs, none close in time, and every survey of one program precedes every survey of the other, so the program offset can't be told from the trend and rests on its prior; since 0.2 these countries are refitted with N(0.35, 0.34) on the 1-4 side (trend_fit time_wide)", CELLS, values=["one_program", "close", "interleaved", "sequential"]),
        "trend_fit": col("string", "", "which per-country time fit the country's rows use: time, post 1's fit (h ~ N(0.35, 0.15)), or time_wide, a refit with h ~ N(0.35, 0.34) for the five countries whose programs_overlap is sequential (estimates 0.2; planning/estimates_v01.md section 11)", TIME, values=["time", "time_wide"]),
        **triple("change_pts", "percentage points", "change in percent accepting from the first to the last survey year, program-neutral", TIME, [-100, 100]),
        **triple("change_per_decade", "points per decade", "change_pts x 10 / span", TIME, [-100, 100]),
        **triple("change_per_decade_surveyed", "points per decade", "the same at the country's own program level, as post 1 reports it (from the trend_fit fit, so it differs from post 1 for the time_wide countries)", TIME, [-100, 100]),
        "change_direction": col("string", "", "rise if the 90% interval of change_pts is above 0, fall if below, else unclear", TIME, values=["rise", "fall", "unclear"]),
        **triple("gap_young_old", "percentage points", "percent accepting at 18-29 minus 70+ in the latest survey (the larger if two share the year), with Newcombe's hybrid score 90% interval on the Kish n (an interval, not posterior quantiles; _med is the point estimate); NA where either band has fewer than 30 respondents", "data/cells_binary.parquet", [-100, 100], nullable=True),
        "gap_survey": col("string", "", "the survey the gap comes from (program:S025)", "data/cells_binary.parquet"),
        "gap_note": col("string", "", "why the gap is NA, if it is; empty otherwise", "", nullable=True),
        **triple("age_gradient", "logit per decade of age", "-g_c: change in the log-odds of accepting per decade of age, over all surveys (negative: older people less accepting); the sweep splits it between aging and cohort", APC, [-2, 2]),
        "who_changed_level": col("string", "", "the finest level at which who_changed.csv is published (plan section 5); pending until ivs/drift.py lands", DRIFT, values=["country", "region", "equal_country_mean", "pending"]),
        "drift_level": col("string", "", "the finest level at which drift.csv is published (plan section 5); pending until ivs/drift.py lands", DRIFT, values=["country", "region", "equal_country_mean", "pending"]),
        "within_cohort_level": col("string", "", "the finest level at which within_cohort.csv is published, from the synthetic checks of planning/period_cohort.md section 10 (0.3.0)", "data/models/trajectory_checks.json", values=["country", "region", "equal_country_mean"]),
        "latest_selfadm": col("integer", "0/1", "1 if the latest survey was self-administered (20% or more by web or mail)", CELLS, [0, 1]),
        "sharp_turn": col("integer", "0/1", "1 if any year of the country's trend has near_turn", TIME, [0, 1], nullable=True),
        "late_dip": col("integer", "0/1", "1 where the curve's end rests on a single survey that dips (post 1, 'The latest surveys')", "data/models/late_dips.json (scripts/late_dips.py)", [0, 1]),
        "documented_flags": col("integer", "count", "rows of survey_flags.csv with flag_kind documented", "survey_flags.csv", [0, 20]),
        "model_flags": col("integer", "count", "rows of survey_flags.csv with flag_kind model", "survey_flags.csv", [0, 20]),
        "notes": col("string", "", "short fixed text where needed; empty otherwise", "", nullable=True),
    },
    "surveys": {
        **KEYS,
        "survey": col("string", "", "program:S025, every survey of the country in the WVS and EVS trend files", "the respondent data via ivs/build.py"),
        "program": col("string", "", "WVS or EVS", "", values=["WVS", "EVS"]),
        "year": col("integer", "calendar year", "the survey's year (S020), where trend.csv places it", "", [1981, 2023]),
        "used": col("integer", "0/1", "1 if the survey is in the fits", CELLS, [0, 1]),
        "not_used_reason": col("string", "", "odd_scale: the item was asked or coded on fewer than ten points (issue 4); not_asked: F118 has no answers in the survey; empty if used", "", values=["odd_scale", "not_asked"], nullable=True),
        "mode_code": col("integer", "code", "the survey's most common interview mode, as the publisher codes it (mode variable; 1 and 2 face to face, 3 mail, 4 web, 6 face to face in WVS waves 1-6, 7 other self-administered); NA if not recorded", "the respondent data via ivs/build.py", [0, 20], nullable=True),
        "selfadm": col("integer", "0/1", "1 if 20% or more of respondents answered by web or mail (codes 3, 4 or 7)", "the respondent data via ivs/build.py", [0, 1]),
        "respondents": col("integer", "count", "respondents with a valid answer (1-10), after the duplicate-case rule (S036)", "the respondent data via ivs/build.py", [0, 100000]),
        "accept_pct": col("number", "percent", "weighted percent accepting (5-10 among valid answers), S017 weights, Sweden 1996 corrected; NA under 30 respondents and for the odd-scale surveys, whose scale isn't comparable", "the respondent data via ivs/build.py", [0, 100], nullable=True),
        "accept_lo90": col("number", "percent", "Wilson 90% interval, lower end, on the Kish effective n (no design effect)", "", [0, 100], nullable=True),
        "accept_hi90": col("number", "percent", "Wilson 90% interval, upper end", "", [0, 100], nullable=True),
        "n_eff": col("number", "count", "Kish effective sample size of the valid answers", "", [0, 100000], nullable=True),
        "dk_pct": col("number", "percent", "weighted percent answering DK or giving no answer, among those asked (valid + DK + no answer); NA under 30", "the respondent data via ivs/build.py", [0, 100], nullable=True),
    },
    "calibration": {
        "quantity": col("string", "", "the constant's name; the within_cohort_* rows (0.3.0) are the synthetic checks of planning/period_cohort.md section 10, as the range over five scenarios with one seed each", "", values=[
            "sharp_turn_band_coverage", "sharp_turn_factor", "sharp_turn_threshold",
            "within_cohort_line_coverage_min", "within_cohort_line_coverage_max", "within_cohort_line_rmse_min", "within_cohort_line_rmse_max",
            "within_cohort_country_coverage_min", "within_cohort_country_coverage_max", "within_cohort_country_rmse_min", "within_cohort_country_rmse_max",
            "within_cohort_country_slope_min", "within_cohort_country_slope_max", "within_cohort_country_wrong_sign_max",
            "within_cohort_country_false_claim_s2", "within_cohort_group_coverage", "within_cohort_group_rmse"]),
        "value": col("number", "see unit", "its value", "", [0, 100]),
        "unit": col("string", "", "the value's unit", ""),
        "source": col("string", "", "where it comes from", ""),
        "note": col("string", "", "what it means", ""),
    },
    "age_latest": {
        **KEYS,
        "survey": col("string", "", "the latest survey (program:S025), the larger if two share the year", "data/cells_binary.parquet"),
        "program": col("string", "", "WVS or EVS", "data/cells_binary.parquet", values=["WVS", "EVS"]),
        "year": col("integer", "calendar year", "the survey's year (S020)", "data/cells_binary.parquet", [1981, 2023]),
        "age_band": col("string", "", "age band; 18-29 includes the few 15-17-year-olds", "data/cells_binary.parquet", values=["18-29", "30-39", "40-49", "50-59", "60-69", "70+"]),
        "accept_pct": col("number", "percent", "weighted percent accepting (5-10 among valid answers), S017 weights", "data/cells_binary.parquet", [0, 100]),
        "accept_lo90": col("number", "percent", "Wilson 90% interval, lower end, on the Kish effective n (no design effect)", "data/cells_binary.parquet", [0, 100]),
        "accept_hi90": col("number", "percent", "Wilson 90% interval, upper end", "data/cells_binary.parquet", [0, 100]),
        "respondents": col("integer", "count", "respondents with a valid answer in the band; bands under 30 are omitted", "data/cells_binary.parquet", [30, 100000]),
        "n_eff": col("number", "count", "Kish effective sample size of the band", "data/cells_binary.parquet", [0, 100000]),
    },
    "offsets": {
        "offset": col("string", "", "program_evs_minus_wvs: how much more accepting an EVS survey reads than a WVS one of the same country and year; program_sigma_h: its between-country spread; mode_selfadm: self-administered minus interviewer", "", values=["program_evs_minus_wvs", "program_sigma_h", "mode_selfadm"]),
        "scope": col("string", "", "all_55 (a parameter common to the 55) or an iso3 code", ""),
        "method": col("string", "", "where the estimate comes from", "see the note and planning/estimates_v01.md section 3.6"),
        "estimate": col("number", "logit", "posterior median, or the point estimate for the non-Bayesian rows", "", [-3, 3]),
        "lo90": col("number", "logit", "90% interval, lower end (posterior, or estimate - 1.645 se)", "", [-3, 3]),
        "hi90": col("number", "logit", "90% interval, upper end", "", [-3, 3]),
        "se": col("number", "logit", "standard error where the source gives one", "", [0, 3], nullable=True),
        "unit": col("string", "", "logit_accepting: the log-odds of answering 5-10, positive = reads more accepting", "", values=["logit_accepting"]),
        "note": col("string", "", "the estimate's caveat; empty where none", "", nullable=True),
    },
    "survey_flags": {
        **KEYS,
        "survey": col("string", "", "program:S025", ""),
        "program": col("string", "", "WVS or EVS", "", values=["WVS", "EVS"]),
        "year": col("integer", "calendar year", "the survey's year (S020)", "", [1981, 2023]),
        "flag_kind": col("string", "", "documented (from an issue, a pdt note or the publisher) or model (from the hierarchical fit); never both in one row", "", values=["documented", "model"]),
        "flag": col("string", "", "what kind of flag", "", values=["reversed_coding", "battery_reads_low", "distribution_unusual", "date_conflict", "odd_scale", "self_administered", "survey_shock"]),
        "description": col("string", "", "what the flag says", ""),
        "source": col("string", "", "the evidence: an issue in planning/issues.md, a pdt-wvs or pdt-evs commit, or the fit", ""),
        "used": col("integer", "0/1", "1 if the survey is in the fits", CELLS, [0, 1]),
        **triple("eps_hier", "logit", "the survey's shock in the hierarchical time fit, on the accepting side (positive: reads more accepting than its country's curve)", HIER, [-5, 5], nullable=True),
        "p_exceed": col("number", "probability", "posterior probability that |eps| > 2 sigma_surv in the hierarchical fit; a model flag where it is 0.9 or more", HIER, [0, 1], nullable=True),
        **triple("eps_country", "logit", "the survey's shock in the per-country time fit, accepting side; published without a flag", TIME, [-5, 5], nullable=True),
    },
    "owid_years": {
        **KEYS,
        "year": col("integer", "calendar year", "OWID's year: the last year of the survey's wave (1984, 1993, 1998, 2004, 2010, 2014, 2022)", "OWID's ivs_create_file.do", [1984, 2022]),
        "surveys": col("string", "", "the surveys OWID pools in the cell (program:S025, space-separated)", "the respondent data via ivs/build.py"),
        "fieldwork_years": col("string", "", "their S020 years, in the same order", "the respondent data via ivs/build.py"),
        "owid_reject_pct": col("number", "percent", "OWID's published never_just_agg_homosexuality: percent answering 1-4, with DK and no answer in the denominator", "data/owid_never_just_agg_homosexuality.csv (OWID, CC BY 4.0)", [0, 100]),
        "owid_complement_pct": col("number", "percent", "100 - owid_reject_pct", "", [0, 100]),
        "raw_published_pct": col("number", "percent", "our weighted percent accepting among valid answers (DK left out), same pooled surveys, published coding; the step from owid_complement_pct is the DK convention", "the respondent data via ivs/build.py (corrected=False)", [0, 100]),
        "raw_corrected_pct": col("number", "percent", "the same with Sweden 1996's reversed coding corrected; the step is the correction", "the respondent data via ivs/build.py", [0, 100]),
        "trend_surveyed_pct": col("number", "percent", "our trend at each pooled survey's fieldwork year and program, weighted by the survey's summed S017 as OWID pools; the step from raw_corrected_pct is the smoothing", TIME, [0, 100], nullable=True),
        **triple("trend_pct", "percent", "the same at the program-neutral level; the step is the program offset", TIME, [0, 100], nullable=True),
    },
    "owid_ready": {
        "entity": col("string", "", "OWID's entity name", "planning/owid_entities.csv"),
        "year": col("integer", "calendar year", "OWID's wave-end year", "", [1984, 2022]),
        "accept_pct_trend": col("number", "percent", "our program-neutral trend in percent accepting (5-10 among valid answers) at the cell's surveys' fieldwork years (= owid_years.trend_pct_med)", TIME, [0, 100]),
    },
    "gai_comparison": {
        **KEYS,
        "gai_country": col("string", "", "the country's name in the GAI 2021 report's Table A.2, for joining (Czech Republic, Great Britain where ours differ)", "Flores (2021), Table A.2"),
        "gai_edition": col("string", "", "the Global Acceptance Index edition the period matches: Flores (2021), Social Acceptance of LGBTI People in 175 Countries and Locations, 1981 to 2020, Williams Institute", "", values=["2021"]),
        "gai_table": col("string", "", "the table whose period this matches (2017-2020 averages, 0-10); no GAI values are copied", "", values=["A.2"]),
        "gai_period": col("string", "", "the period", "", values=["2017-2020"]),
        "years_in_period": col("integer", "count", "years of 2017-2020 inside the country's span", TIME, [0, 4]),
        **triple("accept_period_mean", "percent", "our program-neutral trend averaged over those years; NA if none", TIME, [0, 100], nullable=True),
    },
    "who_changed": {
        "scope": col("string", "", "equal_country_mean_55, an iso3 code, or a region (post 1's four groups)", DRIFT),
        "level": col("string", "", "equal_country_mean_55, country or region", DRIFT, values=["equal_country_mean_55", "country", "region"]),
        "n_countries": col("integer", "count", "countries averaged in the row (1 for a country row)", DRIFT, [1, 55]),
        "f": col("number", "fraction", "the aging fraction of the age gap, common to all countries", DRIFT, [0, 1]),
        "interval": col("string", "", "model, or clustered (Bayesian bootstrap over countries)", DRIFT, values=["model", "clustered"]),
        "fit": col("string", "", "dated: the production APC fit on interview dates (the main rows); survey_year: the APC fit on survey years (S020 cells, APC_real_t4000_ss0); survey_year_dk: the same with DK and no answer counted as accepting (APC_real_t4000_ss0_dk), the DK sensitivity. The sensitivity fits have equal_country_mean_55 rows only", DRIFT, values=["dated", "survey_year", "survey_year_dk"]),
        **triple("period_per_decade", "logit per decade", "within-cohort ('everyone changing') change, accepting side", DRIFT, [-5, 5]),
        **triple("cohort_per_decade", "logit per decade", "replacement ('generations replacing each other') change, accepting side", DRIFT, [-5, 5]),
        **triple("total_per_decade", "logit per decade", "period + cohort, accepting side", DRIFT, [-5, 5]),
        **triple("cohort_share", "fraction", "cohort / total; NA unless share_published", DRIFT, [-5, 5], nullable=True),
        "share_published": col("boolean", "", "True where the total's 90% interval excludes 0 and its CV (sd / |median| over draws) is at most 0.25", DRIFT),
    },
    "within_cohort": {
        "scope": col("string", "", "equal_country_mean_55, a region (the four groups of who_changed.csv), or an iso3 code", COH),
        "level": col("string", "", "equal_country_mean_55, region or country", COH, values=["equal_country_mean_55", "region", "country"]),
        "n_countries": col("integer", "count", "countries averaged in the row (1 for a country row)", COH, [1, 55]),
        "n_trajectories": col("integer", "count", "birth-decade lines averaged: a country's lines, or all the lines of the countries in the row", COH, [1, 500]),
        **triple("change_per_decade_pts", "points per decade", "within-cohort change: for each line (one birth decade, 1920s-1980s, in one country) the change in percent accepting from its first marker to its last, per decade; a country's value is the mean over its lines, equal weight, per draw, and a group's the mean over its countries' values; program-neutral; mode " + MODE_NOTE + "; it doesn't depend on the aging fraction f", COH, [-100, 100]),
        **triple("change_per_decade_pts_excl_mode", "points per decade", "the same without the mode term (interviewer level throughout); equal to change_per_decade_pts outside the 11 mode-switch countries", COH, [-100, 100]),
        "change_direction": col("string", "", "country rows: rise if the 90% interval of change_per_decade_pts is above 0, fall if below, else unclear; NA in pooled rows", COH, values=["rise", "fall", "unclear"], nullable=True),
        "change_stated": col("integer", "0/1", "0 for the five countries whose programs_overlap is sequential: the change crosses the switch of program, which the model can't yet tell apart from change within generations, so no change is stated for them; 1 otherwise", COH, [0, 1]),
    },
    "cohorts": {
        **KEYS,
        "birth_decade": col("integer", "calendar year", "first birth year of the decade (1920 = born 1920-1929); the 1990s aren't shown", COH, [1920, 1980]),
        "year": col("integer", "calendar year", "every year from the line's first marker to its last; a year is shown for a decade only if all ten birth years are aged 18-85 in it (age = year - birth year - 0.5)", COH, [1981, 2023]),
        **triple("accept", "percent", "percent accepting (5-10) among people born in the decade, the mean over its ten birth years of the fit's surface at that year: program-neutral, no survey shock, mode " + MODE_NOTE, COH, [0, 100]),
        "marker": col("integer", "0/1", "1 at a survey year with 30 or more " + BIRTH + "; a line is shown only with two or more markers at least 8 years apart", RESP + "; ivs/cohorts.py", [0, 1]),
        "respondents": col("integer", "count", BIRTH + "; given at markers only, so never under 30; NA in other years", RESP, [30, 100000], nullable=True),
    },
    "two_models": {
        **KEYS,
        "year": col("integer", "calendar year", "the survey's year (the interview year with the most respondents)", COH, [1981, 2023]),
        "survey": col("string", "", "program:S025", COH),
        "apc_accept_med": col("number", "percent", "the production APC fit's percent accepting at the survey's own age mix and year, program-neutral (posterior median)", COH, [0, 100]),
        "trend_accept_med": col("number", "percent", "trend.csv's accept_med for the country and year", "trend.csv", [0, 100]),
        "diff_pts": col("number", "percentage points", "apc_accept_med - trend_accept_med; the site's two-models note quotes it", COH, [-100, 100]),
        "reason": col("string", "", "why the survey gets the note: late_dip (the latest survey of a country whose curve ends on a single survey that dips), outside_trend_band (the APC level falls outside trend.csv's 90% interval), or both, separated by '; '", COH, values=["late_dip", "outside_trend_band", "late_dip; outside_trend_band"]),
    },
    "period_turn": {
        "quantity": col("string", "", "slope: the common period curve's average slope over a segment; bend: the change of slope at a knot (next segment minus previous); largest_bend: the largest change of slope on the knot grid (slope over the next 8 years minus the previous 8, at every year)", "data/models/turning_points_APC_real_t4000_ss0_dated.json (scripts/turning_points.py)", values=["slope", "bend", "largest_bend"]),
        "year_start": col("integer", "calendar year", "segment start, or the knot", "", [1981, 2023]),
        "year_end": col("integer", "calendar year", "segment end, or the knot", "", [1981, 2023]),
        **triple("per_decade", "logit per decade", "on the log-odds of accepting, common to all countries (the fit's period curve T); positive slopes: acceptance rising; negative bends: change slowed. Segments 1990-98, 1998-2007 and 2007-18 were chosen after seeing the data; the knot grid checks them (planning/model_plan.md section 11.3)", APC, [-5, 5]),
        "fit": col("string", "", "the fit", APC),
        "note": col("string", "", "what the row is", ""),
    },
    "survey_details": {
        **KEYS,
        "survey": col("string", "", "program:S025, the surveys used in the fits (surveys.csv used = 1)", RESP),
        "program": col("string", "", "WVS or EVS", "", values=["WVS", "EVS"]),
        "year": col("integer", "calendar year", "the survey's year (S020)", CELLS, [1981, 2023]),
        "respondents": col("integer", "count", "respondents with a valid answer (1-10), after the duplicate-case rule; equals surveys.csv", RESP, [0, 100000]),
        "high_pct": col("number", "percent", "weighted percent answering 7-10 among valid answers, S017 weights, Sweden 1996 corrected; NA under 30 respondents. Accepting (5-10) is a low bar: 5 and 6 are the middle of the scale", RESP, [0, 100], nullable=True),
        "age_gradient_respondents": col("integer", "count", "respondents aged 18-79 with a valid answer", RESP, [0, 100000]),
        "age_gradient_pts_per_10y": col("number", "points per 10 years of age", "change in percent accepting (5-10) per 10 years of age, from a weighted linear fit within the survey over ages 18-79 (post 1; scripts/age_gradient_count.py); negative: older respondents less accepting; NA where fewer than 100 such respondents (surveys that record no ages)", RESP, [-100, 100], nullable=True),
    },
    "drift": {
        "scope": col("string", "", "equal_country_mean_base2017on, an iso3 code, or a region", DRIFT),
        "level": col("string", "", "equal_country_mean, country or region", DRIFT, values=["equal_country_mean", "country", "region"]),
        "n_countries": col("integer", "count", "countries averaged in the row", DRIFT, [1, 55]),
        "variant": col("string", "", "main; cohort_frozen_1985 (cohort terms after 1985 held at 1985); dk_bound (from the DK fit, APC_real_t4000_ss0_dk, on S020 cells)", DRIFT, values=["main", "cohort_frozen_1985", "dk_bound"]),
        "f": col("number", "fraction", "the aging fraction of the age gap, common to all countries", DRIFT, [0, 1]),
        "base_year": col("integer", "calendar year", "the country's latest survey year; NA in pooled rows", DRIFT, [1981, 2023], nullable=True),
        "base_year_min": col("integer", "calendar year", "the earliest base year averaged", DRIFT, [1981, 2023]),
        "base_year_max": col("integer", "calendar year", "the latest base year averaged", DRIFT, [1981, 2023]),
        "horizon": col("integer", "years", "years after the base year", DRIFT, [10, 30]),
        "end_year": col("integer", "calendar year", "base_year + horizon; NA in pooled rows", DRIFT, [1990, 2060], nullable=True),
        "base_level": col("number", "percent", "percent accepting at the base year, program-neutral, WPP-weighted over ages 18-89", DRIFT, [0, 100]),
        **triple("replacement_only_change_pts", "percentage points", "change in percent accepting if no cohort changed its views and the population aged as WPP 2024 projects; a counterfactual, not a forecast; positive = more accepting", DRIFT, [-100, 100]),
        "linear_only_change_pts_med": col("number", "percentage points", "the same with every curvature term (A_curv, B_curv, C, K) set to zero; a diagnostic, not a result", DRIFT, [-100, 100]),
    },
}


# ---------------------------------------------------------------- estimates 0.4.0: the 23 countries outside the 55
# Separate tables, so that no consumer of the 55's tables gets them without asking (planning/coverage_options.md,
# "Estimates 0.4.0 (build)"). Shared columns keep their names and meanings.
import copy

MORE_CELLS = "survey cells of the 23, data/cells_time_more.parquet (scripts/make_more_cells.py)"
MORE_TIME = ("per-country time fits of the 17, data/models/time_<Country>.nc, or time_<Country>_wide.nc for the four "
             "whose programs are sequential (ivs/models/time.py, at the 55's settings)")
OPTION_B = ("the two-survey change (planning/coverage_options.md, option b): each survey's log-odds level is logit p minus a "
            "Normal sampling error on the Kish n, minus a Student-t (4) shock with scale drawn from the hierarchical time "
            "fit's sigma_surv, minus h x (evs - 1/2) with h ~ N(0.35, 0.34); 4000 draws")


def _more(name, source_map):
    t = copy.deepcopy(CODEBOOK[name])
    for e in t.values():
        if e.get("source") in source_map:
            e["source"] = source_map[e["source"]]
    return t


_SRC = {TIME: MORE_TIME, CELLS: MORE_CELLS, "data/cells_binary.parquet": "data/cells_binary_more.parquet (scripts/make_more_cells.py)"}
_c = _more("countries", _SRC)
_shared = [k for k in _c if k not in ("region", "age_gradient_med", "age_gradient_lo90", "age_gradient_hi90", "who_changed_level",
                                      "drift_level", "within_cohort_level", "late_dip", "documented_flags", "model_flags")]
COUNTRIES_MORE = {k: _c[k] for k in list(KEYS)}
COUNTRIES_MORE["coverage"] = col("string", "", "trend: three or more surveys over ten or more years, with a curve from the per-country time model (trend_more.csv); two_survey: two surveys ten or more years apart, with a point-to-point change", MORE_CELLS, values=["trend", "two_survey"])
for k in _shared:
    if k not in KEYS:
        COUNTRIES_MORE[k] = _c[k]
COUNTRIES_MORE["trend_fit"] = col("string", "", "time: the per-country time fit (h ~ N(0.35, 0.15)); time_wide: the same with h ~ N(0.35, 0.34), for the countries whose programs_overlap is sequential; empty for the two_survey countries", MORE_TIME, values=["time", "time_wide"], nullable=True)
for k in ("change_pts", "change_per_decade", "change_per_decade_surveyed"):
    for s in ("med", "lo90", "hi90"):
        COUNTRIES_MORE[f"{k}_{s}"]["source"] = MORE_TIME + "; for the two_survey countries, " + OPTION_B
COUNTRIES_MORE["change_pts_med"]["definition"] = ("change in percent accepting from the first to the last survey year, program-neutral: posterior median for the trend countries; for the two_survey countries, the median of option b's draws between the two surveys")
COUNTRIES_MORE["change_direction"]["source"] = MORE_TIME + "; or option b"
COUNTRIES_MORE["sharp_turn"]["definition"] = "1 if any year of the country's trend has near_turn; NA for the two_survey countries, which have no curve"
COUNTRIES_MORE["latest_year"] = col("integer", "calendar year", "the last survey year (equals last_year)", MORE_CELLS, [1981, 2023])
COUNTRIES_MORE.update(triple("latest_accept", "percent", "percent accepting in the latest year: for the trend countries the program-neutral curve in last_year (as trend_more.csv; posterior quantiles); for the two_survey countries the latest survey's share as surveyed, with its Wilson 90% interval on the Kish n (as surveys_more.csv)", MORE_TIME + "; or the respondent data via ivs/build.py", [0, 100]))
COUNTRIES_MORE["latest_basis"] = col("string", "", "curve: latest_accept is the program-neutral curve; survey: it is the latest survey's share as surveyed", "", values=["curve", "survey"])
for g in ("gap_young_old_med", "gap_young_old_lo90", "gap_young_old_hi90", "gap_survey"):
    COUNTRIES_MORE[g]["source"] = "data/cells_binary_more.parquet (scripts/make_more_cells.py)"
_order = list(KEYS) + ["coverage", "first_year", "last_year", "surveys", "surveys_wvs", "surveys_evs", "program_level", "programs_overlap", "trend_fit",
                       *[f"{n}_{s}" for n in ("change_pts", "change_per_decade", "change_per_decade_surveyed") for s in ("med", "lo90", "hi90")],
                       "change_direction", "latest_year", "latest_accept_med", "latest_accept_lo90", "latest_accept_hi90", "latest_basis",
                       "gap_young_old_med", "gap_young_old_lo90", "gap_young_old_hi90", "gap_survey", "gap_note", "latest_selfadm", "sharp_turn", "notes"]
assert set(_order) == set(COUNTRIES_MORE), set(_order) ^ set(COUNTRIES_MORE)
COUNTRIES_MORE = {k: COUNTRIES_MORE[k] for k in _order}
COUNTRIES_MORE_ORDER = _order

CODEBOOK["countries_more"] = COUNTRIES_MORE
CODEBOOK["trend_more"] = _more("trend", _SRC)
CODEBOOK["surveys_more"] = _more("surveys", _SRC)
CODEBOOK["surveys_more"]["survey"]["definition"] = "program:S025, every survey of the 23 countries in the WVS and EVS trend files"
CODEBOOK["surveys_more"]["used"]["definition"] = "1 if the survey is used: in the trend countries' fits, or one of the two surveys of a two_survey country"
CODEBOOK["surveys_more"]["accept_pct"]["definition"] = "weighted percent accepting (5-10 among valid answers), S017 weights; NA under 30 respondents and for the odd-scale surveys, whose scale isn't comparable. A share of 0 is published as 0, with its Wilson interval"
CODEBOOK["age_latest_more"] = _more("age_latest", _SRC)
CODEBOOK["calibration"]["quantity"]["values"] += [f"short_series_{q}_{m}" for q in ("change_coverage", "slope", "false_claims", "wrong_sign", "curve_coverage", "two_survey_coverage") for m in ("min", "max")]
CODEBOOK["calibration"]["quantity"]["definition"] += "; the short_series_* rows (0.4.0) are the short-series check of the time model and of the two-survey change (planning/coverage_options.md, 'Short-series check (results)'), as the range over the four span cells"
