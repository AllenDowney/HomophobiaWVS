"""Our World in Data's IVS indicators, as owid/etl 59cc3b8 computes them (planning/owid_reproduction.md)."""
import numpy as np
import pandas as pd

ENTITIES = "planning/owid_entities.csv"
DROPPED = (-3, -4, -5)          # .c not applicable, .d not asked, .e other missing


def kept(x):
    """OWID's filter: keep if x >= 1 (Stata: missing sorts above numbers), then drop .c .d .e.
    Kept: 1-10, -1 (DK), -2 (no answer) and a true blank (Stata's `.`)."""
    return (x >= 1).fillna(False) | x.isin([-1, -2]).fillna(False) | x.isna()


def owid_share(d, var="F118", lo=1, hi=4):
    """100 * sum(S017 * [lo <= var <= hi]) / sum(S017) by (wave_year, S003), over kept rows, pooling
    every survey in a cell; with N (kept respondents, unweighted) and the surveys pooled."""
    k = d[kept(d[var])].copy()
    k["y"] = k[var].between(lo, hi).fillna(False).astype(float)
    k["wy"] = k.S017 * k.y
    # A survey is (S001, S025): a WVS and an EVS survey of one country and year share S025.
    k["survey"] = k.S001.astype(str) + ":" + k.S025.astype(str)
    g = k.groupby(["wave_year", "S003"])
    out = pd.DataFrame({"num": g.wy.sum(), "den": g.S017.sum(), "N": g.size(),
                        "surveys": g.survey.nunique(),
                        "sources": g.S001.agg(lambda s: "+".join(sorted({"EVS" if v == 1 else "WVS" for v in s})))})
    out["share"] = 100 * out.num / out.den.replace(0, np.nan)
    out = out.reset_index().rename(columns={"wave_year": "year"})
    return out.drop(columns=["num", "den"])


def finish(cells):
    """OWID's garden step: zero shares become null and are dropped; S003 becomes OWID's entity."""
    cells = cells[cells.share.notna() & (cells.share != 0)].copy()
    ent = pd.read_csv(ENTITIES, keep_default_na=False)[["S003", "owid_entity"]]
    cells = cells.merge(ent, on="S003", how="left")
    assert cells.owid_entity.ne("").all() and cells.owid_entity.notna().all(), "an S003 code with no entity"
    return cells.rename(columns={"owid_entity": "entity"})


def compare(ours, owid, col="never_just_agg_homosexuality", tol=1.0, min_n=500, equal=1e-3):
    """Join with OWID's published values on (entity, year) and apply the stopping rule."""
    o = owid[["entity", "year", col]].rename(columns={col: "owid"})
    m = ours.merge(o, on=["entity", "year"], how="outer", indicator=True)
    m["side"] = m._merge.map({"both": "both", "left_only": "ours only", "right_only": "OWID only"})
    m["diff"] = m.share - m.owid
    m["equal"] = m["diff"].abs() <= equal
    m["passes"] = (m.side == "both") & ((m["diff"].abs() <= tol) | (m.N <= min_n))
    return m.drop(columns="_merge").sort_values(["entity", "year"]).reset_index(drop=True)
