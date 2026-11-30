# backtest_results — 740_the_sherman_morrison_markowitz_portfolio

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C293；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/740_the_sherman_morrison_markowitz_portfolio && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-27 19:31:15 CET；耗时：0s；退出码：0
- 日志路径：/workspace/investment-system/strategies/740_the_sherman_morrison_markowitz_portfolio/logs/run_20261127_193115.log
- 日志 sha256：e88fbb5e0b3c87ba5ed12e28fb08619510fd45515de833dd1a54732684adaa53
- 全样本 n_trades：1338
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-27T18:27:40+00:00
PRICE_ADJUSTMENT: yfinance split-adjusted OHLC; distributions reinvested at ex-date open
ROBUSTNESS (IS ONLY)
IS default: {"cagr": 0.12586919901790927, "ann_vol": 0.12616035288256858, "sharpe": 1.003133169721792, "sharpe_excess": 0.9990104102436067, "max_drawdown": -0.16109194845928698, "total_return": 1.9912643343225698, "turnover": 7.015222185340659, "n_trades": 699}
IS lookback_sessions=168: {"cagr": 0.09475052314868915, "ann_vol": 0.13900634752799731, "sharpe": 0.7209935039187163, "sharpe_excess": 0.7165403361374353, "max_drawdown": -0.2339252297286235, "total_return": 1.3086240620843061, "turnover": 7.824859456383348, "n_trades": 716}
IS lookback_sessions=210: {"cagr": 0.11692879829307201, "ann_vol": 0.12782359182192027, "sharpe": 0.9293355875812926, "sharpe_excess": 0.9252191600514037, "max_drawdown": -0.15927722656550625, "total_return": 1.778782888017445, "turnover": 6.825978185565848, "n_trades": 701}
IS centered_markowitz: {"cagr": 0.12972518206494232, "ann_vol": 0.13146929212262376, "sharpe": 0.9938653243106272, "sharpe_excess": 0.9899065756652903, "max_drawdown": -0.16851254269539373, "total_return": 2.087294566130208, "turnover": 7.119035770612208, "n_trades": 604}
IS friction_multiplier=2.0: {"cagr": 0.1219248047086694, "ann_vol": 0.12612761153926239, "sharpe": 0.9755239089756504, "sharpe_excess": 0.9714327873890237, "max_drawdown": -0.16180930727392384, "total_return": 1.8957972380375168, "turnover": 7.011593893933256, "n_trades": 699}
LOOK_AHEAD_CHECK: month-end close, lagged open fills, labels ending by signal close, ETF bars and ex-date actions only, split-adjusted ratios, exact IS prefix match
PARAM_COMBOS_TRIED: 5
STRATEGY IS: {"cagr": 0.12586919901790927, "ann_vol": 0.12616035288256858, "sharpe": 1.003133169721792, "sharpe_excess": 0.9990104102436067, "max_drawdown": -0.16109194845928698, "total_return": 1.9912643343225698, "turnover": 7.015222185340659, "n_trades": 699}
BENCHMARK SPY IS: {"cagr": 0.11812884701187731, "ann_vol": 0.19933301786672325, "sharpe": 0.6597006590186227, "sharpe_excess": 0.6555850343665559, "max_drawdown": -0.4084127047614994, "total_return": 1.8064982536574266, "turnover": 0.1081468711758333, "n_trades": 1}
STRATEGY OOS: {"cagr": 0.08989825022743281, "ann_vol": 0.17627176059868513, "sharpe": 0.5769596552830958, "sharpe_excess": 0.4390092847806605, "max_drawdown": -0.3221812135266744, "total_return": 0.98767720846014, "turnover": 8.640569863561696, "n_trades": 639}
BENCHMARK SPY OOS: {"cagr": 0.14249796920326396, "ann_vol": 0.19456235969308922, "sharpe": 0.7824068872843446, "sharpe_excess": 0.6574714726221601, "max_drawdown": -0.33722737548690984, "total_return": 1.8953133239048023, "turnover": 0.0, "n_trades": 0}
STRATEGY FULL: {"cagr": 0.10905628209984619, "ann_vol": 0.1514395010912395, "sharpe": 0.759638081310839, "sharpe_excess": 0.6833994558969566, "max_drawdown": -0.32218121352667484, "total_return": 4.945667941812639, "turnover": 7.76834987679285, "n_trades": 1338}
BENCHMARK SPY FULL: {"cagr": 0.12935531656680288, "ann_vol": 0.19711525832726137, "sharpe": 0.715846057700553, "sharpe_excess": 0.6564628800554595, "max_drawdown": -0.4084127047614994, "total_return": 7.125691787329888, "turnover": 0.05803549837984234, "n_trades": 1}
RESULTS_JSON: {"strategy": "740_ the_sherman_morrison_markowitz_portfolio", "data_range": {"start": "2008-10-01", "end": "2025-12-31"}, "is": {"cagr": 0.12586919901790927, "ann_vol": 0.12616035288256858, "sharpe": 1.003133169721792, "sharpe_excess": 0.9990104102436067, "max_drawdown": -0.16109194845928698, "total_return": 1.9912643343225698, "turnover": 7.015222185340659, "n_trades": 699}, "oos": {"cagr": 0.08989825022743281, "ann_vol": 0.17627176059868513, "sharpe": 0.5769596552830958, "sharpe_excess": 0.4390092847806605, "max_drawdown": -0.3221812135266744, "total_return": 0.98767720846014, "turnover": 8.640569863561696, "n_trades": 639}, "full": {"cagr": 0.10905628209984619, "ann_vol": 0.1514395010912395, "sharpe": 0.759638081310839, "sharpe_excess": 0.6833994558969566, "max_drawdown": -0.32218121352667484, "total_return": 4.945667941812639, "turnover": 7.76834987679285, "n_trades": 1338}, "benchmark": {"ticker": "SPY", "is": {"cagr": 0.11812884701187731, "ann_vol": 0.19933301786672325, "sharpe": 0.6597006590186227, "sharpe_excess": 0.6555850343665559, "max_drawdown": -0.4084127047614994, "total_return": 1.8064982536574266, "turnover": 0.1081468711758333, "n_trades": 1}, "oos": {"cagr": 0.14249796920326396, "ann_vol": 0.19456235969308922, "sharpe": 0.7824068872843446, "sharpe_excess": 0.6574714726221601, "max_drawdown": -0.33722737548690984, "total_return": 1.8953133239048023, "turnover": 0.0, "n_trades": 0}, "full": {"cagr": 0.12935531656680288, "ann_vol": 0.19711525832726137, "sharpe": 0.715846057700553, "sharpe_excess": 0.6564628800554595, "max_drawdown": -0.4084127047614994, "total_return": 7.125691787329888, "turnover": 0.05803549837984234, "n_trades": 1}}}
```
