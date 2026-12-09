"""Build the Integrated Values Surveys (IVS) from pdt-wvs and pdt-evs, as the publishers' merge syntax does.

The merge syntax (EVS_WVS_Merge Syntax_stata.do, v4.1, 2024/09/23; in ~/pdt-wvs/data/raw) appends
the WVS trend file to the EVS trend file and recodes the missing codes -1..-5 to Stata's .a-.e.
For variables both files have, nothing else changes them. Here the codes are kept as numbers
(-1..-5), loaded with every missing type mapped back to its code, so a null is a true blank.
"""
import pandas as pd
from pdt import load

WVS = "/home/downey/pdt-wvs"
EVS = "/home/downey/pdt-evs"

# Every missing type in either repo, mapped to the publisher's code. load recodes a code only
# when all of its types are mapped (-2 is no_answer and refused; -5 is not_available and other).
MISSING = {"dk": -1, "no_answer": -2, "refused": -2, "inap": -3,
           "not_asked": -4, "not_available": -5, "other": -5}

# The last year of each wave (OWID's ivs_create_file.do, lines 155-169).
WVS_YEAR = {1: 1984, 2: 1993, 3: 1998, 4: 2004, 5: 2010, 6: 2014, 7: 2022}
EVS_YEAR = {1: 1984, 2: 1993, 3: 2004, 4: 2010, 5: 2022}


def load_ivs(variables=("F118",), wvs_extra=(), evs_extra=()):
    """The IVS rows for the variables asked, with S001, S003, S017, S025, the waves and OWID's wave year.

    Returns (frame, reports). S001 is 1 for EVS, 2 for WVS. `wave_year` follows OWID: S002VS where
    present (every WVS respondent), else S002EVS (every EVS respondent; the merge syntax drops EVS's
    s002vs, see planning/owid_reproduction.md).
    """
    base = ["S001", "S003", "S017", "S025"]
    evs = load(EVS, base + ["S002EVS", *evs_extra, *variables], missing=MISSING)
    wvs = load(WVS, base + [*wvs_extra, *variables], missing=MISSING)
    e, w = evs.data.copy(), wvs.data.copy()
    e["S002VS"] = pd.array([pd.NA] * len(e), dtype="Int64")
    w["S002EVS"] = pd.array([pd.NA] * len(w), dtype="Int64")
    d = pd.concat([e, w], ignore_index=True)            # EVS first, then WVS, as the merge syntax appends
    d["wave_year"] = d.S002VS.map(WVS_YEAR).astype("Int64")
    evs_rows = d.S002VS.isna()
    d.loc[evs_rows, "wave_year"] = d.loc[evs_rows, "S002EVS"].map(EVS_YEAR).astype("Int64")

    # The checks the spec asks for.
    assert set(d.S001.unique()) == {1, 2}, d.S001.unique()
    assert (d.S001 == 1).sum() == len(e) and (d.S001 == 2).sum() == len(w)
    assert d.S002VS.dropna().isin(WVS_YEAR).all(), "S002VS outside 1-7"
    assert d.wave_year.notna().all(), "a respondent with no wave year"
    assert (d.S017 >= 0).all() and d.S017.notna().all(), "negative or missing S017"
    assert (d.S003 > 0).all(), "a coded-missing S003"
    return d, {"evs": evs.report, "wvs": wvs.report}
