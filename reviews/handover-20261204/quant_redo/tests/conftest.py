import json, os, sys
import pytest
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from qredo import synth  # noqa: E402

QUICK = dict(n_boot=600, n_placebo=250)


def make_spec_dict(md, pool, target=1.0, retro=False, **over):
    d = md.close.index
    n = len(d)
    spec = {
        "id": over.pop("id", "H-TEST-001"), "family": over.pop("family", "synthetic-family"),
        "registered_at": "2026-12-04T18:00:00+01:00", "retro": retro,
        "hypothesis": {"mechanism": "synthetic: signal is a noisy copy of next-month drift", "direction": "long top-2",
                       "signal": "top-2 of noisy drift signal", "params": {"top_k": 2}},
        "universe": {"tickers": pool, "rule": "synthetic pool", "point_in_time": True},
        "rebalance": "M",
        "costs": {"bps_per_side": 5, "series_cost_bps": 5, "stress_multipliers": [2, 4]},
        "benchmarks": {"pool_ew": True, "passive": ["SPY", "SPY60_IEF40", "SPY_VOLMATCH"],
                       "simple_alternatives": [{"name": "InvVol60", "type": "invvol", "lookback": 60}],
                       "gating": ["EW", "SPY", "SPY60_IEF40"]},
        "sample": {"start": str(d[0].date()), "design_end": str(d[n // 2].date()), "validation_end": str(d[3 * n // 4].date()),
                   "end": str(d[-1].date()), "lockbox_min_years": 5},
        "target_sharpe_ann": target,
        "gates": {}, "stopping_rule": "budget", "trial_budget": 20,
    }
    for k, v in over.items():
        spec[k] = v
    return spec


def write_spec(tmp_path, spec, name="prereg.md"):
    p = tmp_path / name
    p.write_text("# test prereg\n\n```json\n" + json.dumps(spec, indent=1) + "\n```\n", encoding="utf-8")
    return str(p)


@pytest.fixture(scope="session")
def market30():
    return synth.make_market(seed=0, years=30)


@pytest.fixture(scope="session")
def market15():
    return synth.make_market(seed=5, years=15, base=0.0001)
