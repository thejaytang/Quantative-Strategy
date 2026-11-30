"""Joint return and risk forecasts for the C535 U.S. equity research strategy.

Paper: Joint Return and Risk Modeling with Deep Neural Networks for Portfolio
Construction, Keonvin Park (2026), CC BY 4.0, https://arxiv.org/abs/2603.19288
Full text: https://arxiv.org/html/2603.19288v1 (CC BY 4.0).
Data source: Yahoo Finance (https://finance.yahoo.com/), via yfinance.
Price adjustment documentation: https://help.yahoo.com/kb/SLN28256.html

Research references, consulted for ideas only:
GluonTS DeepVAR (Apache-2.0): https://github.com/awslabs/gluonts
https://github.com/awslabs/gluonts/blob/dev/src/gluonts/mx/model/deepvar/_network.py
https://raw.githubusercontent.com/awslabs/gluonts/dev/src/gluonts/mx/model/deepvar/_estimator.py
https://pypi.org/project/gluonts/
RIEnet Torch (MIT): https://github.com/bongiornoc/RIEnet-torch
https://raw.githubusercontent.com/bongiornoc/RIEnet-torch/main/src/rienet_torch/trainable_layers.py
https://pypi.org/project/rienet-torch/
Notebook search references: https://github.com/QuantConnect/Research (Apache-2.0);
https://github.com/quantopian/research_public and
https://notebook.community/quantopian/research_public/notebooks/lectures/Estimating_Covariance_Matrices/notebook
(license not identified). No reference code, data, or model weights are included.
"""

from datetime import datetime, timezone
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import signal
from tempfile import NamedTemporaryFile, TemporaryDirectory

import numpy as np
import pandas as pd
from scipy.optimize import minimize
from scipy.special import expit
from threadpoolctl import threadpool_limits
import yaml


# --- DATA FETCH (network) ---
def fetch_market(config):
    tickers = [*config["universe"], config["risk_free"]]
    start, end = config["data_start"], config["end_exclusive"]
    request_id = sha256(json.dumps([tickers, start, end]).encode()).hexdigest()[:16]
    cache = Path("data_cache")
    cache.mkdir(exist_ok=True)
    path = cache / f"yahoo_daily_unadjusted_{request_id}.csv"
    if not path.exists():
        import yfinance as yf

        with TemporaryDirectory(dir=cache, prefix=".yfinance-") as request_cache:
            yf.set_tz_cache_location(str(Path(request_cache).resolve()))
            raw = yf.download(
                tickers, start=start, end=end, interval="1d", actions=True,
                auto_adjust=False, repair=False, ignore_tz=True, keepna=True,
                progress=False, threads=False, timeout=8, multi_level_index=True,
            )
        required = {(field, ticker) for field in ("Open", "Close", "Adj Close", "Dividends")
                    for ticker in tickers}
        if raw is None or raw.empty or not required.issubset(raw.columns):
            raise RuntimeError("Yahoo Finance download did not return all requested fields")
        if any(raw["Close"][ticker].dropna().empty for ticker in tickers):
            raise RuntimeError("Yahoo Finance download is missing one or more tickers")
        fetched_at = datetime.now(timezone.utc).isoformat()
        payload = raw.to_csv().encode("utf-8")
        with NamedTemporaryFile(dir=cache, suffix=".tmp", delete=False) as output:
            temporary = Path(output.name)
            output.write(f"# fetched_at={fetched_at}\n".encode("utf-8"))
            output.write(payload)
        try:
            temporary.replace(path)
        finally:
            temporary.unlink(missing_ok=True)

    with path.open("rb") as source:
        header = source.readline().decode("utf-8").rstrip()
        if not header.startswith("# fetched_at="):
            raise ValueError(f"Missing fetch timestamp in {path}")
        fetched_at = header.removeprefix("# fetched_at=")
        datetime.fromisoformat(fetched_at)
        raw = pd.read_csv(BytesIO(source.read()), header=[0, 1], index_col=0, parse_dates=True)
    return raw, fetched_at
