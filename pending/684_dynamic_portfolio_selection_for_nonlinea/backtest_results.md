# backtest_results — 684_dynamic_portfolio_selection_for_nonlinea

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C256；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/684_dynamic_portfolio_selection_for_nonlinea && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-27 19:10:32 CET；耗时：3s；退出码：0
- 日志路径：/workspace/investment-system/strategies/684_dynamic_portfolio_selection_for_nonlinea/logs/run_20261127_191032.log
- 日志 sha256：038f056fb06c7e2fec408439b05a3697d3a72896f554a557fe27a8ea20ed991f
- 全样本 n_trades：682
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-27T18:08:08+00:00
PRICE_ADJUSTMENT: yfinance split-adjusted Open and Close (auto_adjust=False) with explicit ex-date dividend and capital-gain reinvestment at the open
IS: {"cagr": 0.04244162637515325, "ann_vol": 0.06198778228321057, "sharpe": 0.7016336941256284, "sharpe_excess": 0.6624980149898158, "max_drawdown": -0.12086760097154559, "total_return": 0.5143662274155045, "turnover": 3.464459988528447, "n_trades": 416}
OOS: {"cagr": 0.09404772768610403, "ann_vol": 0.07483525006667252, "sharpe": 1.2388151535636418, "sharpe_excess": 0.9019859832392572, "max_drawdown": -0.13315062083878737, "total_return": 0.8734161329258654, "turnover": 2.9724467054250376, "n_trades": 266}
FULL: {"cagr": 0.0633811733596541, "ann_vol": 0.06758102255498633, "sharpe": 0.9433020110088467, "sharpe_excess": 0.7687521291202878, "max_drawdown": -0.13315062083878715, "total_return": 1.837038121598265, "turnover": 3.2619475053053413, "n_trades": 682}
BENCHMARK_IS: {"cagr": 0.0501706304553462, "ann_vol": 0.05618689841742761, "sharpe": 0.8994160062137271, "sharpe_excess": 0.8542054536694932, "max_drawdown": -0.08270463271142015, "total_return": 0.6302763418659059, "turnover": 0.3572079760105912, "n_trades": 600}
BENCHMARK_OOS: {"cagr": 0.07681500980091283, "ann_vol": 0.07278763304424364, "sharpe": 1.0532862048490967, "sharpe_excess": 0.7062506889482879, "max_drawdown": -0.1772072829016188, "total_return": 0.6767855699885545, "turnover": 0.25959318856775293, "n_trades": 420}
BENCHMARK_FULL: {"cagr": 0.06105666940762222, "ann_vol": 0.0635441200356015, "sharpe": 0.9645397403197087, "sharpe_excess": 0.777773870057431, "max_drawdown": -0.17720728290161702, "total_return": 1.7336238451345034, "turnover": 0.31702976602476435, "n_trades": 1020}
ROBUSTNESS (IS only)
  default {"cagr": 0.04244162637515325, "ann_vol": 0.06198778228321057, "sharpe": 0.7016336941256284, "sharpe_excess": 0.6624980149898158, "max_drawdown": -0.12086760097154559, "total_return": 0.5143662274155045, "turnover": 3.464459988528447, "n_trades": 416}
  lookback_210 {"cagr": 0.03624496740252203, "ann_vol": 0.0642888570901569, "sharpe": 0.5860264410931403, "sharpe_excess": 0.5484979566346587, "max_drawdown": -0.11585339303796571, "total_return": 0.4268519343687971, "turnover": 3.537300023701557, "n_trades": 405}
  lookback_294 {"cagr": 0.0367103762056642, "ann_vol": 0.061318618912628374, "sharpe": 0.6186890780410007, "sharpe_excess": 0.5791505880353492, "max_drawdown": -0.10388058817050783, "total_return": 0.43326310779757726, "turnover": 3.14975500724563, "n_trades": 426}
  horizon_42 {"cagr": 0.04242687732510175, "ann_vol": 0.062090084350165366, "sharpe": 0.700352120143465, "sharpe_excess": 0.6612829643078768, "max_drawdown": -0.12084104993396172, "total_return": 0.5141523200623019, "turnover": 3.470124777548862, "n_trades": 416}
  horizon_84 {"cagr": 0.042465945180088616, "ann_vol": 0.061890024043895604, "sharpe": 0.7030209657123621, "sharpe_excess": 0.6638214836105801, "max_drawdown": -0.12088686741469734, "total_return": 0.5147189855259426, "turnover": 3.459049244759, "n_trades": 416}
  fixed_high_weight_0.5 {"cagr": 0.0423357402699589, "ann_vol": 0.060076393250906426, "sharpe": 0.720320718159891, "sharpe_excess": 0.6798986303600704, "max_drawdown": -0.11889973637949058, "total_return": 0.5128311506860312, "turnover": 3.3654304412562133, "n_trades": 424}
  cost_and_slippage_2x {"cagr": 0.03883513479616907, "ann_vol": 0.06203714206866627, "sharpe": 0.645252530607907, "sharpe_excess": 0.6061889898851803, "max_drawdown": -0.1298258501820081, "total_return": 0.46286298604899145, "turnover": 3.4637163943015072, "n_trades": 416}
PARAM_COMBOS_TRIED: 7
已回测 · 待审
RESULTS_JSON: {"strategy": "684_dynamic_portfolio_selection_for_nonlinea", "data_range": {"start": "2009-01-02", "end": "2025-12-31"}, "is": {"cagr": 0.04244162637515325, "ann_vol": 0.06198778228321057, "sharpe": 0.7016336941256284, "sharpe_excess": 0.6624980149898158, "max_drawdown": -0.12086760097154559, "total_return": 0.5143662274155045, "turnover": 3.464459988528447, "n_trades": 416}, "oos": {"cagr": 0.09404772768610403, "ann_vol": 0.07483525006667252, "sharpe": 1.2388151535636418, "sharpe_excess": 0.9019859832392572, "max_drawdown": -0.13315062083878737, "total_return": 0.8734161329258654, "turnover": 2.9724467054250376, "n_trades": 266}, "full": {"cagr": 0.0633811733596541, "ann_vol": 0.06758102255498633, "sharpe": 0.9433020110088467, "sharpe_excess": 0.7687521291202878, "max_drawdown": -0.13315062083878715, "total_return": 1.837038121598265, "turnover": 3.2619475053053413, "n_trades": 682}, "benchmark": {"cagr": 0.06105666940762222, "ann_vol": 0.0635441200356015, "sharpe": 0.9645397403197087, "sharpe_excess": 0.777773870057431, "max_drawdown": -0.17720728290161702, "total_return": 1.7336238451345034, "turnover": 0.31702976602476435, "n_trades": 1020}}
```
