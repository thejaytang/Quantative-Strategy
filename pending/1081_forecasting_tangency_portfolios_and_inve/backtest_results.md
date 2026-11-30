# backtest_results — 1081_forecasting_tangency_portfolios_and_inve

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C534；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/1081_forecasting_tangency_portfolios_and_inve && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-29 14:25:43 CET；耗时：5s；退出码：0
- 日志路径：/workspace/investment-system/strategies/1081_forecasting_tangency_portfolios_and_inve/logs/run_20261129_142543.log
- 日志 sha256：f0d8e2efbbe37314cda698ade1be9c1d7473e2a4278e84b49e87cb61b1b95190
- 全样本 n_trades：435
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-29T13:23:02+00:00
PRICE_ADJUSTMENT: yfinance auto_adjust=False; split-normalized Open/Close and explicit cash distributions
ROBUSTNESS (IS only)
  frontier_and_forecast_window=16: {"cagr": -0.0004922212505416024, "ann_vol": 0.11311577255697874, "sharpe": 0.052318508456655546, "sharpe_excess": 0.03487804594816961, "max_drawdown": -0.280977820030752, "total_return": -0.003925154593192093, "turnover": 16.483288702668197, "n_trades": 205}
  frontier_and_forecast_window=26: {"cagr": 0.03366082723043218, "ann_vol": 0.116324323347949, "sharpe": 0.34287658326420517, "sharpe_excess": 0.325935803778999, "max_drawdown": -0.23875654106828348, "total_return": 0.30272664880618216, "turnover": 14.380699066107143, "n_trades": 203}
  persistence_forecast: {"cagr": 0.03006174404349804, "ann_vol": 0.08020158243850514, "sharpe": 0.40947155673484786, "sharpe_excess": 0.3848903296209538, "max_drawdown": -0.14857586078465357, "total_return": 0.2669309041208163, "turnover": 12.544881547720102, "n_trades": 308}
IS (2010-01-04 to 2017-12-29): {"cagr": 0.009896241727510136, "ann_vol": 0.11633200060583114, "sharpe": 0.1429362779617552, "sharpe_excess": 0.12598316280558394, "max_drawdown": -0.3020472998673023, "total_return": 0.0818402471493942, "turnover": 16.862972599916358, "n_trades": 218}
BENCHMARK equal_weight_monthly IS: {"cagr": 0.04917012644609553, "ann_vol": 0.10067766613045631, "sharpe": 0.5271921535923894, "sharpe_excess": 0.5076169842848665, "max_drawdown": -0.21142406488747212, "total_return": 0.46730083263807765, "turnover": 0.3843360909869014, "n_trades": 384}
OOS (2018-01-02 to 2026-10-30): {"cagr": 0.11980306440776389, "ann_vol": 0.14250980975205446, "sharpe": 0.8656928196565867, "sharpe_excess": 0.6795863303780778, "max_drawdown": -0.2258185007705379, "total_return": 1.7096584388056084, "turnover": 14.789179104636295, "n_trades": 217}
BENCHMARK equal_weight_monthly OOS: {"cagr": 0.08796479998010165, "ann_vol": 0.10984344722127948, "sharpe": 0.8227647702601061, "sharpe_excess": 0.5813976237328223, "max_drawdown": -0.2266674065531814, "total_return": 1.1016449265581918, "turnover": 0.2879418362970121, "n_trades": 424}
FULL (2010-01-04 to 2026-10-30): {"cagr": 0.06612022898130077, "ann_vol": 0.13074435348668795, "sharpe": 0.5553494440505786, "sharpe_excess": 0.4418700902762748, "max_drawdown": -0.3020472998673023, "total_return": 1.9314175551278723, "turnover": 15.775370058096906, "n_trades": 435}
BENCHMARK equal_weight_monthly FULL: {"cagr": 0.06934031981831446, "ann_vol": 0.10557808899489285, "sharpe": 0.6880014809937541, "sharpe_excess": 0.5474559023250223, "max_drawdown": -0.22666740655318163, "total_return": 2.0837453506483667, "turnover": 0.33378205238270725, "n_trades": 808}
TANGENCY_FALLBACKS: 20/202
PARAM_COMBOS_TRIED: 4
确有交易 | 已回测 | 待审查
RESULTS_JSON: {"strategy": "1081_forecasting_tangency_portfolios_and_inve", "data_range": {"start": "2010-01-04", "end": "2026-10-30"}, "is": {"cagr": 0.009896241727510136, "ann_vol": 0.11633200060583114, "sharpe": 0.1429362779617552, "sharpe_excess": 0.12598316280558394, "max_drawdown": -0.3020472998673023, "total_return": 0.0818402471493942, "turnover": 16.862972599916358, "n_trades": 218}, "oos": {"cagr": 0.11980306440776389, "ann_vol": 0.14250980975205446, "sharpe": 0.8656928196565867, "sharpe_excess": 0.6795863303780778, "max_drawdown": -0.2258185007705379, "total_return": 1.7096584388056084, "turnover": 14.789179104636295, "n_trades": 217}, "full": {"cagr": 0.06612022898130077, "ann_vol": 0.13074435348668795, "sharpe": 0.5553494440505786, "sharpe_excess": 0.4418700902762748, "max_drawdown": -0.3020472998673023, "total_return": 1.9314175551278723, "turnover": 15.775370058096906, "n_trades": 435}, "benchmark": {"cagr": 0.06934031981831446, "ann_vol": 0.10557808899489285, "sharpe": 0.6880014809937541, "sharpe_excess": 0.5474559023250223, "max_drawdown": -0.22666740655318163, "total_return": 2.0837453506483667, "turnover": 0.33378205238270725, "n_trades": 808}}
```
