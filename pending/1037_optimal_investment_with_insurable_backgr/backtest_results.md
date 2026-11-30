# backtest_results — 1037_optimal_investment_with_insurable_backgr

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C467；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/1037_optimal_investment_with_insurable_backgr && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-29 10:39:06 CET；耗时：1s；退出码：0
- 日志路径：/workspace/investment-system/strategies/1037_optimal_investment_with_insurable_backgr/logs/run_20261129_103906.log
- 日志 sha256：219bdb1d00935e745b5475256c12e89197306eef042e84db8af301776ae3e230
- 全样本 n_trades：151
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-29T07:41:05+00:00
PRICE_ADJUSTMENT: Yahoo split-normalized Open/Close with ex-date cash distributions reinvested at the open
STATUS: 已回测 | 待审查
IS: 2011-02-01 through 2019-12-31
OOS: 2020-01-02 through 2025-12-31
OFFICIAL IS: {"cagr": 0.10187440755612953, "ann_vol": 0.12685175477644414, "sharpe": 0.8285355880332741, "sharpe_excess": 0.7914561777641927, "max_drawdown": -0.19104111985664252, "total_return": 1.3723364662904247, "turnover": 9.797283887268799, "n_trades": 75}
BENCHMARK SPY IS: {"cagr": 0.13028137760367398, "ann_vol": 0.14324561926211116, "sharpe": 0.926930249473441, "sharpe_excess": 0.8937794323947461, "max_drawdown": -0.19351847234803543, "total_return": 1.9758686797988694, "turnover": 0.9995002498750625, "n_trades": 1}
OFFICIAL OOS: {"cagr": 0.0837901989743488, "ann_vol": 0.14718636196785895, "sharpe": 0.6203496674091404, "sharpe_excess": 0.44264251964842244, "max_drawdown": -0.261287337942508, "total_return": 0.6185146301391511, "turnover": 9.135033764878088, "n_trades": 76}
BENCHMARK SPY OOS: {"cagr": 0.1503527195688219, "ann_vol": 0.20744531436948355, "sharpe": 0.7793599405270983, "sharpe_excess": 0.6531625108342695, "max_drawdown": -0.33722737548691084, "total_return": 1.3121742991252656, "turnover": 0.0, "n_trades": 0}
OFFICIAL FULL: {"cagr": 0.09457003305504341, "ann_vol": 0.1353737317601577, "sharpe": 0.7354236912316069, "sharpe_excess": 0.6369788798452463, "max_drawdown": -0.2612873379425077, "total_return": 2.8396612783036814, "turnover": 18.93231765214689, "n_trades": 151}
BENCHMARK SPY FULL: {"cagr": 0.13830599288725476, "ann_vol": 0.17193006917973247, "sharpe": 0.8398327115973571, "sharpe_excess": 0.7621635859775994, "max_drawdown": -0.33722737548691095, "total_return": 5.880727079002815, "turnover": 0.9995002498750625, "n_trades": 1}
ROBUSTNESS (IS only, official settings fixed)
risk_aversion=3.0: {"cagr": 0.11403116899229926, "ann_vol": 0.1325266910293073, "sharpe": 0.8814367983848987, "sharpe_excess": 0.8458414926600987, "max_drawdown": -0.193518472348035, "total_return": 1.6158308898621603, "turnover": 6.313688713883705, "n_trades": 43}
risk_aversion=5.0: {"cagr": 0.09753941149779166, "ann_vol": 0.12043992177495719, "sharpe": 0.8333139500166944, "sharpe_excess": 0.7943264478574027, "max_drawdown": -0.17152898395764604, "total_return": 1.2905067854022048, "turnover": 12.754052740310101, "n_trades": 95}
jump_threshold=2.5: {"cagr": 0.10181855789003325, "ann_vol": 0.12668031133198177, "sharpe": 0.8290847425580783, "sharpe_excess": 0.7919546936193588, "max_drawdown": -0.1900416275272765, "total_return": 1.371265933238769, "turnover": 9.789100126806286, "n_trades": 75}
jump_threshold=3.5: {"cagr": 0.10191454064145478, "ann_vol": 0.1269177251696313, "sharpe": 0.8284578894312561, "sharpe_excess": 0.7913967933203238, "max_drawdown": -0.19142669544724467, "total_return": 1.3731060069455245, "turnover": 9.790719940756809, "n_trades": 75}
credit_multiplier=0.0: {"cagr": 0.10424766385040996, "ann_vol": 0.12809810601642044, "sharpe": 0.8385160636648302, "sharpe_excess": 0.8017817377889506, "max_drawdown": -0.19351847234803576, "total_return": 1.4182256969919163, "turnover": 8.599409448319431, "n_trades": 71}
cost_and_slippage_x2.0: {"cagr": 0.10126835960992153, "ann_vol": 0.1268590242233798, "sharpe": 0.8241571641302136, "sharpe_excess": 0.7870818796588928, "max_drawdown": -0.19105423081547712, "total_return": 1.3607425662082138, "turnover": 9.79565993131768, "n_trades": 75}
PARAM_COMBOS_TRIED: 7
RESULTS_JSON: {"strategy": "1037_optimal_investment_with_insurable_backgr", "data_range": {"start": "2011-02-01", "end": "2025-12-31"}, "is": {"cagr": 0.10187440755612953, "ann_vol": 0.12685175477644414, "sharpe": 0.8285355880332741, "sharpe_excess": 0.7914561777641927, "max_drawdown": -0.19104111985664252, "total_return": 1.3723364662904247, "turnover": 9.797283887268799, "n_trades": 75}, "oos": {"cagr": 0.0837901989743488, "ann_vol": 0.14718636196785895, "sharpe": 0.6203496674091404, "sharpe_excess": 0.44264251964842244, "max_drawdown": -0.261287337942508, "total_return": 0.6185146301391511, "turnover": 9.135033764878088, "n_trades": 76}, "full": {"cagr": 0.09457003305504341, "ann_vol": 0.1353737317601577, "sharpe": 0.7354236912316069, "sharpe_excess": 0.6369788798452463, "max_drawdown": -0.2612873379425077, "total_return": 2.8396612783036814, "turnover": 18.93231765214689, "n_trades": 151}, "benchmark": {"name": "SPY_buy_and_hold", "is": {"cagr": 0.13028137760367398, "ann_vol": 0.14324561926211116, "sharpe": 0.926930249473441, "sharpe_excess": 0.8937794323947461, "max_drawdown": -0.19351847234803543, "total_return": 1.9758686797988694, "turnover": 0.9995002498750625, "n_trades": 1}, "oos": {"cagr": 0.1503527195688219, "ann_vol": 0.20744531436948355, "sharpe": 0.7793599405270983, "sharpe_excess": 0.6531625108342695, "max_drawdown": -0.33722737548691084, "total_return": 1.3121742991252656, "turnover": 0.0, "n_trades": 0}, "full": {"cagr": 0.13830599288725476, "ann_vol": 0.17193006917973247, "sharpe": 0.8398327115973571, "sharpe_excess": 0.7621635859775994, "max_drawdown": -0.33722737548691095, "total_return": 5.880727079002815, "turnover": 0.9995002498750625, "n_trades": 1}}}
```
