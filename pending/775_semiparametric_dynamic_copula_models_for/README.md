# 775 半参数动态 Copula 组合配置

## 思路

使用三只美国上市、以美元计价的国家和地区股票 ETF：`SPY`（美国）、`INDA`（印度）、`EWH`（香港）。每月用滚动窗口拟合各 ETF 的厚尾收益分布，通过经验 Beta Copula 对同日收益的相依结构建模。以模拟得到的协方差做最小方差配置，组合只做多且目标权重之和为 1。窗口内的组合平均收益估计须达到同池等权组合的窗口内平均收益估计，即论文中的 EWO 约束。

## 来源与实现

**Semiparametric Dynamic Copula Models for Portfolio Optimization**  
Savita Pareek, Sujit K. Ghosh，2025。  
[原始论文](https://arxiv.org/abs/2504.12266)

论文使用 2018 年 4 月至 2025 年 3 月的 Yahoo Finance 日度复权价。美国、印度、香港各选 20 只股票，分别使用 250、245、244 个交易日的窗口，按日或每五个交易日更新。主要方法是拟合偏斜广义 t（SGT）边缘、估计经验 Beta Copula、抽取十万组联合情景，并以情景协方差和 EWO 约束做二次优化。论文按向前平移的重叠窗口评估滚动均值和风险，实证中样本协方差组合在部分区间表现接近；第 5 节将 CVaR 列为后续方向。 [原文第 2–5 节](https://arxiv.org/pdf/2504.12266)

本策略保留经验 Beta Copula、情景协方差和三项组合约束。用 250 个交易日的对数总收益拟合对称 Student-t 边缘，自由度限制在 3 至 60，省去 SGT 的偏度与附加形状参数。单调边缘变换保留秩，因此直接对收益排序，以信号日期和固定种子处理同值。各联合情景共用抽中的历史行，对每只 ETF 从相应秩的 Beta 分布独立采样，再经 Student-t 分位数转换。每次拟合生成 8,192 组情景，EWO 使用同一窗口的样本均值。组合回测以跨市场 ETF 月度调仓后的逐日实际价格变化计量。

## 开源同类实现

- 作者的 R 复现仓库未标明代码许可。阅读了单窗口脚本，参考了以联合情景估计协方差、以历史窗口均值计算 EWO 门槛的设计。这里独立实现 Python 模型与逐日开盘成交模拟，使用自行下载的 ETF 行情。 [作者代码](https://github.com/savitapareek/copula-portfolio-optimization) · [期刊附录](https://jds-online.org/journal/JDS/article/1488/file/14614)
- R `copula` 包采用 GPL-3-or-later。核对了 `empCopula` 的 `rCopula` Beta 平滑分支，确认每个情景共用一条历史秩向量。本实现按论文公式独立计算，遇到并列值用带种子的随机顺序生成整数秩。 [CRAN](https://cran.r-project.org/package=copula) · [R 源码](https://raw.githubusercontent.com/cran/copula/master/R/empCopula.R)
- PyPI 的 Copulae 采用 MIT 许可证。其公开实现的 Beta 平滑用于分布计算，`random()` 直接重抽原始行。本实现显式从各秩对应的 Beta 分布抽样。 [PyPI](https://pypi.org/project/copulae/) · [Python 源码](https://copulae.readthedocs.io/en/latest/_modules/copulae/empirical/empirical.html)
- QuantConnect 的 Copula 示例用滚动窗口拟合双变量模型，用于相对价值期权示例。本策略将滚动拟合用于多资产协方差估计和纯多头 ETF 配置。也用 `Quantopian rolling empirical beta copula portfolio optimization` 检索社区笔记，未找到该论文的对应实现。 [QuantConnect 教程](https://www.quantconnect.com/docs/v2/writing-algorithms/machine-learning/popular-libraries/copula)

## 数据、成交与前视自查

- 行情由 `yfinance` 下载公开 Yahoo Finance 日线，缓存于 `data_cache/`。配置行情区间为 2018-04-01 至 2026-10-31，实际交易日覆盖 2018-04-02 至 2026-10-30。主回测从 2019-06-03 开盘开始，之前的行情用于预热。缺失价格会中止回测。 [yfinance 行情接口](https://github.com/ranaroussi/yfinance/blob/main/yfinance/multi.py)
- **信号滞后与成交**。每月最后一个交易日收盘后按该日及此前的数据生成权重。默认在下一交易日开盘成交。先用开盘价计量旧仓和可用资金，再按目标权重及双向摩擦预算确定碎片份额。当天收盘价用于成交后估值。每笔买入或卖出按成交额计 5 基点成本及 5 基点滑点，仓位和现金均非负。未调仓期间仓位随行情自然漂移。
- **数据可用时间**。信号只用美国上市标的已经结束的日线。印度、香港的市场敞口由当时已经成交的美国 ETF 价格反映。模型输入仅含价格及当时已到除息日的分配；发行方的分配日程将公告、除息、付款列为独立事件。BIL 只用于计算日度超额夏普。历史日线为抓取时版本，数据源可能事后更正行情。 [iShares 分配日程](https://www.ishares.com/us/literature/shareholder-letters/isharesandblackrocketfsdistributionschedule.pdf) · [State Street 分配说明](https://www.ssga.com/us/en/intermediary/resources/documents/etf-dividend-distributions)
- **拆股与复权**。使用 Yahoo 已按拆股调整的开盘价、收盘价和分配金额。每笔分红或资本利得分配按除息日开盘价向前构建总收益序列，开盘和收盘共用当日换算因子。旧仓吸收当日分配的总收益，开盘成交的新仓从该开盘价开始计收益。这是除息日再投资近似，现金到账日期和税费未建模。
- **样本内外隔离**。样本内为 2019-06-03 至 2025-04-30，样本外为 2025-05-01 至 2026-10-30。边界晚于原始预印本发布，默认设置和对照在回测前固定。稳健性分支只读取样本内截面。主策略逐月向前滚动拟合，样本外起点延续已有组合及其现金。样本外日期属于历史回测划分。
- **幸存者偏差**。这三只 ETF 在样本开始前已经上市，但使用了事后选定的固定存续篮子，存在基金与地区选择偏差。指数历史成分的变化由基金价格反映。

## 稳健性与指标

总计运行 5 组策略设定。官方设定固定使用 250 日窗口；225 日与 275 日分别测试窗口敏感性。另用同一约束下的样本协方差替代 Copula 情景协方差，以及将成本和滑点各提高到 10 基点。四项对照只在同一段样本内运行。固定的同池月度等权基准使用相同开盘成交、成本和滑点，单独报告各区间表现。

收益按日复利，年化按 252 个交易日计。超额夏普用相对于 BIL 的日收益差计算。每日换手用双向成交额除以成交前开盘组合价值，区间换手为每日换手之和。交易次数按实际调整的标的逐笔计数。

## 风险

联合下跌样本稀少，滚动窗口难以及时反映突变。对称 Student-t 会忽略单资产收益偏度；窗口内均值噪声可能使 EWO 约束推高集中度。美国上市海外 ETF 有汇率、基础市场不同步、盘初价差与折溢价风险，固定基点难以体现压力时的实际冲击。

## 运行

在本目录执行以下命令。输出包含数据抓取时间、样本内稳健性、样本内外与全区间指标，最后一行是 `RESULTS_JSON`。

```bash
/workspace/investment-system/strategies/.venv/bin/python strategy.py
```


## 审查说明

进入仓库前的审查为作者（Codex）自审，不是独立第三方审查。审查记录见 REVIEW_codex_self.md。
