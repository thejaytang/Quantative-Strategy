# backtest_results — 707_kernel_learning_for_mean_variance_tradin

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C271；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/707_kernel_learning_for_mean_variance_tradin && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-27 19:18:08 CET；耗时：7s；退出码：0
- 日志路径：/workspace/investment-system/strategies/707_kernel_learning_for_mean_variance_tradin/logs/run_20261127_191808.log
- 日志 sha256：7d7d500ad4e6a7db63a9a19fa73cb7cd6a95dc2ac5c6efdaaf82428e66189177
- 全样本 n_trades：2269
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
/workspace/investment-system/strategies/707_kernel_learning_for_mean_variance_tradin/strategy.py:43: Pandas4Warning: The 'float_precision' argument is deprecated. Use the default float precision instead.
  history = pd.read_csv(
DATA_FETCHED_AT: 2026-11-27T18:15:18+00:00
PRICE_ADJUSTMENT: yfinance split-adjusted OHLC, distributions reinvested at ex-date open
ROBUSTNESS (IS ONLY)
IS path_days=30: {"cagr": 0.05190393714218078, "ann_vol": 0.0564276859654922, "sharpe": 0.9251030666260529, "sharpe_excess": 0.8041511311627915, "max_drawdown": -0.0702881045291619, "total_return": 0.4239139266459413, "turnover": 3.881896795422643, "n_trades": 1447}
IS path_days=50: {"cagr": 0.049750609880476526, "ann_vol": 0.056696881386548645, "sharpe": 0.8848248162948942, "sharpe_excess": 0.7644911280909981, "max_drawdown": -0.07372212858986493, "total_return": 0.4036804421332991, "turnover": 3.2205756745210983, "n_trades": 1444}
IS ridge=0.002: {"cagr": 0.08188701440537982, "ann_vol": 0.08057842737340234, "sharpe": 1.0173034369709615, "sharpe_excess": 0.9326824932389252, "max_drawdown": -0.10199711725241822, "total_return": 0.7327295693577012, "turnover": 5.664459252369021, "n_trades": 1422}
IS ridge=0.008: {"cagr": 0.031245301694569738, "ann_vol": 0.03661086253002923, "sharpe": 0.8587526929968244, "sharpe_excess": 0.6718294111593857, "max_drawdown": -0.045860556732694846, "total_return": 0.23971479900087345, "turnover": 1.8951648468937559, "n_trades": 1453}
IS friction_multiplier=2.0: {"cagr": 0.049918158539805635, "ann_vol": 0.05689536703831446, "sharpe": 0.8847455994667492, "sharpe_excess": 0.7647664761525027, "max_drawdown": -0.07239669512453362, "total_return": 0.40524590439762886, "turnover": 3.4951669520186637, "n_trades": 1443}
PARAM_COMBOS_TRIED: 6
STRATEGY IS: {"cagr": 0.05175467881621909, "ann_vol": 0.05690588827606645, "sharpe": 0.9153100695320691, "sharpe_excess": 0.7953167272546914, "max_drawdown": -0.07197511326523587, "total_return": 0.422503423779095, "turnover": 3.4952781546654887, "n_trades": 1443}
BENCHMARK SPY IS: {"cagr": 0.12935355325961773, "ann_vol": 0.1750528183985515, "sharpe": 0.7830823345988218, "sharpe_excess": 0.7442126059269972, "max_drawdown": -0.3372273754869102, "total_return": 1.3386804653258837, "turnover": 0.14311026305028995, "n_trades": 1}
STRATEGY OOS: {"cagr": 0.030869445053997246, "ann_vol": 0.060655003173946474, "sharpe": 0.5315971289646584, "sharpe_excess": 0.02682510467990716, "max_drawdown": -0.13436404759702336, "total_return": 0.16347313347547687, "turnover": 2.845293221001342, "n_trades": 826}
BENCHMARK SPY OOS: {"cagr": 0.1440071482391192, "ann_vol": 0.17115851724596548, "sharpe": 0.8715827010666383, "sharpe_excess": 0.692501224020122, "max_drawdown": -0.2449234010504281, "total_return": 0.9542692126189276, "turnover": 0.0, "n_trades": 0}
STRATEGY FULL: {"cagr": 0.04301023517729852, "ann_vol": 0.05848899825905291, "sharpe": 0.7493212259299568, "sharpe_excess": 0.46339077059380024, "max_drawdown": -0.13436404759702347, "total_return": 0.6550445158438598, "turnover": 3.224720578629501, "n_trades": 2269}
BENCHMARK SPY FULL: {"cagr": 0.13543019955665736, "ann_vol": 0.17341427888875272, "sharpe": 0.8195207566602714, "sharpe_excess": 0.7230422636726372, "max_drawdown": -0.3372273754869102, "total_return": 3.5704112315396825, "turnover": 0.08354031939254072, "n_trades": 1}
RESULTS_JSON: {"strategy": "707_ kernel_learning_for_mean_variance_tradin", "data_range": {"start": "2014-01-07", "end": "2025-12-31"}, "is": {"cagr": 0.05175467881621909, "ann_vol": 0.05690588827606645, "sharpe": 0.9153100695320691, "sharpe_excess": 0.7953167272546914, "max_drawdown": -0.07197511326523587, "total_return": 0.422503423779095, "turnover": 3.4952781546654887, "n_trades": 1443}, "oos": {"cagr": 0.030869445053997246, "ann_vol": 0.060655003173946474, "sharpe": 0.5315971289646584, "sharpe_excess": 0.02682510467990716, "max_drawdown": -0.13436404759702336, "total_return": 0.16347313347547687, "turnover": 2.845293221001342, "n_trades": 826}, "full": {"cagr": 0.04301023517729852, "ann_vol": 0.05848899825905291, "sharpe": 0.7493212259299568, "sharpe_excess": 0.46339077059380024, "max_drawdown": -0.13436404759702347, "total_return": 0.6550445158438598, "turnover": 3.224720578629501, "n_trades": 2269}, "benchmark": {"ticker": "SPY", "is": {"cagr": 0.12935355325961773, "ann_vol": 0.1750528183985515, "sharpe": 0.7830823345988218, "sharpe_excess": 0.7442126059269972, "max_drawdown": -0.3372273754869102, "total_return": 1.3386804653258837, "turnover": 0.14311026305028995, "n_trades": 1}, "oos": {"cagr": 0.1440071482391192, "ann_vol": 0.17115851724596548, "sharpe": 0.8715827010666383, "sharpe_excess": 0.692501224020122, "max_drawdown": -0.2449234010504281, "total_return": 0.9542692126189276, "turnover": 0.0, "n_trades": 0}, "full": {"cagr": 0.13543019955665736, "ann_vol": 0.17341427888875272, "sharpe": 0.8195207566602714, "sharpe_excess": 0.7230422636726372, "max_drawdown": -0.3372273754869102, "total_return": 3.5704112315396825, "turnover": 0.08354031939254072, "n_trades": 1}}}
```
