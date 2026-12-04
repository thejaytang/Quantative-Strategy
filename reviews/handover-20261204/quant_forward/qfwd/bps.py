"""Port of strategy 587's 'dynamic Bayesian predictive synthesis' forecaster (FULL variant).

Re-implemented from the author's single-file strategy (Quantative-Strategy, strategies/587_*.py, read-only copy in
../quant_review5/repo_copy/587/) so the tracker needs only numpy. The maths is line-for-line the same:
experts = {12-month mean, 36-month mean, AR(1), AR(2), AR(3)} per asset on monthly total returns; a per-asset
dynamic linear synthesis (intercept + one coefficient per expert) with state discount 0.99, residual discount 0.95;
predictive mean/covariance feed the Student-t(7) 95% CVaR allocation with a 60% cap.
``tests/test_crosscheck_587.py`` and ``scripts/crosscheck_author587.py`` compare this port with the author's code."""
from __future__ import annotations
from dataclasses import dataclass
import numpy as np
from . import optim, tdist


@dataclass(frozen=True)
class BPSParams:
    short_mean_months: int = 12
    long_lookback_months: int = 36
    ar_orders: tuple = (1, 2, 3)
    min_filter_updates: int = 12
    state_discount: float = 0.99
    residual_discount: float = 0.95
    prior_intercept_sd: float = 0.01
    prior_expert_sd: float = 0.35
    prior_residual_sd: float = 0.04
    residual_sd_floor: float = 0.005
    student_df: float = 7
    cvar_confidence: float = 0.95
    max_weight: float = 0.60


def expert_forecasts(history: np.ndarray, p: BPSParams):
    sample = history[-p.long_lookback_months:]
    short = sample[-p.short_mean_months:]
    means = [short.mean(axis=0), sample.mean(axis=0)]
    variances = [w.var(axis=0, ddof=1) / len(w) for w in (short, sample)]
    for order in p.ar_orders:
        ar_mean, ar_var = [], []
        for values in sample.T:
            design = np.column_stack([np.ones(len(values) - order),
                                      *[values[order - lag:len(values) - lag] for lag in range(1, order + 1)]])
            target = values[order:]
            next_row = np.r_[1.0, values[-order:][::-1]]
            coef, _, rank, _ = np.linalg.lstsq(design, target, rcond=None)
            if rank < design.shape[1]:
                ar_mean.append(values.mean()); ar_var.append(values.var(ddof=1) / len(values)); continue
            resid = target - design @ coef
            leverage = np.linalg.norm(next_row @ np.linalg.pinv(design)) ** 2
            ar_mean.append(next_row @ coef)
            ar_var.append((resid @ resid) / (len(target) - rank) * leverage)
        means.append(ar_mean); variances.append(ar_var)
    return np.column_stack(means), np.column_stack(variances)


class Synthesis:
    def __init__(self, n_assets: int, p: BPSParams):
        experts = 2 + len(p.ar_orders)
        self.block = experts + 1
        self.p = p
        self.state = np.tile(np.r_[0, np.full(experts, 1 / experts)], n_assets)
        prior_sd = np.r_[p.prior_intercept_sd, np.full(experts, p.prior_expert_sd)]
        self.state_cov = np.diag(np.tile(prior_sd ** 2, n_assets))
        self.residual_cov = np.eye(n_assets) * p.prior_residual_sd ** 2
        self.design = np.zeros((n_assets, self.state.size))
        self.rows = np.arange(n_assets)[:, None]
        self.blocks = self.rows * self.block + np.arange(self.block)

    def forecast(self, em, ev):
        self.design[self.rows, self.blocks] = np.column_stack([np.ones(len(em)), em])
        prior_cov = self.state_cov / self.p.state_discount
        second = (self.state ** 2 + np.diag(prior_cov)).reshape(-1, self.block)
        agent_noise = np.sum(second[:, 1:] * ev, axis=1)
        noise_cov = self.residual_cov + np.diag(agent_noise)
        cross = prior_cov @ self.design.T
        mean = self.design @ self.state
        cov = self.design @ cross + noise_cov
        return mean, cov, prior_cov, cross, noise_cov

    def observe(self, realized, pred):
        mean, cov, prior_cov, cross, noise_cov = pred
        innov = realized - mean
        gain = np.linalg.solve(cov, cross.T).T
        self.state = self.state + gain @ innov
        T = np.eye(len(self.state)) - gain @ self.design
        self.state_cov = T @ prior_cov @ T.T + gain @ noise_cov @ gain.T
        self.state_cov = (self.state_cov + self.state_cov.T) / 2
        rg = np.linalg.solve(cov, self.residual_cov).T
        rm = rg @ innov
        cond = self.residual_cov - rg @ self.residual_cov
        second = cond + np.outer(rm, rm)
        d = self.p.residual_discount
        blended = d * self.residual_cov + (1 - d) * second
        vals, vecs = np.linalg.eigh((blended + blended.T) / 2)
        self.residual_cov = (vecs * np.maximum(vals, self.p.residual_sd_floor ** 2)) @ vecs.T


def run_filter(monthly: np.ndarray, p: BPSParams = BPSParams()):
    """monthly: M x K completed monthly total returns (row 0 = first complete month after data_start).
    Yields (row, mean, cov) for every row r >= long_lookback-1 at which a target may be formed using rows <= r,
    with ``ready`` = updates >= min_filter_updates (same warm-up rule as the author)."""
    syn = Synthesis(monthly.shape[1], p)
    pred = None
    updates = 0
    out = []
    for row in range(p.long_lookback_months - 1, len(monthly)):
        if pred is not None:
            syn.observe(monthly[row], pred)
            updates += 1
        em, ev = expert_forecasts(monthly[:row + 1], p)
        pred = syn.forecast(em, ev)
        out.append((row, pred[0].copy(), pred[1].copy(), updates >= p.min_filter_updates))
    return out


def tail_factor(p: BPSParams = BPSParams()) -> float:
    return tdist.cvar_tail_factor(p.cvar_confidence, p.student_df)


def full_weights(mean, cov, p: BPSParams = BPSParams(), factor: float | None = None):
    return optim.tail_weights(mean, cov, tail_factor(p) if factor is None else factor, p.max_weight)