# --- END DATA FETCH ---


def prepare_market(raw, config):
    universe, risk_free = config["universe"], config["risk_free"]
    # Use the union of observed sessions and require quotes for the whole panel
    # after the last listing. This also catches isolated missing BIL sessions.
    sessions = raw["Close"][[*universe, risk_free]].dropna(how="all").index
    first_quote = max(raw["Close"][ticker].first_valid_index() for ticker in universe)
    sessions = sessions[sessions >= first_quote]
    if not sessions.is_unique or not sessions.is_monotonic_increasing:
        raise ValueError("Yahoo Finance sessions must be unique and chronological")
    opens = raw["Open"].loc[sessions, universe].to_numpy()
    closes = raw["Close"].loc[sessions, universe].to_numpy()
    adjusted_closes = raw["Adj Close"].loc[sessions, universe].to_numpy()
    bil = raw["Adj Close"].loc[sessions, risk_free]
    for prices in (opens, closes, adjusted_closes, bil.to_numpy()):
        if not np.isfinite(prices).all() or (prices <= 0).any():
            raise ValueError("Missing or nonpositive quote after all names are listed")
    dividends = raw["Dividends"].loc[sessions, universe].to_numpy()
    if not np.isfinite(dividends).all() or (dividends < 0).any():
        raise ValueError("Missing or negative distribution data in the common sample")

    # For training labels only. Today's close is never used in an opening fill.
    adjusted_opens = opens * (adjusted_closes / closes)
    log_returns = np.diff(np.log(adjusted_closes), axis=0, prepend=np.nan)
    return sessions, opens, closes, dividends, adjusted_opens, log_returns, bil.pct_change()


