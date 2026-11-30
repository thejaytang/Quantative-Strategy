# backtest_results — 961_dynamic_portfolio_selection_under_genera

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C377；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/961_dynamic_portfolio_selection_under_genera && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-28 14:46:33 CET；耗时：5s；退出码：0
- 日志路径：/workspace/investment-system/strategies/961_dynamic_portfolio_selection_under_genera/logs/run_20261128_144633.log
- 日志 sha256：bff742871cf609b656dc525395d73124fc6fbc442723c70cc55f173a7db02af3
- 全样本 n_trades：85
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-28T12:50:06+00:00
PRICE_ADJUSTMENT: yfinance auto_adjust=False; Yahoo split-adjusted OHLC plus ex-date distributions
ROBUSTNESS (IS only)
beta_lower: {"cagr": 0.0874105022314382, "ann_vol": 0.13456697628085726, "sharpe": 0.6902662489454328, "sharpe_excess": 0.6730533752547044, "max_drawdown": -0.19351847234803587, "total_return": 1.308647123581126, "turnover": 1.6887429988332308, "n_trades": 37}
beta_higher: {"cagr": 0.08422144046037672, "ann_vol": 0.1325560598602922, "sharpe": 0.6765463912211241, "sharpe_excess": 0.6591181065590497, "max_drawdown": -0.1935184723480361, "total_return": 1.2419322459397613, "turnover": 1.8352110417594718, "n_trades": 49}
delta_lower: {"cagr": 0.08752084304972096, "ann_vol": 0.13439094958079334, "sharpe": 0.6917491761049165, "sharpe_excess": 0.6745132570305663, "max_drawdown": -0.19351847234803532, "total_return": 1.3109870828381638, "turnover": 1.6818508649370023, "n_trades": 41}
delta_higher: {"cagr": 0.08346426725812695, "ann_vol": 0.13266384709153434, "sharpe": 0.6708348001114871, "sharpe_excess": 0.6534343860383182, "max_drawdown": -0.19351847234803676, "total_return": 1.2263493629300597, "turnover": 1.9024275052333883, "n_trades": 47}
expected_utility: {"cagr": 0.09334338953271049, "ann_vol": 0.1382336401154796, "sharpe": 0.7149578652887675, "sharpe_excess": 0.6981149860901901, "max_drawdown": -0.19351847234803576, "total_return": 1.4375338259160766, "turnover": 1.288715496449996, "n_trades": 33}
PARAM_COMBOS_TRIED: 6
已回测 · 确有交易 · SPY fills: 42
IS: {"cagr": 0.08591020753238743, "ann_vol": 0.13364918541286613, "sharpe": 0.6837499924488889, "sharpe_excess": 0.6664422760091828, "max_drawdown": -0.19351847234803587, "total_return": 1.2770417715292846, "turnover": 1.7744273997143476, "n_trades": 43}
BENCHMARK SPY IS: {"cagr": 0.12993854381144487, "ann_vol": 0.16463500697813976, "sharpe": 0.8246027686281617, "sharpe_excess": 0.80976659772311, "max_drawdown": -0.2713170030935491, "total_return": 2.386149222734779, "turnover": 0.10010892804789974, "n_trades": 1}
OOS: {"cagr": 0.09269952009710214, "ann_vol": 0.16869641259611656, "sharpe": 0.6103254575281023, "sharpe_excess": 0.4604127151516242, "max_drawdown": -0.3372273754869106, "total_return": 0.8573516815558011, "turnover": 2.6712861332562863, "n_trades": 42}
BENCHMARK SPY OOS: {"cagr": 0.17223969091307634, "ann_vol": 0.19775918282342786, "sharpe": 0.9029575953567746, "sharpe_excess": 0.7749890788098683, "max_drawdown": -0.33722737548691084, "total_return": 2.0340271018741722, "turnover": 0.0, "n_trades": 0}
FULL: {"cagr": 0.0886995628428191, "ann_vol": 0.14905724001090476, "sharpe": 0.6450391382901641, "sharpe_excess": 0.5661191149101903, "max_drawdown": -0.3632395549389017, "total_return": 3.2292673633227436, "turnover": 2.143574118852283, "n_trades": 85}
BENCHMARK SPY FULL: {"cagr": 0.1471616273694496, "ann_vol": 0.17899525218648343, "sharpe": 0.8568882489056611, "sharpe_excess": 0.7907376988560966, "max_drawdown": -0.33722737548691095, "total_return": 9.27366851276752, "turnover": 0.05890413072229087, "n_trades": 1}
RESULTS_JSON: {"strategy": "961_dynamic_portfolio_selection_under_genera", "data_range": ["2009-01-02", "2025-12-31"], "is": {"cagr": 0.08591020753238743, "ann_vol": 0.13364918541286613, "sharpe": 0.6837499924488889, "sharpe_excess": 0.6664422760091828, "max_drawdown": -0.19351847234803587, "total_return": 1.2770417715292846, "turnover": 1.7744273997143476, "n_trades": 43}, "oos": {"cagr": 0.09269952009710214, "ann_vol": 0.16869641259611656, "sharpe": 0.6103254575281023, "sharpe_excess": 0.4604127151516242, "max_drawdown": -0.3372273754869106, "total_return": 0.8573516815558011, "turnover": 2.6712861332562863, "n_trades": 42}, "full": {"cagr": 0.0886995628428191, "ann_vol": 0.14905724001090476, "sharpe": 0.6450391382901641, "sharpe_excess": 0.5661191149101903, "max_drawdown": -0.3632395549389017, "total_return": 3.2292673633227436, "turnover": 2.143574118852283, "n_trades": 85}, "benchmark": {"symbol": "SPY", "is": {"cagr": 0.12993854381144487, "ann_vol": 0.16463500697813976, "sharpe": 0.8246027686281617, "sharpe_excess": 0.80976659772311, "max_drawdown": -0.2713170030935491, "total_return": 2.386149222734779, "turnover": 0.10010892804789974, "n_trades": 1}, "oos": {"cagr": 0.17223969091307634, "ann_vol": 0.19775918282342786, "sharpe": 0.9029575953567746, "sharpe_excess": 0.7749890788098683, "max_drawdown": -0.33722737548691084, "total_return": 2.0340271018741722, "turnover": 0.0, "n_trades": 0}, "full": {"cagr": 0.1471616273694496, "ann_vol": 0.17899525218648343, "sharpe": 0.8568882489056611, "sharpe_excess": 0.7907376988560966, "max_drawdown": -0.33722737548691095, "total_return": 9.27366851276752, "turnover": 0.05890413072229087, "n_trades": 1}}}
```
