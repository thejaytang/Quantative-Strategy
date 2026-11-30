# REVIEW（Codex 自审）— 626_convergence_rates_of_turnpike_theorems_f

- 审查人：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）自审
- 说明：此次入库前审查为作者（Codex）自审，不是独立第三方审查。本会话未编写此策略副本。
- 审查时间：2026-11-27 18:49:54 CET（Europe/Oslo）
- 结论：PASS
- 复跑：编排器于 2026-11-27 18:45:58 CET 执行 `cd /workspace/codex_runs/quant_burn/review_runs/626_convergence_rates_of_turnpike_theorems_f_self && /workspace/investment-system/strategies/.venv/bin/python strategy.py`，耗时 2 秒，退出码 0。日志位于 `/workspace/codex_runs/quant_burn/review_runs/626_convergence_rates_of_turnpike_theorems_f_self/codex_rerun_logs/rerun_20261127_184657.log`，实算 SHA-256 为 `ad211422591210c04bd3a5400ceb4dfdb66659af393a5b4d0d53b9baf60b31d6`。本会话复用该官方复跑日志。其哈希、退出码、耗时及输出与 `backtest_results.md:6–10` 和 `backtest_results.md:15–37` 一致。该文件第 5、7 行保留原目录的命令与日志路径，复跑副本中对应日志的字节相同。

## 数字核对

`backtest_results.md:15–37` 的日志块与复跑日志逐字节一致。分段指标与末行 `RESULTS_JSON` 对应字段一致。全样本有 495 笔模拟成交，IS 326 笔，OOS 169 笔。计数来自有实际金额变化且超过数值容差的 ETF 买卖，两个样本段均有模拟调仓（`strategy.py:250–256`、`strategy.py:266–276`、`strategy.py:291–299`、`strategy.py:378–379`）。

```text
IS: {"cagr": 0.05385756617233306, "ann_vol": 0.07916920610715099, "sharpe": 0.702282212341871, "sharpe_excess": 0.6496364780086004, "max_drawdown": -0.1156261417572767, "total_return": 0.6883308694242145, "turnover": 6.691737578150402, "n_trades": 326}
BENCHMARK_IS: {"cagr": 0.10038813944974079, "ann_vol": 0.07890236609846428, "sharpe": 1.2521176941407373, "sharpe_excess": 1.1975914098741625, "max_drawdown": -0.10516370667194785, "total_return": 1.5989597173345604, "turnover": 0.3090176955715371, "n_trades": 240}
OOS: {"cagr": 0.02060750035411929, "ann_vol": 0.09644846216467545, "sharpe": 0.2599312309921907, "sharpe_excess": -0.01121632756021183, "max_drawdown": -0.25821263707345454, "total_return": 0.12982692031126275, "turnover": 5.603934239968221, "n_trades": 169}
BENCHMARK_OOS: {"cagr": 0.09233638114195086, "ann_vol": 0.12386973421727582, "sharpe": 0.7750945910045232, "sharpe_excess": 0.5638037449938667, "max_drawdown": -0.2120087308792621, "total_return": 0.6964050584956789, "turnover": 0.22380407047058887, "n_trades": 144}
FULL: {"cagr": 0.04127200425614452, "ann_vol": 0.08604533574465618, "sharpe": 0.5131978097040121, "sharpe_excess": 0.3689324039831874, "max_drawdown": -0.25821263707345454, "total_return": 0.9075216666679924, "turnover": 6.284081655193463, "n_trades": 495}
BENCHMARK_FULL: {"cagr": 0.09736380110093656, "ann_vol": 0.09818175953837145, "sharpe": 0.9956190761531634, "sharpe_excess": 0.8685662994415306, "max_drawdown": -0.21200873087926253, "total_return": 3.4088884113128417, "turnover": 0.2770837625068676, "n_trades": 384}
```

## 主要问题

