# backtest_results — 1034_portfolio_optimization_in_a_market_with

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C463；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/1034_portfolio_optimization_in_a_market_with && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-29 08:07:53 CET；耗时：1s；退出码：0
- 日志路径：/workspace/investment-system/strategies/1034_portfolio_optimization_in_a_market_with/logs/run_20261129_080753.log
- 日志 sha256：b1376e6c60790c0b1b5600190d2f32fb218bccf713f1eea47b312d7998491055
- 全样本 n_trades：121
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-29T04:45:10.950439+00:00
PRICE_ADJUSTMENT: Yahoo split-adjusted OHLC; forward total-return units with ex-date open reinvestment
LOOKAHEAD_CHECK: IS target prefix agrees with the truncated-input rerun
ROBUSTNESS (IS only)
  half_life_sessions=42: {"cagr": 0.0879464396763443, "ann_vol": 0.14231561721737104, "sharpe": 0.6636522533960121, "sharpe_excess": 0.6467976316249084, "max_drawdown": -0.27526201594399224, "total_return": 1.320032566503024, "turnover": 6.30686246120026, "n_trades": 63}
  half_life_sessions=84: {"cagr": 0.10492731870835481, "ann_vol": 0.12962791922547204, "sharpe": 0.8348732189429929, "sharpe_excess": 0.816396597190123, "max_drawdown": -0.27526201594399247, "total_return": 1.708003848782294, "turnover": 5.3057731806912445, "n_trades": 53}
  entry_z=0.35: {"cagr": 0.10675604349473367, "ann_vol": 0.1531672475565227, "sharpe": 0.7390544772872818, "sharpe_excess": 0.7233270917230183, "max_drawdown": -0.27131700309354967, "total_return": 1.7530860439751739, "turnover": 4.705119612385836, "n_trades": 47}
  entry_z=0.65: {"cagr": 0.07789224903392844, "ann_vol": 0.11192336997643583, "sharpe": 0.7263930823202603, "sharpe_excess": 0.7052628247379448, "max_drawdown": -0.23288439905512648, "total_return": 1.1146398923264758, "turnover": 6.106644605098458, "n_trades": 61}
  returns_only: {"cagr": 0.004726252004096487, "ann_vol": 0.030436230532962363, "sharpe": 0.17024557089279901, "sharpe_excess": 0.09562087378264439, "max_drawdown": -0.0941114085710072, "total_return": 0.04820202604908319, "turnover": 5.706208892894851, "n_trades": 57}
  cost_bps=10.0, slippage_bps=10.0: {"cagr": 0.09426079619913308, "ann_vol": 0.13149359606577357, "sharpe": 0.7509901856925685, "sharpe_excess": 0.7329849915431405, "max_drawdown": -0.2839069024700086, "total_return": 1.4580314524230449, "turnover": 7.2970116145764035, "n_trades": 73}
STRATEGY IS: {"cagr": 0.10632795545593221, "ann_vol": 0.13155253644796946, "sharpe": 0.8341094675199286, "sharpe_excess": 0.8160280345829481, "max_drawdown": -0.27526201594399247, "total_return": 1.7424725933754015, "turnover": 7.3079517417092745, "n_trades": 73}
BENCHMARK SPY IS: {"cagr": 0.12993853702442837, "ann_vol": 0.1646350059728044, "sharpe": 0.8246027361817672, "sharpe_excess": 0.8097665654268105, "max_drawdown": -0.27131700309354967, "total_return": 2.386149019667356, "turnover": 0.1001089220443662, "n_trades": 1}
STRATEGY OOS: {"cagr": 0.02042307937614285, "ann_vol": 0.05280808109470391, "sharpe": 0.4093337567091972, "sharpe_excess": -0.06944004224811925, "max_drawdown": -0.10122148183140856, "total_return": 0.15165537638428073, "turnover": 6.869292626620042, "n_trades": 48}
BENCHMARK SPY OOS: {"cagr": 0.17223969091307634, "ann_vol": 0.19775918282342786, "sharpe": 0.9029575953567754, "sharpe_excess": 0.7749890788098728, "max_drawdown": -0.33722737548691006, "total_return": 2.0340271018741727, "turnover": 0.0, "n_trades": 0}
STRATEGY FULL: {"cagr": 0.07012682877023924, "ann_vol": 0.10647129358442914, "sharpe": 0.6899691030769749, "sharpe_excess": 0.5790767688075488, "max_drawdown": -0.27526201594399247, "total_return": 2.1583833067473446, "turnover": 7.127399814076663, "n_trades": 121}
BENCHMARK SPY FULL: {"cagr": 0.14716162331509586, "ann_vol": 0.17899525164390886, "sharpe": 0.8568882312181313, "sharpe_excess": 0.7907376810815118, "max_drawdown": -0.3372273754869102, "total_return": 9.273667896655464, "turnover": 0.05890412718980948, "n_trades": 1}
PARAM_COMBOS_TRIED: 7
RESULTS_JSON: {"strategy": "1034_ portfolio_optimization_in_a_market_with", "data_range": {"start": "2009-01-02", "end": "2025-12-31"}, "is": {"cagr": 0.10632795545593221, "ann_vol": 0.13155253644796946, "sharpe": 0.8341094675199286, "sharpe_excess": 0.8160280345829481, "max_drawdown": -0.27526201594399247, "total_return": 1.7424725933754015, "turnover": 7.3079517417092745, "n_trades": 73}, "oos": {"cagr": 0.02042307937614285, "ann_vol": 0.05280808109470391, "sharpe": 0.4093337567091972, "sharpe_excess": -0.06944004224811925, "max_drawdown": -0.10122148183140856, "total_return": 0.15165537638428073, "turnover": 6.869292626620042, "n_trades": 48}, "full": {"cagr": 0.07012682877023924, "ann_vol": 0.10647129358442914, "sharpe": 0.6899691030769749, "sharpe_excess": 0.5790767688075488, "max_drawdown": -0.27526201594399247, "total_return": 2.1583833067473446, "turnover": 7.127399814076663, "n_trades": 121}, "benchmark": {"cagr": 0.14716162331509586, "ann_vol": 0.17899525164390886, "sharpe": 0.8568882312181313, "sharpe_excess": 0.7907376810815118, "max_drawdown": -0.3372273754869102, "total_return": 9.273667896655464, "turnover": 0.05890412718980948, "n_trades": 1}}
```
