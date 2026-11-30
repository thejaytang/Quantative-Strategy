# backtest_results — 606_regime_adaptive_continual_learning_for_p

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C202；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/606_regime_adaptive_continual_learning_for_p && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-27 18:29:13 CET；耗时：57s；退出码：0
- 日志路径：/workspace/investment-system/strategies/606_regime_adaptive_continual_learning_for_p/logs/run_20261127_182913.log
- 日志 sha256：619a7914f47d5a0cbe7cb64255c10f2fe35a210964835ab940072b78882f120c
- 全样本 n_trades：843
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-27T17:20:38+00:00
PRICE_ADJUSTMENT: Yahoo Finance split-adjusted OHLC, explicit ex-date cash distributions
ROBUSTNESS: IS only
  default | {"cagr": 0.05364967615983063, "ann_vol": 0.09092785794726393, "sharpe": 0.6203334984094022, "sharpe_excess": 0.5689840259414346, "max_drawdown": -0.1454940449658889, "total_return": 0.8710468529410342, "turnover": 62.052287372634524, "n_trades": 603}
  regimes=2 | {"cagr": 0.0512414589722161, "ann_vol": 0.09276923290432346, "sharpe": 0.5851985598348197, "sharpe_excess": 0.5348843056158477, "max_drawdown": -0.14428471242348573, "total_return": 0.8204191724667673, "turnover": 54.82067328125917, "n_trades": 554}
  regimes=4 | {"cagr": 0.05310796247300131, "ann_vol": 0.09075197835438664, "sharpe": 0.6157112317496484, "sharpe_excess": 0.5639809913185269, "max_drawdown": -0.1455821997982073, "total_return": 0.8595472710144512, "turnover": 68.79885583251001, "n_trades": 650}
  regimes=1 | {"cagr": 0.0598728212009898, "ann_vol": 0.09644398756140432, "sharpe": 0.6513019467030072, "sharpe_excess": 0.6031855629641487, "max_drawdown": -0.1584492618493566, "total_return": 1.0079108472463956, "turnover": 29.28740059483982, "n_trades": 433}
  cost_bps=20 | {"cagr": 0.048225497784864846, "ann_vol": 0.09102546243662653, "sharpe": 0.5630538038027626, "sharpe_excess": 0.5116855018131428, "max_drawdown": -0.1455105901270204, "total_return": 0.7587865122068325, "turnover": 62.01378870908532, "n_trades": 603}
LOOKAHEAD_SELF_CHECK: close signal, later open sizing and fills, nonnegative cash.
LOOKAHEAD_SELF_CHECK: Treasury quotes delayed, ETF distributions credited to prior positions.
LOOKAHEAD_SELF_CHECK: split-normalized units, explicit distributions, no adjusted-close fill inputs.
LOOKAHEAD_SELF_CHECK: standalone IS weights and daily results exactly match the full-run prefix.
已回测 | 2008-05-01 to 2025-04-29 | IS end 2020-04-30 | Excess reference BIL
  IS strategy | {"cagr": 0.05364967615983063, "ann_vol": 0.09092785794726393, "sharpe": 0.6203334984094022, "sharpe_excess": 0.5689840259414346, "max_drawdown": -0.1454940449658889, "total_return": 0.8710468529410342, "turnover": 62.052287372634524, "n_trades": 603}
  IS benchmark | {"cagr": 0.05956290608029047, "ann_vol": 0.07830543917725676, "sharpe": 0.7780790176198973, "sharpe_excess": 0.7126888994242387, "max_drawdown": -0.2053249157657172, "total_return": 1.0008835868864323, "turnover": 4.754913925660665, "n_trades": 864}
  OOS strategy | {"cagr": 0.08847464762472845, "ann_vol": 0.10392335889944082, "sharpe": 0.8678651175566401, "sharpe_excess": 0.6266084659431709, "max_drawdown": -0.21103550358678191, "total_return": 0.5253203629408678, "turnover": 19.125848773907247, "n_trades": 240}
  OOS benchmark | {"cagr": 0.05171616813931168, "ann_vol": 0.08776304678365668, "sharpe": 0.618409232094936, "sharpe_excess": 0.332809891630416, "max_drawdown": -0.21286062158024444, "total_return": 0.28545908225118466, "turnover": 1.2802223615606667, "n_trades": 360}
  FULL strategy | {"cagr": 0.06375361429398563, "ann_vol": 0.0949192094443692, "sharpe": 0.6987173582797015, "sharpe_excess": 0.5864583473970943, "max_drawdown": -0.2110355035867829, "total_return": 1.8539458648073714, "turnover": 81.17813614654176, "n_trades": 843}
  FULL benchmark | {"cagr": 0.05725384922534693, "ann_vol": 0.0811853210817741, "sharpe": 0.7264217066537336, "sharpe_excess": 0.5919166900350877, "max_drawdown": -0.21286062158024643, "total_return": 1.5720539792904646, "turnover": 6.035136287221331, "n_trades": 1224}
PARAM_COMBOS_TRIED: 5
RESULTS_JSON: {"strategy": "606_regime_adaptive_continual_learning_for_p", "data_range": "2008-05-01 to 2025-04-29", "is": {"cagr": 0.05364967615983063, "ann_vol": 0.09092785794726393, "sharpe": 0.6203334984094022, "sharpe_excess": 0.5689840259414346, "max_drawdown": -0.1454940449658889, "total_return": 0.8710468529410342, "turnover": 62.052287372634524, "n_trades": 603}, "oos": {"cagr": 0.08847464762472845, "ann_vol": 0.10392335889944082, "sharpe": 0.8678651175566401, "sharpe_excess": 0.6266084659431709, "max_drawdown": -0.21103550358678191, "total_return": 0.5253203629408678, "turnover": 19.125848773907247, "n_trades": 240}, "full": {"cagr": 0.06375361429398563, "ann_vol": 0.0949192094443692, "sharpe": 0.6987173582797015, "sharpe_excess": 0.5864583473970943, "max_drawdown": -0.2110355035867829, "total_return": 1.8539458648073714, "turnover": 81.17813614654176, "n_trades": 843}, "benchmark": {"name": "Monthly equal-weight ETF basket", "is": {"cagr": 0.05956290608029047, "ann_vol": 0.07830543917725676, "sharpe": 0.7780790176198973, "sharpe_excess": 0.7126888994242387, "max_drawdown": -0.2053249157657172, "total_return": 1.0008835868864323, "turnover": 4.754913925660665, "n_trades": 864}, "oos": {"cagr": 0.05171616813931168, "ann_vol": 0.08776304678365668, "sharpe": 0.618409232094936, "sharpe_excess": 0.332809891630416, "max_drawdown": -0.21286062158024444, "total_return": 0.28545908225118466, "turnover": 1.2802223615606667, "n_trades": 360}, "full": {"cagr": 0.05725384922534693, "ann_vol": 0.0811853210817741, "sharpe": 0.7264217066537336, "sharpe_excess": 0.5919166900350877, "max_drawdown": -0.21286062158024643, "total_return": 1.5720539792904646, "turnover": 6.035136287221331, "n_trades": 1224}}}
```
