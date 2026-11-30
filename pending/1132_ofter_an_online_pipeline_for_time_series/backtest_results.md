# backtest_results — 1132_ofter_an_online_pipeline_for_time_series

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C592；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/1132_ofter_an_online_pipeline_for_time_series && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-29 15:39:27 CET；耗时：15s；退出码：0
- 日志路径：/workspace/investment-system/strategies/1132_ofter_an_online_pipeline_for_time_series/logs/run_20261129_153927.log
- 日志 sha256：a5d1db241a771e57ebbbf4762598ddee57900f9a6b63107b8eaf79f1b1e990e4
- 全样本 n_trades：2495
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-29T14:34:14+00:00
PRICE_ADJUSTMENT: Yahoo split-adjusted open/close with forward ex-date distribution adjustment
ROBUSTNESS (IS ONLY)
  default {"cagr": 0.09868906076595674, "ann_vol": 0.13334673051955317, "sharpe": 0.7727784812168742, "sharpe_excess": 0.7329257024690329, "max_drawdown": -0.24498098960844683, "total_return": 1.1200670538477855, "turnover": 74.11671506369754, "n_trades": 1426}
  neighbors=15 {"cagr": 0.08254253332831074, "ann_vol": 0.13125925352251583, "sharpe": 0.6701277939585953, "sharpe_excess": 0.6296065430389169, "max_drawdown": -0.2571732574258089, "total_return": 0.8837054987463906, "turnover": 76.46227323195629, "n_trades": 1445}
  neighbors=30 {"cagr": 0.08314563283316478, "ann_vol": 0.13518012348219724, "sharpe": 0.6586755668239682, "sharpe_excess": 0.6195686678812069, "max_drawdown": -0.2488256549594392, "total_return": 0.8921006682861483, "turnover": 71.71894312604478, "n_trades": 1407}
  lookback_sessions=600 {"cagr": 0.07720728156597101, "ann_vol": 0.13414445606349273, "sharpe": 0.6216917494825785, "sharpe_excess": 0.5821189203441306, "max_drawdown": -0.2574612101348672, "total_return": 0.8108461600247738, "turnover": 74.58894931098108, "n_trades": 1430}
  lookback_sessions=1000 {"cagr": 0.11268006955284049, "ann_vol": 0.13550438381425384, "sharpe": 0.8559623427675932, "sharpe_excess": 0.816723778969598, "max_drawdown": -0.1944690451566028, "total_return": 1.3454513831069241, "turnover": 75.99536730480631, "n_trades": 1441}
  execution_cost_multiplier=2.0 {"cagr": 0.05870240556811357, "ann_vol": 0.13356084234516033, "sharpe": 0.49410079173617466, "sharpe_excess": 0.45444776764053485, "max_drawdown": -0.2699279383780907, "total_return": 0.576877522231283, "turnover": 74.0855575368449, "n_trades": 1426}
IS: {"cagr": 0.09868906076595674, "ann_vol": 0.13334673051955317, "sharpe": 0.7727784812168742, "sharpe_excess": 0.7329257024690329, "max_drawdown": -0.24498098960844683, "total_return": 1.1200670538477855, "turnover": 74.11671506369754, "n_trades": 1426}
BENCHMARK SPY IS: {"cagr": 0.1453089018720095, "ann_vol": 0.12791354418815956, "sharpe": 1.1249975670427275, "sharpe_excess": 1.0832870573650382, "max_drawdown": -0.19348907078014999, "total_return": 1.9542402454905297, "turnover": 0.12518591598832787, "n_trades": 1}
OOS: {"cagr": 0.10243585510730702, "ann_vol": 0.21952255911532687, "sharpe": 0.5544477865981947, "sharpe_excess": 0.4352152266215376, "max_drawdown": -0.3067952314813511, "total_return": 0.7924526929170381, "turnover": 74.17049216394689, "n_trades": 1069}
BENCHMARK SPY OOS: {"cagr": 0.1503430126802674, "ann_vol": 0.20744354589605313, "sharpe": 0.7793240044371087, "sharpe_excess": 0.6530930252303755, "max_drawdown": -0.33717263923504426, "total_return": 1.3120575479509187, "turnover": 0.0, "n_trades": 0}
FULL: {"cagr": 0.10029265987233837, "ann_vol": 0.17549673726190496, "sharpe": 0.6327428296081564, "sharpe_excess": 0.5515774677260584, "max_drawdown": -0.3079075302415223, "total_return": 2.80011989983415, "turnover": 74.13975366232711, "n_trades": 2495}
BENCHMARK SPY FULL: {"cagr": 0.14746285775347134, "ann_vol": 0.1666711647726683, "sharpe": 0.9090498000567445, "sharpe_excess": 0.8234979997501299, "max_drawdown": -0.33717263923504437, "total_return": 5.8303734580467905, "turnover": 0.0715551315251465, "n_trades": 1}
PARAM_COMBOS_TRIED: 6
RESULTS_JSON: {"strategy": "1132_ofter_an_online_pipeline_for_time_series", "data_range": {"start": "2012-01-03", "end": "2025-12-31"}, "is": {"cagr": 0.09868906076595674, "ann_vol": 0.13334673051955317, "sharpe": 0.7727784812168742, "sharpe_excess": 0.7329257024690329, "max_drawdown": -0.24498098960844683, "total_return": 1.1200670538477855, "turnover": 74.11671506369754, "n_trades": 1426}, "oos": {"cagr": 0.10243585510730702, "ann_vol": 0.21952255911532687, "sharpe": 0.5544477865981947, "sharpe_excess": 0.4352152266215376, "max_drawdown": -0.3067952314813511, "total_return": 0.7924526929170381, "turnover": 74.17049216394689, "n_trades": 1069}, "full": {"cagr": 0.10029265987233837, "ann_vol": 0.17549673726190496, "sharpe": 0.6327428296081564, "sharpe_excess": 0.5515774677260584, "max_drawdown": -0.3079075302415223, "total_return": 2.80011989983415, "turnover": 74.13975366232711, "n_trades": 2495}, "benchmark": {"symbol": "SPY", "is": {"cagr": 0.1453089018720095, "ann_vol": 0.12791354418815956, "sharpe": 1.1249975670427275, "sharpe_excess": 1.0832870573650382, "max_drawdown": -0.19348907078014999, "total_return": 1.9542402454905297, "turnover": 0.12518591598832787, "n_trades": 1}, "oos": {"cagr": 0.1503430126802674, "ann_vol": 0.20744354589605313, "sharpe": 0.7793240044371087, "sharpe_excess": 0.6530930252303755, "max_drawdown": -0.33717263923504426, "total_return": 1.3120575479509187, "turnover": 0.0, "n_trades": 0}, "full": {"cagr": 0.14746285775347134, "ann_vol": 0.1666711647726683, "sharpe": 0.9090498000567445, "sharpe_excess": 0.8234979997501299, "max_drawdown": -0.33717263923504437, "total_return": 5.8303734580467905, "turnover": 0.0715551315251465, "n_trades": 1}}}
```
