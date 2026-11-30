# backtest_results — 618_mixing_law_uncertainty_in_multivariate_n

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C210；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/618_mixing_law_uncertainty_in_multivariate_n && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-27 18:31:34 CET；耗时：57s；退出码：0
- 日志路径：/workspace/investment-system/strategies/618_mixing_law_uncertainty_in_multivariate_n/logs/run_20261127_183134.log
- 日志 sha256：21dfbe18bdbaabc2d553b373dd3296d5b589c65a16da337212846b2446ed3f64
- 全样本 n_trades：302
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
/workspace/investment-system/strategies/618_mixing_law_uncertainty_in_multivariate_n/strategy.py:43: Pandas4Warning: The 'float_precision' argument is deprecated. Use the default float precision instead.
  prices = pd.read_csv(stream, header=[0, 1], index_col=0, float_precision="round_trip")
DATA_FETCHED_AT: 2026-11-27T17:30:16.484918+00:00
PRICE_ADJUSTMENT: yfinance split-restated Open/Close, explicit ex-date distributions; auto_adjust=False
EXECUTION: close signal, open fill +1 session(s); 5 bps cost + 5 bps slippage per side; excess Sharpe versus BIL
ROBUSTNESS (IS only; fixed official parameters)
  lookback=210 | {"cagr": 0.0167081884828848, "ann_vol": 0.004575741705370002, "sharpe": 3.623706549965085, "sharpe_excess": 0.07871965432123774, "max_drawdown": -0.004112916893829532, "total_return": 0.06838595882970955, "turnover": 0.4017290153114258, "n_trades": 209}
  lookback=294 | {"cagr": 0.01662380894167237, "ann_vol": 0.004671945121890126, "sharpe": 3.5314173712410053, "sharpe_excess": 0.05543202227987295, "max_drawdown": -0.005360431368458984, "total_return": 0.06803203278095071, "turnover": 0.38206628697066797, "n_trades": 195}
  cost=10 bps, slippage=10 bps | {"cagr": 0.016691738896827957, "ann_vol": 0.004609107744560204, "sharpe": 3.5939968390336743, "sharpe_excess": 0.07370914791613807, "max_drawdown": -0.0040305893616499056, "total_return": 0.0683169549114544, "turnover": 0.39937813277893836, "n_trades": 196}
OFFICIAL 已回测 | 2020-01-02 to 2026-06-01 | OOS from 2024-01-01
MODEL_DIAGNOSTICS: 78 signals; retained laws min/median/max 1/3/3; EM iteration limits 1/234; sector ETF fills 225
  IS strategy | {"cagr": 0.01709788173781357, "ann_vol": 0.004521900221542239, "sharpe": 3.7515515966929427, "sharpe_excess": 0.18192452451450886, "max_drawdown": -0.003969773348048045, "total_return": 0.07002164959246726, "turnover": 0.39965592632264324, "n_trades": 196}
  IS SPY buy and hold | {"cagr": 0.11474024885318101, "ann_vol": 0.22241766205934582, "sharpe": 0.60021880822055, "sharpe_excess": 0.5269264534891196, "max_drawdown": -0.3368918857462414, "total_return": 0.5428380248112388, "turnover": 0.2502467711215224, "n_trades": 1}
  OOS strategy | {"cagr": 0.04561917184249187, "ann_vol": 0.0022412508897015535, "sharpe": 19.906595252016803, "sharpe_excess": 1.2080927588624615, "max_drawdown": -0.00010875503598595238, "total_return": 0.1130428036770672, "turnover": 0.06390030808528463, "n_trades": 106}
  OOS SPY buy and hold | {"cagr": 0.2159763809244768, "ann_vol": 0.15019769030073898, "sharpe": 1.3769675344203174, "sharpe_excess": 1.0822892889202012, "max_drawdown": -0.17809124317159408, "total_return": 0.599144597586609, "turnover": 0.0, "n_trades": 0}
  FULL strategy | {"cagr": 0.027716475410941355, "ann_vol": 0.0039192254890752665, "sharpe": 6.978033127210677, "sharpe_excess": 0.20722155765939987, "max_drawdown": -0.003969773348048045, "total_return": 0.19097989685755934, "turnover": 0.27356520687285935, "n_trades": 302}
  FULL SPY buy and hold | {"cagr": 0.15173080487062474, "ann_vol": 0.19836422446812296, "sharpe": 0.8118064950646343, "sharpe_excess": 0.6768444948460793, "max_drawdown": -0.3368918857462414, "total_return": 1.467221092328081, "turnover": 0.15626831269289354, "n_trades": 1}
LOOK_AHEAD_CHECK: month-end information stops at signal close; fill shares use later open; no external releases; split-restated prices and ex-date accruals to prior positions; robustness ends in IS and the official OOS rolls forward with fixed settings
PARAM_COMBOS_TRIED: 4
RESULTS_JSON: {"strategy": "618_mixing_law_uncertainty_in_multivariate_n", "data_range": "2020-01-02 to 2026-06-01", "is": {"cagr": 0.01709788173781357, "ann_vol": 0.004521900221542239, "sharpe": 3.7515515966929427, "sharpe_excess": 0.18192452451450886, "max_drawdown": -0.003969773348048045, "total_return": 0.07002164959246726, "turnover": 0.39965592632264324, "n_trades": 196}, "oos": {"cagr": 0.04561917184249187, "ann_vol": 0.0022412508897015535, "sharpe": 19.906595252016803, "sharpe_excess": 1.2080927588624615, "max_drawdown": -0.00010875503598595238, "total_return": 0.1130428036770672, "turnover": 0.06390030808528463, "n_trades": 106}, "full": {"cagr": 0.027716475410941355, "ann_vol": 0.0039192254890752665, "sharpe": 6.978033127210677, "sharpe_excess": 0.20722155765939987, "max_drawdown": -0.003969773348048045, "total_return": 0.19097989685755934, "turnover": 0.27356520687285935, "n_trades": 302}, "benchmark": {"name": "SPY buy and hold", "is": {"cagr": 0.11474024885318101, "ann_vol": 0.22241766205934582, "sharpe": 0.60021880822055, "sharpe_excess": 0.5269264534891196, "max_drawdown": -0.3368918857462414, "total_return": 0.5428380248112388, "turnover": 0.2502467711215224, "n_trades": 1}, "oos": {"cagr": 0.2159763809244768, "ann_vol": 0.15019769030073898, "sharpe": 1.3769675344203174, "sharpe_excess": 1.0822892889202012, "max_drawdown": -0.17809124317159408, "total_return": 0.599144597586609, "turnover": 0.0, "n_trades": 0}, "full": {"cagr": 0.15173080487062474, "ann_vol": 0.19836422446812296, "sharpe": 0.8118064950646343, "sharpe_excess": 0.6768444948460793, "max_drawdown": -0.3368918857462414, "total_return": 1.467221092328081, "turnover": 0.15626831269289354, "n_trades": 1}}}
```
