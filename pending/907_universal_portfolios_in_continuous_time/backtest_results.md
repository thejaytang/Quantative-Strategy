# backtest_results — 907_universal_portfolios_in_continuous_time

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C328；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/907_universal_portfolios_in_continuous_time && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-28 05:44:27 CET；耗时：3s；退出码：0
- 日志路径：/workspace/investment-system/strategies/907_universal_portfolios_in_continuous_time/logs/run_20261128_054427.log
- 日志 sha256：e3ba193f20d28e567c0c48d2af148a7d3328dfa14861bc24acd40af2496e6096
- 全样本 n_trades：12699
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-28T04:41:21+00:00
PRICE_ADJUSTMENT: yfinance auto_adjust=False; Yahoo split-adjusted open/close; forward total return with ex-date distributions reinvested at the close
ROBUSTNESS (IS only, one setting changed at a time)
IS default: {"cagr": 0.08348535039036764, "ann_vol": 0.07655072432841391, "sharpe": 1.0859177668245694, "sharpe_excess": 1.0311563595250868, "max_drawdown": -0.11256577970287684, "total_return": 1.2267819384257201, "turnover": 1.413899788919688, "n_trades": 7548}
IS lookback=189: {"cagr": 0.08300424536566364, "ann_vol": 0.07653131189843024, "sharpe": 1.080369379189213, "sharpe_excess": 1.0255919775456075, "max_drawdown": -0.11368237577926144, "total_return": 1.2169296177846491, "turnover": 1.3968813425530373, "n_trades": 7548}
IS lookback=315: {"cagr": 0.08355431622992571, "ann_vol": 0.0765845219207832, "sharpe": 1.0863035810797335, "sharpe_excess": 1.0315519700543654, "max_drawdown": -0.11147567143625225, "total_return": 1.2281974810465002, "turnover": 1.4308053308122735, "n_trades": 7548}
IS divisions=16: {"cagr": 0.08348587938041074, "ann_vol": 0.07655100122850149, "sharpe": 1.0859204948020846, "sharpe_excess": 1.0311592490039312, "max_drawdown": -0.11257161375822755, "total_return": 1.2267927930099334, "turnover": 1.4138346921792186, "n_trades": 7548}
IS divisions=24: {"cagr": 0.08348506297327729, "ann_vol": 0.07655057396864778, "sharpe": 1.0859162834470861, "sharpe_excess": 1.0311547884593124, "max_drawdown": -0.11256261082818675, "total_return": 1.2267760408053547, "turnover": 1.4139352124366844, "n_trades": 7548}
IS friction_multiplier=2: {"cagr": 0.0827197041061023, "ann_vol": 0.07655059618096766, "sharpe": 1.076682274875194, "sharpe_excess": 1.0219328945830604, "max_drawdown": -0.11299581442500461, "total_return": 1.2111211098444556, "turnover": 1.4138539650842765, "n_trades": 7548}
PARAM_COMBOS_TRIED: 6
LOOKAHEAD_SELF_CHECK: close signal, lagged open quantities and fills; only session-end prices and ex-date actions in signals; split-adjusted prices with forward distribution reinvestment; exact isolated IS replay matched the default full run.
MIN_CASH: 0
已回测 · 确有交易 · 待审查
IS strategy: {"cagr": 0.08348535039036764, "ann_vol": 0.07655072432841391, "sharpe": 1.0859177668245694, "sharpe_excess": 1.0311563595250868, "max_drawdown": -0.11256577970287684, "total_return": 1.2267819384257201, "turnover": 1.413899788919688, "n_trades": 7548}
IS benchmark: {"cagr": 0.08378468839372077, "ann_vol": 0.07678024424124545, "sharpe": 1.0864991902175583, "sharpe_excess": 1.0318770848461325, "max_drawdown": -0.11675052589390544, "total_return": 1.232931804201701, "turnover": 1.4730911601332328, "n_trades": 7548}
OOS strategy: {"cagr": 0.09024806836149968, "ann_vol": 0.11501343428283504, "sharpe": 0.8089082305047981, "sharpe_excess": 0.5712058360365171, "max_drawdown": -0.2286853766752126, "total_return": 0.8016835367915509, "turnover": 1.4811054238215258, "n_trades": 5151}
OOS benchmark: {"cagr": 0.08904637993888453, "ann_vol": 0.11475519935500772, "sharpe": 0.800847231580548, "sharpe_excess": 0.5626018545197264, "max_drawdown": -0.22795891963173742, "total_return": 0.788196279920111, "turnover": 1.532654044541857, "n_trades": 5151}
FULL strategy: {"cagr": 0.08622338938945706, "ann_vol": 0.09405501266522112, "sharpe": 0.9265482283657126, "sharpe_excess": 0.7822822181053927, "max_drawdown": -0.22868537667521316, "total_return": 3.0119563584863585, "turnover": 1.4411599058879034, "n_trades": 12699}
FULL benchmark: {"cagr": 0.08591587736810302, "ann_vol": 0.09403816012874089, "sharpe": 0.923680709716254, "sharpe_excess": 0.7793718185339245, "max_drawdown": -0.2279589196317363, "total_return": 2.9929203455888143, "turnover": 1.4972512056162488, "n_trades": 12699}
RESULTS_JSON: {"strategy": "907_universal_portfolios_in_continuous_time", "data_range": {"start": "2010-01-04", "end": "2026-10-30"}, "is": {"cagr": 0.08348535039036764, "ann_vol": 0.07655072432841391, "sharpe": 1.0859177668245694, "sharpe_excess": 1.0311563595250868, "max_drawdown": -0.11256577970287684, "total_return": 1.2267819384257201, "turnover": 1.413899788919688, "n_trades": 7548}, "oos": {"cagr": 0.09024806836149968, "ann_vol": 0.11501343428283504, "sharpe": 0.8089082305047981, "sharpe_excess": 0.5712058360365171, "max_drawdown": -0.2286853766752126, "total_return": 0.8016835367915509, "turnover": 1.4811054238215258, "n_trades": 5151}, "full": {"cagr": 0.08622338938945706, "ann_vol": 0.09405501266522112, "sharpe": 0.9265482283657126, "sharpe_excess": 0.7822822181053927, "max_drawdown": -0.22868537667521316, "total_return": 3.0119563584863585, "turnover": 1.4411599058879034, "n_trades": 12699}, "benchmark": {"name": "Daily equal weight, same ETF universe", "is": {"cagr": 0.08378468839372077, "ann_vol": 0.07678024424124545, "sharpe": 1.0864991902175583, "sharpe_excess": 1.0318770848461325, "max_drawdown": -0.11675052589390544, "total_return": 1.232931804201701, "turnover": 1.4730911601332328, "n_trades": 7548}, "oos": {"cagr": 0.08904637993888453, "ann_vol": 0.11475519935500772, "sharpe": 0.800847231580548, "sharpe_excess": 0.5626018545197264, "max_drawdown": -0.22795891963173742, "total_return": 0.788196279920111, "turnover": 1.532654044541857, "n_trades": 5151}, "full": {"cagr": 0.08591587736810302, "ann_vol": 0.09403816012874089, "sharpe": 0.923680709716254, "sharpe_excess": 0.7793718185339245, "max_drawdown": -0.2279589196317363, "total_return": 2.9929203455888143, "turnover": 1.4972512056162488, "n_trades": 12699}}}
```
