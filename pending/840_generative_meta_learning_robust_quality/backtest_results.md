# backtest_results — 840_generative_meta_learning_robust_quality

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C462；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/840_generative_meta_learning_robust_quality && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-28 04:10:59 CET；耗时：23s；退出码：0
- 日志路径：/workspace/investment-system/strategies/840_generative_meta_learning_robust_quality/logs/run_20261128_041059.log
- 日志 sha256：8e7f62b01e16e7b7e26bac34f1300f6757e4f6e14381dbb54236b39587ee0992
- 全样本 n_trades：766
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-28T03:09:08+00:00
PRICE_ADJUSTMENT: Yahoo split-normalized Open/Close, cash distributions synthetically reinvested at ex-date open
ROBUSTNESS (IS ONLY)
IS default: {"cagr": 0.08851939367016803, "ann_vol": 0.0770077992434392, "sharpe": 1.1401154817894208, "sharpe_excess": 1.0869543527086012, "max_drawdown": -0.1298848733331105, "total_return": 1.538710508780234, "turnover": 1.9548362766921457, "n_trades": 494}
IS lookback_sessions=210: {"cagr": 0.08739817044741893, "ann_vol": 0.07685451339884242, "sharpe": 1.1288237007271282, "sharpe_excess": 1.0754185188587604, "max_drawdown": -0.13653676098838874, "total_return": 1.5101344306173554, "turnover": 2.2014602850103664, "n_trades": 499}
IS lookback_sessions=294: {"cagr": 0.08529073897140682, "ann_vol": 0.07731360425886129, "sharpe": 1.0974787572632436, "sharpe_excess": 1.0445400657423125, "max_drawdown": -0.13373307797927914, "total_return": 1.457213226096978, "turnover": 1.746236728537518, "n_trades": 490}
IS diversity_penalty=0.15: {"cagr": 0.08872250844214236, "ann_vol": 0.07724073439947259, "sharpe": 1.1393261373527126, "sharpe_excess": 1.0863964604072467, "max_drawdown": -0.13362320573381004, "total_return": 1.5439187207292546, "turnover": 1.9085032961360877, "n_trades": 488}
IS diversity_penalty=0.45: {"cagr": 0.08669079301273919, "ann_vol": 0.0766241561274071, "sharpe": 1.1234912134182946, "sharpe_excess": 1.069921117441691, "max_drawdown": -0.1269117637440368, "total_return": 1.4922565827576295, "turnover": 2.0248771730154, "n_trades": 501}
IS friction_multiplier=2.0: {"cagr": 0.08681824985337805, "ann_vol": 0.07702583843142993, "sharpe": 1.1195548728814022, "sharpe_excess": 1.0664302464894178, "max_drawdown": -0.13075377731236804, "total_return": 1.4954692796909432, "turnover": 1.9545646896307143, "n_trades": 494}
STRATEGY_IS: {"cagr": 0.08851939367016803, "ann_vol": 0.0770077992434392, "sharpe": 1.1401154817894208, "sharpe_excess": 1.0869543527086012, "max_drawdown": -0.1298848733331105, "total_return": 1.538710508780234, "turnover": 1.9548362766921457, "n_trades": 494}
BENCHMARK_IS (monthly equal weight): {"cagr": 0.12224067891437396, "ann_vol": 0.10341191376331285, "sharpe": 1.1671741004308058, "sharpe_excess": 1.1262809508134939, "max_drawdown": -0.16693727743501363, "total_return": 2.5493682514497364, "turnover": 0.43096237981054825, "n_trades": 660}
STRATEGY_OOS: {"cagr": 0.08171025581432789, "ann_vol": 0.1135355606556433, "sharpe": 0.7486790629533518, "sharpe_excess": 0.5184822768571581, "max_drawdown": -0.24396583936227267, "total_return": 0.6000156858844454, "turnover": 1.6845327327406638, "n_trades": 272}
BENCHMARK_OOS (monthly equal weight): {"cagr": 0.12031538499738481, "ann_vol": 0.14684135706267498, "sharpe": 0.847351576799733, "sharpe_excess": 0.6691563483492522, "max_drawdown": -0.26058190542887516, "total_return": 0.9735976575769303, "turnover": 0.32934856711368127, "n_trades": 360}
STRATEGY_FULL: {"cagr": 0.08611316325036467, "ann_vol": 0.09155526170213346, "sharpe": 0.9481890783063323, "sharpe_excess": 0.8188185804880124, "max_drawdown": -0.24396583936227145, "total_return": 3.0619766359680876, "turnover": 1.8595093954295554, "n_trades": 766}
BENCHMARK_FULL (monthly equal weight): {"cagr": 0.1215613157464539, "ann_vol": 0.12051054245607803, "sharpe": 1.0124751899732596, "sharpe_excess": 0.9135056017434697, "max_drawdown": -0.2605819054288748, "total_return": 6.005024866939088, "turnover": 0.3951266385694642, "n_trades": 1020}
LOOK_AHEAD_CHECK: Prior close windows, next-session-or-later open sizing, effective-date distributions, split-normalized price relatives, exact IS prefix, IS-only variants
PARAM_COMBOS_TRIED: 6
已回测 · 待审
RESULTS_JSON: {"strategy": "840_generative_meta_learning_robust_quality", "data_range": {"start": "2009-01-02", "end": "2025-12-31"}, "is": {"cagr": 0.08851939367016803, "ann_vol": 0.0770077992434392, "sharpe": 1.1401154817894208, "sharpe_excess": 1.0869543527086012, "max_drawdown": -0.1298848733331105, "total_return": 1.538710508780234, "turnover": 1.9548362766921457, "n_trades": 494}, "oos": {"cagr": 0.08171025581432789, "ann_vol": 0.1135355606556433, "sharpe": 0.7486790629533518, "sharpe_excess": 0.5184822768571581, "max_drawdown": -0.24396583936227267, "total_return": 0.6000156858844454, "turnover": 1.6845327327406638, "n_trades": 272}, "full": {"cagr": 0.08611316325036467, "ann_vol": 0.09155526170213346, "sharpe": 0.9481890783063323, "sharpe_excess": 0.8188185804880124, "max_drawdown": -0.24396583936227145, "total_return": 3.0619766359680876, "turnover": 1.8595093954295554, "n_trades": 766}, "benchmark": {"cagr": 0.1215613157464539, "ann_vol": 0.12051054245607803, "sharpe": 1.0124751899732596, "sharpe_excess": 0.9135056017434697, "max_drawdown": -0.2605819054288748, "total_return": 6.005024866939088, "turnover": 0.3951266385694642, "n_trades": 1020}}
```
