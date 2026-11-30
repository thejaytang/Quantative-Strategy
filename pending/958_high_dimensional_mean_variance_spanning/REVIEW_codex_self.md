# REVIEW（Codex 自审）— 958_high_dimensional_mean_variance_spanning

- 审查人：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）自审
- 说明：此次入库前审查为作者（Codex）自审，不是独立第三方审查。
- 审查时间：2026-11-28 15:18:26 CET（Europe/Oslo）
- 结论：PASS
- 复跑：复用编排器提供的官方已回测日志。本会话未启动第二次复跑。命令为 `cd /workspace/codex_runs/quant_burn/review_runs/958_high_dimensional_mean_variance_spanning_self && /workspace/investment-system/strategies/.venv/bin/python strategy.py`。开始于 2026-11-28 14:45:50 CET（Europe/Oslo），耗时 4 秒，退出码 0。
- 日志路径：`/workspace/codex_runs/quant_burn/review_runs/958_high_dimensional_mean_variance_spanning_self/codex_rerun_logs/rerun_20261128_151510.log`
- 日志 SHA-256：`1450b2048f6226f6adb6741cf152db3c0fe52e6c069fc581dae12d114d28cb03`。实算值与给定值及 `backtest_results.md:8` 一致，`backtest_results.md:15–30` 的日志正文与官方日志逐字节一致。

## 数字核对

以下为官方日志第 9–16 行原文。敏感性五组的各项指标也在逐字节比对范围内。

```text
IS spanning tests: 120, rejections: 42, international asset fills: 138
OOS spanning tests: 72, rejections: 44, international asset fills: 173
PARAM_COMBOS_TRIED: 6
IS: {"cagr": 0.11180267037547731, "ann_vol": 0.13990506404820388, "sharpe": 0.8277830884645797, "sharpe_excess": 0.7976657625502886, "max_drawdown": -0.19116013475782667, "total_return": 1.881021700484311, "turnover": 6.122372332780767, "n_trades": 216}
OOS: {"cagr": 0.11499768600385596, "ann_vol": 0.1943494214499496, "sharpe": 0.6577379430319161, "sharpe_excess": 0.5231967827461105, "max_drawdown": -0.3230164463528402, "total_return": 0.918197921430933, "turnover": 8.931128655568294, "n_trades": 225}
FULL: {"cagr": 0.11299893323467902, "ann_vol": 0.16243674663923816, "sharpe": 0.7406916226916465, "sharpe_excess": 0.6642379263013477, "max_drawdown": -0.3230164463528401, "total_return": 4.526369837466369, "turnover": 7.1749579527518375, "n_trades": 441}
BENCHMARK SPY: {"is": {"cagr": 0.13299865752382956, "ann_vol": 0.14655021593895284, "sharpe": 0.9256800135951476, "sharpe_excess": 0.8968660188526411, "max_drawdown": -0.19310981913249858, "total_return": 2.478829696307845, "turnover": 0.11909290115015717, "n_trades": 40}, "oos": {"cagr": 0.14971320447237857, "ann_vol": 0.20702531526816417, "sharpe": 0.7778398227244322, "sharpe_excess": 0.6513831028525496, "max_drawdown": -0.33689188574624174, "total_return": 1.3044929147372324, "turnover": 0.014346981009127187, "n_trades": 24}, "full": {"cagr": 0.1392337990271546, "ann_vol": 0.17170332647472708, "sharpe": 0.845455510133527, "sharpe_excess": 0.7730063078954271, "max_drawdown": -0.33689188574624185, "total_return": 7.016938386718849, "turnover": 0.07983921139551671, "n_trades": 64}}
RESULTS_JSON: {"strategy": "958_high_dimensional_mean_variance_spanning", "data_range": ["2010-01-04", "2025-12-31"], "is": {"cagr": 0.11180267037547731, "ann_vol": 0.13990506404820388, "sharpe": 0.8277830884645797, "sharpe_excess": 0.7976657625502886, "max_drawdown": -0.19116013475782667, "total_return": 1.881021700484311, "turnover": 6.122372332780767, "n_trades": 216}, "oos": {"cagr": 0.11499768600385596, "ann_vol": 0.1943494214499496, "sharpe": 0.6577379430319161, "sharpe_excess": 0.5231967827461105, "max_drawdown": -0.3230164463528402, "total_return": 0.918197921430933, "turnover": 8.931128655568294, "n_trades": 225}, "full": {"cagr": 0.11299893323467902, "ann_vol": 0.16243674663923816, "sharpe": 0.7406916226916465, "sharpe_excess": 0.6642379263013477, "max_drawdown": -0.3230164463528401, "total_return": 4.526369837466369, "turnover": 7.1749579527518375, "n_trades": 441}, "benchmark": {"symbol": "SPY", "cagr": 0.1392337990271546, "ann_vol": 0.17170332647472708, "sharpe": 0.845455510133527, "sharpe_excess": 0.7730063078954271, "max_drawdown": -0.33689188574624185, "total_return": 7.016938386718849, "turnover": 0.07983921139551671, "n_trades": 64}}
```

