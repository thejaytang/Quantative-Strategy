# REVIEW（Codex 自审）— 910_time_consistent_portfolio_selection_for

- 审查人：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）自审
- 说明：此次入库前审查为作者（Codex）自审，不是独立第三方审查。本会话未编写该策略副本。
- 审查时间：2026-11-28 06:05:23 CET（Europe/Oslo）
- 结论：PASS
- 复跑：编排器在审查副本执行 `cd /workspace/codex_runs/quant_burn/review_runs/910_time_consistent_portfolio_selection_for_self && /workspace/investment-system/strategies/.venv/bin/python strategy.py`。运行开始于 2026-11-28 05:55:31 CET（Europe/Oslo），耗时 5 秒，退出码 0。日志为 `/workspace/codex_runs/quant_burn/review_runs/910_time_consistent_portfolio_selection_for_self/codex_rerun_logs/rerun_20261128_055636.log`，实算 SHA-256 为 `ae1700efd407c4df702a02e0c3241d558f561790672bf988541358046bdc93ec`，与 `backtest_results.md:6–9` 的运行元数据、日志哈希及成交数一致。`backtest_results.md:5–7` 记载原目录的命令及日志路径。本会话复用编排器的官方复跑日志。

## 数字核对

`backtest_results.md:15–32` 的完整日志块与复跑日志逐字节相同。六行分段指标的所有字段均与 `RESULTS_JSON` 一致。`backtest_results.md:9` 的 554 笔等于 IS 的 308 笔加 OOS 的 246 笔。计数来自各 ETF 非零买卖额，正式报告要求全样本至少有一笔模拟成交。`strategy.py:220–235`、`strategy.py:370–375`。

以下保留 `codex_rerun_logs/rerun_20261128_055636.log:11–17` 原文。

```
PARAM_COMBOS_TRIED: 8
IS {"cagr": 0.059605999422721156, "ann_vol": 0.1488381777514856, "sharpe": 0.4637550244872473, "sharpe_excess": 0.44747227386495914, "max_drawdown": -0.22019189809564021, "total_return": 0.7825633300640851, "turnover": 8.089922844554337, "n_trades": 308}
SPY IS {"cagr": 0.12206457263685344, "ann_vol": 0.15646077852834456, "sharpe": 0.8145589884438702, "sharpe_excess": 0.798213121912324, "max_drawdown": -0.27131700309354934, "total_return": 2.157799635699986, "turnover": 0.10005892358833537, "n_trades": 1}
OOS {"cagr": 0.1301980636568829, "ann_vol": 0.1668677779847088, "sharpe": 0.8173976852627722, "sharpe_excess": 0.6657786477823596, "max_drawdown": -0.20380584816155578, "total_return": 1.3509218320535354, "turnover": 7.402288881362527, "n_trades": 246}
SPY OOS {"cagr": 0.15074693767668346, "ann_vol": 0.17312318655995024, "sharpe": 0.8980308482394739, "sharpe_excess": 0.7518481295826198, "max_drawdown": -0.300024217164768, "total_return": 1.6661885628857713, "turnover": 0.0, "n_trades": 0}
FULL {"cagr": 0.08811143908292274, "ann_vol": 0.1565057432184635, "sharpe": 0.6182208019236832, "sharpe_excess": 0.5425838146009286, "max_drawdown": -0.22019189809564021, "total_return": 3.1906670496657155, "turnover": 7.806892962604483, "n_trades": 554}
SPY FULL {"cagr": 0.13378262241840622, "ann_vol": 0.16350722976523188, "sharpe": 0.8499989046929008, "sharpe_excess": 0.7771346727445156, "max_drawdown": -0.300024217164768, "total_return": 7.419289272588109, "turnover": 0.05887470807957245, "n_trades": 1}
```

## 主要问题

