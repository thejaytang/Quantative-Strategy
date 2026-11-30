# backtest_results — 964_mean_variance_hybrid_portfolio_optimizat

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C380；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/964_mean_variance_hybrid_portfolio_optimizat && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-28 15:15:41 CET；耗时：4s；退出码：0
- 日志路径：/workspace/investment-system/strategies/964_mean_variance_hybrid_portfolio_optimizat/logs/run_20261128_151541.log
- 日志 sha256：680641099cd5a36e5f88d8abc256e2c08362f332b2bd8670692e2c49ae282b79
- 全样本 n_trades：339
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-28T12:50:09+00:00
PRICE_ADJUSTMENT: Yahoo split-adjusted Open/Close, ex-date distributions added explicitly
ROBUSTNESS (IS only)
  weaker_spectral_penalty: {"cagr": 0.04423442212438222, "ann_vol": 0.09259323828440094, "sharpe": 0.5139017315372802, "sharpe_excess": 0.5059328856391132, "max_drawdown": -0.2030097288873587, "total_return": 0.4755647131327301, "turnover": 3.9449231620284646, "n_trades": 168}
  stronger_spectral_penalty: {"cagr": 0.03993815418856439, "ann_vol": 0.0734686071604959, "sharpe": 0.5698585274269309, "sharpe_excess": 0.5600044986758955, "max_drawdown": -0.17432129507734018, "total_return": 0.4218871853531534, "turnover": 3.727195775355859, "n_trades": 169}
  shorter_window: {"cagr": 0.03087523340437759, "ann_vol": 0.09330169783142067, "sharpe": 0.37266752116455765, "sharpe_excess": 0.36487401027554667, "max_drawdown": -0.2266099101340998, "total_return": 0.31430977394316395, "turnover": 5.232055901407714, "n_trades": 185}
  longer_window: {"cagr": 0.034282308702126674, "ann_vol": 0.07589717710695536, "sharpe": 0.48213394077985033, "sharpe_excess": 0.4726898539198737, "max_drawdown": -0.16153022025633346, "total_return": 0.35387195070323574, "turnover": 3.3070201559957964, "n_trades": 170}
  var_instead_of_srm: {"cagr": 0.04478326219003659, "ann_vol": 0.0906405193030406, "sharpe": 0.5287807837639796, "sharpe_excess": 0.5206057992736302, "max_drawdown": -0.19835160711453792, "total_return": 0.4825500213600873, "turnover": 4.1894585816316745, "n_trades": 182}
  double_friction: {"cagr": 0.040542547091947156, "ann_vol": 0.08323923473358787, "sharpe": 0.5191704348793256, "sharpe_excess": 0.5103588334250176, "max_drawdown": -0.20036788477709666, "total_return": 0.4293319840258836, "turnover": 3.8470736536615138, "n_trades": 174}
RUN_STATUS: 已回测
PARAM_COMBOS_TRIED: 7
IS (2009-01-02 to 2017-12-29): {"cagr": 0.04255094819173855, "ann_vol": 0.08322057876273663, "sharpe": 0.542441409524245, "sharpe_excess": 0.5336250464176348, "max_drawdown": -0.19745135173393247, "total_return": 0.45432056228944817, "turnover": 3.848787361667856, "n_trades": 174}
BENCHMARK SPY IS: {"cagr": 0.14168292762130763, "ann_vol": 0.1570081823770143, "sharpe": 0.922697206665067, "sharpe_excess": 0.9167343694400363, "max_drawdown": -0.2713170030935488, "total_return": 2.2902166488051257, "turnover": 0.11120267680729172, "n_trades": 1}
OOS (2018-01-02 to 2025-12-31): {"cagr": 0.027439683866379738, "ann_vol": 0.08504500564339687, "sharpe": 0.36096826548309713, "sharpe_excess": 0.07547826525968478, "max_drawdown": -0.19281473579021147, "total_return": 0.24113043840769377, "turnover": 3.696967290787937, "n_trades": 165}
BENCHMARK SPY OOS: {"cagr": 0.12502034380897498, "ann_vol": 0.17057924591785162, "sharpe": 0.7762449710068462, "sharpe_excess": 0.6337420631105697, "max_drawdown": -0.3000242171647681, "total_return": 1.5601647893044732, "turnover": 0.0, "n_trades": 0}
FULL (2009-01-02 to 2025-12-31): {"cagr": 0.03541664478276352, "ann_vol": 0.08407490298832507, "sharpe": 0.4561338197176437, "sharpe_excess": 0.3157767769342207, "max_drawdown": -0.19745135173393247, "total_return": 0.8050015170596336, "turnover": 3.7773864817474823, "n_trades": 339}
BENCHMARK SPY FULL: {"cagr": 0.1338160068086951, "ann_vol": 0.16351214005945536, "sharpe": 0.850158334585025, "sharpe_excess": 0.7772963296472349, "max_drawdown": -0.3000242171647679, "total_return": 7.423496813454312, "turnover": 0.058904130722290865, "n_trades": 1}
RESULTS_JSON: {"strategy": "964_mean_variance_hybrid_portfolio_optimizat", "data_range": ["2009-01-02", "2025-12-31"], "is": {"cagr": 0.04255094819173855, "ann_vol": 0.08322057876273663, "sharpe": 0.542441409524245, "sharpe_excess": 0.5336250464176348, "max_drawdown": -0.19745135173393247, "total_return": 0.45432056228944817, "turnover": 3.848787361667856, "n_trades": 174}, "oos": {"cagr": 0.027439683866379738, "ann_vol": 0.08504500564339687, "sharpe": 0.36096826548309713, "sharpe_excess": 0.07547826525968478, "max_drawdown": -0.19281473579021147, "total_return": 0.24113043840769377, "turnover": 3.696967290787937, "n_trades": 165}, "full": {"cagr": 0.03541664478276352, "ann_vol": 0.08407490298832507, "sharpe": 0.4561338197176437, "sharpe_excess": 0.3157767769342207, "max_drawdown": -0.19745135173393247, "total_return": 0.8050015170596336, "turnover": 3.7773864817474823, "n_trades": 339}, "benchmark": {"cagr": 0.1338160068086951, "ann_vol": 0.16351214005945536, "sharpe": 0.850158334585025, "sharpe_excess": 0.7772963296472349, "max_drawdown": -0.3000242171647679, "total_return": 7.423496813454312, "turnover": 0.058904130722290865, "n_trades": 1}}
```
