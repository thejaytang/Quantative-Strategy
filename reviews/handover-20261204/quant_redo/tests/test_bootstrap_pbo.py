import numpy as np
import pytest
from qredo import bootstrap as BS
from qredo.pbo import pbo_cscv


def test_identical_series_zero_diff():
    rng = np.random.default_rng(0)
    a = 0.01 * rng.standard_normal(1000)
    d = BS.sharpe_diff(a, a, B=200)
    assert d["diff"] == 0 and d["ci"] == [0.0, 0.0]


def test_paired_bootstrap_ci_coverage_under_null():
    rng = np.random.default_rng(1)
    cover = 0
    sims = 120
    for s in range(sims):
        a = 0.0003 + 0.01 * rng.standard_normal(1500)
        b = 0.0003 + 0.01 * rng.standard_normal(1500)
        ci = BS.sharpe_diff(a, b, B=300, seed=s)["ci"]
        cover += ci[0] <= 0 <= ci[1]
    assert 0.88 <= cover / sims <= 1.0


def test_block_bootstrap_widens_ci_under_autocorrelation():
    rng = np.random.default_rng(2)
    e = rng.standard_normal(3000)
    x = np.empty(3000); x[0] = e[0]
    for t in range(1, 3000):
        x[t] = 0.5 * x[t - 1] + e[t]
    x = 0.0005 + 0.01 * x
    w_iid = np.diff(BS.sharpe_ci(x, B=800, block=1)["ci"])[0]
    w_blk = np.diff(BS.sharpe_ci(x, B=800, block=21)["ci"])[0]
    assert w_blk > 1.3 * w_iid


def test_stationary_index_valid():
    rng = np.random.default_rng(3)
    I = BS.stationary_idx(500, 10, rng, 20)
    assert I.shape == (10, 500) and I.min() >= 0 and I.max() < 500
    runs = (np.diff(I, axis=1) == 1).mean()
    assert 0.9 < runs < 0.99  # mean block ~20


def test_reality_check_and_spa():
    rng = np.random.default_rng(4)
    T, M = 2000, 20
    noise = 0.005 * rng.standard_normal((T, M))
    r0 = BS.reality_check(noise, B=500)
    assert r0["p_reality_check"] > 0.05 and r0["p_spa_c"] > 0.05
    skilled = noise.copy(); skilled[:, 7] += 0.0012
    r1 = BS.reality_check(skilled, B=500)
    assert r1["best"] == 7 and r1["p_spa_c"] < 0.01 and r1["p_reality_check"] < 0.05


def test_pbo_noise_vs_skill():
    rng = np.random.default_rng(5)
    R = 0.01 * rng.standard_normal((2520, 30))
    assert 0.3 < pbo_cscv(R, S=10)["pbo"] < 0.7
    R2 = R.copy(); R2[:, 4] += 0.002
    res = pbo_cscv(R2, S=10)
    assert res["pbo"] < 0.1 and res["p_oos_loss"] < 0.1
