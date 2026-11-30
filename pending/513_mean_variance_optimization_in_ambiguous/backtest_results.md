# backtest_results — 513_mean_variance_optimization_in_ambiguous

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C136；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/513_mean_variance_optimization_in_ambiguous && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-27 09:09:26 CET；耗时：2s；退出码：0
- 日志路径：/workspace/investment-system/strategies/513_mean_variance_optimization_in_ambiguous/logs/run_20261127_090926.log
- 日志 sha256：158650d674d67246b26fbf7a4e18c21d50ffd5ec44c8da9162e09c94f6013971
- 全样本 n_trades：450
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-27T07:59:48+00:00
SOURCE_FETCHED_AT: yfinance=2026-11-27T07:59:45+00:00 FRED=2026-11-27T07:59:48+00:00
PRICE_ADJUSTMENT: yfinance auto_adjust=True, dividend- and split-adjusted daily Close
EXCESS_SHARPE_REFERENCE: BIL
BENCHMARK: SPY buy-and-hold
IS: {"cagr": 0.06537146720315623, "ann_vol": 0.10681869864514969, "sharpe": 0.6464255390187529, "sharpe_excess": 0.6414497491724351, "max_drawdown": -0.2055894894076794, "total_return": 0.6583687179051583, "turnover": 4.653071396979591, "n_trades": 252}
BENCHMARK_IS: {"cagr": 0.13589324356177168, "ann_vol": 0.1462507113818027, "sharpe": 0.9447086005809645, "sharpe_excess": 0.9405255595556606, "max_drawdown": -0.18605483972999115, "total_return": 1.7672051071860553, "turnover": 0.12506122789282254, "n_trades": 1}
OOS: {"cagr": 0.06875114596931797, "ann_vol": 0.14213153334233486, "sharpe": 0.5390351013398861, "sharpe_excess": 0.36828018149773284, "max_drawdown": -0.21875099592224767, "total_return": 0.6999642917506237, "turnover": 4.348658188596304, "n_trades": 198}
BENCHMARK_OOS: {"cagr": 0.14249977026641525, "ann_vol": 0.19456075121451424, "sharpe": 0.7824197596776248, "sharpe_excess": 0.6574566060640114, "max_drawdown": -0.3371728028110652, "total_return": 1.8953497475152306, "turnover": 0.0, "n_trades": 0}
FULL: {"cagr": 0.06705912865830488, "ann_vol": 0.125697041584416, "sharpe": 0.5794108567381574, "sharpe_excess": 0.48090464115195647, "max_drawdown": -0.2187509959222479, "total_return": 1.819167602995031, "turnover": 4.500940442193611, "n_trades": 450}
BENCHMARK_FULL: {"cagr": 0.13919007598403765, "ann_vol": 0.17207649124617944, "sharpe": 0.8437686315915944, "sharpe_excess": 0.7714700162008505, "max_drawdown": -0.3371728028110653, "total_return": 7.012026608414002, "turnover": 0.06256169278038066, "n_trades": 1}
ROBUSTNESS (IS ONLY)
default: {"cagr": 0.06537146720315623, "ann_vol": 0.10681869864514969, "sharpe": 0.6464255390187529, "sharpe_excess": 0.6414497491724351, "max_drawdown": -0.2055894894076794, "total_return": 0.6583687179051583, "turnover": 4.653071396979591, "n_trades": 252}
prior_210: {"cagr": 0.050047184840845915, "ann_vol": 0.10369458261464745, "sharpe": 0.5229728060112172, "sharpe_excess": 0.5181872730764291, "max_drawdown": -0.19765029221642094, "total_return": 0.4771276700521616, "turnover": 5.706456143340933, "n_trades": 253}
prior_294: {"cagr": 0.07903926386927895, "ann_vol": 0.10397490650681698, "sharpe": 0.7838336313516905, "sharpe_excess": 0.7786533234495958, "max_drawdown": -0.16730456025159035, "total_return": 0.8361353139738237, "turnover": 4.157812064506572, "n_trades": 249}
learning_45: {"cagr": 0.05287188012513533, "ann_vol": 0.10784040483529278, "sharpe": 0.5318389164569001, "sharpe_excess": 0.5270628236318348, "max_drawdown": -0.21358031513527087, "total_return": 0.5091688725853438, "turnover": 5.108750811483052, "n_trades": 253}
learning_75: {"cagr": 0.07061931202734728, "ann_vol": 0.10747317742648227, "sharpe": 0.6888663931318885, "sharpe_excess": 0.683869847034721, "max_drawdown": -0.20410019133268342, "total_return": 0.7247564809346274, "turnover": 4.528752662726123, "n_trades": 248}
risk_4: {"cagr": 0.06796699427192765, "ann_vol": 0.11135007081750103, "sharpe": 0.6464247485116664, "sharpe_excess": 0.641639858261803, "max_drawdown": -0.21527013315302002, "total_return": 0.6909184909874475, "turnover": 4.825635112926754, "n_trades": 244}
risk_6: {"cagr": 0.06402898584334449, "ann_vol": 0.10223823602468052, "sharpe": 0.6583540429562907, "sharpe_excess": 0.6531712587618996, "max_drawdown": -0.19369639012858986, "total_return": 0.6417491398911215, "turnover": 4.5068348645801555, "n_trades": 258}
ambiguity_30: {"cagr": 0.06778055055432541, "ann_vol": 0.11108729545100467, "sharpe": 0.6461182721262366, "sharpe_excess": 0.6413227134362683, "max_drawdown": -0.2148244093040823, "total_return": 0.688561863553, "turnover": 4.817273409130369, "n_trades": 244}
ambiguity_60: {"cagr": 0.06405920968296508, "ann_vol": 0.10247637755801438, "sharpe": 0.6573400490290181, "sharpe_excess": 0.6521686461229256, "max_drawdown": -0.19430081521154385, "total_return": 0.6421216939609791, "turnover": 4.513248806963748, "n_trades": 258}
ambiguity_neutral: {"cagr": 0.07372263995762918, "ann_vol": 0.12114531423043179, "sharpe": 0.6479421530633664, "sharpe_excess": 0.643544530657775, "max_drawdown": -0.2263772216143738, "total_return": 0.7650992113035577, "turnover": 5.185433524348623, "n_trades": 220}
costs_10_10: {"cagr": 0.06042406517765175, "ann_vol": 0.10683734851341772, "sharpe": 0.6027545980527618, "sharpe_excess": 0.5978139755469775, "max_drawdown": -0.2145698691124831, "total_return": 0.5978399369424228, "turnover": 4.651575738542231, "n_trades": 252}
PARAM_COMBOS_TRIED: 11
RESULTS_JSON: {"strategy": "513_mean_variance_optimization_in_ambiguous", "data_range": {"start": "2010-01-04", "end": "2025-12-31"}, "is": {"cagr": 0.06537146720315623, "ann_vol": 0.10681869864514969, "sharpe": 0.6464255390187529, "sharpe_excess": 0.6414497491724351, "max_drawdown": -0.2055894894076794, "total_return": 0.6583687179051583, "turnover": 4.653071396979591, "n_trades": 252}, "oos": {"cagr": 0.06875114596931797, "ann_vol": 0.14213153334233486, "sharpe": 0.5390351013398861, "sharpe_excess": 0.36828018149773284, "max_drawdown": -0.21875099592224767, "total_return": 0.6999642917506237, "turnover": 4.348658188596304, "n_trades": 198}, "full": {"cagr": 0.06705912865830488, "ann_vol": 0.125697041584416, "sharpe": 0.5794108567381574, "sharpe_excess": 0.48090464115195647, "max_drawdown": -0.2187509959222479, "total_return": 1.819167602995031, "turnover": 4.500940442193611, "n_trades": 450}, "benchmark": {"cagr": 0.13919007598403765, "ann_vol": 0.17207649124617944, "sharpe": 0.8437686315915944, "sharpe_excess": 0.7714700162008505, "max_drawdown": -0.3371728028110653, "total_return": 7.012026608414002, "turnover": 0.06256169278038066, "n_trades": 1}}
```
