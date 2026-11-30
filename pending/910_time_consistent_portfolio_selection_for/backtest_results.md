# backtest_results — 910_time_consistent_portfolio_selection_for

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C333；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/910_time_consistent_portfolio_selection_for && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-28 05:55:31 CET；耗时：5s；退出码：0
- 日志路径：/workspace/investment-system/strategies/910_time_consistent_portfolio_selection_for/logs/run_20261128_055531.log
- 日志 sha256：ae1700efd407c4df702a02e0c3241d558f561790672bf988541358046bdc93ec
- 全样本 n_trades：554
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-28T04:44:30+00:00
PRICE_ADJUSTMENT: yfinance auto_adjust=False, Yahoo split-normalized Open and Close, cash distributions from ex-date actions
ROBUSTNESS (IS ONLY)
{"params": {"lookback_sessions": 210, "prelec_alpha": 0.85, "crra_gamma": -2.0}, "is": {"cagr": 0.07257570324476559, "ann_vol": 0.14905332262817333, "sharpe": 0.5449626138929168, "sharpe_excess": 0.5286853823247374, "max_drawdown": -0.23215797346165679, "total_return": 1.012781186702632, "turnover": 7.62677222727084, "n_trades": 297}}
{"params": {"lookback_sessions": 294, "prelec_alpha": 0.85, "crra_gamma": -2.0}, "is": {"cagr": 0.06716032569183095, "ann_vol": 0.14869757723814925, "sharpe": 0.5118404438394869, "sharpe_excess": 0.49556713979609673, "max_drawdown": -0.24038321809555663, "total_return": 0.9135887939172889, "turnover": 6.871766849959814, "n_trades": 316}}
{"params": {"lookback_sessions": 252, "prelec_alpha": 0.8, "crra_gamma": -2.0}, "is": {"cagr": 0.04692132414520933, "ann_vol": 0.13810256335670396, "sharpe": 0.40138349956444935, "sharpe_excess": 0.383920128113107, "max_drawdown": -0.22830823485124885, "total_return": 0.5806086777942312, "turnover": 8.126425435227777, "n_trades": 343}}
{"params": {"lookback_sessions": 252, "prelec_alpha": 0.9, "crra_gamma": -2.0}, "is": {"cagr": 0.06393450639277187, "ann_vol": 0.15801575353614536, "sharpe": 0.47155915516425767, "sharpe_excess": 0.45617268028757996, "max_drawdown": -0.23888091736453143, "total_return": 0.8566144428805911, "turnover": 7.752035082897997, "n_trades": 248}}
{"params": {"lookback_sessions": 252, "prelec_alpha": 0.85, "crra_gamma": -1.0}, "is": {"cagr": 0.0640087001697276, "ann_vol": 0.1570682488004958, "sharpe": 0.4739021528449902, "sharpe_excess": 0.45843071330468277, "max_drawdown": -0.22723787613051893, "total_return": 0.8579075081740304, "turnover": 7.797139941556524, "n_trades": 267}}
{"params": {"lookback_sessions": 252, "prelec_alpha": 0.85, "crra_gamma": -3.0}, "is": {"cagr": 0.05530495630559895, "ann_vol": 0.14104222434288732, "sharpe": 0.4524992324740769, "sharpe_excess": 0.4353672426660937, "max_drawdown": -0.20965114835380672, "total_return": 0.7116253081079995, "turnover": 7.845408836831246, "n_trades": 345}}
{"params": {"lookback_sessions": 252, "prelec_alpha": 1.0, "crra_gamma": -2.0}, "is": {"cagr": 0.043896000411318914, "ann_vol": 0.16749975991954377, "sharpe": 0.3406005048769885, "sharpe_excess": 0.3261796367581572, "max_drawdown": -0.29716275459047925, "total_return": 0.5355932334391476, "turnover": 8.709720607323424, "n_trades": 200}}
PARAM_COMBOS_TRIED: 8
IS {"cagr": 0.059605999422721156, "ann_vol": 0.1488381777514856, "sharpe": 0.4637550244872473, "sharpe_excess": 0.44747227386495914, "max_drawdown": -0.22019189809564021, "total_return": 0.7825633300640851, "turnover": 8.089922844554337, "n_trades": 308}
SPY IS {"cagr": 0.12206457263685344, "ann_vol": 0.15646077852834456, "sharpe": 0.8145589884438702, "sharpe_excess": 0.798213121912324, "max_drawdown": -0.27131700309354934, "total_return": 2.157799635699986, "turnover": 0.10005892358833537, "n_trades": 1}
OOS {"cagr": 0.1301980636568829, "ann_vol": 0.1668677779847088, "sharpe": 0.8173976852627722, "sharpe_excess": 0.6657786477823596, "max_drawdown": -0.20380584816155578, "total_return": 1.3509218320535354, "turnover": 7.402288881362527, "n_trades": 246}
SPY OOS {"cagr": 0.15074693767668346, "ann_vol": 0.17312318655995024, "sharpe": 0.8980308482394739, "sharpe_excess": 0.7518481295826198, "max_drawdown": -0.300024217164768, "total_return": 1.6661885628857713, "turnover": 0.0, "n_trades": 0}
FULL {"cagr": 0.08811143908292274, "ann_vol": 0.1565057432184635, "sharpe": 0.6182208019236832, "sharpe_excess": 0.5425838146009286, "max_drawdown": -0.22019189809564021, "total_return": 3.1906670496657155, "turnover": 7.806892962604483, "n_trades": 554}
SPY FULL {"cagr": 0.13378262241840622, "ann_vol": 0.16350722976523188, "sharpe": 0.8499989046929008, "sharpe_excess": 0.7771346727445156, "max_drawdown": -0.300024217164768, "total_return": 7.419289272588109, "turnover": 0.05887470807957245, "n_trades": 1}
RESULTS_JSON: {"strategy": "910_time_consistent_portfolio_selection_for", "data_range": {"start": "2009-01-02", "end": "2025-12-31", "is_end": "2018-12-31", "oos_start": "2019-01-02"}, "is": {"cagr": 0.059605999422721156, "ann_vol": 0.1488381777514856, "sharpe": 0.4637550244872473, "sharpe_excess": 0.44747227386495914, "max_drawdown": -0.22019189809564021, "total_return": 0.7825633300640851, "turnover": 8.089922844554337, "n_trades": 308}, "oos": {"cagr": 0.1301980636568829, "ann_vol": 0.1668677779847088, "sharpe": 0.8173976852627722, "sharpe_excess": 0.6657786477823596, "max_drawdown": -0.20380584816155578, "total_return": 1.3509218320535354, "turnover": 7.402288881362527, "n_trades": 246}, "full": {"cagr": 0.08811143908292274, "ann_vol": 0.1565057432184635, "sharpe": 0.6182208019236832, "sharpe_excess": 0.5425838146009286, "max_drawdown": -0.22019189809564021, "total_return": 3.1906670496657155, "turnover": 7.806892962604483, "n_trades": 554}, "benchmark": {"ticker": "SPY", "is": {"cagr": 0.12206457263685344, "ann_vol": 0.15646077852834456, "sharpe": 0.8145589884438702, "sharpe_excess": 0.798213121912324, "max_drawdown": -0.27131700309354934, "total_return": 2.157799635699986, "turnover": 0.10005892358833537, "n_trades": 1}, "oos": {"cagr": 0.15074693767668346, "ann_vol": 0.17312318655995024, "sharpe": 0.8980308482394739, "sharpe_excess": 0.7518481295826198, "max_drawdown": -0.300024217164768, "total_return": 1.6661885628857713, "turnover": 0.0, "n_trades": 0}, "full": {"cagr": 0.13378262241840622, "ann_vol": 0.16350722976523188, "sharpe": 0.8499989046929008, "sharpe_excess": 0.7771346727445156, "max_drawdown": -0.300024217164768, "total_return": 7.419289272588109, "turnover": 0.05887470807957245, "n_trades": 1}}}
```