1. **中｜固定存续名单带来选样偏差。** 名单在回顾性研究中固定，整个回测要求每只基金与 SPY 的日序列完全对齐。样本初期即可列出的原九只行业基金和 BIL 有历史依据。结果仍受后来持续有数据、遗漏已退市候选以及未纳入新行业基金的限制。`config.yaml:2`、`strategy.py:115–124`、`strategy.py:298–306`、`README.md:48`。
2. **中｜OOS 为回顾性切分。** IS 为 2009-01-02 至 2018-12-31，OOS 为 2019-01-02 至 2025-12-31。七组变体只在 IS 运行，主规格由配置直接读取并沿用持仓跨越分界。代码没有根据 OOS 指标选参的路径。分界事后设定，引用预印本于 2024 年公开，OOS 应读作历史留出结果。正式策略在 IS、OOS 与全样本的 CAGR 和夏普都低于 SPY，最大回撤绝对值均较小。`config.yaml:7–9`、`strategy.py:289–294`、`strategy.py:323–354`、`README.md:49`、复跑日志第 12–18 行。[预印本提交记录](https://arxiv.org/abs/2409.19259)
3. **中｜分配、交收和开盘成交均有简化。** 除息日收盘即将应收分配记为可用现金，早于实际付款时可影响后续调仓。模拟允许同一开盘使用扣费后卖款，按分数份额全额成交。SPY 同费率起始买入后持有，分配款留作无息现金，和分配再投资基准口径有别。XLF 分派 XLRE 的实物事件由 Yahoo 快照表现为拆分因子，代码未单独模拟收取或处置 XLRE。`strategy.py:120–134`、`strategy.py:214–235`、`strategy.py:245–256`、`strategy.py:356–358`、`README.md:27`、`README.md:52–53`、`data_cache/XLF_2007-06-01_2026-01-01.csv:2345`。[SEC 实物分派披露](https://www.sec.gov/Archives/edgar/data/1064641/000119312516719418/R2.htm)
4. **低｜优化器未报告收敛状态。** SLSQP 返回的向量只要通过有限值与权重和检查，就可能在裁剪、归一化后凭目标值胜出。排序换序处的梯度可能不连续。日志无法区分收敛结果和提前终止后留下的可行候选，README 已披露数值近似。`strategy.py:149–156`、`strategy.py:164–188`、`README.md:51`。
5. **低｜文档引用与交付文件名不同。** `backtest_results.md:4` 指向 `REVIEW_codex_self.md`，本次指定的交付文件为 `REVIEW_OUT.md`。

与论文和 README 的核对结果一致。论文第 4 节对连续时间市场中的 CRRA 确定性严格均衡求解，图 4.1 的单资产数值例使用 γ = −2。实现沿用该效用指数，把历史 ETF 日收益场景按候选组合收益排序，以 Prelec 生存概率权重计算效用，再据此求每月目标。论文的奇异 ODE、均衡选择及时间一致性的保证均未移植，README 明确说明了这个范围。`strategy.py:138–187`、`strategy.py:191–211`、`README.md:7–13`、`README.md:50`。[论文第 4 节及图 4.1](https://arxiv.org/html/2409.19259v1#S4)

## 数据与滞后

- 正式配置仅使用免费公开的 Yahoo Finance ETF 日线和公司行动。代码优先读取本地 CSV，缺档时仅允许向两个 Yahoo Finance 图表域名对应端点发匿名 GET，请求关闭自动复权和数据修复。未发现 CRSP、WRDS、PERMNO、付费服务、加密货币数据请求、券商接口或实际下单代码。`config.yaml:2–4`、`strategy.py:28–78`、`strategy.py:297–329`。[yfinance 日线参数](https://ranaroussi.github.io/yfinance/reference/yfinance.price_history.html)
- 样本使用快照中的 Open、Close 和分配字段。信号日总收益为当日收盘加同日分配后除以前收盘再减一。每月首个交易日开盘所用窗口止于前一交易日收盘。无财报或宏观输入。代码按除息日使用现金分配，假设当日收盘时分配额已公开。快照没有历史发布、修订或付款时刻，无法逐笔核实这项假设。`strategy.py:115–135`、`strategy.py:191–209`、`strategy.py:314–321`、`README.md:31–34`。
- 每边成本 5 bps、滑点 5 bps，按买卖各自成交额合计扣减。滑点按金额计提，成交报价仍使用开盘价。买入按扣费后资金同比缩减。换手累计买额与卖额，按成交前开盘资产值归一并年化。`config.yaml:10–13`、`strategy.py:214–235`、`strategy.py:284`、`strategy.py:315–321`、`README.md:32`。

## 第二遍：滞后与幸存者偏差

- **时序与标签。** 单独重读了从快照取数到模拟成交的路径。交易日历只提供日期位置。`signal_idx = fill_idx - lag` 后取截至该索引的历史收益。场景仅含历史同日 ETF 收益，无未来持有期标签。对齐由相同日期向量及有效价格硬性检查完成，没有前向填充、后向填充或插值，也没有用 `Adj Close` 构造开盘价。当日收盘在开盘成交之后进入估值，分配从隔夜持仓计提且在开盘成交之后入账。没有发现当日收盘信号按同一收盘成交。普通拆分在价格及每份分配单位一致时，比例缩放在历史收益中抵消。Yahoo 事后修订或特殊公司行动仍有时点和口径的不确定性。`strategy.py:55–59`、`strategy.py:103–135`、`strategy.py:191–211`、`strategy.py:238–263`、`strategy.py:314–318`。
- **标的生效与存续。** 同期基金申报及发行方资料表明原九只行业 ETF、BIL 和基准 SPY 在数据起点前均已运作。缓存从 `2007-06-01` 起各标的交易日期完全一致，未见使用成立前报价。池内无样本期退市实例，代码也未提供退市清算或按时点纳入新基金的机制。XLRE、XLC 推出后仍未纳入。策略直接使用 ETF 行情，未以现代 S&P 500 成分回填历史持仓。样本起点可列出这份名单，现有资料无法证明名单曾事先冻结或排除末期存续筛选。`config.yaml:2–9`、`strategy.py:115–124`、`strategy.py:298–306`、`README.md:48`。[原九只行业 ETF 的 2008 年招募说明书](https://www.sec.gov/Archives/edgar/data/1064641/000095013508000333/b67903a1e485bpos.htm) · [BIL](https://www.ssga.com/us/en/intermediary/etfs/state-street-spdr-bloomberg-1-3-month-t-bill-etf-bil) · [SPY](https://www.ssga.com/us/en/intermediary/etfs/state-street-spdr-sp-500-etf-trust-spy) · [XLRE](https://www.ssga.com/us/en/intermediary/etfs/state-street-real-estate-select-sector-spdr-etf-xlre) · [XLC](https://www.ssga.com/us/en/intermediary/etfs/state-street-communication-services-select-sector-spdr-etf-xlc)

## 成交数量检查

**PASS。** `simulate` 传给 `fill_at_open` 的价格是 `opens[index]`。代码按成交日开盘价标记已有份额，将目标权重乘以开盘总资产再减现有持仓市值，得到所需买卖额。买入额经扣费后的可用现金缩放，最终份额以同一开盘价换算。当日收盘和其后价格不参与目标差额、买卖额、现金约束或份额求解。当日分配也在求解完成后才加入现金。`strategy.py:214–235`、`strategy.py:238–255`。

## 参数敏感性

正式规格为 252 个交易日窗口、Prelec α = 0.85、CRRA γ = −2，每月一次调仓，信号滞后 1 个交易日，成本和滑点各 5 bps 每边。官方日志记录主规格加七组 IS 单项变体。本会话仅据该日志及代码判断，未另做探测或调参。以下百分比由日志四舍五入。`config.yaml:10–25`、`strategy.py:342–355`、复跑日志第 3–12 行。

- **窗口。** 正式规格 IS CAGR 为 5.96%，夏普为 0.464。窗口改为 210 或 294 日时，IS CAGR 分别为 7.26% 和 6.72%，夏普分别为 0.545 和 0.512。两侧窗口都改善了这两项 IS 指标，说明窗口长度会明显改变结果。
- **Prelec α。** α 为 0.80 和 0.90 时，IS CAGR 分别为 4.69% 和 6.39%，夏普分别为 0.401 和 0.472。去掉概率扭曲（α = 1.00）时，IS CAGR 为 4.39%、夏普为 0.341，最大回撤绝对值由正式规格的 22.02% 增至 29.72%。所测轴中概率加权对 IS 表现的影响最大。
- **CRRA γ。** γ 为 −1 和 −3 时，IS CAGR 分别为 6.40% 和 5.53%，夏普分别为 0.474 和 0.452，变动小于本次测试的窗口与概率加权区间。正式规格全样本年化双边换手约 7.81 倍，费用、滑点或成交滞后变化的影响未在官方日志量化。各参数的联动及备选规格的 OOS 稳健性无观测。`strategy.py:267–285`、复跑日志第 4–16 行。

## 建议

- 入库标记为「已回测」，保留固定 ETF 池、回顾性 OOS 和成交简化的披露。后续若评估可执行性，优先用当时公开的纳入与退市规则、付款日现金及公司行动记录重建同口径检验，并披露调仓时的优化收敛与回退次数。
- 预先确定成本与延迟情景、基准分配款口径和后续评价期。参数比较继续限于 IS，保留此次正式规格对应的 OOS 结果。
