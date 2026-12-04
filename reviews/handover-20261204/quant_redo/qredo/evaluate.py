"""End-to-end evaluation of one registered trial against redo_plan.md §3–§6.

Input: a strategy's daily simple returns (net of ``costs.series_cost_bps`` per side) and daily turnover
(traded notional / portfolio value), optionally its target weights; a validated prereg; a ledger; a snapshot.
Output: a JSON-able report with four benchmark layers, bootstrap CIs, DSR, Bonferroni/Holm/BH, placebo
percentile, segment table, cost tiers (0, 1x, 2x, 4x) + breakeven, gates and a status.

Status vocabulary (never "downgraded"; absence of evidence is the default):
  VOID                        prereg/ledger integrity failed — nothing below may be quoted
  INTERIM                     lockbox still sealed; gates computed on design+validation only
  NO_EVIDENCE                 at least one gate failed
  NOT_EVALUABLE_LOW_POWER     gates passed but the lockbox is too short to detect the registered target Sharpe
  RETRO_PASS_NEEDS_FORWARD    retro replay passed every gate; still needs a registered forward test
  EVIDENCE                    every gate passed on a clean, adequately powered lockbox
"""
from __future__ import annotations
import math
import numpy as np
import pandas as pd
from . import stats as S
from . import bootstrap as BS
from . import engine as E
from .data import MarketData
from .ledger import Ledger
from . import prereg as PR


def _ex_sr(r: np.ndarray, rf: np.ndarray) -> float:
    return S.sharpe(np.asarray(r) - rf)


def _buy_hold_mask(T: int) -> np.ndarray:
    m = np.zeros(T, bool)
    m[0] = True
    return m


class _Ctx:
    """Prices/RF aligned on the evaluation dates, plus cached benchmark runs per cost level."""

    def __init__(self, md: MarketData, dates: pd.DatetimeIndex, pool: list[str], freq: str, spec: dict):
        self.md, self.dates, self.pool, self.freq, self.spec = md, dates, pool, freq, spec
        self.rf = md.rf_on(dates).to_numpy(float)
        self.Cp, self.Op = md.require(pool, dates)
        self.reb = E.rebalance_mask(dates, freq)
        self._cache = {}

    def bench(self, name: str, cost_bps: float, strat_vol: float | None = None):
        key = (name, cost_bps)
        if key in self._cache:
            return self._cache[key]
        md, d = self.md, self.dates
        if name == "EW":
            K = len(self.pool)
            W = E.weights_from_provider(E.equal_weight(K), self.Cp, self.reb)
            r, to = E.run_batch(self.Cp, self.Op, self.rf, self.reb, W, cost_bps)
        elif name == "SPY":
            c, o = md.require(["SPY"], d)
            m = _buy_hold_mask(len(d))
            r, to = E.run_batch(c, o, self.rf, m, np.ones((1, 1, 1)), cost_bps)
        elif name == "SPY60_IEF40":
            c, o = md.require(["SPY", "IEF"], d)
            m = E.rebalance_mask(d, "M")
            W = np.tile(np.array([0.6, 0.4]), (1, int(m.sum()), 1))
            r, to = E.run_batch(c, o, self.rf, m, W, cost_bps)
        elif name == "SPY_VOLMATCH":
            c, o = md.require(["SPY"], d)
            spy = c[1:, 0] / c[:-1, 0] - 1
            w = float(min(1.0, strat_vol / spy.std(ddof=1)))
            m = E.rebalance_mask(d, "M")
            r, to = E.run_batch(c, o, self.rf, m, np.full((1, int(m.sum()), 1), w), cost_bps)
        else:
            alt = {a["name"]: a for a in self.spec["benchmarks"].get("simple_alternatives", [])}.get(name)
            if alt is None:
                raise KeyError(name)
            if alt["type"] == "invvol":
                W = E.weights_from_provider(E.inverse_vol(int(alt["lookback"])), self.Cp, self.reb)
            elif alt["type"] == "fixed":
                c_, o_ = md.require(alt["tickers"], d)
                m = E.rebalance_mask(d, alt.get("rebalance", "M"))
                W = np.tile(np.asarray(alt["weights"], float), (1, int(m.sum()), 1))
                r, to = E.run_batch(c_, o_, self.rf, m, W, cost_bps)
                self._cache[key] = (r[0], to[0])
                return self._cache[key]
            else:
                raise ValueError(alt["type"])
            r, to = E.run_batch(self.Cp, self.Op, self.rf, self.reb, W, cost_bps)
        self._cache[key] = (r[0], to[0])
        return self._cache[key]


