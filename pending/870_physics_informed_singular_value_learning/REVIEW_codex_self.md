# REVIEW（Codex 自审）— 870_physics_informed_singular_value_learning

- 审查人：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）自审
- 说明：此次入库前审查为作者（Codex）自审，不是独立第三方审查。本会话与原撰写会话分开。
- 审查时间：2026-11-28 04:45:33 CET（Europe/Oslo）
- 结论：PASS
- 复跑：沿用编排器的官方复跑。本会话未重新执行策略。命令 `cd /workspace/codex_runs/quant_burn/review_runs/870_physics_informed_singular_value_learning_self && /workspace/investment-system/strategies/.venv/bin/python strategy.py`。据编排器记录，开始于 2026-11-28 04:41:09 CET（Europe/Oslo），耗时 19 秒，退出码 0，状态为已回测。日志 `/workspace/codex_runs/quant_burn/review_runs/870_physics_informed_singular_value_learning_self/codex_rerun_logs/rerun_20261128_044207.log` 的实算 SHA-256 为 `cbd112603cbbc47d5924af72b15517c7620d5375a2df22accbc5f7bbd1b264e7`，与 `backtest_results.md:8` 一致。该文档第 5–7 行登记原目录的命令与日志路径。两份本地日志字节相同，报告指标一致。

## 数字核对

`backtest_results.md:15–34` 的代码块与官方日志第 1–20 行逐字一致。各期间策略与基准的独立指标行均与 `RESULTS_JSON` 对应字段相同，样本内和样本外成交笔数之和与全样本和文档摘要一致。模拟器更新份额和现金，并按单只 ETF 超过计数阈值的金额变动计一笔。策略在两个期间均有模拟成交。（`strategy.py:246–267`、`strategy.py:281–298`、`strategy.py:317–318`、`strategy.py:418–419`、`backtest_results.md:9`）

```text
IS: {"cagr": 0.08741087564240413, "ann_vol": 0.21635478042793022, "sharpe": 0.49572866395515314, "sharpe_excess": 0.48597913771324214, "max_drawdown": -0.5137242624119256, "total_return": 1.1251942434989912, "turnover": 0.8116528136501513, "n_trades": 1271}
BENCHMARK IS: {"cagr": 0.08508492575637061, "ann_vol": 0.21737696531524064, "sharpe": 0.4844788085890881, "sharpe_excess": 0.47461672766839347, "max_drawdown": -0.5042258097831916, "total_return": 1.0846485250886313, "turnover": 0.255953230139781, "n_trades": 540}
TRACKING_ERROR IS: 0.02245322
OOS: {"cagr": 0.12320350248859868, "ann_vol": 0.19211528835954797, "sharpe": 0.7014947508236281, "sharpe_excess": 0.5970638288363262, "max_drawdown": -0.3604408292979907, "total_return": 1.5285215806159105, "turnover": 0.9084510363386349, "n_trades": 1083}
BENCHMARK OOS: {"cagr": 0.13336334980025866, "ann_vol": 0.1947239879568621, "sharpe": 0.7409558567858137, "sharpe_excess": 0.6379363628165836, "max_drawdown": -0.35179607949500735, "total_return": 1.7170042232458327, "turnover": 0.16927536071961757, "n_trades": 480}
TRACKING_ERROR OOS: 0.02000967
FULL: {"cagr": 0.10409635714872678, "ann_vol": 0.20529220757057084, "sharpe": 0.5854616886685907, "sharpe_excess": 0.5338919384263545, "max_drawdown": -0.5137242624119256, "total_return": 4.3735995076879135, "turnover": 0.8571676591863112, "n_trades": 2354}
BENCHMARK FULL: {"cagr": 0.10752395413253257, "ann_vol": 0.20701415801608067, "sharpe": 0.5972398691742168, "sharpe_excess": 0.5459429887236408, "max_drawdown": -0.5042258097831916, "total_return": 4.663998846648998, "turnover": 0.21519700829510494, "n_trades": 1020}
TRACKING_ERROR FULL: 0.02133972
PARAM_COMBOS_TRIED: 7
```

## 主要问题

