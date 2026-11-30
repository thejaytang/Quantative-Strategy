# REVIEW（Codex 自审）— 666_strictly_monotone_mean_variance_preferen

- 审查人：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）自审
- 说明：此次入库前审查为作者（Codex）自审，不是独立第三方审查。
- 审查时间：2026-11-27 19:06:01 CET（Europe/Oslo）
- 结论：PASS
- 复跑：复用编排器提供的官方复跑，本会话未再次运行策略。编排器记录的命令为 `cd /workspace/codex_runs/quant_burn/review_runs/666_strictly_monotone_mean_variance_preferen_self && /workspace/investment-system/strategies/.venv/bin/python strategy.py`，于 2026-11-27 19:02:37 CET（Europe/Oslo）开始，耗时 2 秒，退出码 0，状态为已回测。日志为 `/workspace/codex_runs/quant_burn/review_runs/666_strictly_monotone_mean_variance_preferen_self/codex_rerun_logs/rerun_20261127_190243.log`，实算 SHA-256 为 `dde8fe73add0ba7efaab602a01fd8e82c6765b4d19c01a3cc240f7368b939890`。哈希、开始时间、耗时、退出码及结果数字与 `backtest_results.md:6-10` 一致。`backtest_results.md:5-7` 和日志警告保留原运行路径，所给复跑日志与副本中的 `logs/run_20261127_190237.log` 字节相同。

## 数字核对

`backtest_results.md:15-36` 的日志正文逐字吻合。IS、OOS、FULL 及等权基准的全部指标均与末行 `RESULTS_JSON` 一致，正式样本为 2009-01-02 至 2025-12-31。`backtest_results.md:9` 的 465 笔等于样本内 266 笔与样本外 199 笔之和。代码按每个标的实际发生的模拟调仓金额计数，要求金额超过开盘组合市值的 `1e-8`，并在任一分段零成交时中止（`strategy.py:190-198`、`strategy.py:264-265`、`strategy.py:325-328`）。日志关键行原文如下。

```text
IS: {"cagr": 0.06844581648586368, "ann_vol": 0.12974737488720042, "sharpe": 0.5752680278938229, "sharpe_excess": 0.5703859647037924, "max_drawdown": -0.18876960314594238, "total_return": 0.8131353888314781, "turnover": 5.229233410154753, "n_trades": 266}
BENCHMARK_IS: {"cagr": 0.07692103494893021, "ann_vol": 0.11285709872571818, "sharpe": 0.7131294980746553, "sharpe_excess": 0.7063712910597583, "max_drawdown": -0.18360261023616364, "total_return": 0.9465770460160565, "turnover": 0.4574042624727443, "n_trades": 864}
OOS: {"cagr": 0.0875164378479194, "ann_vol": 0.15484596230696016, "sharpe": 0.6197483463265265, "sharpe_excess": 0.46303301606523606, "max_drawdown": -0.31395191362340236, "total_return": 0.9532764199838513, "turnover": 4.685388353155051, "n_trades": 199}
BENCHMARK_OOS: {"cagr": 0.070275008367362, "ann_vol": 0.10754767935282164, "sharpe": 0.6855242896049205, "sharpe_excess": 0.45964846655095554, "max_drawdown": -0.20676543365734878, "total_return": 0.7194036722626329, "turnover": 0.31673916197493474, "n_trades": 768}
FULL: {"cagr": 0.07737270014635067, "ann_vol": 0.14208907388699607, "sharpe": 0.5958876634237836, "sharpe_excess": 0.5132531773121891, "max_drawdown": -0.3139519136234, "total_return": 2.5415546012427974, "turnover": 4.9734634359670995, "n_trades": 465}
BENCHMARK_FULL: {"cagr": 0.07379028810433197, "ann_vol": 0.1103792604782765, "sharpe": 0.7003559296619876, "sharpe_excess": 0.5932793640995337, "max_drawdown": -0.2067654336573489, "total_return": 2.346951721262126, "turnover": 0.3912495578186061, "n_trades": 1632}
SMMV_FLOOR_BINDS: 167/204 scheduled rebalances
PARAM_COMBOS_TRIED: 7
```

## 主要问题

