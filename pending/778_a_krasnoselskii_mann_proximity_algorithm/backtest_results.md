# backtest_results — 778_a_krasnoselskii_mann_proximity_algorithm

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C318；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/778_a_krasnoselskii_mann_proximity_algorithm && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-27 19:48:47 CET；耗时：8s；退出码：0
- 日志路径：/workspace/investment-system/strategies/778_a_krasnoselskii_mann_proximity_algorithm/logs/run_20261127_194847.log
- 日志 sha256：96f5a0e62225694ed634181622c43ee28533e949ae87f7f7ff75c61db20cdb40
- 全样本 n_trades：1097
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-27T18:44:57+00:00
PRICE_ADJUSTMENT: yfinance split-adjusted Open/Close, total return from ex-date distributions
ROBUSTNESS (IS only)
  annual band [0.02, 0.09]: {"cagr": 0.035072112937421185, "ann_vol": 0.028385577247914275, "sharpe": 1.2286591329951626, "sharpe_excess": 1.0820172423642929, "max_drawdown": -0.04079970756484086, "total_return": 0.4108097438412337, "turnover": 2.1742075884709497, "n_trades": 718}
  annual band [0.04, 0.11]: {"cagr": 0.041529102882729374, "ann_vol": 0.0336800479222348, "sharpe": 1.2250614481213489, "sharpe_excess": 1.1010955377360159, "max_drawdown": -0.07835791018190974, "total_return": 0.5011828647569505, "turnover": 2.9330841346046848, "n_trades": 720}
  window 15 months: {"cagr": 0.03834830121442567, "ann_vol": 0.031215975524410026, "sharpe": 1.2212060152697393, "sharpe_excess": 1.0878688363781406, "max_drawdown": -0.06778643985523725, "total_return": 0.4560327836103104, "turnover": 2.74817789895161, "n_trades": 735}
  window 21 months: {"cagr": 0.03761375980792647, "ann_vol": 0.029561316751167667, "sharpe": 1.263919698880741, "sharpe_excess": 1.1233490046319514, "max_drawdown": -0.0463132152015433, "total_return": 0.44578158132160417, "turnover": 2.187739835076064, "n_trades": 716}
  cost 10 bps + slippage 10 bps: {"cagr": 0.034736906696380965, "ann_vol": 0.030713743357597467, "sharpe": 1.1272141295876228, "sharpe_excess": 0.9916224963209441, "max_drawdown": -0.06132707792297076, "total_return": 0.40625474436811726, "turnover": 2.600725915781136, "n_trades": 718}
  global minimum variance without return band: {"cagr": 0.03441180517214115, "ann_vol": 0.02800976017389333, "sharpe": 1.2219807509578662, "sharpe_excess": 1.0744468575753245, "max_drawdown": -0.041944119001862235, "total_return": 0.40184969985953867, "turnover": 1.7828021710507331, "n_trades": 720}
IS: {"cagr": 0.03878296038519258, "ann_vol": 0.030650554372855673, "sharpe": 1.2568182914467372, "sharpe_excess": 1.1205933576109879, "max_drawdown": -0.059251670471270446, "total_return": 0.46212961004845887, "turnover": 2.602035408480733, "n_trades": 718}
BENCHMARK IS (monthly equal weight): {"cagr": 0.05909936313680597, "ann_vol": 0.07371783629902336, "sharpe": 0.815846830761986, "sharpe_excess": 0.7585254389516801, "max_drawdown": -0.12092861065880312, "total_return": 0.7740720269116959, "turnover": 0.38905944702294964, "n_trades": 1440}
OOS: {"cagr": 0.023736127395302287, "ann_vol": 0.04695536643181808, "sharpe": 0.5230875465585484, "sharpe_excess": -0.03384616514891163, "max_drawdown": -0.10121669300913871, "total_return": 0.150711526712362, "turnover": 1.7415407735572113, "n_trades": 379}
BENCHMARK OOS (monthly equal weight): {"cagr": 0.06343783488597143, "ann_vol": 0.10363087399957872, "sharpe": 0.6455567568087828, "sharpe_excess": 0.39308098347490406, "max_drawdown": -0.19371843129855182, "total_return": 0.44493610663032235, "turnover": 0.30295113214588965, "n_trades": 864}
FULL: {"cagr": 0.0331184002443643, "ann_vol": 0.03759520373734422, "sharpe": 0.8854984046717257, "sharpe_excess": 0.5554483397394425, "max_drawdown": -0.10121669300913771, "total_return": 0.6824893958302323, "turnover": 2.2795637609994532, "n_trades": 1097}
BENCHMARK FULL (monthly equal weight): {"cagr": 0.06072313439573773, "ann_vol": 0.08614091761049335, "sharpe": 0.7275835464786894, "sharpe_excess": 0.5832755988812102, "max_drawdown": -0.19371843129855226, "total_return": 1.5634207274475407, "turnover": 0.3567902276306518, "n_trades": 2304}
SIGNAL_DIAGNOSTICS: 192 fills scheduled, annual expected return 0.013934 to 0.095540, 89 at lower bound, 0 at upper bound, 1 outside nominal band after feasibility adjustment
PARAM_COMBOS_TRIED: 7
RESULTS_JSON: {"strategy": "778_ a_krasnoselskii_mann_proximity_algorithm", "data_range": {"start": "2010-01-04", "end": "2025-12-31"}, "is": {"cagr": 0.03878296038519258, "ann_vol": 0.030650554372855673, "sharpe": 1.2568182914467372, "sharpe_excess": 1.1205933576109879, "max_drawdown": -0.059251670471270446, "total_return": 0.46212961004845887, "turnover": 2.602035408480733, "n_trades": 718}, "oos": {"cagr": 0.023736127395302287, "ann_vol": 0.04695536643181808, "sharpe": 0.5230875465585484, "sharpe_excess": -0.03384616514891163, "max_drawdown": -0.10121669300913871, "total_return": 0.150711526712362, "turnover": 1.7415407735572113, "n_trades": 379}, "full": {"cagr": 0.0331184002443643, "ann_vol": 0.03759520373734422, "sharpe": 0.8854984046717257, "sharpe_excess": 0.5554483397394425, "max_drawdown": -0.10121669300913771, "total_return": 0.6824893958302323, "turnover": 2.2795637609994532, "n_trades": 1097}, "benchmark": {"name": "monthly equal weight", "cagr": 0.06072313439573773, "ann_vol": 0.08614091761049335, "sharpe": 0.7275835464786894, "sharpe_excess": 0.5832755988812102, "max_drawdown": -0.19371843129855226, "total_return": 1.5634207274475407, "turnover": 0.3567902276306518, "n_trades": 2304, "is": {"cagr": 0.05909936313680597, "ann_vol": 0.07371783629902336, "sharpe": 0.815846830761986, "sharpe_excess": 0.7585254389516801, "max_drawdown": -0.12092861065880312, "total_return": 0.7740720269116959, "turnover": 0.38905944702294964, "n_trades": 1440}, "oos": {"cagr": 0.06343783488597143, "ann_vol": 0.10363087399957872, "sharpe": 0.6455567568087828, "sharpe_excess": 0.39308098347490406, "max_drawdown": -0.19371843129855182, "total_return": 0.44493610663032235, "turnover": 0.30295113214588965, "n_trades": 864}, "full": {"cagr": 0.06072313439573773, "ann_vol": 0.08614091761049335, "sharpe": 0.7275835464786894, "sharpe_excess": 0.5832755988812102, "max_drawdown": -0.19371843129855226, "total_return": 1.5634207274475407, "turnover": 0.3567902276306518, "n_trades": 2304}}}
```
