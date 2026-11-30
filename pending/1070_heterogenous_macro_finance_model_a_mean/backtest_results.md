# backtest_results — 1070_heterogenous_macro_finance_model_a_mean

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C512；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/1070_heterogenous_macro_finance_model_a_mean && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-29 12:15:43 CET；耗时：1s；退出码：0
- 日志路径：/workspace/investment-system/strategies/1070_heterogenous_macro_finance_model_a_mean/logs/run_20261129_121543.log
- 日志 sha256：3fd17806caaaac79697e2f91f43bdd1e0d92f466eea1d663ccdd2cb68d0a3773
- 全样本 n_trades：288
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-29T11:14:23+00:00
PRICE_ADJUSTMENT: Yahoo split-adjusted Open/Close; cash distributions on ex-date; auto_adjust=False
LOOK_AHEAD_CHECK: lagged open fills; ETF close data; split-consistent ratios; IS prefix matched
ROBUSTNESS (IS only)
default: {"cagr": 0.0686569180393235, "ann_vol": 0.15654272946537595, "sharpe": 0.5025317443735976, "sharpe_excess": 0.4850576396146688, "max_drawdown": -0.4310333242742218, "total_return": 0.9415748601349367, "turnover": 3.1904830986250947, "n_trades": 156}
baseline_sessions=210: {"cagr": 0.07173217279477062, "ann_vol": 0.15575693448536093, "sharpe": 0.522729518318446, "sharpe_excess": 0.5050081296351172, "max_drawdown": -0.4310333242742218, "total_return": 0.998130743306735, "turnover": 3.1978446814122234, "n_trades": 157}
baseline_sessions=294: {"cagr": 0.07266675773715403, "ann_vol": 0.15792450532676416, "sharpe": 0.5232646029175806, "sharpe_excess": 0.5058847176751922, "max_drawdown": -0.4247235212032431, "total_return": 1.0156096774824004, "turnover": 3.4203123431827964, "n_trades": 154}
no_cross_feedback: {"cagr": 0.07375458319022021, "ann_vol": 0.1659964843082076, "sharpe": 0.5118480869573041, "sharpe_excess": 0.495358907354914, "max_drawdown": -0.4483938211911169, "total_return": 1.036127772844103, "turnover": 2.9230090268347095, "n_trades": 139}
higher_slippage: {"cagr": 0.0652529658367349, "ann_vol": 0.15656287373752933, "sharpe": 0.4821058387080004, "sharpe_excess": 0.4647765125557052, "max_drawdown": -0.4328190647268929, "total_return": 0.8806572009636586, "turnover": 3.186917242099839, "n_trades": 156}
PARAM_COMBOS_TRIED: 5
IS: {"cagr": 0.0686569180393235, "ann_vol": 0.15654272946537595, "sharpe": 0.5025317443735976, "sharpe_excess": 0.4850576396146688, "max_drawdown": -0.4310333242742218, "total_return": 0.9415748601349367, "turnover": 3.1904830986250947, "n_trades": 156}
BENCHMARK SPY IS: {"cagr": 0.08421845303291531, "ann_vol": 0.20328512592069808, "sharpe": 0.4993350292439896, "sharpe_excess": 0.48602585779162444, "max_drawdown": -0.5241512992990958, "total_return": 1.2433097340447508, "turnover": 0.12038195263210558, "n_trades": 40}
OOS: {"cagr": 0.10469927928802458, "ann_vol": 0.14170370513330702, "sharpe": 0.7739292593075383, "sharpe_excess": 0.6024495044288564, "max_drawdown": -0.2584360722666966, "total_return": 1.2135765639610079, "turnover": 3.3032678057438774, "n_trades": 132}
BENCHMARK SPY OOS: {"cagr": 0.14244286205583023, "ann_vol": 0.19441872787418407, "sharpe": 0.7825959940721013, "sharpe_excess": 0.6575655430978, "max_drawdown": -0.3368918857462413, "total_return": 1.8941990640484136, "turnover": 0.01583814585538542, "n_trades": 32}
FULL: {"cagr": 0.08451323775206943, "ann_vol": 0.1501218619327749, "sharpe": 0.6157195325940154, "sharpe_excess": 0.53343043537509, "max_drawdown": -0.4310333242742218, "total_return": 3.297824607570596, "turnover": 3.240562596531006, "n_trades": 288}
BENCHMARK SPY FULL: {"cagr": 0.10969613311418991, "ann_vol": 0.19938137413947313, "sharpe": 0.6218969941772187, "sharpe_excess": 0.5599818271495955, "max_drawdown": -0.5241512992990958, "total_return": 5.492584932642961, "turnover": 0.07396164010660673, "n_trades": 72}
RESULTS_JSON: {"strategy": "1070_heterogenous_macro_finance_model_a_mean", "data_range": "2008-01-02 to 2025-12-31", "is": {"cagr": 0.0686569180393235, "ann_vol": 0.15654272946537595, "sharpe": 0.5025317443735976, "sharpe_excess": 0.4850576396146688, "max_drawdown": -0.4310333242742218, "total_return": 0.9415748601349367, "turnover": 3.1904830986250947, "n_trades": 156}, "oos": {"cagr": 0.10469927928802458, "ann_vol": 0.14170370513330702, "sharpe": 0.7739292593075383, "sharpe_excess": 0.6024495044288564, "max_drawdown": -0.2584360722666966, "total_return": 1.2135765639610079, "turnover": 3.3032678057438774, "n_trades": 132}, "full": {"cagr": 0.08451323775206943, "ann_vol": 0.1501218619327749, "sharpe": 0.6157195325940154, "sharpe_excess": 0.53343043537509, "max_drawdown": -0.4310333242742218, "total_return": 3.297824607570596, "turnover": 3.240562596531006, "n_trades": 288}, "benchmark": {"name": "SPY", "cagr": 0.10969613311418991, "ann_vol": 0.19938137413947313, "sharpe": 0.6218969941772187, "sharpe_excess": 0.5599818271495955, "max_drawdown": -0.5241512992990958, "total_return": 5.492584932642961, "turnover": 0.07396164010660673, "n_trades": 72, "is": {"cagr": 0.08421845303291531, "ann_vol": 0.20328512592069808, "sharpe": 0.4993350292439896, "sharpe_excess": 0.48602585779162444, "max_drawdown": -0.5241512992990958, "total_return": 1.2433097340447508, "turnover": 0.12038195263210558, "n_trades": 40}, "oos": {"cagr": 0.14244286205583023, "ann_vol": 0.19441872787418407, "sharpe": 0.7825959940721013, "sharpe_excess": 0.6575655430978, "max_drawdown": -0.3368918857462413, "total_return": 1.8941990640484136, "turnover": 0.01583814585538542, "n_trades": 32}, "full": {"cagr": 0.10969613311418991, "ann_vol": 0.19938137413947313, "sharpe": 0.6218969941772187, "sharpe_excess": 0.5599818271495955, "max_drawdown": -0.5241512992990958, "total_return": 5.492584932642961, "turnover": 0.07396164010660673, "n_trades": 72}}}
```
