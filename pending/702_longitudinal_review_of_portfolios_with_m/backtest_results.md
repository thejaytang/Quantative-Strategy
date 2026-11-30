# backtest_results — 702_longitudinal_review_of_portfolios_with_m

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C270；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/702_longitudinal_review_of_portfolios_with_m && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-27 19:15:54 CET；耗时：2s；退出码：0
- 日志路径：/workspace/investment-system/strategies/702_longitudinal_review_of_portfolios_with_m/logs/run_20261127_191554.log
- 日志 sha256：3cfe4d9f3420f5a5267ab12ffcf1aa5e3a380a92b7352526017cdaf3d1c9109d
- 全样本 n_trades：236
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-27T18:14:18.126421+00:00
DATA_SHA256: 93bdb19781b5b6258057597b4d24b0c464c47531ee67e243fde4802fe05c2b89
PRICE_ADJUSTMENT: yfinance auto_adjust=False; split-normalized open and close; cash distributions reinvested at the ex-date open in total-return units
ROBUSTNESS (IS only)
  lookback=210, commission_bps=5, slippage_bps=5: {"cagr": -0.005605021498751084, "ann_vol": 0.21584741808692134, "sharpe": 0.08194934469412683, "sharpe_excess": 0.04110651392109289, "max_drawdown": -0.44173868228349433, "total_return": -0.027669326640117786, "turnover": 1.2065524679381723, "n_trades": 139}
  lookback=294, commission_bps=5, slippage_bps=5: {"cagr": 0.003247009716549787, "ann_vol": 0.2174678693768952, "sharpe": 0.12370270601553941, "sharpe_excess": 0.08315832136393186, "max_drawdown": -0.4447274501994152, "total_return": 0.016314673940223567, "turnover": 1.0426469016010904, "n_trades": 134}
  lookback=252, commission_bps=10, slippage_bps=10: {"cagr": 0.00181363279454394, "ann_vol": 0.21662709731124002, "sharpe": 0.11674349697031078, "sharpe_excess": 0.0760424454160431, "max_drawdown": -0.43861481107277145, "total_return": 0.009086604669282128, "turnover": 1.1096335164663087, "n_trades": 138}
PARAM_COMBOS_TRIED: 4
已回测 | 确有交易 | 108 rebalance dates | first fill 2015-01-05 | 待审查
IS: {"cagr": 0.0029260931354930797, "ann_vol": 0.2166071624040638, "sharpe": 0.1218557599763222, "sharpe_excess": 0.08115038971516157, "max_drawdown": -0.4377118637934687, "total_return": 0.014692806750986831, "turnover": 1.1099430665197052, "n_trades": 138}
BENCHMARK (same universe, equal weight) IS: {"cagr": 0.05743633896266931, "ann_vol": 0.2508159584247639, "sharpe": 0.3479227851852669, "sharpe_excess": 0.31276944696562486, "max_drawdown": -0.5145700433419251, "total_return": 0.32153497287742505, "turnover": 0.6212409638627492, "n_trades": 240}
OOS: {"cagr": -0.029258904995176582, "ann_vol": 0.3016763911405427, "sharpe": 0.055624795130503404, "sharpe_excess": 0.0014805946909992324, "max_drawdown": -0.5848276684386801, "total_return": -0.11178927078282541, "turnover": 0.6545320506532071, "n_trades": 98}
BENCHMARK (same universe, equal weight) OOS: {"cagr": -0.022238895110895274, "ann_vol": 0.3516080875457917, "sharpe": 0.11605831068321056, "sharpe_excess": 0.06958548902862088, "max_drawdown": -0.6224622133717627, "total_return": -0.08586876979523039, "turnover": 0.40965117080599106, "n_trades": 192}
FULL: {"cagr": -0.01150486466048295, "ann_vol": 0.25783408358776594, "sharpe": 0.08580254921886023, "sharpe_excess": 0.03864832157978704, "max_drawdown": -0.6100559210680077, "total_return": -0.09873896218428513, "turnover": 0.9075828713069415, "n_trades": 236}
BENCHMARK (same universe, equal weight) FULL: {"cagr": 0.02126139487878409, "ann_vol": 0.2997475317019013, "sharpe": 0.22225820569120153, "sharpe_excess": 0.18167303215454966, "max_drawdown": -0.6224622133717628, "total_return": 0.20805639051507407, "turnover": 0.5272218243684477, "n_trades": 432}
RESULTS_JSON: {"strategy": "702_longitudinal_review_of_portfolios_with_m", "data_range": {"start": "2015-01-02", "end": "2023-12-29"}, "is": {"cagr": 0.0029260931354930797, "ann_vol": 0.2166071624040638, "sharpe": 0.1218557599763222, "sharpe_excess": 0.08115038971516157, "max_drawdown": -0.4377118637934687, "total_return": 0.014692806750986831, "turnover": 1.1099430665197052, "n_trades": 138}, "oos": {"cagr": -0.029258904995176582, "ann_vol": 0.3016763911405427, "sharpe": 0.055624795130503404, "sharpe_excess": 0.0014805946909992324, "max_drawdown": -0.5848276684386801, "total_return": -0.11178927078282541, "turnover": 0.6545320506532071, "n_trades": 98}, "full": {"cagr": -0.01150486466048295, "ann_vol": 0.25783408358776594, "sharpe": 0.08580254921886023, "sharpe_excess": 0.03864832157978704, "max_drawdown": -0.6100559210680077, "total_return": -0.09873896218428513, "turnover": 0.9075828713069415, "n_trades": 236}, "benchmark": {"cagr": 0.02126139487878409, "ann_vol": 0.2997475317019013, "sharpe": 0.22225820569120153, "sharpe_excess": 0.18167303215454966, "max_drawdown": -0.6224622133717628, "total_return": 0.20805639051507407, "turnover": 0.5272218243684477, "n_trades": 432}}
```
