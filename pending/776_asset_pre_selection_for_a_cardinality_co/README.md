# 776 · 基数约束下的增强指数跟踪

已回测，待审查。策略从标普 500 行业 ETF 中预选少量基金，再单独计算权重，目标是复制 SPY 的每日走势并争取实现固定的年化增强目标。

## 论文与实现

Asset pre-selection for a cardinality constrained index tracking portfolio with optional enhancement，N. Meade, C.A. Valle, J.E. Beasley，2025。[arXiv](https://arxiv.org/abs/2503.18609) · [2025 年初稿全文](https://arxiv.org/pdf/2503.18609v1)

论文用 2005-01-03 至 2023-12-29 曾进入标普 500 的 822 只股票的日价格，滚动比较前向选择和后向剔除、OLS 和 LAD，以及有无截距的八种组合。初始比较用约三年估计、一年持有；增强分析也比较了季度和半年度持有。论文按历史成分资格和研究期价格覆盖筛选股票，覆盖规则可能带入对未来价格是否可得的判断。作者发现无截距后向 OLS 略占优，但指出样本内近似最优的组合可能差别很大，市场波动也会放大样本外跟踪误差。[论文第 3 至 6 节](https://arxiv.org/pdf/2503.18609v1)

1. **预选。** 用最近 754 个交易日的行业 ETF 对数总收益，无截距 OLS 拟合 SPY 的对数总收益加上固定增强项。每次删除绝对 t 统计量最小的一只基金并重新拟合，直到剩下五只。默认 2% 年化增强转换为每日 `log(1.02) / 252`，两个阶段共用这一目标。
2. **定权。** 将候选总回报路径统一从 1 起算，用 SciPy SLSQP 拟合初始资金权重。最小化组合与增强目标的日对数收益误差平方均值，加上五倍的平均误差平方。权重只做多、合计为 1，可取零，因此最多持有五只。半年内保留基金份额，自然漂移至下一次调仓。拟合使用总收益复利路径，模拟单独确认及结算现金分派。

本研究沿用论文的两阶段结构、半年持有窗口和增强目标的写法。将个股研究改为行业基金并以 SPY 的总回报代替价格指数，五只的上限对应最多十一只基金的小资产池。日线实现使用 SLSQP 代替原研究的 BCONF，用逐笔开盘名义金额模拟手续费和滑点。2% 是调仓时的拟合目标，实际收益取决于随后的行情。

## 开源同类实现

在 arXiv、作者资料、GitHub、QuantConnect／Quantopian 风格教程、CRAN 和 PyPI 中检索 `2503.18609 Meade Valle Beasley implementation`、`cardinalityPortfolioData source`、`sparse index tracking portfolio cardinality Python GitHub`、`index tracking cardinality QuantConnect Quantopian notebook`、`skfolio BenchmarkTracker site:pypi.org`。找到作者的公开数据档案及下列可比较实现，未找到该论文的官方求解代码。以下资料用于方法比较，Python 实现独立编写。

- **作者的 `cardinalityPortfolioData`。** README 描述了股票的历史进出日期和带符号的日价格文件。由此区分成分资格和行情覆盖。本策略仅凭基金发布日期和信号日可见的历史价格确定资格，回测行情通过 yfinance 单独下载。[作者档案](https://github.com/cristianoarbex/cardinalityPortfolioData)
- **`sparseIndexTracking`（GPL-3.0）。** 阅读了 R 源码的 ETE 分支及文档。它通过对数稀疏惩罚和主化–最小化同时选股与定权，对照说明硬性数量上限和正则化得到的数量是两种不同的约束。本实现先用后向 OLS 确定集合，再对集合内的买入持有路径求权重。[GitHub](https://github.com/dppalomar/sparseIndexTracking) · [R 源码](https://raw.githubusercontent.com/dppalomar/sparseIndexTracking/master/R/spIndexTrack.R) · [文档](https://dppalomar.r-universe.dev/sparseIndexTracking/doc/SparseIndexTracking.html)
- **QuantConnect 的 Sparse Optimization 教程。** 阅读了其日期化的 ETF 成分筛选、历史收益准备和 Huber 下行损失。它提供了时点筛选与跟踪目标的对照。本实现使用公开行业基金、对称的日误差和平均误差惩罚，模拟依次处理收盘信号、下一开盘成交和收盘估值。[教程](https://www.quantconnect.com/docs/v2/research-environment/applying-research/sparse-optimization)
- **`skfolio`（BSD-3-Clause）。** `BenchmarkTracker` 在全投资条件下直接拟合相对基准的收益风险，默认目标为跟踪误差标准差。本实现用相对加性增强目标的日对数误差和均值惩罚，同时按论文分开预选和定权。[PyPI](https://pypi.org/project/skfolio/) · [模型文档](https://skfolio.org/generated/skfolio.optimization.BenchmarkTracker.html)

## 数据、成交与前视自查

- **数据与样本。** Yahoo Finance 免费日线通过 yfinance 获取，缓存于 `./data_cache/`。预热始于 2007-06-01，正式区间为 2010-07-01 至 2023-12-29。IS 截至 2016-12-30，OOS 从 2017-01-03 起，跨界延续仓位及未到账分派。SPY 对照在正式区间首日开盘买入并承担同样建仓摩擦，此后采用总回报复利。BIL 的总回报仅用于计算超额夏普。两只对照首日均以开盘至收盘收益为基础。[yfinance 日线接口](https://ranaroussi.github.io/yfinance/reference/yfinance.price_history.html)
- **历史资格及幸存者偏差。** 投资范围按发行批次定义，包含 1998 年初始九只 Select Sector SPDR 基金及随后成立的 XLRE、XLC。基金需在拟合窗口第一笔收盘价之前或当日已成立，并具备截至信号日的完整拟合窗口。各期无需知道未来行业基金的行情是否齐备。所选基金家族及发行批次限制了外推，个股退市和历史成分复制不在本实验内。[基金成立日期](https://www.ssga.com/library-content/pdfs/etf/us/target-a-lower-cost-of-ownership-with-sector-etfs.pdf) · [2018 年 SEC 基金文件](https://www.sec.gov/Archives/edgar/data/1064641/000119312518280145/d541977d497.htm)
- **信号滞后与发布时间。** 每年 6 月及 12 月最后一个交易日收盘后计算目标，默认下一交易日开盘成交。开盘时用已结算现金、旧仓开盘市值和当时的开盘价计算份额。成交日收盘价只用于成交后估值。信号读取收盘前已发生的价格和除息信息，无需财报或宏观发布序列。收盘行情须在下一交易日开盘前可得。
- **拆股与分派。** 使用 `auto_adjust=False` 下的 Yahoo 拆股归一开收盘价，份额采用同一尺度。拆股的统一缩放在价格比与金额运算中抵消。信号日总回报以 `(收盘价 + 当日每份分派) / 前一收盘价 − 1` 计算。模拟在除息日确认旧仓的股息和资本利得分派为应收款，30 个自然日后首个交易日转入可用现金。结算前的应收款计入估值，资金预算排除这部分金额。Yahoo 将 2016 年 XLF 实物分派编码为类似拆股的调整，模拟沿用此口径，经济效果近似为将分派价值并入 XLF。Yahoo 历史行情可能被修订，分派的实际支付日也可能不同。[yfinance 行情实现](https://github.com/ranaroussi/yfinance/blob/main/yfinance/scrapers/history.py) · [XLF 分派公告](https://www.sec.gov/Archives/edgar/data/1064641/000119312516698468/filename1.htm)
- **交易摩擦。** 默认每边 2 bps 手续费、5 bps 滑点。开盘买价上浮滑点，卖价下调滑点，手续费按滑点后成交价计。允许碎股。以可用现金和扣费后的卖出款限制买入总额，按目标权重同比例缩放开盘配置。程序逐日检查可用现金非负。每次每只基金的非零净买卖记一笔，换手率为相对调仓前可动用资金的开盘买卖金额之和，再按 252 个交易日年化。
- **IS/OOS 隔离。** 参数及变体在配置中固定，敏感性只执行 IS。正式 OOS 沿用默认参数，滚动更新只读取当时已知的数据。脚本检查各次信号与成交的交易日间隔，并要求独立截断行情得到的默认 IS 路径与连续回测的 IS 部分逐日一致。

## 稳健性与风险

共运行五组不同配置（`PARAM_COMBOS_TRIED: 5`）。包含一组默认，以及四组 IS 测试，分别将持仓上限降至四只或升至六只、将增强目标设为零、将手续费和滑点同时加倍。`RESULTS_JSON` 采用默认配置。附加跟踪诊断包括相对 SPY 总回报的日收益差年化均方根和年化平均收益差。

行业子集遗漏的敞口、行业重分类与权重漂移都可能放大跟踪偏差。OLS 剔除对相关结构和估计区间敏感，非线性定权得到的是局部解。模拟采用固定滑点、开盘成交、碎股和统一分派到账延迟，省略额外市场冲击和税费。

从本目录运行以下命令。

```bash
/workspace/investment-system/strategies/.venv/bin/python strategy.py
```


## 审查说明

进入仓库前的审查为作者（Codex）自审，不是独立第三方审查。审查记录见 REVIEW_codex_self.md。
