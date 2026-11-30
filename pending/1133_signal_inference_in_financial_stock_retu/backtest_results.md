# backtest_results — 1133_signal_inference_in_financial_stock_retu

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C593；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/1133_signal_inference_in_financial_stock_retu && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-29 15:39:06 CET；耗时：3s；退出码：0
- 日志路径：/workspace/investment-system/strategies/1133_signal_inference_in_financial_stock_retu/logs/run_20261129_153906.log
- 日志 sha256：f73f24fcaf8709e132a9f8f7b3c7e5dac282b7a958d30d78142f487dd3a99a99
- 全样本 n_trades：5231
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-29T14:36:13+00:00
PRICE_ADJUSTMENT: Yahoo split-adjusted Open and Close with explicit ex-date cash distributions
ROBUSTNESS (IS only)
ROBUSTNESS default: {"cagr": 0.12751640335807002, "ann_vol": 0.22403973620313142, "sharpe": 0.649824624356398, "sharpe_excess": 0.6076446610555198, "max_drawdown": -0.43516325492691255, "total_return": 0.8214091219010846, "turnover": 4.8330826230001795, "n_trades": 2784, "rebalance_weeks": 261, "edge_weeks": 219, "edge_modes": 341}
ROBUSTNESS lookback_100: {"cagr": 0.12807500473645628, "ann_vol": 0.224431897758358, "sharpe": 0.6512135969197935, "sharpe_excess": 0.6091252506040487, "max_drawdown": -0.42875966321048653, "total_return": 0.8259218765854444, "turnover": 5.8194949402102285, "n_trades": 2831, "rebalance_weeks": 261, "edge_weeks": 210, "edge_modes": 363}
ROBUSTNESS lookback_140: {"cagr": 0.12509418704341546, "ann_vol": 0.22277925612932384, "sharpe": 0.6425334473309946, "sharpe_excess": 0.6001105443728884, "max_drawdown": -0.4311615939143961, "total_return": 0.8019439324370883, "turnover": 4.219264272382624, "n_trades": 2742, "rebalance_weeks": 261, "edge_weeks": 190, "edge_modes": 269}
ROBUSTNESS plain_mp_clipping: {"cagr": 0.12754183255769425, "ann_vol": 0.22406766949022255, "sharpe": 0.6498744367870231, "sharpe_excess": 0.6076993644714491, "max_drawdown": -0.43564813488972043, "total_return": 0.8216143619403142, "turnover": 4.926489753762784, "n_trades": 2811, "rebalance_weeks": 261, "edge_weeks": 0, "edge_modes": 0}
ROBUSTNESS higher_friction: {"cagr": 0.12370820572306229, "ann_vol": 0.22415516573624228, "sharpe": 0.6345254481207302, "sharpe_excess": 0.5923669098625749, "max_drawdown": -0.43623272654774947, "total_return": 0.7908811079309197, "turnover": 4.832743317869867, "n_trades": 2784, "rebalance_weeks": 261, "edge_weeks": 219, "edge_modes": 341}
LOOK_AHEAD_CHECK: lagged close and ex-date inputs, open-only sizing, split-adjusted units, matched IS prefix replay
SPECTRAL_DIAGNOSTICS: {"rebalance_weeks": 470, "edge_weeks": 411, "edge_modes": 668}
PARAM_COMBOS_TRIED: 5
IS: {"cagr": 0.12751640335807002, "ann_vol": 0.22403973620313142, "sharpe": 0.649824624356398, "sharpe_excess": 0.6076446610555198, "max_drawdown": -0.43516325492691255, "total_return": 0.8214091219010846, "turnover": 4.8330826230001795, "n_trades": 2784}
OOS: {"cagr": 0.11976717382753232, "ann_vol": 0.16408248451900992, "sharpe": 0.7718355142791398, "sharpe_excess": 0.5366244035868425, "max_drawdown": -0.2265895605279532, "total_return": 0.5686865435592876, "turnover": 5.58627159451259, "n_trades": 2447}
FULL: {"cagr": 0.12407369928751244, "ann_vol": 0.19964753036970534, "sharpe": 0.6871483808415684, "sharpe_excess": 0.5750826207872549, "max_drawdown": -0.43516325492691255, "total_return": 1.8572199798423634, "turnover": 5.167056335832607, "n_trades": 5231}
BENCHMARK: {"name": "XLF", "cagr": 0.1181021048766282, "ann_vol": 0.22619404075590427, "sharpe": 0.60709093688704, "sharpe_excess": 0.5081642921205276, "max_drawdown": -0.42832852730840454, "total_return": 1.7238228879250799, "turnover": 0.12886480473519135, "n_trades": 36}
RESULTS_JSON: {"strategy": "1133_signal_inference_in_financial_stock_retu", "data_range": ["2017-01-03", "2025-12-31"], "is": {"cagr": 0.12751640335807002, "ann_vol": 0.22403973620313142, "sharpe": 0.649824624356398, "sharpe_excess": 0.6076446610555198, "max_drawdown": -0.43516325492691255, "total_return": 0.8214091219010846, "turnover": 4.8330826230001795, "n_trades": 2784}, "oos": {"cagr": 0.11976717382753232, "ann_vol": 0.16408248451900992, "sharpe": 0.7718355142791398, "sharpe_excess": 0.5366244035868425, "max_drawdown": -0.2265895605279532, "total_return": 0.5686865435592876, "turnover": 5.58627159451259, "n_trades": 2447}, "full": {"cagr": 0.12407369928751244, "ann_vol": 0.19964753036970534, "sharpe": 0.6871483808415684, "sharpe_excess": 0.5750826207872549, "max_drawdown": -0.43516325492691255, "total_return": 1.8572199798423634, "turnover": 5.167056335832607, "n_trades": 5231}, "benchmark": {"name": "XLF", "cagr": 0.1181021048766282, "ann_vol": 0.22619404075590427, "sharpe": 0.60709093688704, "sharpe_excess": 0.5081642921205276, "max_drawdown": -0.42832852730840454, "total_return": 1.7238228879250799, "turnover": 0.12886480473519135, "n_trades": 36}}
```
