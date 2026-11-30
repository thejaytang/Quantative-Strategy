# backtest_results — 743_a_comparative_study_of_portfolio_optimiz

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C295；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/743_a_comparative_study_of_portfolio_optimiz && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-27 19:34:51 CET；耗时：2s；退出码：0
- 日志路径：/workspace/investment-system/strategies/743_a_comparative_study_of_portfolio_optimiz/logs/run_20261127_193451.log
- 日志 sha256：b31cec52cb0213272b839bdb76b31e6d2bafa6c7392d5af61bfcdeb707610b57
- 全样本 n_trades：126
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-27T18:31:48+00:00
PRICE_ADJUSTMENT: Yahoo split-adjusted quotes, forward total return with ex-date distributions reinvested at the open
ROBUSTNESS (IS only)
  HERC lookback 630: {"cagr": 0.13794907953947821, "ann_vol": 0.12515533535760312, "sharpe": 1.0954712115627894, "sharpe_excess": 1.0895775994638934, "max_drawdown": -0.14983959954078108, "total_return": 1.4671279485799418, "turnover": 0.25972662775579025, "n_trades": 63}
  HERC lookback 882: {"cagr": 0.13914805362918714, "ann_vol": 0.1246992884288949, "sharpe": 1.1074679378484311, "sharpe_excess": 1.1015311853114778, "max_drawdown": -0.15027235032663255, "total_return": 1.4853504387979637, "turnover": 0.25173828187006153, "n_trades": 63}
  HERC costs x2: {"cagr": 0.13760762738098942, "ann_vol": 0.12487392656580891, "sharpe": 1.0952531284692766, "sharpe_excess": 1.0893416044911897, "max_drawdown": -0.15003639744775, "total_return": 1.4619594146125316, "turnover": 0.25633667535825017, "n_trades": 63}
OFFICIAL AND FIXED COMPARISONS
HERC_CLUSTER_COUNTS: {1: 14}
HERC IS: {"cagr": 0.13789951399356548, "ann_vol": 0.12487310268083038, "sharpe": 1.097314998118338, "sharpe_excess": 1.0914037379468142, "max_drawdown": -0.1500363974477502, "total_return": 1.4663771025016623, "turnover": 0.2564736561383125, "n_trades": 63}
HERC OOS: {"cagr": 0.10383635865086749, "ann_vol": 0.1769755807733562, "sharpe": 0.6471869677761549, "sharpe_excess": 0.5233070163849896, "max_drawdown": -0.34492547381983263, "total_return": 0.9944451378425236, "turnover": 0.10713702175714675, "n_trades": 63}
HERC FULL: {"cagr": 0.12073853152162473, "ann_vol": 0.15313609594169006, "sharpe": 0.8213655192704088, "sharpe_excess": 0.7475136106238351, "max_drawdown": -0.3449254738198331, "total_return": 3.9190538201705447, "turnover": 0.18180533894772966, "n_trades": 126}
HRP IS: {"cagr": 0.13723340475899382, "ann_vol": 0.12367391411277848, "sharpe": 1.1020068432382757, "sharpe_excess": 1.0960379314062176, "max_drawdown": -0.14557081916315406, "total_return": 1.4563054963038176, "turnover": 0.4000131893529488, "n_trades": 63}
HRP OOS: {"cagr": 0.09828441203331084, "ann_vol": 0.1771111919305995, "sharpe": 0.6182982747398411, "sharpe_excess": 0.49454747209448396, "max_drawdown": -0.34706390574023704, "total_return": 0.9253914442957523, "turnover": 0.32632117834698543, "n_trades": 63}
HRP FULL: {"cagr": 0.11758924533585735, "ann_vol": 0.15272816040515824, "sharpe": 0.8046880268776209, "sharpe_excess": 0.7306767664915851, "max_drawdown": -0.3470639057402368, "total_return": 3.7293495871599847, "turnover": 0.36316718384996705, "n_trades": 126}
MIN_VARIANCE IS: {"cagr": 0.1315651819061645, "ann_vol": 0.11189783078270657, "sharpe": 1.1608655100492715, "sharpe_excess": 1.1544121464055825, "max_drawdown": -0.12772526744952262, "total_return": 1.372018042528635, "turnover": 0.38043080262747425, "n_trades": 27}
MIN_VARIANCE OOS: {"cagr": 0.06798072102038066, "ann_vol": 0.1684717520750366, "sharpe": 0.47494619072459654, "sharpe_excess": 0.34484459229713815, "max_drawdown": -0.346502681869014, "total_return": 0.5834481614745728, "turnover": 0.42298476624850334, "n_trades": 39}
MIN_VARIANCE FULL: {"cagr": 0.09931333060856873, "ann_vol": 0.142998561641112, "sharpe": 0.7339701423869464, "sharpe_excess": 0.6549696223243838, "max_drawdown": -0.3465026818690141, "total_return": 2.7559676084264915, "turnover": 0.40170778443798877, "n_trades": 66}
SPY IS: {"cagr": 0.1352730744766233, "ann_vol": 0.14103436338084732, "sharpe": 0.97047131513257, "sharpe_excess": 0.9653386144065587, "max_drawdown": -0.18611090830734422, "total_return": 1.4268694104252133, "turnover": 0.14295751781591537, "n_trades": 1}
SPY OOS: {"cagr": 0.13744668573963414, "ann_vol": 0.1945729077800502, "sharpe": 0.7597780051770101, "sharpe_excess": 0.6471043107245521, "max_drawdown": -0.3372273754868046, "total_return": 1.4595264730276671, "turnover": 0.0, "n_trades": 0}
SPY FULL: {"cagr": 0.1363593604018396, "ann_vol": 0.1699016556885205, "sharpe": 0.8378435710057316, "sharpe_excess": 0.7712964206248998, "max_drawdown": -0.3372273754868048, "total_return": 4.968949561521792, "turnover": 0.07147875890795768, "n_trades": 1}
MIN_CASH: {"HERC": 1.000088900582341e-12, "HRP": 9.999778782798785e-13, "MIN_VARIANCE": 9.999778782798785e-13, "SPY": 9.999778782798785e-13}
PARAM_COMBOS_TRIED: 6
已回测，待审阅
RESULTS_JSON: {"strategy": "743_ a_comparative_study_of_portfolio_optimiz", "data_range": {"start": "2011-01-03", "end": "2024-12-31"}, "is": {"cagr": 0.13789951399356548, "ann_vol": 0.12487310268083038, "sharpe": 1.097314998118338, "sharpe_excess": 1.0914037379468142, "max_drawdown": -0.1500363974477502, "total_return": 1.4663771025016623, "turnover": 0.2564736561383125, "n_trades": 63}, "oos": {"cagr": 0.10383635865086749, "ann_vol": 0.1769755807733562, "sharpe": 0.6471869677761549, "sharpe_excess": 0.5233070163849896, "max_drawdown": -0.34492547381983263, "total_return": 0.9944451378425236, "turnover": 0.10713702175714675, "n_trades": 63}, "full": {"cagr": 0.12073853152162473, "ann_vol": 0.15313609594169006, "sharpe": 0.8213655192704088, "sharpe_excess": 0.7475136106238351, "max_drawdown": -0.3449254738198331, "total_return": 3.9190538201705447, "turnover": 0.18180533894772966, "n_trades": 126}, "benchmark": {"cagr": 0.1363593604018396, "ann_vol": 0.1699016556885205, "sharpe": 0.8378435710057316, "sharpe_excess": 0.7712964206248998, "max_drawdown": -0.3372273754868048, "total_return": 4.968949561521792, "turnover": 0.07147875890795768, "n_trades": 1}}
```
