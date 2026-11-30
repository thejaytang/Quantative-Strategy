# backtest_results — 622_portfolio_choice_with_competing_precauti

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C213；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/622_portfolio_choice_with_competing_precauti && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-27 18:31:15 CET；耗时：18s；退出码：0
- 日志路径：/workspace/investment-system/strategies/622_portfolio_choice_with_competing_precauti/logs/run_20261127_183115.log
- 日志 sha256：98b33e272dbf09f4e635d4a4244495972e6eac2d0ad4d3a76774abf2247a20d4
- 全样本 n_trades：80
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-27T17:29:12+00:00
PRICE_ADJUSTMENT: yfinance auto_adjust total-return open and close
ROBUSTNESS (IS ONLY)
  annual_shock_intensity=0.15: {"cagr": 0.11154913258548005, "ann_vol": 0.12746626582777074, "sharpe": 0.8936742092074447, "sharpe_excess": 0.8639278671153335, "max_drawdown": -0.19348930612829052, "total_return": 0.8845491623510184, "turnover": 0.29995190300347774, "n_trades": 8}
  annual_shock_intensity=0.25: {"cagr": 0.10733438707612852, "ann_vol": 0.1267071739192049, "sharpe": 0.8682695804729965, "sharpe_excess": 0.8383504523416414, "max_drawdown": -0.19348930612828974, "total_return": 0.8421343510018804, "turnover": 0.3612522430631387, "n_trades": 12}
  accumulation_priority=0.35: {"cagr": 0.12766476475660138, "ann_vol": 0.12219961114636071, "sharpe": 1.0446721006003488, "sharpe_excess": 1.0137580253026321, "max_drawdown": -0.1302293027107322, "total_return": 1.054309793099041, "turnover": 0.6948602734850137, "n_trades": 14}
  accumulation_priority=0.45: {"cagr": 0.11154913258548005, "ann_vol": 0.12746626582777074, "sharpe": 0.8936742092074447, "sharpe_excess": 0.8639278671153335, "max_drawdown": -0.19348930612829052, "total_return": 0.8845491623510184, "turnover": 0.29995190300347774, "n_trades": 8}
  cost_and_slippage_x2: {"cagr": 0.10713444764788882, "ann_vol": 0.12671082116151225, "sharpe": 0.8668225324394466, "sharpe_excess": 0.8369048503863069, "max_drawdown": -0.1934893061282904, "total_return": 0.8401422028118053, "turnover": 0.3611112422115665, "n_trades": 12}
IS: {"cagr": 0.10733438707612852, "ann_vol": 0.1267071739192049, "sharpe": 0.8682695804729965, "sharpe_excess": 0.8383504523416414, "max_drawdown": -0.19348930612828974, "total_return": 0.8421343510018804, "turnover": 0.3612522430631387, "n_trades": 12}
BENCHMARK IS: {"cagr": 0.07233765557919503, "ann_vol": 0.075531550714191, "sharpe": 0.9625770751834889, "sharpe_excess": 0.912267843564756, "max_drawdown": -0.11343494263939835, "total_return": 0.5196676324178722, "turnover": 0.32077197354725545, "n_trades": 144}
OOS: {"cagr": 0.10200517692645805, "ann_vol": 0.17907607014919188, "sharpe": 0.6323298718708482, "sharpe_excess": 0.49098570833219596, "max_drawdown": -0.33717247290895835, "total_return": 0.970678876875112, "turnover": 1.6445016549117637, "n_trades": 68}
BENCHMARK OOS: {"cagr": 0.11341097999917249, "ann_vol": 0.11635483689682644, "sharpe": 0.9817194463900414, "sharpe_excess": 0.7642500027066877, "max_drawdown": -0.2010482303706398, "total_return": 1.1176195379957021, "turnover": 0.2377482962489129, "n_trades": 168}
FULL: {"cagr": 0.10446287130825094, "ann_vol": 0.15705555840281626, "sharpe": 0.7115228806410727, "sharpe_excess": 0.6136676312842441, "max_drawdown": -0.3371724729089588, "total_return": 2.630255253885442, "turnover": 1.0519308255871693, "n_trades": 80}
BENCHMARK FULL: {"cagr": 0.09425246143641308, "ann_vol": 0.09959931740736887, "sharpe": 0.9543603374516121, "sharpe_excess": 0.8001426925313747, "max_drawdown": -0.20104823037064012, "total_return": 2.2180778696677503, "turnover": 0.276086446927964, "n_trades": 312}
PARAM_COMBOS_TRIED: 6
已回测
RESULTS_JSON: {"strategy": "622_portfolio_choice_with_competing_precauti", "data_range": {"start": "2013-01-02", "end": "2025-12-31"}, "is": {"cagr": 0.10733438707612852, "ann_vol": 0.1267071739192049, "sharpe": 0.8682695804729965, "sharpe_excess": 0.8383504523416414, "max_drawdown": -0.19348930612828974, "total_return": 0.8421343510018804, "turnover": 0.3612522430631387, "n_trades": 12}, "oos": {"cagr": 0.10200517692645805, "ann_vol": 0.17907607014919188, "sharpe": 0.6323298718708482, "sharpe_excess": 0.49098570833219596, "max_drawdown": -0.33717247290895835, "total_return": 0.970678876875112, "turnover": 1.6445016549117637, "n_trades": 68}, "full": {"cagr": 0.10446287130825094, "ann_vol": 0.15705555840281626, "sharpe": 0.7115228806410727, "sharpe_excess": 0.6136676312842441, "max_drawdown": -0.3371724729089588, "total_return": 2.630255253885442, "turnover": 1.0519308255871693, "n_trades": 80}, "benchmark": {"name": "Monthly 60% SPY, 40% SHY", "is": {"cagr": 0.07233765557919503, "ann_vol": 0.075531550714191, "sharpe": 0.9625770751834889, "sharpe_excess": 0.912267843564756, "max_drawdown": -0.11343494263939835, "total_return": 0.5196676324178722, "turnover": 0.32077197354725545, "n_trades": 144}, "oos": {"cagr": 0.11341097999917249, "ann_vol": 0.11635483689682644, "sharpe": 0.9817194463900414, "sharpe_excess": 0.7642500027066877, "max_drawdown": -0.2010482303706398, "total_return": 1.1176195379957021, "turnover": 0.2377482962489129, "n_trades": 168}, "full": {"cagr": 0.09425246143641308, "ann_vol": 0.09959931740736887, "sharpe": 0.9543603374516121, "sharpe_excess": 0.8001426925313747, "max_drawdown": -0.20104823037064012, "total_return": 2.2180778696677503, "turnover": 0.276086446927964, "n_trades": 312}}}
```
