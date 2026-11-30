# backtest_results — 516_competitive_optimal_portfolio_selection

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C139；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/516_competitive_optimal_portfolio_selection && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-27 09:11:33 CET；耗时：1s；退出码：0
- 日志路径：/workspace/investment-system/strategies/516_competitive_optimal_portfolio_selection/logs/run_20261127_091133.log
- 日志 sha256：7eba1854aa52db6ffb4d1e99ff9ae85308c09861a974972b16f6dd4af8e4d7a2
- 全样本 n_trades：623
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-27T08:10:53+00:00
PRICE_ADJUSTMENT: yfinance auto_adjust=True, split- and distribution-adjusted close (total return)
IS: 2009-01-02 to 2017-12-29
OOS: 2018-01-02 to 2025-12-31
ROBUSTNESS (IS only)
{"case": "default", "parameters": {"lookback_sessions": 252, "risk_aversion": 10.0, "peer_weight": 1.0, "cost_bps": 3.0, "slippage_bps": 2.0}, "is": {"cagr": 0.09000280910958214, "ann_vol": 0.17705210829986326, "sharpe": 0.5756285149671779, "sharpe_excess": 0.5709602180302316, "max_drawdown": -0.2675883122323325, "total_return": 1.169801274521749, "turnover": 8.37180822576396, "n_trades": 341}}
{"case": "lookback_sessions=189", "parameters": {"lookback_sessions": 189, "risk_aversion": 10.0, "peer_weight": 1.0, "cost_bps": 3.0, "slippage_bps": 2.0}, "is": {"cagr": 0.11124792616523371, "ann_vol": 0.17524516140248286, "sharpe": 0.6899337745359592, "sharpe_excess": 0.6851001172829385, "max_drawdown": -0.23136392904066916, "total_return": 1.5809172273413137, "turnover": 8.810923311731159, "n_trades": 313}}
{"case": "lookback_sessions=315", "parameters": {"lookback_sessions": 315, "risk_aversion": 10.0, "peer_weight": 1.0, "cost_bps": 3.0, "slippage_bps": 2.0}, "is": {"cagr": 0.10954200029365868, "ann_vol": 0.17212274464435867, "sharpe": 0.6903196025108156, "sharpe_excess": 0.6853286482269524, "max_drawdown": -0.2374149815520603, "total_return": 1.5455214703230982, "turnover": 7.43434105693298, "n_trades": 365}}
{"case": "risk_aversion=7.5", "parameters": {"lookback_sessions": 252, "risk_aversion": 7.5, "peer_weight": 1.0, "cost_bps": 3.0, "slippage_bps": 2.0}, "is": {"cagr": 0.08058224163022865, "ann_vol": 0.17859574076678694, "sharpe": 0.5235923817468585, "sharpe_excess": 0.5189981375521807, "max_drawdown": -0.27593888053821825, "total_return": 1.006942863597744, "turnover": 8.868440120200956, "n_trades": 315}}
{"case": "risk_aversion=12.5", "parameters": {"lookback_sessions": 252, "risk_aversion": 12.5, "peer_weight": 1.0, "cost_bps": 3.0, "slippage_bps": 2.0}, "is": {"cagr": 0.10131041995920476, "ann_vol": 0.17555194715875608, "sharpe": 0.6378308105221684, "sharpe_excess": 0.6330652368928907, "max_drawdown": -0.25635827495398833, "total_return": 1.3807172220316555, "turnover": 7.842480257499738, "n_trades": 374}}
{"case": "peer_weight=0.8", "parameters": {"lookback_sessions": 252, "risk_aversion": 10.0, "peer_weight": 0.8, "cost_bps": 3.0, "slippage_bps": 2.0}, "is": {"cagr": 0.08683744867473653, "ann_vol": 0.17030572753284626, "sharpe": 0.5744596282311083, "sharpe_excess": 0.5695534184798748, "max_drawdown": -0.25366800577808546, "total_return": 1.1138161767941814, "turnover": 8.475191882385012, "n_trades": 359}}
{"case": "peer_weight=0.9", "parameters": {"lookback_sessions": 252, "risk_aversion": 10.0, "peer_weight": 0.9, "cost_bps": 3.0, "slippage_bps": 2.0}, "is": {"cagr": 0.08771152535043014, "ann_vol": 0.1736840111548458, "sharpe": 0.5712673371673306, "sharpe_excess": 0.5664820167175134, "max_drawdown": -0.263206323576631, "total_return": 1.1291460021982878, "turnover": 8.451522258874071, "n_trades": 359}}
{"case": "higher_friction", "parameters": {"lookback_sessions": 252, "risk_aversion": 10.0, "peer_weight": 1.0, "cost_bps": 10.0, "slippage_bps": 10.0}, "is": {"cagr": 0.07639725349868831, "ann_vol": 0.17703010697360272, "sharpe": 0.5047073855325926, "sharpe_excess": 0.5001215180863562, "max_drawdown": -0.2695952558196021, "total_return": 0.9381487308861776, "turnover": 8.365599237231232, "n_trades": 341}}
PARAM_COMBOS_TRIED: 8
STRATEGY IS: {"cagr": 0.09000280910958214, "ann_vol": 0.17705210829986326, "sharpe": 0.5756285149671779, "sharpe_excess": 0.5709602180302316, "max_drawdown": -0.2675883122323325, "total_return": 1.169801274521749, "turnover": 8.37180822576396, "n_trades": 341}
STRATEGY OOS: {"cagr": 0.17809163825080732, "ann_vol": 0.22328749454321617, "sharpe": 0.8486151728644885, "sharpe_excess": 0.7397186519486403, "max_drawdown": -0.311532276059336, "total_return": 2.713932825474879, "turnover": 5.044385876288534, "n_trades": 282}
STRATEGY FULL: {"cagr": 0.13064765999110173, "ann_vol": 0.2001264061617151, "sharpe": 0.7150472925842354, "sharpe_excess": 0.6557431815515461, "max_drawdown": -0.3115322760593361, "total_return": 7.058496178203557, "turnover": 6.8043226530450704, "n_trades": 623}
BENCHMARK SPY IS: {"cagr": 0.14783854907517435, "ann_vol": 0.16374353357213742, "sharpe": 0.924258260801215, "sharpe_excess": 0.9186878277251765, "max_drawdown": -0.27131715811086876, "total_return": 2.453357511914628, "turnover": 0.11119706671184665, "n_trades": 1}
BENCHMARK SPY OOS: {"cagr": 0.1420154151211377, "ann_vol": 0.19456077178067036, "sharpe": 0.7824196576319709, "sharpe_excess": 0.6574560876950102, "max_drawdown": -0.33717270361192986, "total_return": 1.8953495584691673, "turnover": 0.0, "n_trades": 0}
BENCHMARK SPY FULL: {"cagr": 0.1450916912079372, "ann_vol": 0.17887796689147228, "sharpe": 0.8483906953358531, "sharpe_excess": 0.7818744968857807, "max_drawdown": -0.33717270361192975, "total_return": 8.998677147358194, "turnover": 0.05881423715401845, "n_trades": 1}
RESULTS_JSON: {"strategy": "516_ competitive_optimal_portfolio_selection", "data_range": {"start": "2009-01-02", "end": "2025-12-31"}, "is": {"cagr": 0.09000280910958214, "ann_vol": 0.17705210829986326, "sharpe": 0.5756285149671779, "sharpe_excess": 0.5709602180302316, "max_drawdown": -0.2675883122323325, "total_return": 1.169801274521749, "turnover": 8.37180822576396, "n_trades": 341}, "oos": {"cagr": 0.17809163825080732, "ann_vol": 0.22328749454321617, "sharpe": 0.8486151728644885, "sharpe_excess": 0.7397186519486403, "max_drawdown": -0.311532276059336, "total_return": 2.713932825474879, "turnover": 5.044385876288534, "n_trades": 282}, "full": {"cagr": 0.13064765999110173, "ann_vol": 0.2001264061617151, "sharpe": 0.7150472925842354, "sharpe_excess": 0.6557431815515461, "max_drawdown": -0.3115322760593361, "total_return": 7.058496178203557, "turnover": 6.8043226530450704, "n_trades": 623}, "benchmark": {"cagr": 0.1450916912079372, "ann_vol": 0.17887796689147228, "sharpe": 0.8483906953358531, "sharpe_excess": 0.7818744968857807, "max_drawdown": -0.33717270361192975, "total_return": 8.998677147358194, "turnover": 0.05881423715401845, "n_trades": 1}}
```
