# backtest_results — 1065_hamilton_jacobi_bellman_equation_arising

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C507；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/1065_hamilton_jacobi_bellman_equation_arising && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-29 10:56:52 CET；耗时：2s；退出码：0
- 日志路径：/workspace/investment-system/strategies/1065_hamilton_jacobi_bellman_equation_arising/logs/run_20261129_105652.log
- 日志 sha256：cb7919a7e2161813ede6157be9703d8c72b5b91271ccea4d1c41971d454fb02f
- 全样本 n_trades：360
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-29T09:53:10+00:00
PRICE_ADJUSTMENT: Yahoo Finance split-adjusted OHLC, ex-date cash distributions (yfinance auto_adjust=False)
ROBUSTNESS (IS ONLY)
  lookback_50: {"cagr": 0.04659144514159608, "ann_vol": 0.12939260486110277, "sharpe": 0.41676454776831634, "sharpe_excess": 0.39941368345829087, "max_drawdown": -0.22810845322392315, "total_return": 0.5762127751219468, "turnover": 13.94827989770848, "n_trades": 204}
  lookback_70: {"cagr": 0.033100813326432776, "ann_vol": 0.12059090087926433, "sharpe": 0.33052636230949817, "sharpe_excess": 0.3114978467115724, "max_drawdown": -0.2509288819093567, "total_return": 0.38456959663103674, "turnover": 11.73345190744716, "n_trades": 204}
  risk_aversion_3: {"cagr": 0.0438086106283011, "ann_vol": 0.12761013593676507, "sharpe": 0.39993741700528823, "sharpe_excess": 0.3825559713527615, "max_drawdown": -0.23534306503820468, "total_return": 0.5348324287110797, "turnover": 12.949149680968329, "n_trades": 193}
  risk_aversion_5: {"cagr": 0.041017104284700956, "ann_vol": 0.12037432225834636, "sharpe": 0.39428825512809595, "sharpe_excess": 0.37585673737894476, "max_drawdown": -0.2122872596501384, "total_return": 0.49430791683638775, "turnover": 12.889321528755021, "n_trades": 223}
  drift_uncertainty_0: {"cagr": 0.03684700530874907, "ann_vol": 0.144899570013506, "sharpe": 0.32231818834932235, "sharpe_excess": 0.3067513259816457, "max_drawdown": -0.33434000018560384, "total_return": 0.43556234047972575, "turnover": 11.41438881661806, "n_trades": 201}
  drift_uncertainty_0_75: {"cagr": 0.03383344494935425, "ann_vol": 0.11204918544142616, "sharpe": 0.35314729747337575, "sharpe_excess": 0.33298598673301427, "max_drawdown": -0.20381582647040541, "total_return": 0.3944119293874029, "turnover": 12.079234068234479, "n_trades": 202}
  triple_friction: {"cagr": 0.029831076136806134, "ann_vol": 0.1240828590912636, "sharpe": 0.2990769871474539, "sharpe_excess": 0.2811315857273781, "max_drawdown": -0.2345018936313944, "total_return": 0.3414009574642727, "turnover": 12.906481457000497, "n_trades": 211}
PARAM_COMBOS_TRIED: 8
已回测 | 研究用途 | 新策略待审查 | 确有交易
IS: {"cagr": 0.043219634512782434, "ann_vol": 0.12401110987133036, "sharpe": 0.40334738312130364, "sharpe_excess": 0.3854655779661759, "max_drawdown": -0.22048798819635684, "total_return": 0.5262008258590316, "turnover": 12.91786071378388, "n_trades": 211}
OOS: {"cagr": 0.055670799993513764, "ann_vol": 0.1284587774022043, "sharpe": 0.48625207225304407, "sharpe_excess": 0.29742954379414016, "max_drawdown": -0.16812546791063232, "total_return": 0.5408531022699803, "turnover": 12.111357398943532, "n_trades": 149}
FULL: {"cagr": 0.048730062282912545, "ann_vol": 0.12599195267942306, "sharpe": 0.4408610149513538, "sharpe_excess": 0.3455956424061361, "max_drawdown": -0.22048798819635684, "total_return": 1.3516512772119067, "turnover": 12.55975116064987, "n_trades": 360}
BENCHMARK SPY: {"is": {"cagr": 0.08421845303291797, "ann_vol": 0.2032851259206981, "sharpe": 0.49933502924399004, "sharpe_excess": 0.4856955285539622, "max_drawdown": -0.5241512992990937, "total_return": 1.2433097340448058, "turnover": 0.12038195263210558, "n_trades": 40}, "oos": {"cagr": 0.14244286205582912, "ann_vol": 0.19441872787418407, "sharpe": 0.7825959940720998, "sharpe_excess": 0.6575655430977984, "max_drawdown": -0.3368918857462415, "total_return": 1.8941990640483932, "turnover": 0.01583814585538548, "n_trades": 32}, "full": {"cagr": 0.10969613311419191, "ann_vol": 0.19938137413947316, "sharpe": 0.621896994177218, "sharpe_excess": 0.5597931948222423, "max_drawdown": -0.5241512992990937, "total_return": 5.492584932643166, "turnover": 0.07396164010660679, "n_trades": 72}}
RESULTS_JSON: {"strategy": "1065_hamilton_jacobi_bellman_equation_arising", "data_range": {"start": "2008-01-02", "end": "2025-12-31"}, "is": {"cagr": 0.043219634512782434, "ann_vol": 0.12401110987133036, "sharpe": 0.40334738312130364, "sharpe_excess": 0.3854655779661759, "max_drawdown": -0.22048798819635684, "total_return": 0.5262008258590316, "turnover": 12.91786071378388, "n_trades": 211}, "oos": {"cagr": 0.055670799993513764, "ann_vol": 0.1284587774022043, "sharpe": 0.48625207225304407, "sharpe_excess": 0.29742954379414016, "max_drawdown": -0.16812546791063232, "total_return": 0.5408531022699803, "turnover": 12.111357398943532, "n_trades": 149}, "full": {"cagr": 0.048730062282912545, "ann_vol": 0.12599195267942306, "sharpe": 0.4408610149513538, "sharpe_excess": 0.3455956424061361, "max_drawdown": -0.22048798819635684, "total_return": 1.3516512772119067, "turnover": 12.55975116064987, "n_trades": 360}, "benchmark": {"ticker": "SPY", "is": {"cagr": 0.08421845303291797, "ann_vol": 0.2032851259206981, "sharpe": 0.49933502924399004, "sharpe_excess": 0.4856955285539622, "max_drawdown": -0.5241512992990937, "total_return": 1.2433097340448058, "turnover": 0.12038195263210558, "n_trades": 40}, "oos": {"cagr": 0.14244286205582912, "ann_vol": 0.19441872787418407, "sharpe": 0.7825959940720998, "sharpe_excess": 0.6575655430977984, "max_drawdown": -0.3368918857462415, "total_return": 1.8941990640483932, "turnover": 0.01583814585538548, "n_trades": 32}, "full": {"cagr": 0.10969613311419191, "ann_vol": 0.19938137413947316, "sharpe": 0.621896994177218, "sharpe_excess": 0.5597931948222423, "max_drawdown": -0.5241512992990937, "total_return": 5.492584932643166, "turnover": 0.07396164010660679, "n_trades": 72}}}
```
