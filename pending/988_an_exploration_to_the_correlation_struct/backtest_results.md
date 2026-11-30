# backtest_results — 988_an_exploration_to_the_correlation_struct

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C401；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/988_an_exploration_to_the_correlation_struct && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-28 19:07:49 CET；耗时：2s；退出码：0
- 日志路径：/workspace/investment-system/strategies/988_an_exploration_to_the_correlation_struct/logs/run_20261128_190749.log
- 日志 sha256：1828a7366b72fb098a5de44c26d01a70ffa689b0d1a60ba5db3674a26385ff42
- 全样本 n_trades：112
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-28T16:18:08.493724+00:00
PRICE_ADJUSTMENT: Yahoo Finance split-adjusted OHLC (auto_adjust=False) with separate cash distributions
ROBUSTNESS (IS only)
lookback_21_months: {"cagr": 0.05171981144905047, "ann_vol": 0.118031639591312, "sharpe": 0.4864132765283, "sharpe_excess": 0.4247449295197608, "max_drawdown": -0.1932613742463528, "total_return": 0.3528608427899147, "turnover": 5.182091255494742, "n_trades": 55}
lookback_27_months: {"cagr": 0.05218042922136634, "ann_vol": 0.1128179140661216, "sharpe": 0.5074418519547258, "sharpe_excess": 0.44298984660480606, "max_drawdown": -0.19326137424635204, "total_return": 0.3564157896321771, "turnover": 5.852764860938688, "n_trades": 65}
contraction_two_clusters: {"cagr": 0.09139940906159727, "ann_vol": 0.1291455295797189, "sharpe": 0.742161486339416, "sharpe_excess": 0.685906233001763, "max_drawdown": -0.1932613742463526, "total_return": 0.6890673846272584, "turnover": 2.8528591907861665, "n_trades": 41}
double_costs: {"cagr": 0.05316797797348172, "ann_vol": 0.11616874488220444, "sharpe": 0.5042137160349001, "sharpe_excess": 0.4415902580588037, "max_drawdown": -0.19326319084824983, "total_return": 0.3640637102000377, "turnover": 6.511623454769303, "n_trades": 65}
ALLOCATION_SWITCHES: 30
PARAM_COMBOS_TRIED: 5
IS: {"cagr": 0.05660293679705397, "ann_vol": 0.11618667939315384, "sharpe": 0.532191284144336, "sharpe_excess": 0.4695531311029849, "max_drawdown": -0.19326137424635204, "total_return": 0.3909456352586824, "turnover": 6.514877145915641, "n_trades": 65}
OOS: {"cagr": 0.09197438442165407, "ann_vol": 0.18847685923418883, "sharpe": 0.56274384937879, "sharpe_excess": 0.42389971893565315, "max_drawdown": -0.28256621412150995, "total_return": 0.6956324678312644, "turnover": 3.6814515787332502, "n_trades": 47}
FULL: {"cagr": 0.07415518336482929, "ann_vol": 0.15651821768448557, "sharpe": 0.5362584069713201, "sharpe_excess": 0.4294921789045847, "max_drawdown": -0.28256621412151006, "total_return": 1.3585325801328194, "turnover": 5.099103204460689, "n_trades": 112}
BENCHMARK: {"ticker": "SPY", "cagr": 0.1345932185971721, "ann_vol": 0.17322079095745987, "sharpe": 0.8171165379363992, "sharpe_excess": 0.7206289856034467, "max_drawdown": -0.3368918857462416, "total_return": 3.54773783058638, "turnover": 0.10029685388900719, "n_trades": 48}
RESULTS_JSON: {"strategy": "988_ an_exploration_to_the_correlation_struct", "data_range": {"start": "2014-01-02", "end": "2025-12-31"}, "is": {"cagr": 0.05660293679705397, "ann_vol": 0.11618667939315384, "sharpe": 0.532191284144336, "sharpe_excess": 0.4695531311029849, "max_drawdown": -0.19326137424635204, "total_return": 0.3909456352586824, "turnover": 6.514877145915641, "n_trades": 65}, "oos": {"cagr": 0.09197438442165407, "ann_vol": 0.18847685923418883, "sharpe": 0.56274384937879, "sharpe_excess": 0.42389971893565315, "max_drawdown": -0.28256621412150995, "total_return": 0.6956324678312644, "turnover": 3.6814515787332502, "n_trades": 47}, "full": {"cagr": 0.07415518336482929, "ann_vol": 0.15651821768448557, "sharpe": 0.5362584069713201, "sharpe_excess": 0.4294921789045847, "max_drawdown": -0.28256621412151006, "total_return": 1.3585325801328194, "turnover": 5.099103204460689, "n_trades": 112}, "benchmark": {"ticker": "SPY", "cagr": 0.1345932185971721, "ann_vol": 0.17322079095745987, "sharpe": 0.8171165379363992, "sharpe_excess": 0.7206289856034467, "max_drawdown": -0.3368918857462416, "total_return": 3.54773783058638, "turnover": 0.10029685388900719, "n_trades": 48}}
```
