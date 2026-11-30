# backtest_results — 850_portfolio_optimization_with_feedback_str

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C493；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/850_portfolio_optimization_with_feedback_str && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-28 04:22:56 CET；耗时：2s；退出码：0
- 日志路径：/workspace/investment-system/strategies/850_portfolio_optimization_with_feedback_str/logs/run_20261128_042256.log
- 日志 sha256：5fdeea83982ed095e51b418131ba95ec297d72cd8bbddad04d9df54a584273a6
- 全样本 n_trades：34
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-28T03:20:12+00:00
PRICE_ADJUSTMENT: yfinance auto_adjust=False; Yahoo split-normalized prices; distributions reinvested at the ex-date open
ROBUSTNESS (IS only)
risk_aversion_1_5: {"cagr": 0.11955017149808245, "ann_vol": 0.1307678416441909, "sharpe": 0.9292528682976468, "sharpe_excess": 0.8736898464602618, "max_drawdown": -0.19351847234803532, "total_return": 0.9673069684452433, "turnover": 0.16682068894296587, "n_trades": 1}
risk_aversion_2_5: {"cagr": 0.11955017149808245, "ann_vol": 0.1307678416441909, "sharpe": 0.9292528682976468, "sharpe_excess": 0.8736898464602618, "max_drawdown": -0.19351847234803532, "total_return": 0.9673069684452433, "turnover": 0.16682068894296587, "n_trades": 1}
state_window_210: {"cagr": 0.11955017149808245, "ann_vol": 0.1307678416441909, "sharpe": 0.9292528682976468, "sharpe_excess": 0.8736898464602618, "max_drawdown": -0.19351847234803532, "total_return": 0.9673069684452433, "turnover": 0.16682068894296587, "n_trades": 1}
state_window_294: {"cagr": 0.11955017149808245, "ann_vol": 0.1307678416441909, "sharpe": 0.9292528682976468, "sharpe_excess": 0.8736898464602618, "max_drawdown": -0.19351847234803532, "total_return": 0.9673069684452433, "turnover": 0.16682068894296587, "n_trades": 1}
unconditional_scenarios: {"cagr": 0.11955017149808245, "ann_vol": 0.1307678416441909, "sharpe": 0.9292528682976468, "sharpe_excess": 0.8736898464602618, "max_drawdown": -0.19351847234803532, "total_return": 0.9673069684452433, "turnover": 0.16682068894296587, "n_trades": 1}
double_friction: {"cagr": 0.11947548326833046, "ann_vol": 0.13077131118128252, "sharpe": 0.928721292481752, "sharpe_excess": 0.873159992085945, "max_drawdown": -0.1935184723480352, "total_return": 0.966520674692863, "turnover": 0.1667540140073372, "n_trades": 1}
IS: {"cagr": 0.11955017149808245, "ann_vol": 0.1307678416441909, "sharpe": 0.9292528682976468, "sharpe_excess": 0.8736898464602618, "max_drawdown": -0.19351847234803532, "total_return": 0.9673069684452433, "turnover": 0.16682068894296587, "n_trades": 1}
BENCHMARK IS (SPY buy and hold): {"cagr": 0.11955017149808245, "ann_vol": 0.1307678416441909, "sharpe": 0.9292528682976468, "sharpe_excess": 0.8736898464602618, "max_drawdown": -0.19351847234803532, "total_return": 0.9673069684452433, "turnover": 0.16682068894296587, "n_trades": 1}
OOS: {"cagr": 0.12140984263467014, "ann_vol": 0.1986105705623804, "sharpe": 0.6766090628802635, "sharpe_excess": 0.5448256113480433, "max_drawdown": -0.3372273754869103, "total_return": 0.9851634520811741, "turnover": 0.8159949449720578, "n_trades": 33}
BENCHMARK OOS (SPY buy and hold): {"cagr": 0.15035271956882235, "ann_vol": 0.20744531436948346, "sharpe": 0.7793599405271021, "sharpe_excess": 0.6531625108342733, "max_drawdown": -0.3372273754869103, "total_return": 1.312174299125271, "turnover": 0.0, "n_trades": 0}
FULL: {"cagr": 0.12047900505913645, "ann_vol": 0.16809693591713543, "sharpe": 0.7611369500385047, "sharpe_excess": 0.6617121789668573, "max_drawdown": -0.3372273754869102, "total_return": 2.905425892782147, "turnover": 0.4911927161437182, "n_trades": 34}
BENCHMARK FULL (SPY buy and hold): {"cagr": 0.134836737274719, "ann_vol": 0.17334916291034044, "sharpe": 0.8167456438840828, "sharpe_excess": 0.7203313257029637, "max_drawdown": -0.3372273754869102, "total_return": 3.5487566109291704, "turnover": 0.08346561971632818, "n_trades": 1}
LOOK_AHEAD_CHECK: prior-session close signal; completed scenarios only; open-only fill sizing; lagged DTB3; split-consistent prices and ex-date distributions; IS-only variants and fixed walk-forward OOS specification
RUN_STATUS: 已回测 | REVIEW_STATUS: pending review / new
PARAM_COMBOS_TRIED: 7
RESULTS_JSON: {"strategy": "850_portfolio_optimization_with_feedback_str", "data_range": {"start": "2014-01-02", "end": "2025-12-31"}, "is": {"cagr": 0.11955017149808245, "ann_vol": 0.1307678416441909, "sharpe": 0.9292528682976468, "sharpe_excess": 0.8736898464602618, "max_drawdown": -0.19351847234803532, "total_return": 0.9673069684452433, "turnover": 0.16682068894296587, "n_trades": 1}, "oos": {"cagr": 0.12140984263467014, "ann_vol": 0.1986105705623804, "sharpe": 0.6766090628802635, "sharpe_excess": 0.5448256113480433, "max_drawdown": -0.3372273754869103, "total_return": 0.9851634520811741, "turnover": 0.8159949449720578, "n_trades": 33}, "full": {"cagr": 0.12047900505913645, "ann_vol": 0.16809693591713543, "sharpe": 0.7611369500385047, "sharpe_excess": 0.6617121789668573, "max_drawdown": -0.3372273754869102, "total_return": 2.905425892782147, "turnover": 0.4911927161437182, "n_trades": 34}, "benchmark": {"cagr": 0.134836737274719, "ann_vol": 0.17334916291034044, "sharpe": 0.8167456438840828, "sharpe_excess": 0.7203313257029637, "max_drawdown": -0.3372273754869102, "total_return": 3.5487566109291704, "turnover": 0.08346561971632818, "n_trades": 1}}
```
