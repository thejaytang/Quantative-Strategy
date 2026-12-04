import os
import numpy as np
import pandas as pd
import pytest
from qredo import engine as E, prereg as PR, workflow as WF
from qredo.ledger import Ledger

HERE = os.path.dirname(os.path.abspath(__file__))
TEMPLATE = os.path.join(HERE, "..", "templates", "prereg_template.md")


def _prices(T=300, K=3, seed=0):
    rng = np.random.default_rng(seed)
    g = 0.0003 + 0.01 * rng.standard_normal((T, K))
    c = 100 * np.cumprod(1 + g, axis=0)
    o = np.vstack([np.full(K, 100.0), c[:-1]]) * (1 + 0.001 * rng.standard_normal((T, K)))
    return c, o


def test_rebalance_mask_monthly():
    d = pd.bdate_range("2020-01-01", "2020-12-31")
    m = E.rebalance_mask(d, "M")
    assert m.sum() == 12 and m[0]


def test_engine_no_lookahead_provider_sees_only_past():
    c, o = _prices()
    reb = np.zeros(len(c), bool); reb[[0, 50, 100, 200]] = True
    seen = []
    def prov(hist):
        seen.append(len(hist))
        return np.full(3, 1 / 3)
    E.weights_from_provider(prov, c, reb)
    assert seen == [0, 50, 100, 200]  # strictly before the trading day


def test_engine_cash_accrues_rf_and_costs_scale_with_turnover():
    c, o = _prices()
    T = len(c)
    rf = np.full(T, 0.0001)
    reb = E.rebalance_mask(pd.bdate_range("2020-01-01", periods=T), "M")
    R = int(reb.sum())
    r, _ = E.run_batch(c, o, rf, reb, np.zeros((1, R, 3)), 10)
    assert np.allclose(r[0, 1:], 0.0001)
    W = np.random.default_rng(1).dirichlet(np.ones(3), size=(1, R))
    r0, to0 = E.run_batch(c, o, rf, reb, W, 0)
    r1, _ = E.run_batch(c, o, rf, reb, W, 20)
    approx = r0[0] - to0[0] * 20 / 1e4
    assert np.max(np.abs(r1[0] - approx)) < 5e-5  # first-order cost model is accurate
    assert r1[0].sum() < r0[0].sum()


def test_template_prereg_is_valid():
    spec = PR.load(TEMPLATE)
    assert PR.validate(spec) == []
    assert len(spec["_sha256"]) == 64


@pytest.mark.parametrize("mut,msg", [
    (lambda s: s["hypothesis"]["params"].update(lookback_days=[126, 252]), "fixed scalar"),
    (lambda s: s["universe"].update(point_in_time=False), "point_in_time"),
    (lambda s: s["benchmarks"].update(gating=["EW"]), "gating"),
    (lambda s: s["sample"].update(design_end="2030-01-01"), "start < design_end"),
    (lambda s: s["costs"].update(stress_multipliers=[2]), "stress"),
    (lambda s: s["gates"].update(n_placebo=50), "n_placebo"),
])
def test_prereg_rejects_bad_specs(mut, msg):
    spec = PR.load(TEMPLATE)
    mut(spec)
    errs = PR.validate(spec)
    assert any(msg in e for e in errs), errs


def test_ledger_counts_hash_chain_and_lockbox(tmp_path):
    p = str(tmp_path / "trials.csv")
    L = Ledger(p)
    L.append(trial_id="BF-1", family_id="legacy", hypothesis_id="legacy", kind="backfill", status="reported", n_trials=3140)
    pre = str(tmp_path / "pre.md")
    open(pre, "w").write(open(TEMPLATE).read())
    WF.register(pre, L)
    WF.log_trial(pre, L, "t1", "design", {"a": 1}, "snap", 0.4, 8.0, 0.1)
    WF.log_trial(pre, L, "t2", "design", {"a": 2}, "snap", None, None, None, status="failed")
    L2 = Ledger(p)
    assert L2.n_trials() == 3142 and L2.check() == []
    known, unknown = L2.pvalues()
    assert list(known) == [0.1] and unknown == 3141
    with pytest.raises(ValueError):
        L2.append(trial_id="t1", kind="backtest", status="run", prereg_sha256="x")
    with pytest.raises(ValueError):
        L2.append(trial_id="t3", kind="backtest", status="run", prereg_sha256="x", n_trials=5)
    WF.open_lockbox(pre, L2, "lb1", "snap", {})
    WF.open_lockbox(pre, L2, "lb2", "snap", {})
    assert any("contaminated" in e for e in Ledger(p).check())
    # tamper with a past row -> chain broken
    txt = open(p).read().replace("0.400000", "0.900000")
    open(p, "w").write(txt)
    assert any("hash chain broken" in e for e in Ledger(p).check())


def test_register_refuses_double_registration(tmp_path):
    L = Ledger(str(tmp_path / "t.csv"))
    pre = str(tmp_path / "pre.md"); open(pre, "w").write(open(TEMPLATE).read())
    WF.register(pre, L)
    with pytest.raises(ValueError):
        WF.register(pre, L)