class JointLSTM:
    """One LSTM and a shared dense layer, trained with a Gaussian likelihood."""

    def __init__(self, targets, model, rng):
        self.assets = targets.shape[1]
        self.units = model["lstm_units"]
        self.rank = model["covariance_rank"]
        self.floor = model["variance_floor"]
        dense = model["dense_units"]
        output_size = self.assets * (2 + self.rank)
        gate_bias = np.zeros(4 * self.units)
        gate_bias[self.units:2 * self.units] = 1.0

        # Start the distribution near the training-window unconditional moments.
        cov = np.cov(targets, rowvar=False)
        eigenvalues, eigenvectors = np.linalg.eigh(cov)
        leading_variance = np.maximum(eigenvalues[-self.rank:], 0.0)
        factor = eigenvectors[:, -self.rank:] * np.sqrt(leading_variance * model["covariance_init_fraction"])
        variance = np.maximum(np.diag(cov) - np.square(factor).sum(axis=1), self.floor + 0.05)
        excess_variance = variance - self.floor
        variance_bias = excess_variance + np.log(-np.expm1(-excess_variance))
        output_bias = np.concatenate((targets.mean(axis=0), variance_bias, factor.ravel()))
        self.params = [
            rng.normal(0, 1 / np.sqrt(self.assets + self.units),
                       size=(self.assets + self.units, 4 * self.units)),
            gate_bias,
            rng.normal(0, 1 / np.sqrt(self.units), size=(self.units, dense)),
            np.zeros(dense),
            rng.normal(0, 0.05, size=(dense, output_size)),
            output_bias,
        ]

    def forward(self, inputs):
        kernel, gate_bias, dense_weights, dense_bias, output_weights, output_bias = self.params
        hidden = cell = np.zeros((len(inputs), self.units))
        steps = []
        for features in inputs.swapaxes(0, 1):
            combined = np.concatenate((features, hidden), axis=1)
            gates = combined @ kernel + gate_bias
            write, forget, expose = np.split(expit(gates[:, :3 * self.units]), 3, axis=1)
            candidate = np.tanh(gates[:, 3 * self.units:])
            previous_cell = cell
            cell = forget * previous_cell + write * candidate
            activated_cell = np.tanh(cell)
            hidden = expose * activated_cell
            steps.append((combined, write, forget, expose, candidate, previous_cell, activated_cell))
        dense = np.tanh(hidden @ dense_weights + dense_bias)
        return dense @ output_weights + output_bias, hidden, dense, steps

    def distribution(self, output):
        n = self.assets
        mean, encoded_variance, loadings = np.split(output, [n, 2 * n], axis=1)
        factor = loadings.reshape(-1, n, self.rank)
        variance = self.floor + np.logaddexp(0.0, encoded_variance)
        covariance = factor @ factor.swapaxes(1, 2) + np.eye(n) * variance[:, None, :]
        return mean, covariance, encoded_variance, factor

    def gradients(self, inputs, targets, l2):
        output, hidden, dense, steps = self.forward(inputs)
        mean, covariance, encoded_variance, factor = self.distribution(output)
        identity = np.broadcast_to(np.eye(self.assets), covariance.shape)
        precision = np.linalg.solve(covariance, identity)
        mean_gradient = precision @ (mean - targets)[..., None]
        covariance_gradient = 0.5 * (precision - mean_gradient @ mean_gradient.swapaxes(1, 2))
        variance_gradient = np.diagonal(covariance_gradient, axis1=1, axis2=2) * expit(encoded_variance)
        factor_gradient = (2 * covariance_gradient @ factor).reshape(len(inputs), -1)
        output_gradient = np.concatenate(
            (mean_gradient[..., 0], variance_gradient, factor_gradient), axis=1,
        ) / (len(inputs) * self.assets)

        kernel, gate_bias, dense_weights, _, output_weights, _ = self.params
        dense_gradient = (output_gradient @ output_weights.T) * (1 - np.square(dense))
        hidden_gradient = dense_gradient @ dense_weights.T
        cell_gradient = np.zeros_like(hidden_gradient)
        kernel_gradient = np.zeros_like(kernel)
        gate_bias_gradient = np.zeros_like(gate_bias)
        for combined, write, forget, expose, candidate, previous_cell, activated_cell in reversed(steps):
            cell_gradient += hidden_gradient * expose * (1 - np.square(activated_cell))
            gates_gradient = np.concatenate((
                cell_gradient * candidate * write * (1 - write),
                cell_gradient * previous_cell * forget * (1 - forget),
                hidden_gradient * activated_cell * expose * (1 - expose),
                cell_gradient * write * (1 - np.square(candidate)),
            ), axis=1)
            kernel_gradient += combined.T @ gates_gradient
            gate_bias_gradient += gates_gradient.sum(axis=0)
            hidden_gradient = gates_gradient @ kernel[self.assets:].T
            cell_gradient *= forget

        return [
            kernel_gradient + l2 * kernel, gate_bias_gradient,
            hidden.T @ dense_gradient + l2 * dense_weights, dense_gradient.sum(axis=0),
            dense.T @ output_gradient + l2 * output_weights, output_gradient.sum(axis=0),
        ]

    def fit(self, inputs, targets, model, rng):
        first_moment = [np.zeros_like(p) for p in self.params]
        second_moment = [np.zeros_like(p) for p in self.params]
        step = 0
        for _ in range(model["epochs"]):
            order = rng.permutation(len(inputs))
            for offset in range(0, len(order), model["batch_size"]):
                batch = order[offset:offset + model["batch_size"]]
                gradients = self.gradients(inputs[batch], targets[batch], model["l2"])
                gradient_norm = np.sqrt(sum(np.square(g).sum() for g in gradients))
                clip = max(1.0, gradient_norm / model["gradient_clip"])
                step += 1
                for p, m, v, gradient in zip(self.params, first_moment, second_moment, gradients):
                    gradient = gradient / clip
                    m *= 0.9
                    m += 0.1 * gradient
                    v *= 0.999
                    v += 0.001 * np.square(gradient)
                    p -= model["learning_rate"] * (m / (1 - 0.9 ** step)) / (
                        np.sqrt(v / (1 - 0.999 ** step)) + 1e-8
                    )


