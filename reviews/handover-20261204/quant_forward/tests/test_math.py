"""Student-t, optimisers, power/sequential design."""
import math
import numpy as np
import pytest
from qfwd import tdist, optim, power as PW


def test_t_ppf_table_values():
    # published table values
    assert tdist.ppf(0.95, 7) == pytest.approx(1.894578605, abs=1e-9)
    assert tdist.ppf(0.975, 10) == pytest.approx(2.228138852, abs=1e-9)
    assert tdist.ppf(0.99, 3) == pytest.approx(4.540702858, abs=1e-8)
    assert tdist.cdf(0.0, 5) == 0.5
    assert tdist.cdf(-1.3, 5) == pytest.approx(1 - tdist.cdf(1.3, 5), abs=1e-14)


def test_cvar_factor_matches_monte_carlo():
    df = 7
    fac = tdist.cvar_tail_factor(0.95, df)
    rng = np.random.default_rng(0)
    x = rng.standard_t(df, 4_000_000) * math.sqrt((df - 2) / df)     # unit variance
    q = np.quantile(-x, 0.95)
    assert np.mean(-x[-x >= q]) == pytest.approx(fac, rel=0.01)


def test_projection_properties():
    rng = np.random.default_rng(1)
    for _ in range(500):
        v = rng.normal(size=rng.integers(2, 7)) * rng.choice([0.01, 1, 10])
        cap = max(0.6, 1 / len(v) + 0.01)
        w = optim.project_capped_simplex(v, cap)
        assert abs(w.sum() - 1) < 1e-12 and w.min() >= -1e-15 and w.max() <= cap + 1e-15
        # optimality: projection is closer than random feasible points
        for _ in range(5):
            u = optim.project_capped_simplex(rng.normal(size=len(v)), cap)
            assert np.sum((w - v) ** 2) <= np.sum((u - v) ** 2) + 1e-12


def _rand_cov(rng, K=4):
    A = rng.normal(size=(K, K)) * 0.03
    return A @ A.T + np.eye(K) * 1e-5


def test_min_variance_exact_beats_dense_search():
    rng = np.random.default_rng(2)
    for _ in range(40):
        S = _rand_cov(rng)
        w = optim.min_variance_exact(S, 0.6)
        best = min((u @ S @ u) for u in (optim.project_capped_simplex(rng.normal(size=4), 0.6) for _ in range(3000)))
        assert w @ S @ w <= best + 1e-15
        assert abs(w.sum() - 1) < 1e-12 and w.max() <= 0.6 + 1e-12


def test_tail_weights_exact_vs_projected_gradient():
    rng = np.random.default_rng(3)
    for _ in range(25):
        S = _rand_cov(rng); mu = rng.normal(size=4) * 0.01
        f = lambda w: -w @ mu + 2.19 * math.sqrt(w @ S @ w)
        w = optim.tail_weights(mu, S, 2.19, 0.6)
        w2 = optim.tail_weights_pg(mu, S, 2.19, 0.6, iters=4000)
        assert f(w) <= f(w2) + 1e-12


def test_zero_mean_tail_weights_equal_min_variance():
    """The SIMPLE variant (min variance) is exactly 587's objective with the mean forecast set to zero."""
    rng = np.random.default_rng(4)
    for _ in range(30):
        S = _rand_cov(rng)
        np.testing.assert_allclose(optim.tail_weights(np.zeros(4), S, 2.193, 0.6), optim.min_variance_exact(S, 0.6), atol=1e-9)


def test_sequential_design_type1_and_power_formulas():
    b = PW.boundaries()
    assert len(b) == 10 and b[0] > b[-1] > 1.645
    t1 = PW.sequential_power(1e-12, 1.0, n=200_000, seed=5)["power_by_year"][10]
    assert 0.045 < t1 < 0.056
    # fixed-sample: (z/(delta/se))^2
    assert PW.years_needed(0.206, 0.438, power=0.5) == pytest.approx((1.6448536 * 0.438 / 0.206) ** 2, rel=1e-6)
    assert PW.years_needed(-0.1, 0.4) == math.inf
    for k in range(2, 10):
        z = PW.futility_z(k, 0.206, 0.438)
        assert PW.conditional_power(z, k, 0.206, 0.438) == pytest.approx(0.10, abs=1e-6)