1. **中｜标的池受事后选择影响。** 两组 ETF 名单固定，完整历史覆盖是运行前提。README 已披露事后选池、全段历史要求及缺少停牌和退市模拟。样本外结果适用于这组历史标的，对其他同期可选基金的代表性有限。（`config.yaml:3–6`、`strategy.py:84–91`、`strategy.py:134–147`、`README.md:43`）
2. **中｜实物分配沿用供应商的拆股编码。** 缓存把 XLF 在 2016-09-19 的事件列为 `Stock Splits`，同日现金分配字段为零。基金公告披露的是向 XLF 持有人分配 XLRE 份额。模拟器沿用调整后的 XLF 报价，现金分配只读取 `Dividends` 与 `Capital Gains`。若当时持有 XLF，账本没有单列 XLRE 份额、交收或处置，跨事件的风险敞口与净值因此属于近似。本次未量化影响。（`data_cache/yahoo_daily_2006-05-02_2025-01-01_e3e51b5451c8d4a3.csv:54036`、`strategy.py:150–155`、`strategy.py:281–295`、`README.md:26`）[基金招募书补充公告](https://www.sec.gov/Archives/edgar/data/1064641/000119312516719418/R2.htm) · [SEC 归档的除权日记录](https://www.sec.gov/Archives/edgar/data/312070/000095010316018022/dp70426_fwp-961ms.htm)
3. **中｜执行和分配款到账采用简化假设。** 模拟用当日开盘价完成整笔小数份额调仓，买卖同步抵销。固定费率和滑点未体现开盘容量或冲击，现金分配从除息日起统一推迟 30 个交易日转为可用现金，可能早于或晚于实际到账。README 已披露这些假设。（`strategy.py:246–267`、`strategy.py:270–295`、`config.yaml:21–26`、`README.md:25–26`、`README.md:45`）
4. **低｜结果文档的审查文件名和机器标识需统一。** `backtest_results.md:4` 指向 `REVIEW_codex_self.md`，本次交付文件名为 `REVIEW_OUT.md`。配置、README 标题和日志 JSON 中的策略标识在 `870_` 后多一个空格，按目录名做精确匹配时可能漏掉该记录。（`config.yaml:1`、`strategy.py:421–425`、`README.md:1`、`codex_rerun_logs/rerun_20261128_044207.log:20`）

论文第 6.2 节用留出块估计奇异方向上的投影，第 8.5 节用之后持有窗口的跟踪误差训练神经网络并在评估时求解多头权重。这里使用历史滚动窗内按时间排序的投影、保序和谱上限，直接优化当期估计的协方差跟踪目标。README 对固定 ETF 池、月度持有及未复现的训练和比较实验已有明确披露。（`strategy.py:166–223`、`README.md:7–13`、`README.md:44`）[论文第 6.2 节及第 8.5 节](https://arxiv.org/html/2601.07687v4)

## 数据与滞后

- 取数仅使用 Yahoo Finance 免费公开 ETF 日线和公司行动字段。联网路径限定为两个 Yahoo chart 域名的对应路由，使用 yfinance 解析。缓存抓取时间与日志首行一致。代码无 CRSP、WRDS 或 PERMNO 数据依赖，无付费数据接口、加密货币取数、券商 API 或订单提交代码。（`strategy.py:29–115`、`strategy.py:367–387`、`strategy.py:402–426`、`config.yaml:3–6`）[yfinance 数据接口说明](https://ranaroussi.github.io/yfinance/index.html)
- 样本内为 2008-01-02 至 2016 年末，样本外为 2017–2024 年。正式策略与基准各自连续模拟后再分段统计，样本外承接已有仓位、可用现金及分配款状态。对照仅使用样本内日期，代码直接读取正式配置，没有按对照或样本外表现回选参数。样本外是历史时间切分，README 已披露分界参考事后发布的论文。（`config.yaml:8–19`、`strategy.py:341–350`、`strategy.py:373–416`、`README.md:24`、`README.md:36`、`README.md:43`）
- 正式策略与基准均按每笔买入或卖出金额扣 5 个基点费用及 5 个基点滑点。绝对变动金额合计乘费率，从现金扣除，成交参考价为开盘价。BIL 只进入事后超额夏普，首日对齐开盘。（`config.yaml:21–26`、`strategy.py:250–254`、`strategy.py:270–275`、`strategy.py:301–318`、`strategy.py:384–390`、`strategy.py:402–405`、`README.md:25–27`）

## 第二遍：滞后与幸存者偏差

- **成交时序与标签。** 月首交易日开盘调仓。成交索引为 `i`、滞后为 1 时，`iloc` 的右端点为 `i` 且不包含该行，最后一条输入为前一交易日收盘收益。每个投影块的奇异向量只拟合该块之前的历史，投影目标本身也落在成交前同一滚动窗内。未发现成交日收益进入信号或未来标签进入拟合。正式策略和基准均无同日收盘信号在同日收盘成交的路径。（`config.yaml:22`、`strategy.py:166–185`、`strategy.py:226–243`、`strategy.py:288–297`、`strategy.py:374–383`、`strategy.py:402–405`）
- **缺失行情与发布时间。** 取数保留缺失，面板检查必需字段，收益用 `pct_change(fill_method=None)`，没有用前填或后填补出价格。信号不使用财报、宏观数据或需要另设发布时间的外部指标。未来公司行动若对相邻历史复权价施加同一乘数，收益比率中该因子抵消。Yahoo 历史数据快照仍有供应商修订风险。分配款按除息日入应收，推迟后才进入可用现金，到账时间仍按模型近似。（`strategy.py:66–74`、`strategy.py:134–155`、`strategy.py:281–285`、`strategy.py:337–339`、`strategy.py:373–387`、`README.md:34–35`）[Yahoo 复权计算说明](https://help.yahoo.com/kb/SLN28256.html)
- **上市、退市与成分。** 缓存中复制和目标 ETF 自预热首日已有同一组日期的行情。VIG 在预热开始前已成立，BIL 后于预热开始上市，其参考序列只要求在回测报告期内齐备。代码直接读取 ETF 行情，未按今天的指数成分倒推成分股名单。事后固定存续基金并在启动时要求全段有行情，仍无法作为当时能够执行的选池规则。若基金中途退市或行情中断，程序会因缺失终止，缺少退市清算与退出安排。（`config.yaml:3–12`、`strategy.py:84–91`、`strategy.py:127–155`、`strategy.py:328–333`、`README.md:43`）[VIG 基金资料](https://investor.vanguard.com/tools-calculators/etf-fund-comparison-tool?Ticker=vymi%2Cvig) · [BIL 上市资料](https://www.ssga.com/us/en/individual/etfs/state-street-spdr-bloomberg-1-3-month-t-bill-etf-bil)

## 成交数量检查

**PASS。** `simulate` 传给 `rebalance_at_open` 的唯一价格是成交日 `opens[day]`。函数先以该开盘价乘旧份额得到持仓金额，加可用现金得到调仓预算，再按目标权重和摩擦成本求可负担的目标金额。新份额为目标金额除以同一开盘价，成交金额为目标金额与旧持仓开盘金额之差的绝对值。应收款用于换手率分母、成交计数阈值及净值，已到账款项才进入调仓预算。成交日收盘价在更新份额之后才进入日终净值，之后也仅用于计算收益。正式策略和等权基准共用该数量计算路径。（`strategy.py:246–267`、`strategy.py:270–298`、`strategy.py:402–405`）

## 参数敏感性

- 正式参数为滚动窗 252 日、末尾四个各 21 日的校准块、谱混合 0.75、边际相关向单位阵收缩 0.05。组合为多头且权重和为一，每月首个交易日开盘调仓，信号滞后一交易日。初始资金、分配款延迟及费用和滑点见执行配置。（`config.yaml:14–26`、`strategy.py:166–223`、`strategy.py:226–243`）
- 官方日志的六个样本内对照覆盖 210 和 294 日窗、谱混合 0.50、1.00 和 0，以及费用与滑点各自翻倍。窗口对照的年化跟踪误差为约 2.249%–2.251%，接近正式样本内的 2.245%。关闭谱混合时，年化跟踪误差约 2.222%，低于正式值，年化换手也更低（约 72.07% 对 81.17%）。该对照保留边际收缩和白化可行性约束，比较的是投影谱混合的增量。当前样本内数据未显示正式混合权重有跟踪优势。（`codex_rerun_logs/rerun_20261128_044207.log:4–12`、`strategy.py:166–195`、`config.yaml:28–34`）
- 费用和滑点翻倍时，策略样本内 CAGR 由约 8.741% 降至 8.653%。该对照沿用正式成本的基准，跟踪误差体现单边上调成本。正式样本外年化跟踪误差约 2.001%，CAGR 低于目标篮子（约 12.320% 对 13.336%），且换手更高。样本外只有正式规格，无法据此判断谱混合在样本外的增量效果。（`codex_rerun_logs/rerun_20261128_044207.log:9–15`、`strategy.py:389–405`）
- 这些单项扰动下，样本内跟踪误差变化有限。谱方向会随窗口变动，谱上界限制模式放大，固定 ETF 池及两组底层持仓重叠也限制结论的外推。官方对照未覆盖校准块长度和数量、边际收缩、调仓频率、执行延迟、标的池变化或参数交互。本会话仅使用官方日志，未加跑探针，未调参。（`strategy.py:171–195`、`config.yaml:14–34`、`README.md:43–45`）

## 建议

- 将结果作为固定 ETF 池的历史跟踪研究入库，保留事后选池、执行与公司行动限制。后续扩展时，用当时可知的基金名录及上市、停牌和退市规则建立标的池，按公告记录实物分配与实际付款日。
- 比较谱混合的增量时，事先固定样本内选择规则和样本外评估方案。成本压力对照应写明基准所用费率，并同步统一策略标识与审查文件引用。
