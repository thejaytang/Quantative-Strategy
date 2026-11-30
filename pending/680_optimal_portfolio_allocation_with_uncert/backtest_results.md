# backtest_results — 680_optimal_portfolio_allocation_with_uncert

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C255；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/680_optimal_portfolio_allocation_with_uncert && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-27 19:08:55 CET；耗时：2s；退出码：0
- 日志路径：/workspace/investment-system/strategies/680_optimal_portfolio_allocation_with_uncert/logs/run_20261127_190855.log
- 日志 sha256：9842f6f5728a98e4f9e01aa7aabf979f0e560787911336c4ac717f02597df100
- 全样本 n_trades：561
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-27T18:06:03+00:00
PRICE_ADJUSTMENT: Yahoo split-adjusted Open/Close, causal total return with distributions reinvested at the ex-date open
IS: {"cagr": 0.05236240381063029, "ann_vol": 0.11860987284139583, "sharpe": 0.4900723849491267, "sharpe_excess": 0.48328643795326287, "max_drawdown": -0.20298477177451613, "total_return": 0.5825428211114896, "turnover": 4.991458111383132, "n_trades": 334}
OOS: {"cagr": 0.10085707686344048, "ann_vol": 0.13851739169178381, "sharpe": 0.7653451777080336, "sharpe_excess": 0.5902671478480025, "max_drawdown": -0.21555462990921315, "total_return": 1.1581562048009464, "turnover": 4.4040144189227535, "n_trades": 227}
FULL: {"cagr": 0.07492792484543065, "ann_vol": 0.1283510673206002, "sharpe": 0.6283412429768594, "sharpe_excess": 0.5361761576488713, "max_drawdown": -0.21555462990921337, "total_return": 2.415374608744954, "turnover": 4.715183727487477, "n_trades": 561}
BENCHMARK (monthly equal weight): {"is": {"cagr": 0.10092488239781416, "ann_vol": 0.11039695857993223, "sharpe": 0.9268784348077979, "sharpe_excess": 0.918128125690107, "max_drawdown": -0.19461174885102928, "total_return": 1.3744862825764663, "turnover": 0.45351877765310356, "n_trades": 540}, "oos": {"cagr": 0.09173698631968974, "ann_vol": 0.125362759027724, "sharpe": 0.7652727629189257, "sharpe_excess": 0.5714802868271848, "max_drawdown": -0.25010996721934875, "total_return": 1.019106277999327, "turnover": 0.3169866213274885, "n_trades": 480}, "full": {"cagr": 0.09658843968515884, "ann_vol": 0.11765888576504564, "sharpe": 0.8441381660972342, "sharpe_excess": 0.7428938568083727, "max_drawdown": -0.25010996721934864, "total_return": 3.7943401601734026, "turnover": 0.38930779393682385, "n_trades": 1020}}
ROBUSTNESS (IS only):
  risk_aversion=3: {"cagr": 0.050581423853973906, "ann_vol": 0.12926011787111996, "sharpe": 0.4468021296089592, "sharpe_excess": 0.4406584442599137, "max_drawdown": -0.2238426701051658, "total_return": 0.5586169828321756, "turnover": 5.804659055949858, "n_trades": 311}
  risk_aversion=5: {"cagr": 0.053085494076729356, "ann_vol": 0.1105924749496461, "sharpe": 0.5234927813005393, "sharpe_excess": 0.5161327304225142, "max_drawdown": -0.18851516647974298, "total_return": 0.5923496758866689, "turnover": 4.383261716597223, "n_trades": 350}
  wishart_df=5: {"cagr": 0.05231839415685968, "ann_vol": 0.11818946494212973, "sharpe": 0.4910395340240234, "sharpe_excess": 0.4842272938769278, "max_drawdown": -0.20251684493030198, "total_return": 0.5819476805208419, "turnover": 4.972319734232523, "n_trades": 336}
  wishart_df=12: {"cagr": 0.052380814303657264, "ann_vol": 0.11884117413768625, "sharpe": 0.48949740774311584, "sharpe_excess": 0.48272610351016904, "max_drawdown": -0.20324438070877926, "total_return": 0.5827918444208764, "turnover": 5.002564990244353, "n_trades": 333}
  quadratic_limit: {"cagr": 0.052392371791652126, "ann_vol": 0.11930020752402322, "sharpe": 0.48816514878867895, "sharpe_excess": 0.48142326035684097, "max_drawdown": -0.2037662781173759, "total_return": 0.582948190669019, "turnover": 5.0254249067802075, "n_trades": 330}
PARAM_COMBOS_TRIED: 6
回测状态：已回测，待审查
RESULTS_JSON: {"strategy": "680_optimal_portfolio_allocation_with_uncert", "data_range": {"start": "2009-01-02", "end": "2025-12-31"}, "is": {"cagr": 0.05236240381063029, "ann_vol": 0.11860987284139583, "sharpe": 0.4900723849491267, "sharpe_excess": 0.48328643795326287, "max_drawdown": -0.20298477177451613, "total_return": 0.5825428211114896, "turnover": 4.991458111383132, "n_trades": 334}, "oos": {"cagr": 0.10085707686344048, "ann_vol": 0.13851739169178381, "sharpe": 0.7653451777080336, "sharpe_excess": 0.5902671478480025, "max_drawdown": -0.21555462990921315, "total_return": 1.1581562048009464, "turnover": 4.4040144189227535, "n_trades": 227}, "full": {"cagr": 0.07492792484543065, "ann_vol": 0.1283510673206002, "sharpe": 0.6283412429768594, "sharpe_excess": 0.5361761576488713, "max_drawdown": -0.21555462990921337, "total_return": 2.415374608744954, "turnover": 4.715183727487477, "n_trades": 561}, "benchmark": {"name": "monthly_equal_weight", "is": {"cagr": 0.10092488239781416, "ann_vol": 0.11039695857993223, "sharpe": 0.9268784348077979, "sharpe_excess": 0.918128125690107, "max_drawdown": -0.19461174885102928, "total_return": 1.3744862825764663, "turnover": 0.45351877765310356, "n_trades": 540}, "oos": {"cagr": 0.09173698631968974, "ann_vol": 0.125362759027724, "sharpe": 0.7652727629189257, "sharpe_excess": 0.5714802868271848, "max_drawdown": -0.25010996721934875, "total_return": 1.019106277999327, "turnover": 0.3169866213274885, "n_trades": 480}, "full": {"cagr": 0.09658843968515884, "ann_vol": 0.11765888576504564, "sharpe": 0.8441381660972342, "sharpe_excess": 0.7428938568083727, "max_drawdown": -0.25010996721934864, "total_return": 3.7943401601734026, "turnover": 0.38930779393682385, "n_trades": 1020}}}
```
