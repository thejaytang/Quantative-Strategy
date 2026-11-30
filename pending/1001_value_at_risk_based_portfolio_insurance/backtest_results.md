# backtest_results — 1001_value_at_risk_based_portfolio_insurance

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C417；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/1001_value_at_risk_based_portfolio_insurance && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-29 00:12:21 CET；耗时：60s；退出码：0
- 日志路径：/workspace/investment-system/strategies/1001_value_at_risk_based_portfolio_insurance/logs/run_20261129_001221.log
- 日志 sha256：b77923e838486ffc10cd03c0ec0e89551f7e3b1c6d6773596e60773f1a96b0d5
- 全样本 n_trades：145
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-28T23:08:54+00:00
DATA_SNAPSHOTS: {"BIL": "2026-11-28T23:08:50+00:00", "DGS3MO": "2026-11-28T23:08:54+00:00", "SPY": "2026-11-28T23:08:49+00:00"}
PRICE_ADJUSTMENT: yfinance auto_adjust=False, split-adjusted OHLC, explicit ex-date cash distributions
ROBUSTNESS (IS ONLY)
lower_tail_probability: {"ann_vol": 0.03615974736682367, "cagr": 0.012613652611298987, "execution_bps": 5.0, "fit_fallbacks": 0, "floor_breach_days": 1018, "max_drawdown": -0.09744229332686627, "n_trades": 93, "sharpe": 0.3648800184300507, "sharpe_excess": 0.2624462281397617, "tail_probability": 0.035, "total_return": 0.1476692788152547, "turnover": 0.5933541225082917}
higher_tail_probability: {"ann_vol": 0.0392420562159784, "cagr": 0.014537161389509334, "execution_bps": 5.0, "fit_fallbacks": 0, "floor_breach_days": 1039, "max_drawdown": -0.10101885353446682, "n_trades": 88, "sharpe": 0.3875436951829219, "sharpe_excess": 0.293096113146555, "tail_probability": 0.065, "total_return": 0.17185245654200076, "turnover": 0.6557375982146009}
higher_execution_cost: {"ann_vol": 0.03748116531613556, "cagr": 0.013361451426472604, "execution_bps": 15.0, "fit_fallbacks": 0, "floor_breach_days": 1052, "max_drawdown": -0.09898414419992252, "n_trades": 89, "sharpe": 0.37301009247493333, "sharpe_excess": 0.274183239786017, "tail_probability": 0.05, "total_return": 0.15701649836321407, "turnover": 0.6056652384868576}
PARAM_COMBOS_TRIED: 4
IS: {"ann_vol": 0.03765925361787525, "cagr": 0.014331418584063282, "max_drawdown": -0.09887099562274548, "n_trades": 89, "sharpe": 0.39682976138267256, "sharpe_excess": 0.29826914541167027, "total_return": 0.16924382793031012, "turnover": 0.6207403415637192}
CPPI_IS: {"ann_vol": 0.03338635266615638, "cagr": 0.014588508231299091, "max_drawdown": -0.09887099562274548, "n_trades": 97, "sharpe": 0.4506164701486085, "sharpe_excess": 0.3389604305273442, "total_return": 0.17250431138924038, "turnover": 0.4209227691340795}
OOS: {"ann_vol": 0.07342436511840014, "cagr": 0.06733269782104379, "max_drawdown": -0.09957216667941748, "n_trades": 56, "sharpe": 0.9243533984264442, "sharpe_excess": 0.5803639593861466, "total_return": 0.5763385499810927, "turnover": 1.1350458793272336}
CPPI_OOS: {"ann_vol": 0.06654151267824863, "cagr": 0.05692464218847615, "max_drawdown": -0.10035405429761979, "n_trades": 55, "sharpe": 0.8654168513223922, "sharpe_excess": 0.4857454586480479, "total_return": 0.4720633966874064, "turnover": 0.8281876671080516}
FULL: {"ann_vol": 0.05444184116664324, "cagr": 0.03460800561660693, "max_drawdown": -0.09957216667941782, "n_trades": 145, "sharpe": 0.6522853643330387, "sharpe_excess": 0.4304384120472884, "total_return": 0.8431241202940103, "turnover": 0.8206029484225812}
CPPI_FULL: {"ann_vol": 0.04902207901479589, "cagr": 0.03083533336308064, "max_drawdown": -0.10035405429761979, "n_trades": 152, "sharpe": 0.6441267976584133, "sharpe_excess": 0.39777157112282185, "total_return": 0.7260006792542775, "turnover": 0.5791886601550976}
INSURANCE_DIAGNOSTICS: {"cppi_floor_breach_days": 1371, "fit_fallbacks": 1, "n_monthly_signals": 216, "vbpi_floor_breach_days": 1522}
RESULTS_JSON: {"benchmark": {"ann_vol": 0.04902207901479589, "cagr": 0.03083533336308064, "max_drawdown": -0.10035405429761979, "n_trades": 152, "sharpe": 0.6441267976584133, "sharpe_excess": 0.39777157112282185, "total_return": 0.7260006792542775, "turnover": 0.5791886601550976}, "data_range": ["2008-01-02", "2025-12-31"], "full": {"ann_vol": 0.05444184116664324, "cagr": 0.03460800561660693, "max_drawdown": -0.09957216667941782, "n_trades": 145, "sharpe": 0.6522853643330387, "sharpe_excess": 0.4304384120472884, "total_return": 0.8431241202940103, "turnover": 0.8206029484225812}, "is": {"ann_vol": 0.03765925361787525, "cagr": 0.014331418584063282, "max_drawdown": -0.09887099562274548, "n_trades": 89, "sharpe": 0.39682976138267256, "sharpe_excess": 0.29826914541167027, "total_return": 0.16924382793031012, "turnover": 0.6207403415637192}, "oos": {"ann_vol": 0.07342436511840014, "cagr": 0.06733269782104379, "max_drawdown": -0.09957216667941748, "n_trades": 56, "sharpe": 0.9243533984264442, "sharpe_excess": 0.5803639593861466, "total_return": 0.5763385499810927, "turnover": 1.1350458793272336}, "strategy": "1001_value_at_risk_based_portfolio_insurance"}
```
