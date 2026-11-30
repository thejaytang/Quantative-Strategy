# backtest_results — 749_signature_trading_a_path_dependent_exten

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C298；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/749_signature_trading_a_path_dependent_exten && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-27 19:41:14 CET；耗时：2s；退出码：0
- 日志路径：/workspace/investment-system/strategies/749_signature_trading_a_path_dependent_exten/logs/run_20261127_194114.log
- 日志 sha256：6a2ab8e70b64595627e37118c4aae8fec50f9ef861b003f64efc3496ec5cd491
- 全样本 n_trades：6451
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-27T18:36:54+00:00
PRICE_ADJUSTMENT: Yahoo split-adjusted OHLC with causal ex-date total-return factors
ROBUSTNESS (pre-specified IS-only variants):
  lookback_sessions=45 {"cagr": 0.006975310937160861, "ann_vol": 0.09212668108508915, "sharpe": 0.12165179382534279, "sharpe_excess": 0.0810792914090474, "max_drawdown": -0.19863265699315236, "total_return": 0.04253099800085591, "turnover": 29.85179691501705, "n_trades": 3140}
  lookback_sessions=75 {"cagr": 0.003205002831943027, "ann_vol": 0.08978282624874663, "sharpe": 0.08066350343845081, "sharpe_excess": 0.03905791461134882, "max_drawdown": -0.1745423207633202, "total_return": 0.019358869843251858, "turnover": 21.958741843298426, "n_trades": 2610}
  risk_aversion=4.0 {"cagr": -0.0076041074499885175, "ann_vol": 0.09848740728730199, "sharpe": -0.028081228432310357, "sharpe_excess": -0.06592686035224155, "max_drawdown": -0.21052773929429258, "total_return": -0.04470818123348552, "turnover": 26.847355478320317, "n_trades": 3037}
  risk_aversion=8.0 {"cagr": 0.008534234045123545, "ann_vol": 0.09065221414149774, "sharpe": 0.13920604779133966, "sharpe_excess": 0.09794924437377742, "max_drawdown": -0.19961469307869195, "total_return": 0.052239442584085305, "turnover": 17.95326871509207, "n_trades": 2778}
  first_order_only {"cagr": 0.006225818533921679, "ann_vol": 0.08604213279824849, "sharpe": 0.1152870473814172, "sharpe_excess": 0.07184336768417217, "max_drawdown": -0.17240856670248061, "total_return": 0.03789004666713458, "turnover": 19.327301907340132, "n_trades": 2729}
  cost_and_slippage_x2 {"cagr": -0.008488853017958653, "ann_vol": 0.09416827089823834, "sharpe": -0.043272765541101856, "sharpe_excess": -0.08283753790657503, "max_drawdown": -0.20823382945625502, "total_return": -0.049800077525615216, "turnover": 22.129176763573692, "n_trades": 2970}
IS: {"cagr": 0.0025447846834960597, "ann_vol": 0.0942076927141247, "sharpe": 0.07425113139194953, "sharpe_excess": 0.03460272171927129, "max_drawdown": -0.20583245319906862, "total_return": 0.01534569646928663, "turnover": 22.140304975444142, "n_trades": 2970}
OOS: {"cagr": 0.10952875313892507, "ann_vol": 0.13512486817453992, "sharpe": 0.8369452967336506, "sharpe_excess": 0.6496690136039196, "max_drawdown": -0.20558683147484935, "total_return": 1.0665858159177128, "turnover": 24.41791905176271, "n_trades": 3481}
FULL: {"cagr": 0.05877690226332777, "ann_vol": 0.11803675901212154, "sharpe": 0.5430450244598996, "sharpe_excess": 0.4130327079787722, "max_drawdown": -0.20583245319906862, "total_return": 1.0982990145765004, "turnover": 23.366176771872485, "n_trades": 6451}
BENCHMARK: {"cagr": 0.07874771454020646, "ann_vol": 0.09288299255625204, "sharpe": 0.8626576077426689, "sharpe_excess": 0.6976803593263932, "max_drawdown": -0.22778013013535592, "total_return": 1.674082150906179, "turnover": 0.28319469549961485, "n_trades": 150}
BENCHMARK: Equal-weight SPY, TLT, GLD, same fill and cost rules
BENCHMARK_IS: {"cagr": 0.036109784673257206, "ann_vol": 0.07439106569053111, "sharpe": 0.5141089881011303, "sharpe_excess": 0.46378941892325515, "max_drawdown": -0.10488311404066764, "total_return": 0.23683675385673575, "turnover": 0.34024176235630016, "n_trades": 60}
BENCHMARK_OOS: {"cagr": 0.1167249054002566, "ann_vol": 0.10618213364424968, "sharpe": 1.0930116045019365, "sharpe_excess": 0.8549669428990052, "max_drawdown": -0.22778013013535603, "total_return": 1.162033221092282, "turnover": 0.23425090518507222, "n_trades": 90}
PARAM_COMBOS_TRIED: 7
RUN_STATUS: 已回测 | pending review
RESULTS_JSON: {"strategy": "749_signature_trading_a_path_dependent_exten", "data_range": ["2013-01-02", "2025-12-31"], "is": {"cagr": 0.0025447846834960597, "ann_vol": 0.0942076927141247, "sharpe": 0.07425113139194953, "sharpe_excess": 0.03460272171927129, "max_drawdown": -0.20583245319906862, "total_return": 0.01534569646928663, "turnover": 22.140304975444142, "n_trades": 2970}, "oos": {"cagr": 0.10952875313892507, "ann_vol": 0.13512486817453992, "sharpe": 0.8369452967336506, "sharpe_excess": 0.6496690136039196, "max_drawdown": -0.20558683147484935, "total_return": 1.0665858159177128, "turnover": 24.41791905176271, "n_trades": 3481}, "full": {"cagr": 0.05877690226332777, "ann_vol": 0.11803675901212154, "sharpe": 0.5430450244598996, "sharpe_excess": 0.4130327079787722, "max_drawdown": -0.20583245319906862, "total_return": 1.0982990145765004, "turnover": 23.366176771872485, "n_trades": 6451}, "benchmark": {"cagr": 0.07874771454020646, "ann_vol": 0.09288299255625204, "sharpe": 0.8626576077426689, "sharpe_excess": 0.6976803593263932, "max_drawdown": -0.22778013013535592, "total_return": 1.674082150906179, "turnover": 0.28319469549961485, "n_trades": 150}}
```
