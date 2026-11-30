# backtest_results — 727_black_litterman_asset_allocation_under_h

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C284；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/727_black_litterman_asset_allocation_under_h && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-27 19:28:31 CET；耗时：32s；退出码：0
- 日志路径：/workspace/investment-system/strategies/727_black_litterman_asset_allocation_under_h/logs/run_20261127_192831.log
- 日志 sha256：f0b49aa8c3b19e62647589a0fbf93a312d507e46fc22ba1ec8a0b0913a53cac1
- 全样本 n_trades：778
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-27T18:24:35+00:00
PRICE_ADJUSTMENT: yfinance split-adjusted Open/Close, ex-date cash distributions reinvested at open
ROBUSTNESS (IS only; fixed default): {"cagr": 0.021952902580035794, "ann_vol": 0.11553842099732697, "sharpe": 0.24581850294749455, "sharpe_excess": 0.1796107775082611, "max_drawdown": -0.24684332008086418, "total_return": 0.35458978450737044, "turnover": 5.082938238413643, "n_trades": 686}
ROBUSTNESS (view_variance_multiplier=0.75): {"cagr": 0.02435525977354258, "ann_vol": 0.11558218989708285, "sharpe": 0.26608385911189236, "sharpe_excess": 0.19989095343229824, "max_drawdown": -0.2489403913281638, "total_return": 0.39977940930338396, "turnover": 5.03245491363009, "n_trades": 676}
ROBUSTNESS (view_variance_multiplier=1.25): {"cagr": 0.02035299423282133, "ann_vol": 0.1154338270118772, "sharpe": 0.23236444216764945, "sharpe_excess": 0.16610158089859842, "max_drawdown": -0.24596736549740605, "total_return": 0.32525014901474036, "turnover": 5.119298666205589, "n_trades": 695}
ROBUSTNESS (downside_skew_penalty=0.075): {"cagr": 0.025499069680632314, "ann_vol": 0.11593646065315405, "sharpe": 0.2752552916666945, "sharpe_excess": 0.20926330728778333, "max_drawdown": -0.23984125686148428, "total_return": 0.42178335790246346, "turnover": 4.994201840668075, "n_trades": 682}
ROBUSTNESS (downside_skew_penalty=0.125): {"cagr": 0.02018049904413166, "ann_vol": 0.11516883034887139, "sharpe": 0.23116163315988503, "sharpe_excess": 0.1647474224314983, "max_drawdown": -0.25236229178590397, "total_return": 0.3221223637916344, "turnover": 5.1232293336527945, "n_trades": 692}
ROBUSTNESS (gaussian_instead): {"cagr": 0.05181522309683295, "ann_vol": 0.11892353317544749, "sharpe": 0.48440565666723234, "sharpe_excess": 0.41991331298255274, "max_drawdown": -0.1946974558896638, "total_return": 1.0259557806740718, "turnover": 4.011286873934045, "n_trades": 627}
ROBUSTNESS (friction_x2): {"cagr": 0.019358428311970544, "ann_vol": 0.11553774423865168, "sharpe": 0.22381680250016625, "sharpe_excess": 0.15761174472662745, "max_drawdown": -0.25155005917414597, "total_return": 0.3073100318035493, "turnover": 5.082139105649503, "n_trades": 686}
LOOK_AHEAD_CHECK: lag and fill-day close perturbation passed; close data enters after the session; ex-date distributions credit pre-open exposure; split scaling and IS prefix checks passed
IS: {"cagr": 0.021952902580035794, "ann_vol": 0.11553842099732697, "sharpe": 0.24581850294749455, "sharpe_excess": 0.1796107775082611, "max_drawdown": -0.24684332008086418, "total_return": 0.35458978450737044, "turnover": 5.082938238413643, "n_trades": 686}
BENCHMARK SPY IS: {"cagr": 0.12969165285187945, "ann_vol": 0.17326646368544885, "sharpe": 0.7909207791164468, "sharpe_excess": 0.7464615481551242, "max_drawdown": -0.3372273754868189, "total_return": 4.49766062535803, "turnover": 0.07151449828741167, "n_trades": 1}
OOS: {"cagr": 0.2205664256624702, "ann_vol": 0.12409147839252663, "sharpe": 1.6686271199391567, "sharpe_excess": 1.2996143524048176, "max_drawdown": -0.09451617105337595, "total_return": 0.4874276272523226, "turnover": 3.774878529352674, "n_trades": 92}
BENCHMARK SPY OOS: {"cagr": 0.2134529680454511, "ann_vol": 0.16367587635470326, "sharpe": 1.2635703913663894, "sharpe_excess": 0.9829929345689703, "max_drawdown": -0.1875327072333699, "total_return": 0.4702089010004866, "turnover": 0.0, "n_trades": 0}
FULL: {"cagr": 0.04484779641061154, "ann_vol": 0.11668283158641957, "sharpe": 0.43442293711749946, "sharpe_excess": 0.3281181161703793, "max_drawdown": -0.24684332008086418, "total_return": 1.014854269070026, "turnover": 4.919755839321047, "n_trades": 778}
BENCHMARK SPY FULL: {"cagr": 0.1398168658585539, "ann_vol": 0.17208569615853037, "sharpe": 0.8469309352610386, "sharpe_excess": 0.7744895517011303, "max_drawdown": -0.3372273754868189, "total_return": 7.082709586081272, "turnover": 0.06259295799410136, "n_trades": 1}
PARAM_COMBOS_TRIED: 7
RESULTS_JSON: {"strategy": "727_black_litterman_asset_allocation_under_h", "data_range": ["2010-01-04", "2025-12-31"], "is": {"cagr": 0.021952902580035794, "ann_vol": 0.11553842099732697, "sharpe": 0.24581850294749455, "sharpe_excess": 0.1796107775082611, "max_drawdown": -0.24684332008086418, "total_return": 0.35458978450737044, "turnover": 5.082938238413643, "n_trades": 686}, "oos": {"cagr": 0.2205664256624702, "ann_vol": 0.12409147839252663, "sharpe": 1.6686271199391567, "sharpe_excess": 1.2996143524048176, "max_drawdown": -0.09451617105337595, "total_return": 0.4874276272523226, "turnover": 3.774878529352674, "n_trades": 92}, "full": {"cagr": 0.04484779641061154, "ann_vol": 0.11668283158641957, "sharpe": 0.43442293711749946, "sharpe_excess": 0.3281181161703793, "max_drawdown": -0.24684332008086418, "total_return": 1.014854269070026, "turnover": 4.919755839321047, "n_trades": 778}, "benchmark": {"ticker": "SPY", "cagr": 0.1398168658585539, "ann_vol": 0.17208569615853037, "sharpe": 0.8469309352610386, "sharpe_excess": 0.7744895517011303, "max_drawdown": -0.3372273754868189, "total_return": 7.082709586081272, "turnover": 0.06259295799410136, "n_trades": 1, "is": {"cagr": 0.12969165285187945, "ann_vol": 0.17326646368544885, "sharpe": 0.7909207791164468, "sharpe_excess": 0.7464615481551242, "max_drawdown": -0.3372273754868189, "total_return": 4.49766062535803, "turnover": 0.07151449828741167, "n_trades": 1}, "oos": {"cagr": 0.2134529680454511, "ann_vol": 0.16367587635470326, "sharpe": 1.2635703913663894, "sharpe_excess": 0.9829929345689703, "max_drawdown": -0.1875327072333699, "total_return": 0.4702089010004866, "turnover": 0.0, "n_trades": 0}, "full": {"cagr": 0.1398168658585539, "ann_vol": 0.17208569615853037, "sharpe": 0.8469309352610386, "sharpe_excess": 0.7744895517011303, "max_drawdown": -0.3372273754868189, "total_return": 7.082709586081272, "turnover": 0.06259295799410136, "n_trades": 1}}}
```
