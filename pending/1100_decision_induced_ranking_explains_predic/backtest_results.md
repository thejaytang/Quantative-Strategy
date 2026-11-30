# backtest_results — 1100_decision_induced_ranking_explains_predic

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C560；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/1100_decision_induced_ranking_explains_predic && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-29 14:53:56 CET；耗时：1s；退出码：0
- 日志路径：/workspace/investment-system/strategies/1100_decision_induced_ranking_explains_predic/logs/run_20261129_145356.log
- 日志 sha256：c7b7f0e592fc49fea3363d5d0535e47608037fc20140a00718603d3dfe110973
- 全样本 n_trades：576
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-29T13:50:31.447139+00:00
PRICE_ADJUSTMENT: Yahoo split-normalized OHLC plus explicit ex-date distributions
ROBUSTNESS (IS only, fixed alternatives)
adjustment=0.05: {"cagr": 0.020727668039870917, "ann_vol": 0.15857411474019062, "sharpe": 0.20938440654626803, "sharpe_excess": 0.17371590925469946, "max_drawdown": -0.2681180122184563, "total_return": 0.06348081814372142, "turnover": 0.7359973170763174, "n_trades": 288}
adjustment=0.2: {"cagr": -0.027351733674181533, "ann_vol": 0.1386520549653599, "sharpe": -0.12989225432451607, "sharpe_excess": -0.17056310916134446, "max_drawdown": -0.26335450560009777, "total_return": -0.07983131132369814, "turnover": 1.012237000425472, "n_trades": 288}
risk_aversion=10: {"cagr": 0.012929216257615117, "ann_vol": 0.16026744135211457, "sharpe": 0.16104992278744737, "sharpe_excess": 0.12576837134741237, "max_drawdown": -0.27287717358888197, "total_return": 0.039291303979644754, "turnover": 0.9104240081954645, "n_trades": 288}
risk_aversion=50: {"cagr": -0.009543240535982322, "ann_vol": 0.13543919835364734, "sharpe": -0.0023986696946988466, "sharpe_excess": -0.04409035462402879, "max_drawdown": -0.25350024732195253, "total_return": -0.028357370423907735, "turnover": 0.8756923065774236, "n_trades": 288}
score_transform=rescale: {"cagr": 0.039817635544849406, "ann_vol": 0.19001606404033736, "sharpe": 0.30116483866870686, "sharpe_excess": 0.2713659259010144, "max_drawdown": -0.2722599966033199, "total_return": 0.1242723675710613, "turnover": 1.4978289229463986, "n_trades": 288}
friction_multiplier=2: {"cagr": 0.00024833317485661865, "ann_vol": 0.15230377543281742, "sharpe": 0.07853099800466595, "sharpe_excess": 0.04142893644643601, "max_drawdown": -0.2689752130320322, "total_return": 0.0007451845479813368, "turnover": 0.7863231818284075, "n_trades": 288}
IS: {"cagr": 0.0005206765495662236, "ann_vol": 0.14798954094693936, "sharpe": 0.07826894460644415, "sharpe_excess": 0.0400858974293231, "max_drawdown": -0.2664163717759661, "total_return": 0.0015628431020640043, "turnover": 0.8707610977137934, "n_trades": 288}
BENCHMARK ETF_A EQUAL WEIGHT IS: {"cagr": 0.04317352746715786, "ann_vol": 0.19103810252596035, "sharpe": 0.317386771483042, "sharpe_excess": 0.28776300498574925, "max_drawdown": -0.2728938598939783, "total_return": 0.13519291626985108, "turnover": 0.6343548915246986, "n_trades": 288}
OOS: {"cagr": 0.05670677015442638, "ann_vol": 0.05675640265478891, "sharpe": 1.0002583819611448, "sharpe_excess": 0.1761932830438926, "max_drawdown": -0.0445702310869136, "total_return": 0.17891702549431932, "turnover": 0.22957305609311493, "n_trades": 288}
BENCHMARK ETF_A EQUAL WEIGHT OOS: {"cagr": 0.1669780400549432, "ann_vol": 0.11974366506688207, "sharpe": 1.3496067021387217, "sharpe_excess": 0.9583062277219446, "max_drawdown": -0.13869180536217773, "total_return": 0.5853441848592296, "turnover": 0.22695383140386577, "n_trades": 288}
FULL: {"cagr": 0.02815551390162163, "ann_vol": 0.11215872288919104, "sharpe": 0.30418583870762084, "sharpe_excess": 0.07103865554186356, "max_drawdown": -0.2664163717759661, "total_return": 0.18075948783551898, "turnover": 0.5510174589215187, "n_trades": 576}
BENCHMARK ETF_A EQUAL WEIGHT FULL: {"cagr": 0.10317655514425628, "ann_vol": 0.15949831309984147, "sharpe": 0.6958443006312479, "sharpe_excess": 0.5317788126949233, "max_drawdown": -0.2728938598939783, "total_return": 0.7996714885018057, "turnover": 0.4311946811726653, "n_trades": 576}
PARAM_COMBOS_TRIED: 7
RESULTS_JSON: {"strategy": "1100_decision_induced_ranking_explains_predic", "data_range": {"start": "2020-01-02", "end": "2025-12-31"}, "is": {"cagr": 0.0005206765495662236, "ann_vol": 0.14798954094693936, "sharpe": 0.07826894460644415, "sharpe_excess": 0.0400858974293231, "max_drawdown": -0.2664163717759661, "total_return": 0.0015628431020640043, "turnover": 0.8707610977137934, "n_trades": 288}, "oos": {"cagr": 0.05670677015442638, "ann_vol": 0.05675640265478891, "sharpe": 1.0002583819611448, "sharpe_excess": 0.1761932830438926, "max_drawdown": -0.0445702310869136, "total_return": 0.17891702549431932, "turnover": 0.22957305609311493, "n_trades": 288}, "full": {"cagr": 0.02815551390162163, "ann_vol": 0.11215872288919104, "sharpe": 0.30418583870762084, "sharpe_excess": 0.07103865554186356, "max_drawdown": -0.2664163717759661, "total_return": 0.18075948783551898, "turnover": 0.5510174589215187, "n_trades": 576}, "benchmark": {"cagr": 0.10317655514425628, "ann_vol": 0.15949831309984147, "sharpe": 0.6958443006312479, "sharpe_excess": 0.5317788126949233, "max_drawdown": -0.2728938598939783, "total_return": 0.7996714885018057, "turnover": 0.4311946811726653, "n_trades": 576}}
```
