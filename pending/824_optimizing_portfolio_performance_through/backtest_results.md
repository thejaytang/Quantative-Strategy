# backtest_results — 824_optimizing_portfolio_performance_through

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C384；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/824_optimizing_portfolio_performance_through && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-28 03:51:56 CET；耗时：6s；退出码：0
- 日志路径：/workspace/investment-system/strategies/824_optimizing_portfolio_performance_through/logs/run_20261128_035156.log
- 日志 sha256：b5645a6587b8cb1f2cf8d28441deaed98e9fb97d8aa74864056b441e0fce3434
- 全样本 n_trades：966
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-28T02:50:16+00:00
PRICE_ADJUSTMENT: yfinance split-adjusted OHLC plus ex-date open distribution reinvestment
ROBUSTNESS (in-sample only)
  lookback_sessions=210 {"cagr": 0.049973124190962004, "ann_vol": 0.08189665392057052, "sharpe": 0.6364731656057468, "sharpe_excess": 0.5852283334592547, "max_drawdown": -0.15350632585141877, "total_return": 0.6272177223563993, "turnover": 4.704806441183027, "n_trades": 605}
  lookback_sessions=294 {"cagr": 0.04603753341175132, "ann_vol": 0.08179076893972739, "sharpe": 0.5912810132857741, "sharpe_excess": 0.540317510695784, "max_drawdown": -0.1558419561393155, "total_return": 0.5673370699595806, "turnover": 3.8915630948013886, "n_trades": 583}
  clusters=2 {"cagr": 0.05658891168137248, "ann_vol": 0.08129110600485823, "sharpe": 0.7179369119325517, "sharpe_excess": 0.6661358833344916, "max_drawdown": -0.18903434312250889, "total_return": 0.7325310466916228, "turnover": 4.820563190768134, "n_trades": 527}
  clusters=4 {"cagr": 0.03230269348970727, "ann_vol": 0.08169287812683752, "sharpe": 0.4300949858810713, "sharpe_excess": 0.3790891106152868, "max_drawdown": -0.19338536399420148, "total_return": 0.3735720510187466, "turnover": 3.2992289354168216, "n_trades": 690}
  commission_and_slippage_x2 {"cagr": 0.052178356999744935, "ann_vol": 0.0820245556991531, "sharpe": 0.6612089703090409, "sharpe_excess": 0.610101400766013, "max_drawdown": -0.16828213997163544, "total_return": 0.6616632601586858, "turnover": 4.154501679212486, "n_trades": 605}
STRATEGY
  IS {"cagr": 0.054367580183999564, "ann_vol": 0.08200758556206968, "sharpe": 0.6866789093970613, "sharpe_excess": 0.6355356286042672, "max_drawdown": -0.1657231882592144, "total_return": 0.69650632877524, "turnover": 4.156717551610312, "n_trades": 605}
  OOS {"cagr": 0.06555545688222075, "ann_vol": 0.1210967951914011, "sharpe": 0.5853342683321213, "sharpe_excess": 0.3693716314011761, "max_drawdown": -0.27027662177737677, "total_return": 0.46223989867457616, "turnover": 4.893421666059151, "n_trades": 361}
  FULL {"cagr": 0.05854642490767681, "ann_vol": 0.09847720087049774, "sharpe": 0.6272793855872567, "sharpe_excess": 0.5012550429762338, "max_drawdown": -0.2702766217773769, "total_return": 1.4806992422890923, "turnover": 4.432798516965393, "n_trades": 966}
BENCHMARK monthly equal weight
  IS {"cagr": 0.06685547614393017, "ann_vol": 0.0880353784746443, "sharpe": 0.7792243507935162, "sharpe_excess": 0.731231856876681, "max_drawdown": -0.14025641628393637, "total_return": 0.9081380300370103, "turnover": 0.41814131311844704, "n_trades": 1200}
  OOS {"cagr": 0.07100635220846363, "ann_vol": 0.12147058853504089, "sharpe": 0.6257574640431416, "sharpe_excess": 0.41040307386320435, "max_drawdown": -0.22175541650293606, "total_return": 0.5075766086630784, "turnover": 0.3230026938665116, "n_trades": 720}
  FULL {"cagr": 0.06840913503418267, "ann_vol": 0.10184474223016016, "sharpe": 0.7008403033139258, "sharpe_excess": 0.5787918487211309, "max_drawdown": -0.22175541650293606, "total_return": 1.876664260184259, "turnover": 0.38248797369699605, "n_trades": 1920}
PARAM_COMBOS_TRIED: 6
RESULTS_JSON: {"strategy": "824_optimizing_portfolio_performance_through", "data_range": {"start": "2010-01-04", "end": "2025-12-31"}, "is": {"cagr": 0.054367580183999564, "ann_vol": 0.08200758556206968, "sharpe": 0.6866789093970613, "sharpe_excess": 0.6355356286042672, "max_drawdown": -0.1657231882592144, "total_return": 0.69650632877524, "turnover": 4.156717551610312, "n_trades": 605}, "oos": {"cagr": 0.06555545688222075, "ann_vol": 0.1210967951914011, "sharpe": 0.5853342683321213, "sharpe_excess": 0.3693716314011761, "max_drawdown": -0.27027662177737677, "total_return": 0.46223989867457616, "turnover": 4.893421666059151, "n_trades": 361}, "full": {"cagr": 0.05854642490767681, "ann_vol": 0.09847720087049774, "sharpe": 0.6272793855872567, "sharpe_excess": 0.5012550429762338, "max_drawdown": -0.2702766217773769, "total_return": 1.4806992422890923, "turnover": 4.432798516965393, "n_trades": 966}, "benchmark": {"is": {"cagr": 0.06685547614393017, "ann_vol": 0.0880353784746443, "sharpe": 0.7792243507935162, "sharpe_excess": 0.731231856876681, "max_drawdown": -0.14025641628393637, "total_return": 0.9081380300370103, "turnover": 0.41814131311844704, "n_trades": 1200}, "oos": {"cagr": 0.07100635220846363, "ann_vol": 0.12147058853504089, "sharpe": 0.6257574640431416, "sharpe_excess": 0.41040307386320435, "max_drawdown": -0.22175541650293606, "total_return": 0.5075766086630784, "turnover": 0.3230026938665116, "n_trades": 720}, "full": {"cagr": 0.06840913503418267, "ann_vol": 0.10184474223016016, "sharpe": 0.7008403033139258, "sharpe_excess": 0.5787918487211309, "max_drawdown": -0.22175541650293606, "total_return": 1.876664260184259, "turnover": 0.38248797369699605, "n_trades": 1920}}}
```
