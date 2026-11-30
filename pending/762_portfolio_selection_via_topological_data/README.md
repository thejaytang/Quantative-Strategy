# 762_portfolio_selection_via_topological_data

## 研究思路

用股价涨跌的时间序列形态辅助分散持仓。每月取各股最近 126 个交易日的复权日对数收益，按两交易日间隔作时延嵌入，生成三维点云。每只股票的点云均匀抽取至多 32 个点，欧氏距离按该点云直径缩放。计算 Vietoris–Rips 过滤的第一维持续同调（H₁），将环的出生尺度和寿命转换为固定网格上的高斯持续图像，权重与寿命成正比。

用 Ward 层次聚类把持续图像分为 11 簇，每簇按同一历史窗口内的简单日收益夏普比率选至多两股，排序的无风险收益基准为零。以所选股票最近 63 个交易日的简单日收益估计 OAS 收缩协方差，求全额投资、只做多、单股目标上限 18% 的最小方差权重。

## 原论文

*Portfolio Selection via Topological Data Analysis*，Petr Sokerin, Kristian Kuznetsov, Elizaveta Makhneva, Alexey Zaytsev，2023。[arXiv:2308.07944](https://arxiv.org/abs/2308.07944)

原文以标普 500 股票市场价格为样本，分别使用 2012–2013、2015–2016、2018–2019 训练，并在 2014–2017、2017–2019、2020–2022 测试。训练段生成嵌入、聚类及选股，测试段按月滚动更新 Markowitz 权重。原文比较持续条形码统计、持续景观、持续图像及其他嵌入，并报告两种聚类方法中风险表现较好者。正文没有给出行情供应商、历史成员规则、开盘成交模型或可用于逐项复制的全部嵌入和优化参数。

本研究保留 H₁ 持续图像、11 簇、簇内夏普排序和最小方差组合。在每月收盘信号时用截尾的历史窗口重做完整流程。Ward 聚类、点云抽样和尺度、图像网格、协方差收缩和仓位上限均为固定的实现选择。候选描述中的标普 100 方向用历史 OEF 披露落实，选股池缩为披露中最大的 30 家发行人。[原论文方法和实验](https://arxiv.org/html/2308.07944)

## 开源同类实现

- QuantConnect《Portfolio Construction Using Topological Data Analysis》展示按 ETF 披露权重选取大盘股并按期重建拓扑簇，其实现用 Mapper、PCA/UMAP、DBSCAN 和簇间分层等权。本研究参考其以拓扑分群建立股票组合的流程，沿用原论文的个股 H₁ 持续图像、簇内排序和最小方差配置。页面代码仅作阅读参考，自行实现。[QuantConnect 研究帖](https://www.quantconnect.com/research/18987/portfolio-construction-using-topological-data-analysis/p1)
- Persim（MIT）教程展示从出生与死亡坐标转换到出生与寿命坐标、按持续性加权及二维高斯像素化。本研究采用统一的预设图像网格而无需对图像范围进行拟合，独立实现 H₁ 边界约简和像素积分，使用现有 SciPy 环境。[Persim 教程](https://persim.scikit-tda.org/en/latest/notebooks/Persistence%20images.html) · [PyPI 与许可](https://pypi.org/project/persim/) · [Persim 源码](https://github.com/scikit-tda/persim)
- `tda-market-crashes`（MIT）展示了公开日线与滚动 Vietoris–Rips 持续同调的组合，目标是衡量指数压力。本研究用每只股票自己的时延点云进行横截面选股，未采用其代码或压力信号。[GitHub](https://github.com/khshalnuaimi/tda-market-crashes)

论文作者实现或直接复现包 `none found`。检索词包含 `"Portfolio Selection via Topological Data Analysis" Sokerin Github 2308.07944 code replication`、`Sokerin QuantConnect Quantopian notebook` 和 `persistence images PyPI stock portfolio`。以上链接供研究追溯，策略未复制外部代码。

## 数据与执行

- 股票池使用 2019-12-31 的 iShares S&P 100 ETF（OEF）公开投资明细，申报于 2020-02-27。按公开市值合并同发行人普通股类别后排名，每个发行人用报告中市值最大的类别，故 Alphabet 用 GOOGL。META 为原 FB 同一 A 类证券的 Yahoo 历史代码。申报后才生成首个信号。[OEF 明细](https://www.sec.gov/Archives/edgar/data/1100663/000175272420038658/NPORT_8291203341512987.htm) · [申报目录](https://www.sec.gov/Archives/edgar/data/1100663/000175272420038658) · [FB 改码公告](https://www.sec.gov/Archives/edgar/data/1326801/000132680122000070/may312022-exhibit991.htm)
- 行情来自 Yahoo Finance 的免费日线，经 yfinance 下载并缓存至 `data_cache/`。行情预热自 2019-01-01。回测区间为 2020-04-01 至 2025-12-31，样本内截至 2023-08-31，样本外自 2023-09-01 起，晚于论文首次公开日期 2023-08-15。各段均以实际交易日计。SPY 作买入持有总回报基准，首次入场与策略同日并扣相同费率。BIL 的同期复权日收益只用于超额夏普。
- 每月第一个交易日收盘生成信号，默认在下一交易日开盘成交。数量按开盘价格和开盘组合价值确定，先卖后买，买入规模受现金和双边摩擦约束。每笔买卖按名义成交额扣 5 bp 成本及 5 bp 滑点。使用分数股，现金余额不计利息。未模拟成交量、市场冲击或税收。
- `auto_adjust=False`。信号用 `Adj Close` 的相邻日收益。开盘成交和收盘估值采用 Yahoo 已统一拆股尺度的 `Open` 和 `Close`。从相邻两日复权因子的变化推算每股现金分配，按隔夜持有的份额在除权日收盘入账。分配不用于当日开盘买入。Yahoo 以拆股式调整表达的分拆仍按其历史序列处理。

## 前视自查与稳健性

- **信号和成交时序**　所有特征、排序及风险估计均截断在信号日收盘。开盘成交只使用延后的目标、上次已知现金和当日开盘价，成交日的收盘报价只用于成交后的估值和分配。
- **数据可得时间**　静态名单来自样本开始前已公开的报告。股价使用交易日收盘后可见的日线，无财务发布值或宏观数据输入，BIL 仅作同期绩效比较。
- **拆股及复权**　成交以一致拆股尺度计价。未来事件共同缩放对应区间时，历史收益和名义成交额保持不变，股数随拆股单位相应换算。现金分配按隔夜份额归属，遇 Yahoo 复权数据缺口则终止回测。
- **样本内外**　稳健性变体只在样本内运行，包含 105 和 147 个交易日窗口、10 和 12 簇、双倍成本及滑点。默认参数在样本外前固定，逐月滚动模型可使用样本外当时已经观测到的日线。样本外段承接样本内末日仓位。共 `PARAM_COMBOS_TRIED: 6`，包含默认规格及五项变体。

自查时改动首笔成交日所持股票的收盘价，目标权重和开盘成交数量一致，日末估值随之变化。另行比较了截尾信号、拆股尺度换算、除权日分配及样本内调仓日历。

完整固定名单来自当时的公开披露，未使用今天的指数成员或按未来行情完整度逐股筛选。该名单不随历史进出指数变动，对当时的特大市值股存在偏好，并且 Yahoo 的历史公司行动处理存在修订风险。集中持仓、拓扑分群漂移、估计误差和开盘跳空均可能影响表现。以分数股成交及除权日末入账简化了实际成交和现金分派时点，结果不能直接推广至全体标普 500 股票。

年化指标按 252 个交易日计算。超额夏普使用策略与 BIL 的逐日收益差及其波动率。换手率为每日买卖名义金额之和除以当日开盘组合价值后年化，成交笔数按有实质成交金额的股票逐笔累计。

## 复现

```bash
/workspace/investment-system/strategies/.venv/bin/python strategy.py
```

已回测，待审查。[正式运行日志](logs/official_backtest.log)


## 审查说明

进入仓库前的审查为作者（Codex）自审，不是独立第三方审查。审查记录见 REVIEW_codex_self.md。
