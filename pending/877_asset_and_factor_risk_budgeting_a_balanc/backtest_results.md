# backtest_results — 877_asset_and_factor_risk_budgeting_a_balanc

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C155；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/877_asset_and_factor_risk_budgeting_a_balanc && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-28 05:12:29 CET；耗时：1s；退出码：0
- 日志路径：/workspace/investment-system/strategies/877_asset_and_factor_risk_budgeting_a_balanc/logs/run_20261128_051229.log
- 日志 sha256：84b11cef91a947b77e90a32cb6db1cf550ceab1159236e677d2ce4aa83bef30d
- 全样本 n_trades：1680
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-28T04:03:32+00:00
PRICE_ADJUSTMENT: Yahoo Finance split-adjusted Open/Close, explicit ex-date distributions
ROBUSTNESS (IS only)
ROBUSTNESS_IS factor_importance=0.6: {"cagr": 0.10616085649213725, "ann_vol": 0.17305189187253395, "sharpe": 0.670143942986074, "sharpe_excess": 0.5900662756203334, "max_drawdown": -0.37706003756271245, "total_return": 1.2379519641428445, "turnover": 2.181924263054929, "n_trades": 1344}
ROBUSTNESS_IS factor_importance=0.8: {"cagr": 0.10365428367596397, "ann_vol": 0.17562467820556663, "sharpe": 0.6499870985875248, "sharpe_excess": 0.571083224715865, "max_drawdown": -0.3861597699384369, "total_return": 1.19778161714183, "turnover": 3.031034545847341, "n_trades": 1344}
ROBUSTNESS_IS friction_x2.0: {"cagr": 0.10352615141359744, "ann_vol": 0.17407583545843328, "sharpe": 0.6535321519065185, "sharpe_excess": 0.573927576500855, "max_drawdown": -0.38146057200946204, "total_return": 1.1957452253136176, "turnover": 2.56130323708774, "n_trades": 1344}
PARAM_COMBOS_TRIED: 4
IS: {"cagr": 0.1049406285408192, "ann_vol": 0.17408446768825162, "sharpe": 0.6608693273678491, "sharpe_excess": 0.5812668420085207, "max_drawdown": -0.38136936117047293, "total_return": 1.2183170790051792, "turnover": 2.5616168172885714, "n_trades": 1344}
BENCHMARK_EQUAL_WEIGHT_IS: {"cagr": 0.12113074789207534, "ann_vol": 0.1775795509655434, "sharpe": 0.7332302070516258, "sharpe_excess": 0.6551965119387368, "max_drawdown": -0.3599053340662903, "total_return": 1.4915058667475285, "turnover": 0.3766550976842875, "n_trades": 1344}
OOS: {"cagr": 0.17838287986184764, "ann_vol": 0.126523886333583, "sharpe": 1.3609574497323589, "sharpe_excess": 0.9984749512448301, "max_drawdown": -0.13269590269471776, "total_return": 0.38677844656347604, "turnover": 3.799765686495634, "n_trades": 336}
BENCHMARK_EQUAL_WEIGHT_OOS: {"cagr": 0.16438705083310334, "ann_vol": 0.13699645813421055, "sharpe": 1.179498914155271, "sharpe_excess": 0.8446009143795186, "max_drawdown": -0.15655436420805835, "total_return": 0.3541605316961731, "turnover": 0.2736216944022002, "n_trades": 336}
FULL: {"cagr": 0.11923052363510167, "ann_vol": 0.16566561340172756, "sharpe": 0.76333407720941, "sharpe_excess": 0.6411517418385096, "max_drawdown": -0.38136936117047293, "total_return": 2.0763143128080173, "turnover": 2.8088525898987324, "n_trades": 1680}
BENCHMARK_EQUAL_WEIGHT_FULL: {"cagr": 0.1296378938710141, "ann_vol": 0.17022751804960753, "sharpe": 0.8017082266746186, "sharpe_excess": 0.6827720512207835, "max_drawdown": -0.3599053340662903, "total_return": 2.3738989092389757, "turnover": 0.3560812041092645, "n_trades": 1680}
RESULTS_JSON: {"strategy": "877_asset_and_factor_risk_budgeting_a_balanc", "data_range": {"price_start": "2014-01-02", "start": "2016-01-04", "is_end": "2023-12-29", "oos_start": "2024-01-02", "end": "2025-12-31"}, "is": {"cagr": 0.1049406285408192, "ann_vol": 0.17408446768825162, "sharpe": 0.6608693273678491, "sharpe_excess": 0.5812668420085207, "max_drawdown": -0.38136936117047293, "total_return": 1.2183170790051792, "turnover": 2.5616168172885714, "n_trades": 1344}, "oos": {"cagr": 0.17838287986184764, "ann_vol": 0.126523886333583, "sharpe": 1.3609574497323589, "sharpe_excess": 0.9984749512448301, "max_drawdown": -0.13269590269471776, "total_return": 0.38677844656347604, "turnover": 3.799765686495634, "n_trades": 336}, "full": {"cagr": 0.11923052363510167, "ann_vol": 0.16566561340172756, "sharpe": 0.76333407720941, "sharpe_excess": 0.6411517418385096, "max_drawdown": -0.38136936117047293, "total_return": 2.0763143128080173, "turnover": 2.8088525898987324, "n_trades": 1680}, "benchmark": {"name": "monthly_equal_weight", "is": {"cagr": 0.12113074789207534, "ann_vol": 0.1775795509655434, "sharpe": 0.7332302070516258, "sharpe_excess": 0.6551965119387368, "max_drawdown": -0.3599053340662903, "total_return": 1.4915058667475285, "turnover": 0.3766550976842875, "n_trades": 1344}, "oos": {"cagr": 0.16438705083310334, "ann_vol": 0.13699645813421055, "sharpe": 1.179498914155271, "sharpe_excess": 0.8446009143795186, "max_drawdown": -0.15655436420805835, "total_return": 0.3541605316961731, "turnover": 0.2736216944022002, "n_trades": 336}, "full": {"cagr": 0.1296378938710141, "ann_vol": 0.17022751804960753, "sharpe": 0.8017082266746186, "sharpe_excess": 0.6827720512207835, "max_drawdown": -0.3599053340662903, "total_return": 2.3738989092389757, "turnover": 0.3560812041092645, "n_trades": 1680}}}
```
