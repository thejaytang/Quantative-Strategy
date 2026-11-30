# backtest_results — 1128_bayesian_forecasting_of_stock_returns_on

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C588；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/1128_bayesian_forecasting_of_stock_returns_on && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-29 15:33:17 CET；耗时：2s；退出码：0
- 日志路径：/workspace/investment-system/strategies/1128_bayesian_forecasting_of_stock_returns_on/logs/run_20261129_153317.log
- 日志 sha256：20b09ddc8cac664dcbc7993f054555496dfd460cb73536b507dc5b245831d9a1
- 全样本 n_trades：676
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-29T14:31:02.384574+00:00
PRICE_ADJUSTMENT: yfinance auto_adjust total-return OHLC, adjusted open fills
ROBUSTNESS (IS ONLY)
parent_discount_0.940 {"cagr": 0.08673743916896659, "ann_vol": 0.13787922421326418, "sharpe": 0.6725362740722065, "sharpe_excess": 0.652427415752048, "max_drawdown": -0.17108155233490152, "total_return": 0.9427800122010004, "turnover": 6.361642508752639, "n_trades": 362}
parent_discount_0.970 {"cagr": 0.09931236383082753, "ann_vol": 0.13645928793046475, "sharpe": 0.7624355496657964, "sharpe_excess": 0.7420718173209312, "max_drawdown": -0.17108155332156094, "total_return": 1.129688979506032, "turnover": 5.950421529029656, "n_trades": 357}
variance_discount_0.900 {"cagr": 0.08735283894062151, "ann_vol": 0.13715000247672882, "sharpe": 0.6795054665744324, "sharpe_excess": 0.6592940103094711, "max_drawdown": -0.16894827004152468, "total_return": 0.9515812285891181, "turnover": 7.025739661158797, "n_trades": 370}
variance_discount_0.950 {"cagr": 0.0976271136095066, "ann_vol": 0.13708952118070758, "sharpe": 0.7483666608413496, "sharpe_excess": 0.7281374948440212, "max_drawdown": -0.17108155332156072, "total_return": 1.1037613472067256, "turnover": 5.86692097808651, "n_trades": 356}
independent_dlms {"cagr": 0.10099930123526502, "ann_vol": 0.13619030127782436, "sharpe": 0.7749227712231864, "sharpe_excess": 0.7544261007275664, "max_drawdown": -0.16894827004152513, "total_return": 1.1559220796532435, "turnover": 7.5202176695600835, "n_trades": 376}
double_friction {"cagr": 0.08520242638758369, "ann_vol": 0.13740792031571616, "sharpe": 0.6640765334973803, "sharpe_excess": 0.6439286834668678, "max_drawdown": -0.1713428441879995, "total_return": 0.9209779781323593, "turnover": 6.1919992130397965, "n_trades": 360}
LOOK_AHEAD_CHECK: daily bar availability, lagged close signals, open fills, adjustment scale invariance and matching IS prefix replay
GRAPH_PARENTS: {"XLB": "SPY", "XLE": "SPY", "XLF": "SPY", "XLI": "SPY", "XLK": "SPY", "XLP": "SPY", "XLU": "SPY", "XLV": "SPY", "XLY": "SPY"}
PARAM_COMBOS_TRIED: 7
已回测｜确有交易｜待审
IS: {"cagr": 0.08855916429962618, "ann_vol": 0.13738474952475388, "sharpe": 0.6866520552309727, "sharpe_excess": 0.6664844492708956, "max_drawdown": -0.1710815523349013, "total_return": 0.968934885882649, "turnover": 6.195279633930958, "n_trades": 360}
BENCHMARK_IS (SPY): {"cagr": 0.11101512042403083, "ann_vol": 0.14501713168235816, "sharpe": 0.7987608584905262, "sharpe_excess": 0.7795363273857916, "max_drawdown": -0.19348892642695714, "total_return": 1.3175763077695652, "turnover": 0.1251859084809271, "n_trades": 1}
OOS: {"cagr": 0.14944551642909776, "ann_vol": 0.19311185352474605, "sharpe": 0.8182476461309194, "sharpe_excess": 0.6871737757683539, "max_drawdown": -0.3026756319506595, "total_return": 1.6452005293803085, "turnover": 6.237110053449826, "n_trades": 316}
BENCHMARK_OOS (SPY): {"cagr": 0.17223664176676157, "ann_vol": 0.19775761486882046, "sharpe": 0.9029499259733486, "sharpe_excess": 0.7749506106720184, "max_drawdown": -0.33717263786002805, "total_return": 2.0339719843063073, "turnover": 0.0, "n_trades": 0}
FULL: {"cagr": 0.11655639955399821, "ann_vol": 0.1657243236672683, "sharpe": 0.7485161035513349, "sharpe_excess": 0.6683915567591193, "max_drawdown": -0.3026756319506596, "total_return": 4.2082276024521486, "turnover": 6.214797539114735, "n_trades": 676}
BENCHMARK_FULL (SPY): {"cagr": 0.13917244995140488, "ann_vol": 0.17164175910025462, "sharpe": 0.8453894992743756, "sharpe_excess": 0.7679817137292075, "max_drawdown": -0.3371726378600286, "total_return": 6.031461589264904, "turnover": 0.06677466804443936, "n_trades": 1}
RESULTS_JSON: {"strategy": "1128_bayesian_forecasting_of_stock_returns_on", "data_range": "2011-01-03 to 2025-12-31", "is": {"cagr": 0.08855916429962618, "ann_vol": 0.13738474952475388, "sharpe": 0.6866520552309727, "sharpe_excess": 0.6664844492708956, "max_drawdown": -0.1710815523349013, "total_return": 0.968934885882649, "turnover": 6.195279633930958, "n_trades": 360}, "oos": {"cagr": 0.14944551642909776, "ann_vol": 0.19311185352474605, "sharpe": 0.8182476461309194, "sharpe_excess": 0.6871737757683539, "max_drawdown": -0.3026756319506595, "total_return": 1.6452005293803085, "turnover": 6.237110053449826, "n_trades": 316}, "full": {"cagr": 0.11655639955399821, "ann_vol": 0.1657243236672683, "sharpe": 0.7485161035513349, "sharpe_excess": 0.6683915567591193, "max_drawdown": -0.3026756319506596, "total_return": 4.2082276024521486, "turnover": 6.214797539114735, "n_trades": 676}, "benchmark": {"cagr": 0.13917244995140488, "ann_vol": 0.17164175910025462, "sharpe": 0.8453894992743756, "sharpe_excess": 0.7679817137292075, "max_drawdown": -0.3371726378600286, "total_return": 6.031461589264904, "turnover": 0.06677466804443936, "n_trades": 1}}
```
