# backtest_results — 650_multiscale_markowitz

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C231；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/650_multiscale_markowitz && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-27 18:58:02 CET；耗时：1s；退出码：0
- 日志路径：/workspace/investment-system/strategies/650_multiscale_markowitz/logs/run_20261127_185802.log
- 日志 sha256：20f5384cc66d807c885ecda395b13ba22210c62599c8d4d5a13fd5f1babc24a7
- 全样本 n_trades：477
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-27T17:54:57+00:00
PRICE_ADJUSTMENT: yfinance split-adjusted Open/Close, explicit ex-date distributions reinvested at open
LOOK_AHEAD_CHECK: month-end close signals, lagged open sizing, ex-date actions, IS-only sensitivity
ROBUSTNESS (IS only; official configuration fixed)
lookback=105 horizons=[1, 5, 21] {"cagr": 0.12085627615635874, "ann_vol": 0.1561628973153438, "sharpe": 0.8089399952153135, "sharpe_excess": 0.6634733529466235, "max_drawdown": -0.2609523370010445, "total_return": 0.9623530908411757, "turnover": 4.166031843593706, "n_trades": 350}
lookback=145 horizons=[1, 5, 21] {"cagr": 0.11825053033648447, "ann_vol": 0.1578142653561642, "sharpe": 0.7873516148621789, "sharpe_excess": 0.6434191739833035, "max_drawdown": -0.2747979843817697, "total_return": 0.9355505573432166, "turnover": 3.3749626961877683, "n_trades": 341}
lookback=125 horizons=[1] {"cagr": 0.09379151130444319, "ann_vol": 0.15889501236125558, "sharpe": 0.6439886785126191, "sharpe_excess": 0.5009592146324537, "max_drawdown": -0.2946682820675266, "total_return": 0.6984538132132097, "turnover": 3.193094561524366, "n_trades": 389}
已回测 | 待审查 | 确有交易
IS: {"cagr": 0.11777922950766029, "ann_vol": 0.15623528318240218, "sharpe": 0.7910402038513521, "sharpe_excess": 0.6456288260699207, "max_drawdown": -0.2648553611816987, "total_return": 0.9307354215703381, "turnover": 3.561560986892439, "n_trades": 337}
BENCHMARK_IS: {"cagr": 0.13046330652996185, "ann_vol": 0.19239831975452504, "sharpe": 0.7342729248107441, "sharpe_excess": 0.6162171400423284, "max_drawdown": -0.3613906967234838, "total_return": 1.063849915071621, "turnover": 0.4856659352556688, "n_trades": 781}
OOS: {"cagr": 0.08231618779562488, "ann_vol": 0.11461148531189047, "sharpe": 0.7474903602911382, "sharpe_excess": 0.4100976326498488, "max_drawdown": -0.1172295894952029, "total_return": 0.15497780294892105, "turnover": 3.5606318728657462, "n_trades": 140}
BENCHMARK_OOS: {"cagr": 0.14993099891121697, "ann_vol": 0.13052068187592525, "sharpe": 1.1356133461922417, "sharpe_excess": 0.8386742794965653, "max_drawdown": -0.15039945600601645, "total_return": 0.28976122497561696, "turnover": 0.36497028082708005, "n_trades": 242}
FULL: {"cagr": 0.1093199517358805, "ann_vol": 0.14746527570796278, "sharpe": 0.7774986440633932, "sharpe_excess": 0.597934325188783, "max_drawdown": -0.2648553611816987, "total_return": 1.22995655528096, "turnover": 3.5613420632075043, "n_trades": 477}
BENCHMARK_FULL: {"cagr": 0.1350205180968742, "ann_vol": 0.17971594745383562, "sharpe": 0.7951995694916034, "sharpe_excess": 0.6478406094085671, "max_drawdown": -0.3613906967234838, "total_return": 1.661873594628584, "turnover": 0.45722686678404545, "n_trades": 1023}
PARAM_COMBOS_TRIED: 4
RESULTS_JSON: {"strategy": "650_multiscale_markowitz", "data_range": {"start": "2019-02-01", "end": "2026-10-30"}, "is": {"cagr": 0.11777922950766029, "ann_vol": 0.15623528318240218, "sharpe": 0.7910402038513521, "sharpe_excess": 0.6456288260699207, "max_drawdown": -0.2648553611816987, "total_return": 0.9307354215703381, "turnover": 3.561560986892439, "n_trades": 337}, "oos": {"cagr": 0.08231618779562488, "ann_vol": 0.11461148531189047, "sharpe": 0.7474903602911382, "sharpe_excess": 0.4100976326498488, "max_drawdown": -0.1172295894952029, "total_return": 0.15497780294892105, "turnover": 3.5606318728657462, "n_trades": 140}, "full": {"cagr": 0.1093199517358805, "ann_vol": 0.14746527570796278, "sharpe": 0.7774986440633932, "sharpe_excess": 0.597934325188783, "max_drawdown": -0.2648553611816987, "total_return": 1.22995655528096, "turnover": 3.5613420632075043, "n_trades": 477}, "benchmark": {"name": "Monthly equal-weight, same sector ETFs", "is": {"cagr": 0.13046330652996185, "ann_vol": 0.19239831975452504, "sharpe": 0.7342729248107441, "sharpe_excess": 0.6162171400423284, "max_drawdown": -0.3613906967234838, "total_return": 1.063849915071621, "turnover": 0.4856659352556688, "n_trades": 781}, "oos": {"cagr": 0.14993099891121697, "ann_vol": 0.13052068187592525, "sharpe": 1.1356133461922417, "sharpe_excess": 0.8386742794965653, "max_drawdown": -0.15039945600601645, "total_return": 0.28976122497561696, "turnover": 0.36497028082708005, "n_trades": 242}, "full": {"cagr": 0.1350205180968742, "ann_vol": 0.17971594745383562, "sharpe": 0.7951995694916034, "sharpe_excess": 0.6478406094085671, "max_drawdown": -0.3613906967234838, "total_return": 1.661873594628584, "turnover": 0.45722686678404545, "n_trades": 1023}}}
```
