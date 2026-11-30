# backtest_results — 975_block_diagonal_idiosyncratic_covariance

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C373；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/975_block_diagonal_idiosyncratic_covariance && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-28 16:23:00 CET；耗时：12s；退出码：0
- 日志路径：/workspace/investment-system/strategies/975_block_diagonal_idiosyncratic_covariance/logs/run_20261128_162300.log
- 日志 sha256：d92cc951b30ca144890caf76cb4d0c1a9ad13742f16aa7bb5f4c5e4ec8b3c85d
- 全样本 n_trades：1554
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-28T15:15:24+00:00
PRICE_ADJUSTMENT: Yahoo split-adjusted OHLC (yfinance auto_adjust=False), explicit ex-date distributions
ROBUSTNESS (IS only)
  lookback_231 {"cagr": 0.035955753350423336, "ann_vol": 0.031104134363309145, "sharpe": 1.1513101472411467, "sharpe_excess": 0.9932751731811664, "max_drawdown": -0.059499095330071916, "total_return": 0.3496390122508086, "turnover": 1.0981978686931635, "n_trades": 877}
  lookback_273 {"cagr": 0.03404509430197877, "ann_vol": 0.031214042060478973, "sharpe": 1.0882158571858296, "sharpe_excess": 0.9307262447292048, "max_drawdown": -0.060474157074228874, "total_return": 0.32865577316689576, "turnover": 0.9645896038563604, "n_trades": 861}
  cluster_cutoff_0.8 {"cagr": 0.03400486298589267, "ann_vol": 0.031196157136346186, "sharpe": 1.0875750222216505, "sharpe_excess": 0.9300197727103029, "max_drawdown": -0.060851546571862536, "total_return": 0.32821705641109666, "turnover": 0.9428827072982421, "n_trades": 875}
  cluster_cutoff_1.25 {"cagr": 0.03422146347781907, "ann_vol": 0.03120737044912278, "sharpe": 1.0939080912389814, "sharpe_excess": 0.9363924402646469, "max_drawdown": -0.06096277104581549, "total_return": 0.33058056284500537, "turnover": 0.9914730106613133, "n_trades": 878}
  diagonal_residuals {"cagr": 0.03638836436583204, "ann_vol": 0.03146987083641661, "sharpe": 1.151561837598562, "sharpe_excess": 0.9954925401365291, "max_drawdown": -0.060547828028550854, "total_return": 0.3544304222572485, "turnover": 0.9102956784216636, "n_trades": 905}
  friction_x2 {"cagr": 0.033362815075267394, "ann_vol": 0.03121769561177721, "sharpe": 1.0669470134734373, "sharpe_excess": 0.9094944295961894, "max_drawdown": -0.060917818021210546, "total_return": 0.32123288828034746, "turnover": 0.9722267517339133, "n_trades": 877}
PARAM_COMBOS_TRIED: 7
IS: {"cagr": 0.03386725869297691, "ann_vol": 0.03121800771875457, "sharpe": 1.0825719209899836, "sharpe_excess": 0.9251161846457083, "max_drawdown": -0.060849723858550364, "total_return": 0.32671746716291605, "turnover": 0.9727249968764734, "n_trades": 877}
BENCHMARK IS (equal-weight ETF basket): {"cagr": 0.06523188700450566, "ann_vol": 0.10305705161294826, "sharpe": 0.6648375654956786, "sharpe_excess": 0.6169700170747409, "max_drawdown": -0.15911222972429595, "total_return": 0.7098130567222216, "turnover": 0.4424126863189172, "n_trades": 2754}
OOS: {"cagr": 0.019853003365566613, "ann_vol": 0.05431329343534606, "sharpe": 0.3891186797362138, "sharpe_excess": -0.09222619497793816, "max_drawdown": -0.13070100090123804, "total_return": 0.12483794417287353, "turnover": 1.0746670400238036, "n_trades": 677}
BENCHMARK OOS (equal-weight ETF basket): {"cagr": 0.09291082103872572, "ann_vol": 0.14664716484337345, "sharpe": 0.6796921022987571, "sharpe_excess": 0.5012493965856237, "max_drawdown": -0.28384410851956965, "total_return": 0.7017505511553561, "turnover": 0.3679506293042559, "n_trades": 1944}
FULL: {"cagr": 0.028049295225408777, "ann_vol": 0.042319380969040796, "sharpe": 0.6748766143261153, "sharpe_excess": 0.35140448720995576, "max_drawdown": -0.13070100090123615, "total_return": 0.49234214826179556, "turnover": 1.0148770673634968, "n_trades": 1554}
BENCHMARK FULL (equal-weight ETF basket): {"cagr": 0.07659083321984084, "ann_vol": 0.12295413849614312, "sharpe": 0.6620357513300514, "sharpe_excess": 0.5505556359913558, "max_drawdown": -0.28384410851956954, "total_return": 1.9096753116496354, "turnover": 0.41162333014175534, "n_trades": 4698}
LOOK_AHEAD_CHECK: close lag; open sizing; ex-date cash after fills; split-normalized units; IS-only variants
已回测 · 待审
RESULTS_JSON: {"strategy": "975_block_diagonal_idiosyncratic_covariance", "data_range": {"start": "2011-07-01", "end": "2025-12-31"}, "is": {"cagr": 0.03386725869297691, "ann_vol": 0.03121800771875457, "sharpe": 1.0825719209899836, "sharpe_excess": 0.9251161846457083, "max_drawdown": -0.060849723858550364, "total_return": 0.32671746716291605, "turnover": 0.9727249968764734, "n_trades": 877}, "oos": {"cagr": 0.019853003365566613, "ann_vol": 0.05431329343534606, "sharpe": 0.3891186797362138, "sharpe_excess": -0.09222619497793816, "max_drawdown": -0.13070100090123804, "total_return": 0.12483794417287353, "turnover": 1.0746670400238036, "n_trades": 677}, "full": {"cagr": 0.028049295225408777, "ann_vol": 0.042319380969040796, "sharpe": 0.6748766143261153, "sharpe_excess": 0.35140448720995576, "max_drawdown": -0.13070100090123615, "total_return": 0.49234214826179556, "turnover": 1.0148770673634968, "n_trades": 1554}, "benchmark": {"cagr": 0.07659083321984084, "ann_vol": 0.12295413849614312, "sharpe": 0.6620357513300514, "sharpe_excess": 0.5505556359913558, "max_drawdown": -0.28384410851956954, "total_return": 1.9096753116496354, "turnover": 0.41162333014175534, "n_trades": 4698}}
```
