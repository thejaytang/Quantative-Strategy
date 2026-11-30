# backtest_results — 554_addressing_market_regime_changes_and_hea

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C171；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/554_addressing_market_regime_changes_and_hea && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-27 09:41:05 CET；耗时：3s；退出码：0
- 日志路径：/workspace/investment-system/strategies/554_addressing_market_regime_changes_and_hea/logs/run_20261127_094105.log
- 日志 sha256：7aaf840f5e5c233a7937c4e8fa22628dedd27f0bf18c29df64fef2c7163e3e7c
- 全样本 n_trades：1640
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-27T08:23:05.389159+00:00
PRICE_ADJUSTMENT: yfinance auto_adjust=True closes (split and distribution adjusted total-return basis)
Monthly signal lag: 1 session(s) to close | cost: 25 bps | slippage: 5 bps
Excess Sharpe reference: BIL adjusted close-to-close returns
ROBUSTNESS (IS only)
  lookback_sessions=210 | {"cagr": 0.09249850388998193, "ann_vol": 0.18533966248528644, "sharpe": 0.570308553392488, "sharpe_excess": 0.5375236302712486, "max_drawdown": -0.30619432027825433, "total_return": 1.1831282805495311, "turnover": 154.79782168973034, "n_trades": 1299}
  lookback_sessions=294 | {"cagr": 0.09533221028860717, "ann_vol": 0.18506166568496693, "sharpe": 0.5848941465371247, "sharpe_excess": 0.5520371299886199, "max_drawdown": -0.3103160633035662, "total_return": 1.2336128493982512, "turnover": 151.1078960859728, "n_trades": 1297}
  prior_tau=0.025 | {"cagr": 0.10043889401709438, "ann_vol": 0.18122026248554457, "sharpe": 0.6190935503242913, "sharpe_excess": 0.585580126104787, "max_drawdown": -0.3047043925180888, "total_return": 1.327211433808709, "turnover": 149.20364515272138, "n_trades": 1300}
  prior_tau=0.06 | {"cagr": 0.092964145826685, "ann_vol": 0.18536991652334187, "sharpe": 0.5725555310565366, "sharpe_excess": 0.5397526957626904, "max_drawdown": -0.3061697359427157, "total_return": 1.1913539089829053, "turnover": 153.23693291090865, "n_trades": 1301}
  cost_bps=35 plus 5 bps slippage | {"cagr": 0.0814184368246933, "ann_vol": 0.18486323580411032, "sharpe": 0.5161587783976145, "sharpe_excess": 0.4832948707371533, "max_drawdown": -0.30966045253751495, "total_return": 0.9953013906045147, "turnover": 151.6708608976248, "n_trades": 1310}
OFFICIAL 554_ addressing_market_regime_changes_and_hea | 2014-01-02 to 2024-12-31 | IS cutoff 2022-10-31
  IS strategy | {"cagr": 0.10022566992046733, "ann_vol": 0.18448263350259236, "sharpe": 0.6103254076835729, "sharpe_excess": 0.5773791953509384, "max_drawdown": -0.30827837477990105, "total_return": 1.323234840276379, "turnover": 151.7751266767611, "n_trades": 1310}
  IS DIA buy and hold | {"cagr": 0.1042475325770078, "ann_vol": 0.17957049976555198, "sharpe": 0.6426142984301163, "sharpe_excess": 0.608782404297053, "max_drawdown": -0.3669609014778408, "total_return": 1.3992660065914957, "turnover": 0.9970089730807579, "n_trades": 1}
  OOS strategy | {"cagr": 0.05512680650536006, "ann_vol": 0.15793372775922698, "sharpe": 0.4186044202888601, "sharpe_excess": 0.10868300644488638, "max_drawdown": -0.2613148729630904, "total_return": 0.12281567143241912, "turnover": 40.58701524509519, "n_trades": 330}
  OOS DIA buy and hold | {"cagr": 0.15067628812264755, "ann_vol": 0.1199515907507813, "sharpe": 1.2301701952011992, "sharpe_excess": 0.8214509922026398, "max_drawdown": -0.08559577830592668, "total_return": 0.3538839281480437, "turnover": 0.0, "n_trades": 0}
  FULL strategy | {"cagr": 0.09121265056578687, "ann_vol": 0.17955196754468825, "sharpe": 0.576207073313746, "sharpe_excess": 0.49543129144878356, "max_drawdown": -0.378933942186112, "total_return": 1.6085644870801161, "turnover": 192.36214192185628, "n_trades": 1640}
  FULL DIA buy and hold | {"cagr": 0.1132219164100221, "ann_vol": 0.1694999734183794, "sharpe": 0.7180902100558417, "sharpe_excess": 0.6324877776170363, "max_drawdown": -0.3669609014778408, "total_return": 2.2483276856761556, "turnover": 0.9970089730807579, "n_trades": 1}
PARAM_COMBOS_TRIED: 6
RESULTS_JSON: {"strategy": "554_ addressing_market_regime_changes_and_hea", "data_range": "2014-01-02 to 2024-12-31", "is": {"cagr": 0.10022566992046733, "ann_vol": 0.18448263350259236, "sharpe": 0.6103254076835729, "sharpe_excess": 0.5773791953509384, "max_drawdown": -0.30827837477990105, "total_return": 1.323234840276379, "turnover": 151.7751266767611, "n_trades": 1310}, "oos": {"cagr": 0.05512680650536006, "ann_vol": 0.15793372775922698, "sharpe": 0.4186044202888601, "sharpe_excess": 0.10868300644488638, "max_drawdown": -0.2613148729630904, "total_return": 0.12281567143241912, "turnover": 40.58701524509519, "n_trades": 330}, "full": {"cagr": 0.09121265056578687, "ann_vol": 0.17955196754468825, "sharpe": 0.576207073313746, "sharpe_excess": 0.49543129144878356, "max_drawdown": -0.378933942186112, "total_return": 1.6085644870801161, "turnover": 192.36214192185628, "n_trades": 1640}, "benchmark": {"name": "DIA buy and hold", "is": {"cagr": 0.1042475325770078, "ann_vol": 0.17957049976555198, "sharpe": 0.6426142984301163, "sharpe_excess": 0.608782404297053, "max_drawdown": -0.3669609014778408, "total_return": 1.3992660065914957, "turnover": 0.9970089730807579, "n_trades": 1}, "oos": {"cagr": 0.15067628812264755, "ann_vol": 0.1199515907507813, "sharpe": 1.2301701952011992, "sharpe_excess": 0.8214509922026398, "max_drawdown": -0.08559577830592668, "total_return": 0.3538839281480437, "turnover": 0.0, "n_trades": 0}, "full": {"cagr": 0.1132219164100221, "ann_vol": 0.1694999734183794, "sharpe": 0.7180902100558417, "sharpe_excess": 0.6324877776170363, "max_drawdown": -0.3669609014778408, "total_return": 2.2483276856761556, "turnover": 0.9970089730807579, "n_trades": 1}}}
```
