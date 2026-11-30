# 975_block_diagonal_idiosyncratic_covariance

研究状态为已回测、待审。

## 研究思路与来源

标准的对角残差模型假设共同因子已经解释了资产间的全部联动。本策略允许某些资产在剔除共同因子后仍共享局部风险。每月估计低秩共同协方差，将残差按相依性聚类，对簇内协方差收缩，将簇间残差协方差置零。以合成的协方差求解全局最小方差组合。信号只用于估计组合风险，不做残差收益或特质波动率排序。

原论文为 Lucija Žignić, Stjepan Begušić, Zvonko Kostanjčar（2024），*Block-diagonal idiosyncratic covariance estimation in high-dimensional factor models for financial time series*。预印本采用 arXiv 非独占分发许可。[原论文](https://arxiv.org/abs/2407.03781) [许可](https://arxiv.org/licenses/nonexclusive-distrib/1.0/)

论文用 1995 年 1 月至 2017 年 1 月的美国股票日收益。每期按当时市值选取 300 或 1,000 只股票，并要求股票在估计与检验期有完整数据、各期至少一天收益非零，以及具备 SIC 行业分类。论文用 252 个交易日估计协方差，以随后约 22 个交易日的组合实现波动率比较估计器。作者还通过模拟考察分块恢复能力，并比较层次聚类 CSH、k-means 聚类 CSK、行业分块 CSI 与阈值法。[原论文](https://arxiv.org/abs/2407.03781)

本策略沿用 252 日窗口与 CSH 的两阶段结构。对去均值的总收益做 PCA，以前四个未收缩主成分分解共同风险与残差。四因子取自论文历史实验中 Bai–Ng IC1 所估因子数的中位数，之后固定。将残差协方差绝对值除以其抽样噪声尺度，再取倒数作为簇间聚合前的距离。树采用平均联接，默认截断距离为 1。每块标准化后调用 Ledoit–Wolf 向单位阵收缩，再恢复原波动尺度。合成矩阵加入微小对角项，求解仅做多、无杠杆、目标权重总和为 1、单只 ETF 目标上限为 20% 的最小方差组合。论文逐窗选择因子数和树截断距离，并向块内等相关目标收缩。本策略采用固定参数、不同收缩目标和日历月调仓。[原论文](https://arxiv.org/abs/2407.03781)

## 「开源同类实现」

以 `2407.03781 Žignić CSH CSK replication code GitHub`、`block-diagonal factor covariance PCA clustering`、`POET covariance CRAN`、`PyPI minimum variance factor covariance shrinkage` 和 `QuantConnect Quantopian covariance minimum variance research notebook` 检索论文配套代码、GitHub、CRAN、教程与 PyPI。未找到该论文作者发布的 CSH 或 CSK 实现。

- **covFactorModel**（GPL-3）展示了如何组合因子协方差和结构化残差，并用指定行业掩码构建分块。参考其分解接口与对角残差对照设计。这里用单次 PCA 和滚动聚类确定分块，且逐块收缩。[仓库](https://github.com/dppalomar/covFactorModel) [因子分解源码](https://raw.githubusercontent.com/dppalomar/covFactorModel/master/R/factorModel.R) [协方差源码](https://raw.githubusercontent.com/dppalomar/covFactorModel/master/R/covFactorModel.R)
- **POET**（GPL-2）展示了主成分与正交补的分解，并对残差协方差或相关系数逐元素阈值化。参考其对残差估计的解释。本策略用阈值截断聚类树，保留簇内相关信息，随后进行块级收缩。[CRAN 包](https://cran.r-project.org/package=POET) [参考手册](https://cran.rstudio.org/web/packages/POET/refman/POET.html)
- **PyPortfolioOpt**（MIT）演示均值方差优化和全矩阵收缩。本策略直接用 SciPy 求解带上限的最小方差，并在因子残差块上收缩。[PyPI](https://pypi.org/project/pyportfolioopt/) [仓库](https://github.com/PyPortfolio/PyPortfolioOpt)
- **QuantConnect 防御型资产配置讨论**（页面未列明代码许可）是使用 ETF 协方差和权重约束的研究示例，含独立的动量筛选。本策略未使用其代码、资产数据或权重。[讨论](https://www.quantconnect.com/forum/discussion/7330)
- **scikit-learn LedoitWolf**（BSD-3-Clause）提供向缩放单位阵收缩的公共 API。本策略按块调用，不移植源码。[API 文档](https://scikit-learn.org/stable/modules/generated/sklearn.covariance.LedoitWolf.html)

上述研究代码和数据未复制，回测与资金约束独立实现。

## 数据、成交与样本

- 通过 yfinance（Apache-2.0）取得 Yahoo Finance 免费公开日线及公司行动。原始下载表以 CSV 缓存于 `data_cache/`，首行记录该快照的 UTC 拉取时间。固定资产池含 27 只美国上市 ETF，覆盖美国行业及市值风格、海外股票、美国国债、信用债、通胀保值债券、贵金属、商品与房地产。BIL 只用作事后计算超额夏普的短债代理。完整列表及参数见 `config.yaml`。[Yahoo Finance](https://finance.yahoo.com) [yfinance](https://github.com/ranaroussi/yfinance)
- 请求 2010-01-01 至 2025-12-31 的数据，2011-07-01 起报告绩效。IS 为 2011-07-01 至 2019-12-31，OOS 为 2020 年首个交易日至 2025-12-31。初始窗口使用预热数据。两段按连续组合路径切分，OOS 首日承接 IS 的仓位和现金。
- 每月首个交易日收盘后，以含当日的滚动窗口计算权重。默认在下一交易日开盘给出模拟成交，以当日开盘价和开盘组合价值定量。先卖再买，买入按可用现金等比例缩减；单边费率为费用 2 bps 加滑点 3 bps。基准为同一篮子按相同日期和成本等权再平衡。
- 使用 `auto_adjust=False` 的 Yahoo 拆股调整开盘价及收盘价。因子输入按当日收盘价加当日每份现金分配，再除以前收盘价计算日总收益。前一日已有仓位取得除息日分配，当日收盘后计入现金。仓位使用同一拆股尺度的分数份额；闲置现金按零利率计。BIL 超额夏普按组合与 BIL 的日收益之差计算。换手率为买卖成交名义金额之和除以再平衡前开盘组合价值，再按 252 个交易日年化。`n_trades` 统计有实际模拟成交金额的单只 ETF 买入或卖出。[复权口径](https://help.yahoo.com/kb/SLN28256.html)

## 稳健性与前视自查

`PARAM_COMBOS_TRIED: 7`。包含正式规格与六个仅在 IS 运行的变体。分别检查 231 和 273 日窗口、0.8 和 1.25 的树截断距离、只保留对角残差，以及费用和滑点同时翻倍。正式规格预先写入配置，稳健性结果不参与 OOS 规格选择。

- **信号滞后**。PCA、聚类和组合优化只读取信号日及以前的收益。成交函数接收滞后目标与当日开盘价，当日收盘只用于成交后的估值及后续信号。
- **数据时点**。输入为交易日结束后的日线和当日公司行动。除息分配按开盘前已有份额计算，成交后才可进入现金。不使用延迟发布的宏观或基本面数据。BIL 收益只进入事后绩效。
- **拆股与复权**。建模和成交使用同一拆股尺度，并单列现金分配。对某只基金的历史价格及每份分配使用同一比例时，收益和成交金额不变，只有份额单位改变。成交定量不使用当日收盘价或 `Adj Close`。
- **IS/OOS 分离**。六个变体只接收截至 IS 末日的数据。正式组合沿时间前推，每次独立重估。清单与分割日期均为回溯性研究设定。

在本目录执行以下命令即可复跑。终端输出抓取时间、复权口径、稳健性、各期和基准指标，末行是正式 `RESULTS_JSON`。

```bash
/workspace/investment-system/strategies/.venv/bin/python strategy.py
```

## 已知缺陷与局限

- 无独立非作者审查
- 固定 ETF 清单按回溯研究选定，存在生存偏差及长期可用性筛选。资产类型和规模与原文不同，27 只 ETF 的结果不能说明估计器在数百只股票、高维小样本情形下的表现。
- OOS 截点为事后指定。即便所有变体只在 IS 运行，这段历史仍不是前瞻试验。回测使用同一公开数据快照，缺少跨数据源比对及多重试验校正。
- 原论文的滚动市值股票池、SIC 对照、Bai–Ng 逐窗因子数、特征值收缩、逐窗交叉验证、块内等相关目标、CSK、阈值估计器和模拟检验均未复现。原文要求未来检验窗口数据完整且有非零收益，本策略固定资产池，遇到缺失日线即停止。
- Yahoo 历史数据属于事后维护的快照，价格与公司行动可能更正。供应商可能将特殊分配折入拆股尺度，模型不会重建实物分拆、派息实际到账、税项或代扣。现金分配提前至除息日收盘入账是简化假设。BIL 含基金费用及价格波动，仅近似短期无风险收益。
- 成交假设可按开盘参考价同时调整分数份额。固定 bps 未反映买卖价差随波动变化、冲击、成交容量、停牌、最小交易单位或现金结算滞后。风险估计依赖过去一年，零化的簇间残差在压力期可能重新相关，最小方差目标也可能集中于利率敏感资产，且无法主动控制收益不足或尾部损失。


## 审查说明

进入仓库前的审查为作者（Codex）自审，不是独立第三方审查。审查记录见 REVIEW_codex_self.md。
