# backtest_results — 651_multiscale_markowitz

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C231；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/651_multiscale_markowitz && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-27 19:00:01 CET；耗时：2s；退出码：0
- 日志路径：/workspace/investment-system/strategies/651_multiscale_markowitz/logs/run_20261127_190001.log
- 日志 sha256：4265ee94677ffc5a9608a7e6e56552d33aa9ea451282d99d4343f2d69f0f72ce
- 全样本 n_trades：405
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-27T17:22:58+00:00
DATA_SOURCE: local Yahoo Finance snapshot
PRICE_ADJUSTMENT: yfinance auto_adjust=False, split-adjusted Open/Close and forward total returns with cash distributions reinvested at the ex-date open
ROBUSTNESS (IS only, fixed cases)
short_horizon_16: {"cagr": 0.12598480745424112, "ann_vol": 0.1553865487045753, "sharpe": 0.8416051487256682, "sharpe_excess": 0.6955400705247228, "max_drawdown": -0.25788870928549246, "total_return": 1.0360394858875965, "turnover": 3.5402794722246895, "n_trades": 340}
long_horizon_26: {"cagr": 0.12772678668883652, "ann_vol": 0.15650732340555523, "sharpe": 0.8465973570697689, "sharpe_excess": 0.7016258189376066, "max_drawdown": -0.2692398081410584, "total_return": 1.0549869156001939, "turnover": 3.69163107708636, "n_trades": 345}
lookback_110: {"cagr": 0.13175882757639656, "ann_vol": 0.1556915241741908, "sharpe": 0.873154804962792, "sharpe_excess": 0.7273878603104023, "max_drawdown": -0.2615829101412819, "total_return": 1.0994074091120032, "turnover": 4.130316956435801, "n_trades": 349}
higher_friction: {"cagr": 0.12461604543902038, "ann_vol": 0.15558010531353325, "sharpe": 0.8329453924612875, "sharpe_excess": 0.6870880850584955, "max_drawdown": -0.26185780397044023, "total_return": 1.021253836311128, "turnover": 3.603238274123103, "n_trades": 347}
STRATEGY IS: {"cagr": 0.1286769880253149, "ann_vol": 0.15556223024448737, "sharpe": 0.8562038944667667, "sharpe_excess": 0.7103288765122583, "max_drawdown": -0.261023914643602, "total_return": 1.0653839777587928, "turnover": 3.6040720508769266, "n_trades": 347}
BENCHMARK IS: {"cagr": 0.10103385859707736, "ann_vol": 0.1591656998962758, "sharpe": 0.6847697008330809, "sharpe_excess": 0.5421085005045283, "max_drawdown": -0.2993637220296559, "total_return": 0.7802143409686706, "turnover": 3.3421758983197676, "n_trades": 395}
STRATEGY OOS: {"cagr": 0.059981435061154054, "ann_vol": 0.14075940111325844, "sharpe": 0.48397189534070434, "sharpe_excess": 0.1911714614772331, "max_drawdown": -0.11449314393653298, "total_return": 0.05411720284208221, "turnover": 3.483191906458953, "n_trades": 58}
BENCHMARK OOS: {"cagr": 0.04479365345836461, "ann_vol": 0.13928883005787865, "sharpe": 0.3840339592360989, "sharpe_excess": 0.08815190184375038, "max_drawdown": -0.11320028496168877, "total_return": 0.04044252601597753, "turnover": 3.164659334652272, "n_trades": 56}
STRATEGY FULL: {"cagr": 0.11941742532603294, "ann_vol": 0.153669628906483, "sharpe": 0.8112002502242402, "sharpe_excess": 0.6476925773314767, "max_drawdown": -0.261023914643602, "total_return": 1.177156781429951, "turnover": 3.588214356442347, "n_trades": 405}
BENCHMARK FULL: {"cagr": 0.09348685416591307, "ann_vol": 0.15666927141795944, "sharpe": 0.6492086036351098, "sharpe_excess": 0.4887632620597003, "max_drawdown": -0.2993637220296559, "total_return": 0.8522107057673107, "turnover": 3.318888339909992, "n_trades": 451}
PARAM_COMBOS_TRIED: 6
已回测（待审）
RESULTS_JSON: {"strategy": "651_multiscale_markowitz", "data_range": {"start": "2019-01-02", "end": "2025-11-28"}, "is": {"cagr": 0.1286769880253149, "ann_vol": 0.15556223024448737, "sharpe": 0.8562038944667667, "sharpe_excess": 0.7103288765122583, "max_drawdown": -0.261023914643602, "total_return": 1.0653839777587928, "turnover": 3.6040720508769266, "n_trades": 347}, "oos": {"cagr": 0.059981435061154054, "ann_vol": 0.14075940111325844, "sharpe": 0.48397189534070434, "sharpe_excess": 0.1911714614772331, "max_drawdown": -0.11449314393653298, "total_return": 0.05411720284208221, "turnover": 3.483191906458953, "n_trades": 58}, "full": {"cagr": 0.11941742532603294, "ann_vol": 0.153669628906483, "sharpe": 0.8112002502242402, "sharpe_excess": 0.6476925773314767, "max_drawdown": -0.261023914643602, "total_return": 1.177156781429951, "turnover": 3.588214356442347, "n_trades": 405}, "benchmark": {"name": "single_scale_daily_minimum_variance", "cagr": 0.09348685416591307, "ann_vol": 0.15666927141795944, "sharpe": 0.6492086036351098, "sharpe_excess": 0.4887632620597003, "max_drawdown": -0.2993637220296559, "total_return": 0.8522107057673107, "turnover": 3.318888339909992, "n_trades": 451}}
```
