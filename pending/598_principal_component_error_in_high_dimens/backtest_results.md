# backtest_results — 598_principal_component_error_in_high_dimens

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C198；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/598_principal_component_error_in_high_dimens && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-27 18:30:06 CET；耗时：7s；退出码：0
- 日志路径：/workspace/investment-system/strategies/598_principal_component_error_in_high_dimens/logs/run_20261127_183006.log
- 日志 sha256：3f2e0dcef7590e30fb8dc7ca3421a78869273cf5aa4237973640e511af0f0ca4
- 全样本 n_trades：1154
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-27T17:26:50+00:00
PRICE_ADJUSTMENT: yfinance split-normalized OHLC (auto_adjust=False); forward ex-date distribution reinvestment at open
ROBUSTNESS (IS only)
  window_42: {"cagr": 0.1492383310752987, "ann_vol": 0.20192560714586535, "sharpe": 0.790668841399747, "sharpe_excess": 0.7449424334765352, "max_drawdown": -0.34264276000696514, "total_return": 0.7443772384716301, "turnover": 5.307169848371112, "n_trades": 689}
  window_84: {"cagr": 0.13621752030527468, "ann_vol": 0.2032258707747629, "sharpe": 0.7308317368641872, "sharpe_excess": 0.6853807613278207, "max_drawdown": -0.3488644315629106, "total_return": 0.6666558344994544, "turnover": 3.562278929386558, "n_trades": 654}
  rank_2: {"cagr": 0.1479862308859865, "ann_vol": 0.20275998311148857, "sharpe": 0.7828804121090828, "sharpe_excess": 0.7373423338192093, "max_drawdown": -0.34407804083719395, "total_return": 0.7367876265821078, "turnover": 4.081535554150474, "n_trades": 653}
  rank_4: {"cagr": 0.14634883986220504, "ann_vol": 0.20294036039078264, "sharpe": 0.7753395896121816, "sharpe_excess": 0.7298159699823509, "max_drawdown": -0.3495859190893137, "total_return": 0.7268999748310463, "turnover": 4.17287376365656, "n_trades": 665}
  raw_covariance: {"cagr": 0.1449144924610708, "ann_vol": 0.20308151440330338, "sharpe": 0.7687717744901951, "sharpe_excess": 0.7232831719646363, "max_drawdown": -0.3500540540602426, "total_return": 0.7182731785885914, "turnover": 4.1439886890393165, "n_trades": 660}
  double_friction: {"cagr": 0.1429692514391947, "ann_vol": 0.20286558773264135, "sharpe": 0.76099749415634, "sharpe_excess": 0.7154649070444872, "max_drawdown": -0.34900439845960796, "total_return": 0.7066253332501196, "turnover": 4.2776293353150745, "n_trades": 670}
PARAM_COMBOS_TRIED: 7
IS: {"cagr": 0.14688866126775268, "ann_vol": 0.20291510862142953, "sharpe": 0.7777390185408969, "sharpe_excess": 0.732217146789019, "max_drawdown": -0.3487097832396221, "total_return": 0.7301550965700461, "turnover": 4.27839212804534, "n_trades": 670}
OOS: {"cagr": 0.08354424150905526, "ann_vol": 0.12859813323686453, "sharpe": 0.6883611730271384, "sharpe_excess": 0.3244719075206387, "max_drawdown": -0.17331551440939574, "total_return": 0.2705355576103379, "turnover": 3.8254368324130934, "n_trades": 484}
FULL: {"cagr": 0.11938239141657991, "ann_vol": 0.17503449951860886, "sharpe": 0.7324725896019993, "sharpe_excess": 0.5879190522439426, "max_drawdown": -0.3487097832396221, "total_return": 1.1982235703730026, "turnover": 4.084856683547926, "n_trades": 1154}
BENCHMARK SPY: {"cagr": 0.1747753483710257, "ann_vol": 0.19784669379471406, "sharpe": 0.9135738162687822, "sharpe_excess": 0.7857251920893626, "max_drawdown": -0.33722737548691006, "total_return": 2.0801607226915655, "turnover": 0.14306736429038586, "n_trades": 1}
RESULTS_JSON: {"strategy": "598_principal_component_error_in_high_dimens", "data_range": ["2019-01-02", "2025-12-31"], "is": {"cagr": 0.14688866126775268, "ann_vol": 0.20291510862142953, "sharpe": 0.7777390185408969, "sharpe_excess": 0.732217146789019, "max_drawdown": -0.3487097832396221, "total_return": 0.7301550965700461, "turnover": 4.27839212804534, "n_trades": 670}, "oos": {"cagr": 0.08354424150905526, "ann_vol": 0.12859813323686453, "sharpe": 0.6883611730271384, "sharpe_excess": 0.3244719075206387, "max_drawdown": -0.17331551440939574, "total_return": 0.2705355576103379, "turnover": 3.8254368324130934, "n_trades": 484}, "full": {"cagr": 0.11938239141657991, "ann_vol": 0.17503449951860886, "sharpe": 0.7324725896019993, "sharpe_excess": 0.5879190522439426, "max_drawdown": -0.3487097832396221, "total_return": 1.1982235703730026, "turnover": 4.084856683547926, "n_trades": 1154}, "benchmark": {"cagr": 0.1747753483710257, "ann_vol": 0.19784669379471406, "sharpe": 0.9135738162687822, "sharpe_excess": 0.7857251920893626, "max_drawdown": -0.33722737548691006, "total_return": 2.0801607226915655, "turnover": 0.14306736429038586, "n_trades": 1}}
```
