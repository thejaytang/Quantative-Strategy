# backtest_results — 665_dynamic_mean_variance_asset_allocation_i

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C244；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/665_dynamic_mean_variance_asset_allocation_i && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-27 19:03:26 CET；耗时：2s；退出码：0
- 日志路径：/workspace/investment-system/strategies/665_dynamic_mean_variance_asset_allocation_i/logs/run_20261127_190326.log
- 日志 sha256：1149539dc6d26d337712bc8502ca27bbbfad8010811b0aa42edd4c313acaa34a
- 全样本 n_trades：600
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-27T18:01:06+00:00
PRICE_ADJUSTMENT: yfinance split-adjusted OHLC, ex-date distributions reinvested at open
ROBUSTNESS (IS only; fixed official specification)
  ckls_power=0.35 {"cagr": 0.06453237068251338, "ann_vol": 0.10032299590759779, "sharpe": 0.6736087292156915, "sharpe_excess": 0.6687998924742407, "max_drawdown": -0.19649865564826496, "total_return": 0.6479637613687035, "turnover": 5.085183149106675, "n_trades": 301}
  ckls_power=0.65 {"cagr": 0.06482237977871952, "ann_vol": 0.10045689415299351, "sharpe": 0.6755571502724848, "sharpe_excess": 0.6707685687151429, "max_drawdown": -0.19660706851198606, "total_return": 0.6515534523409001, "turnover": 5.089633167880058, "n_trades": 301}
  hedge_horizon_sessions=42 {"cagr": 0.06481673992317982, "ann_vol": 0.10033457867559102, "sharpe": 0.6762063686090317, "sharpe_excess": 0.6713954094327009, "max_drawdown": -0.19665623109106123, "total_return": 0.6514835778525503, "turnover": 5.100627349079421, "n_trades": 303}
  hedge_horizon_sessions=84 {"cagr": 0.06454104307692576, "ann_vol": 0.10048193223696247, "sharpe": 0.6727824109663343, "sharpe_excess": 0.6679971391362096, "max_drawdown": -0.19653758274711586, "total_return": 0.6480710079365049, "turnover": 5.080231215389886, "n_trades": 300}
  myopic_only {"cagr": 0.06529324987188301, "ann_vol": 0.10067395160797163, "sharpe": 0.6787135536777562, "sharpe_excess": 0.673908310180447, "max_drawdown": -0.19981115095730262, "total_return": 0.657396385279849, "turnover": 5.219746856878147, "n_trades": 305}
  commission_and_slippage_x2 {"cagr": 0.06200495041347298, "ann_vol": 0.10041017752891432, "sharpe": 0.6494332634441964, "sharpe_excess": 0.6446373586721503, "max_drawdown": -0.200988853799154, "total_return": 0.6169675301651882, "turnover": 5.084825662073607, "n_trades": 301}
PARAM_COMBOS_TRIED: 7
LOOK_AHEAD_CHECK: open sizing after 1 session(s); ^IRX delayed 1 session(s); split-adjusted prices with ex-date distributions; trailing windows and IS-only sensitivity
IS: {"cagr": 0.06470972748355375, "ann_vol": 0.10039738323913242, "sharpe": 0.6748438557638027, "sharpe_excess": 0.6700462655067525, "max_drawdown": -0.19654722303985384, "total_return": 0.6501582467455589, "turnover": 5.085544007169776, "n_trades": 301}
OOS: {"cagr": 0.06490236422844431, "ann_vol": 0.11596293567520785, "sharpe": 0.600445265517821, "sharpe_excess": 0.39123856908778276, "max_drawdown": -0.2270288028363452, "total_return": 0.651720157408618, "turnover": 6.519233357090896, "n_trades": 299}
FULL: {"cagr": 0.06480599362774564, "ann_vol": 0.10844243084025607, "sharpe": 0.6334283500868816, "sharpe_excess": 0.519436179866135, "max_drawdown": -0.22702880283634497, "total_return": 1.7255996390637018, "turnover": 5.802032397500634, "n_trades": 600}
BENCHMARK: {"cagr": 0.09735756316805144, "ann_vol": 0.09818109233557007, "sharpe": 0.9955672639858891, "sharpe_excess": 0.8688053594632975, "max_drawdown": -0.21198850014435067, "total_return": 3.4084882287788574, "turnover": 0.27706789677704535, "n_trades": 384}
RESULTS_JSON: {"strategy": "665_dynamic_mean_variance_asset_allocation_i", "data_range": {"start": "2010-01-04", "end": "2025-12-31"}, "is": {"cagr": 0.06470972748355375, "ann_vol": 0.10039738323913242, "sharpe": 0.6748438557638027, "sharpe_excess": 0.6700462655067525, "max_drawdown": -0.19654722303985384, "total_return": 0.6501582467455589, "turnover": 5.085544007169776, "n_trades": 301}, "oos": {"cagr": 0.06490236422844431, "ann_vol": 0.11596293567520785, "sharpe": 0.600445265517821, "sharpe_excess": 0.39123856908778276, "max_drawdown": -0.2270288028363452, "total_return": 0.651720157408618, "turnover": 6.519233357090896, "n_trades": 299}, "full": {"cagr": 0.06480599362774564, "ann_vol": 0.10844243084025607, "sharpe": 0.6334283500868816, "sharpe_excess": 0.519436179866135, "max_drawdown": -0.22702880283634497, "total_return": 1.7255996390637018, "turnover": 5.802032397500634, "n_trades": 600}, "benchmark": {"cagr": 0.09735756316805144, "ann_vol": 0.09818109233557007, "sharpe": 0.9955672639858891, "sharpe_excess": 0.8688053594632975, "max_drawdown": -0.21198850014435067, "total_return": 3.4084882287788574, "turnover": 0.27706789677704535, "n_trades": 384}}
```
