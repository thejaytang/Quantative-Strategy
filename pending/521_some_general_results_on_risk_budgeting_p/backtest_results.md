# backtest_results — 521_some_general_results_on_risk_budgeting_p

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C147；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/521_some_general_results_on_risk_budgeting_p && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-27 09:14:30 CET；耗时：2s；退出码：0
- 日志路径：/workspace/investment-system/strategies/521_some_general_results_on_risk_budgeting_p/logs/run_20261127_091430.log
- 日志 sha256：1e2c4dc7199f4444b2af75a4e9292fef51fdfd71bf438439744c399131fb6ac2
- 全样本 n_trades：1080
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-27T08:10:01+00:00
PRICE_ADJUSTMENT: yfinance auto_adjust total-return proxy (dividends and splits)
Specification / period                                    cagr        ann_vol         sharpe  sharpe_excess   max_drawdown   total_return       turnover       n_trades
Strategy IS                                           0.043476       0.064700       0.690146       0.629509      -0.141759       0.596196       0.521152            660
Equal-weight benchmark IS                             0.035610       0.081998       0.467743       0.421295      -0.214996       0.468850       0.456804            660
Strategy OOS                                          0.067436       0.080069       0.855182       0.539239      -0.179619       0.577402       0.436163            420
Equal-weight benchmark OOS                            0.092502       0.088573       1.043308       0.757529      -0.179265       0.855011       0.334337            420
Strategy FULL                                         0.052722       0.071063       0.758610       0.586939      -0.179619       1.517843       0.488124           1080
Equal-weight benchmark FULL                           0.057358       0.084621       0.701487       0.557419      -0.214996       1.724733       0.409212           1080
ROBUSTNESS (IS only)
Default (252 sessions, 5+5 bps)                       0.043476       0.064700       0.690146       0.629509      -0.141759       0.596196       0.521152            660
Lookback sensitivity (210 sessions)                   0.044209       0.064684       0.701151       0.640356      -0.144913       0.608558       0.556648            660
Lookback sensitivity (294 sessions)                   0.042694       0.064673       0.678817       0.618416      -0.142371       0.583106       0.493343            660
Higher fees (15+5 bps)                                0.042932       0.064703       0.682055       0.621470      -0.141940       0.587082       0.521071            660
PARAM_COMBOS_TRIED: 4
RESULTS_JSON: {"strategy": "521_ some_general_results_on_risk_budgeting_p", "data_range": {"start": "2008-01-02", "end": "2025-12-31"}, "is": {"cagr": 0.04347581408241341, "ann_vol": 0.06469971638864613, "sharpe": 0.6901462689770005, "sharpe_excess": 0.6295091002944612, "max_drawdown": -0.14175862363987923, "total_return": 0.596196052188128, "turnover": 0.5211518210265969, "n_trades": 660}, "oos": {"cagr": 0.06743580534788185, "ann_vol": 0.08006867505689316, "sharpe": 0.8551823547391868, "sharpe_excess": 0.5392389245105288, "max_drawdown": -0.17961892685138725, "total_return": 0.5774023933983525, "turnover": 0.4361625573807273, "n_trades": 420}, "full": {"cagr": 0.052722265793121004, "ann_vol": 0.0710632816997829, "sharpe": 0.7586096171778907, "sharpe_excess": 0.5869394239629795, "max_drawdown": -0.1796189268513888, "total_return": 1.5178434730545534, "turnover": 0.48812441894738934, "n_trades": 1080}, "benchmark": {"name": "Monthly equal weight, same ETFs", "is": {"cagr": 0.0356099487928363, "ann_vol": 0.08199816230213153, "sharpe": 0.4677433180326294, "sharpe_excess": 0.4212950429362538, "max_drawdown": -0.21499649793342135, "total_return": 0.46884999393509674, "turnover": 0.4568042480931159, "n_trades": 660}, "oos": {"cagr": 0.09250222465727354, "ann_vol": 0.08857349292890587, "sharpe": 1.0433077199026528, "sharpe_excess": 0.7575291595722979, "max_drawdown": -0.17926523711882014, "total_return": 0.8550107541346019, "turnover": 0.33433653543827563, "n_trades": 420}, "full": {"cagr": 0.05735796112460756, "ann_vol": 0.08462071573365412, "sharpe": 0.701487256230854, "sharpe_excess": 0.5574188306015325, "max_drawdown": -0.21499649793342135, "total_return": 1.7247325349601512, "turnover": 0.40921246750744167, "n_trades": 1080}}}
```
