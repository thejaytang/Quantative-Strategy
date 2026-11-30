# backtest_results — 793_a_nested_factor_model_for_equity_markets

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C327；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/793_a_nested_factor_model_for_equity_markets && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-27 20:01:12 CET；耗时：6s；退出码：0
- 日志路径：/workspace/investment-system/strategies/793_a_nested_factor_model_for_equity_markets/logs/run_20261127_200112.log
- 日志 sha256：dd5c469494c9809f9be8933869e69bd0aa79d6cbd0e2d7e04cf0dd8ca4f838f9
- 全样本 n_trades：652
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-27T19:00:05+00:00
PRICE_ADJUSTMENT: Yahoo split-adjusted OHLC; total return from ex-date distributions at the open
ROBUSTNESS (IS only)
lookback_sessions=420 {"cagr": 0.09242734007890108, "ann_vol": 0.11617957942628772, "sharpe": 0.8192346281345423, "sharpe_excess": 0.8213506218334179, "max_drawdown": -0.13820242557400286, "total_return": 0.8554242212303969, "turnover": 4.380331321127468, "n_trades": 254}
lookback_sessions=588 {"cagr": 0.09130518499403228, "ann_vol": 0.11676670041188267, "sharpe": 0.8068985039464057, "sharpe_excess": 0.8090183674920527, "max_drawdown": -0.13877511281790056, "total_return": 0.8421388845001456, "turnover": 4.443171399984659, "n_trades": 260}
target_vol=10% {"cagr": 0.0741063611540076, "ann_vol": 0.10189413564851482, "sharpe": 0.7527496214532357, "sharpe_excess": 0.755267962325103, "max_drawdown": -0.14481724492480752, "total_return": 0.648483532672437, "turnover": 5.887580720493912, "n_trades": 331}
target_vol=14% {"cagr": 0.10234950681905475, "ann_vol": 0.12667536994353565, "sharpe": 0.8328302865265315, "sharpe_excess": 0.8347326233295362, "max_drawdown": -0.14066804815342082, "total_return": 0.9765113718410037, "turnover": 2.879402885651114, "n_trades": 177}
sector_blend=0.0 {"cagr": 0.08819113178553994, "ann_vol": 0.11549654334599783, "sharpe": 0.7897444155900253, "sharpe_excess": 0.791903159300064, "max_drawdown": -0.14077296394850902, "total_return": 0.8056973685133928, "turnover": 4.750026271428207, "n_trades": 248}
higher_cost_and_slippage {"cagr": 0.08968245131777519, "ann_vol": 0.11624871892291692, "sharpe": 0.7971693299498311, "sharpe_excess": 0.7993161281756188, "max_drawdown": -0.1402851187515305, "total_return": 0.8230713534655374, "turnover": 4.3839123988365385, "n_trades": 252}
LOOKAHEAD_CHECK: lagged close signal, opening size, ex-date distributions, split scale and IS prefix checked
IS 2010-01-04..2016-12-30 {'cagr': 0.09207387971247694, 'ann_vol': 0.11623990156340855, 'sharpe': 0.8160856484282115, 'sharpe_excess': 0.818207741311619, 'max_drawdown': -0.1388300518379142, 'total_return': 0.8512307296689341, 'turnover': 4.38418238369208, 'n_trades': 252}
OOS 2017-01-03..2026-11-23 {'cagr': 0.08374178433595891, 'ann_vol': 0.11251198566462958, 'sharpe': 0.7713173550533549, 'sharpe_excess': 0.5617064726609857, 'max_drawdown': -0.2049375940568593, 'total_return': 1.2114878759931056, 'turnover': 5.282815343472363, 'n_trades': 400}
FULL 2010-01-04..2026-11-23 {'cagr': 0.0871892431796033, 'ann_vol': 0.11405938378846492, 'sharpe': 0.7902270035569139, 'sharpe_excess': 0.6701435287704919, 'max_drawdown': -0.20493759405685896, 'total_return': 3.093974314328742, 'turnover': 4.910165008068066, 'n_trades': 652}
BENCHMARK 2010-01-04..2026-11-23 {'cagr': 0.1363355637611272, 'ann_vol': 0.17121313906001312, 'sharpe': 0.8324883895578071, 'sharpe_excess': 0.7524048795470726, 'max_drawdown': -0.3372273754869105, 'total_return': 7.6278568801510644, 'turnover': 0.05927842971608033, 'n_trades': 1}
PARAM_COMBOS_TRIED: 7
RESULTS_JSON: {"strategy": "793_ a_nested_factor_model_for_equity_markets", "data_range": "2010-01-04..2026-11-23", "is": {"cagr": 0.09207387971247694, "ann_vol": 0.11623990156340855, "sharpe": 0.8160856484282115, "sharpe_excess": 0.818207741311619, "max_drawdown": -0.1388300518379142, "total_return": 0.8512307296689341, "turnover": 4.38418238369208, "n_trades": 252}, "oos": {"cagr": 0.08374178433595891, "ann_vol": 0.11251198566462958, "sharpe": 0.7713173550533549, "sharpe_excess": 0.5617064726609857, "max_drawdown": -0.2049375940568593, "total_return": 1.2114878759931056, "turnover": 5.282815343472363, "n_trades": 400}, "full": {"cagr": 0.0871892431796033, "ann_vol": 0.11405938378846492, "sharpe": 0.7902270035569139, "sharpe_excess": 0.6701435287704919, "max_drawdown": -0.20493759405685896, "total_return": 3.093974314328742, "turnover": 4.910165008068066, "n_trades": 652}, "benchmark": {"cagr": 0.1363355637611272, "ann_vol": 0.17121313906001312, "sharpe": 0.8324883895578071, "sharpe_excess": 0.7524048795470726, "max_drawdown": -0.3372273754869105, "total_return": 7.6278568801510644, "turnover": 0.05927842971608033, "n_trades": 1}}
```
