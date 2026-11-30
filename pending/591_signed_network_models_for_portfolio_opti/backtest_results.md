# backtest_results — 591_signed_network_models_for_portfolio_opti

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C189；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/591_signed_network_models_for_portfolio_opti && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-27 18:27:46 CET；耗时：10s；退出码：0
- 日志路径：/workspace/investment-system/strategies/591_signed_network_models_for_portfolio_opti/logs/run_20261127_182746.log
- 日志 sha256：03538686fca286bb00a1ef12240689e3eb877129e4827ac4e4ecf7798eda8650
- 全样本 n_trades：650
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
/workspace/investment-system/strategies/591_signed_network_models_for_portfolio_opti/strategy.py:76: Pandas4Warning: The 'float_precision' argument is deprecated. Use the default float precision instead.
  prices = pd.read_csv(source, header=[0, 1], index_col=0, parse_dates=True, float_precision="round_trip")
DATA_FETCHED_AT: 2026-11-27T17:21:27+00:00
PRICE_ADJUSTMENT: yfinance split-adjusted OHLC; ex-date distributions reinvested at open
ROBUSTNESS | IS only | fixed specification for OOS and RESULTS_JSON
  lookback=210 {"cagr": 0.10057097645928081, "ann_vol": 0.15169201489811254, "sharpe": 0.7079042417172781, "sharpe_excess": 0.5996399941604607, "max_drawdown": -0.3168835047230991, "total_return": 2.1020912638255176, "turnover": 5.760958878913733, "n_trades": 613}
  lookback=294 {"cagr": 0.10603653776770416, "ann_vol": 0.15363104846368955, "sharpe": 0.7331664392693005, "sharpe_excess": 0.6263327229069898, "max_drawdown": -0.32434924547644883, "total_return": 2.2890489309019366, "turnover": 5.980486261393572, "n_trades": 594}
  subset_size=4 {"cagr": 0.10451632214313089, "ann_vol": 0.15601920305579844, "sharpe": 0.7155229452600521, "sharpe_excess": 0.6103353198082457, "max_drawdown": -0.32237081054743955, "total_return": 2.2360387305659306, "turnover": 6.630839698644606, "n_trades": 526}
  subset_size=6 {"cagr": 0.10034142836312876, "ann_vol": 0.14872931646100632, "sharpe": 0.7176017603232147, "sharpe_excess": 0.6072806646736256, "max_drawdown": -0.31704834679723204, "total_return": 2.094456443688518, "turnover": 4.721884560074891, "n_trades": 660}
  friction=2x {"cagr": 0.09490268893051179, "ann_vol": 0.15109235849899, "sharpe": 0.6759184003771296, "sharpe_excess": 0.5673053706054559, "max_drawdown": -0.3177605983994257, "total_return": 1.9185182987528009, "turnover": 5.4270929468741755, "n_trades": 593}
  trailing_mean_only {"cagr": 0.09739053889020699, "ann_vol": 0.15373272612537872, "sharpe": 0.681720286970495, "sharpe_excess": 0.5750290657054996, "max_drawdown": -0.3176243495962815, "total_return": 1.9978289770686453, "turnover": 6.227888806127923, "n_trades": 598}
IS 2014-01-02 to 2025-10-31 {"cagr": 0.09787926431023508, "ann_vol": 0.1510925984015238, "sharpe": 0.6938917248431905, "sharpe_excess": 0.5852745807678633, "max_drawdown": -0.3176243495962816, "total_return": 2.0136390862433946, "turnover": 5.428361962170874, "n_trades": 593}
OOS 2025-11-03 to 2026-10-30 {"cagr": 0.24672832350445106, "ann_vol": 0.10879230788623291, "sharpe": 2.082078451816161, "sharpe_excess": 1.7480679695237746, "max_drawdown": -0.06595248763690964, "total_return": 0.24454823188244323, "turnover": 3.8495091179062273, "n_trades": 57}
FULL 2014-01-02 to 2026-10-30 {"cagr": 0.1087466897331899, "ann_vol": 0.14824837902427643, "sharpe": 0.7707876036657554, "sharpe_excess": 0.6496993678494523, "max_drawdown": -0.3176243495962816, "total_return": 2.750619196316043, "turnover": 5.306046123600635, "n_trades": 650}
BENCHMARK full-universe long-only minimum variance
  IS {"cagr": 0.08765438639625489, "ann_vol": 0.1409817060332552, "sharpe": 0.666780175667215, "sharpe_excess": 0.5503319992419261, "max_drawdown": -0.32828121868002336, "total_return": 1.6982683698701684, "turnover": 1.7026917957789924, "n_trades": 708}
  OOS {"cagr": 0.2103718635268781, "ann_vol": 0.09071505310597625, "sharpe": 2.1506526917020676, "sharpe_excess": 1.7525393764550703, "max_drawdown": -0.08149873392107754, "total_return": 0.20853917748596396, "turnover": 1.445080919875446, "n_trades": 68}
  FULL {"cagr": 0.09669975732015468, "ann_vol": 0.13774480354174798, "sharpe": 0.7393062803921157, "sharpe_excess": 0.608967050365713, "max_drawdown": -0.32828121868002336, "total_return": 2.2609630363592905, "turnover": 1.6827343371561583, "n_trades": 776}
LOOK_AHEAD_CHECK: trailing inputs through signal close, lag 1 session(s), opening size and fill; daily prices and ex-date actions, BIL for reporting only; split-normalized prices; fixed official parameters and IS-only variants
PARAM_COMBOS_TRIED: 8
RESULTS_JSON: {"strategy": "591_signed_network_models_for_portfolio_opti", "data_range": {"start": "2014-01-02", "end": "2026-10-30"}, "is": {"cagr": 0.09787926431023508, "ann_vol": 0.1510925984015238, "sharpe": 0.6938917248431905, "sharpe_excess": 0.5852745807678633, "max_drawdown": -0.3176243495962816, "total_return": 2.0136390862433946, "turnover": 5.428361962170874, "n_trades": 593}, "oos": {"cagr": 0.24672832350445106, "ann_vol": 0.10879230788623291, "sharpe": 2.082078451816161, "sharpe_excess": 1.7480679695237746, "max_drawdown": -0.06595248763690964, "total_return": 0.24454823188244323, "turnover": 3.8495091179062273, "n_trades": 57}, "full": {"cagr": 0.1087466897331899, "ann_vol": 0.14824837902427643, "sharpe": 0.7707876036657554, "sharpe_excess": 0.6496993678494523, "max_drawdown": -0.3176243495962816, "total_return": 2.750619196316043, "turnover": 5.306046123600635, "n_trades": 650}, "benchmark": {"cagr": 0.09669975732015468, "ann_vol": 0.13774480354174798, "sharpe": 0.7393062803921157, "sharpe_excess": 0.608967050365713, "max_drawdown": -0.32828121868002336, "total_return": 2.2609630363592905, "turnover": 1.6827343371561583, "n_trades": 776}}
```
