# backtest_results — 1087_do_better_volatility_forecasts_lead_to_b

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C547；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/1087_do_better_volatility_forecasts_lead_to_b && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-29 14:45:11 CET；耗时：5s；退出码：0
- 日志路径：/workspace/investment-system/strategies/1087_do_better_volatility_forecasts_lead_to_b/logs/run_20261129_144511.log
- 日志 sha256：e07ee732e3caf961043fbd6c991c6966e66ffeaf50401139ea138232ff48de34
- 全样本 n_trades：4008
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-29T13:29:27+00:00
PRICE_ADJUSTMENT: Yahoo Finance adjusted close for forecasts and BIL; split-adjusted Open/Close for fills and marks; distributions credited separately
IS: {"cagr": 0.08286112130765355, "ann_vol": 0.1504242929119594, "sharpe": 0.6048219190243571, "sharpe_excess": 0.5238664227989291, "max_drawdown": -0.3042094232425707, "total_return": 1.0445892688693599, "turnover": 11.430071863077599, "n_trades": 3252}
BENCHMARK_IS (weekly equal weight): {"cagr": 0.10665990892501731, "ann_vol": 0.17637598746077573, "sharpe": 0.6633105342393238, "sharpe_excess": 0.5942695766256312, "max_drawdown": -0.3680082471894838, "total_return": 1.4855869225908358, "turnover": 0.7701044481170487, "n_trades": 4221}
OOS: {"cagr": 0.08762782891313758, "ann_vol": 0.11254800915872178, "sharpe": 0.8027004169481149, "sharpe_excess": 0.3956978470015316, "max_drawdown": -0.1306255797632737, "total_return": 0.18214594336538226, "turnover": 9.65478035655552, "n_trades": 756}
BENCHMARK_OOS (weekly equal weight): {"cagr": 0.14780971344534644, "ann_vol": 0.13368944561370597, "sharpe": 1.0980584556414026, "sharpe_excess": 0.7549240107426625, "max_drawdown": -0.15584782359731442, "total_return": 0.31602649691906537, "turnover": 0.6986069962031417, "n_trades": 945}
FULL: {"cagr": 0.08372467439583464, "ann_vol": 0.14427238999459494, "sharpe": 0.6298100157511485, "sharpe_excess": 0.5030889322537718, "max_drawdown": -0.3042094232425707, "total_return": 1.4170029100423207, "turnover": 11.10787506760613, "n_trades": 4008}
BENCHMARK_FULL (weekly equal weight): {"cagr": 0.11401701396466168, "ann_vol": 0.1694094261913332, "sharpe": 0.7225198178531993, "sharpe_excess": 0.6145598907678492, "max_drawdown": -0.3680082471894838, "total_return": 2.2710982505250548, "turnover": 0.7571284102064263, "n_trades": 5166}
VOLATILITY_FORECAST_IS: {"mse": 0.012280065716495337, "rank_ic": 0.4856076759061834, "weeks": 469}
VOLATILITY_FORECAST_OOS: {"mse": 0.00800781712754116, "rank_ic": 0.45512820512820507, "weeks": 104}
ROBUSTNESS (IS ONLY)
default: {"cagr": 0.08286112130765355, "ann_vol": 0.1504242929119594, "sharpe": 0.6048219190243571, "sharpe_excess": 0.5238664227989291, "max_drawdown": -0.3042094232425707, "total_return": 1.0445892688693599, "turnover": 11.430071863077599, "n_trades": 3252}
peer_corr_days_189: {"cagr": 0.08410694650037787, "ann_vol": 0.15037236357173023, "sharpe": 0.6126277274092455, "sharpe_excess": 0.5316364587609244, "max_drawdown": -0.3046712816912778, "total_return": 1.0658198417972127, "turnover": 11.42138428576114, "n_trades": 3260, "mse": 0.012024351930849017, "rank_ic": 0.48390191897654583}
peer_corr_days_315: {"cagr": 0.08309214453687463, "ann_vol": 0.15040087186390916, "sharpe": 0.606313748629912, "sharpe_excess": 0.5253450656696482, "max_drawdown": -0.3040654314527623, "total_return": 1.0485115142217336, "turnover": 11.66702244123833, "n_trades": 3310, "mse": 0.012126817941751704, "rank_ic": 0.48347547974413646}
without_peer_features: {"cagr": 0.06777652209193907, "ann_vol": 0.1515857849981373, "sharpe": 0.5087592866319579, "sharpe_excess": 0.4284528614286047, "max_drawdown": -0.30930340099735976, "total_return": 0.8024832525389003, "turnover": 19.315790102018347, "n_trades": 3283, "mse": 0.012208700248948915, "rank_ic": 0.46954513148543003}
higher_slippage: {"cagr": 0.07056846079605106, "ann_vol": 0.15047357399792521, "sharpe": 0.52878431261768, "sharpe_excess": 0.4478801989674115, "max_drawdown": -0.3051652547044934, "total_return": 0.8452700495312451, "turnover": 11.416526878544744, "n_trades": 3252}
PARAM_COMBOS_TRIED: 5
STATUS: 已回测 | pending review
RESULTS_JSON: {"strategy": "1087_ do_better_volatility_forecasts_lead_to_b", "data_range": {"start": "2015-01-02", "end": "2025-12-31"}, "is": {"cagr": 0.08286112130765355, "ann_vol": 0.1504242929119594, "sharpe": 0.6048219190243571, "sharpe_excess": 0.5238664227989291, "max_drawdown": -0.3042094232425707, "total_return": 1.0445892688693599, "turnover": 11.430071863077599, "n_trades": 3252}, "oos": {"cagr": 0.08762782891313758, "ann_vol": 0.11254800915872178, "sharpe": 0.8027004169481149, "sharpe_excess": 0.3956978470015316, "max_drawdown": -0.1306255797632737, "total_return": 0.18214594336538226, "turnover": 9.65478035655552, "n_trades": 756}, "full": {"cagr": 0.08372467439583464, "ann_vol": 0.14427238999459494, "sharpe": 0.6298100157511485, "sharpe_excess": 0.5030889322537718, "max_drawdown": -0.3042094232425707, "total_return": 1.4170029100423207, "turnover": 11.10787506760613, "n_trades": 4008}, "benchmark": {"cagr": 0.11401701396466168, "ann_vol": 0.1694094261913332, "sharpe": 0.7225198178531993, "sharpe_excess": 0.6145598907678492, "max_drawdown": -0.3680082471894838, "total_return": 2.2710982505250548, "turnover": 0.7571284102064263, "n_trades": 5166}}
```
