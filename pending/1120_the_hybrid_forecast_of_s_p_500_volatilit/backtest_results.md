# backtest_results — 1120_the_hybrid_forecast_of_s_p_500_volatilit

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C580；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/1120_the_hybrid_forecast_of_s_p_500_volatilit && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-29 15:31:19 CET；耗时：17s；退出码：0
- 日志路径：/workspace/investment-system/strategies/1120_the_hybrid_forecast_of_s_p_500_volatilit/logs/run_20261129_153119.log
- 日志 sha256：1b79a10bad654b39a466d47a2c219e70ed0c264ef02eaaab40b210e7596d32de
- 全样本 n_trades：767
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-29T14:26:28+00:00
PRICE_ADJUSTMENT: SPY Yahoo split-adjusted OHLC; separate distributions; index closes unadjusted
ROBUSTNESS (IS only)
horizon_17 {"cagr": 0.04989649818994235, "ann_vol": 0.11887920709245091, "sharpe": 0.46906462840778285, "sharpe_excess": 0.4472502789990446, "max_drawdown": -0.2747055606193378, "total_return": 0.4137578193315399, "turnover": 3.153784559691891, "n_trades": 347}
horizon_27 {"cagr": 0.04966231734545046, "ann_vol": 0.1231337153816591, "sharpe": 0.45519213023564525, "sharpe_excess": 0.4341363260031259, "max_drawdown": -0.28649141093748454, "total_return": 0.41151692496325154, "turnover": 3.1229359594991637, "n_trades": 353}
target_vol_0.09 {"cagr": 0.044860208498290755, "ann_vol": 0.11023832756508051, "sharpe": 0.453210491450079, "sharpe_excess": 0.42969071940602954, "max_drawdown": -0.2596901333689644, "total_return": 0.36623343143528575, "turnover": 3.271889605399187, "n_trades": 371}
target_vol_0.11 {"cagr": 0.05336996597981991, "ann_vol": 0.1331202113811803, "sharpe": 0.45715283291518155, "sharpe_excess": 0.4376737196988584, "max_drawdown": -0.3101783573506667, "total_return": 0.44735648905445835, "turnover": 3.023804348743669, "n_trades": 330}
higher_cost {"cagr": 0.04756130316772955, "ann_vol": 0.12193389775150433, "sharpe": 0.4420460599764469, "sharpe_excess": 0.4207835413183923, "max_drawdown": -0.2858178045636035, "total_return": 0.3915483206034067, "turnover": 3.2199172524031914, "n_trades": 347}
IS {"cagr": 0.0492493593443184, "ann_vol": 0.12192655964370974, "sharpe": 0.4552730642728559, "sharpe_excess": 0.434006877965852, "max_drawdown": -0.28525345057032137, "total_return": 0.4075727352426921, "turnover": 3.220091433744804, "n_trades": 346}
BENCHMARK IS {"cagr": 0.0646934416519025, "ann_vol": 0.21980063912052938, "sharpe": 0.39492971078264333, "sharpe_excess": 0.3831365987455252, "max_drawdown": -0.5168524984731686, "total_return": 0.5616978249172377, "turnover": 0.14055472263868068, "n_trades": 1}
OOS {"cagr": 0.06348760288971733, "ann_vol": 0.10262151009729482, "sharpe": 0.6513499537067938, "sharpe_excess": 0.5116836845067252, "max_drawdown": -0.15616306705837424, "total_return": 0.7240934589334769, "turnover": 3.751850760631781, "n_trades": 421}
BENCHMARK OOS {"cagr": 0.10213440065067125, "ann_vol": 0.15829299657699433, "sharpe": 0.6939229633720515, "sharpe_excess": 0.6033551559357644, "max_drawdown": -0.29789069138780844, "total_return": 1.3645163421558864, "turnover": 0.0, "n_trades": 0}
FULL {"cagr": 0.057120050597263106, "ann_vol": 0.11162213530773732, "sharpe": 0.5535932903701328, "sharpe_excess": 0.4720471176412476, "max_drawdown": -0.28525345057032137, "total_return": 1.4267869458050662, "turnover": 3.5149256701838785, "n_trades": 767}
BENCHMARK FULL {"cagr": 0.08529266973436211, "ann_vol": 0.1881735818943285, "sharpe": 0.529186235245845, "sharpe_excess": 0.48080636204105826, "max_drawdown": -0.5168524984731686, "total_return": 2.692660028526078, "turnover": 0.06262408328406657, "n_trades": 1}
LOOK_AHEAD_CHECK: IS prefix invariant; lagged open fills and nonnegative cash
PARAM_COMBOS_TRIED: 6
RESULTS_JSON: {"strategy": "1120_ the_hybrid_forecast_of_s_p_500_volatilit", "data_range": ["2008-01-02", "2023-12-21"], "is": {"cagr": 0.0492493593443184, "ann_vol": 0.12192655964370974, "sharpe": 0.4552730642728559, "sharpe_excess": 0.434006877965852, "max_drawdown": -0.28525345057032137, "total_return": 0.4075727352426921, "turnover": 3.220091433744804, "n_trades": 346}, "oos": {"cagr": 0.06348760288971733, "ann_vol": 0.10262151009729482, "sharpe": 0.6513499537067938, "sharpe_excess": 0.5116836845067252, "max_drawdown": -0.15616306705837424, "total_return": 0.7240934589334769, "turnover": 3.751850760631781, "n_trades": 421}, "full": {"cagr": 0.057120050597263106, "ann_vol": 0.11162213530773732, "sharpe": 0.5535932903701328, "sharpe_excess": 0.4720471176412476, "max_drawdown": -0.28525345057032137, "total_return": 1.4267869458050662, "turnover": 3.5149256701838785, "n_trades": 767}, "benchmark": {"is": {"cagr": 0.0646934416519025, "ann_vol": 0.21980063912052938, "sharpe": 0.39492971078264333, "sharpe_excess": 0.3831365987455252, "max_drawdown": -0.5168524984731686, "total_return": 0.5616978249172377, "turnover": 0.14055472263868068, "n_trades": 1}, "oos": {"cagr": 0.10213440065067125, "ann_vol": 0.15829299657699433, "sharpe": 0.6939229633720515, "sharpe_excess": 0.6033551559357644, "max_drawdown": -0.29789069138780844, "total_return": 1.3645163421558864, "turnover": 0.0, "n_trades": 0}, "full": {"cagr": 0.08529266973436211, "ann_vol": 0.1881735818943285, "sharpe": 0.529186235245845, "sharpe_excess": 0.48080636204105826, "max_drawdown": -0.5168524984731686, "total_return": 2.692660028526078, "turnover": 0.06262408328406657, "n_trades": 1}}}
```
