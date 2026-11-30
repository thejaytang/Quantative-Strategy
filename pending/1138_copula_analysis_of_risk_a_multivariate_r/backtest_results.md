# backtest_results — 1138_copula_analysis_of_risk_a_multivariate_r

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C598；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/1138_copula_analysis_of_risk_a_multivariate_r && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-29 15:42:42 CET；耗时：7s；退出码：0
- 日志路径：/workspace/investment-system/strategies/1138_copula_analysis_of_risk_a_multivariate_r/logs/run_20261129_154242.log
- 日志 sha256：79ba33ae18d3d441256b7c233cb748841551e4381d605c828974db03539ebb85
- 全样本 n_trades：6579
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-29T14:39:46+00:00
PRICE_ADJUSTMENT: Yahoo split-adjusted Open/Close; explicit ex-date distributions
PRICE_DATA_RANGE: 2008-01-02 to 2025-12-31
ROBUSTNESS (IS only)
  lookback_189: {"cagr": 0.10375246212546241, "ann_vol": 0.09564047771153618, "sharpe": 1.0802879772967087, "sharpe_excess": 1.0246929547837285, "max_drawdown": -0.1163787546031474, "total_return": 1.1993430740471651, "turnover": 4.446300639553096, "n_trades": 3762}
  lookback_315: {"cagr": 0.09278306405478531, "ann_vol": 0.09621479116369007, "sharpe": 0.9705700941540711, "sharpe_excess": 0.9154226565975082, "max_drawdown": -0.15658690544289777, "total_return": 1.0307665229716254, "turnover": 4.621380324748876, "n_trades": 3762}
  friction_2x: {"cagr": 0.09271958264618507, "ann_vol": 0.09566310188208992, "sharpe": 0.9750069086298264, "sharpe_excess": 0.9194807573125207, "max_drawdown": -0.1362844912944322, "total_return": 1.029824824358427, "turnover": 4.652279816874197, "n_trades": 3762}
已回测 | pending review
IS: {"cagr": 0.09628464181304808, "ann_vol": 0.09569354214161811, "sharpe": 1.0087770004412284, "sharpe_excess": 0.9532515088924934, "max_drawdown": -0.13084655360779396, "total_return": 1.0833053840726965, "turnover": 4.653100771264301, "n_trades": 3762}
BENCHMARK (weekly equal weight) IS: {"cagr": 0.1329749982760966, "ann_vol": 0.12193900745204701, "sharpe": 1.0851396449263764, "sharpe_excess": 1.0414053378743569, "max_drawdown": -0.18456286194763072, "total_return": 1.7095799494563773, "turnover": 0.6145006525944537, "n_trades": 3762}
OOS: {"cagr": 0.09240337328614512, "ann_vol": 0.13328823856413152, "sharpe": 0.729918967907451, "sharpe_excess": 0.5336177426956095, "max_drawdown": -0.18661644021120738, "total_return": 0.6970277374906448, "turnover": 3.864730171414001, "n_trades": 2817}
BENCHMARK (weekly equal weight) OOS: {"cagr": 0.12511283220309033, "ann_vol": 0.19873388111671006, "sharpe": 0.6931131085939212, "sharpe_excess": 0.5613857501667884, "max_drawdown": -0.36912082232723054, "total_return": 1.0247146794802906, "turnover": 0.7416931461680324, "n_trades": 2817}
FULL: {"cagr": 0.09462018553032947, "ann_vol": 0.11331908021323034, "sharpe": 0.8547315593087011, "sharpe_excess": 0.7290437701629976, "max_drawdown": -0.1866164402112076, "total_return": 2.5354270224349533, "turnover": 4.315355639282979, "n_trades": 6579}
BENCHMARK (weekly equal weight) FULL: {"cagr": 0.12960007043829957, "ann_vol": 0.15940809757629137, "sharpe": 0.8446536457834425, "sharpe_excess": 0.7552202298442274, "max_drawdown": -0.3691208223272304, "total_return": 4.486126298889823, "turnover": 0.6689910731367709, "n_trades": 6579}
LOOK_AHEAD_CHECK: weekly close signal, later open sizing and fills; session-date distributions; split-only quotes and same-date distribution returns; IS-only sensitivity and causal rolling fits
PARAM_COMBOS_TRIED: 4
RESULTS_JSON: {"strategy": "1138_copula_analysis_of_risk_a_multivariate_r", "data_range": ["2012-01-03", "2025-12-31"], "is": {"cagr": 0.09628464181304808, "ann_vol": 0.09569354214161811, "sharpe": 1.0087770004412284, "sharpe_excess": 0.9532515088924934, "max_drawdown": -0.13084655360779396, "total_return": 1.0833053840726965, "turnover": 4.653100771264301, "n_trades": 3762}, "oos": {"cagr": 0.09240337328614512, "ann_vol": 0.13328823856413152, "sharpe": 0.729918967907451, "sharpe_excess": 0.5336177426956095, "max_drawdown": -0.18661644021120738, "total_return": 0.6970277374906448, "turnover": 3.864730171414001, "n_trades": 2817}, "full": {"cagr": 0.09462018553032947, "ann_vol": 0.11331908021323034, "sharpe": 0.8547315593087011, "sharpe_excess": 0.7290437701629976, "max_drawdown": -0.1866164402112076, "total_return": 2.5354270224349533, "turnover": 4.315355639282979, "n_trades": 6579}, "benchmark": {"cagr": 0.12960007043829957, "ann_vol": 0.15940809757629137, "sharpe": 0.8446536457834425, "sharpe_excess": 0.7552202298442274, "max_drawdown": -0.3691208223272304, "total_return": 4.486126298889823, "turnover": 0.6689910731367709, "n_trades": 6579}}
```
