# backtest_results — 526_hierarchical_minimum_variance_portfolios

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C151；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/526_hierarchical_minimum_variance_portfolios && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-27 09:14:18 CET；耗时：1s；退出码：0
- 日志路径：/workspace/investment-system/strategies/526_hierarchical_minimum_variance_portfolios/logs/run_20261127_091418.log
- 日志 sha256：221b63f535369b2eecd83f70b6ef1974ff0254fd7d4101c33dec73e18c84f6fd
- 全样本 n_trades：895
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-27T08:12:04+00:00
PRICE_ADJUSTMENT: yfinance auto_adjust total-return closes (dividends and splits)
IS: {"cagr": 0.10728776398266815, "ann_vol": 0.1379326166182969, "sharpe": 0.8080125419549307, "sharpe_excess": 0.7946309372658368, "max_drawdown": -0.3300557676001945, "total_return": 1.5867039937932947, "turnover": 1.714448581522894, "n_trades": 433}
BENCHMARK SPY IS: {"cagr": 0.10521612428939586, "ann_vol": 0.2034315643721543, "sharpe": 0.5934513361174337, "sharpe_excess": 0.5853572066604753, "max_drawdown": -0.46096299893271153, "total_return": 1.5419236154598823, "turnover": 0.10712691563755394, "n_trades": 1}
OOS: {"cagr": 0.07106512753114269, "ann_vol": 0.15584321565057788, "sharpe": 0.518768854987634, "sharpe_excess": 0.3628431427746806, "max_drawdown": -0.3296304197871994, "total_return": 0.7295592763438614, "turnover": 1.6552886401939384, "n_trades": 462}
BENCHMARK SPY OOS: {"cagr": 0.14249977026641503, "ann_vol": 0.19456071094023697, "sharpe": 0.7824198819430234, "sharpe_excess": 0.6574562573428231, "max_drawdown": -0.3371725721081139, "total_return": 1.8953497475152248, "turnover": 0.0, "n_trades": 0}
FULL: {"cagr": 0.09043457283351142, "ann_vol": 0.14645019429146197, "sharpe": 0.6646523409676958, "sharpe_excess": 0.5822679418454645, "max_drawdown": -0.3300557676001945, "total_return": 3.4738578876209028, "turnover": 1.687167994040085, "n_trades": 895}
BENCHMARK SPY FULL: {"cagr": 0.12225521566114983, "ann_vol": 0.19936970943879456, "sharpe": 0.6784033436267058, "sharpe_excess": 0.6175923234103273, "max_drawdown": -0.46096299893271153, "total_return": 6.359757898224777, "turnover": 0.05772718453296303, "n_trades": 1}
ROBUSTNESS (IS ONLY)
default: {"cagr": 0.10728776398266815, "ann_vol": 0.1379326166182969, "sharpe": 0.8080125419549307, "sharpe_excess": 0.7946309372658368, "max_drawdown": -0.3300557676001945, "total_return": 1.5867039937932947, "turnover": 1.714448581522894, "n_trades": 433}
lookback_sessions=210: {"cagr": 0.10451047425256932, "ann_vol": 0.13835956435266955, "sharpe": 0.7877879506597586, "sharpe_excess": 0.7744876438148601, "max_drawdown": -0.3305489959415826, "total_return": 1.5268291413993906, "turnover": 2.088376108248651, "n_trades": 448}
lookback_sessions=294: {"cagr": 0.10473334007007229, "ann_vol": 0.13749260281585687, "sharpe": 0.7933638653279996, "sharpe_excess": 0.780169682191757, "max_drawdown": -0.327807267400126, "total_return": 1.5315877680281917, "turnover": 1.475803711873033, "n_trades": 425}
cost_bps=15: {"cagr": 0.1053906981679098, "ann_vol": 0.13792082196509112, "sharpe": 0.7956327005723136, "sharpe_excess": 0.7823434264687029, "max_drawdown": -0.33082946872331276, "total_return": 1.5456703026725518, "turnover": 1.7142553262336786, "n_trades": 433}
PARAM_COMBOS_TRIED: 4
RESULTS_JSON: {"strategy": "526_hierarchical_minimum_variance_portfolios", "data_range": {"start": "2008-09-02", "end": "2025-12-31"}, "is": {"cagr": 0.10728776398266815, "ann_vol": 0.1379326166182969, "sharpe": 0.8080125419549307, "sharpe_excess": 0.7946309372658368, "max_drawdown": -0.3300557676001945, "total_return": 1.5867039937932947, "turnover": 1.714448581522894, "n_trades": 433}, "oos": {"cagr": 0.07106512753114269, "ann_vol": 0.15584321565057788, "sharpe": 0.518768854987634, "sharpe_excess": 0.3628431427746806, "max_drawdown": -0.3296304197871994, "total_return": 0.7295592763438614, "turnover": 1.6552886401939384, "n_trades": 462}, "full": {"cagr": 0.09043457283351142, "ann_vol": 0.14645019429146197, "sharpe": 0.6646523409676958, "sharpe_excess": 0.5822679418454645, "max_drawdown": -0.3300557676001945, "total_return": 3.4738578876209028, "turnover": 1.687167994040085, "n_trades": 895}, "benchmark": {"cagr": 0.12225521566114983, "ann_vol": 0.19936970943879456, "sharpe": 0.6784033436267058, "sharpe_excess": 0.6175923234103273, "max_drawdown": -0.46096299893271153, "total_return": 6.359757898224777, "turnover": 0.05772718453296303, "n_trades": 1}}
```
