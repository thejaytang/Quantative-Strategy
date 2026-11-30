# REVIEW（Codex 自审）— 824_optimizing_portfolio_performance_through

- 审查人：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）自审
- 说明：此次入库前审查为作者（Codex）自审，不是独立第三方审查。本会话未编写此策略副本。
- 审查时间：2026-11-28 03:55:21 CET（Europe/Oslo）
- 结论：PASS
- 复跑：编排器执行 `cd /workspace/codex_runs/quant_burn/review_runs/824_optimizing_portfolio_performance_through_self && /workspace/investment-system/strategies/.venv/bin/python strategy.py`，于 2026-11-28 03:51:56 CET（Europe/Oslo）开始，耗时 6 秒，退出码 0。本会话复用该正式复跑日志，未再次运行策略。日志为 `/workspace/codex_runs/quant_burn/review_runs/824_optimizing_portfolio_performance_through_self/codex_rerun_logs/rerun_20261128_035211.log`，重算 sha256 为 `b5645a6587b8cb1f2cf8d28441deaed98e9fb97d8aa74864056b441e0fce3434`，与 `backtest_results.md:8` 一致。结果页内嵌日志、本副本的 `logs/run_20261128_035156.log` 与复跑日志逐字节一致。结果页第 5–7 行记录原运行目录及日志路径，退出码和耗时与编排器记录一致。

## 数字核对

```text
DATA_FETCHED_AT: 2026-11-28T02:50:16+00:00
PRICE_ADJUSTMENT: yfinance split-adjusted OHLC plus ex-date open distribution reinvestment
ROBUSTNESS (in-sample only)
  lookback_sessions=210 {"cagr": 0.049973124190962004, "ann_vol": 0.08189665392057052, "sharpe": 0.6364731656057468, "sharpe_excess": 0.5852283334592547, "max_drawdown": -0.15350632585141877, "total_return": 0.6272177223563993, "turnover": 4.704806441183027, "n_trades": 605}
  lookback_sessions=294 {"cagr": 0.04603753341175132, "ann_vol": 0.08179076893972739, "sharpe": 0.5912810132857741, "sharpe_excess": 0.540317510695784, "max_drawdown": -0.1558419561393155, "total_return": 0.5673370699595806, "turnover": 3.8915630948013886, "n_trades": 583}
  clusters=2 {"cagr": 0.05658891168137248, "ann_vol": 0.08129110600485823, "sharpe": 0.7179369119325517, "sharpe_excess": 0.6661358833344916, "max_drawdown": -0.18903434312250889, "total_return": 0.7325310466916228, "turnover": 4.820563190768134, "n_trades": 527}
  clusters=4 {"cagr": 0.03230269348970727, "ann_vol": 0.08169287812683752, "sharpe": 0.4300949858810713, "sharpe_excess": 0.3790891106152868, "max_drawdown": -0.19338536399420148, "total_return": 0.3735720510187466, "turnover": 3.2992289354168216, "n_trades": 690}
  commission_and_slippage_x2 {"cagr": 0.052178356999744935, "ann_vol": 0.0820245556991531, "sharpe": 0.6612089703090409, "sharpe_excess": 0.610101400766013, "max_drawdown": -0.16828213997163544, "total_return": 0.6616632601586858, "turnover": 4.154501679212486, "n_trades": 605}
STRATEGY
  IS {"cagr": 0.054367580183999564, "ann_vol": 0.08200758556206968, "sharpe": 0.6866789093970613, "sharpe_excess": 0.6355356286042672, "max_drawdown": -0.1657231882592144, "total_return": 0.69650632877524, "turnover": 4.156717551610312, "n_trades": 605}
  OOS {"cagr": 0.06555545688222075, "ann_vol": 0.1210967951914011, "sharpe": 0.5853342683321213, "sharpe_excess": 0.3693716314011761, "max_drawdown": -0.27027662177737677, "total_return": 0.46223989867457616, "turnover": 4.893421666059151, "n_trades": 361}
  FULL {"cagr": 0.05854642490767681, "ann_vol": 0.09847720087049774, "sharpe": 0.6272793855872567, "sharpe_excess": 0.5012550429762338, "max_drawdown": -0.2702766217773769, "total_return": 1.4806992422890923, "turnover": 4.432798516965393, "n_trades": 966}
BENCHMARK monthly equal weight
  IS {"cagr": 0.06685547614393017, "ann_vol": 0.0880353784746443, "sharpe": 0.7792243507935162, "sharpe_excess": 0.731231856876681, "max_drawdown": -0.14025641628393637, "total_return": 0.9081380300370103, "turnover": 0.41814131311844704, "n_trades": 1200}
  OOS {"cagr": 0.07100635220846363, "ann_vol": 0.12147058853504089, "sharpe": 0.6257574640431416, "sharpe_excess": 0.41040307386320435, "max_drawdown": -0.22175541650293606, "total_return": 0.5075766086630784, "turnover": 0.3230026938665116, "n_trades": 720}
  FULL {"cagr": 0.06840913503418267, "ann_vol": 0.10184474223016016, "sharpe": 0.7008403033139258, "sharpe_excess": 0.5787918487211309, "max_drawdown": -0.22175541650293606, "total_return": 1.876664260184259, "turnover": 0.38248797369699605, "n_trades": 1920}
PARAM_COMBOS_TRIED: 6
```