1. **中｜样本外表现偏弱。** OOS 年化复合收益约 2.06%，同期 60% SPY／40% IEF 基准约 9.23%。策略相对 BIL 的日超额收益夏普约为 −0.011，最大回撤约 −25.82%，同期基准约 −21.20%。策略虽有较低的年化波动，这段结果仍未支持跨期对冲配置的收益优势（`strategy.py:279–307`、`backtest_results.md:33–34`）。
2. **中｜观察日期滞后只能近似历史可用性。** FRED 缓存仅存一份后取的历史序列。七日截止可以避开日常发布延迟，代码未逐项核查 `README.md:31` 所述公告更正的覆盖范围。IS 截断检查沿用同一版本，无法排查事后修订（`strategy.py:93–120`、`strategy.py:224–229`、`strategy.py:352–373`）。
3. **中｜标的事后选择。** `README.md:46` 明确披露回顾性选择存续产品。固定这组 ETF 可以回答该篮子的历史表现，证据范围限于这组产品（`config.yaml:2–3`、`strategy.py:325–326`、`strategy.py:341–342`）。
4. **低｜月末识别依赖报价表完整。** 代码比对相邻报价行的月份，且行情检查不校验独立的交易所日历。若所有标的共同缺失月末某个交易日，程序会提前识别信号或推迟成交，且可能仍通过数据校验（`strategy.py:77–84`、`strategy.py:207–226`）。
5. **低｜机器可读策略名有多余空格。** `config.yaml:1` 中 `626_` 后有一个空格，`strategy.py:390–396` 原样输出，因此官方日志第 23 行的策略名与目录名存在差异。按目录名精确匹配的入库逻辑可能受影响。

## 数据与滞后