def estimate_moments(log_returns, adjusted_opens, signal_row, lag, model):
    lookback = model["lookback_sessions"]
    horizon = model["forecast_sessions"]
    last_complete = signal_row - lag - horizon
    first_complete = last_complete - model["training_examples"] + 1
    first_feature = first_complete - lookback + 1
    if first_feature < 1:
        raise ValueError("Insufficient post-listing history for the first signal")
    anchors = np.arange(first_complete, last_complete + 1)
    # Neither the training scale nor any example uses data after the signal close.
    scale = log_returns[first_feature:signal_row + 1].std(axis=0, ddof=1)
    if not np.isfinite(scale).all() or (scale <= 0).any():
        raise ValueError("Invalid training-window return scale")
    inputs = log_returns[anchors[:, None] + np.arange(1 - lookback, 1)] / scale
    target_scale = scale * np.sqrt(horizon)
    targets = (adjusted_opens[anchors + lag + horizon] / adjusted_opens[anchors + lag] - 1)
    targets /= target_scale
    rng = np.random.default_rng(model["seed"])
    network = JointLSTM(targets, model, rng)
    network.fit(inputs, targets, model, rng)
    latest = log_returns[None, signal_row - lookback + 1:signal_row + 1] / scale
    output, _, _, _ = network.forward(latest)
    mean, covariance, _, _ = network.distribution(output)
    mean = mean[0] * target_scale
    covariance = covariance[0] * np.outer(target_scale, target_scale)
    if not np.isfinite(mean).all() or not np.isfinite(covariance).all():
        raise ValueError("Nonfinite return or covariance forecast")
    return mean, covariance


def max_sharpe_weights(mean, covariance):
    standalone = mean / np.sqrt(np.diag(covariance))
    n = len(mean)
    start = np.eye(n)[standalone.argmax()]
    if standalone.max() <= 0.0:
        # By the triangle inequality, mixing assets with nonpositive means
        # cannot improve on the best standalone ratio.
        return start

    def objective(weights):
        weighted_cov = covariance @ weights
        vol = np.sqrt(weights @ weighted_cov)
        expected = weights @ mean
        return -expected / vol, -mean / vol + expected * weighted_cov / vol ** 3

    fit = minimize(
        objective, start, method="SLSQP", jac=True, bounds=[(0.0, 1.0)] * n,
        constraints={"type": "eq", "fun": lambda weights: weights.sum() - 1,
                     "jac": lambda weights: np.ones(n)},
        options={"ftol": 1e-10, "maxiter": 100},
    )
    if not fit.success or abs(fit.x.sum() - 1) > 1e-8:
        raise RuntimeError(f"Portfolio optimization failed: {fit.message}")
    weights = np.where(fit.x > 1e-9, fit.x, 0.0)
    return weights / weights.sum()


def fill_schedule(sessions, start, lag):
    # First observed session of each month is identifiable at that day's close.
    months = sessions.to_period("M")
    first_sessions = 1 + np.flatnonzero(months[1:] != months[:-1])
    return [(row, row + lag) for row in first_sessions
            if sessions[row] >= start and row + lag < len(sessions)]


def make_targets(schedule, log_returns, adjusted_opens, lag, model):
    targets = {}
    for signal_row, fill_row in schedule:
        mean, covariance = estimate_moments(log_returns, adjusted_opens, signal_row, lag, model)
        targets[fill_row] = max_sharpe_weights(mean, covariance)
    return targets


