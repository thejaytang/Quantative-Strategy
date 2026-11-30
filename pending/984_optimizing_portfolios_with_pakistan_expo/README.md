# 984_ optimizing_portfolios_with_pakistan_expo

研究状态为待审查。

## 研究思路与来源

原文为 *Optimizing Portfolios with Pakistan-Exposed ETFs: Risk and Performance Insight*，Ali Jaffri、Abootaleb Shirvani、Ayush Jha、Svetlozar T. Rachev、Frank J. Fabozzi，2025 年。预印本采用 arXiv 非独家传播许可，期刊版本采用 CC BY 4.0。[arXiv 预印本](https://arxiv.org/abs/2501.13901) · [期刊版本](https://www.mdpi.com/1911-8074/18/3/158)

原文第 2–4 节以等权 ETF 组合为基准，比较历史样本优化与动态情景优化。动态方法逐窗口拟合 ARMA(1,1)-GARCH(1,1)，用 Student t 创新项和多变量 copula 构造下一日联合收益情景，比较最小方差、不同置信水平的 CVaR 和切点组合。原文数据段列出 2016 年 1 月至 2020 年 12 月，但图表和摘要另外报告了延伸至 2024 年的不同区间。本回测采用期刊版历史优化图的起止日期。

本实现保留联合情景、动态波动率、95% CVaR 和同池等权基准。用逐日 EWMA 估计波动率，将单日收益除以上一收盘计算的波动率，保留每个历史交易日各 ETF 冲击的横截面配对。将最近 252 个交易日的标准化冲击去均值，再按信号日更新后的波动率缩放，并加回向全池均值收缩的近期平均收益。通过线性规划最小化预测的一日 CVaR，同时要求预测收益达到当期等权组合的预测收益，单只 ETF 权重上限为 35%，仅做多。EWMA 衰减系数为 0.94，横截面均值收缩比例为 75%。参数依据原文的风险目标与事先设定的研究约束固定。

## 开源同类实现

- PyPortfolioOpt（MIT）。阅读 `EfficientCVaR.min_cvar` 与 `efficient_return`，参考损失阈值、超额损失和预测收益下限的约束结构。本实现自行使用 SciPy HiGHS 求解，并在逐月信号日先构造条件情景。[实现](https://github.com/PyPortfolio/PyPortfolioOpt/blob/main/pypfopt/efficient_frontier/efficient_cvar.py) · [许可证](https://github.com/PyPortfolio/PyPortfolioOpt/blob/main/LICENSE)
- Riskfolio-Lib（BSD-3-Clause）。阅读 `Portfolio.optimization` 的历史情景 CVaR 分支，核对损失变量符号及尾部概率的定义。本实现使用预设的等权收益下限与独立的次日开盘模拟。[实现](https://github.com/dcajasn/Riskfolio-Lib/blob/master/riskfolio/src/Portfolio.py) · [许可证](https://github.com/dcajasn/Riskfolio-Lib/blob/master/LICENSE.txt)
- 本文作者的公开复现代码未找到。以论文标题、`2501.13901`、`Jaffri Pakistan ETF` 搭配 `GitHub`、`replication package`、`Zenodo`、`QuantConnect`、`Quantopian` 检索；用 `PyPI PyPortfolioOpt EfficientCVaR` 和 `PyPI Riskfolio-Lib CVaR` 查询通用实现。仅参考方法，自行编写代码。

## 数据与回测

- 数据来自 Yahoo Finance，经 yfinance 下载美元日频开盘价、收盘价和分配事件。缓存保存未经研究处理的下载表及 UTC 下载时间。策略池取自原文表 3 的八只基金，包含 VWO、IEMG、EEM、EEMV、EEMS、EWX、VXUS、VT。BIL 仅用于计算超额夏普率，以其实现的日总收益近似短期无风险回报。[Yahoo 历史数据说明](https://help.yahoo.com/kb/finance/historical-prices-adjusted-close-sln2311.html)
- 行情从 2016-01-01 请求，绩效期为 2019-11-13 至 2024-01-19（含）。IS 至 2021-11-30（含），OOS 自 2021-12-01 起。分界参考 MSCI 在 2021 年 11 月的市场分类调整。正式路径在分界处延续原有头寸及待结算分配，OOS 继续用当时可获得的历史数据更新联合收益情景。[MSCI 公告](https://app2.msci.com/webapp/index_ann/DocGet?format=html&lang=en&pub_key=Q2cPHtWkFlk%3D)
- 从样本首日及此后每月首个美股交易日收盘生成目标，下一交易日开盘撮合。用撮合日开盘价、可用现金及开盘标记后的现有头寸计算成交数量。每笔买卖按成交金额计 5 bps 交易成本及 5 bps 滑点，买卖在同一开盘撮合，费用由组合支付，现金余额非负。基准使用相同策略池、调仓日期及费用。
- yfinance 使用 `auto_adjust=False`。开盘和收盘采用 Yahoo 的拆股统一计量口径，不用当日收盘价或复权因子计算开盘成交。信号和 BIL 日收益使用收盘价格加当日每份现金分配。组合在除息日收盘对原持有份额确认应收，统一延迟 30 个交易日结转现金，下一个开盘起可动用。
- 样本敏感性共 7 套策略参数，含 1 套正式参数和 6 套仅 IS 的检验。分别改用 189 和 315 日窗口、92.5% 和 97.5% CVaR、双倍成本和滑点，以及用未缩放的历史冲击取代 EWMA 情景。等权基准独立计算。正式结果始终来自配置中的默认参数。
- 年化以每年 252 个交易日计，回撤以各期起始资金为初始高点候选，换手为每次双边成交额除以开盘时可投资资产值后求和。成交数统计每只 ETF 每次实际买入或卖出的一条腿。

运行命令

```sh
/workspace/investment-system/strategies/.venv/bin/python strategy.py
```

## 前视自查

- 信号边界为信号日收盘，默认下一交易日开盘使用目标。开盘规模计算在本日收盘标记前完成。
- 价格和分配按美国交易日使用，除息日分配数据参与当天收盘信号，分配在模拟结算前不能用于买入。无宏观数据、事后基金成分或其他需发布日期对齐的信号输入。BIL 只在事后绩效计算使用。
- 拆股在 Yahoo 历史价格和每份分配的统一计量口径内处理。单份价格缩放会被收益比例和按金额确定的成交数量抵消。现金分配单列，市价和成交不使用 `Adj Close`。
- 正式参数在运行前固定。敏感性路径在 IS 末日截断，整个 OOS 路径独立于敏感性结果。
- 自查重跑确认截断至 IS 的信号权重及逐日结果与正式路径对应部分一致。改变首次成交日的收盘价，开盘成交的目标和换手保持一致。另检查价格缩放、除息日卖出的收款权归属、分配结转时点与非负现金。

## 已知缺陷与局限

- 无独立非作者审查
- 基金池由事后发表的表 3 和现有历史覆盖构成，存在幸存者偏差和资产池选择偏差。Yahoo 对已清算的 PAK、FM 的历史下载无有效记录。这里衡量的是存续基金池的整体分散风险，无法单独识别巴基斯坦敞口的贡献。MSCI 在 2021 年将巴基斯坦移至前沿市场，基金的国别权重可能微小、随时间改变或为零。FTSE 的调整时点也不同。[PAK 清算公告](https://www.sec.gov/Archives/edgar/data/1432353/000143235324000016/R2.htm) · [FM 清算公告](https://www.sec.gov/Archives/edgar/data/930667/000119312524286769/d917051d497.htm) · [MSCI 公告](https://app2.msci.com/webapp/index_ann/DocGet?format=html&lang=en&pub_key=Q2cPHtWkFlk%3D) · [FTSE 公告](https://research.ftserussell.com/products/index-notices/home/getnotice/?id=2612934)
- IS/OOS 分界是历史回顾性选取，OOS 包含市场制度变化。单次划分、少量极端样本及基金回报高度相关，都会影响模型比较。EWMA 与滚动经验冲击可能低估未出现过的共同尾部事件。
- 省略了原文的 ARMA-GARCH 参数拟合、Student t 与 copula 仿真、逐日再优化、做空、切点组合、全量基金池、PAK 和道指比较，以及 Hill 尾部估计和 Huber 回归。结果是方法变体，自用配置与论文规格的差异限制直接比较。[原文](https://arxiv.org/abs/2501.13901)
- 报价和分配数据是下载时的修订后历史记录，未使用逐时点快照。开盘价为日线记录，以零碎份额模拟同步成交，采用固定费率，未计订单簿深度、冲击、税费、支付日差异、申赎限制及实际交易结算。应收分配按面值计价，闲置现金不计息。BIL 是带有基金费用和小幅价格波动的无风险替代序列。


## 审查说明

进入仓库前的审查为作者（Codex）自审，不是独立第三方审查。审查记录见 REVIEW_codex_self.md。
