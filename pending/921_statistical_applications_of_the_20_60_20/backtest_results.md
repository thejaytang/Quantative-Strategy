# backtest_results — 921_statistical_applications_of_the_20_60_20

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C348；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/921_statistical_applications_of_the_20_60_20 && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-28 06:09:50 CET；耗时：1s；退出码：0
- 日志路径：/workspace/investment-system/strategies/921_statistical_applications_of_the_20_60_20/logs/run_20261128_060950.log
- 日志 sha256：16e565025930cad25873e58833f0e472c9a07d772238271bf7539f85f6ebd601
- 全样本 n_trades：351
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-28T05:05:55+00:00
PRICE_ADJUSTMENT: Yahoo split-adjusted OHLC with causal ex-date total-return adjustment
ROBUSTNESS: IS only, 2014-01-02 to 2025-03-31
ROBUSTNESS lookback_90 (target capped 36/48): {"cagr": 0.1046117031150382, "ann_vol": 0.17138878674045327, "sharpe": 0.6669933989008464, "sharpe_excess": 0.5788722932971991, "max_drawdown": -0.3861737083700657, "total_return": 2.054275328471321, "turnover": 4.42856984691427, "n_trades": 293}
ROBUSTNESS lookback_150 (target capped 36/48): {"cagr": 0.08295039543343186, "ann_vol": 0.17798337842965156, "sharpe": 0.5376533373447058, "sharpe_excess": 0.4528119685234293, "max_drawdown": -0.40101900772961396, "total_return": 1.4455975936106182, "turnover": 3.7424443440995985, "n_trades": 285}
ROBUSTNESS tail_15% (target capped 31/48): {"cagr": 0.08507249142154372, "ann_vol": 0.17416825770569677, "sharpe": 0.5564643670956144, "sharpe_excess": 0.46974298695747635, "max_drawdown": -0.38547653547613103, "total_return": 1.499919424445595, "turnover": 4.442411243191086, "n_trades": 303}
ROBUSTNESS tail_25% (target capped 29/48): {"cagr": 0.07410623964500362, "ann_vol": 0.1771258429578563, "sharpe": 0.4930769008975983, "sharpe_excess": 0.40783075174375805, "max_drawdown": -0.4151024510643644, "total_return": 1.230586250011187, "turnover": 4.3397652849255035, "n_trades": 298}
ROBUSTNESS unconditional_moments (target capped 39/48): {"cagr": 0.10879141509214985, "ann_vol": 0.17003148073222607, "sharpe": 0.6928107676647113, "sharpe_excess": 0.6039419439783814, "max_drawdown": -0.3292756992760709, "total_return": 2.1865081698969258, "turnover": 3.998958445218526, "n_trades": 277}
ROBUSTNESS higher_cost (target capped 31/48): {"cagr": 0.06900488590454623, "ann_vol": 0.17324970055486746, "sharpe": 0.4725604486211169, "sharpe_excess": 0.3853984754524648, "max_drawdown": -0.40015072076365643, "total_return": 1.1145430089418489, "turnover": 4.334393694973862, "n_trades": 303}
TARGET_CAPPED: 35/55
PARAM_COMBOS_TRIED: 7
IS: {"cagr": 0.07365431970069558, "ann_vol": 0.17308078318442324, "sharpe": 0.4979099688924793, "sharpe_excess": 0.41065485753492165, "max_drawdown": -0.3989498189015176, "total_return": 1.220076837754513, "turnover": 4.336529174053706, "n_trades": 303}
OOS: {"cagr": 0.13299181297103058, "ann_vol": 0.14962974787405184, "sharpe": 0.9092932614654723, "sharpe_excess": 0.6546050564028084, "max_drawdown": -0.11895095023749058, "total_return": 0.2289018848861175, "turnover": 3.8879471613034258, "n_trades": 48}
FULL: {"cagr": 0.08108634164058404, "ann_vol": 0.17023623615218542, "sharpe": 0.5438027077038944, "sharpe_excess": 0.4377752771111178, "max_drawdown": -0.3989498189015176, "total_return": 1.7282566105085273, "turnover": 4.27900447698092, "n_trades": 351}
BENCHMARK SPY: {"cagr": 0.13012253434438636, "ann_vol": 0.17210691577211415, "sharpe": 0.797183837582044, "sharpe_excess": 0.6922690152991937, "max_drawdown": -0.3371726392350439, "total_return": 3.829318535019465, "turnover": 0.0776042699593871, "n_trades": 1}
RESULTS_JSON: {"strategy": "921_ statistical_applications_of_the_20_60_20", "data_range": {"start": "2014-01-02", "end": "2026-11-24"}, "is": {"cagr": 0.07365431970069558, "ann_vol": 0.17308078318442324, "sharpe": 0.4979099688924793, "sharpe_excess": 0.41065485753492165, "max_drawdown": -0.3989498189015176, "total_return": 1.220076837754513, "turnover": 4.336529174053706, "n_trades": 303}, "oos": {"cagr": 0.13299181297103058, "ann_vol": 0.14962974787405184, "sharpe": 0.9092932614654723, "sharpe_excess": 0.6546050564028084, "max_drawdown": -0.11895095023749058, "total_return": 0.2289018848861175, "turnover": 3.8879471613034258, "n_trades": 48}, "full": {"cagr": 0.08108634164058404, "ann_vol": 0.17023623615218542, "sharpe": 0.5438027077038944, "sharpe_excess": 0.4377752771111178, "max_drawdown": -0.3989498189015176, "total_return": 1.7282566105085273, "turnover": 4.27900447698092, "n_trades": 351}, "benchmark": {"cagr": 0.13012253434438636, "ann_vol": 0.17210691577211415, "sharpe": 0.797183837582044, "sharpe_excess": 0.6922690152991937, "max_drawdown": -0.3371726392350439, "total_return": 3.829318535019465, "turnover": 0.0776042699593871, "n_trades": 1}}
```
