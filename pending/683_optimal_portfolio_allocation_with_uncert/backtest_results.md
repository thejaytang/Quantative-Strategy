# backtest_results — 683_optimal_portfolio_allocation_with_uncert

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C255；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/683_optimal_portfolio_allocation_with_uncert && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-27 19:10:28 CET；耗时：2s；退出码：0
- 日志路径：/workspace/investment-system/strategies/683_optimal_portfolio_allocation_with_uncert/logs/run_20261127_191028.log
- 日志 sha256：0f019a5b779123e3cf94fd432eff17ad9e2d7d27332a3812aa26ce5179d978ea
- 全样本 n_trades：656
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-27T18:06:33.284892+00:00
PRICE_ADJUSTMENT: yfinance auto_adjust=False; split-adjusted OHLC; explicit ex-date distributions
ROBUSTNESS (IS ONLY)
wishart_df=8 {"cagr": 0.04650464406721122, "ann_vol": 0.10942560048750459, "sharpe": 0.4702616201068226, "sharpe_excess": 0.40330774848777196, "max_drawdown": -0.19556737760063825, "total_return": 0.9753650772837164, "turnover": 3.850010277902149, "n_trades": 558}
wishart_df=12 {"cagr": 0.04634693384734723, "ann_vol": 0.10998646019447861, "sharpe": 0.46705336772186934, "sharpe_excess": 0.4004409033650351, "max_drawdown": -0.19648154316233535, "total_return": 0.9709114886763393, "turnover": 3.8680295904760733, "n_trades": 557}
risk_aversion=5 {"cagr": 0.04293662429083689, "ann_vol": 0.11717496644136807, "sharpe": 0.4175054289505525, "sharpe_excess": 0.35500470447915305, "max_drawdown": -0.2084851144926646, "total_return": 0.8768694577741094, "turnover": 4.358790656014986, "n_trades": 532}
risk_aversion=7 {"cagr": 0.04777058074693663, "ann_vol": 0.10350758444624195, "sharpe": 0.502739021131934, "sharpe_excess": 0.4319483654584858, "max_drawdown": -0.1821967766007736, "total_return": 1.0114557092389003, "turnover": 3.5318337288396537, "n_trades": 573}
mean_variance_limit {"cagr": 0.045917333553225026, "ann_vol": 0.11111117082377348, "sharpe": 0.4597502411543708, "sharpe_excess": 0.3938126291924265, "max_drawdown": -0.19844544336277747, "total_return": 0.9588274606009304, "turnover": 3.9054105355312005, "n_trades": 548}
higher_cost {"cagr": 0.044388893305055355, "ann_vol": 0.10975342864326874, "sharpe": 0.45074305895687006, "sharpe_excess": 0.3840039667141678, "max_drawdown": -0.19827781718409643, "total_return": 0.9163929659128098, "turnover": 3.860127110129421, "n_trades": 557}
IS {"cagr": 0.04641203874660671, "ann_vol": 0.109762954626388, "sharpe": 0.46834726969510826, "sharpe_excess": 0.4015992192622109, "max_drawdown": -0.19610317225415375, "total_return": 0.972748853025853, "turnover": 3.861443774066276, "n_trades": 557}
OOS {"cagr": 0.2827968931576801, "ann_vol": 0.16261864281896876, "sharpe": 1.6138552217843847, "sharpe_excess": 1.3499471588711225, "max_drawdown": -0.1494860228095144, "total_return": 1.0191091071651166, "turnover": 3.3457954943539363, "n_trades": 99}
FULL {"cagr": 0.08075035494962512, "ann_vol": 0.11978488552778949, "sharpe": 0.7084562293187833, "sharpe_excess": 0.6002600852411494, "max_drawdown": -0.19610317225415375, "total_return": 2.983195175294039, "turnover": 3.7796988628342865, "n_trades": 656}
BENCHMARK {"name": "same_universe_equal_weight_monthly", "is": {"cagr": 0.0857702650764971, "ann_vol": 0.11762325695253413, "sharpe": 0.7586169473572159, "sharpe_excess": 0.6957405902198547, "max_drawdown": -0.2497647318344508, "total_return": 2.4294008792765434, "turnover": 0.4047751133825633, "n_trades": 900}, "oos": {"cagr": 0.1427655909885317, "ann_vol": 0.12243273194234786, "sharpe": 1.151345617978191, "sharpe_excess": 0.8003329091550386, "max_drawdown": -0.10372298426397475, "total_return": 0.4572094316877906, "turnover": 0.2936895076414727, "n_trades": 170}, "full": {"cagr": 0.09461229139685323, "ann_vol": 0.11839076533699426, "sharpe": 0.822968686043925, "sharpe_excess": 0.7128856376018532, "max_drawdown": -0.2497647318344508, "total_return": 3.9973553063201877, "turnover": 0.38716488692059764, "n_trades": 1070}}
PARAM_COMBOS_TRIED: 7
RESULTS_JSON: {"strategy": "683_optimal_portfolio_allocation_with_uncert", "data_range": {"start": "2009-01-02", "end": "2026-10-30", "warmup_start": "2007-06-01"}, "is": {"cagr": 0.04641203874660671, "ann_vol": 0.109762954626388, "sharpe": 0.46834726969510826, "sharpe_excess": 0.4015992192622109, "max_drawdown": -0.19610317225415375, "total_return": 0.972748853025853, "turnover": 3.861443774066276, "n_trades": 557}, "oos": {"cagr": 0.2827968931576801, "ann_vol": 0.16261864281896876, "sharpe": 1.6138552217843847, "sharpe_excess": 1.3499471588711225, "max_drawdown": -0.1494860228095144, "total_return": 1.0191091071651166, "turnover": 3.3457954943539363, "n_trades": 99}, "full": {"cagr": 0.08075035494962512, "ann_vol": 0.11978488552778949, "sharpe": 0.7084562293187833, "sharpe_excess": 0.6002600852411494, "max_drawdown": -0.19610317225415375, "total_return": 2.983195175294039, "turnover": 3.7796988628342865, "n_trades": 656}, "benchmark": {"name": "same_universe_equal_weight_monthly", "is": {"cagr": 0.0857702650764971, "ann_vol": 0.11762325695253413, "sharpe": 0.7586169473572159, "sharpe_excess": 0.6957405902198547, "max_drawdown": -0.2497647318344508, "total_return": 2.4294008792765434, "turnover": 0.4047751133825633, "n_trades": 900}, "oos": {"cagr": 0.1427655909885317, "ann_vol": 0.12243273194234786, "sharpe": 1.151345617978191, "sharpe_excess": 0.8003329091550386, "max_drawdown": -0.10372298426397475, "total_return": 0.4572094316877906, "turnover": 0.2936895076414727, "n_trades": 170}, "full": {"cagr": 0.09461229139685323, "ann_vol": 0.11839076533699426, "sharpe": 0.822968686043925, "sharpe_excess": 0.7128856376018532, "max_drawdown": -0.2497647318344508, "total_return": 3.9973553063201877, "turnover": 0.38716488692059764, "n_trades": 1070}}}
```
