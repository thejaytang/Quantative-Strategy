# backtest_results — 908_periodic_portfolio_selection_with_quasi

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C331；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/908_periodic_portfolio_selection_with_quasi && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-28 05:39:46 CET；耗时：1s；退出码：0
- 日志路径：/workspace/investment-system/strategies/908_periodic_portfolio_selection_with_quasi/logs/run_20261128_053946.log
- 日志 sha256：537e2673c324992ea6304031e9058a23d14c8f4ca4882127ac02b99f19d2f453
- 全样本 n_trades：220
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-28T04:29:02+00:00
PRICE_ADJUSTMENT: Yahoo split-adjusted Open/Close (auto_adjust=False), cash distributions reinvested at the ex-date open
ROBUSTNESS (IS only)
lookback_1008 {"cagr":0.07220614568875572,"ann_vol":0.10091259304495681,"sharpe":0.7414975233857485,"sharpe_excess":0.7175746315386432,"max_drawdown":-0.19351197436405332,"total_return":0.8707856153667244,"turnover":4.017462156371623,"n_trades":124}
lookback_1512 {"cagr":0.048916532351798825,"ann_vol":0.09274358186086637,"sharpe":0.5614355317103089,"sharpe_excess":0.53554901268952,"max_drawdown":-0.1935184723480302,"total_return":0.5358158797568049,"turnover":3.4782796492499455,"n_trades":142}
beta_025 {"cagr":0.06643350209485188,"ann_vol":0.09423743351357168,"sharpe":0.7298008878510565,"sharpe_excess":0.7041611960657402,"max_drawdown":-0.19351847234803077,"total_return":0.7822171841170937,"turnover":3.9139824493585924,"n_trades":136}
beta_055 {"cagr":0.06749934076704878,"ann_vol":0.095346382983532,"sharpe":0.732896516903009,"sharpe_excess":0.7075797514870773,"max_drawdown":-0.19351847234803066,"total_return":0.7982839157871562,"turnover":3.1131720881235716,"n_trades":126}
exponential_discount {"cagr":0.07025146504348112,"ann_vol":0.09757893242195964,"sharpe":0.7447320919197621,"sharpe_excess":0.7199792964070048,"max_drawdown":-0.19351847234803,"total_return":0.8403670539160721,"turnover":1.5571706009813635,"n_trades":102}
three_times_friction {"cagr":0.0690006801164309,"ann_vol":0.09749248202499114,"sharpe":0.7333088351541073,"sharpe_excess":0.7085264307828588,"max_drawdown":-0.19351847234803,"total_return":0.8211338451891399,"turnover":1.4938961852379173,"n_trades":108}
IS {"cagr":0.06845084718559469,"ann_vol":0.09465486181697387,"sharpe":0.7469691597923901,"sharpe_excess":0.7214765036847256,"max_drawdown":-0.19351847234802988,"total_return":0.8127357859615421,"turnover":3.4922771606003504,"n_trades":132}
BENCHMARK IS {"cagr":0.0733579820498449,"ann_vol":0.08775211122508712,"sharpe":0.8507559806632895,"sharpe_excess":0.8225542349544332,"max_drawdown":-0.11291554992114472,"total_return":0.8889188612329133,"turnover":0.27994317260744894,"n_trades":216}
OOS {"cagr":0.14063884299195206,"ann_vol":0.181585085374472,"sharpe":0.8158495788721021,"sharpe_excess":0.6765420471456354,"max_drawdown":-0.33722737548690185,"total_return":1.5068594435371105,"turnover":6.365753142775018,"n_trades":88}
BENCHMARK OOS {"cagr":0.11333354393195427,"ann_vol":0.11677725544261383,"sharpe":0.9780005964428438,"sharpe_excess":0.7613680616926113,"max_drawdown":-0.20320192113878743,"total_return":1.116591148865072,"turnover":0.23857528021616706,"n_trades":168}
FULL {"cagr":0.09944427886919249,"ann_vol":0.13950907341782187,"sharpe":0.7495960524748383,"sharpe_excess":0.6606933416342932,"max_drawdown":-0.33722737548690174,"total_return":3.5442738236753826,"turnover":4.749065860557462,"n_trades":220}
BENCHMARK FULL {"cagr":0.09066261017484423,"ann_vol":0.10146770602270956,"sharpe":0.9062487117631223,"sharpe_excess":0.7836380911304034,"max_drawdown":-0.20320192113878743,"total_return":2.9980689426098412,"turnover":0.2618498598319379,"n_trades":384}
PARAM_COMBOS_TRIED: 7
RESULTS_JSON: {"strategy":"908_periodic_portfolio_selection_with_quasi","data_range":{"start":"2010-01-04","end":"2025-12-31"},"is":{"cagr":0.06845084718559469,"ann_vol":0.09465486181697387,"sharpe":0.7469691597923901,"sharpe_excess":0.7214765036847256,"max_drawdown":-0.19351847234802988,"total_return":0.8127357859615421,"turnover":3.4922771606003504,"n_trades":132},"oos":{"cagr":0.14063884299195206,"ann_vol":0.181585085374472,"sharpe":0.8158495788721021,"sharpe_excess":0.6765420471456354,"max_drawdown":-0.33722737548690185,"total_return":1.5068594435371105,"turnover":6.365753142775018,"n_trades":88},"full":{"cagr":0.09944427886919249,"ann_vol":0.13950907341782187,"sharpe":0.7495960524748383,"sharpe_excess":0.6606933416342932,"max_drawdown":-0.33722737548690174,"total_return":3.5442738236753826,"turnover":4.749065860557462,"n_trades":220},"benchmark":{"name":"60% SPY / 40% SHY","is":{"cagr":0.0733579820498449,"ann_vol":0.08775211122508712,"sharpe":0.8507559806632895,"sharpe_excess":0.8225542349544332,"max_drawdown":-0.11291554992114472,"total_return":0.8889188612329133,"turnover":0.27994317260744894,"n_trades":216},"oos":{"cagr":0.11333354393195427,"ann_vol":0.11677725544261383,"sharpe":0.9780005964428438,"sharpe_excess":0.7613680616926113,"max_drawdown":-0.20320192113878743,"total_return":1.116591148865072,"turnover":0.23857528021616706,"n_trades":168},"full":{"cagr":0.09066261017484423,"ann_vol":0.10146770602270956,"sharpe":0.9062487117631223,"sharpe_excess":0.7836380911304034,"max_drawdown":-0.20320192113878743,"total_return":2.9980689426098412,"turnover":0.2618498598319379,"n_trades":384}}}
```
