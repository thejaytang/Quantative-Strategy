# backtest_results — 1114_forecasting_the_performance_of_us_stock

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C574；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/1114_forecasting_the_performance_of_us_stock && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-29 15:20:54 CET；耗时：49s；退出码：0
- 日志路径：/workspace/investment-system/strategies/1114_forecasting_the_performance_of_us_stock/logs/run_20261129_152054.log
- 日志 sha256：55b832cb030ce51bd585e6637fda7b468ea18b900583fb3c354fb25209a6222e
- 全样本 n_trades：1056
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-29T14:16:37.389373+00:00
PRICE_ADJUSTMENT: Yahoo split-adjusted OHLC; forward total return with distributions reinvested at the ex-date open
ROBUSTNESS (IS only)
IS baseline min_samples_leaf=20: {"cagr": 0.11778937720762972, "ann_vol": 0.12690634986661586, "sharpe": 0.9411297620473431, "sharpe_excess": 0.8988908415266547, "max_drawdown": -0.21947340234044588, "total_return": 1.4328324812262316, "turnover": 12.06074314919959, "n_trades": 751}
IS min_samples_leaf=12: {"cagr": 0.09086584645998208, "ann_vol": 0.1278475020562365, "sharpe": 0.7444020955457821, "sharpe_excess": 0.7026892278350829, "max_drawdown": -0.22497001922747795, "total_return": 1.0024939524057976, "turnover": 10.05810908327028, "n_trades": 761}
IS min_samples_leaf=28: {"cagr": 0.10480399997177603, "ann_vol": 0.12612401745985416, "sharpe": 0.8535165596289561, "sharpe_excess": 0.811143433790134, "max_drawdown": -0.22638269335541217, "total_return": 1.216127976429168, "turnover": 12.493229602163035, "n_trades": 746}
IS commission and slippage x2: {"cagr": 0.11106929247040154, "ann_vol": 0.1269496357858543, "sharpe": 0.8933321665931395, "sharpe_excess": 0.8511526098348671, "max_drawdown": -0.22048244739928902, "total_return": 1.3184786903397816, "turnover": 12.058042052863962, "n_trades": 751}
LOOK_AHEAD: delayed opening fills; close-known inputs; matured labels; split/rebased price and IS-prefix checks passed
IS: {"cagr": 0.11778937720762972, "ann_vol": 0.12690634986661586, "sharpe": 0.9411297620473431, "sharpe_excess": 0.8988908415266547, "max_drawdown": -0.21947340234044588, "total_return": 1.4328324812262316, "turnover": 12.06074314919959, "n_trades": 751}
BENCHMARK equal-weight buy-and-hold IS: {"cagr": 0.13272917623234282, "ann_vol": 0.1392357464757562, "sharpe": 0.9650366639571863, "sharpe_excess": 0.9265892301100298, "max_drawdown": -0.22611440744870492, "total_return": 1.704889646795178, "turnover": 0.1251859159883279, "n_trades": 2}
OOS: {"cagr": 0.036451728703113195, "ann_vol": 0.24501962600504823, "sharpe": 0.269799124180391, "sharpe_excess": 0.2355065876010194, "max_drawdown": -0.37244361425655914, "total_return": 0.12324063945553854, "turnover": 6.771533311007449, "n_trades": 305}
BENCHMARK equal-weight buy-and-hold OOS: {"cagr": 0.06876882061057032, "ann_vol": 0.2635028427358712, "sharpe": 0.38512962036385834, "sharpe_excess": 0.3532327509739234, "max_drawdown": -0.36821828900183184, "total_return": 0.24095962671191917, "turnover": 0.0, "n_trades": 0}
FULL: {"cagr": 0.09364436942549026, "ann_vol": 0.16967151247795287, "sharpe": 0.613071309143849, "sharpe_excess": 0.5764244948804429, "max_drawdown": -0.3724436142565589, "total_return": 1.7326563119007492, "turnover": 10.531918538725678, "n_trades": 1056}
BENCHMARK equal-weight buy-and-hold FULL: {"cagr": 0.11385818217969979, "ann_vol": 0.18394013138694587, "sharpe": 0.6788206952802256, "sharpe_excess": 0.6450291209369884, "max_drawdown": -0.3682182890018316, "total_return": 2.3566588463838953, "turnover": 0.08900143567792076, "n_trades": 2}
PARAM_COMBOS_TRIED: 4
RESULTS_JSON: {"strategy": "1114_forecasting_the_performance_of_us_stock", "data_range": {"start": "2012-01-03", "end": "2023-03-31"}, "is": {"cagr": 0.11778937720762972, "ann_vol": 0.12690634986661586, "sharpe": 0.9411297620473431, "sharpe_excess": 0.8988908415266547, "max_drawdown": -0.21947340234044588, "total_return": 1.4328324812262316, "turnover": 12.06074314919959, "n_trades": 751}, "oos": {"cagr": 0.036451728703113195, "ann_vol": 0.24501962600504823, "sharpe": 0.269799124180391, "sharpe_excess": 0.2355065876010194, "max_drawdown": -0.37244361425655914, "total_return": 0.12324063945553854, "turnover": 6.771533311007449, "n_trades": 305}, "full": {"cagr": 0.09364436942549026, "ann_vol": 0.16967151247795287, "sharpe": 0.613071309143849, "sharpe_excess": 0.5764244948804429, "max_drawdown": -0.3724436142565589, "total_return": 1.7326563119007492, "turnover": 10.531918538725678, "n_trades": 1056}, "benchmark": {"cagr": 0.11385818217969979, "ann_vol": 0.18394013138694587, "sharpe": 0.6788206952802256, "sharpe_excess": 0.6450291209369884, "max_drawdown": -0.3682182890018316, "total_return": 2.3566588463838953, "turnover": 0.08900143567792076, "n_trades": 2}}
```
