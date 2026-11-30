# backtest_results — 1005_a_novel_portfolio_construction_strategy

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C424；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/1005_a_novel_portfolio_construction_strategy && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-29 00:10:32 CET；耗时：1s；退出码：0
- 日志路径：/workspace/investment-system/strategies/1005_a_novel_portfolio_construction_strategy/logs/run_20261129_001032.log
- 日志 sha256：7cdfb518ee1523b5ca054723f950df7cd9f347203a3288cd2660cac8e6f384d3
- 全样本 n_trades：525
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-28T23:08:30+00:00
PRICE_ADJUSTMENT: Yahoo split-adjusted Open and Close (yfinance auto_adjust=False), with ex-date distributions recognized separately
ROBUSTNESS (IS only)
  tmfg_rossa, lookback=105, assets=5: {"cagr": 0.058110190115107985, "ann_vol": 0.22121195373077948, "sharpe": 0.3669664555117034, "sharpe_excess": 0.3275366810689503, "max_drawdown": -0.3797334360650073, "total_return": 0.24230946577803736, "turnover": 8.041406155137746, "n_trades": 303}
  tmfg_rossa, lookback=145, assets=5: {"cagr": 0.08514748473616063, "ann_vol": 0.22002817778211733, "sharpe": 0.4821169905311398, "sharpe_excess": 0.4425152176159357, "max_drawdown": -0.36145735824314196, "total_return": 0.368743073946318, "turnover": 7.747410894205265, "n_trades": 300}
  tmfg_rossa, lookback=125, assets=4: {"cagr": 0.05291795192468607, "ann_vol": 0.226243701622618, "sharpe": 0.3420202741272038, "sharpe_excess": 0.3034884152844757, "max_drawdown": -0.3882023872647682, "total_return": 0.21905537585767076, "turnover": 6.193726021781798, "n_trades": 228}
  tmfg_rossa, lookback=125, assets=6: {"cagr": 0.0903290165469115, "ann_vol": 0.21796589694305232, "sharpe": 0.5063566130599013, "sharpe_excess": 0.4664124529158844, "max_drawdown": -0.35173319736059283, "total_return": 0.39401921743866075, "turnover": 6.146947611557323, "n_trades": 341}
  mean_absolute_correlation, lookback=125, assets=5: {"cagr": 0.11895070919524375, "ann_vol": 0.21922167777483315, "sharpe": 0.6231989491273878, "sharpe_excess": 0.5834273488447006, "max_drawdown": -0.3717684963471779, "total_return": 0.5399125298948548, "turnover": 3.1102436863712093, "n_trades": 254}
STRATEGY IS: {"cagr": 0.07829910258906536, "ann_vol": 0.22153529091669175, "sharpe": 0.4517533890855121, "sharpe_excess": 0.4124140341708045, "max_drawdown": -0.3693799087524937, "total_return": 0.33585792025242234, "turnover": 7.241436944397201, "n_trades": 295}
BENCHMARK IS: {"cagr": 0.10395063237577684, "ann_vol": 0.2227117294639234, "sharpe": 0.556199582192355, "sharpe_excess": 0.5170890285384073, "max_drawdown": -0.36092290646601866, "total_return": 0.46211389769329836, "turnover": 0.5919301321410795, "n_trades": 506}
STRATEGY OOS: {"cagr": 0.13557218018206152, "ann_vol": 0.12803771777695186, "sharpe": 1.0572359627314272, "sharpe_excess": 0.6918699566312709, "max_drawdown": -0.15563065560312772, "total_return": 0.4613956448083296, "turnover": 6.859718897377706, "n_trades": 230}
BENCHMARK OOS: {"cagr": 0.15522330142637797, "ann_vol": 0.12974169737289376, "sharpe": 1.1771961240574527, "sharpe_excess": 0.8161629538693408, "max_drawdown": -0.15339396001346228, "total_return": 0.5381657021708615, "turnover": 0.2964817107690623, "n_trades": 396}
STRATEGY FULL: {"cagr": 0.10297518510000847, "ann_vol": 0.18647091863791354, "sharpe": 0.6194371735114752, "sharpe_excess": 0.4834902967728632, "max_drawdown": -0.3693799087524937, "total_return": 0.9522169467395993, "turnover": 7.0745462633747245, "n_trades": 525}
BENCHMARK FULL: {"cagr": 0.12608143077835332, "ann_vol": 0.18776820667174424, "sharpe": 0.7269052993764494, "sharpe_excess": 0.5918428379522603, "max_drawdown": -0.36092290646601866, "total_return": 1.248973450099181, "turnover": 0.46275733395982543, "n_trades": 902}
PARAM_COMBOS_TRIED: 6
RESULTS_JSON: {"strategy": "1005_a_novel_portfolio_construction_strategy", "data_range": {"start": "2019-03-01", "end": "2025-12-31"}, "is": {"cagr": 0.07829910258906536, "ann_vol": 0.22153529091669175, "sharpe": 0.4517533890855121, "sharpe_excess": 0.4124140341708045, "max_drawdown": -0.3693799087524937, "total_return": 0.33585792025242234, "turnover": 7.241436944397201, "n_trades": 295}, "oos": {"cagr": 0.13557218018206152, "ann_vol": 0.12803771777695186, "sharpe": 1.0572359627314272, "sharpe_excess": 0.6918699566312709, "max_drawdown": -0.15563065560312772, "total_return": 0.4613956448083296, "turnover": 6.859718897377706, "n_trades": 230}, "full": {"cagr": 0.10297518510000847, "ann_vol": 0.18647091863791354, "sharpe": 0.6194371735114752, "sharpe_excess": 0.4834902967728632, "max_drawdown": -0.3693799087524937, "total_return": 0.9522169467395993, "turnover": 7.0745462633747245, "n_trades": 525}, "benchmark": {"cagr": 0.12608143077835332, "ann_vol": 0.18776820667174424, "sharpe": 0.7269052993764494, "sharpe_excess": 0.5918428379522603, "max_drawdown": -0.36092290646601866, "total_return": 1.248973450099181, "turnover": 0.46275733395982543, "n_trades": 902}}
```