def _calibrate_placebo(ctx: _Ctx, target_turnover_ann: float, rng) -> tuple[float, float, float]:
    """Pick Dirichlet concentration / keep-probability whose mean annual turnover is closest to the strategy's."""
    K = len(ctx.pool)
    R = int(ctx.reb.sum())
    best = None
    for alpha in (0.3, 1.0, 3.0):
        for pk in (0.0, 0.5, 0.75, 0.9, 0.95, 0.98):
            W = E.dirichlet_placebo(48, R, K, alpha, pk, rng)
            _, to = E.run_batch(ctx.Cp, ctx.Op, ctx.rf, ctx.reb, W, 0.0)
            ta = float(to[:, 1:].mean() * S.ANN)
            score = abs(math.log((ta + 1e-6) / (target_turnover_ann + 1e-6)))
            if best is None or score < best[0]:
                best = (score, alpha, pk, ta)
    return best[1], best[2], best[3]


def placebo(ctx: _Ctx, strat_sr: float, cost_bps: float, n: int, rng, turnover_ann: float | None,
            weights: pd.DataFrame | None = None) -> dict:
    R = int(ctx.reb.sum())
    if weights is not None:
        Wst = weights.reindex(ctx.dates[ctx.reb]).ffill().fillna(0.0)[ctx.pool].to_numpy(float)
        W = E.shuffled_weights_placebo(Wst, n, rng)
        how = dict(kind="shuffled_strategy_weights")
    else:
        alpha, pk, ta = _calibrate_placebo(ctx, turnover_ann if turnover_ann else 2.0, rng)
        W = E.dirichlet_placebo(n, R, len(ctx.pool), alpha, pk, rng)
        how = dict(kind="dirichlet", alpha=alpha, p_keep=pk, calibrated_turnover_ann=ta,
                   strategy_turnover_ann=turnover_ann)
    r, _ = E.run_batch(ctx.Cp, ctx.Op, ctx.rf, ctx.reb, W, cost_bps)
    srs = np.array([_ex_sr(x, ctx.rf) for x in r])
    return dict(**how, n=n, pct=float((srs < strat_sr).mean()), placebo_median=float(np.median(srs)),
                placebo_p95=float(np.percentile(srs, 95)), placebo_mean=float(srs.mean()))


def _breakeven(r: np.ndarray, to: np.ndarray, series_cost: float, ew0: np.ndarray, ew_to: np.ndarray,
               rf: np.ndarray) -> float | None:
    """Cost (bps per side) at which strategy excess Sharpe falls to the pool-EW excess Sharpe (first-order)."""
    def gap(c):
        return _ex_sr(r + to * (series_cost - c) / 1e4, rf) - _ex_sr(ew0 - ew_to * c / 1e4, rf)
    if gap(0.0) <= 0:
        return 0.0
    if gap(2000.0) > 0:
        return None  # > 2000 bps: effectively insensitive
    lo, hi = 0.0, 2000.0
    for _ in range(60):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if gap(mid) > 0 else (lo, mid)
    return (lo + hi) / 2