`backtest_results.md:9` 的全样本成交次数 441 与日志一致，等于样本内 216 加样本外 225。成交计数来自每次调仓中买卖金额为正的资产，两个区间分别有 138 和 173 笔海外 ETF 模拟成交。拒绝次数和成交次数分别统计，拒绝检验本身不算成交（`strategy.py:259–272`、`strategy.py:292–297`、`strategy.py:328–329`、`strategy.py:390–396`）。

## 主要问题

1. **中｜事后固定存续基金。** 名单事后选定，所有标的必须有完全一致的交易日索引。代码没有按时点确定入池资格或处理样本中途清盘、退市和缺价，结论限于所选 ETF 与这段历史。README 已披露幸存者与选择偏差（`config.yaml:2–5`、`strategy.py:134–156`、`strategy.py:342–350`、`README.md:42`）。
2. **中｜分配公告与现金到账时点近似。** 收益公式直接采用快照里的除息日金额，缺少公告时刻和历史版本。现金按除息日后 45 个自然日到账，可能早于或晚于实际付款。README 对「已公告」的表述超出了代码能够核对的范围（`strategy.py:150–165`、`strategy.py:278–306`、`config.yaml:21`、`README.md:36`、`README.md:45–46`）。
3. **低｜开盘执行与费用简化。** 费用与滑点分别按单边 5 个基点计入，卖出按净额回款，买入按含成本支出。基准也使用同一模型。模拟假定可用各标的当日开盘价同时定量并按这些价格成交，允许分数份额和即时使用卖出现金。固定费率无法反映开盘价差、冲击和税负，样本末按市值计价（`config.yaml:18–20`、`strategy.py:102–104`、`strategy.py:252–272`、`strategy.py:304–306`、`strategy.py:384–387`、`README.md:22–24`、`README.md:46`）。
4. **低｜文档描述。** `README.md:11` 所述的协方差缩放调整了优化目标及梯度的量级，正标量缩放保持矩阵条件数不变（`strategy.py:208–221`）。`backtest_results.md:4–8` 记载的审查件名称、运行目录和归档日志路径与本次交付不同。本次按编排器提供的命令和日志路径记录，日志字节及结果一致。

## 数据与滞后

