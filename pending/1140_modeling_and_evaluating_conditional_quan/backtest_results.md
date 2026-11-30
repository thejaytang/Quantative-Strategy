# backtest_results — 1140_modeling_and_evaluating_conditional_quan

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C600；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/1140_modeling_and_evaluating_conditional_quan && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-29 15:43:49 CET；耗时：1s；退出码：0
- 日志路径：/workspace/investment-system/strategies/1140_modeling_and_evaluating_conditional_quan/logs/run_20261129_154349.log
- 日志 sha256：ecc8a7c3ca9777110c6c7203c6548485e34e36da4ee60962429757d6a1587769
- 全样本 n_trades：768
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-29T14:41:31+00:00
PRICE_ADJUSTMENT: Yahoo split-adjusted OHLC, ex-date distributions reinvested at the open
IS: {"cagr": 0.1378643218453599, "ann_vol": 0.1892841378831109, "sharpe": 0.7777178439207265, "sharpe_excess": 0.7555372001580511, "max_drawdown": -0.3747332657025886, "total_return": 3.133591334371859, "turnover": 0.9673024213539738, "n_trades": 528}
BENCHMARK SPY IS: {"cagr": 0.13792275284116973, "ann_vol": 0.1725350174432825, "sharpe": 0.8357042850954857, "sharpe_excess": 0.8114434633504337, "max_drawdown": -0.33722737548691084, "total_return": 3.1359243311503384, "turnover": 0.09096210291387351, "n_trades": 1}
OOS: {"cagr": 0.11273857065484072, "ann_vol": 0.17981435889114294, "sharpe": 0.6839889043531838, "sharpe_excess": 0.5135638057245655, "max_drawdown": -0.24750597449218326, "total_return": 0.7023357201234579, "turnover": 1.1428750377943586, "n_trades": 240}
BENCHMARK SPY OOS: {"cagr": 0.1440071482391181, "ann_vol": 0.17115851724596548, "sharpe": 0.8715827010666336, "sharpe_excess": 0.6925012240201063, "max_drawdown": -0.24492340105042698, "total_return": 0.9542692126189178, "turnover": 0.0, "n_trades": 0}
FULL: {"cagr": 0.12996784918005377, "ann_vol": 0.18636140316065075, "sharpe": 0.7493846644078398, "sharpe_excess": 0.682593504266243, "max_drawdown": -0.3747332657025886, "total_return": 6.036760180894027, "turnover": 1.0220597855768079, "n_trades": 768}
BENCHMARK SPY FULL: {"cagr": 0.13981686585861897, "ann_vol": 0.17208569615860667, "sharpe": 0.8469309352610598, "sharpe_excess": 0.7746426401475758, "max_drawdown": -0.33722737548691084, "total_return": 7.08270958608864, "turnover": 0.06259295799416395, "n_trades": 1}
VaR IS: {"breach_rate": 0.06130371975442398, "mean_pinball_loss_bps": 16.827360708270785}
VaR OOS: {"breach_rate": 0.054183266932270914, "mean_pinball_loss_bps": 18.359889261111594}
ROBUSTNESS (IS only)
  breach_decay=0.96: {"cagr": 0.1358095537196078, "ann_vol": 0.1896690010480461, "sharpe": 0.767011199693877, "sharpe_excess": 0.7448787409263595, "max_drawdown": -0.3770246672965899, "total_return": 3.052306555265753, "turnover": 1.0268094647403112, "n_trades": 528, "breach_rate": 0.06717226435536294, "mean_pinball_loss_bps": 16.38446654607219}
  breach_decay=0.98: {"cagr": 0.13853157284030293, "ann_vol": 0.18914039316442927, "sharpe": 0.7812539767422102, "sharpe_excess": 0.7590575197728067, "max_drawdown": -0.3732573465646718, "total_return": 3.1603042273588287, "turnover": 0.9823233436608803, "n_trades": 528, "breach_rate": 0.0553448898519321, "mean_pinball_loss_bps": 17.061702510112745}
  fixed_standardized_quantile: {"cagr": 0.13299758557493968, "ann_vol": 0.19102014577174248, "sharpe": 0.7499530414028363, "sharpe_excess": 0.7279792388279555, "max_drawdown": -0.3796553508508784, "total_return": 2.9434219095049143, "turnover": 0.6807098397441764, "n_trades": 528, "breach_rate": 0.06229685807150596, "mean_pinball_loss_bps": 14.911464254004866}
  execution_cost_x2: {"cagr": 0.13731401573892366, "ann_vol": 0.1892812198785426, "sharpe": 0.7751701096002199, "sharpe_excess": 0.7529911698178421, "max_drawdown": -0.3747571541919845, "total_return": 3.111677664351949, "turnover": 0.9669603019184108, "n_trades": 528, "breach_rate": 0.06130371975442398, "mean_pinball_loss_bps": 16.827360708270785}
PARAM_COMBOS_TRIED: 5
已回测（待审查）
RESULTS_JSON: {"strategy": "1140_ modeling_and_evaluating_conditional_quan", "data_range": ["2010-01-04", "2025-12-31"], "is": {"cagr": 0.1378643218453599, "ann_vol": 0.1892841378831109, "sharpe": 0.7777178439207265, "sharpe_excess": 0.7555372001580511, "max_drawdown": -0.3747332657025886, "total_return": 3.133591334371859, "turnover": 0.9673024213539738, "n_trades": 528}, "oos": {"cagr": 0.11273857065484072, "ann_vol": 0.17981435889114294, "sharpe": 0.6839889043531838, "sharpe_excess": 0.5135638057245655, "max_drawdown": -0.24750597449218326, "total_return": 0.7023357201234579, "turnover": 1.1428750377943586, "n_trades": 240}, "full": {"cagr": 0.12996784918005377, "ann_vol": 0.18636140316065075, "sharpe": 0.7493846644078398, "sharpe_excess": 0.682593504266243, "max_drawdown": -0.3747332657025886, "total_return": 6.036760180894027, "turnover": 1.0220597855768079, "n_trades": 768}, "benchmark": {"symbol": "SPY", "cagr": 0.13981686585861897, "ann_vol": 0.17208569615860667, "sharpe": 0.8469309352610598, "sharpe_excess": 0.7746426401475758, "max_drawdown": -0.33722737548691084, "total_return": 7.08270958608864, "turnover": 0.06259295799416395, "n_trades": 1}}
```
