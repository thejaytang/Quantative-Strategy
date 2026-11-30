# backtest_results — 823_practical_portfolio_optimization_with_me

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C372；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/823_practical_portfolio_optimization_with_me && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-28 03:50:21 CET；耗时：5s；退出码：0
- 日志路径：/workspace/investment-system/strategies/823_practical_portfolio_optimization_with_me/logs/run_20261128_035021.log
- 日志 sha256：fb7bdd5b84f140cf6c0f29d983e94e51a61aba6a9a85ab7d8f1ff695991e877c
- 全样本 n_trades：612
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-28T02:47:18+00:00
PRICE_ADJUSTMENT: Yahoo Finance via yfinance auto_adjust=False; split-normalized OHLC with cash distributions reinvested at the ex-date open.
ROBUSTNESS (IS ONLY)
  lookback_sessions=210: {"cagr": 0.008353836036517626, "ann_vol": 0.09479824992559781, "sharpe": 0.1353176300885656, "sharpe_excess": 0.0504894325341577, "max_drawdown": -0.19877036776682133, "total_return": 0.05114684637717559, "turnover": 6.770635950599485, "n_trades": 358}
  lookback_sessions=294: {"cagr": 0.003996279854646678, "ann_vol": 0.08812462124445164, "sharpe": 0.08948529043992312, "sharpe_excess": -0.0017366433305252824, "max_drawdown": -0.2694299308135205, "total_return": 0.024202303361643862, "turnover": 5.572367248738704, "n_trades": 379}
  shortlist_size=5: {"cagr": 0.0023740216349614762, "ann_vol": 0.09227561331305845, "sharpe": 0.07193501384870987, "sharpe_excess": -0.015175229042528611, "max_drawdown": -0.21220120500913364, "total_return": 0.014319393226263966, "turnover": 6.117428251014689, "n_trades": 338}
  shortlist_size=7: {"cagr": -0.00991731810573826, "ann_vol": 0.09192558888246279, "sharpe": -0.062297251271488614, "sharpe_excess": -0.14965547331348927, "max_drawdown": -0.25348610289109963, "total_return": -0.058010718361543256, "turnover": 6.76481670261103, "n_trades": 416}
  higher_cost_and_slippage: {"cagr": -0.007548379266920535, "ann_vol": 0.09192502867711423, "sharpe": -0.03631322755035196, "sharpe_excess": -0.12367446439179239, "max_drawdown": -0.25146737099512984, "total_return": -0.04441542682657129, "turnover": 6.90388078222394, "n_trades": 378}
ROBUSTNESS_BASELINE_IS: {"cagr": -0.000666816631094469, "ann_vol": 0.09172031859212915, "sharpe": 0.03873508708273353, "sharpe_excess": -0.04887591919711771, "max_drawdown": -0.23802619213507425, "total_return": -0.003991599636044896, "turnover": 6.906901141527351, "n_trades": 378}
IS: {"cagr": -0.000666816631094469, "ann_vol": 0.09172031859212915, "sharpe": 0.03873508708273353, "sharpe_excess": -0.04887591919711771, "max_drawdown": -0.23802619213507425, "total_return": -0.003991599636044896, "turnover": 6.906901141527351, "n_trades": 378}
BENCHMARK_IS (SPY): {"cagr": 0.1257186805681323, "ann_vol": 0.18337119354341422, "sharpe": 0.7381606980594473, "sharpe_excess": 0.6942240280497205, "max_drawdown": -0.33722737548690984, "total_return": 1.0341133546121308, "turnover": 0.16661035853623526, "n_trades": 1}
OOS: {"cagr": 0.03656683971654617, "ann_vol": 0.12027061393265284, "sharpe": 0.3588442850539197, "sharpe_excess": 0.1257809966368888, "max_drawdown": -0.20178413947065887, "total_return": 0.15399403364866981, "turnover": 6.3113894961538435, "n_trades": 234}
BENCHMARK_OOS (SPY): {"cagr": 0.13553196625711217, "ann_vol": 0.16483565960865773, "sharpe": 0.8536986060202371, "sharpe_excess": 0.6835673549683442, "max_drawdown": -0.24492340105042631, "total_return": 0.6601232150508585, "turnover": 0.0, "n_trades": 0}
FULL: {"cagr": 0.014042762226267769, "ann_vol": 0.10405245851785483, "sharpe": 0.1861850058404416, "sharpe_excess": 0.032131705429011, "max_drawdown": -0.253582039767802, "total_return": 0.1493877514839581, "turnover": 6.669027849158363, "n_trades": 612}
BENCHMARK_FULL (SPY): {"cagr": 0.12962832107324007, "ann_vol": 0.17616783138708028, "sharpe": 0.7805025982811322, "sharpe_excess": 0.6894466653583319, "max_drawdown": -0.33722737548690984, "total_return": 2.376878802036539, "turnover": 0.10005892358833525, "n_trades": 1}
LOOK_AHEAD_CHECK: lagged close-return fit, ex-date distributions, open-only fill sizing, split-normalized price ratios, IS-only variants.
PARAM_COMBOS_TRIED: 6
已回测
RESULTS_JSON: {"strategy": "823_ practical_portfolio_optimization_with_me", "data_range": {"start": "2015-01-02", "end": "2024-12-31"}, "is": {"cagr": -0.000666816631094469, "ann_vol": 0.09172031859212915, "sharpe": 0.03873508708273353, "sharpe_excess": -0.04887591919711771, "max_drawdown": -0.23802619213507425, "total_return": -0.003991599636044896, "turnover": 6.906901141527351, "n_trades": 378}, "oos": {"cagr": 0.03656683971654617, "ann_vol": 0.12027061393265284, "sharpe": 0.3588442850539197, "sharpe_excess": 0.1257809966368888, "max_drawdown": -0.20178413947065887, "total_return": 0.15399403364866981, "turnover": 6.3113894961538435, "n_trades": 234}, "full": {"cagr": 0.014042762226267769, "ann_vol": 0.10405245851785483, "sharpe": 0.1861850058404416, "sharpe_excess": 0.032131705429011, "max_drawdown": -0.253582039767802, "total_return": 0.1493877514839581, "turnover": 6.669027849158363, "n_trades": 612}, "benchmark": {"cagr": 0.12962832107324007, "ann_vol": 0.17616783138708028, "sharpe": 0.7805025982811322, "sharpe_excess": 0.6894466653583319, "max_drawdown": -0.33722737548690984, "total_return": 2.376878802036539, "turnover": 0.10005892358833525, "n_trades": 1}}
```
