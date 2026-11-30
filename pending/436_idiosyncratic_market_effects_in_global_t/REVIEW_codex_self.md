# REVIEW（Codex 自审）— 436_idiosyncratic_market_effects_in_global_t

- 审查人：Codex（codex exec, model_reasoning_effort=high, channel=codex-cli）自审
- 说明：此次入库前审查为作者（Codex）自审，不是独立第三方审查。
- 审查时间：2026-11-27 07:49:45 CET（Europe/Oslo）
- 结论：PASS
- 复跑：编排器于 2026-11-27 07:32:53（Europe/Oslo）执行 `cd /workspace/codex_runs/quant_burn/review_runs/436_idiosyncratic_market_effects_in_global_t_self && /workspace/investment-system/strategies/.venv/bin/python strategy.py`，退出码 0，耗时 19 秒，已回测。日志 `/workspace/codex_runs/quant_burn/review_runs/436_idiosyncratic_market_effects_in_global_t_self/codex_rerun_logs/rerun_20261127_073253.log`，SHA-256 `573bbac81e55010a19a5d1dfc2d6371edbdfc2be9cc5533f9ceecb4820375713`。日志正文与 `backtest_results.md` 的日志区块逐字节一致。结果文件所列开始时间和 21 秒耗时对应首次运行。

## 数字核对

```text
DATA_FETCHED_AT: 2026-11-27T06:21:07+00:00
PRICE_ADJUSTMENT: yfinance auto_adjust total-return close
PARAM_COMBOS_TRIED: 1
PRICE_HISTORY: 2007-06-01 through 2026-06-30
IS: {"cagr": -0.05656823709269487, "ann_vol": 0.05557295958188049, "sharpe": -1.0199378941966162, "sharpe_excess": -1.0756355084520937, "max_drawdown": -0.350610278142627, "total_return": -0.33415234154299545, "turnover": 26.369401500344967, "n_trades": 24640}
OOS: {"cagr": 0.04143223965722598, "ann_vol": 0.07484370971892877, "sharpe": 0.5799646299283016, "sharpe_excess": 0.2333621779101585, "max_drawdown": -0.19868205935659644, "total_return": 0.35438733701360015, "turnover": 27.701804646888284, "n_trades": 26362}
FULL: {"cagr": -0.007123282299260292, "ann_vol": 0.06630341582307754, "sharpe": -0.07461881532941465, "sharpe_excess": -0.299904357251326, "max_drawdown": -0.4723158777587665, "total_return": -0.09818436300567668, "turnover": 27.058096291709518, "n_trades": 51002}
BENCHMARK IS: {"cagr": -0.003804089237083197, "ann_vol": 0.06861887530301754, "sharpe": -0.02123246352717901, "sharpe_excess": -0.06713084515285805, "max_drawdown": -0.12537980582813335, "total_return": -0.026267744484353206, "turnover": 21.74376764502848, "n_trades": 24640}
BENCHMARK OOS: {"cagr": 0.046768778550579704, "ann_vol": 0.08313424892605412, "sharpe": 0.5914945328435932, "sharpe_excess": 0.27937030064886725, "max_drawdown": -0.17250720719267643, "total_return": 0.40711403566067084, "turnover": 17.522491066794792, "n_trades": 26362}
BENCHMARK FULL: {"cagr": 0.02202334355180291, "ann_vol": 0.07647266662619862, "sharpe": 0.32316095229286873, "sharpe_excess": 0.1280628636720267, "max_drawdown": -0.17250720719267598, "total_return": 0.37015232371159024, "turnover": 19.561867069455044, "n_trades": 51002}
```

- 主策略和对照的 IS、OOS、FULL 各项指标均与文件记录及日志末行 `RESULTS_JSON` 一致。主策略 24,640 笔 IS 调仓和 26,362 笔 OOS 调仓合计 51,002 笔，与结果文件摘要一致。
- `strategy.py:197–214` 按每只基金扣除成本后目标敞口与价格漂移后敞口之间的差额计数，阈值为占换仓前净值的 `1e-10`。主策略和对照的计数均为 3,643 个评估交易日乘以 14 只基金，表示每个基金每日都有计入统计的模拟仓位调整。两者的换手金额不同。
- 主策略 OOS 复合年化收益约为 4.14%，超额夏普约为 0.233，均低于共享模型的 4.68% 和 0.279。主策略全样本累计净收益约为 −9.82%。本次结果未复现论文摘要所述的单市场模型表现改善。

## 主要问题