- 行情仅用 yfinance 读取 Yahoo Finance 免费公开的 SPY、SHY、IEF、TLT、BIL 日线，利率仅用 FRED 无需密钥的 CSV 读取 DGS3MO、DGS2、DGS10。两个本地缓存的字段和抓取时刻与配置和日志相符。策略代码未调用 CRSP、WRDS、PERMNO 数据、加密货币行情、券商接口或下单接口。成交均为本地模拟（`config.yaml:2–5`、`strategy.py:30–38`、`strategy.py:54–120`、`strategy.py:259–276`、官方日志第 1–3 行）。[yfinance 项目说明](https://github.com/ranaroussi/yfinance) · [FRED 数据说明](https://fred.stlouisfed.org/series/DGS3MO)
- 成本与披露一致。每笔买入或卖出均按成交额扣单边手续费 2 bps 和滑点 3 bps，组合与基准同口径。现金约束在换仓求解中计入摩擦。开盘价是模拟成交的参考价，固定滑点模型允许碎股，未显式建模逐日点差、冲击或部分成交（`config.yaml:13–14`、`README.md:30–34`、`README.md:46`、`strategy.py:236–270`、`strategy.py:371–377`）。
- 2010–2019 年为 IS，2020–2025 年为 OOS。变体只读实际截断的 IS 输入，默认方案的 IS 逐日结果与全程运行的 IS 前缀完全相同。OOS 延续持仓并按同一规则滚动拟合，脚本没有按 OOS 成绩选择配置。现有材料只覆盖这次官方运行的参数流程（`config.yaml:7–10`、`README.md:32`、`strategy.py:303–318`、`strategy.py:352–377`）。
- 论文研究连续时间的短视需求与跨期对冲需求及其收敛率。实现采用月频、受约束的离散 ETF 配置，以滚动 VAR、岭回归和有限期限对冲项借用论文的需求分解。README 对理论结论与本策略实证范围的说明与实现相符（`README.md:5–17`、`strategy.py:123–204`）。[Yamamichi 原文，第 2 节](https://arxiv.org/pdf/2512.00346)

## 第二遍：滞后与幸存者偏差

- **成交日与标签。** 单独从 `monthly_targets` 追到 `simulate`。月末信号对应下一报价交易日的开盘成交，并检查信号日期严格早于成交日。虽先构造整列收盘到收盘收益，因子与收益标签进入拟合前均按同一历史截止行截断，因子状态向信号日推演只用已拟合的 VAR（`strategy.py:123–145`、`strategy.py:164–184`、`strategy.py:207–232`、`strategy.py:265–274`）。
- **缺值与发布。** 报价缺值直接报错，曲线按交易日期对齐后剔除缺因子的拟合日对，均无行情前填、后填或插值。信号使用观察日距月末至少七个日历日的 FRED 记录。抽查 IS 和 OOS 共九个信号日的 ALFRED 当日版本，三条曲线在对应默认拟合窗口及其滞后输入上与缓存一致。该抽查未覆盖所有历史信号日，完整区间仍有版本风险（`strategy.py:77–89`、`strategy.py:126–142`、`strategy.py:215–229`、`strategy.py:343`）。[H.15 更正公告](https://www.federalreserve.gov/feeds/H15.html) · [ALFRED 历史版本说明](https://alfred.stlouisfed.org/help)
- **成立、退市与成分。** 五只 ETF 均于 2008 年预热起点前成立，缓存内都有覆盖预热和回测的开收盘数据，未发现用成立前报价回填。脚本要求全区间有效报价，未定义退市清算或替换规则。SPY 以历史 ETF 行情直接进入程序，执行路径不读取今天的指数成分表。假定名单事先固定，月频规则可用当时的报价执行，材料未提供当时锁定这份名单的记录（`config.yaml:2–10`、`strategy.py:54–90`、`strategy.py:325–342`、`README.md:46`）。[SPY 发行人资料](https://www.ssga.com/us/en/individual/etfs/state-street-spdr-sp-500-etf-trust-spy) · [SHY、IEF、TLT 发行人资料](https://www.ishares.com/us/literature/brochure/ishares-product-list-en-us.pdf) · [BIL 发行人资料](https://www.ssga.com/us/en/individual/etfs/state-street-spdr-bloomberg-1-3-month-t-bill-etf-bil)

## 成交数量检查

**PASS。** `simulate` 只向成交函数传入旧仓位、现金、成交日开盘价、已滞后的目标权重和摩擦率。旧仓位按开盘价估值，扣除买卖摩擦后的可分配金额经二分求解。目标名义金额和剩余现金均由此得出，目标金额除以同一开盘价得到新份额。成交日收盘价在仓位更新后才用于收盘估值，前一日净值也只用于计算收益（`strategy.py:236–256`、`strategy.py:262–274`）。

这里的份额按总回报复权口径记账。yfinance 用当日复权收盘与原收盘之比换算开盘价，这个比值是公司行动调整因子。成交日之后的公司行动若对该标的截至开盘的历史价格形成共同乘数，该乘数在训练用的同标的价格比中消去，也与换算后的持仓份额互相抵消，成交名义金额和现金不受影响。结论适用于代码的复权模拟口径，仍依赖供应商正确处理公司行动和分配再投资（`strategy.py:65–75`、`strategy.py:211–214`、`strategy.py:236–256`、`README.md:30`、`README.md:40`）。[yfinance 复权实现](https://github.com/ranaroussi/yfinance/blob/main/yfinance/utils.py) · [Yahoo Finance 除息复权说明](https://au.help.yahoo.com/kb/finance-app-for-ios/adjusted-close-sln28256.html)

## 参数敏感性

默认参数为 252 个交易日估计窗、63 个交易日对冲期限、风险厌恶 5、收益岭惩罚 1.0、协方差对角收缩 0.10、VAR 谱半径上限 0.995、单风险 ETF 权重上限 60%。执行按月，宏观观察日滞后七个日历日，月末信号下一交易日开盘成交，手续费和滑点合计单边 5 bps（`config.yaml:11–29`、`strategy.py:123–204`）。以下比较取自官方日志第 4–12 行的七组 IS 结果，百分比为四舍五入值。

- **估计窗。** 默认 CAGR 约 5.39%。210 日和 294 日分别约 5.76% 和 6.30%，超额夏普均提高，最大回撤均扩大。估计窗影响收益与回撤，默认窗口的相对表现对这一选择敏感。
- **对冲期限。** 42 日和 84 日的 CAGR 均约 5.41%，接近默认。将期限置零后，CAGR 约 5.64%，超额夏普约 0.683，最大回撤约 −10.76%，三项均优于默认。已有 IS 结果未显示对冲项的增益。
- **成本。** 手续费与滑点同时翻倍后，CAGR 约为 5.03%，超额夏普从约 0.650 降至 0.607。年化双边换手在两组都约为 6.69 倍，摩擦对收益有可见影响。
- 单参变动下的 IS CAGR 仍为正。日志未覆盖风险厌恶、岭惩罚、收缩率、谱半径上限、权重上限、数据滞后或参数交互，无法据此推断这些参数的稳健性。所有敏感性判断均基于官方日志，本会话未新增回测或参数试验。

## 建议

- 将 README 中关于更正覆盖的表述限定为按观察日期设置七日缓冲。需要评价严格的历史可用性时，使用可确认在各次信号生成前已公布的 ALFRED 版本，并记录版本日期与可用时点（`README.md:31`、`strategy.py:93–120`、`strategy.py:224–229`）。
- 如需将固定篮子结果推广到更广的 ETF 范围，先制定可在当时执行的纳入、退市和替换规则，并用当时公开的交易日历核查月末信号与报价缺口（`config.yaml:2–3`、`strategy.py:77–84`、`strategy.py:207–226`）。
- 统一配置中的策略名与目录名。后续配置评估可预先固定纯短视对照与选择规则，在 IS 内决定参数并锁定后再评价预留样本（`config.yaml:1`、`config.yaml:26–29`、`strategy.py:310–318`、`strategy.py:352–377`）。
