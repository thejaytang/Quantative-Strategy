# backtest_results — 919_dynamic_black_litterman

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C346；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/919_dynamic_black_litterman && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-28 06:10:16 CET；耗时：2s；退出码：0
- 日志路径：/workspace/investment-system/strategies/919_dynamic_black_litterman/logs/run_20261128_061016.log
- 日志 sha256：1905c5014b5cbf0feab97b0cdaebd70079810ff35c6f6a461cbf97cff5419cb1
- 全样本 n_trades：902
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-28T05:06:19+00:00
PRICE_ADJUSTMENT: Yahoo split-normalized OHLC via yfinance, ex-date dividend and capital-gain distributions added to close total returns and credited to cash at close
ROBUSTNESS: in-sample only; defaults fixed in config.yaml
ROBUSTNESS_DEFAULT: {"cagr": 0.04734168803564809, "ann_vol": 0.144950769893252, "sharpe": 0.3915748652104623, "sharpe_excess": 0.3874095589312863, "max_drawdown": -0.1802070295287842, "total_return": 0.44699814912764335, "turnover": 10.073086243859114, "n_trades": 437}
ROBUSTNESS_view_noise=0.4: {"cagr": 0.045810097112320536, "ann_vol": 0.14591441822883872, "sharpe": 0.3799172146366673, "sharpe_excess": 0.3757957291933665, "max_drawdown": -0.18253767596431003, "total_return": 0.43018119416759726, "turnover": 10.181710232504507, "n_trades": 428}
ROBUSTNESS_view_noise=0.8: {"cagr": 0.04730491369143475, "ann_vol": 0.14405094978309302, "sharpe": 0.39287836875645343, "sharpe_excess": 0.38868574509798703, "max_drawdown": -0.17941936709467854, "total_return": 0.44659234685404314, "turnover": 9.955016105745669, "n_trades": 446}
ROBUSTNESS_momentum_scale=0.2: {"cagr": 0.046291503113867316, "ann_vol": 0.14311533114686184, "sharpe": 0.38772705727357604, "sharpe_excess": 0.3835004699434947, "max_drawdown": -0.18266364799256252, "total_return": 0.43544853663091554, "turnover": 10.120458707855178, "n_trades": 443}
ROBUSTNESS_momentum_scale=0.4: {"cagr": 0.04934768743275053, "ann_vol": 0.14648949261706937, "sharpe": 0.4020744099076857, "sharpe_excess": 0.397967712679009, "max_drawdown": -0.18433758070943507, "total_return": 0.46928565138832656, "turnover": 10.004066649104045, "n_trades": 444}
ROBUSTNESS_without_path_update: {"cagr": 0.06131620835830076, "ann_vol": 0.11773225447133297, "sharpe": 0.5644205585943353, "sharpe_excess": 0.5592364664556909, "max_drawdown": -0.16441541396678983, "total_return": 0.6086097557617529, "turnover": 4.994769283672936, "n_trades": 463}
ROBUSTNESS_cost_multiplier=2.0: {"cagr": 0.04208186438711525, "ann_vol": 0.14496889754115405, "sharpe": 0.356809807451858, "sharpe_excess": 0.35268573904855655, "max_drawdown": -0.18189912871628033, "total_return": 0.38995770556964526, "turnover": 10.067620539993726, "n_trades": 437}
PARAM_COMBOS_TRIED: 7
LOOK_AHEAD_CHECK: completed closes only; opening quotes size fills; ex-date cash arrives after the opening fill; split-normalized units; isolated IS prefix identical
已回测 | 确有交易 | 待审查
IS: {"cagr": 0.04734168803564809, "ann_vol": 0.144950769893252, "sharpe": 0.3915748652104623, "sharpe_excess": 0.3874095589312863, "max_drawdown": -0.1802070295287842, "total_return": 0.44699814912764335, "turnover": 10.073086243859114, "n_trades": 437}
OOS: {"cagr": 0.08481493246461591, "ann_vol": 0.15484527443088505, "sharpe": 0.6038283480119605, "sharpe_excess": 0.44696085227431526, "max_drawdown": -0.3261875186225406, "total_return": 0.9148895799243979, "turnover": 11.225483618920677, "n_trades": 465}
FULL: {"cagr": 0.06590433494902848, "ann_vol": 0.14996300609982666, "sharpe": 0.5009261532853873, "sharpe_excess": 0.4179674666266376, "max_drawdown": -0.3261875186225409, "total_return": 1.7708416779344112, "turnover": 10.648998550332475, "n_trades": 902}
BENCHMARK: {"cagr": 0.08194530087048002, "ann_vol": 0.09612716144178199, "sharpe": 0.8675946112702717, "sharpe_excess": 0.7380222380981136, "max_drawdown": -0.2345666424201559, "total_return": 2.517215654805617, "turnover": 0.3323209608107442, "n_trades": 1536}
RESULTS_JSON: {"strategy": "919_dynamic_black_litterman", "data_range": ["2010-01-04", "2025-12-31"], "is": {"cagr": 0.04734168803564809, "ann_vol": 0.144950769893252, "sharpe": 0.3915748652104623, "sharpe_excess": 0.3874095589312863, "max_drawdown": -0.1802070295287842, "total_return": 0.44699814912764335, "turnover": 10.073086243859114, "n_trades": 437}, "oos": {"cagr": 0.08481493246461591, "ann_vol": 0.15484527443088505, "sharpe": 0.6038283480119605, "sharpe_excess": 0.44696085227431526, "max_drawdown": -0.3261875186225406, "total_return": 0.9148895799243979, "turnover": 11.225483618920677, "n_trades": 465}, "full": {"cagr": 0.06590433494902848, "ann_vol": 0.14996300609982666, "sharpe": 0.5009261532853873, "sharpe_excess": 0.4179674666266376, "max_drawdown": -0.3261875186225409, "total_return": 1.7708416779344112, "turnover": 10.648998550332475, "n_trades": 902}, "benchmark": {"cagr": 0.08194530087048002, "ann_vol": 0.09612716144178199, "sharpe": 0.8675946112702717, "sharpe_excess": 0.7380222380981136, "max_drawdown": -0.2345666424201559, "total_return": 2.517215654805617, "turnover": 0.3323209608107442, "n_trades": 1536}}
```
