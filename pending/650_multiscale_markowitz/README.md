# 650_multiscale_markowitz

研究回测，待审查。

## 原始论文

Revant Nayar, Raphael Douady. *Multiscale Markowitz*. 2024. [https://arxiv.org/abs/2411.13792](https://arxiv.org/abs/2411.13792)

论文第 3、4 节提出按持有期分别估计协方差，再按尺度归一并等权平均。第 7 节报告了 2019 至 2024 年的行业轮动和因子轮动实验，采用 125 个交易日的滚动窗口，涵盖 11 只 SPDR 行业 ETF 和另一组 9 只因子 ETF。论文还比较了滑动重叠估计与所有非重叠起点的协方差平均，并假设交易费用可忽略。第 7 节没有给出精确尺度列表、调仓日程或成交细节。

## 策略方法

采用论文的行业轮动最小方差模型。月末以过去 125 个交易日的日对数总回报构造 1、5、21 个交易日的区间回报。对每个尺度 $h$，分别以 $0$ 至 $h-1$ 为区间起点，每组只取完整、互不重叠的 $h$ 日区间。每组单独估计样本协方差，同一尺度下对各组等权平均，再除以 $h$ 得到日尺度的风险矩阵。最后对三种尺度的矩阵等权平均，以 SciPy 求解仅做多、目标权重和为 1 的最小方差组合。各尺度分别估计行业间的协方差，因此周度或月度的共振可以影响权重，即使日度协方差较低。

保留论文的行业池、回溯长度及分相估计。1、5、21 日尺度、月度调仓、开盘成交以及费用都是本次预设。研究限于二阶矩，省略因子 ETF、均值预测、最大夏普分支，以及论文理论部分的目标赫斯特约束和完整多重分形估计。仓库的 089 研究针对另一篇论文，使用跨资产池和滚动重叠收益；这里按 C231 的行业实验逐相位估计协方差，并在同池同成本下做单尺度对照。

## 开源同类实现

检索了 arXiv 论文关联代码入口、GitHub、PyPI、教程、QuantConnect/Quantopian 式笔记本和复现包。精确复现或作者发布的代码 `none found`。检索词包括 `"2411.13792" GitHub code replication PyPI tutorial notebook`、`"Multiscale Markowitz" Nayar Douady code replication`、`"Multiscale Markowitz" QuantConnect Quantopian PyPI` 和 `"portfolio optimization" "multiscale" covariance "Hurst"`。

- **PyPortfolioOpt，MIT。** 阅读了 `sample_cov` 和 `min_volatility`，参考了将风险矩阵估计与优化分开的做法。其示例协方差使用单频收益，本实现按论文估计各尺度的分相协方差，再独立用 SciPy 求解。[协方差源码](https://github.com/PyPortfolio/PyPortfolioOpt/blob/main/pypfopt/risk_models.py) · [优化器源码](https://github.com/PyPortfolio/PyPortfolioOpt/blob/main/pypfopt/efficient_frontier/efficient_frontier.py) · [PyPI 项目及教程索引](https://pypi.org/project/pyportfolioopt/)
- **QuantConnect LEAN，Apache-2.0。** 阅读了 Python 的均值方差组合构建模型，参考了滚动收益窗口和再平衡日程的设计。其默认模型使用单日收益、收益目标和可配置的多空方向，本实现固定为行业 ETF 多头最小方差，并按预设滞后在开盘模拟成交。[组合构建模型源码](https://github.com/QuantConnect/Lean/blob/master/Algorithm.Framework/Portfolio/MeanVarianceOptimizationPortfolioConstructionModel.py)

代码独立编写，以上项目用于研究设计参考。

## 数据、样本与执行

- **数据**　从 yfinance 读取 11 只美国行业 ETF 的公开日线和分配记录。行业池为 XLB、XLC、XLE、XLF、XLI、XLK、XLP、XLRE、XLU、XLV、XLY。BIL 总回报只用于计算超额夏普。数据和首次抓取时间缓存于 `./data_cache/`。
- **样本**　2018-06-19 起下载预热数据；计分区间为 2019-02-01 至 2026-10-30。IS 截至 2024-12-31，OOS 自 2025-01-01 起按实际交易日计分，组合连续持有。配置使用回溯实验设计，OOS 是时间切分。
- **信号和成交**　每月最后一个交易日收盘后计算权重，默认滞后 1 个交易日，于下一交易日开盘用当时的成交参考价和现有资产市值确定数量。收盘价用于当日收盘估值及之后的信号。每边按实际变动名义金额收取 5 bps 费用和 3 bps 滑点。求解扣除摩擦后的可投资金额，确保组合现金余额非负，允许分数份额，无杠杆。
- **价格和分配**　使用 `auto_adjust=False` 下 Yahoo 已做拆股单位归一的开盘和收盘价，不使用供应商的 `Adj Close`。在除息日开盘，仅对上个收盘已持有的份额计入股息及资本利得分配，并在开盘按总回报口径再投入原 ETF。这相当于即时再投入的研究假设，忽略支付日与税务差异。计算使用相对价格和比例，未来拆股对先前价格及每股分配的共同缩放在比率中抵消。
- **基准和口径**　同一行业池每月等权，采用相同日期、滞后、成交及费用。超额夏普以每日组合收益减每日 BIL 收益计算。换手为按开盘组合价值计量的双边名义交易比例，再年化；交易笔数统计有实质名义变动的单标的成交。

## 稳健性与前视自检

`PARAM_COMBOS_TRIED: 4`，包括默认规范和仅跑 IS 的三个对照。将 125 个交易日分别改为 105 或 145 个交易日，并用相同的 125 日窗口另跑只用日频协方差的对照。默认规范事先固定；稳健性对照截断在 IS 边界，只读取 IS 及之前的数据，OOS 逐月滚动更新协方差。

前视检查覆盖四项。信号窗口截止于滞后成交前的指定收盘；改动成交日收盘价的回放只改变了当日估值，当日开盘权重和成交金额保持一致。模型的外部输入为已结束的日线及除息日生效的分配记录，没有财报或宏观数据的发布日期依赖。核对了 2025-12-05 拆股前后的价格单位，并检查了价格与分配同时换算单位时的收益不变性。截断数据至 IS 末尾重算，样本内各月权重与完整回放一致，稳健性实验也在 OOS 前结束。

## 风险与限制

长尺度的每个相位只有少量区间，相邻相位之间共享数据；协方差和最小方差权重仍可能随窗口显著变化，且对急剧变化的行业相关性反应滞后。仅做多最小方差可能集中于防御行业，在上涨行情中落后。开盘价、固定滑点、分数份额和即时分配再投资都是模拟近似，未模拟市场冲击、成交容量及支付结算。现有行业 ETF 阵容固定且在计分前已上市，但回溯采用现存基金及现有数据源，仍可能存在基金存续、行业分类修订及历史报价修订偏差。

## 运行

```bash
/workspace/investment-system/strategies/.venv/bin/python strategy.py
```


## 审查说明

进入仓库前的审查为作者（Codex）自审，不是独立第三方审查。审查记录见 REVIEW_codex_self.md。
