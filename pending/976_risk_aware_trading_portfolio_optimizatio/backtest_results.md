# backtest_results — 976_risk_aware_trading_portfolio_optimizatio

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C386；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/976_risk_aware_trading_portfolio_optimizatio && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-28 16:23:28 CET；耗时：12s；退出码：0
- 日志路径：/workspace/investment-system/strategies/976_risk_aware_trading_portfolio_optimizatio/logs/run_20261128_162328.log
- 日志 sha256：ef57c47e6b82a27119ad50d1980c38967616783d78d4495921dd0f7628e08301
- 全样本 n_trades：719
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-28T15:19:13+00:00
PRICE_ADJUSTMENT: Yahoo Finance split-normalized OHLC, yfinance auto_adjust=False, explicit cash distributions
ELIGIBLE_WEIGHT_VECTORS: 2499
ROBUSTNESS (IS only)
lookback_210: {"cagr": 0.10276765410681055, "ann_vol": 0.0919500812121373, "sharpe": 1.1101001751206827, "sharpe_excess": 1.0636424360295655, "max_drawdown": -0.15890131056512435, "total_return": 1.6556194534251403, "turnover": 26.36053306576658, "n_trades": 451}
lookback_290: {"cagr": 0.09303266971044, "ann_vol": 0.09131235707058849, "sharpe": 1.020049246723913, "sharpe_excess": 0.9732009410178042, "max_drawdown": -0.20828079498822716, "total_return": 1.430626359783652, "turnover": 20.22736360455999, "n_trades": 440}
alternative_var_tail: {"cagr": 0.10497912694121125, "ann_vol": 0.09215732271601344, "sharpe": 1.1295340906421967, "sharpe_excess": 1.0831477800482123, "max_drawdown": -0.19963560162548477, "total_return": 1.7092718390383013, "turnover": 21.2516212003498, "n_trades": 448}
higher_friction: {"cagr": 0.09958451179215744, "ann_vol": 0.09235957545787553, "sharpe": 1.0742521466937287, "sharpe_excess": 1.0279228106491487, "max_drawdown": -0.20904055852507042, "total_return": 1.5800713552514516, "turnover": 14.586697624106428, "n_trades": 428}
IS: {"cagr": 0.09913087753966154, "ann_vol": 0.09363390278562718, "sharpe": 1.0564992481960853, "sharpe_excess": 1.010783337684187, "max_drawdown": -0.19563586156093749, "total_return": 1.5694638234998646, "turnover": 21.90028820845407, "n_trades": 444}
OOS: {"cagr": 0.14806241843409684, "ann_vol": 0.14019870794967534, "sharpe": 1.0552704159890949, "sharpe_excess": 0.8686567049361763, "max_drawdown": -0.19813030802056064, "total_return": 1.2847630706977116, "turnover": 11.416359704629334, "n_trades": 275}
FULL: {"cagr": 0.11721881820870528, "ann_vol": 0.11334065575679655, "sharpe": 1.03489555201483, "sharpe_excess": 0.9249591071523892, "max_drawdown": -0.19813030802056075, "total_return": 4.870616055426209, "turnover": 33.316647913083415, "n_trades": 719}
BENCHMARK SPY: {"cagr": 0.13938069305356415, "ann_vol": 0.17173639768983673, "sharpe": 0.8460769337094013, "sharpe_excess": 0.7734879285908849, "max_drawdown": -0.33689188574624074, "total_return": 7.033460911029829, "turnover": 1.2769452293439238, "n_trades": 64}
BENCHMARK SPY IS: {"cagr": 0.1331666002435492, "ann_vol": 0.14659209860527966, "sharpe": 0.9264691473759421, "sharpe_excess": 0.8973793635329694, "max_drawdown": -0.19303166434555896, "total_return": 2.4839815585893805, "turnover": 1.190513938071589, "n_trades": 40}
BENCHMARK SPY OOS: {"cagr": 0.14982445306302372, "ann_vol": 0.20704907289217234, "sharpe": 0.7782417450307824, "sharpe_excess": 0.6517992916312074, "max_drawdown": -0.33689188574624074, "total_return": 1.3058276216256597, "turnover": 0.08643129127233484, "n_trades": 24}
PARAM_COMBOS_TRIED: 5
RESULTS_JSON: {"strategy": "976_ risk_aware_trading_portfolio_optimizatio", "data_range": {"start": "2010-01-04", "end": "2025-12-31", "is_end": "2019-12-31", "oos_start": "2020-01-02"}, "is": {"cagr": 0.09913087753966154, "ann_vol": 0.09363390278562718, "sharpe": 1.0564992481960853, "sharpe_excess": 1.010783337684187, "max_drawdown": -0.19563586156093749, "total_return": 1.5694638234998646, "turnover": 21.90028820845407, "n_trades": 444}, "oos": {"cagr": 0.14806241843409684, "ann_vol": 0.14019870794967534, "sharpe": 1.0552704159890949, "sharpe_excess": 0.8686567049361763, "max_drawdown": -0.19813030802056064, "total_return": 1.2847630706977116, "turnover": 11.416359704629334, "n_trades": 275}, "full": {"cagr": 0.11721881820870528, "ann_vol": 0.11334065575679655, "sharpe": 1.03489555201483, "sharpe_excess": 0.9249591071523892, "max_drawdown": -0.19813030802056075, "total_return": 4.870616055426209, "turnover": 33.316647913083415, "n_trades": 719}, "benchmark": {"cagr": 0.13938069305356415, "ann_vol": 0.17173639768983673, "sharpe": 0.8460769337094013, "sharpe_excess": 0.7734879285908849, "max_drawdown": -0.33689188574624074, "total_return": 7.033460911029829, "turnover": 1.2769452293439238, "n_trades": 64}}
```
