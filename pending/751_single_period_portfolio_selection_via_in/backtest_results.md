# backtest_results — 751_single_period_portfolio_selection_via_in

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C301；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/751_single_period_portfolio_selection_via_in && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-27 19:39:54 CET；耗时：3s；退出码：0
- 日志路径：/workspace/investment-system/strategies/751_single_period_portfolio_selection_via_in/logs/run_20261127_193954.log
- 日志 sha256：8588a30fdde33b8fcf9e60c1924a43128c1e09fd280cc447ecd6b739706657e8
- 全样本 n_trades：124
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-27T18:36:16+00:00
PRICE_ADJUSTMENT: yfinance auto_adjust=False, split-normalized OHLC, distributions reinvested at the ex-date open
ROBUSTNESS (IS only, official specification fixed in config.yaml)
  official rho=0.5 lookback=252 {"cagr": 0.029912369357884216, "ann_vol": 0.14304088312561952, "sharpe": 0.2778167623746463, "sharpe_excess": 0.27386239918831407, "max_drawdown": -0.26059684927068083, "total_return": 0.26546404006914104, "turnover": 6.407096047748136, "n_trades": 63}
  rho=0.25 {"cagr": 0.027163695384463393, "ann_vol": 0.1449615958558664, "sharpe": 0.257606763919657, "sharpe_excess": 0.253710984952323, "max_drawdown": -0.2697757823622976, "total_return": 0.23873589137178208, "turnover": 6.576041565992434, "n_trades": 55}
  rho=0.75 {"cagr": 0.031132313265838985, "ann_vol": 0.14167803262936318, "sharpe": 0.28747469324641284, "sharpe_excess": 0.28348304112409467, "max_drawdown": -0.26013159051413404, "total_return": 0.2774875313660057, "turnover": 6.354316189997464, "n_trades": 68}
  lookback_sessions=189 {"cagr": 0.03867434998290098, "ann_vol": 0.13560138416369327, "sharpe": 0.34780411913300496, "sharpe_excess": 0.34362518007794524, "max_drawdown": -0.25141108839353754, "total_return": 0.35406362501950994, "turnover": 7.755287400939181, "n_trades": 82}
  frictions=2x {"cagr": 0.023328875161924723, "ann_vol": 0.14309226072494488, "sharpe": 0.23295080648954167, "sharpe_excess": 0.22902483578177849, "max_drawdown": -0.27197928824665407, "total_return": 0.20227163507174994, "turnover": 6.401227229555465, "n_trades": 63}
IS strategy {"cagr": 0.029912369357884216, "ann_vol": 0.14304088312561952, "sharpe": 0.2778167623746463, "sharpe_excess": 0.27386239918831407, "max_drawdown": -0.26059684927068083, "total_return": 0.26546404006914104, "turnover": 6.407096047748136, "n_trades": 63}
IS benchmark {"cagr": 0.06850282434350574, "ann_vol": 0.08829684679687246, "sharpe": 0.7946559758616244, "sharpe_excess": 0.7872758046856625, "max_drawdown": -0.09927200632829736, "total_return": 0.6977073470575097, "turnover": 0.4051766909626383, "n_trades": 384}
OOS strategy {"cagr": 0.10033392175715905, "ann_vol": 0.15803320719790517, "sharpe": 0.6843247298719242, "sharpe_excess": 0.5309593990030644, "max_drawdown": -0.29737166354096445, "total_return": 1.1447274783114056, "turnover": 5.531235961694358, "n_trades": 61}
OOS benchmark {"cagr": 0.09969353580988405, "ann_vol": 0.10376029212599429, "sharpe": 0.9679711553653078, "sharpe_excess": 0.7340201110885091, "max_drawdown": -0.19779007410345106, "total_return": 1.1347867334820125, "turnover": 0.27297505600416017, "n_trades": 384}
FULL strategy {"cagr": 0.06452349156258275, "ann_vol": 0.15071651866553354, "sharpe": 0.490494302585484, "sharpe_excess": 0.40821007779080254, "max_drawdown": -0.29737166354096445, "total_return": 1.7140754995512695, "turnover": 5.969383663788358, "n_trades": 124}
FULL benchmark {"cagr": 0.08397824946057542, "ann_vol": 0.09632823949233969, "sharpe": 0.885449284146092, "sharpe_excess": 0.7562370614888939, "max_drawdown": -0.19779007410345117, "total_return": 2.624243121833356, "turnover": 0.33910872677240483, "n_trades": 768}
BACKTEST_STATUS: 已回测（待审阅）
PARAM_COMBOS_TRIED: 5
RESULTS_JSON: {"strategy": "751_single_period_portfolio_selection_via_in", "data_range": {"start": "2010-01-04", "end": "2025-12-31", "is_end": "2017-12-29", "oos_start": "2018-01-02"}, "is": {"cagr": 0.029912369357884216, "ann_vol": 0.14304088312561952, "sharpe": 0.2778167623746463, "sharpe_excess": 0.27386239918831407, "max_drawdown": -0.26059684927068083, "total_return": 0.26546404006914104, "turnover": 6.407096047748136, "n_trades": 63}, "oos": {"cagr": 0.10033392175715905, "ann_vol": 0.15803320719790517, "sharpe": 0.6843247298719242, "sharpe_excess": 0.5309593990030644, "max_drawdown": -0.29737166354096445, "total_return": 1.1447274783114056, "turnover": 5.531235961694358, "n_trades": 61}, "full": {"cagr": 0.06452349156258275, "ann_vol": 0.15071651866553354, "sharpe": 0.490494302585484, "sharpe_excess": 0.40821007779080254, "max_drawdown": -0.29737166354096445, "total_return": 1.7140754995512695, "turnover": 5.969383663788358, "n_trades": 124}, "benchmark": {"name": "monthly equal weight, same universe", "cagr": 0.08397824946057542, "ann_vol": 0.09632823949233969, "sharpe": 0.885449284146092, "sharpe_excess": 0.7562370614888939, "max_drawdown": -0.19779007410345117, "total_return": 2.624243121833356, "turnover": 0.33910872677240483, "n_trades": 768, "is": {"cagr": 0.06850282434350574, "ann_vol": 0.08829684679687246, "sharpe": 0.7946559758616244, "sharpe_excess": 0.7872758046856625, "max_drawdown": -0.09927200632829736, "total_return": 0.6977073470575097, "turnover": 0.4051766909626383, "n_trades": 384}, "oos": {"cagr": 0.09969353580988405, "ann_vol": 0.10376029212599429, "sharpe": 0.9679711553653078, "sharpe_excess": 0.7340201110885091, "max_drawdown": -0.19779007410345106, "total_return": 1.1347867334820125, "turnover": 0.27297505600416017, "n_trades": 384}, "full": {"cagr": 0.08397824946057542, "ann_vol": 0.09632823949233969, "sharpe": 0.885449284146092, "sharpe_excess": 0.7562370614888939, "max_drawdown": -0.19779007410345117, "total_return": 2.624243121833356, "turnover": 0.33910872677240483, "n_trades": 768}}}
```