1. **中｜固定基金名单带有幸存者偏差。** `config.yaml:2-3`、`strategy.py:280-285`、`strategy.py:313` 直接使用事后指定的持续存续基金。`README.md:41` 已披露这一限制。等权基准共享名单，无法衡量选池偏差。按时间分段的 OOS 也早于本实现，其中部分年份早于论文初版。代码可查到变体仅在 IS 运行，日志无法证明完整研究过程中何时确定了基金名单或规格。参见 `README.md:32-41` 和 `strategy.py:295-325`。 [arXiv 版本记录](https://arxiv.org/abs/2412.13523)
2. **中｜开盘成交和分配到账模型偏理想化。** `strategy.py:128-136`、`strategy.py:183-198`、`strategy.py:223-236` 以同一开盘价定量及模拟成交，允许分数份额，并将旧头寸的分红与资本利得分配在除息日开盘立即再投资。佣金 5 bp 与滑点 3 bp 均按买卖绝对成交金额扣减，费率合计单边 8 bp。滑点体现为固定现金扣减，未改变开盘成交价，也未随流动性或交易规模调整。`README.md:26-27`、`README.md:41` 已披露主要假设。
3. **低｜数据完整性检查有缺口。** `strategy.py:66-79` 检查已有日期及其报价，但任一交易日若在全部标的中整行缺失，代码不会用交易所日历发现它，月末信号和开盘执行日可能随之错位。下载分支还先补齐公司行动列并把缺值设为零，来源若漏报分配，校验无法区分漏报与零分配（`strategy.py:103-109`）。当前缓存的已有日期中，所有标的的开盘和收盘栏都有报价。
4. **低｜文档简化了原论文的章节区分，缓存读取有弃用警告。** `README.md:9-11` 所述估值、默认参数与实现吻合。关于省略的模型，论文无约束静态模型的线性系统在 §3.2，连续时间控制在 §4，宜分别写明。`strategy.py:91-92` 的 `float_precision` 在官方日志第 1–2 行触发弃用警告，本次运行和结果核对均通过。 [论文 v3 正文](https://arxiv.org/html/2412.13523v3)

## 数据与滞后

- 正式配置的数据源只有 `yfinance` 访问的 Yahoo Finance 免费公开日线及公司行动，使用八只基金和 BIL。代码先读本地快照，缺失时调用公开行情接口，无付费接口、CRSP、WRDS、PERMNO、加密资产行情、券商接口或下单代码。缓存时间戳与官方日志 `DATA_FETCHED_AT` 相符。BIL 仅用于超额收益统计，资产配置的现金余量为零息（`config.yaml:2-3`、`strategy.py:26-38`、`strategy.py:83-109`、`strategy.py:219-220`、`strategy.py:237-249`、`strategy.py:306-313`）。 [yfinance 文档](https://ranaroussi.github.io/yfinance/)
- 日线信号可在月末收盘后形成，默认滞后一交易日，下一交易日开盘模拟执行。无宏观或财报输入需要发布日期对齐。公司行动以除息日入账，历史快照没有原始公告时间和修订版本。涉及分配的可用性依赖当日开盘前已知金额的假设，现金到账的简化另见问题 2。收盘和开盘价格只做拆股调整，历史计算使用同单位的价格配比及当日已生效分配（`config.yaml:14`、`strategy.py:98-107`、`strategy.py:128-136`、`strategy.py:203-209`、`strategy.py:225-236`、`README.md:27`、`README.md:34-36`）。 [yfinance 价格调整说明](https://ranaroussi.github.io/yfinance/advanced/price_adjustment.html)
- `strategy.py:139-180` 与论文式 (5)、定理 2.9 的常数正密度下限形式一致，传统均值–方差对照对应式 (3)。`README.md:11` 说明了等概率历史情景、非负权重与现金约束。月度滚动历史模拟是对单期目标的应用。 [论文 v3 正文](https://arxiv.org/html/2412.13523v3)
- IS 为 2009–2017 年，OOS 为 2018–2025 年。正式规格在同一条路径跨分界日继续运行，收益在计算指标时分段，样本外权重仍以当时已完成的滚动情景重估。变体仅接收截至 IS 结束日的数据，代码没有以 OOS 指标选择参数（`config.yaml:5-8`、`strategy.py:225-235`、`strategy.py:269-274`、`strategy.py:295-330`）。

## 第二遍：滞后与幸存者偏差

- **执行与标签。** 单独复读 `strategy.py:128-136` 和 `strategy.py:201-241`。滚动窗口向后取样，包含的累计收益均在信号日或之前结束。`signal_rows` 把月末收盘对应到之后的开盘，且执行时检查行差。成交发生于 `strategy.py:233-235`，成交日的收盘只在 `strategy.py:236` 用于估值，并可进入当日或以后形成的后续信号。未发现同收盘成交、未来收益标签泄漏，或用成交日收盘定量。
- **缺失与发布。** `strategy.py:62-79`、`strategy.py:98-109` 对已有交易日的无效价格报错，没有前填、后填或插值报价。公司行动缺值补零，处理的是事件字段。没有财报或宏观发布日期被跳过。分配按生效日对齐，代码不核对实际公告时刻，亦不等实际到账（`strategy.py:128-135`、`README.md:27`、`README.md:35-36`）。
- **基金存续和名单。** `config.yaml:2-8`、`strategy.py:280-285`、`strategy.py:306-313` 无任何指数成分表或成分筛选。发行商资料显示名单中全部基金在预热前已成立，缓存首个共同报价日为 2007-07-02，未使用基金成立前的拼接行情。名单事后固定，缺少可以在当时应用并覆盖退市的入池、退出和替换规则。若基金退出后报价缺失，现有代码会拒绝不完整报价或日期覆盖，未模拟退市清算（`strategy.py:62-79`、`README.md:41`）。 [State Street SPY](https://www.ssga.com/us/en/intermediary/etfs/state-street-spdr-sp-500-etf-trust-spy) · [State Street GLD](https://www.ssga.com/us/en/individual/etfs/spdr-gold-shares-gld) · [State Street BIL](https://www.ssga.com/us/en/intermediary/etfs/state-street-spdr-bloomberg-1-3-month-t-bill-etf-bil) · [iShares 基金名录](https://www.ishares.com/us/products/etf-investments) · [Invesco DBC](https://www.invesco.com/us/en/financial-products/etfs/invesco-db-commodity-index-tracking-fund.html) · [Vanguard VNQ](https://institutional.vanguard.com/assets/corp/fund_communications/pdf_publish/us-products/fact-sheet/F0986.pdf)

## 成交数量检查

**通过（PASS）。** `strategy.py:134`、`strategy.py:215-223` 将上一收盘市值乘以 `(当日开盘价 + 当日每份分配) / 上一收盘价`，得到旧头寸的开盘价值。`strategy.py:183-198` 以该价值、现金、滞后权重与费用求解开盘预算，把扣费后的目标金额减去旧头寸开盘价值，得到净成交金额。隐含份额变动等于该差额除以成交日开盘价。`strategy.py:233-236` 先确定金额和剩余现金，随后才乘以当日 `Close / Open`。固定此前历史、开盘价与当日分配，单独改变成交日收盘价或更晚价格，当笔成交金额、隐含份额和剩余现金均不变。

## 参数敏感性

- 默认规格为风险厌恶系数 θ=10、密度下限 ζ=0.50、252 个情景窗口、每个情景 21 个交易日、月度调仓、滞后 1 个交易日及单边 5 bp 佣金加 3 bp 滑点。资产池、权重非负、总权重不超过 1 及现金零息也是影响结果的固定设定（`config.yaml:2-21`、`strategy.py:154-168`、`strategy.py:201-209`）。仅依据官方日志及代码判断，未新增探针、全样本运行或参数组合。
- 样本内默认 CAGR 为 6.84%，夏普为 0.575。将 θ 改为 8 或 12，CAGR 分别为 7.01% 和 6.61%，夏普分别为 0.571 和 0.573。将 ζ 改为 0.40 或 0.60，CAGR 分别为 6.76% 和 7.03%，夏普分别为 0.581 和 0.577。相邻测试点的夏普变动较小，关于邻域外取值和参数联动的证据有限（官方日志第 6–9、12 行）。
- 佣金与滑点同时翻倍，IS CAGR 降至 6.40%，夏普降至 0.543；默认 IS 年化双边换手率为 5.23 倍。取消下限的传统均值–方差对照在 IS 的 CAGR 和夏普分别为 7.70% 和 0.694，等权基准分别为 7.69% 和 0.713。默认下限在全样本 204 次计划调仓中有 167 次触及。这些结果表明下限经常改变优化条件，且日志未显示默认规格在 IS 有风险调整优势（官方日志第 10–13、18 行）。
- 正式 OOS CAGR 为 8.75%，等权为 7.03%，但最大回撤为 −31.40%，等权为 −20.68%。常规夏普为 0.620 对 0.686，超额夏普为 0.463 对 0.460。更高的年化收益伴随更深回撤，超额夏普接近。连续的 21 日情景共享底层收益，彼此相关。窗口和调仓频率未在日志中做敏感性测试。组合可集中至单一基金，且没有按波动或回撤约束风险。对样本区间、窗口、资产池和开盘执行变化的稳健性仍无结论（官方日志第 14–15 行，`strategy.py:162-168`、`strategy.py:201-209`、`README.md:41`）。

## 建议

- 保留现有正式参数与回测口径。若后续评估模型增益，先冻结资产准入、退市处理和执行规则，再用带同期证据的名单进行时间分段评估。参数调整限于 IS，保留等权和传统均值–方差作对照。
- 若继续评估执行偏差，优先检验开盘参考价与成交价的差异、公司行动公告及到账时点，并对行情快照做交易日历校验。修正文档的论文章节表述，同时验证 Pandas 弃用参数的替代读取方式是否保持缓存数值和结果一致。
