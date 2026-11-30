# backtest_results — 1010_mean_variance_portfolio_selection_in_jum

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C430；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/1010_mean_variance_portfolio_selection_in_jum && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-29 00:47:53 CET；耗时：3s；退出码：0
- 日志路径：/workspace/investment-system/strategies/1010_mean_variance_portfolio_selection_in_jum/logs/run_20261129_004753.log
- 日志 sha256：3a81915d54205bd30cceb3658f06903afa348b76eaeda11013153580a098f3be
- 全样本 n_trades：982
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-28T23:12:23.680946+00:00
PRICE_ADJUSTMENT: Yahoo split-adjusted bars (auto_adjust=False), forward ex-date total return at the open
ROBUSTNESS (IS only)
lookback_210: {"cagr": 0.06297530507737403, "ann_vol": 0.07610218178085539, "sharpe": 0.8407383002565632, "sharpe_excess": 0.7275055209904847, "max_drawdown": -0.12829227579650282, "total_return": 1.5719777630398943, "turnover": 5.560456243813951, "n_trades": 831}
lookback_294: {"cagr": 0.05376837358530118, "ann_vol": 0.07150284513872203, "sharpe": 0.7683711104012089, "sharpe_excess": 0.6476719732235064, "max_drawdown": -0.13773043037650212, "total_return": 1.2481636049200144, "turnover": 4.663303998222259, "n_trades": 839}
jump_threshold_2.5: {"cagr": 0.0631488796913997, "ann_vol": 0.07593003908404267, "sharpe": 0.844634897585017, "sharpe_excess": 0.7309221794731363, "max_drawdown": -0.13754896024640084, "total_return": 1.5784818243813596, "turnover": 4.988987205977721, "n_trades": 839}
jump_threshold_3.5: {"cagr": 0.061751822073426776, "ann_vol": 0.07225030220763107, "sharpe": 0.8656606530631725, "sharpe_excess": 0.7462042685497488, "max_drawdown": -0.1370994487420386, "total_return": 1.5265657488286264, "turnover": 4.973600379401504, "n_trades": 859}
diffusion_only: {"cagr": 0.05910671452391081, "ann_vol": 0.06915242034691618, "sharpe": 0.8651797290565924, "sharpe_excess": 0.7404446738077296, "max_drawdown": -0.13438261769389637, "total_return": 1.4309383459233511, "turnover": 4.8841650002510075, "n_trades": 858}
double_cost_and_slippage: {"cagr": 0.0595181736217012, "ann_vol": 0.07368345343691236, "sharpe": 0.8216607750664574, "sharpe_excess": 0.7045163325317014, "max_drawdown": -0.13669236560118703, "total_return": 1.4455878578251466, "turnover": 4.979749570691241, "n_trades": 849}
IS: {"cagr": 0.062156912661054164, "ann_vol": 0.07368086168399081, "sharpe": 0.8554538246155802, "sharpe_excess": 0.7382966037031126, "max_drawdown": -0.1366910252961101, "total_return": 1.541517776922697, "turnover": 4.982121762524802, "n_trades": 849}
OOS: {"cagr": 0.1658355759696999, "ann_vol": 0.10011937870646812, "sharpe": 1.5832802047772743, "sharpe_excess": 1.1728385667828247, "max_drawdown": -0.0910288611184149, "total_return": 0.4296265619566937, "turnover": 4.344376097598968, "n_trades": 133}
FULL: {"cagr": 0.07518358338223852, "ann_vol": 0.07766778071291705, "sharpe": 0.9724484163012675, "sharpe_excess": 0.8067870896266837, "max_drawdown": -0.1366910252961101, "total_return": 2.6334213215738145, "turnover": 4.898653154874532, "n_trades": 982}
BENCHMARK SPY IS: {"cagr": 0.14436652851176945, "ann_vol": 0.17906749909299585, "sharpe": 0.8430701122672074, "sharpe_excess": 0.7943032124291295, "max_drawdown": -0.33722737548691006, "total_return": 7.051940600675183, "turnover": 0.06461622959684858, "n_trades": 1}
BENCHMARK SPY OOS: {"cagr": 0.16422060689210527, "ann_vol": 0.1627038714568156, "sharpe": 1.0155107690181806, "sharpe_excess": 0.7629825734157839, "max_drawdown": -0.18753270723339743, "total_return": 0.4250177702905882, "turnover": 0.0, "n_trades": 0}
BENCHMARK SPY FULL: {"cagr": 0.14694566249869756, "ann_vol": 0.17699499431519777, "sharpe": 0.8634874511339071, "sharpe_excess": 0.7902257998891324, "max_drawdown": -0.33722737548691006, "total_return": 10.474158441286443, "turnover": 0.05615921136421756, "n_trades": 1}
PARAM_COMBOS_TRIED: 7
STATUS: 已回测 · 待审查
RESULTS_JSON: {"strategy": "1010_ mean_variance_portfolio_selection_in_jum", "data_range": ["2009-01-02", "2026-10-30"], "is": {"cagr": 0.062156912661054164, "ann_vol": 0.07368086168399081, "sharpe": 0.8554538246155802, "sharpe_excess": 0.7382966037031126, "max_drawdown": -0.1366910252961101, "total_return": 1.541517776922697, "turnover": 4.982121762524802, "n_trades": 849}, "oos": {"cagr": 0.1658355759696999, "ann_vol": 0.10011937870646812, "sharpe": 1.5832802047772743, "sharpe_excess": 1.1728385667828247, "max_drawdown": -0.0910288611184149, "total_return": 0.4296265619566937, "turnover": 4.344376097598968, "n_trades": 133}, "full": {"cagr": 0.07518358338223852, "ann_vol": 0.07766778071291705, "sharpe": 0.9724484163012675, "sharpe_excess": 0.8067870896266837, "max_drawdown": -0.1366910252961101, "total_return": 2.6334213215738145, "turnover": 4.898653154874532, "n_trades": 982}, "benchmark": {"cagr": 0.14694566249869756, "ann_vol": 0.17699499431519777, "sharpe": 0.8634874511339071, "sharpe_excess": 0.7902257998891324, "max_drawdown": -0.33722737548691006, "total_return": 10.474158441286443, "turnover": 0.05615921136421756, "n_trades": 1}}
```
