# backtest_results — 974_portfolio_optimization_with_relative_tai

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C371；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/974_portfolio_optimization_with_relative_tai && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-28 16:24:15 CET；耗时：6s；退出码：0
- 日志路径：/workspace/investment-system/strategies/974_portfolio_optimization_with_relative_tai/logs/run_20261128_162415.log
- 日志 sha256：62bcad5982c822f65068d9970120408bf6cd9ad83436e0292e0fde8f6b58429f
- 全样本 n_trades：960
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-28T15:14:43+00:00
PRICE_ADJUSTMENT: Yahoo split-adjusted open/close with explicit ex-date cash distributions
ROBUSTNESS (IS only)
  lookback_short {"lookback_sessions": 441} {"cagr": 0.09808145995671924, "ann_vol": 0.1290811484082311, "sharpe": 0.7892613982171947, "sharpe_excess": 0.4391725655745199, "max_drawdown": -0.13154938056598664, "total_return": 0.18668497370671244, "turnover": 0.9193778877706246, "n_trades": 660}
  lookback_long {"lookback_sessions": 567} {"cagr": 0.09900352999596573, "ann_vol": 0.13073060153676425, "sharpe": 0.7873205608418816, "sharpe_excess": 0.4417313976160358, "max_drawdown": -0.13451888221777542, "total_return": 0.18850851823689485, "turnover": 0.7932319122857135, "n_trades": 660}
  market_tail_narrow {"market_tail": 0.04} {"cagr": 0.09649907554114634, "ann_vol": 0.12946585238716957, "sharpe": 0.7761495463414797, "sharpe_excess": 0.4271309547431446, "max_drawdown": -0.12848086846267337, "total_return": 0.18355850818988828, "turnover": 0.9258526205139032, "n_trades": 660}
  market_tail_wide {"market_tail": 0.06} {"cagr": 0.08353112071918978, "ann_vol": 0.129966540594362, "sharpe": 0.6820968613895289, "sharpe_excess": 0.33453813029909135, "max_drawdown": -0.13359547384973525, "total_return": 0.15807749277788075, "turnover": 0.888666570147557, "n_trades": 660}
  portfolio_tail_narrow {"portfolio_tail": 0.15} {"cagr": 0.09728174221903108, "ann_vol": 0.12972329045054262, "sharpe": 0.7803591434610345, "sharpe_excess": 0.4320240772630098, "max_drawdown": -0.12741417597954963, "total_return": 0.1851044289001469, "turnover": 0.9422758381911865, "n_trades": 660}
  portfolio_tail_wide {"portfolio_tail": 0.25} {"cagr": 0.08250309342287476, "ann_vol": 0.1300721423839131, "sharpe": 0.6743486201226258, "sharpe_excess": 0.3270805700944025, "max_drawdown": -0.13453530772697564, "total_return": 0.15606825955463366, "turnover": 0.8841736952394533, "n_trades": 660}
  higher_cost {"cost_bps": 10.0, "slippage_bps": 10.0} {"cagr": 0.09115100640721407, "ann_vol": 0.12999772694156858, "sharpe": 0.7358824370874152, "sharpe_excess": 0.3883354797012154, "max_drawdown": -0.13119486233299582, "total_return": 0.1730195099418841, "turnover": 0.9055685059365451, "n_trades": 660}
PARAM_COMBOS_TRIED: 8
MONTHLY_REBALANCES: 32
MAX_RISK_BUDGET_RESIDUAL: 2.91e-07
IS {"cagr": 0.09312942250281808, "ann_vol": 0.12996552587497287, "sharpe": 0.7499759371554788, "sharpe_excess": 0.4023324241774028, "max_drawdown": -0.13090613152435449, "total_return": 0.17691323049976893, "turnover": 0.9058456034981591, "n_trades": 660}
DIA IS {"cagr": 0.1368720232119407, "ann_vol": 0.14416859449914599, "sharpe": 0.9616833387294818, "sharpe_excess": 0.647713393351119, "max_drawdown": -0.15714587824494475, "total_return": 0.264494129952751, "turnover": 0.27304582619116236, "n_trades": 1}
OOS {"cagr": 0.2698122052289582, "ann_vol": 0.10640754858923147, "sharpe": 2.2987732029973063, "sharpe_excess": 1.9607428605002073, "max_drawdown": -0.06619468613002688, "total_return": 0.21909602798500405, "turnover": 0.3972546492638985, "n_trades": 300}
DIA OOS {"cagr": 0.10381511989841186, "ann_vol": 0.1247309273497693, "sharpe": 0.8540270662190812, "sharpe_excess": 0.566032466595001, "max_drawdown": -0.09496369622723766, "total_return": 0.08536728083830059, "turnover": 0.0, "n_trades": 0}
FULL {"cagr": 0.14543088249222924, "ann_vol": 0.12309732973004518, "sharpe": 1.1646767973950516, "sharpe_excess": 0.8207217920675275, "max_drawdown": -0.13090613152435449, "total_return": 0.43477024458526814, "turnover": 0.7471955894161287, "n_trades": 960}
DIA FULL {"cagr": 0.12645536886939235, "ann_vol": 0.13830881441893425, "sharpe": 0.9299820689999095, "sharpe_excess": 0.6237872764490812, "max_drawdown": -0.15714587824494475, "total_return": 0.3724405554628121, "turnover": 0.1878718296628744, "n_trades": 1}
已回测
RESULTS_JSON: {"strategy": "974_portfolio_optimization_with_relative_tai", "data_range": {"start": "2024-03-01", "end": "2026-10-30", "is_end": "2025-12-31", "warmup_start": "2021-10-01"}, "is": {"cagr": 0.09312942250281808, "ann_vol": 0.12996552587497287, "sharpe": 0.7499759371554788, "sharpe_excess": 0.4023324241774028, "max_drawdown": -0.13090613152435449, "total_return": 0.17691323049976893, "turnover": 0.9058456034981591, "n_trades": 660}, "oos": {"cagr": 0.2698122052289582, "ann_vol": 0.10640754858923147, "sharpe": 2.2987732029973063, "sharpe_excess": 1.9607428605002073, "max_drawdown": -0.06619468613002688, "total_return": 0.21909602798500405, "turnover": 0.3972546492638985, "n_trades": 300}, "full": {"cagr": 0.14543088249222924, "ann_vol": 0.12309732973004518, "sharpe": 1.1646767973950516, "sharpe_excess": 0.8207217920675275, "max_drawdown": -0.13090613152435449, "total_return": 0.43477024458526814, "turnover": 0.7471955894161287, "n_trades": 960}, "benchmark": {"is": {"cagr": 0.1368720232119407, "ann_vol": 0.14416859449914599, "sharpe": 0.9616833387294818, "sharpe_excess": 0.647713393351119, "max_drawdown": -0.15714587824494475, "total_return": 0.264494129952751, "turnover": 0.27304582619116236, "n_trades": 1}, "oos": {"cagr": 0.10381511989841186, "ann_vol": 0.1247309273497693, "sharpe": 0.8540270662190812, "sharpe_excess": 0.566032466595001, "max_drawdown": -0.09496369622723766, "total_return": 0.08536728083830059, "turnover": 0.0, "n_trades": 0}, "full": {"cagr": 0.12645536886939235, "ann_vol": 0.13830881441893425, "sharpe": 0.9299820689999095, "sharpe_excess": 0.6237872764490812, "max_drawdown": -0.15714587824494475, "total_return": 0.3724405554628121, "turnover": 0.1878718296628744, "n_trades": 1}}}
```
