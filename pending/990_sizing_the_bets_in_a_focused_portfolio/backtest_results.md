# backtest_results — 990_sizing_the_bets_in_a_focused_portfolio

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C403；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/990_sizing_the_bets_in_a_focused_portfolio && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-28 17:16:42 CET；耗时：2s；退出码：0
- 日志路径：/workspace/investment-system/strategies/990_sizing_the_bets_in_a_focused_portfolio/logs/run_20261128_171642.log
- 日志 sha256：f9e983b1575410c9750edf282a8533a07509b1e78c2e0679f156f48f8ab845f6
- 全样本 n_trades：255
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-28T16:07:00.516003+00:00
PRICE_ADJUSTMENT: yfinance auto_adjust=False, split-adjusted open/close; explicit ex-date distributions reinvested at the open
ROBUSTNESS: IS only
IS default {"cagr": 0.18183211237055708, "ann_vol": 0.16835936645178723, "sharpe": 1.0768557861446937, "sharpe_excess": 1.0450467754506199, "max_drawdown": -0.25236964623191027, "total_return": 2.7957238733935386, "turnover": 1.2580739681156494, "n_trades": 140}
IS loss_budget_probability=0.04 cost_bps=5 slippage_bps=5 {"cagr": 0.18166689376276168, "ann_vol": 0.16710484611850587, "sharpe": 1.0828470068883493, "sharpe_excess": 1.0507867659504917, "max_drawdown": -0.2523696462319107, "total_return": 2.7914892654305223, "turnover": 1.182975129447265, "n_trades": 146}
IS loss_budget_probability=0.06 cost_bps=5 slippage_bps=5 {"cagr": 0.18134527778531861, "ann_vol": 0.1685720240746397, "sharpe": 1.0732642869461804, "sharpe_excess": 1.0415019100022618, "max_drawdown": -0.25236964623191094, "total_return": 2.783257991195676, "turnover": 1.2733172132992445, "n_trades": 140}
IS without_eq14 cost_bps=5 slippage_bps=5 {"cagr": 0.1813452777853226, "ann_vol": 0.16857202407463998, "sharpe": 1.07326428694619, "sharpe_excess": 1.041501910002271, "max_drawdown": -0.2523696462319074, "total_return": 2.783257991195781, "turnover": 1.2733172132992463, "n_trades": 140}
IS higher_cost_and_slippage cost_bps=15 slippage_bps=15 {"cagr": 0.1788608047775042, "ann_vol": 0.16832306760735186, "sharpe": 1.0620870277803283, "sharpe_excess": 1.0302788399710439, "max_drawdown": -0.25236964623191105, "total_return": 2.7201966807347917, "turnover": 1.2576942701396587, "n_trades": 140}
PARAM_COMBOS_TRIED: 5
LOOK_AHEAD_CHECK: close-only trailing signals, later open sizing and fills, ex-date distributions and split-adjusted units, fixed defaults, exact IS prefix match
STATUS: 已回测，待审
STRATEGY IS {"cagr": 0.18183211237055708, "ann_vol": 0.16835936645178723, "sharpe": 1.0768557861446937, "sharpe_excess": 1.0450467754506199, "max_drawdown": -0.25236964623191027, "total_return": 2.7957238733935386, "turnover": 1.2580739681156494, "n_trades": 140}
BENCHMARK SPY IS {"cagr": 0.14522483078868564, "ann_vol": 0.1279122401535209, "sharpe": 1.124433500759608, "sharpe_excess": 1.082725575696527, "max_drawdown": -0.19351847234803554, "total_return": 1.9525092898796328, "turnover": 0.12512338556076133, "n_trades": 1}
STRATEGY OOS {"cagr": 0.19212633317804273, "ann_vol": 0.22531864267831436, "sharpe": 0.8928011459247265, "sharpe_excess": 0.776544603751443, "max_drawdown": -0.2814819598653886, "total_return": 1.8623466135888287, "turnover": 1.4694871659335627, "n_trades": 115}
BENCHMARK SPY OOS {"cagr": 0.15035271956882257, "ann_vol": 0.20744531436948355, "sharpe": 0.7793599405271038, "sharpe_excess": 0.6531625108342868, "max_drawdown": -0.3372273754869104, "total_return": 1.312174299125274, "turnover": 0.0, "n_trades": 0}
STRATEGY FULL {"cagr": 0.18623132141064347, "ann_vol": 0.19478203996241036, "sharpe": 0.9744713952941737, "sharpe_excess": 0.9011763164574679, "max_drawdown": -0.28148195986538815, "total_return": 9.86467737512633, "turnover": 1.3486453039990058, "n_trades": 255}
BENCHMARK SPY FULL {"cagr": 0.1474188602783637, "ann_vol": 0.16667154402663628, "sharpe": 0.9088179667311433, "sharpe_excess": 0.8232848277037207, "max_drawdown": -0.3372273754869104, "total_return": 5.82671609798828, "turnover": 0.07151938970120789, "n_trades": 1}
RESULTS_JSON: {"strategy": "990_ sizing_the_bets_in_a_focused_portfolio", "data_range": {"start": "2012-01-03", "end": "2025-12-31"}, "is": {"cagr": 0.18183211237055708, "ann_vol": 0.16835936645178723, "sharpe": 1.0768557861446937, "sharpe_excess": 1.0450467754506199, "max_drawdown": -0.25236964623191027, "total_return": 2.7957238733935386, "turnover": 1.2580739681156494, "n_trades": 140}, "oos": {"cagr": 0.19212633317804273, "ann_vol": 0.22531864267831436, "sharpe": 0.8928011459247265, "sharpe_excess": 0.776544603751443, "max_drawdown": -0.2814819598653886, "total_return": 1.8623466135888287, "turnover": 1.4694871659335627, "n_trades": 115}, "full": {"cagr": 0.18623132141064347, "ann_vol": 0.19478203996241036, "sharpe": 0.9744713952941737, "sharpe_excess": 0.9011763164574679, "max_drawdown": -0.28148195986538815, "total_return": 9.86467737512633, "turnover": 1.3486453039990058, "n_trades": 255}, "benchmark": {"ticker": "SPY", "is": {"cagr": 0.14522483078868564, "ann_vol": 0.1279122401535209, "sharpe": 1.124433500759608, "sharpe_excess": 1.082725575696527, "max_drawdown": -0.19351847234803554, "total_return": 1.9525092898796328, "turnover": 0.12512338556076133, "n_trades": 1}, "oos": {"cagr": 0.15035271956882257, "ann_vol": 0.20744531436948355, "sharpe": 0.7793599405271038, "sharpe_excess": 0.6531625108342868, "max_drawdown": -0.3372273754869104, "total_return": 1.312174299125274, "turnover": 0.0, "n_trades": 0}, "full": {"cagr": 0.1474188602783637, "ann_vol": 0.16667154402663628, "sharpe": 0.9088179667311433, "sharpe_excess": 0.8232848277037207, "max_drawdown": -0.3372273754869104, "total_return": 5.82671609798828, "turnover": 0.07151938970120789, "n_trades": 1}}}
```