`backtest_results.md:15–32` 与复跑日志第 1–18 行逐字节一致。策略及等权基准的 IS、OOS、FULL 各行均与末行 `RESULTS_JSON` 一致，实际绩效范围为 2010-01-04 至 2025-12-31。策略样本内 605 笔、样本外 361 笔，共 966 笔，符合 `backtest_results.md:9`。每笔按当次调仓中超过阈值的 ETF 买入或卖出计数，并从成交日开盘起改变组合持仓和现金（`strategy.py:165–181,204–210,238–239,312–315`）。

## 主要问题

1. **中｜资产池事后固定，结果依赖存续基金。** 配置直接指定一路存续的 ETF，缺少当时可复现的筛选规则和清盘处理。同池基准允许比较这组基金的配置方法，无法量化选池造成的偏差（`config.yaml:2–4`、`strategy.py:64–72,262–269,291–295,309–311`、`README.md:44`）。
2. **中｜除权现金和开盘成交假设偏理想化。** 回测用除权日开盘价立即再投资，调仓时允许开盘卖出款立即支持买入，并允许碎股。除权信息来自事后快照，缺少公告时点和实付日校验。固定费率未建模开盘深度、冲击、部分成交、结算与税费（`strategy.py:74–90,108–119,165–178`、`README.md:46–47`）。
3. **中｜历史样本外未显示相对等权基准的优势。** 样本外策略 CAGR 约 6.56%，基准约 7.10%。超额夏普约 0.369 对 0.410，最大回撤约 −27.03% 对 −22.18%。分界为回顾性设定，权益曲线跨界延续，代码只在样本内运行变体，未见按样本外指标选择参数的路径（`codex_rerun_logs/rerun_20261128_035211.log:9–16`、`strategy.py:243–249,299–322`、`README.md:23,39,45`）。
4. **低｜缓存与拟合边界有潜在故障。** 首尾覆盖检查只在下载分支执行，读取缓存后未重查日期边界，绩效循环也未按配置结束日截断。若全体基金共同缺一日，按价格表换月和计数可能误定信号或成交日。另有零波动窗口直接除以标准差并使 K-Means 拒绝非有限输入的风险。随附快照覆盖配置首末区间，正式运行正常退出（`strategy.py:64–72,80–91,95–106,145–155,184–201,291–309`、`README.md:47`）。
5. **低｜结果页的审查文件名需要对齐归档。** `backtest_results.md:4` 指向 `REVIEW_codex_self.md`，本任务指定文件名为 `REVIEW_OUT.md`。

## 数据与滞后

