# 1128 贝叶斯图动态线性模型行业轮动

已回测，待审。每个交易日收盘后，用贝叶斯图动态线性模型更新美国行业 ETF 的收益水平、跨行业系数和观测方差。模型预测下一交易日的收盘到收盘对数收益，以预测均值除以预测标准差做横截面排序。每月首个交易日开盘，将得分最高的三个行业 ETF 设为等权目标。

## 论文与方法

- Nelson Kyakutwika、Bruce Bartlett（2023），*Bayesian Forecasting of Stock Returns on the JSE using Simultaneous Graphical Dynamic Linear Models*。预印本为 CC BY 4.0。 [arXiv 预印本](https://arxiv.org/abs/2307.08665)
- 论文用 Yahoo Finance 的约翰内斯堡证券交易所 40 只股票，样本为 2014 年 1 月至 2022 年 6 月。2014–2016 年选同期父节点，2017–2018 年估计折扣因子并初始化，2019 年至 2022 年 6 月测试。作者以正态–伽马共轭更新各序列，对可能有环的依赖图用行列式加权的重要性采样和平均场变分贝叶斯处理。作者发现图模型和独立动态线性模型的点预测误差相近，且部分预测区间覆盖率偏高。 [论文第 4–7 节及附录](https://arxiv.org/pdf/2307.08665)
- 本策略保留同期父节点、逐日正态–伽马滤波、分块折扣，以及论文单父节点规格的折扣因子（水平 0.993、父节点系数 0.953、观测方差 0.922）和先验。SPY 是根节点，其后是按代码排序的行业 ETF。每个行业从排在它前面的节点中选预热期绝对收益相关系数最高者，随后固定图结构。由于系数矩阵严格下三角，雅可比行列式为 1，可在该固定图下逐序列共轭更新。从根节点向下递推预测矩，纳入父节点收益和系数的不确定性。月度等权策略是本研究添加的交易规则。

## 开源同类实现

- 论文作者的 SGDLM 仓库未声明代码许可证。阅读了主实验和折扣因子选择笔记本，了解逐期更新、分阶段校准和行列式加权过程。本策略自行编写，以无环结构和解析预测矩实现，每次回测重新读取公开行情。 [作者仓库](https://github.com/nelsonkyakutwika/SGDLM) · [主实验笔记本](https://github.com/nelsonkyakutwika/SGDLM/blob/main/The%20SGDLM.ipynb) · [折扣因子笔记本](https://github.com/nelsonkyakutwika/SGDLM/blob/main/Selection%20of%20discount%20factors%20.ipynb)
- Lutz Gruber 的 gpuSGDLM 为 MIT 许可证。阅读了 CUDA 后验和预测实现，确认全图求逆、行列式加权及模拟各自的作用。本策略用三角结构直接传递预测矩，代码自行编写。 [项目](https://github.com/lutzgruber/gpuSGDLM) · [核心实现](https://github.com/lutzgruber/gpuSGDLM/blob/master/rSGDLM/src/SGDLM/SGDLM.cu) · [许可证](https://github.com/lutzgruber/gpuSGDLM/blob/master/LICENSE)
- PyBATS 为 Apache-2.0 许可证。查阅 PyPI 和预测教程，比较普通动态线性模型对未来协变量的要求。本策略通过图模型预测未知的同期父节点收益。 [项目](https://github.com/lavinei/pybats) · [PyPI](https://pypi.org/project/pybats/) · [预测教程](https://lavinei.github.io/pybats/forecast.html)
- 检索词包括 `SGDLM Gruber West GitHub replication`、`SGDLM PyPI dynamic linear model` 和 `site:quantconnect.com OR site:quantopian.com SGDLM Bayesian graphical dynamic linear model`。未找到对应的 QuantConnect 或 Quantopian 复现。

## 数据与执行

- 从 Yahoo Finance 经 yfinance 下载原始九只 Select Sector SPDR 行业 ETF（XLB、XLE、XLF、XLI、XLK、XLP、XLU、XLV、XLY）及 SPY、BIL 的美元日线。SPY 也是一次买入后持有的基准，BIL 提供超额夏普的日收益参照。缓存中首行记录 UTC 抓取时间，其后保存 yfinance 返回的完整表格的 CSV 字节。 [Yahoo Finance](https://finance.yahoo.com/) · [yfinance（Apache-2.0）](https://github.com/ranaroussi/yfinance)
- 数据从 2008-01-01 起获取。2011-01-03 前只用于选图和预热。样本内为 2011-01-03 至 2018-12-31，样本外为其后第一个美股交易日至 2025-12-31。样本外继承已存在的模型状态与头寸，并按日更新状态。手续费、滑点和组合规则在运行前固定。
- 使用 `auto_adjust=True` 的开盘价与收盘价，含拆股和分配调整。收盘到收盘的对数收益输入模型。第一笔及每月首个交易日的模拟执行使用至少滞后一交易日的收盘得分，默认用上一交易日得分。按成交日开盘价格和开盘组合估值计算份额，先卖后买。买入金额含滑点和费用，并按可用现金同比例缩减。收盘仅用于估值和更新未来信号。
- 每笔买卖的滑点为 3 个基点，手续费为滑点后成交金额的 2 个基点。允许分数份额，闲置现金收益按零计。基准在首个评估日开盘买入 SPY，承担同样的单边费率，末日按收盘估值。换手率按开盘买卖总名义金额除以开盘组合价值后年化，交易笔数按发生份额变动的单只 ETF 单边执行计。
- 在本目录运行 `/workspace/investment-system/strategies/.venv/bin/python strategy.py`，输出样本内、样本外、全样本和基准指标，最后一行为 `RESULTS_JSON`。

## 稳健性与前视自检

- `PARAM_COMBOS_TRIED: 7`。正式规格以论文折扣因子运行一次。其余六组仅使用预热及样本内行情，分别将父节点折扣改为 0.940 或 0.970、观测方差折扣改为 0.900 或 0.950、移除所有父节点以使用独立动态线性模型、将手续费和滑点翻倍。这些结果仅作敏感性诊断。
- 信号滞后与信息可得性。模型只在日线收盘后读入当天收益。预测时用父节点的预测矩，开盘执行只取历史得分和当时开盘价。本策略没有财报、宏观发布或基本面数据。BIL 只在事后计算指标时与策略日收益对齐。
- 拆股与分配。使用同一复权口径的开收盘报价，等权以价值计量。未来拆股或分配对既往开收盘价格的统一乘数在收益比率中抵消，并等比例改变模拟份额单位。行情供应商对历史个别报价的修订仍可能影响结果。
- 样本分离。图结构仅用评估开始前且截至首笔信号的历史收益选择，固定参数运行期间只前向更新。程序重放截至样本内结束的路径，并与完整路径的样本内得分和交易结果比对。程序也会改动首个成交日的收盘价，检查该日目标权重和开盘执行结果保持一致，同时确认收盘估值随之变化。

## 已知缺陷与局限

- 无独立非作者审查
- 固定行业 ETF 池在回顾历史时选定。原始九只基金在样本前已存在，本回测仍只观测这组持续存续的基金，无法衡量包含已终止或后续发行基金的行业池，且基金成分与行业分类在样本中变动。图中 SPY 与行业 ETF 的成分存在重叠。
- 样本内外分界是事后设定，样本外属于历史模拟。折扣因子来自南非股票研究，迁移到美国行业基金后的适用性有限。预热期选出的父节点全部为 SPY，因此本次固定图只估计从市场到行业的直接关系。节点顺序和固定拓扑会约束可估计的关系，结构变化后历史相关性可能失效。
- 使用美国行业 ETF 和无环图，省略原文的南非个股样本、全图父节点筛选、折扣因子似然搜索、重要性采样、平均场变分贝叶斯以及预测区间校准。按单日风险调整预测排序并持有约一个月，预测窗口与持有期存在差异。行业集中和相关性上升可能放大组合回撤。 [原论文](https://arxiv.org/abs/2307.08665)
- 复权价格采用历史快照和隐含分配再投资。成交模拟使用当日开盘价、分数份额和固定摩擦，未纳入开盘竞价深度、市场冲击、税费或交收资金时差。现金按零利率计，BIL 只是短期国债收益代理。
- Yahoo Finance 可能修订历史报价和公司行动。缓存固定了本次回测使用的快照，重新抓取结果可能不同。