def evaluate(spec: dict, strat: pd.DataFrame, md: MarketData, ledger: Ledger, trial_id: str, *,
             open_lockbox: bool = False, weights: pd.DataFrame | None = None,
             param_grid: pd.DataFrame | None = None, seed: int = 20261204, quick: dict | None = None) -> dict:
    """strat: DataFrame indexed by date with columns ret, turnover (turnover may be absent -> cost gate fails).
    param_grid: optional T x N daily returns of the registered design-segment grid -> PBO gate.
    quick: optional overrides of gates (n_boot, n_placebo) for tests."""
    g = {**spec["gates"], **(quick or {})}
    rng = np.random.default_rng(seed)
    rep: dict = dict(prereg_id=spec.get("id"), family=spec.get("family"), trial_id=trial_id,
                     prereg_sha256=spec.get("_sha256"), snapshot_sha256=md.snapshot_sha256, retro=bool(spec.get("retro")),
                     flags=[])
    # ---------------------------------------------------------------- integrity
    integ = PR.validate(spec)
    integ += ledger.check()
    row = ledger.find(trial_id)
    if row is None:
        integ.append(f"trial {trial_id} not in ledger (every run must be logged before evaluation)")
    elif row["prereg_sha256"] != spec.get("_sha256"):
        integ.append("prereg file changed after the trial was logged (sha256 mismatch)")
    regs = [r for r in ledger.rows if r["kind"] == "registration" and r["hypothesis_id"] == spec.get("id")]
    if not regs:
        integ.append(f"no registration row for {spec.get('id')}")
    elif regs[0]["prereg_sha256"] != spec.get("_sha256"):
        integ.append("prereg differs from the registered version (append a deviation note + new registration instead)")
    rep["integrity_errors"] = integ
    lock_rows = ledger.lockbox_opened(spec["family"])
    contaminated = bool(spec.get("retro")) or (open_lockbox and any(r["trial_id"] != trial_id for r in lock_rows))
    if open_lockbox and not spec.get("retro") and not any(r["trial_id"] == trial_id for r in lock_rows):
        integ.append("open_lockbox requested but no lockbox_open row for this trial in the ledger (use the CLI)")
    # ---------------------------------------------------------------- windows
    s = spec["sample"]
    st, de, ve, en = (pd.Timestamp(s[k]) for k in ["start", "design_end", "validation_end", "end"])
    x = strat.copy()
    x.index = pd.to_datetime(x.index)
    x = x.loc[(x.index >= st) & (x.index <= en)].sort_index()
    if not open_lockbox:
        x = x.loc[x.index <= ve]
    dates = x.index
    r = x["ret"].to_numpy(float)
    has_to = "turnover" in x.columns and x["turnover"].notna().all()
    to = x["turnover"].to_numpy(float) if has_to else np.zeros(len(x))
    if not has_to:
        rep["flags"].append("no turnover series: cost sensitivity cannot be computed -> cost gate fails")
    pool = spec["universe"]["tickers"]
    ctx = _Ctx(md, dates, pool, spec["rebalance"], spec)
    rf = ctx.rf
    seg = np.where(dates <= de, "design", np.where(dates <= ve, "validation", "lockbox"))
    rep["window"] = dict(start=str(dates[0].date()), end=str(dates[-1].date()), years=len(dates) / S.ANN,
                         lockbox="opened" if open_lockbox else "sealed", lockbox_contaminated=contaminated,
                         segment_years={k: float((seg == k).sum() / S.ANN) for k in ["design", "validation", "lockbox"]})
    # ---------------------------------------------------------------- ledger N
    N = max(ledger.n_trials(), 1)
    var_led = ledger.var_sharpe_ann()
    rep["ledger"] = dict(N_total=N, N_family=ledger.n_trials(spec["family"]), var_sharpe_ann=var_led,
                         trial_budget=spec["trial_budget"])
    if ledger.n_trials(spec["family"]) > spec["trial_budget"]:
        rep["flags"].append("family exceeded its registered trial budget -> results are exploratory")
    # ---------------------------------------------------------------- cost tiers
    c1 = float(spec["costs"]["bps_per_side"])
    c_series = float(spec["costs"].get("series_cost_bps", c1))
    mults = [0, 1, 2, 4]
    strat_k = {m: r + to * (c_series - m * c1) / 1e4 for m in mults}
    svol = float(np.std(strat_k[1], ddof=1))
    bnames = ["EW"] + list(spec["benchmarks"]["passive"]) + [a["name"] for a in spec["benchmarks"].get("simple_alternatives", [])]
    gating = list(spec["benchmarks"]["gating"])
    cost_table = []
    for m in mults:
        rowc = dict(multiplier=m, bps_per_side=m * c1, strategy=_ex_sr(strat_k[m], rf))
        for b in bnames:
            rowc[b] = _ex_sr(ctx.bench(b, m * c1, svol)[0], rf)
        rowc["strategy_minus_EW"] = rowc["strategy"] - rowc["EW"]
        cost_table.append(rowc)
    rep["cost_table_excess_sharpe"] = cost_table
    rep["turnover_ann"] = float(to.mean() * S.ANN) if has_to else None
    ew0, ew_to0 = ctx.bench("EW", 0.0)
    rep["breakeven_bps_vs_EW"] = _breakeven(r, to, c_series, ew0, ew_to0, rf) if has_to else None
    # ---------------------------------------------------------------- layer 1: cash / headline
    ex1 = strat_k[1] - rf
    z = S.sharpe_z(ex1)
    rep["layer1_cash"] = dict(**S.perf(strat_k[1], rf), z_naive=z["z_naive"], z_adj=z["z_adj"], skew=z["skew"],
                              kurt=z["kurt"], sharpe_ci=BS.sharpe_ci(ex1, B=g["n_boot"], block=g["block_len"], seed=seed + 1)["ci"])
    # ---------------------------------------------------------------- multiple testing on the cash Sharpe
    p_self = 1 - S.norm_cdf(z["z_adj"])
    zc = S.bonferroni_z(N, g["alpha"])
    known, unknown = ledger.pvalues(exclude=trial_id)
    allp = np.r_[p_self, known, np.ones(unknown)]  # unknown p-values of other counted trials -> 1
    rej_bh, qv = S.bh(allp, g["bh_q"])
    rej_holm = S.holm(allp, g["alpha"])
    d_led = S.dsr(ex1, N, var_sr_ann=var_led)
    d_null = S.dsr(ex1, N)
    rep["multiple_testing"] = dict(N=N, p_one_sided=p_self, bonferroni_z_crit=zc, bonferroni_pass=z["z_adj"] >= zc,
                                   holm_reject=bool(rej_holm[0]), bh_q=float(qv[0]), bh_reject=bool(rej_bh[0]),
                                   dsr=d_led, dsr_null_var=d_null,
                                   dsr_sensitivity={str(n): S.dsr(ex1, n, var_sr_ann=var_led)["dsr"] for n in (1, 68, 540, 3140)},
                                   bh_note="trials without a recorded p-value are set to p=1 (conservative)")
    # ---------------------------------------------------------------- layers 2/3: paired block bootstrap
    boots = {}
    for m in (1, 2):
        for b in bnames:
            if m == 2 and b not in gating:
                continue
            boots[f"{b}@{m}x"] = BS.sharpe_diff(strat_k[m] - rf, ctx.bench(b, m * c1, svol)[0] - rf, B=g["n_boot"],
                                                block=g["block_len"], seed=seed + 7)
    rep["bootstrap_vs_benchmarks"] = boots
    # ---------------------------------------------------------------- layer 4: placebo
    plc = {}
    for m in (1, 2):
        plc[f"{m}x"] = placebo(ctx, _ex_sr(strat_k[m], rf), m * c1, g["n_placebo"], np.random.default_rng(seed + 13),
                               rep["turnover_ann"], weights)
    rep["placebo"] = plc
    # ---------------------------------------------------------------- segments / per year / post publication
    segt = {}
    for k in ["design", "validation", "lockbox"]:
        msk = seg == k
        if msk.sum() < 60:
            continue
        segt[k] = dict(years=float(msk.sum() / S.ANN), strategy=_ex_sr(strat_k[1][msk], rf[msk]),
                       **{b: _ex_sr(ctx.bench(b, c1, svol)[0][msk], rf[msk]) for b in bnames})
    pp = s.get("post_publication_start")
    if pp:
        msk = dates >= pd.Timestamp(pp)
        if msk.sum() >= 60:
            segt["post_publication"] = dict(years=float(msk.sum() / S.ANN), strategy=_ex_sr(strat_k[1][msk], rf[msk]),
                                            **{b: _ex_sr(ctx.bench(b, c1, svol)[0][msk], rf[msk]) for b in bnames})
    rep["segments_excess_sharpe"] = segt
    yrs = {}
    ew1 = ctx.bench("EW", c1)[0]
    for y in sorted(set(dates.year)):
        msk = dates.year == y
        if msk.sum() >= 120:
            yrs[int(y)] = dict(strategy=_ex_sr(strat_k[1][msk], rf[msk]), EW=_ex_sr(ew1[msk], rf[msk]))
    rep["per_year"] = yrs
    # ---------------------------------------------------------------- PBO
    pbo_res = None
    if param_grid is not None:
        from .pbo import pbo_cscv
        pg = param_grid.loc[(param_grid.index >= st) & (param_grid.index <= de)]
        pbo_res = pbo_cscv(pg.to_numpy(float) - md.rf_on(pg.index).to_numpy()[:, None])
    rep["pbo"] = pbo_res
    # ---------------------------------------------------------------- power
    tgt = float(spec["target_sharpe_ann"])
    need = S.required_years(tgt, 1, g["alpha"], g["power"])
    rep["power"] = dict(target_sharpe_ann=tgt, required_lockbox_years=need,
                        required_lockbox_years_80pct_power=S.required_years(tgt, 1, g["alpha"], 0.8),
                        lockbox_years=rep["window"]["segment_years"]["lockbox"],
                        min_track_record_years_vs0=S.min_track_record_years(rep["layer1_cash"]["sharpe_ex"], 0.0, g["alpha"], z["skew"], z["kurt"]),
                        required_years_full_sample_at_N=S.required_years(tgt, N, g["alpha"], g["power"]))
    # ---------------------------------------------------------------- gates
    def core(m):
        bz = S.sharpe_z(strat_k[m] - rf)["z_adj"] >= zc
        ds = S.dsr(strat_k[m] - rf, N, var_sr_ann=var_led)["dsr"] >= g["dsr_min"]
        ci = all(boots[f"{b}@{m}x"]["ci"][0] > 0 for b in gating)
        pl = plc[f"{m}x"]["pct"] >= g["placebo_pct_min"]
        return dict(bonferroni=bool(bz), dsr=bool(ds), ci_lower_gt0_all_gating=bool(ci), placebo=bool(pl))
    gates = {"G1_bonferroni": None, "G2_dsr": None, "G3_bootstrap_vs_gating": None, "G4_placebo": None}
    c1g = core(1)
    gates["G1_bonferroni"], gates["G2_dsr"], gates["G3_bootstrap_vs_gating"], gates["G4_placebo"] = c1g.values()
    c2g = core(2)
    gates["G5_all_at_2x_cost"] = bool(all(c2g.values()) and has_to)
    if open_lockbox and "lockbox" in segt and "design" in segt:
        lb, dz = segt["lockbox"], segt["design"]
        gates["G6_lockbox_consistent"] = bool(lb["strategy"] > 0 and np.sign(lb["strategy"] - lb["EW"]) == np.sign(dz["strategy"] - dz["EW"])
                                              and lb["strategy"] - lb["EW"] > 0 and lb["strategy"] >= g["lockbox_ratio_min"] * dz["strategy"])
    else:
        gates["G6_lockbox_consistent"] = None
    gates["G7_pbo"] = None if pbo_res is None else bool(pbo_res["pbo"] < g["pbo_max"])
    rep["gates"] = gates
    rep["gates_at_2x_detail"] = c2g
    # ---------------------------------------------------------------- status
    vals = [v for v in gates.values() if v is not None]
    if integ:
        status = "VOID"
    elif not all(vals):
        status = "NO_EVIDENCE"
    elif not open_lockbox:
        status = "INTERIM"
    elif spec.get("retro") or contaminated:
        status = "RETRO_PASS_NEEDS_FORWARD"
    elif rep["power"]["lockbox_years"] < need:
        status = "NOT_EVALUABLE_LOW_POWER"
    else:
        status = "EVIDENCE"
    if status == "NO_EVIDENCE" and rep["power"]["lockbox_years"] < need and open_lockbox:
        rep["flags"].append(f"lockbox {rep['power']['lockbox_years']:.1f}y < {need:.1f}y needed for target Sharpe {tgt}: "
                            "a pass would not have been possible to confirm either")
    rep["status"] = status
    rep["failed_gates"] = [k for k, v in gates.items() if v is False]
    return rep