1. **严重度 中｜幸存者偏差与事后选样**（`config.yaml:2–4`、`strategy.py:65–80`、`README.md:18`）。用现今仍可取得完整历史的 14 只基金贯穿全期。README 已披露缺少历史清盘品种与当时的完整候选名单，该局限同样影响 OOS 和共享模型对照。
2. **严重度 中｜OOS 的解释范围**（`strategy.py:18`、`strategy.py:144–166`、`strategy.py:236–240`、`README.md:7`、`README.md:16–17`）。报告的 IS 为回测开发区间，其中每年预测仍由此前数据扩窗拟合。OOS 是冻结拟合曲线后的历史评估。整个评估区间早于论文 2026-11-11 的公开日期。日志中的参数组合数由常量打印，无法据此核对跨运行的研究选择。 [论文提交记录](https://arxiv.org/abs/2611.15646)
3. **严重度 中｜成交规模与成本假设**（`config.yaml:8–10`、`strategy.py:191–213`、`README.md:22–23`、`README.md:28`）。目标权重来自上一交易日，模拟按执行日收盘估值精确达到目标权重，隐含使用该收盘价及净值确定成交规模。成本按单边成交名义金额扣除 2 bp 成本和 3 bp 滑点。README 已披露固定费率局限及借券费、保证金和召回的缺省处理，现金和空头抵押资金均按 BIL 收益建模。
4. **严重度 中｜整日缺失可通过校验**（`strategy.py:65–80`、`strategy.py:192`、`strategy.py:256`）。校验检查区间端点、重复日期及各单元格的价格，未对照交易所日历。在内存中删除一个周中交易日后，校验仍通过。如果所有品种同日缺失，相邻观测行之间的多日收益和执行延迟会按一步处理。复跑日志本身无法确定这个缺陷是否影响所用快照。
5. **严重度 低｜复现口径与文档细节**（`README.md:9–17`、`README.md:23`、`strategy.py:144–182`、`strategy.py:209–214`）。对照论文第 3、4 节及附录，README 列出的主要改动与代码相符，包括基金替代 50 个期货市场、合并回看窗口、冻结 OOS 曲线、100% 总敞口归一化及固定基点成本。README 可明确实际扣费落在扣费后权重所对应的成交差额上，以及 `n_trades` 采用数值阈值。 [论文原文](https://arxiv.org/html/2611.15646v1)

## 数据与滞后

- 当前配置只读取 14 只美国上市基金及现金代理 BIL 的美元日线（`config.yaml:2–7`）。唯一外部行情下载路径为 `yfinance.download`，使用 Yahoo Finance 免费公开行情的日频复权收盘（`strategy.py:21–43`）。当前代码及配置无 CRSP、WRDS、PERMNO、付费行情接口、加密货币数据抓取、券商接口或下单代码。 [yfinance 项目文档](https://github.com/ranaroussi/yfinance#download-market-data-from-yahoo-finances-api)
- 工作副本已有与配置缓存键相符的 `data_cache/prices-20babb5a653d25dd.csv`，覆盖 2007-06-01 至 2026-06-30，下载时间与日志一致。复跑使用的是同一份缓存，所核对的 SHA-256 为 `bc39085a40097fd6b23913bff7f73b7fd041a2a3d0d73860e15be3890603d70b`。复权快照是在样本结束后下载的，未保留逐日历史版本及供应商发布时间。信号由同一品种的日收益计算，事后统一乘到一段历史上的复权因子会在比值中抵消，历史单日修订或更正仍可能影响结果。策略无宏观或财务发布序列。
- `strategy.py:83–103`、`strategy.py:174–182` 的信号只使用截至 t 日收盘的收益与估计值。`strategy.py:192–213` 将目标权重后移一行，t+1 收盘先按旧仓估值，再按滞后目标调仓并扣费。新仓首次承担的收盘到收盘收益截至 t+2。内存测试确认了成交日扣费和再下一日的持仓收益。信号形成与成交不在同一收盘。
- IS 评估为 2012-01-03 至 2018-12-31，OOS 为 2019-01-02 至 2026-06-30。拟合使用 `train_end = start - lag - max(responses)` 后的左闭右开历史切片，最后一项最长标签结束于预测区块首行之前。冻结拟合的最长标签最迟于 2018-12-31 收盘完结。首个 OOS 交易日承接此前持仓和滞后信号，5 日和 21 日预测平滑在切换初期也沿用部分此前预测。OOS 统计按组合收益日期切分，样本外行情仍用于当日特征及仓位波动率更新（`strategy.py:143–182`、`strategy.py:192–213`、`strategy.py:236–240`）。

## 建议

- 校验价格日期与美国交易所交易日历一致，加入整日缺失、训练标签截止与信号成交时点的回归检查。保留行情快照哈希、来源和下载时间，以便后续复核复权数据变化。
- 记录标的筛选及参数试验历史，尽可能用当时可知的候选名单和清盘数据重测。报告中保留共享模型对照，并说明 OOS 的事后设计及跨区间持仓承接。
- 披露执行收盘按目标权重精确调仓的假设，对提前确定成交规模、较高滑点及空头借券成本做敏感性测试。
