# backtest_results — 924_a_robust_stochastic_control_problem_with

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C352；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/924_a_robust_stochastic_control_problem_with && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-28 06:16:08 CET；耗时：3s；退出码：0
- 日志路径：/workspace/investment-system/strategies/924_a_robust_stochastic_control_problem_with/logs/run_20261128_061608.log
- 日志 sha256：7dbd7d48eb3ff9a53b493bd5e47959160ca487c91e89954dd277908b551fe332
- 全样本 n_trades：524
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-28T05:12:09+00:00
PRICE_ADJUSTMENT: yfinance auto_adjust=False, split-normalized Open/Close, explicit ex-date distributions
ROBUSTNESS (IS only)
  official: {"cagr": 0.056500499533453485, "ann_vol": 0.08525885583875598, "sharpe": 0.6874829475797878, "sharpe_excess": 0.6588826998497349, "max_drawdown": -0.14121500581390978, "total_return": 0.7310841624826385, "turnover": 3.2723092483226615, "n_trades": 313}
  risk_aversion=8: {"cagr": 0.05466656565211925, "ann_vol": 0.08744096923175507, "sharpe": 0.6526131856625588, "sharpe_excess": 0.6247457121629391, "max_drawdown": -0.15156534141211464, "total_return": 0.7013155736367973, "turnover": 3.2381685687171373, "n_trades": 307}
  risk_aversion=12: {"cagr": 0.05756748353176966, "ann_vol": 0.08294124147515325, "sharpe": 0.7165055632659302, "sharpe_excess": 0.6871012997970037, "max_drawdown": -0.135875334204119, "total_return": 0.7486184264616367, "turnover": 3.2975277357575017, "n_trades": 319}
  drift_error_radius=0.25: {"cagr": 0.05820372663408202, "ann_vol": 0.08807836789392631, "sharpe": 0.6865481657566871, "sharpe_excess": 0.6587796266957763, "max_drawdown": -0.13567417528469372, "total_return": 0.7591500203818031, "turnover": 3.286734118920833, "n_trades": 334}
  drift_error_radius=0.75: {"cagr": 0.05455223805390075, "ann_vol": 0.0795036422246325, "sharpe": 0.7080381483582572, "sharpe_excess": 0.6775075209757683, "max_drawdown": -0.12384875132911322, "total_return": 0.699475143203866, "turnover": 3.6920284694365066, "n_trades": 311}
  cost and slippage x2: {"cagr": 0.054083103717266656, "ann_vol": 0.08529605501962727, "sharpe": 0.6603590977271138, "sharpe_excess": 0.6317937682104292, "max_drawdown": -0.1460666849704536, "total_return": 0.6919418249149369, "turnover": 3.271582305742597, "n_trades": 313}
  one reference model with point drift: {"cagr": 0.04720726718339874, "ann_vol": 0.09467178337426987, "sharpe": 0.5347529871980611, "sharpe_excess": 0.508818798973962, "max_drawdown": -0.1420728651889488, "total_return": 0.5849241948611661, "turnover": 2.970284126570697, "n_trades": 330}
LOOK_AHEAD_CHECK: close signal, open sizing after 1 session(s); IS prefix matched
LOOK_AHEAD_CHECK: no external releases; ex-date cash delayed; split-normalized units; IS-only sensitivity
IS: {"cagr": 0.056500499533453485, "ann_vol": 0.08525885583875598, "sharpe": 0.6874829475797878, "sharpe_excess": 0.6588826998497349, "max_drawdown": -0.14121500581390978, "total_return": 0.7310841624826385, "turnover": 3.2723092483226615, "n_trades": 313}
BENCHMARK IS: {"cagr": 0.03826170443026711, "ann_vol": 0.07055773393634364, "sharpe": 0.5674832726223182, "sharpe_excess": 0.5316229796124596, "max_drawdown": -0.15722270108111458, "total_return": 0.4548208543741068, "turnover": 0.41578682513189913, "n_trades": 600}
OOS: {"cagr": 0.1322503664649881, "ann_vol": 0.11117745708140302, "sharpe": 1.1732460245195495, "sharpe_excess": 0.9458981084375538, "max_drawdown": -0.16429005554285536, "total_return": 1.380899477730289, "turnover": 3.5598021343095523, "n_trades": 211}
BENCHMARK OOS: {"cagr": 0.09498464432745135, "ann_vol": 0.08165961776446742, "sharpe": 1.1522478230546847, "sharpe_excess": 0.8422808278463187, "max_drawdown": -0.14921149651368615, "total_return": 0.884649864218533, "turnover": 0.3362495343076523, "n_trades": 420}
FULL: {"cagr": 0.08704530541783773, "ann_vol": 0.09678445103836224, "sharpe": 0.9110652166247347, "sharpe_excess": 0.7888422595001824, "max_drawdown": -0.16429005554285525, "total_return": 3.121537378362077, "turnover": 3.390641212620353, "n_trades": 524}
BENCHMARK FULL: {"cagr": 0.06124407392301334, "ann_vol": 0.07533503232412493, "sharpe": 0.8268135754971159, "sharpe_excess": 0.668691321115428, "max_drawdown": -0.15722270108111458, "total_return": 1.741827925658436, "turnover": 0.3830493059900202, "n_trades": 1020}
PARAM_COMBOS_TRIED: 7
RESULTS_JSON: {"strategy": "924_ a_robust_stochastic_control_problem_with", "data_range": {"start": "2009-01-02", "end": "2025-12-31", "is_end": "2018-12-31", "oos_start": "2019-01-02"}, "is": {"cagr": 0.056500499533453485, "ann_vol": 0.08525885583875598, "sharpe": 0.6874829475797878, "sharpe_excess": 0.6588826998497349, "max_drawdown": -0.14121500581390978, "total_return": 0.7310841624826385, "turnover": 3.2723092483226615, "n_trades": 313}, "oos": {"cagr": 0.1322503664649881, "ann_vol": 0.11117745708140302, "sharpe": 1.1732460245195495, "sharpe_excess": 0.9458981084375538, "max_drawdown": -0.16429005554285536, "total_return": 1.380899477730289, "turnover": 3.5598021343095523, "n_trades": 211}, "full": {"cagr": 0.08704530541783773, "ann_vol": 0.09678445103836224, "sharpe": 0.9110652166247347, "sharpe_excess": 0.7888422595001824, "max_drawdown": -0.16429005554285525, "total_return": 3.121537378362077, "turnover": 3.390641212620353, "n_trades": 524}, "benchmark": {"name": "same ETFs, monthly equal weights", "is": {"cagr": 0.03826170443026711, "ann_vol": 0.07055773393634364, "sharpe": 0.5674832726223182, "sharpe_excess": 0.5316229796124596, "max_drawdown": -0.15722270108111458, "total_return": 0.4548208543741068, "turnover": 0.41578682513189913, "n_trades": 600}, "oos": {"cagr": 0.09498464432745135, "ann_vol": 0.08165961776446742, "sharpe": 1.1522478230546847, "sharpe_excess": 0.8422808278463187, "max_drawdown": -0.14921149651368615, "total_return": 0.884649864218533, "turnover": 0.3362495343076523, "n_trades": 420}, "full": {"cagr": 0.06124407392301334, "ann_vol": 0.07533503232412493, "sharpe": 0.8268135754971159, "sharpe_excess": 0.668691321115428, "max_drawdown": -0.15722270108111458, "total_return": 1.741827925658436, "turnover": 0.3830493059900202, "n_trades": 1020}}}
```
