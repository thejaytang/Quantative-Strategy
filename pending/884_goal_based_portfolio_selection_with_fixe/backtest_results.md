# backtest_results — 884_goal_based_portfolio_selection_with_fixe

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C203；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/884_goal_based_portfolio_selection_with_fixe && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-28 05:17:02 CET；耗时：27s；退出码：0
- 日志路径：/workspace/investment-system/strategies/884_goal_based_portfolio_selection_with_fixe/logs/run_20261128_051702.log
- 日志 sha256：b1981e8dc390bf433b0455a2347860fe6ead24a2b1b8f4ba34411e3d1641acc0
- 全样本 n_trades：99
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-28T04:15:51+00:00
DATA_FETCH_TIMES: {"SPY": "2026-11-28T04:15:50+00:00", "SHY": "2026-11-28T04:15:50+00:00", "BIL": "2026-11-28T04:15:51+00:00"}
PRICE_ADJUSTMENT: Yahoo split-adjusted OHLC; ex-date distributions credited to pre-open units at close
ROBUSTNESS (IS only)
default: {"cagr": 0.04587847275400114, "ann_vol": 0.05692508816278146, "sharpe": 0.8165402948986822, "sharpe_excess": 0.7724441588757992, "max_drawdown": -0.08418017836786751, "total_return": 0.5649591820685076, "turnover": 2.005086381832017, "n_trades": 63}
default GOALS: {"completed_cycles": 5, "both_funded": 2, "mean_weighted_shortfall": 0.0011624474809074005}
goal_scale_0.98: {"cagr": 0.03365768649117862, "ann_vol": 0.03950492491109779, "sharpe": 0.8577743244296698, "sharpe_excess": 0.7939831656143214, "max_drawdown": -0.06010563930888968, "total_return": 0.3916793484413341, "turnover": 1.4466305227049034, "n_trades": 40}
goal_scale_0.98 GOALS: {"completed_cycles": 5, "both_funded": 2, "mean_weighted_shortfall": 0.0011707602763143179}
goal_scale_1.02: {"cagr": 0.05725193006572682, "ann_vol": 0.07152644412626387, "sharpe": 0.8142219529041327, "sharpe_excess": 0.779358465662928, "max_drawdown": -0.10813530435333873, "total_return": 0.7434162151674442, "turnover": 1.9881931489071856, "n_trades": 66}
goal_scale_1.02 GOALS: {"completed_cycles": 5, "both_funded": 2, "mean_weighted_shortfall": 0.0017328555315834482}
fixed_fee_usd_15: {"cagr": 0.04423037724371359, "ann_vol": 0.05284932131209764, "sharpe": 0.8454288711727633, "sharpe_excess": 0.797529927412384, "max_drawdown": -0.07157849456114085, "total_return": 0.5405112525557421, "turnover": 2.035029648440276, "n_trades": 71}
fixed_fee_usd_15 GOALS: {"completed_cycles": 5, "both_funded": 1, "mean_weighted_shortfall": 0.0012844974893122308}
fixed_fee_usd_25: {"cagr": 0.044246474801199476, "ann_vol": 0.05299232928824081, "sharpe": 0.8435837493434124, "sharpe_excess": 0.796012006010736, "max_drawdown": -0.08429468553549369, "total_return": 0.5407483728400675, "turnover": 1.9352291791251135, "n_trades": 58}
fixed_fee_usd_25 GOALS: {"completed_cycles": 5, "both_funded": 2, "mean_weighted_shortfall": 0.0012469778080800033}
costs_2x: {"cagr": 0.044985829651421394, "ann_vol": 0.054021337817133086, "sharpe": 0.8416421806406782, "sharpe_excess": 0.7951262445231728, "max_drawdown": -0.08625674019447016, "total_return": 0.5516746799386285, "turnover": 1.7832869285644957, "n_trades": 53}
costs_2x GOALS: {"completed_cycles": 5, "both_funded": 2, "mean_weighted_shortfall": 0.0014713027744603657}
IS: {"cagr": 0.04587847275400114, "ann_vol": 0.05692508816278146, "sharpe": 0.8165402948986822, "sharpe_excess": 0.7724441588757992, "max_drawdown": -0.08418017836786751, "total_return": 0.5649591820685076, "turnover": 2.005086381832017, "n_trades": 63}
BENCHMARK IS: {"cagr": 0.07594168264925605, "ann_vol": 0.09683430189344748, "sharpe": 0.8044357822599657, "sharpe_excess": 0.77823186545907, "max_drawdown": -0.17100750188878144, "total_return": 1.0767429447295895, "turnover": 1.3373809841754756, "n_trades": 250}
IS GOALS: {"completed_cycles": 5, "both_funded": 2, "mean_weighted_shortfall": 0.0011624474809074005}
BENCHMARK IS GOALS: {"completed_cycles": 5, "both_funded": 4, "mean_weighted_shortfall": 0.0009068017644876704}
OOS: {"cagr": 0.031905340961259965, "ann_vol": 0.07906752180406725, "sharpe": 0.4366555178987233, "sharpe_excess": 0.1490224284781585, "max_drawdown": -0.16430262157893338, "total_return": 0.20706569919695217, "turnover": 1.882602176728472, "n_trades": 36}
BENCHMARK OOS: {"cagr": 0.11098060692107037, "ann_vol": 0.1169632753443202, "sharpe": 0.9586024231284058, "sharpe_excess": 0.7642674068776066, "max_drawdown": -0.20306755422907075, "total_return": 0.8787808220955433, "turnover": 1.3802135658290593, "n_trades": 150}
OOS GOALS: {"completed_cycles": 3, "both_funded": 2, "mean_weighted_shortfall": 0.004018684780750403}
BENCHMARK OOS GOALS: {"completed_cycles": 3, "both_funded": 2, "mean_weighted_shortfall": 0.0006127591465635573}
FULL: {"cagr": 0.04061564248703475, "ann_vol": 0.06609626148043765, "sharpe": 0.635395261637049, "sharpe_excess": 0.48324515188754924, "max_drawdown": -0.1643026215789325, "total_return": 0.8890085493182132, "turnover": 1.959147199093231, "n_trades": 99}
BENCHMARK FULL: {"cagr": 0.08895203649005645, "ann_vol": 0.10482873316105006, "sharpe": 0.8655376539007084, "sharpe_excess": 0.7692174995431207, "max_drawdown": -0.2030675542290712, "total_return": 2.901744816980148, "turnover": 1.3534458620435608, "n_trades": 400}
FULL GOALS: {"completed_cycles": 8, "both_funded": 4, "mean_weighted_shortfall": 0.0022335364683485266}
BENCHMARK FULL GOALS: {"completed_cycles": 8, "both_funded": 6, "mean_weighted_shortfall": 0.000796535782766128}
LOOK_AHEAD_CHECK: prior-close decisions; open-only sizing; daily market data only; split-adjusted quotes and ex-date cash at close; IS prefix replay matches
PARAM_COMBOS_TRIED: 6
RUNTIME_SECONDS: 25.88
RESULTS_JSON: {"strategy": "884_goal_based_portfolio_selection_with_fixe", "data_range": {"start": "2009-01-02", "is_end": "2019-01-02", "end": "2025-01-02"}, "is": {"cagr": 0.04587847275400114, "ann_vol": 0.05692508816278146, "sharpe": 0.8165402948986822, "sharpe_excess": 0.7724441588757992, "max_drawdown": -0.08418017836786751, "total_return": 0.5649591820685076, "turnover": 2.005086381832017, "n_trades": 63}, "oos": {"cagr": 0.031905340961259965, "ann_vol": 0.07906752180406725, "sharpe": 0.4366555178987233, "sharpe_excess": 0.1490224284781585, "max_drawdown": -0.16430262157893338, "total_return": 0.20706569919695217, "turnover": 1.882602176728472, "n_trades": 36}, "full": {"cagr": 0.04061564248703475, "ann_vol": 0.06609626148043765, "sharpe": 0.635395261637049, "sharpe_excess": 0.48324515188754924, "max_drawdown": -0.1643026215789325, "total_return": 0.8890085493182132, "turnover": 1.959147199093231, "n_trades": 99}, "benchmark": {"cagr": 0.08895203649005645, "ann_vol": 0.10482873316105006, "sharpe": 0.8655376539007084, "sharpe_excess": 0.7692174995431207, "max_drawdown": -0.2030675542290712, "total_return": 2.901744816980148, "turnover": 1.3534458620435608, "n_trades": 400}}
```
