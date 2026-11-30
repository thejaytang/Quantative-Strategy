# backtest_results — 698_dependency_network_based_portfolio_desig

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C269；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/698_dependency_network_based_portfolio_desig && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-27 19:16:14 CET；耗时：2s；退出码：0
- 日志路径：/workspace/investment-system/strategies/698_dependency_network_based_portfolio_desig/logs/run_20261127_191614.log
- 日志 sha256：1764f04e11caa11d9cd8a0d2fe30a47616349bff5847c3e2a4dfdf7bbc4d9ec1
- 全样本 n_trades：572
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-27T18:12:51+00:00
PRICE_ADJUSTMENT: yfinance split-adjusted Open/Close; forward total-return adjustment using prior close and cash distributions on the ex-date
ROBUSTNESS: fixed alternatives, IS only
  lookback_100 {"cagr": 0.17827254114488533, "ann_vol": 0.22435974727785254, "sharpe": 0.843838475340524, "sharpe_excess": 0.7318125897637826, "max_drawdown": -0.3267762168501691, "total_return": 1.4910084618960333, "turnover": 11.137118992227757, "n_trades": 476}
  lookback_140 {"cagr": 0.15851997281462493, "ann_vol": 0.2257757944655331, "sharpe": 0.7647540100462389, "sharpe_excess": 0.6534478420164437, "max_drawdown": -0.36354346299336837, "total_return": 1.2673927643840264, "turnover": 9.623492167620714, "n_trades": 456}
  fevd_horizon_8 {"cagr": 0.15119909329247982, "ann_vol": 0.22262653896221551, "sharpe": 0.7438734241978602, "sharpe_excess": 0.6311296381342153, "max_drawdown": -0.34665799666539565, "total_return": 1.1888196621940637, "turnover": 10.404257090509548, "n_trades": 463}
  fevd_horizon_12 {"cagr": 0.15119909329247982, "ann_vol": 0.22262653896221551, "sharpe": 0.7438734241978602, "sharpe_excess": 0.6311296381342153, "max_drawdown": -0.34665799666539565, "total_return": 1.1888196621940637, "turnover": 10.404257090509548, "n_trades": 463}
  correlation {"cagr": 0.12829750716586252, "ann_vol": 0.21888681082597, "sharpe": 0.6611816984049648, "sharpe_excess": 0.5464869242188598, "max_drawdown": -0.34346355150370567, "total_return": 0.957304712735525, "turnover": 9.484705560114136, "n_trades": 453}
  cost_and_slippage_x2 {"cagr": 0.13931294034313924, "ann_vol": 0.22258932112086943, "sharpe": 0.6973105627229993, "sharpe_excess": 0.584550151050055, "max_drawdown": -0.34762392848584134, "total_return": 1.0660129938015594, "turnover": 10.392403338361989, "n_trades": 463}
IS {"cagr": 0.15119909329247982, "ann_vol": 0.22262653896221551, "sharpe": 0.7438734241978602, "sharpe_excess": 0.6311296381342153, "max_drawdown": -0.34665799666539565, "total_return": 1.1888196621940637, "turnover": 10.404257090509548, "n_trades": 463}
BENCHMARK SPY IS {"cagr": 0.144381535411493, "ann_vol": 0.2127918215334391, "sharpe": 0.7405940997500383, "sharpe_excess": 0.6225638677210555, "max_drawdown": -0.33717263923504415, "total_return": 1.1176706318011616, "turnover": 0.17956366030545776, "n_trades": 1}
OOS {"cagr": 0.18689972016395928, "ann_vol": 0.1455944638600556, "sharpe": 1.2499097665520094, "sharpe_excess": 0.994103500250051, "max_drawdown": -0.09267308428415799, "total_return": 0.2388466030092118, "turnover": 11.731054473695131, "n_trades": 109}
BENCHMARK SPY OOS {"cagr": 0.16616839409891382, "ann_vol": 0.12490383846201197, "sharpe": 1.293387326326113, "sharpe_excess": 0.994410692339314, "max_drawdown": -0.0888497553162475, "total_return": 0.21185757974600783, "turnover": 0.0, "n_trades": 0}
FULL {"cagr": 0.15766731149403745, "ann_vol": 0.21057908731860342, "sharpe": 0.8006964504747742, "sharpe_excess": 0.6709397679265398, "max_drawdown": -0.34665799666539565, "total_return": 1.7116118031088892, "turnover": 10.647670704780637, "n_trades": 572}
BENCHMARK SPY FULL {"cagr": 0.14834782800532476, "ann_vol": 0.19955735339601705, "sharpe": 0.79334714738778, "sharpe_excess": 0.6563132139318225, "max_drawdown": -0.33717263923504415, "total_return": 1.5663152065537456, "turnover": 0.1466209969413231, "n_trades": 1}
PARAM_COMBOS_TRIED: 7
RESULTS_JSON: {"strategy": "698_dependency_network_based_portfolio_desig", "data_range": {"start": "2020-01-02", "end": "2026-10-30"}, "is": {"cagr": 0.15119909329247982, "ann_vol": 0.22262653896221551, "sharpe": 0.7438734241978602, "sharpe_excess": 0.6311296381342153, "max_drawdown": -0.34665799666539565, "total_return": 1.1888196621940637, "turnover": 10.404257090509548, "n_trades": 463}, "oos": {"cagr": 0.18689972016395928, "ann_vol": 0.1455944638600556, "sharpe": 1.2499097665520094, "sharpe_excess": 0.994103500250051, "max_drawdown": -0.09267308428415799, "total_return": 0.2388466030092118, "turnover": 11.731054473695131, "n_trades": 109}, "full": {"cagr": 0.15766731149403745, "ann_vol": 0.21057908731860342, "sharpe": 0.8006964504747742, "sharpe_excess": 0.6709397679265398, "max_drawdown": -0.34665799666539565, "total_return": 1.7116118031088892, "turnover": 10.647670704780637, "n_trades": 572}, "benchmark": {"ticker": "SPY", "is": {"cagr": 0.144381535411493, "ann_vol": 0.2127918215334391, "sharpe": 0.7405940997500383, "sharpe_excess": 0.6225638677210555, "max_drawdown": -0.33717263923504415, "total_return": 1.1176706318011616, "turnover": 0.17956366030545776, "n_trades": 1}, "oos": {"cagr": 0.16616839409891382, "ann_vol": 0.12490383846201197, "sharpe": 1.293387326326113, "sharpe_excess": 0.994410692339314, "max_drawdown": -0.0888497553162475, "total_return": 0.21185757974600783, "turnover": 0.0, "n_trades": 0}, "full": {"cagr": 0.14834782800532476, "ann_vol": 0.19955735339601705, "sharpe": 0.79334714738778, "sharpe_excess": 0.6563132139318225, "max_drawdown": -0.33717263923504415, "total_return": 1.5663152065537456, "turnover": 0.1466209969413231, "n_trades": 1}}}
```