def rebalance_at_open(positions, cash, prices, weights, friction):
    marked = positions * prices
    capital = cash + marked.sum()
    desired_change = weights * capital - marked
    sells = np.minimum(desired_change, 0.0)
    buys = np.maximum(desired_change, 0.0)
    cash_after_sells = cash - sells.sum() * (1.0 - friction)
    if buys.sum() > 0:
        buy_budget = cash_after_sells / (1.0 + friction)
        buys *= min(1.0, buy_budget / buys.sum())
    cash_left = cash_after_sells - buys.sum() * (1.0 + friction)
    if cash_left < -1e-12 * capital:
        raise RuntimeError("Opening fill exceeds available cash")
    positions = (marked + sells + buys) / prices
    gross_traded = buys - sells
    trades = np.count_nonzero(gross_traded > 1e-9 * capital)
    return positions, max(0.0, cash_left), gross_traded.sum() / capital, trades


def simulate(sessions, opens, closes, dividends, targets, friction, cash_delay):
    first_fill = min(targets)
    positions = np.zeros(opens.shape[1])
    cash, receivable, previous_value = 1.0, 0.0, 1.0
    pending_distributions = []
    daily_results = []
    for row in range(first_fill, len(sessions)):
        date = sessions[row]
        while pending_distributions and pending_distributions[0][0] <= date:
            _, payment = pending_distributions.pop(0)
            cash += payment
            receivable -= payment
        prior_positions = positions
        turnover, trades = 0.0, 0
        if row in targets:
            positions, cash, turnover, trades = rebalance_at_open(
                positions, cash, opens[row], targets[row], friction,
            )
        # Ex-date rights belong to positions carried from the prior close.
        # The distribution is recognized after the open and held as a receivable.
        distribution = prior_positions @ dividends[row]
        if distribution > 0:
            receivable += distribution
            pending_distributions.append((date + cash_delay, distribution))
        value = positions @ closes[row] + cash + receivable
        if not np.isfinite(value) or value <= 0 or cash < 0 or (positions < 0).any():
            raise RuntimeError(f"Invalid simulation state on {date.date()}")
        daily_results.append((value / previous_value - 1, turnover, trades))
        previous_value = value
    return pd.DataFrame(daily_results, index=sessions[first_fill:],
                        columns=["return", "turnover", "n_trades"])


def metrics(daily_results, risk_free):
    returns = daily_results["return"]
    excess = returns - risk_free.loc[returns.index]
    value = np.r_[1.0, (1 + returns).cumprod().to_numpy()]
    std, excess_std = returns.std(), excess.std()
    if not (std > 0 and excess_std > 0 and excess.notna().all()):
        raise ValueError("Insufficient observations for performance metrics")
    return {
        "cagr": float(value[-1] ** (252 / len(returns)) - 1),
        "ann_vol": float(np.sqrt(252) * std),
        "sharpe": float(np.sqrt(252) * returns.mean() / std),
        "sharpe_excess": float(np.sqrt(252) * excess.mean() / excess_std),
        "max_drawdown": float(np.min(value / np.maximum.accumulate(value) - 1)),
        "total_return": float(value[-1] - 1),
        "turnover": float(daily_results["turnover"].mean() * 252),
        "n_trades": int(daily_results["n_trades"].sum()),
    }


