# backtest_results — 666_strictly_monotone_mean_variance_preferen

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C245；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/666_strictly_monotone_mean_variance_preferen && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-27 19:02:37 CET；耗时：2s；退出码：0
- 日志路径：/workspace/investment-system/strategies/666_strictly_monotone_mean_variance_preferen/logs/run_20261127_190237.log
- 日志 sha256：dde8fe73add0ba7efaab602a01fd8e82c6765b4d19c01a3cc240f7368b939890
- 全样本 n_trades：465
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
/workspace/investment-system/strategies/666_strictly_monotone_mean_variance_preferen/strategy.py:91: Pandas4Warning: The 'float_precision' argument is deprecated. Use the default float precision instead.
  quotes = pd.read_csv(source, header=[0, 1], index_col=0, parse_dates=True,
DATA_FETCHED_AT: 2026-11-27T18:00:57+00:00
PRICE_ADJUSTMENT: yfinance split-adjusted OHLC (auto_adjust=False), forward total returns with ex-date distributions reinvested at the open
ROBUSTNESS: IS only, fixed official specification
{"spec": {"risk_aversion": 8.0, "density_floor": 0.5, "costs_bps": 5.0, "slippage_bps": 3.0}, "cagr": 0.07005701144915144, "ann_vol": 0.13435909964572973, "sharpe": 0.5712850419410045, "sharpe_excess": 0.5665917181129294, "max_drawdown": -0.18972680063352687, "total_return": 0.8378589218568382, "turnover": 5.639536920190769, "n_trades": 254}
{"spec": {"risk_aversion": 12.0, "density_floor": 0.5, "costs_bps": 5.0, "slippage_bps": 3.0}, "cagr": 0.06611161830088075, "ann_vol": 0.1256088677200254, "sharpe": 0.5726025478573561, "sharpe_excess": 0.5675405182320247, "max_drawdown": -0.1826685367151557, "total_return": 0.7778417548770407, "turnover": 4.991170501995676, "n_trades": 279}
{"spec": {"risk_aversion": 10.0, "density_floor": 0.4, "costs_bps": 5.0, "slippage_bps": 3.0}, "cagr": 0.06757302714192726, "ann_vol": 0.12622159988076467, "sharpe": 0.5813058511063588, "sharpe_excess": 0.5762861614548535, "max_drawdown": -0.18186003406605966, "total_return": 0.7998663865818503, "turnover": 5.126098170396528, "n_trades": 271}
{"spec": {"risk_aversion": 10.0, "density_floor": 0.6, "costs_bps": 5.0, "slippage_bps": 3.0}, "cagr": 0.07027519084855749, "ann_vol": 0.13295812894289258, "sharpe": 0.5774239324292529, "sharpe_excess": 0.5726590319416869, "max_drawdown": -0.19073053484400804, "total_return": 0.8412297790994796, "turnover": 5.337314786085883, "n_trades": 261}
{"spec": {"risk_aversion": 10.0, "density_floor": 0.5, "costs_bps": 10.0, "slippage_bps": 6.0}, "cagr": 0.06398417125384381, "ann_vol": 0.12975211856951077, "sharpe": 0.5429945583320298, "sharpe_excess": 0.5381321730929007, "max_drawdown": -0.19085259895133555, "total_return": 0.746207490620505, "turnover": 5.227363549652967, "n_trades": 266}
{"spec": {"risk_aversion": 10.0, "density_floor": null, "costs_bps": 5.0, "slippage_bps": 3.0}, "cagr": 0.07704749968431002, "ann_vol": 0.11680803046525932, "sharpe": 0.6940419702671035, "sharpe_excess": 0.6886392248670629, "max_drawdown": -0.16522298957987136, "total_return": 0.9486325983931194, "turnover": 4.773448070948884, "n_trades": 278}
IS: {"cagr": 0.06844581648586368, "ann_vol": 0.12974737488720042, "sharpe": 0.5752680278938229, "sharpe_excess": 0.5703859647037924, "max_drawdown": -0.18876960314594238, "total_return": 0.8131353888314781, "turnover": 5.229233410154753, "n_trades": 266}
BENCHMARK_IS: {"cagr": 0.07692103494893021, "ann_vol": 0.11285709872571818, "sharpe": 0.7131294980746553, "sharpe_excess": 0.7063712910597583, "max_drawdown": -0.18360261023616364, "total_return": 0.9465770460160565, "turnover": 0.4574042624727443, "n_trades": 864}
OOS: {"cagr": 0.0875164378479194, "ann_vol": 0.15484596230696016, "sharpe": 0.6197483463265265, "sharpe_excess": 0.46303301606523606, "max_drawdown": -0.31395191362340236, "total_return": 0.9532764199838513, "turnover": 4.685388353155051, "n_trades": 199}
BENCHMARK_OOS: {"cagr": 0.070275008367362, "ann_vol": 0.10754767935282164, "sharpe": 0.6855242896049205, "sharpe_excess": 0.45964846655095554, "max_drawdown": -0.20676543365734878, "total_return": 0.7194036722626329, "turnover": 0.31673916197493474, "n_trades": 768}
FULL: {"cagr": 0.07737270014635067, "ann_vol": 0.14208907388699607, "sharpe": 0.5958876634237836, "sharpe_excess": 0.5132531773121891, "max_drawdown": -0.3139519136234, "total_return": 2.5415546012427974, "turnover": 4.9734634359670995, "n_trades": 465}
BENCHMARK_FULL: {"cagr": 0.07379028810433197, "ann_vol": 0.1103792604782765, "sharpe": 0.7003559296619876, "sharpe_excess": 0.5932793640995337, "max_drawdown": -0.2067654336573489, "total_return": 2.346951721262126, "turnover": 0.3912495578186061, "n_trades": 1632}
SMMV_FLOOR_BINDS: 167/204 scheduled rebalances
LOOK_AHEAD_CHECK: past close scenarios, lagged open sizing, ex-date distributions, IS-only variants
PARAM_COMBOS_TRIED: 7
STATUS: 已回测（待复核）
RESULTS_JSON: {"strategy": "666_ strictly_monotone_mean_variance_preferen", "data_range": {"start": "2009-01-02", "end": "2025-12-31"}, "is": {"cagr": 0.06844581648586368, "ann_vol": 0.12974737488720042, "sharpe": 0.5752680278938229, "sharpe_excess": 0.5703859647037924, "max_drawdown": -0.18876960314594238, "total_return": 0.8131353888314781, "turnover": 5.229233410154753, "n_trades": 266}, "oos": {"cagr": 0.0875164378479194, "ann_vol": 0.15484596230696016, "sharpe": 0.6197483463265265, "sharpe_excess": 0.46303301606523606, "max_drawdown": -0.31395191362340236, "total_return": 0.9532764199838513, "turnover": 4.685388353155051, "n_trades": 199}, "full": {"cagr": 0.07737270014635067, "ann_vol": 0.14208907388699607, "sharpe": 0.5958876634237836, "sharpe_excess": 0.5132531773121891, "max_drawdown": -0.3139519136234, "total_return": 2.5415546012427974, "turnover": 4.9734634359670995, "n_trades": 465}, "benchmark": {"name": "Monthly equal weight, same ETFs and frictions", "is": {"cagr": 0.07692103494893021, "ann_vol": 0.11285709872571818, "sharpe": 0.7131294980746553, "sharpe_excess": 0.7063712910597583, "max_drawdown": -0.18360261023616364, "total_return": 0.9465770460160565, "turnover": 0.4574042624727443, "n_trades": 864}, "oos": {"cagr": 0.070275008367362, "ann_vol": 0.10754767935282164, "sharpe": 0.6855242896049205, "sharpe_excess": 0.45964846655095554, "max_drawdown": -0.20676543365734878, "total_return": 0.7194036722626329, "turnover": 0.31673916197493474, "n_trades": 768}, "full": {"cagr": 0.07379028810433197, "ann_vol": 0.1103792604782765, "sharpe": 0.7003559296619876, "sharpe_excess": 0.5932793640995337, "max_drawdown": -0.2067654336573489, "total_return": 2.346951721262126, "turnover": 0.3912495578186061, "n_trades": 1632}}}
```
