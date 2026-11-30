# 597 成交量加权方差与行业风险配置

已回测，待 Gatekeeper 审查。仅供研究。

## 论文与研究思路

Victor Olkhov（2025），*Market-Based Variance of Market Portfolio and of Entire Market*。[arXiv](https://arxiv.org/abs/2510.13790)

论文第 3–5 节区分两种成交序列。对固定持股组合，先按所持份额与窗口内市场成交量之比缩放各证券的每笔成交，再合成组合的成交量与成交金额。对整个市场，直接加总各证券实际成交。附录 A 的均值使用一阶成交量权重，方差使用二阶成交量权重，并在成交量恒定时退化为普通总体方差。附录 D 用两证券理论例子说明，市场成交与组合风险可以出现分歧。论文没有实证样本、模型训练或回测参数。[论文全文](https://arxiv.org/pdf/2510.13790)

论文第 8 节允许先按较长时间间隔汇总成交金额和成交量，也指出窗口长度须结合组合规模和市场深度，成交额与成交量的预测受宏观环境约束。这里以 ETF 的日收盘总回报和日成交量近似逐笔交易信息。日收盘回报替代了论文以固定起点计算的成交回报，SPY 的交易代理宽基市场，行业篮子的风险代理以等权政策权重替代固定份额。日度代理无法观测逐笔成交金额或真实日内 VWAP，论文的市场冲击条件也未进入回测。[论文第 8 节及附录 A](https://arxiv.org/pdf/2510.13790)

每月最后一个交易日收盘后，取最近 45 个交易日。每只行业 ETF 每天的成交量除以该行业在同一窗口的累计成交量，再乘以等权政策权重。把各行业的缩放后成交量在每天相加，得到组合成交量代理 `v`，并用当天各行业的缩放后成交量合成当日回报 `r`。SPY 独立使用自身成交量与回报。两个代理分别以 `sum(v*r)/sum(v)` 为中心，以 `sum(v²*(r-中心)²)/sum(v²)` 估计日方差，再按 252 个交易日年化波动率。权益权重为 `12% / max(12%, 行业篮子波动率, SPY 波动率)`。权益部分等分给行业 ETF，其余配置短期国库券 ETF BIL。45 日、12% 及月度配置是本研究的预设参数。

## 开源同类实现

Olkhov 论文的配套实现与复现包：none found。查阅 arXiv 及作者的 MPRA 存档，并组合检索 `2510.13790 replication code GitHub`、`Olkhov market-based variance implementation`、`volume-weighted return covariance rolling Python PyPI`、`volatility targeting monthly QuantConnect Quantopian notebook` 和 `Moreira Muir volatility managed portfolios replication`。[arXiv 论文页](https://arxiv.org/abs/2510.13790) · [MPRA 存档](https://mpra.ub.uni-muenchen.de/126487/)

- NumPy 的 `cov`（BSD-3-Clause）示范了加权中心、加权偏差积和归一化。普通加权协方差用同一组观测权重做中心和偏差积。本研究按论文附录 A 分别使用一阶和二阶权重，并独立编写计算过程，调用 NumPy 的基础数组运算。[说明](https://numpy.org/doc/stable/reference/generated/numpy.cov.html) · [源码](https://github.com/numpy/numpy/blob/v2.5.0/numpy/lib/_function_base_impl.py) · [许可证](https://github.com/numpy/numpy/blob/main/LICENSE.txt)
- Melih Cin 的 Moreira–Muir 复现（MIT）将滚动方差滞后一日，并只用历史训练折估计缩放常数。借鉴计算风险和执行仓位的时间划分。本研究使用固定波动率目标、双成交量代理和 ETF 次日开盘模拟，源码、因子数据及公布收益均未引入。[源码](https://github.com/melihgiray/quant-research-system/blob/main/quant_system/replications/volatility_managed.py) · [许可证](https://github.com/melihgiray/quant-research-system/blob/main/LICENSE)

## 数据与模拟成交

- 通过 yfinance 抓取 Yahoo Finance 的免费日线开盘价、收盘价、成交量和公司行动，快照及抓取时间保存在 `data_cache/`。权益篮子使用 XLB、XLC、XLE、XLF、XLI、XLK、XLP、XLRE、XLU、XLV、XLY。基准为同期首日开盘买入并持有 SPY，超额 Sharpe 以 BIL 总回报为参照。[yfinance](https://pypi.org/project/yfinance/)
- 行情预热从 2018-07-02 开始，此时 11 只行业 ETF 均已上市。评估期为 2019-01-02 至 2025-11-28，样本内止于 2021-12-31，样本外始于 2022-01-03。结束日取 2025 年 12 月多只行业 ETF 拆股前的最后一个月末。样本外为历史时间切分，相当一段早于论文发布。[拆股公告](https://investors.statestreet.com/investor-news-events/press-releases/news-details/2025/State-Street-Investment-Management-Announces-Share-Splits-for-Five-Select-Sector-SPDR-ETFs/default.aspx)
- 月末收盘信号滞后一个交易日。模拟按成交日开盘价和开盘组合价值计算数量，先卖后买，费用 2 bps、滑点 3 bps，买卖各按成交金额收取。若扣费后资金不足，按比例缩减买入，现金保持非负。允许零碎份额，期末按持有资产市值计量。换手率为买卖成交金额之和除以成交前开盘组合价值后年化，成交笔数按每只 ETF 的单侧成交计。
- 下载使用 `auto_adjust=False`，采用 Yahoo 的拆股调整开盘、收盘报价，现金分派在除息日开盘按同一价格口径再投资，以此构造前向总回报单位。成交量用原序列，每只行业先在自身窗口内归一化，SPY 权重也在自身窗口内归一化。程序拒绝有拆股的样本，避免在同一窗口混用拆股前后的成交量单位。股息按除息日开盘再投资是总回报估值假设，实际支付时间和税费可能不同。

## 稳健性与前视检查

`PARAM_COMBOS_TRIED: 7`。正式规格加六个纯样本内对照。分别把窗口改为 35 或 55 日，把目标波动率改为 10% 或 14%，用恒定成交量重算两个方差代理，并测试每侧 6 bps 费用加 9 bps 滑点。每个变体只改所列条件。正式规格预先给定，样本内对照未参与选参。

- **信号滞后**　只用截至月末收盘的尾部窗口。月末由交易日历确定，滞后后的开盘才发生模拟成交。当日收盘只用于收盘估值及此后信号。
- **发布时间**　信号输入为已完成交易日的收盘价和成交量，假设在下一交易日开盘前可得。开盘估值使用当日开盘价、前收盘价和已生效的除息分派。没有宏观数据或其他需另设发布滞后的信号。
- **拆股与复权**　成交日开盘总回报单位不引用该日收盘或 Yahoo 的 `Adj Close`。同一 ETF 在窗口内的价格、现金分派或成交量如果因样本之后的公司行动整体换算，价格比率和窗口内相对成交量会抵消该因子。实测区间的公司行动字段无拆股。
- **样本隔离**　敏感性只读取截至样本内截止日的数组。正式路径按时间连续运行，样本外承接截止日既有仓位，可使用此前已发生的行情，没有在切分点重拟合。

实测复核中，截断样本外数据后，样本内信号及逐日结果一致。改变首个样本外成交日的收盘价和成交量，仍得到相同的开盘估值、目标及成交。对每只 ETF 的价格与分派同比缩放、对成交量按标的整体缩放，信号也保持一致。

## 风险

固定的现存 ETF 池仍有幸存者及标的选择偏差，未纳入退市基金，历史行业分类和覆盖范围也可能变化。SPY 的基金份额成交量反映其自身流动性和申赎相关活动，无法覆盖美国股票逐笔成交。缩短交易时段、资金流及大宗成交可改变代理的权重。成交量平方加权会放大少数高量日的影响，月度调仓和隔夜跳空也会导致实际波动率偏离目标。BIL 有利率、市场价格和分派再投资风险，固定基点滑点无法反映真实开盘深度与规模约束。Yahoo 的历史数据可能修订。

## 复跑

在本目录执行以下命令。脚本打印样本内、样本外、全期及 SPY 基准指标，最后一行为 `RESULTS_JSON`。

```bash
/workspace/investment-system/strategies/.venv/bin/python strategy.py
```


## 审查说明

进入仓库前的审查为作者（Codex）自审，不是独立第三方审查。审查记录见 REVIEW_codex_self.md。
