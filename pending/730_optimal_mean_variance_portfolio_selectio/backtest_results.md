# backtest_results — 730_optimal_mean_variance_portfolio_selectio

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C290；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/730_optimal_mean_variance_portfolio_selectio && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-27 19:30:25 CET；耗时：29s；退出码：0
- 日志路径：/workspace/investment-system/strategies/730_optimal_mean_variance_portfolio_selectio/logs/run_20261127_193025.log
- 日志 sha256：5de98b812178b270b04af26d741f70adaee406722dfbe07b2a4bf2fe12721445
- 全样本 n_trades：297
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-27T18:28:33+00:00
PRICE_ADJUSTMENT: yfinance split-adjusted Open/Close (auto_adjust=False), with forward total-return adjustment from ex-date distributions and the same session's open
ROBUSTNESS: IS only
  risk_aversion=6.0: {"cagr": 0.04529527685099177, "ann_vol": 0.10947961683107031, "sharpe": 0.4595178189584122, "sharpe_excess": 0.42158430730837715, "max_drawdown": -0.20998805903204742, "total_return": 0.5562684018530442, "turnover": 6.147446100861658, "n_trades": 181}
  risk_aversion=10.0: {"cagr": 0.052342600358475266, "ann_vol": 0.0955808745378559, "sharpe": 0.5817160184761188, "sharpe_excess": 0.5383145876857891, "max_drawdown": -0.18057423687528162, "total_return": 0.664254789413165, "turnover": 5.808685574286208, "n_trades": 219}
  destination_only: {"cagr": 0.049414309679262525, "ann_vol": 0.10115516796680947, "sharpe": 0.5275324749650339, "sharpe_excess": 0.48651859407462983, "max_drawdown": -0.1902515049403929, "total_return": 0.6185917672849941, "turnover": 6.083253332238409, "n_trades": 204}
  cost_and_slippage_x3.0: {"cagr": 0.041903893588734364, "ann_vol": 0.10194878602018267, "sharpe": 0.45375783659270236, "sharpe_excess": 0.41303118181924364, "max_drawdown": -0.2016129477884554, "total_return": 0.5065849722217879, "turnover": 6.06601265276241, "n_trades": 207}
REGIME_FIT_FALLBACKS: IS=0 FULL=0
IS: {"cagr": 0.04824874319714767, "ann_vol": 0.10189383106173203, "sharpe": 0.5135395718572174, "sharpe_excess": 0.47281244179862825, "max_drawdown": -0.19479542374112002, "total_return": 0.6007321690367624, "turnover": 6.069606631200431, "n_trades": 207}
BENCHMARK IS (SPY): {"cagr": 0.1335483609559438, "ann_vol": 0.14691128252138097, "sharpe": 0.927069089391078, "sharpe_excess": 0.8980397467826925, "max_drawdown": -0.1935184723480351, "total_return": 2.495718116556524, "turnover": 0.10010892804789974, "n_trades": 1}
OOS: {"cagr": 0.11663642026085697, "ann_vol": 0.12168226005072492, "sharpe": 0.9676007005721875, "sharpe_excess": 0.7527355811062238, "max_drawdown": -0.15727706368471306, "total_return": 0.9351303649807174, "turnover": 4.4884267540207015, "n_trades": 90}
BENCHMARK OOS (SPY): {"cagr": 0.15035271956882124, "ann_vol": 0.20744531436948346, "sharpe": 0.7793599405271001, "sharpe_excess": 0.6531625108342832, "max_drawdown": -0.3372273754869104, "total_return": 1.312174299125258, "turnover": 0.0, "n_trades": 0}
FULL: {"cagr": 0.07337214021715543, "ann_vol": 0.10973170423619288, "sharpe": 0.7002557396860217, "sharpe_excess": 0.587394133850835, "max_drawdown": -0.19479542374112002, "total_return": 2.0976254265044987, "turnover": 5.477057114603256, "n_trades": 297}
BENCHMARK FULL (SPY): {"cagr": 0.13981686585861852, "ann_vol": 0.17208569615860664, "sharpe": 0.8469309352610589, "sharpe_excess": 0.7744895517011902, "max_drawdown": -0.3372273754869104, "total_return": 7.082709586088605, "turnover": 0.06259295799416395, "n_trades": 1}
PARAM_COMBOS_TRIED: 5
STATUS: 已回测
RESULTS_JSON: {"strategy": "730_ optimal_mean_variance_portfolio_selectio", "data_range": {"start": "2010-01-04", "end": "2025-12-31"}, "is": {"cagr": 0.04824874319714767, "ann_vol": 0.10189383106173203, "sharpe": 0.5135395718572174, "sharpe_excess": 0.47281244179862825, "max_drawdown": -0.19479542374112002, "total_return": 0.6007321690367624, "turnover": 6.069606631200431, "n_trades": 207}, "oos": {"cagr": 0.11663642026085697, "ann_vol": 0.12168226005072492, "sharpe": 0.9676007005721875, "sharpe_excess": 0.7527355811062238, "max_drawdown": -0.15727706368471306, "total_return": 0.9351303649807174, "turnover": 4.4884267540207015, "n_trades": 90}, "full": {"cagr": 0.07337214021715543, "ann_vol": 0.10973170423619288, "sharpe": 0.7002557396860217, "sharpe_excess": 0.587394133850835, "max_drawdown": -0.19479542374112002, "total_return": 2.0976254265044987, "turnover": 5.477057114603256, "n_trades": 297}, "benchmark": {"name": "SPY buy and hold", "is": {"cagr": 0.1335483609559438, "ann_vol": 0.14691128252138097, "sharpe": 0.927069089391078, "sharpe_excess": 0.8980397467826925, "max_drawdown": -0.1935184723480351, "total_return": 2.495718116556524, "turnover": 0.10010892804789974, "n_trades": 1}, "oos": {"cagr": 0.15035271956882124, "ann_vol": 0.20744531436948346, "sharpe": 0.7793599405271001, "sharpe_excess": 0.6531625108342832, "max_drawdown": -0.3372273754869104, "total_return": 1.312174299125258, "turnover": 0.0, "n_trades": 0}, "full": {"cagr": 0.13981686585861852, "ann_vol": 0.17208569615860664, "sharpe": 0.8469309352610589, "sharpe_excess": 0.7744895517011902, "max_drawdown": -0.3372273754869104, "total_return": 7.082709586088605, "turnover": 0.06259295799416395, "n_trades": 1}}}
```
