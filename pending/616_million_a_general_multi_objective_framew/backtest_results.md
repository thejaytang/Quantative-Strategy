# backtest_results — 616_million_a_general_multi_objective_framew

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C207；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/616_million_a_general_multi_objective_framew && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-27 18:28:30 CET；耗时：33s；退出码：0
- 日志路径：/workspace/investment-system/strategies/616_million_a_general_multi_objective_framew/logs/run_20261127_182830.log
- 日志 sha256：471a714f21999ce0d28d489f91f3ecf1ed86c477974a42f1ef1dc1b2f123b659
- 全样本 n_trades：1044
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-27T17:21:28+00:00
PRICE_ADJUSTMENT: yfinance auto_adjust, split- and distribution-adjusted open/close
ROBUSTNESS: in-sample only, fixed default and one change per trial
  default {"cagr": 0.09903824013820461, "ann_vol": 0.15111443654173204, "sharpe": 0.7010450031177873, "sharpe_excess": 0.6201592172268555, "max_drawdown": -0.3857857358929001, "total_return": 2.4055710989270276, "turnover": 5.403988688275103, "n_trades": 893}
  momentum_sessions=45 {"cagr": 0.1118324307262335, "ann_vol": 0.15243783386458543, "sharpe": 0.7722306536407416, "sharpe_excess": 0.6920080743318983, "max_drawdown": -0.3875370779133569, "total_return": 2.957447985062003, "turnover": 6.880310933538801, "n_trades": 943}
  momentum_sessions=75 {"cagr": 0.09811237270334683, "ann_vol": 0.15094829549073216, "sharpe": 0.6960647799420168, "sharpe_excess": 0.6151361534824344, "max_drawdown": -0.3910024163053899, "total_return": 2.368530025368291, "turnover": 4.784758269449956, "n_trades": 910}
  target_annual_volatility=0.11 {"cagr": 0.10379415025035543, "ann_vol": 0.14404157488146502, "sharpe": 0.7580268434746436, "sharpe_excess": 0.6731858177111122, "max_drawdown": -0.3464092897659171, "total_return": 2.6018365478735714, "turnover": 4.596236833593406, "n_trades": 972}
  target_annual_volatility=0.15 {"cagr": 0.09978507765979261, "ann_vol": 0.15567989315539782, "sharpe": 0.6894213203707863, "sharpe_excess": 0.6109142810556275, "max_drawdown": -0.39723230413918886, "total_return": 2.4357232630935433, "turnover": 6.095075885035223, "n_trades": 867}
  cost_and_slippage_x2 {"cagr": 0.0960723231656242, "ann_vol": 0.15113560146266597, "sharpe": 0.6830830782377209, "sharpe_excess": 0.6022197968350258, "max_drawdown": -0.38614324382766163, "total_return": 2.2882225061623243, "turnover": 5.402772702670129, "n_trades": 893}
IS {"cagr": 0.09903824013820461, "ann_vol": 0.15111443654173204, "sharpe": 0.7010450031177873, "sharpe_excess": 0.6201592172268555, "max_drawdown": -0.3857857358929001, "total_return": 2.4055710989270276, "turnover": 5.403988688275103, "n_trades": 893}
SPY IS {"cagr": 0.14510700439949398, "ann_vol": 0.16435010919688367, "sharpe": 0.9071524395709712, "sharpe_excess": 0.8329101789736905, "max_drawdown": -0.3371728189633809, "total_return": 4.802268585541414, "turnover": 0.07702570732982131, "n_trades": 1}
OOS {"cagr": 0.21406285189663588, "ann_vol": 0.15422528863771276, "sharpe": 1.3347549334305266, "sharpe_excess": 1.08353607765148, "max_drawdown": -0.16886636947429434, "total_return": 0.4237681557383972, "turnover": 8.056568291297754, "n_trades": 151}
SPY OOS {"cagr": 0.16212469618898573, "ann_vol": 0.168213828426188, "sharpe": 0.976704381367009, "sharpe_excess": 0.746004618360504, "max_drawdown": -0.18755237333914487, "total_return": 0.31478029806121577, "turnover": 0.0, "n_trades": 0}
FULL {"cagr": 0.11258641571785777, "ann_vol": 0.15149395908713767, "sharpe": 0.7804699402018754, "sharpe_excess": 0.6782650001787339, "max_drawdown": -0.3857857358929001, "total_return": 3.8487436827553223, "turnover": 5.730492855018841, "n_trades": 1044}
SPY FULL {"cagr": 0.14718817673213236, "ann_vol": 0.16480798327984547, "sharpe": 0.9159879315147121, "sharpe_excess": 0.8220709951758958, "max_drawdown": -0.3371728189633809, "total_return": 6.628708420329396, "turnover": 0.06754466692639198, "n_trades": 1}
LOOK_AHEAD_CHECK: close-to-later-open signal; matured labels; no delayed-release inputs; adjusted ratios; identical full and truncated in-sample paths
PARAM_COMBOS_TRIED: 6
STATUS: 已回测 / pending review
RESULTS_JSON: {"strategy": "616_ million_a_general_multi_objective_framew", "data_range": ["2012-01-03", "2026-10-30"], "is": {"cagr": 0.09903824013820461, "ann_vol": 0.15111443654173204, "sharpe": 0.7010450031177873, "sharpe_excess": 0.6201592172268555, "max_drawdown": -0.3857857358929001, "total_return": 2.4055710989270276, "turnover": 5.403988688275103, "n_trades": 893}, "oos": {"cagr": 0.21406285189663588, "ann_vol": 0.15422528863771276, "sharpe": 1.3347549334305266, "sharpe_excess": 1.08353607765148, "max_drawdown": -0.16886636947429434, "total_return": 0.4237681557383972, "turnover": 8.056568291297754, "n_trades": 151}, "full": {"cagr": 0.11258641571785777, "ann_vol": 0.15149395908713767, "sharpe": 0.7804699402018754, "sharpe_excess": 0.6782650001787339, "max_drawdown": -0.3857857358929001, "total_return": 3.8487436827553223, "turnover": 5.730492855018841, "n_trades": 1044}, "benchmark": {"ticker": "SPY", "is": {"cagr": 0.14510700439949398, "ann_vol": 0.16435010919688367, "sharpe": 0.9071524395709712, "sharpe_excess": 0.8329101789736905, "max_drawdown": -0.3371728189633809, "total_return": 4.802268585541414, "turnover": 0.07702570732982131, "n_trades": 1}, "oos": {"cagr": 0.16212469618898573, "ann_vol": 0.168213828426188, "sharpe": 0.976704381367009, "sharpe_excess": 0.746004618360504, "max_drawdown": -0.18755237333914487, "total_return": 0.31478029806121577, "turnover": 0.0, "n_trades": 0}, "full": {"cagr": 0.14718817673213236, "ann_vol": 0.16480798327984547, "sharpe": 0.9159879315147121, "sharpe_excess": 0.8220709951758958, "max_drawdown": -0.3371728189633809, "total_return": 6.628708420329396, "turnover": 0.06754466692639198, "n_trades": 1}}}
```
