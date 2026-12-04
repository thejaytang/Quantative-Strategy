"""Signals: no look-ahead, and the numpy port of 587 reproduces the author's own targets."""
import os
import numpy as np
import pandas as pd
import pytest
from qfwd import signals, bps, optim, POOL

FX = os.path.join(os.path.dirname(__file__), "fixtures")


def synthetic_prices(start="2007-11-01", end="2014-06-30", seed=0):
    rng = np.random.default_rng(seed)
    d = pd.bdate_range(start, end)
    vol = np.array([0.012, 0.009, 0.011, 0.016])
    C = np.array([[1, -.3, .05, .7], [-.3, 1, .2, -.1], [.05, .2, 1, .1], [.7, -.1, .1, 1]])
    L = np.linalg.cholesky(C)
    r = (rng.standard_normal((len(d), 4)) @ L.T) * vol + 0.0003
    return pd.DataFrame(100 * np.cumprod(1 + r, axis=0), index=d, columns=POOL)


def test_simple_weights_no_lookahead():
    px = synthetic_prices()
    fills = signals.first_trading_days(px.index)
    fills = fills[(fills > "2009-01-01")][:20]
    for f in fills:
        w = signals.simple_weights(px, f)
        shocked = px.copy()
        shocked.loc[shocked.index >= f] *= np.linspace(0.3, 3, 4)       # change the fill day and everything after
        np.testing.assert_array_equal(w, signals.simple_weights(shocked, f))
        assert abs(w.sum() - 1) < 1e-12 and w.max() <= 0.6 + 1e-12


def test_full_weights_no_lookahead():
    px = synthetic_prices()
    fills = signals.first_trading_days(px.index)
    fills = fills[fills >= "2013-01-01"][:6]
    base = signals.full_weights_table(px, fills)
    for f in fills:
        shocked = px.copy()
        shocked.loc[shocked.index >= f] *= 1.7
        np.testing.assert_allclose(signals.full_weights_table(px.loc[px.index < f + pd.Timedelta(days=40)], [f])[f], base[f], atol=0)
        np.testing.assert_allclose(signals.full_weights_table(shocked, [f])[f], base[f], atol=0)


def test_full_weights_need_warmup():
    px = synthetic_prices(end="2011-06-30")
    with pytest.raises(ValueError):
        signals.full_weights_table(px, [pd.Timestamp("2010-06-01")])   # < 36 months + 12 updates


def test_port_reproduces_author_587_targets():
    """Fixture written by scripts/crosscheck_author587.py from the author's own functions (scipy SLSQP)."""
    mon_path = os.path.join(FX, "author587_monthly.csv")
    if not os.path.exists(mon_path):
        pytest.skip("fixture author587_monthly.csv is not shipped (monthly returns derived from Yahoo public data; "
                    "redistribution licence uncertain). Rebuild it: fetch public data with qfwd/data.py "
                    "(python3 -m qfwd daily) and run scripts/crosscheck_author587.py, which writes tests/fixtures/.")
    mon = pd.read_csv(mon_path, index_col=0)
    tgt = pd.read_csv(os.path.join(FX, "author587_targets.csv"), index_col=0)
    sig = pd.read_csv(os.path.join(FX, "author587_fill_to_signal.csv"), index_col=0).iloc[:, 0]
    p = bps.BPSParams()
    res = bps.run_filter(mon.to_numpy(float), p)
    fac = bps.tail_factor(p)
    by_month = {mon.index[r]: (m, c, ready) for r, m, c, ready in res}
    worst = 0.0
    for fill, row in tgt.iterrows():
        m, c, ready = by_month[sig[fill][:7]]
        assert ready
        w = optim.tail_weights(m, c, fac, p.max_weight)
        worst = max(worst, float(np.abs(w - row.to_numpy()).max()))
        f = lambda x: -x @ m + fac * np.sqrt(x @ c @ x)
        assert f(w) <= f(row.to_numpy()) + 1e-14          # never worse than SLSQP
    assert len(tgt) == 156 and worst < 1e-5


def test_monthly_total_returns_drop_partial_first_month():
    px = synthetic_prices(end="2008-06-30")
    mon = signals.monthly_total_returns(px)
    assert str(mon.index[0]) == "2008-01"
    jan = px.loc["2008-01"].iloc[-1] / px.loc["2007-12"].iloc[-1] - 1
    np.testing.assert_allclose(mon.iloc[0].to_numpy(), jan.to_numpy())
