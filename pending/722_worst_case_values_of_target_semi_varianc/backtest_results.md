# backtest_results — 722_worst_case_values_of_target_semi_varianc

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C283；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/722_worst_case_values_of_target_semi_varianc && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-27 19:27:17 CET；耗时：9s；退出码：0
- 日志路径：/workspace/investment-system/strategies/722_worst_case_values_of_target_semi_varianc/logs/run_20261127_192717.log
- 日志 sha256：cc2980ad1656325929f51afc0b3ffb295b9577e342d313ffa106b047b3f04a35
- 全样本 n_trades：565
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
/workspace/investment-system/strategies/722_worst_case_values_of_target_semi_varianc/strategy.py:112: Pandas4Warning: The 'float_precision' argument is deprecated. Use the default float precision instead.
  prices = pd.read_csv(source, header=[0, 1], index_col=0, parse_dates=True,
DATA_FETCHED_AT: 2026-11-27T18:23:24+00:00
PRICE_ADJUSTMENT: yfinance auto_adjust=False, split-adjusted OHLC with ex-date open reinvestment
ROBUSTNESS (IS ONLY)
lookback_210: {"cagr": 0.08534789359254003, "ann_vol": 0.06944721518237378, "sharpe": 1.2142437868929257, "sharpe_excess": 1.1754552462894754, "max_drawdown": -0.09729354244584021, "total_return": 0.9230348510451811, "turnover": 1.0725511822240594, "n_trades": 311}
lookback_294: {"cagr": 0.08952094451342685, "ann_vol": 0.06883025456542731, "sharpe": 1.2802845514027426, "sharpe_excess": 1.2412150130563386, "max_drawdown": -0.0809879014026279, "total_return": 0.9828671865607546, "turnover": 0.7328194804225836, "n_trades": 301}
floor_buffer_100bps: {"cagr": 0.08200346925456659, "ann_vol": 0.06958769177829822, "sharpe": 1.1675687368610341, "sharpe_excess": 1.128757840166017, "max_drawdown": -0.10671232115429574, "total_return": 0.8762293014299993, "turnover": 0.8721685749122823, "n_trades": 307}
floor_buffer_300bps: {"cagr": 0.08527749308815302, "ann_vol": 0.06863394502182393, "sharpe": 1.2268697858230146, "sharpe_excess": 1.187608188823902, "max_drawdown": -0.07935165427249902, "total_return": 0.922039163619059, "turnover": 0.8189361608587629, "n_trades": 304}
double_execution_cost: {"cagr": 0.08304967642571048, "ann_vol": 0.06904725706028486, "sharpe": 1.1901671276245143, "sharpe_excess": 1.1510911217712787, "max_drawdown": -0.09492455481184625, "total_return": 0.8907627658342798, "turnover": 0.8573945803764209, "n_trades": 304}
arbitrary_moment_set: {"cagr": 0.08410508664742955, "ann_vol": 0.06900567507336348, "sharpe": 1.2049618789293983, "sharpe_excess": 1.1658803323272073, "max_drawdown": -0.09137060421945853, "total_return": 0.9055237608704214, "turnover": 0.8798285930091942, "n_trades": 304}
IS: {"cagr": 0.08351412315210083, "ann_vol": 0.06904845375057525, "sharpe": 1.196358909687701, "sharpe_excess": 1.1572838269397139, "max_drawdown": -0.09444588502208973, "total_return": 0.897246160145839, "turnover": 0.8574810934505548, "n_trades": 304}
BENCHMARK MONTHLY EQUAL WEIGHT IS: {"cagr": 0.0823986187087975, "ann_vol": 0.08100891897013797, "sharpe": 1.018080087469712, "sharpe_excess": 0.9834905019399809, "max_drawdown": -0.0888267227447973, "total_return": 0.8817070234873758, "turnover": 0.42720343376492836, "n_trades": 384}
OOS: {"cagr": 0.1037505844310278, "ann_vol": 0.10734116752719215, "sharpe": 0.973496338936712, "sharpe_excess": 0.7380568026842463, "max_drawdown": -0.23446100663480474, "total_return": 0.9925816870260751, "turnover": 1.0620590088366357, "n_trades": 261}
BENCHMARK MONTHLY EQUAL WEIGHT OOS: {"cagr": 0.14494291098953926, "ann_vol": 0.12402026370517887, "sharpe": 1.1536665129572268, "sharpe_excess": 0.9498143935032152, "max_drawdown": -0.2557592929837328, "total_return": 1.5736752765881952, "turnover": 0.3331122836062323, "n_trades": 336}
FULL: {"cagr": 0.09290978527731708, "ann_vol": 0.08898053619648379, "sharpe": 1.0431526900048722, "sharpe_excess": 0.8945057636931075, "max_drawdown": -0.2344610066348073, "total_return": 2.7804179544870915, "turnover": 0.9529363243836148, "n_trades": 565}
BENCHMARK MONTHLY EQUAL WEIGHT FULL: {"cagr": 0.11114461552661603, "ann_vol": 0.10333344121962426, "sharpe": 1.0717862661017064, "sharpe_excess": 0.9433940890466861, "max_drawdown": -0.25575929298373223, "total_return": 3.8429028441318493, "turnover": 0.38330088225928016, "n_trades": 720}
PARAM_COMBOS_TRIED: 7
RESULTS_JSON: {"strategy": "722_worst_case_values_of_target_semi_varianc", "data_range": {"start": "2011-01-03", "end": "2025-12-31", "price_start": "2009-01-02", "is_end": "2018-12-31", "oos_start": "2019-01-02"}, "is": {"cagr": 0.08351412315210083, "ann_vol": 0.06904845375057525, "sharpe": 1.196358909687701, "sharpe_excess": 1.1572838269397139, "max_drawdown": -0.09444588502208973, "total_return": 0.897246160145839, "turnover": 0.8574810934505548, "n_trades": 304}, "oos": {"cagr": 0.1037505844310278, "ann_vol": 0.10734116752719215, "sharpe": 0.973496338936712, "sharpe_excess": 0.7380568026842463, "max_drawdown": -0.23446100663480474, "total_return": 0.9925816870260751, "turnover": 1.0620590088366357, "n_trades": 261}, "full": {"cagr": 0.09290978527731708, "ann_vol": 0.08898053619648379, "sharpe": 1.0431526900048722, "sharpe_excess": 0.8945057636931075, "max_drawdown": -0.2344610066348073, "total_return": 2.7804179544870915, "turnover": 0.9529363243836148, "n_trades": 565}, "benchmark": {"name": "monthly_equal_weight", "cagr": 0.11114461552661603, "ann_vol": 0.10333344121962426, "sharpe": 1.0717862661017064, "sharpe_excess": 0.9433940890466861, "max_drawdown": -0.25575929298373223, "total_return": 3.8429028441318493, "turnover": 0.38330088225928016, "n_trades": 720, "is": {"cagr": 0.0823986187087975, "ann_vol": 0.08100891897013797, "sharpe": 1.018080087469712, "sharpe_excess": 0.9834905019399809, "max_drawdown": -0.0888267227447973, "total_return": 0.8817070234873758, "turnover": 0.42720343376492836, "n_trades": 384}, "oos": {"cagr": 0.14494291098953926, "ann_vol": 0.12402026370517887, "sharpe": 1.1536665129572268, "sharpe_excess": 0.9498143935032152, "max_drawdown": -0.2557592929837328, "total_return": 1.5736752765881952, "turnover": 0.3331122836062323, "n_trades": 336}, "full": {"cagr": 0.11114461552661603, "ann_vol": 0.10333344121962426, "sharpe": 1.0717862661017064, "sharpe_excess": 0.9433940890466861, "max_drawdown": -0.25575929298373223, "total_return": 3.8429028441318493, "turnover": 0.38330088225928016, "n_trades": 720}}}
```