- 唯一行情来源为 Yahoo Finance 公开免费日线及公司行动，经 `yfinance` 获取，缓存命中时读本地 CSV。代码未访问 CRSP、WRDS、PERMNO、付费数据、加密货币行情或券商接口。成交均由组合模拟计算，代码无委托发送路径。BIL 只用于事后计算超额夏普（`config.yaml:2–3`、`strategy.py:45–91,165–181,222–239,291–295`）。[yfinance 项目说明](https://github.com/ranaroussi/yfinance)
- 每月第一个交易日收盘生成信号，默认滞后一交易日于开盘成交。每边按成交名义金额扣 2 bps 费用和 3 bps 滑点，买入按现金约束缩量。现金收益设为零，等权基准使用同一执行模型。代码与 README 对这些规则的描述一致（`config.yaml:8,14–16`、`strategy.py:165–181,184–217,270–284,309–311`、`README.md:23–26,36`）。
- 配置将 2010–2019 年划入样本内，2020–2025 年划入回顾性样本外。分界处延续仓位和现金，样本外每期用信号时已发生的收益重新拟合。五个替代规格仅接收分界日前的开盘和收盘行情（`config.yaml:4–7,17–20`、`strategy.py:184–217,243–258,299–311`、`README.md:23,32,39,45`）。
- 论文借鉴关系与 README 相符。论文以十只标普 500 股票分簇，在训练期用 SLSQP 求各簇权重，并在测试期比较和选出表现最好的簇。这里采用固定跨资产 ETF 池、滚动聚类、Ledoit–Wolf 收缩、非负最小二乘与等簇预算。README 披露了这些差异，论文的 Kaggle 链接未进入策略的数据路径（`strategy.py:46–63,123–162,212–217`、`README.md:7–11,48`）。[Park 论文原文](https://arxiv.org/html/2501.12074v2)

## 第二遍：滞后与幸存者偏差

- 重新从原始行情到持仓追踪执行时点。月首索引取相邻日期的月份变化，K-Means 标签及权重仅源自截至信号日收盘的窗口，最后一行差分对应当天收盘。主入口约束滞后至少一交易日，信号排入后续开盘。缺失开收盘价会报错，价格未前填或后填。零填充仅用于资本利得分配项。开盘指数只读取此前收盘指数、前收盘、当日开盘和当日除权分配，未发现同日收盘信号同收盘成交、未来收益标签或成交日收盘泄漏（`strategy.py:64–72,95–120,145–162,184–217,281–282`）。
- 收盘信号与下一交易日开盘之间有时间缓冲，模型无财报、宏观数据或成分公告输入。供应商历史快照仅标记下载时间，未保留分配金额的公告时间、修订历史或支付时点。开盘估值依赖除权分配在当时已可知的假设，现有材料无法逐笔确认这一点。拆分调整价在相邻比率中抵消同一历史区段的共同缩放，代码未用全期的 `Adj Close`（`strategy.py:58–62,74–90,101–119,195,216,291–295`、`README.md:37–38,47`）。
- 发行方记录表明配置中的 ETF 及 BIL 均早于预热期成立。缓存 2008-01-02 至 2025-12-31 的现有日期上，各标的都有开、收盘记录，未见成立前回填或样本期内的清盘缺口。代码未读取指数成分名单，SPY 等直接按基金价格回测。事后固定选中的存续标的无法凭当时数据重建，完整报价要求也未提供清盘或换标规则。幸存者偏差限制了结果向其他资产池推广（`config.yaml:2–7`、`strategy.py:64–72,95–106,262–269,291–295`、`README.md:44`）。[State Street SPY](https://www.ssga.com/us/en/individual/etfs/state-street-spdr-sp-500-etf-trust-spy)、[GLD](https://www.ssga.com/us/en/institutional/etfs/spdr-gold-shares-gld)、[BIL](https://www.ssga.com/us/en/individual/etfs/state-street-spdr-bloomberg-1-3-month-t-bill-etf-bil)、[iShares 基金列表](https://www.ishares.com/us/products/etf-investments)、[Invesco DBC](https://www.invesco.com/us/en/financial-products/etfs/invesco-db-commodity-index-tracking-fund.html)、[Vanguard VNQ](https://investor.vanguard.com/investment-products/list/etfs?lang=en)

## 成交数量检查

**通过。** 到成交日开盘时，`rebalance_at_open` 以原持仓乘当日开盘总回报指数并加上现金，按滞后权重算目标名义额，求买卖差额，再按扣费后的可用现金缩减买量。持仓单位由成交后各标的名义额除以同一开盘指数得到。该开盘指数使用前一交易日的收盘指数和收盘价、当日开盘价及当日除权分配。成交日收盘在调仓完成后才用于盯市，未流入成交名义额、数量或剩余持仓计算。以开盘价定量并按开盘价模拟成交仍是执行假设（`strategy.py:108–119,165–181,201–217`、`README.md:25,36,46`）。

## 参数敏感性

主规格为每月调仓、滞后 1 个交易日、252 个交易日窗口、3 簇等预算，随机种子 384，K-Means 重启 20 次，每边费用与滑点合计 5 bps。资产池、簇间配比和簇内收缩估计也会影响结果。正式日志已包含五个逐项样本内变体，未补跑或根据样本外表现选择参数（`config.yaml:2,8–20`、`strategy.py:123–162,252–258,299–310`）。

主规格样本内夏普约 0.687。210 和 294 日窗口分别为 0.636 和 0.591，两者均低于主规格。2 簇和 4 簇分别为 0.718 和 0.430，且两者回撤均较主规格更深，簇数是已测范围内影响较大的参数。双倍成本下夏普约 0.661，CAGR 从约 5.44% 降至 5.22%。这些单项变体均未超过同口径等权基准的样本内夏普 0.779。测试未覆盖窗口与簇数的交互、随机种子、换仓频率、成交滞后或资产池变化，结论限于所列样本内检验（复跑日志第 3–17 行）。

## 建议

- 入库说明保留固定基金池、回顾性样本外及相对等权基准的结果。归档时将结果页的审查文件名与实际产物对齐。
- 若继续评估资产池选择，使用带时间戳的基金纳入规则、成立和清盘记录，核对除权公告与支付日。数据处理优先补齐缓存日期边界、独立交易日历与零波动窗口检查。执行评估可按实际可用现金和开盘报价进一步建模。
