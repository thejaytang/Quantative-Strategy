# backtest_results — 1061_portfolio_choice_in_dynamic_thin_markets

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C502；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/1061_portfolio_choice_in_dynamic_thin_markets && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-29 10:56:50 CET；耗时：1s；退出码：0
- 日志路径：/workspace/investment-system/strategies/1061_portfolio_choice_in_dynamic_thin_markets/logs/run_20261129_105650.log
- 日志 sha256：b4d8d215da559ed9b473a347e20504eaaac2aac0919903382e63821ccbc5d0f7
- 全样本 n_trades：86
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-29T09:54:55.422736+00:00
PRICE_ADJUSTMENT: Yahoo split-adjusted OHLC and causal total-return units with ex-date distributions reinvested at the open
IS: {"cagr": 0.07131139186208824, "ann_vol": 0.1230049575814922, "sharpe": 0.6217775216778314, "sharpe_excess": 0.6018295802757601, "max_drawdown": -0.1855385253158438, "total_return": 0.9892179872050779, "turnover": 0.7590626099659166, "n_trades": 42}
OOS: {"cagr": 0.0683541575783504, "ann_vol": 0.15244892681577382, "sharpe": 0.5104751776247081, "sharpe_excess": 0.34458657907624024, "max_drawdown": -0.3372273754869103, "total_return": 0.5869049453063675, "turnover": 1.3972185065877767, "n_trades": 44}
FULL: {"cagr": 0.0700932053970067, "ann_vol": 0.13588166288950232, "sharpe": 0.5669133413570345, "sharpe_excess": 0.479744758265542, "max_drawdown": -0.34291995134202113, "total_return": 2.156699861188084, "turnover": 1.0217273382293577, "n_trades": 86}
BENCHMARK IS: {"cagr": 0.12993872306306464, "ann_vol": 0.16463503353086784, "sharpe": 0.8246036255649242, "sharpe_excess": 0.8090787148153905, "max_drawdown": -0.27131700309354934, "total_return": 2.3861545859443045, "turnover": 0.10010892204436617, "n_trades": 1}
BENCHMARK OOS: {"cagr": 0.17223969091307634, "ann_vol": 0.19775918282342778, "sharpe": 0.9029575953567739, "sharpe_excess": 0.7749890788098834, "max_drawdown": -0.33722737548691006, "total_return": 2.0340271018741722, "turnover": 0.0, "n_trades": 0}
BENCHMARK FULL: {"cagr": 0.14716173444881853, "ann_vol": 0.1789952665168616, "sharpe": 0.856888716048469, "sharpe_excess": 0.7903593008428419, "max_drawdown": -0.3372273754869103, "total_return": 9.273684784890563, "turnover": 0.05890412718980947, "n_trades": 1}
ROBUSTNESS (IS ONLY)
horizon_2_months: {"cagr": 0.07154484672259187, "ann_vol": 0.12308139897576922, "sharpe": 0.6232383569700052, "sharpe_excess": 0.6032979170908169, "max_drawdown": -0.18521458327147733, "total_return": 0.9935501506666333, "turnover": 0.7548400290695079, "n_trades": 42}
horizon_4_months: {"cagr": 0.07127391931265858, "ann_vol": 0.12299189743817815, "sharpe": 0.6215460189838862, "sharpe_excess": 0.6015967184742931, "max_drawdown": -0.1856076600106491, "total_return": 0.9885234080358076, "turnover": 0.759488540901905, "n_trades": 42}
no_strategic_coupling: {"cagr": 0.07195040589047252, "ann_vol": 0.1235059851856017, "sharpe": 0.6245843963700163, "sharpe_excess": 0.6047031448628735, "max_drawdown": -0.1861109083075152, "total_return": 1.001096199628841, "turnover": 0.7324961233383306, "n_trades": 39}
double_execution_friction: {"cagr": 0.07090483411199444, "ann_vol": 0.12300253557839277, "sharpe": 0.6187006943177342, "sharpe_excess": 0.5987550874068376, "max_drawdown": -0.18578771397864446, "total_return": 0.9816938143830929, "turnover": 0.7589793799857769, "n_trades": 42}
PARAM_COMBOS_TRIED: 5
RESULTS_JSON: {"strategy": "1061_portfolio_choice_in_dynamic_thin_markets", "data_range": {"start": "2009-01-02", "end": "2025-12-31"}, "is": {"cagr": 0.07131139186208824, "ann_vol": 0.1230049575814922, "sharpe": 0.6217775216778314, "sharpe_excess": 0.6018295802757601, "max_drawdown": -0.1855385253158438, "total_return": 0.9892179872050779, "turnover": 0.7590626099659166, "n_trades": 42}, "oos": {"cagr": 0.0683541575783504, "ann_vol": 0.15244892681577382, "sharpe": 0.5104751776247081, "sharpe_excess": 0.34458657907624024, "max_drawdown": -0.3372273754869103, "total_return": 0.5869049453063675, "turnover": 1.3972185065877767, "n_trades": 44}, "full": {"cagr": 0.0700932053970067, "ann_vol": 0.13588166288950232, "sharpe": 0.5669133413570345, "sharpe_excess": 0.479744758265542, "max_drawdown": -0.34291995134202113, "total_return": 2.156699861188084, "turnover": 1.0217273382293577, "n_trades": 86}, "benchmark": {"cagr": 0.14716173444881853, "ann_vol": 0.1789952665168616, "sharpe": 0.856888716048469, "sharpe_excess": 0.7903593008428419, "max_drawdown": -0.3372273754869103, "total_return": 9.273684784890563, "turnover": 0.05890412718980947, "n_trades": 1}}
```
