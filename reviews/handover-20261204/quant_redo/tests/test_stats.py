import math
import numpy as np
import pytest
from qredo import stats as S


def test_norm_ppf_known_values_and_roundtrip():
    assert S.norm_ppf(0.975) == pytest.approx(1.959963984540054, abs=1e-10)
    assert S.norm_ppf(0.5) == pytest.approx(0.0, abs=1e-12)
    assert S.bonferroni_z(540) == pytest.approx(3.74, abs=0.01)      # redo_plan §6
    assert S.bonferroni_z(68) == pytest.approx(3.18, abs=0.01)
    for p in [1e-9, 1e-4, 0.01, 0.2, 0.7, 0.99, 1 - 1e-7]:
        assert S.norm_cdf(S.norm_ppf(p)) == pytest.approx(p, rel=1e-8, abs=1e-14)


def test_sharpe_annualisation_and_excess():
    rng = np.random.default_rng(0)
    r = 0.0004 + 0.01 * rng.standard_normal(5000)
    assert S.sharpe(r) == pytest.approx(r.mean() / r.std(ddof=1) * math.sqrt(252))
    rf = np.full(5000, 0.0001)
    assert S.sharpe(r - rf) < S.sharpe(r)


@pytest.mark.parametrize("sr,N,years", [(0.4, 1, 17), (0.6, 68, 28), (0.8, 540, 22), (1.0, 540, 14), (1.0, 68, 10)])
def test_required_years_reproduces_redo_plan_table(sr, N, years):
    assert S.required_years(sr, N) == pytest.approx(years, abs=0.6)


def test_required_years_power_80_is_longer():
    assert S.required_years(0.5, 1, power=0.8) > 2 * S.required_years(0.5, 1) * 0.99


def test_expected_max_sharpe_matches_monte_carlo():
    rng = np.random.default_rng(1)
    N, T, reps = 50, 500, 1000
    mx = []
    for _ in range(reps // 100):
        x = rng.standard_normal((100, N, T))
        sr = x.mean(-1) / x.std(-1, ddof=1)
        mx.append(sr.max(1))
    mc = np.concatenate(mx).mean()
    th = S.expected_max_sr_pp(N, 1 / (T - 1))
    assert th == pytest.approx(mc, rel=0.06)


def test_sharpe_se_matches_monte_carlo_fat_tails():
    rng = np.random.default_rng(2)
    T, reps = 1000, 3000
    x = 0.05 + rng.standard_t(5, size=(reps, T)) / math.sqrt(5 / 3)
    sr = x.mean(1) / x.std(1, ddof=1)
    sk, ku = 0.0, 3 + 6 / (5 - 4)  # t5: excess kurtosis 6
    se = S.sharpe_se_pp(0.05, T, sk, ku)
    assert sr.std() == pytest.approx(se, rel=0.12)


def test_dsr_properties():
    rng = np.random.default_rng(3)
    r = 0.0006 + 0.01 * rng.standard_normal(252 * 15)
    d1 = S.dsr(r, 1)
    assert d1["dsr"] == pytest.approx(S.psr(S.sharpe_pp(r), len(r), 0, *S.skew_kurt(r)))
    vals = [S.dsr(r, n)["dsr"] for n in (1, 10, 68, 540, 3140)]
    assert all(a > b for a, b in zip(vals, vals[1:]))


def test_dsr_false_positive_rate_for_best_of_N_zero_skill_is_below_5pct():
    rng = np.random.default_rng(4)
    N, T, reps = 20, 1000, 400
    hits = 0
    for _ in range(reps):
        x = 0.01 * rng.standard_normal((N, T))
        best = x[np.argmax(x.mean(1) / x.std(1, ddof=1))]
        hits += S.dsr(best, N)["dsr"] >= 0.95
    assert hits / reps <= 0.05


def test_bh_and_holm_on_benjamini_hochberg_1995_example():
    p = [0.0001, 0.0004, 0.0019, 0.0095, 0.0201, 0.0278, 0.0298, 0.0344, 0.0459, 0.3240, 0.4262, 0.5719, 0.6528, 0.7590, 1.0]
    rej, q = S.bh(p, 0.05)
    assert rej.sum() == 4 and rej[:4].all()
    assert S.holm(p, 0.05).sum() == 3
    # adding unknown trials as p=1 can only reduce rejections
    rej2, _ = S.bh(p + [1.0] * 30, 0.05)
    assert rej2.sum() <= rej.sum()


def test_min_track_record():
    assert S.min_track_record_years(1.0) < S.min_track_record_years(0.5) < S.min_track_record_years(0.3)
    assert math.isinf(S.min_track_record_years(0.2, 0.3))
