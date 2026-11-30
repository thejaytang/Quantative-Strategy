# 765_ portfolio_selection_via_topological_data

研究回测，待 Gatekeeper 审查。

## 原论文与策略思路

**Portfolio Selection via Topological Data Analysis**，Petr Sokerin, Kristian Kuznetsov, Elizaveta Makhneva, Alexey Zaytsev，2023。[arXiv:2308.07944](https://arxiv.org/abs/2308.07944)

论文把美股价格变动做时间延迟嵌入，计算 Vietoris–Rips 持续同调，再用持续图像、持续景观或条形码统计量表示每只股票。论文比较 K-means 和凝聚聚类，采用 11 簇并按训练期夏普从每簇选两只，测试期按月滚动做 Markowitz 最小方差配权。论文的三组训练期／测试期分别为 2012–2013／2014–2017、2015–2016／2017–2019、2018–2019／2020–2022，股票来自标普 500。论文未公开精确入池名单、行情供应商或可复现的成交和成本细节。部分测试区间重叠，且论文按风险报告较优的聚类法，跨方法比较存在选择效应。论文也提到其夏普排名随时期变化。[论文全文第 3–5 节](https://arxiv.org/html/2308.07944)

本实现保留 PI1（用一维同调 H1 描绘点云中的环）、11 簇和簇内夏普排序。每月以当时过去 126 个交易日的美元总回报率构造单股点云，窗口内去均值并除以标准差，固定 3 维、延迟 2 个交易日，从最近端回溯每 5 日采样一个嵌入点。以欧氏距离为过滤阈值，在采样点上计算精确的 H1 有限区间，按持续长度线性加权，积分到固定的出生值 × 持续长度高斯像素网格。用 Ward 凝聚聚类，每簇取对 BIL 的窗口超额夏普最高的至多两只，入选股票等权做多。单股票簇取一只。聚类和选股每月更新，特征参数固定。等权使研究结果直接反映分组和选股规则，也省去协方差优化。论文逐股选取的嵌入维数和延迟在这里固定，点云降采样可能漏掉短暂拓扑结构。

## 开源同类实现

- 精确论文复现或作者代码 **none found**。检查了论文正文、参考文献和 arXiv 页面，并检索 `"Portfolio Selection via Topological Data Analysis" Sokerin Kuznetsov GitHub code`、`"2308.07944" replication dataset`、`site:github.com "Portfolio Selection via Topological Data Analysis"`、`site:quantconnect.com "hierarchical risk parity" portfolio clustering notebook` 和 `PyPI ripser persim persistence images`。[论文页面](https://arxiv.org/abs/2308.07944)
- **Ripser.py（MIT）**。阅读 Python 源码和文档。它用距离过滤计算持续上同调，也支持最远点采样。本实现沿用 Vietoris–Rips 的数学定义，使用固定时间步长采样，并以独立编写的 GF(2) 边界约简求 H1，避免新增依赖。[GitHub](https://github.com/scikit-tda/ripser.py) · [源码](https://ripser.scikit-tda.org/en/latest/_modules/ripser/ripser.html) · [PyPI](https://pypi.org/project/ripser/)
- **Persim（MIT）**。阅读 `PersistenceImager` 源码和持续图像教程，参考其出生值／持续长度坐标、按持续长度加权和对像素积分的表示。这里自行实现各向同性高斯积分，网格在配置中固定，避免使用任何全样本范围拟合。[GitHub](https://github.com/scikit-tda/persim) · [源码](https://persim.scikit-tda.org/en/latest/_modules/persim/images.html) · [教程](https://persim.scikit-tda.org/en/latest/notebooks/Persistence%20Images.html) · [PyPI](https://pypi.org/project/persim/)
- **QuantConnect LEAN（Apache-2.0）**。查阅其风险平价配置示例作为比较。该示例用协方差均衡风险贡献。本策略用拓扑分组后的股票等权，交易时序和成本模型单独实现。[源码](https://github.com/QuantConnect/Lean/blob/master/Algorithm.Framework/Portfolio/RiskParityPortfolioOptimizer.py)

以上只参考公开的算法思路与接口，没有复制源码或回报。

## 数据、样本与执行

- 股票池在回测前锁定。iShares S&P 100 ETF（OEF）的 2020-12-31 申报快照于 2021-02-25 公开。按快照中的普通股美元市值排序，先保留每个发行人市值最大的份额类别，再取前 50 家。Alphabet 取 A 类。Facebook 历史证券用 Yahoo 的连续代码 `META`。使用历史披露减少用今日成分回填的生存者偏差。固定快照有初始大盘选样偏差，忽略后续指数变动，无法代表同期动态 S&P 100。历史数据缺口会中止结果输出。[OEF 申报](https://www.sec.gov/Archives/edgar/data/1100663/000175272421040681/NPORT_954089801871585.htm) · [SEC 归档日期](https://www.sec.gov/Archives/edgar/data/1100663/#:~:text=000175272421040681)
- 运行行情仅用 yfinance 的免费日线。价格从 2020-06-01 起下载，用于预热；回测为 2021-04-01 至 2025-12-31。样本内至 2022-12-31，之后为样本外。实际生效日期按交易日。主规格跨分界连续持有。SPY 买入持有为市场基准，BIL 日总回报为超额夏普的无风险代理。
- 每月首个交易时段前一个交易日收盘后生成信号。默认滞后一个交易日，在下一交易日开盘，用开盘价和当时可用资金计算数量。先卖后买。买入和卖出各自按成交名义额计入 5 bp 成本和 5 bp 滑点，合计 10 bp。允许分数份额，以相同开盘、成本和滑点计算 SPY 的首次买入。剩余现金收益设为零。
- yfinance 使用 `auto_adjust=False` 读取拆股口径一致的开收盘及现金股息。按除息日逐步前推总回报价格，股息以当日开盘价进行理论再投资，收益归于除息开盘前已持有的份额。成交名义额等价于同一开盘价对应的美元敞口，真实股息支付日可能更迟。数据缓存位于 `data_cache/`，运行输出标明快照抓取时间与调整方式。

## 稳健性与前视自检

- 共 4 个参数组合，含主规格。只在样本内对照 105 和 147 日窗口，并对主规格施加双倍成本和滑点（各 10 bp）。样本外只报告预先固定的主规格。
- **信号与成交**。聚类、标准化和排序均截于信号日收盘，成交索引需晚于信号索引，数量只由成交日开盘估值、目标权重和资金决定。成交日收盘用于最后估值。逐次检查现金非负。
- **可用时间**。程序要求信号在股票池快照公开后的交易日生成。收益和 BIL 代理来自已完成的交易日。执行用当日开盘及已生效的除息安排，策略不依赖宏观或财报发布时点。
- **拆股与除息**。同比例重述会在同一证券的相邻价格比率和股息／开盘价中抵消。前推调整只用该日及此前信息，包含拆股和现金股息口径，数据商历史更正与公司行动分类仍是数据风险。
- **样本划分**。稳健性输入按样本内截止日物理截断。默认回测在样本内前缀独立重跑与主结果逐日比较。样本外只按冻结规则消化届时已知的历史，过去的样本外价格可进入后续月度窗口。

## 风险与复跑

拓扑相似度反映单股收益形态，对资产间相关性和行业暴露没有直接约束。簇可能很小且不稳定，簇内夏普可能追逐近期表现。样本覆盖有限的大盘股和市场状态。调仓按公开日线开盘估算，固定滑点和理论股息再投简化了开盘冲击、容量、实际股息到账、非现金公司行动与税务。每个调仓日以买卖成交额合计的一半除以成交前组合价值，再按报告期加总。成交笔数按发生实际买卖的证券逐日计数。

```bash
/workspace/investment-system/strategies/.venv/bin/python strategy.py
```


## 审查说明

进入仓库前的审查为作者（Codex）自审，不是独立第三方审查。审查记录见 REVIEW_codex_self.md。
