# 842 · 印度行业组合的主成分压力测试

每月用过去的行业资产收益拟合主成分模型，联合重抽样历史因子得分，并向市场组合不利的方向冲击第一主成分。按各行业在共同尾部情景中的损失贡献倒数分配权重。组合只做多，每个能源股在能源行业内部等权。基准使用相同资产和执行规则，每月恢复五个行业等权。

## 论文与研究改编

Machine Learning Based Stress Testing Framework for Indian Financial Market Portfolios，Vidya Sagar G, Shifat Ali, Siddhartha P. Chakrabarty，2025，CC BY 4.0。[论文](https://arxiv.org/abs/2507.02011) · [全文 v1](https://arxiv.org/html/2507.02011v1)

论文用 Yahoo Finance 的 2004–2024 年日收盘价研究五个行业，每个行业选五只股票。其 PCA 实验对未经标准差缩放的日简单收益做 252 日滚动拟合，保留五个成分，比较单因子或多因子冲击前后的 95% VaR、ES 和最大回撤。AE 和 VAE 使用标准化收益与较长的滚动窗口，后者从学到的潜在分布做蒙特卡洛抽样。论文的实证目标是比较压力测试方法，权重规则与交易回测是本策略的扩展。

保留 252 个交易日、五个主成分、不做波动率缩放、第一成分两倍标准差冲击和 95% 尾部。以日对数总收益作为输入，将历史窗口中的 PCA 得分整行有放回抽样，并按第一成分在当期等权参考组合上的载荷选择下行冲击符号。逆变换后将资产收益转回简单收益，按行业汇总，并取等权参考组合最差 5% 情景的行业平均损失。各行业乘以等权参考权重后即为对参考组合 ES 的贡献。对贡献设置参考平均贡献 25% 的下限，再取倒数归一化。若参考组合的压力尾部没有平均损失，则使用等权。固定随机种子，抽样 1,000 次。因子历史抽样替代 VAE 潜在分布采样。

## 开源同类实现

作者代码或同论文复现包：none found。检索词包括 `"2507.02011" code GitHub replication`、论文全名与作者名加 `GitHub autoencoder`、`PCA portfolio stress test expected shortfall GitHub`、`skfolio stress test PyPI`、`QuantConnect Quantopian PCA expected shortfall notebook`。查阅论文的数据声明及 arXiv 的代码条目。

- skfolio（BSD-3-Clause）。教程演示先建立联合因子情景，再按 CVaR 做风险配置。其示例用 vine copula、熵池化和优化器，本策略用滚动 PCA、整行抽样和明确的权重公式。其组合指南也说明了权重漂移与每日隐含再平衡之间的差异，本策略在月内保留实际漂移。仅参考方法，自写实现。[GitHub](https://github.com/skfolio/skfolio) · [教程](https://skfolio.org/auto_examples/entropy_pooling/plot_1_entropy_pooling.html) · [组合指南](https://github.com/skfolio/skfolio/blob/main/docs/user_guide/portfolio.rst) · [PyPI](https://pypi.org/project/skfolio/)
- Indian Equity Portfolio — VaR / CVaR Risk Engine（MIT）。参考其滚动历史抽样与成分风险归因的做法。该实现对 GARCH 标准化残差抽样，并用高斯 VaR 做边际归因。本策略从联合 PCA 得分抽样，对共同 ES 尾部按行业归因，并模拟扣费后的月度再平衡。仅参考方法，自写实现。[GitHub](https://github.com/VihanS9750/indian-portfolio-risk-model) · [历史模拟](https://github.com/VihanS9750/indian-portfolio-risk-model/blob/main/06_fhs.py) · [风险归因](https://github.com/VihanS9750/indian-portfolio-risk-model/blob/main/07_risk_decomposition.py)
- Quantopian 的 PCA 教程公开展示投资组合潜在因子分析，所查 PCA 笔记本的许可未明确。QuantConnect 的 PCA 配对教程是另一种用法，其文档页的示例许可未单独标注。两者仅用于检索对照，未使用其代码或数据。[Quantopian 笔记本](https://github.com/quantopian/research_public/blob/master/notebooks/lectures/PCA/notebook.ipynb) · [QuantConnect 教程](https://www.quantconnect.com/docs/v2/research-environment/applying-research/pca-and-pairs-trading)

## 数据和回测约定

- 仅使用 Yahoo Finance 日线，通过 yfinance（Apache-2.0）下载。金融、科技、消费、医药分别使用 `BANKBEES.NS`、`ITBEES.NS`、`CONSUMBEES.NS`、`PHARMABEES.NS`。能源行业使用论文的 `RELIANCE.NS`、`NTPC.NS`、`IOC.NS`、`BPCL.NS`、`TATAPOWER.NS` 五股篮子，避免把较晚上市的能源 ETF 回填到早期样本。`^NSEI` 用于确定交易日，`BIL` 和 `INR=X` 用于报告相对现金代理的夏普比率。[Yahoo Finance](https://finance.yahoo.com/) · [yfinance](https://github.com/ranaroussi/yfinance) · [NSE 能源 ETF 上市公告](https://nsearchives.nseindia.com/content/circulars/CML70840.pdf)
- 原始日线自 2021-06-01 起下载，用于滚动窗口预热。评估期间为 2023-01-02 至 2026-10-30，样本内截至 2025-07-31，样本外从 2025-08-01 开始。样本外延续样本内期末仓位，模型仍仅用每次信号截止时已经出现的价格滚动拟合。
- 月初第一个 NSE 交易日开盘调仓。默认信号截止于前一 NSE 交易日收盘，成交数量按当日开盘和当时可用资金计算。单边交易成本 10 基点，滑点 10 基点，按买卖名义金额扣除。仓位允许小数份额，现金余额非负，闲置卢比现金不计息。
- 因子窗口保留交易日边界，并仅用所有资产都有相邻收盘报价的收益行拟合。完整行不足窗口的 85% 或有资产缺少开盘价时，整批跳过当月调仓。收盘价缺失时只为当日估值沿用前一可用收盘价。
- Yahoo `auto_adjust=False` 的 OHLC 采用拆股归一化口径，开盘成交和收盘估值用该口径，现金分红归属给除息日前已持有的份额，于除息日收盘计入现金。信号取供应商复权收盘价的相邻交易日比率。基准和策略均以 INR 计价，`sharpe_excess` 以严格早于该印度交易日的 BIL 复权收盘价和美元兑卢比收盘价折算。BIL 与汇率只进入报告。
- 复合收益率、波动率、夏普和换手率按 252 个交易日年化。换手率使用双边成交金额除以调仓前开盘组合价值。交易笔数按发生买入或卖出的资产计数。日收益夏普采用均值除以日波动率后年化，超额夏普使用相对 BIL 卢比收益的日差值和该差值波动率。
- 在本目录执行 `/workspace/investment-system/strategies/.venv/bin/python strategy.py`。yfinance 返回的日线表直接序列化为 CSV，按标的与请求日期缓存在 `data_cache/`，首行记录下载时间。

## 参数与前视自查

`PARAM_COMBOS_TRIED: 6`。主规格一组，样本内单独试 210 日、294 日、四个成分、六个成分，以及成本和滑点各提高至 20 基点。基准是一条对照路径。样本外由主规格单独计算，敏感性组合输入在样本内截止日截断。

- 信号滞后。模型截止日早于执行日，所有成交数量只依赖当日开盘、既有份额和可用现金。收盘价只影响估值和后续信号。
- 发布时点。模型无宏观、财报或事后修订的财务特征。印度日收盘行情在次交易日开盘前使用。美国 BIL 与汇率严格使用早于印度会话日期的已结束日线。
- 拆股和复权。Yahoo 拆股归一化价格与归一化份额相配。后续拆股和分红产生的共同乘数在事件之前的相邻收盘价比率中相消。检查快照中的实际拆股，以及对同一资产的价格与派息等比例换算后收益和交易笔数的一致性。
- 样本内外。对截断输入单独跑主规格，与完整路径的样本内记录逐日比较。滚动主成分和因子冲击只使用当时窗口。样本切分是回溯设置。

## 已知缺陷与局限

- 无独立非作者审查
- 固定 ETF 和能源股是事后确定的代理组合，存在幸存者偏差、产品历史偏差和行业覆盖偏差。未重建逐时点的基金、公司或退市样本，银行 ETF 也仅覆盖金融服务的一部分。
- 样本外边界在论文公开后，但属于回溯切分，区间较短且可能集中在少数市场状态。六组参数和五个行业的结果不能代替跨市场检验。
- 缺失报价和低流动性可能导致过时估值、跳过调仓，以及在有开盘报价时仍难按假设成交。模拟忽略盘中深度、市场冲击与成交容量，按比例费率代替逐项税费，假定卖出所得可在同一批次用于买入，并在除息日收盘将分红计入现金。模型采用小数份额。
- Yahoo 可能事后更正行情、分红、拆股或分拆记录。缓存是一次供应商快照，未重建逐日版本。非现金分拆依赖供应商的历史价处理，模拟不单独持有分拆出来的股票。开收盘价和公司行动的错误会同时影响模型和回测。
- BIL 换算为卢比后包含美元汇率波动，且受跨市场收盘时差和节假日影响，只作为规定的夏普比较参考。组合未使用该参考资产做现金配置。
- 未复现论文的 25 股样本、2004–2024 年危机对照、全套单因子和多因子敏感度、AE、VAE、风险指标变化与分行业冲击图。线性 PCA 丢弃部分特异风险，联合历史抽样不能生成独立的全新危机路径，亦不保留跨日波动聚集。倒数权重近似依赖参考组合的情景归因，可能集中于历史尾部较轻的行业。


## 审查说明

进入仓库前的审查为作者（Codex）自审，不是独立第三方审查。审查记录见 REVIEW_codex_self.md。
