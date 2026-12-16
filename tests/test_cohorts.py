"""Tests for ivs/cohorts.py and the helpers of scripts/check_trajectories.py, on toy inputs (no data files).

    python tests/test_cohorts.py        # or pytest, where installed
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))
from ivs import cohorts as co
from ivs.models.cells import YEAR0, COH0, COH1


def toy_arrays(S=50, nC=2, dated=True, seed=0):
    rng = np.random.default_rng(seed)
    NT, NB = 2023 - YEAR0 + 1, COH1 - COH0 + 1
    return {"alpha": rng.normal(size=(S, nC)), "P": rng.normal(size=(S, nC, NT)), "g": rng.normal(0.3, 0.1, (S, nC)),
            "A": rng.normal(0, 0.05, (S, 6)), "B": rng.normal(0, 0.05, (S, nC, 6)), "C": rng.normal(0, 0.1, (S, NB)),
            "K": rng.normal(0, 0.05, (S, 1, NB)), "long_series": [1], "h": rng.normal(0.2, 0.05, S),
            "sigma_h": np.abs(rng.normal(0.3, 0.05, S)), "m": rng.normal(-0.3, 0.1, S), "u": np.zeros((S, nC)),
            "mids": np.array([24.0, 35, 45, 55, 65, 76]), "S": S, "nC": nC, "dated": dated,
            "country": {0: "A", 1: "B"}}


def test_qualifies_age_rule():
    # all ten birth years 18-85 (age t - b - 0.5): 1980s from 2008, 1920s until 2005
    assert co.qualifies(1980, 2008) and not co.qualifies(1980, 2007)
    assert co.qualifies(1920, 2005) and not co.qualifies(1920, 2006)


def test_reallocation_equals_direct():
    """T6 in miniature: the surface doesn't depend on f."""
    for dated in (True, False):
        a = toy_arrays(dated=dated)
        neut = 0.5 * (a["h"][:, None] + a["u"])
        for ci in (0, 1):
            b = np.arange(1950, 1960)
            e0 = co.direct_eta(a, ci, 2010, b, neut, 0.4)
            for f in (0.0, 0.3, 1.0):
                assert np.abs(co.reallocated_eta(a, ci, 2010, b, neut, 0.4, f) - e0).max() < 1e-9


def test_level_is_mean_percent():
    eta = np.array([[0.0, np.log(3.0)]])          # 1-4 shares 0.5 and 0.75
    assert np.allclose(co.level(eta), [100 * (0.5 + 0.25) / 2])


def surveys_frame(rows):
    return pd.DataFrame(rows, columns=["survey", "ci", "country", "program", "selfadm", "year"])


def test_mode_weights_ramp_and_exclusion():
    sv = surveys_frame([("a1", 0, "A", "WVS", 0, 2000), ("a2", 0, "A", "WVS", 0, 2010), ("a3", 0, "A", "WVS", 1, 2018),
                        ("b1", 1, "B", "EVS", 1, 2009), ("b2", 1, "B", "EVS", 0, 2017)])
    mw = co.mode_weights(sv)
    assert 1 not in mw                              # an interviewed survey after a self-administered one
    assert co.mode_w(mw, 0, 2010) == 0.0 and co.mode_w(mw, 0, 2018) == 1.0 and co.mode_w(mw, 0, 2022) == 1.0
    assert abs(co.mode_w(mw, 0, 2014) - 0.5) < 1e-12


def test_lines_rules():
    # one country, surveys in 2000, 2005 and 2012; decade 1950s; respondents from cells
    sv = surveys_frame([("s1", 0, "A", "WVS", 0, 2000), ("s2", 0, "A", "WVS", 0, 2005), ("s3", 0, "A", "WVS", 0, 2012)])
    cells = pd.DataFrame({"survey": ["s1", "s2", "s3"], "year": [2000, 2005, 2012], "ci": 0, "cohort": [1955.0] * 3,
                          "raw_n": [40, 20, 40]})
    L = co.lines(cells, sv)
    assert L == {(0, 1950): [2000, 2012]}           # 2005 has fewer than 30: no marker, the line runs through it
    cells.loc[2, "year"] = 2006; sv.loc[2, "year"] = 2006
    assert co.lines(cells, sv) == {}                 # span 6 < 8


def test_statement_and_direction():
    L = {(0, 1950): [2000, 2010], (0, 1960): [2000, 2010]}
    rates = {(0, 1950): np.full(100, 2.0), (0, 1960): np.full(100, 4.0)}
    st = co.statements(L, rates)
    assert np.allclose(st[0], 3.0) and co.direction(st[0]) == "rise"
    assert co.direction(np.linspace(-1, 1, 101)) == "unclear"


def test_clustered_se():
    from check_trajectories import clustered_se
    x = np.array([1, 1, 0, 0])
    # two clusters, each all-or-nothing: deviations 0.5+0.5 and -0.5-0.5 -> sqrt(1 + 1)/4
    assert abs(clustered_se(x, ["a", "a", "b", "b"]) - np.sqrt(2) / 4) < 1e-12


def test_true_eta_s2_has_no_within_cohort_change():
    from check_trajectories import true_level
    truth = {"alpha": np.array([0.3]), "period_slope": [0.0], "period_curv": [0.0], "aging_frac": 0.0,
             "g": np.array([0.25]), "cohort_slope": np.array([-0.25])}
    b = np.arange(1950, 1960)
    assert abs(true_level(truth, "S2", 0, 1990, b, True) - true_level(truth, "S2", 0, 2020, b, True)) < 1e-12


if __name__ == "__main__":
    fns = [v for k, v in dict(globals()).items() if k.startswith("test_")]
    for fn in fns:
        fn()
        print("ok", fn.__name__)
    print(f"{len(fns)} tests passed")