def main():
    with Path("config.yaml").open(encoding="utf-8") as source:
        config = yaml.safe_load(source)
    lag = config["lag_sessions"]
    stress = config["robustness"]
    friction = (config["commission_bps"] + config["slippage_bps"]) / 10_000
    cash_delay = pd.Timedelta(days=config["dividend_cash_delay_days"])
    if config["rebalance"] != "monthly" or lag < 1 or cash_delay.days < 1:
        raise ValueError("Use monthly rebalancing, a positive execution lag and delayed dividend cash")
    if min(config["commission_bps"], config["slippage_bps"]) < 0 or not (
        1 < stress["friction_multiplier"] and friction * stress["friction_multiplier"] < 1
    ):
        raise ValueError("Invalid trading friction")

    raw, fetched_at = fetch_market(config)
    sessions, opens, closes, dividends, adjusted_opens, log_returns, risk_free = prepare_market(raw, config)
    print(f"DATA_FETCHED_AT: {fetched_at}", flush=True)
    print("PRICE_ADJUSTMENT: Yahoo Adj Close total return; split-adjusted Open/Close "
          "for execution with separate ex-date distributions", flush=True)

    evaluation_start = pd.Timestamp(config["evaluation_start"])
    oos_start = pd.Timestamp(config["oos_start"])
    split = sessions.searchsorted(oos_start)
    is_sessions = sessions[:split]
    is_schedule = fill_schedule(is_sessions, evaluation_start, lag)
    oos_schedule = [pair for pair in fill_schedule(sessions, evaluation_start, lag) if pair[1] >= split]
    if not is_schedule or not oos_schedule:
        raise ValueError("The configured date ranges must have both IS and OOS fills")
    model = config["model"]
    if not 1 <= model["covariance_rank"] < len(config["universe"]):
        raise ValueError("Covariance rank must be positive and smaller than the universe")
    is_market = (is_sessions, opens[:split], closes[:split], dividends[:split])
    is_targets = make_targets(is_schedule, log_returns[:split], adjusted_opens[:split], lag, model)
    is_results = simulate(*is_market, is_targets, friction, cash_delay)
    trials = 1
    print("ROBUSTNESS (IS ONLY)", flush=True)
    print("default: " + json.dumps(metrics(is_results, risk_free), allow_nan=False), flush=True)
    for lookback in stress["lookback_sessions"]:
        alternative = {**model, "lookback_sessions": lookback}
        targets = make_targets(is_schedule, log_returns[:split], adjusted_opens[:split], lag, alternative)
        rows = simulate(*is_market, targets, friction, cash_delay)
        trials += 1
        print(f"lookback_{lookback}: " + json.dumps(metrics(rows, risk_free), allow_nan=False), flush=True)
    multiplier = stress["friction_multiplier"]
    high_cost = simulate(*is_market, is_targets, friction * multiplier, cash_delay)
    trials += 1
    print(f"friction_x{multiplier}: " + json.dumps(metrics(high_cost, risk_free), allow_nan=False), flush=True)

    targets = is_targets | make_targets(oos_schedule, log_returns, adjusted_opens, lag, model)
    market = (sessions, opens, closes, dividends)
    daily_results = simulate(*market, targets, friction, cash_delay)
    if not daily_results.loc[daily_results.index < oos_start].equals(is_results):
        raise RuntimeError("IS results changed when the OOS sessions were appended")
    if any(fill_row - signal_row != lag for signal_row, fill_row in is_schedule + oos_schedule):
        raise RuntimeError("Unexpected signal-to-fill lag")

    equal_weights = np.full(len(config["universe"]), 1.0 / len(config["universe"]))
    reference = simulate(*market, dict.fromkeys(targets, equal_weights), friction, cash_delay)
    result = {
        "strategy": config["strategy"],
        "data_range": [str(daily_results.index[0].date()), str(daily_results.index[-1].date())],
        "is": metrics(is_results, risk_free),
        "oos": metrics(daily_results.loc[daily_results.index >= oos_start], risk_free),
        "full": metrics(daily_results, risk_free),
        "benchmark": {"name": "Same-universe monthly equal weight", **metrics(reference, risk_free)},
    }
    if min(result[label]["n_trades"] for label in ("is", "oos", "benchmark")) < 1:
        raise RuntimeError("Expected fills in both periods and the benchmark")
    print("LOOK_AHEAD_CHECK: completed labels only, close-to-next-open lag, open-only sizing, "
          "ex-date recognition with delayed cash, split-adjusted units, exact IS prefix match")
    print(f"PARAM_COMBOS_TRIED: {trials}")
    print("已回测 | 确有交易 | 待审查")
    for label in ("is", "oos", "full", "benchmark"):
        print(f"{label.upper()}: " + json.dumps(result[label], allow_nan=False))
    print("RESULTS_JSON: " + json.dumps(result, allow_nan=False))


if __name__ == "__main__":
    signal.alarm(840)
    try:
        with threadpool_limits(limits=1, user_api="blas"):
            main()
    finally:
        signal.alarm(0)
