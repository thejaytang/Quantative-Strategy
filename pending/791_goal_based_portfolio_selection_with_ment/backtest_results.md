# backtest_results — 791_goal_based_portfolio_selection_with_ment

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C325；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/791_goal_based_portfolio_selection_with_ment && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-27 19:59:43 CET；耗时：7s；退出码：0
- 日志路径：/workspace/investment-system/strategies/791_goal_based_portfolio_selection_with_ment/logs/run_20261127_195943.log
- 日志 sha256：5c77e588046bc4d4c4cf706c313cfac4f30343c5ef4cb0f98972aef6e1545c68
- 全样本 n_trades：300
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
/workspace/investment-system/strategies/791_goal_based_portfolio_selection_with_ment/strategy.py:53: Pandas4Warning: The 'float_precision' argument is deprecated. Use the default float precision instead.
  frame = pd.read_csv(
DATA_FETCHED_AT: 2026-11-27T18:58:32+00:00
PRICE_ADJUSTMENT: yfinance auto_adjust=False, split-adjusted open/close; explicit ex-date distributions credited at close
已回测，确有交易，待审查
IS: {"cagr": 0.0264149619944416, "ann_vol": 0.023486067078782515, "sharpe": 1.1218995428656346, "sharpe_excess": 1.0933469348805909, "max_drawdown": -0.038067329561702445, "total_return": 0.16896914284617637, "turnover": 2.350686523638946, "n_trades": 123}
OOS: {"cagr": 0.029299488614628055, "ann_vol": 0.102908278195058, "sharpe": 0.33217164379358527, "sharpe_excess": 0.09616849465615304, "max_drawdown": -0.22630399301526116, "total_return": 0.25917244613844415, "turnover": 2.624092161059608, "n_trades": 177}
FULL: {"cagr": 0.028061920359577996, "ann_vol": 0.07928019513160849, "sharpe": 0.3888075960633116, "sharpe_excess": 0.20956570784650563, "max_drawdown": -0.2263039930152625, "total_return": 0.47193373505797376, "turnover": 2.5068850284267166, "n_trades": 300}
BENCHMARK: {"cagr": 0.09779236642521227, "ann_vol": 0.10192486674017381, "sharpe": 0.9666137671077275, "sharpe_excess": 0.8267063324114149, "max_drawdown": -0.21408501418369053, "total_return": 2.681260374594805, "turnover": 0.26684986705618774, "n_trades": 336}
GOAL_DIAGNOSTICS: {"near": {"due": 7, "met": 1, "mean_gap": 0.016162123756519802}, "far": {"due": 6, "met": 5, "mean_gap": 0.0042731850734241406}, "transfer_to_near": 19, "transfer_to_far": 2}
ROBUSTNESS (IS only, official configuration fixed)
  far_to_near_penalty=0.25: {"cagr": 0.028498966670219783, "ann_vol": 0.02398649428824713, "sharpe": 1.1835584005352728, "sharpe_excess": 1.1550211273446287, "max_drawdown": -0.03785602889224682, "total_return": 0.18325370808453445, "turnover": 2.4020141009712863, "n_trades": 123}
  far_to_near_penalty=0.35: {"cagr": 0.026393425947552007, "ann_vol": 0.02493980276892927, "sharpe": 1.0570756033117135, "sharpe_excess": 1.0303892603707796, "max_drawdown": -0.03806726529278304, "total_return": 0.16882227996842913, "turnover": 2.4492078727960593, "n_trades": 123}
  near_to_far_penalty=0.075: {"cagr": 0.026244898377747683, "ann_vol": 0.023617822681354497, "sharpe": 1.108755623228126, "sharpe_excess": 1.0810244225395391, "max_drawdown": -0.038067329561702445, "total_return": 0.16780982980464976, "turnover": 2.803316016105201, "n_trades": 135}
  near_to_far_penalty=0.125: {"cagr": 0.0264149619944416, "ann_vol": 0.023486067078782515, "sharpe": 1.1218995428656346, "sharpe_excess": 1.0933469348805909, "max_drawdown": -0.038067329561702445, "total_return": 0.16896914284617637, "turnover": 2.350686523638946, "n_trades": 123}
  cost_and_slippage_x2: {"cagr": 0.024957884049821022, "ann_vol": 0.023819641241315415, "sharpe": 1.0468741559285375, "sharpe_excess": 1.0181094038491387, "max_drawdown": -0.03926117521417505, "total_return": 0.15906734358406172, "turnover": 2.233532622819154, "n_trades": 121}
PARAM_COMBOS_TRIED: 6
RESULTS_JSON: {"strategy": "791_ goal_based_portfolio_selection_with_ment", "data_range": ["2012-01-03", "2025-12-31"], "is": {"cagr": 0.0264149619944416, "ann_vol": 0.023486067078782515, "sharpe": 1.1218995428656346, "sharpe_excess": 1.0933469348805909, "max_drawdown": -0.038067329561702445, "total_return": 0.16896914284617637, "turnover": 2.350686523638946, "n_trades": 123}, "oos": {"cagr": 0.029299488614628055, "ann_vol": 0.102908278195058, "sharpe": 0.33217164379358527, "sharpe_excess": 0.09616849465615304, "max_drawdown": -0.22630399301526116, "total_return": 0.25917244613844415, "turnover": 2.624092161059608, "n_trades": 177}, "full": {"cagr": 0.028061920359577996, "ann_vol": 0.07928019513160849, "sharpe": 0.3888075960633116, "sharpe_excess": 0.20956570784650563, "max_drawdown": -0.2263039930152625, "total_return": 0.47193373505797376, "turnover": 2.5068850284267166, "n_trades": 300}, "benchmark": {"cagr": 0.09779236642521227, "ann_vol": 0.10192486674017381, "sharpe": 0.9666137671077275, "sharpe_excess": 0.8267063324114149, "max_drawdown": -0.21408501418369053, "total_return": 2.681260374594805, "turnover": 0.26684986705618774, "n_trades": 336}}
```
