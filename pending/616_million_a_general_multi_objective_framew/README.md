# 616_ million_a_general_multi_objective_framew

研究回测，待审。策略每月为九只美国行业 ETF 预测收益并排序，再以最小方差组合为另一端点，将配置调整至可达的目标风险。策略限于纯多头和全额投资，单只 ETF 的目标权重上限为 30%。

## 论文来源

**MILLION: A General Multi-Objective Framework with Controllable Risk for Portfolio Management**  
Liwei Deng, Tianfu Wang, Yan Zhao, Kai Zheng，2024。[arXiv 原文](https://arxiv.org/abs/2412.03038)

原文第 3 节用 20 日技术指标序列、LSTM、跨资产注意力和历史协方差构造组合权重。训练同时使用组合目标、个别资产的收益预测误差与两两排序损失。组合目标分别考察累计收益、夏普比率和下行风险。风险控制阶段沿模型组合与最小方差组合之间的线段插值，还提出了同一估计风险下寻找较高收益的迭代改进。[PVLDB 正文](https://www.vldb.org/pvldb/vol18/p466-zheng.pdf)

原文第 4 节用 FinRL 处理美国股票日线。DOW30 与 NAS100 的样本分别含 28 只及 78 只股票，从 2009 年开始训练，测试分别约为 2019 年及 2020 年的一年，训练阶段末年用于选模。Crypto10 是独立实验，行业 ETF 方案只需要股票市场行情。原文主要实验将交易费设为零。插值精度基于估计协方差，目标须在两个端点的风险区间内。插值后的权重也可能远离有效前沿。[论文实验与方法](https://arxiv.org/html/2412.03038v1)

## 策略实现

1. **预测与配置**。使用 60 个交易日的总收益动量、实现波动率，以及个别资产波动率相对行业池当日均值的比率。将最近 756 个标签已到期的日期汇总为面板，在每次信号生成时重新拟合标准化与岭回归。标签从计划成交日开盘起，覆盖 21 个交易日，最后一天收盘结束。拟合同时惩罚绝对收益预测误差与同日资产之间的预测差值误差。后者以去截面均值后的残差平方计算，等价于按比例汇总所有资产对的差值误差平方；这是对原文排序损失的线性近似。按预测收益降序填满权重上限，得到预测收益最大的端点。
2. **风险插值**。用截至当月信号日的 126 个日收益估计协方差，对角收缩系数为 10%。通过 SLSQP 求同一权重约束下的最小方差端点。沿两个端点之间的权重线段求解二次方差达到 13% 年化波动率对应的交点。目标在可达区间之外时采用相应端点。

本实现保留预测、截面相对收益和风险插值三部分，使用行业 ETF、线性模型和月频调仓。原文的深度网络、组合损失端到端训练、自适应损失权重和非凸组合改进未复现。参数在回测前固定，均为这一简化方案的配置值。

## 开源同类实现

- **MILLION 作者代码**。阅读了 `dataset.py`、`config.py`、`model.py`、`train.py`、`interpolation_plot.ipynb` 和 `improvement_plot.ipynb`。数据加载器以历史收盘窗口计算协方差，插值本用同日协方差求最小方差端点，并在两个端点之间组合权重。这里明确按日期切出已到期标签，以收盘生成信号，下一期在开盘另行撮合。作者仓库未声明代码许可证，仅参考方法。[MILLION 作者仓库](https://github.com/LIWEIDENG0830/MILLION)
- **PyPortfolioOpt（MIT）**。阅读了 `EfficientFrontier.min_volatility` 与 `efficient_risk`，对照全额投资约束与方差的二次形式。该包可以在风险上限下直接优化预期收益。本实现用 SciPy 求一个受限最小方差端点，随后沿论文的两端点插值。[PyPortfolioOpt 源码](https://github.com/PyPortfolio/PyPortfolioOpt) · [PyPI 包](https://pypi.org/project/pyportfolioopt/)
- **QuantConnect Research（Apache-2.0）**。阅读了均值－方差示例中用 SLSQP 计算最小波动及有效前沿的部分。这里采用滚动收益窗口、预先固定的权重上限和以开盘为基准的逐日现金模拟。[QuantConnect 研究笔记本](https://github.com/QuantConnect/Research/blob/master/Analysis/03%20Mean-Variance%20Portfolio%20Optimization%20.ipynb)
- **FinRL（MIT）**。股票示例用 `YahooDownloader` 下载公开的 DOW30 价格。这里直接用 yfinance 下载 ETF，独立构建特征和回测数据。[FinRL 股票数据教程](https://finrl.readthedocs.io/en/latest/tutorial/Introduction/MultipleStockTrading.html)

用 `2412.03038 MILLION portfolio implementation replication GitHub PyPI QuantConnect Quantopian`、`Controllable Risk for Portfolio Management MILLION implementation tutorial replication` 和 `portfolio target volatility linear interpolation minimum variance` 检索论文代码、教程、复现包、研究笔记本及 PyPI。论文的直接实现只找到作者代码。上述参考项目的源代码均未复制。

## 数据与执行

- 免费行情来自 yfinance。资产池由样本开始前已上市的九只早期 Select Sector SPDR ETF 组成。SPY 在样本首日开盘一次建仓，支付相同成本，此后持续持有。BIL 的同日日总收益仅用于计算超额夏普，闲置现金未计息。缓存存放于 `data_cache/`，日志打印实际下载时间。[早期基金清单](https://www.sec.gov/Archives/edgar/data/1064641/000095012311056315/b85510a1nvcsrs.htm)
- 行情预热从 2007-06-01 开始。样本内为 2012-01-03 至 2024-12-31，样本外为 2025-01-02 至 2026-10-30。跨越切分日时延续原组合。
- 默认在每月最后一个交易日收盘形成信号，下一交易日开盘撮合。以当日开盘估值确定目标分数单位，成交金额单边计 3 bp 手续费和 2 bp 滑点；同次重配的卖出所得可用于买入，预留双向摩擦，现金余额须非负。成交日收盘只用于之后的估值或后续信号。
- 行情为 yfinance `auto_adjust=True` 的拆股与分配调整日线。估值以调整开盘／前收盘和调整收盘／当日开盘两个比例推进。该口径近似在除息日计入并再投资分配，忽略实际到账时差。换手率为双向实际模拟成交额除以当次开盘资产价值的年化比例，笔数按 ETF 的实际模拟增减计。

## 前视自检

- **信号滞后**。动量、波动率和协方差窗口截至信号日收盘。调仓只在滞后交易日开盘，先对旧组合计隔夜表现，再按开盘大小计算交易和费用，最后用新组合计算日内表现。
- **数据发布时间**。模型只读取截至信号日收盘已知的行情及标签。标签结束收盘超过信号时点时，整行标签排除。模型没有财报或宏观输入，BIL 只用于事后计量。
- **拆股和分配**。对同一标的，未来生效事项对更早报价施加的共同缩放因子在相邻比例内抵消。对照了未做分配复权的日线，跨日复权因子变化在报价精度内符合以昨收与当日生效分配计算的比例。模型与成交计算不用跨资产的绝对价格水准。数据源仍可能事后修订记录。
- **样本隔离**。标准化、斜率与协方差逐次按当时数据更新。样本外允许使用当时已到期的历史标签。参数全程固定，稳健性只运行截断至样本内的行情。代码核对全期默认运行在切分日前的逐日结果与独立样本内运行完全一致。

## 稳健性与局限

`PARAM_COMBOS_TRIED: 6`。默认方案加五个单变量对照。动量窗口改为 45 或 75 个交易日，目标波动率改为 11% 或 15%，以及将手续费和滑点一同加倍。对照只输出样本内指标，正式 `RESULTS_JSON` 使用默认方案。

固定行业池避免按今日个股成分筛选历史标的，但仍有基金存续偏差。资产池不含后来推出的行业 ETF，行业分类和指数构成也会变化。截面收益预测存在估计误差，重叠标签会降低有效样本量，行业相关性在压力期可能突变。风险目标是信号日的估计值，无法约束实际波动或期间回撤。线性费用、分数单位和开盘成交简化了价差、市场冲击、税费及流动性。

## 复现

在本目录运行以下命令。输出包含数据下载时间、复权口径、样本内敏感性、策略与 SPY 的样本内外及全期指标。最后一行为 `RESULTS_JSON`。

```bash
/workspace/investment-system/strategies/.venv/bin/python strategy.py
```


## 审查说明

进入仓库前的审查为作者（Codex）自审，不是独立第三方审查。审查记录见 REVIEW_codex_self.md。