- 唯一市场数据入口是 `yfinance.Ticker.history` 的 Yahoo Finance 免费公开日频行情和分配，已有 CSV 时直接读本地缓存。配置仅请求 SPY、EFA、EEM、EWC、EWL、EWJ 和 BIL。BIL 只进入事后超额夏普计算，策略及基准都不配置 BIL。审阅的执行路径无 CRSP、WRDS、PERMNO、付费接口、加密资产请求或券商与下单代码（`strategy.py:38–82`、`strategy.py:161–169`、`strategy.py:314–325`、`strategy.py:342–366`、`strategy.py:376–399`、`config.yaml:2–5`）。[Yahoo Finance 历史行情及字段定义](https://finance.yahoo.com/quote/SPY/history/)
- 对照论文第 2.2–2.4 节，代码的单基准 BCSδ 采用节点回归残差乘积、共同的逐日随机乘子、连续分批的双侧 Student-t 检验和等权柯西汇总。论文第 4 节用历史指数成分股逐年检验，代码用小型 ETF 池做月度检验并加上只做多最小方差配置，README 已列明范围差异。后续 `spantest` 源码按资产和假设分别抽样，EAP 则是 Kan–Zhou 检验，二者与 README 描述一致（`strategy.py:172–227`、`strategy.py:230–247`、`README.md:7–16`、`README.md:43`）。[论文 §2.2–2.4](https://arxiv.org/html/2403.17127v1#S2) · [论文 §4](https://arxiv.org/html/2403.17127v1#S4) · [spantest 源码](https://raw.githubusercontent.com/ArdiaD/spantest/master/R/span_as.R) · [EAP 源码](https://raw.githubusercontent.com/whyecofiliter/EAP/main/portfolio_analysis.py)
- 样本内截至 2019-12-31，样本外为其后的交易日。主回测先连续模拟再切分指标，跨界保留头寸、现金和应收。拒绝计数按预定成交日归属，因此上一年月末信号可以计入样本外。替代参数只在截断到样本内的面板运行，未进入主配置选择。该切分是在事后设定，文件未提供研究期间从未查看该段历史的证据（`config.yaml:6–27`、`strategy.py:126–131`、`strategy.py:333–339`、`strategy.py:376–399`、`README.md:42`）。

## 第二遍：滞后与幸存者偏差

- **前视。** 单独复读了行情准备、目标权重和成交循环。收益只取当期收盘及分配与上一收盘。缺失或无效行情报错，没有前填、后填或未来收益标签。滚动切片止于信号日 t，月末信号在下一交易日开盘执行，初始 SPY 后备目标是常量。月末由交易日索引判定，判断只看相邻日期的月份，不读下一行价格。未发现用同日收盘信号在同一收盘成交，或用成交日收盘反求成交量（`strategy.py:139–169`、`strategy.py:230–249`、`strategy.py:282–306`、`config.yaml:18`）。
- **发布时间。** 行情按收盘后可见建模，无财报、宏观发布或成分调整数据。分配金额按除息日记入收益，缺少公告时点，无法逐笔还原当时看到的快照。当天分配应收在开盘成交后按前一收盘持仓认列，到模拟付款日才进入可用现金。拆股统一单位对于价格、现金分配和份额一致缩放的情形不改变收益率或名义金额，仍不能排除数据源事后修订（`strategy.py:75–82`、`strategy.py:150–165`、`strategy.py:252–269`、`strategy.py:278–306`）。
- **幸存者。** 发行方资料显示名单内基金均在预热期前成立，缓存覆盖共同的预热及回测区间，未见成立前填价。代码使用 ETF 自身历史行情，没有按今日指数成分回填个股。问题在 ETF 层面，完整历史和事后存续是样本的实际特征，缺少能在起始时点独立复现这份名单的入池规则，也没有退市处理（`config.yaml:2–10`、`strategy.py:134–156`、`strategy.py:342–366`、`README.md:42`）。[iShares 基金成立日期](https://www.ishares.com/us/literature/brochure/ishares-product-list-en-us.pdf) · [SPY 发行方资料](https://www.ssga.com/us/en/intermediary/etfs/state-street-spdr-sp-500-etf-trust-spy) · [BIL 发行方资料](https://www.ssga.com/us/en/intermediary/etfs/state-street-spdr-bloomberg-1-3-month-t-bill-etf-bil)

## 成交数量检查

**通过。** 成交日 i 调用 `fill_at_open` 时传入 `market.opens[i]`。先以该开盘价计算旧持仓市值和可用于调仓的资产额，再由滞后目标和当时的可用资金形成买卖名义额，并用同一组开盘价换算为份额。尚未到账的分配只计入换手分母，未参与定量。`market.closes[i]` 在完成成交后才用于净值和日收益，前次收盘净值也只用于计算日收益。从代码依赖关系看，固定开盘价与前序状态，仅改动成交日收盘价，当前这笔成交的名义额、份额和目标差额均不变（`strategy.py:237–247`、`strategy.py:252–272`、`strategy.py:275–306`）。

## 参数敏感性

主配置为月末信号、252 个交易日窗口、分批指数 1/3（六批）、两个正态乘子、固定种子 374 与信号日期共同初始化、5% 拒绝阈值，拒绝后求只做多最小方差权重。执行参数为滞后一个交易日、单边费用及滑点各 5 基点和分配延迟 45 个自然日（`config.yaml:11–27`、`strategy.py:98–104`、`strategy.py:181–205`、`strategy.py:230–247`）。

以下均为官方日志的样本内指标，CAGR 和超额夏普按显示精度四舍五入（`codex_rerun_logs/rerun_20261128_151510.log:3–8`、`codex_rerun_logs/rerun_20261128_151510.log:12`）。

| 样本内配置 | CAGR | 超额夏普 | 成交次数 |
| --- | ---: | ---: | ---: |
| 主配置 | 11.18% | 0.798 | 216 |
| 228 日窗口 | 9.56% | 0.682 | 201 |
| 276 日窗口 | 11.35% | 0.798 | 199 |
| 2.5% 阈值 | 11.67% | 0.816 | 155 |
| 去掉乘子 | 9.47% | 0.691 | 271 |
| 费用及滑点翻倍 | 10.50% | 0.754 | 216 |

缩短窗口和去掉乘子都降低了样本内超额夏普，减半阈值明显改变成交次数，双倍摩擦也侵蚀收益。阈值决定在两种配置方式间切换，少量批次、单次随机加权和重叠窗口使临界月份容易翻转，样本协方差又会改变拒绝后的权重。官方比较未覆盖其余随机种子、分批指数、滞后和分配延时的变化。样本外主配置年化波动低于同成本 SPY（约 19.43% 对 20.70%），但 CAGR（约 11.50% 对 14.97%）及超额夏普（约 0.523 对 0.651）均较低。结果支持这段样本中的降波动观察，超额夏普未随之改善（`strategy.py:181–227`、`strategy.py:243–247`、`codex_rerun_logs/rerun_20261128_151510.log:13–15`）。本次仅用官方日志和代码判断敏感性，未做额外探测或调参。

## 建议

1. 入库说明保留已回测状态、事后固定 ETF 池及回顾性样本外切分的限定，并将审查索引指向 `REVIEW_OUT.md`。
2. 若要评估对基金选择的依赖，先记录起始时点可用的入池规则和清盘、退市处理，再用带公告时点与实际付款日的分配记录检查现金和收益时序。
3. 后续敏感性检查优先在样本内比较随机种子与分批方案，同时记录对基准的年化波动和超额夏普。保留本次官方配置及结果作为对照。
