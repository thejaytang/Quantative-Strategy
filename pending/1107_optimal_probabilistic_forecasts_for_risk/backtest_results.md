# backtest_results — 1107_optimal_probabilistic_forecasts_for_risk

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C567；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/1107_optimal_probabilistic_forecasts_for_risk && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-29 15:18:07 CET；耗时：108s；退出码：0
- 日志路径：/workspace/investment-system/strategies/1107_optimal_probabilistic_forecasts_for_risk/logs/run_20261129_151807.log
- 日志 sha256：8b76ddc985562749889ed7c4b88fc870446da93a0abf93e5f6fd15cd063f83f6
- 全样本 n_trades：366
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-29T14:13:00.241968+00:00
PRICE_ADJUSTMENT: Yahoo split-adjusted OHLC, ex-date distributions reinvested at open
ROBUSTNESS (IS only)
  official_is: {"cagr": 0.10845218051761352, "ann_vol": 0.1503130219403285, "sharpe": 0.760483024875029, "sharpe_excess": 0.7279447027356928, "max_drawdown": -0.22480553103689238, "total_return": 3.417757583771201, "turnover": 3.599717473349657, "n_trades": 342}
  lookback_900: {"cagr": 0.10787968878428611, "ann_vol": 0.15098262707416016, "sharpe": 0.7543590988295612, "sharpe_excess": 0.7219953263202046, "max_drawdown": -0.22907546856191596, "total_return": 3.3849501663248542, "turnover": 3.680176485214173, "n_trades": 332}
  lookback_1100: {"cagr": 0.10946919745517492, "ann_vol": 0.15074050165663003, "sharpe": 0.764840784464715, "sharpe_excess": 0.7323980976894446, "max_drawdown": -0.22356700901834792, "total_return": 3.47660315811736, "turnover": 3.59767225077516, "n_trades": 332}
  gaussian_log_score: {"cagr": 0.11377380648004909, "ann_vol": 0.15152687494491665, "sharpe": 0.7872271768185947, "sharpe_excess": 0.7548696994038006, "max_drawdown": -0.2247127424090607, "total_return": 3.733843077986127, "turnover": 3.1062921630625664, "n_trades": 306}
  slippage_10_bps: {"cagr": 0.10566222027165084, "ann_vol": 0.1503094876050649, "sharpe": 0.7437265819537651, "sharpe_excess": 0.7112359354733705, "max_drawdown": -0.22914255639817693, "total_return": 3.26000323191954, "turnover": 3.5988684081756572, "n_trades": 342}
  official_is forecast diagnostics: {"equity_var_breach_rate": 0.052255225522552254, "equity_pinball_loss_pct": 0.13212744911730837, "vix_quantile_coverage": 0.7854785478547854, "vix_pinball_loss_points": 0.5247453988167514}
  gaussian_log_score forecast diagnostics: {"equity_var_breach_rate": 0.05418041804180418, "equity_pinball_loss_pct": 0.13127371149476572, "vix_quantile_coverage": 0.8322332233223322, "vix_pinball_loss_points": 0.5069253314715809}
PARAM_COMBOS_TRIED: 5
IS: {"cagr": 0.10845218051761352, "ann_vol": 0.1503130219403285, "sharpe": 0.760483024875029, "sharpe_excess": 0.7279447027356928, "max_drawdown": -0.22480553103689238, "total_return": 3.417757583771201, "turnover": 3.599717473349657, "n_trades": 342}
BENCHMARK SPY IS: {"cagr": 0.10943000946397752, "ann_vol": 0.20584226070475875, "sharpe": 0.6076336454849717, "sharpe_excess": 0.5838159244540384, "max_drawdown": -0.43186081168401225, "total_return": 3.4743222557835987, "turnover": 0.06927229454579639, "n_trades": 1}
OOS: {"cagr": 0.1821347589307305, "ann_vol": 0.13614975165793533, "sharpe": 1.2976513724868872, "sharpe_excess": 0.9510860979021217, "max_drawdown": -0.20079663439074735, "total_return": 0.6012088878179367, "turnover": 2.1561783281894953, "n_trades": 24}
BENCHMARK SPY OOS: {"cagr": 0.22105307815056663, "ann_vol": 0.1531074635036903, "sharpe": 1.3809106730017646, "sharpe_excess": 1.0725342944301708, "max_drawdown": -0.18753270723339743, "total_return": 0.7539893324720957, "turnover": 0.0, "n_trades": 0}
FULL: {"cagr": 0.12015400805054322, "ann_vol": 0.14808661951989083, "sharpe": 0.8406355758096969, "sharpe_excess": 0.7609606980765016, "max_drawdown": -0.22480553103689238, "total_return": 6.073752707359548, "turnover": 3.3641664367746156, "n_trades": 366}
BENCHMARK SPY FULL: {"cagr": 0.12692155221147083, "ann_vol": 0.19819229925119156, "sharpe": 0.702182213110645, "sharpe_excess": 0.6424993620006361, "max_drawdown": -0.43186081168401225, "total_return": 6.847913506686939, "turnover": 0.05796871414695413, "n_trades": 1}
FORECAST DIAGNOSTICS OOS: {"equity_var_breach_rate": 0.0380818053596615, "equity_pinball_loss_pct": 0.10933001796354919, "vix_quantile_coverage": 0.7912552891396333, "vix_pinball_loss_points": 0.5089376916532738}
RESULTS_JSON: {"strategy": "1107_optimal_probabilistic_forecasts_for_risk", "data_range": ["2008-09-24", "2025-12-31"], "is": {"cagr": 0.10845218051761352, "ann_vol": 0.1503130219403285, "sharpe": 0.760483024875029, "sharpe_excess": 0.7279447027356928, "max_drawdown": -0.22480553103689238, "total_return": 3.417757583771201, "turnover": 3.599717473349657, "n_trades": 342}, "oos": {"cagr": 0.1821347589307305, "ann_vol": 0.13614975165793533, "sharpe": 1.2976513724868872, "sharpe_excess": 0.9510860979021217, "max_drawdown": -0.20079663439074735, "total_return": 0.6012088878179367, "turnover": 2.1561783281894953, "n_trades": 24}, "full": {"cagr": 0.12015400805054322, "ann_vol": 0.14808661951989083, "sharpe": 0.8406355758096969, "sharpe_excess": 0.7609606980765016, "max_drawdown": -0.22480553103689238, "total_return": 6.073752707359548, "turnover": 3.3641664367746156, "n_trades": 366}, "benchmark": {"cagr": 0.12692155221147083, "ann_vol": 0.19819229925119156, "sharpe": 0.702182213110645, "sharpe_excess": 0.6424993620006361, "max_drawdown": -0.43186081168401225, "total_return": 6.847913506686939, "turnover": 0.05796871414695413, "n_trades": 1}}
```
