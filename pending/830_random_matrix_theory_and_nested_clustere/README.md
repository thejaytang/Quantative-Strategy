# 830 · 随机矩阵去噪与嵌套聚类配置

研究回测，待 Gatekeeper 审查。

## 论文与策略

Random matrix theory and nested clustered portfolios on Mexican markets，Andrés García-Medina、Benito Rodriguéz-Camejo，2023。作者拼写采用 arXiv 条目。该预印本采用 CC BY 4.0。[arXiv 条目](https://arxiv.org/abs/2306.05667) · [论文全文](https://arxiv.org/pdf/2306.05667)

论文使用 Yahoo Finance 的墨西哥证券交易所股票及基金，从 2017-12-29 至 2022-07-01 收集周收盘价。作者报告 28 个标的，对缺值作线性插值，对窗口内收益去均值，再按当周横截面波动和各资产的样本波动依次标准化。风险比较使用 56 周滚动窗口，每次前移一周。论文比较样本相关矩阵、Ledoit–Wolf 线性收缩和 Tracy–Widom 特征值过滤，用相邻滚动窗口评估风险差异及权重稳定性，并报告了 AEROMEX 反向拆分导致的异常价格跳变。

本策略保留论文的特征值去噪思想、最小生成树、归一化图拉普拉斯谱聚类和两层最小方差分配。月度信号使用截至上月末收盘的 252 个日对数总收益。对样本相关矩阵，以单位噪声方差的 Marchenko–Pastur 上缘识别噪声特征值，将其替换为噪声组均值并恢复单位对角线。以相关距离构建最小生成树，倒数边权用于构造拉普拉斯矩阵。在 2 至 6 簇间用特征值间隙选择簇数，对谱嵌入用固定随机种子的 K-means 划分。配置时乘回窗口内各资产的样本波动率，先在每簇内求纯多头最小方差组合，再用这些组合的协方差求纯多头最小方差簇权重。两层权重相乘得到目标。两层都显式约束权重非负且和为一，不估计预期收益。

## 开源同类实现

- skfolio（BSD-3-Clause）。阅读其协方差去噪实现及 NCO 教程。参考了保留样本特征向量、平均噪声特征值并恢复原始波动率的步骤。skfolio 用核密度拟合噪声方差，其教程使用层次聚类和交叉验证生成的簇收益。本策略固定 MP 噪声方差为一，以最小生成树做谱聚类，两层均使用同一个历史窗口内的去噪协方差。仅参考方法，另写实现。[GitHub 去噪源码](https://github.com/skfolio/skfolio/blob/main/src/skfolio/moments/covariance/_denoise_covariance.py) · [NCO 教程](https://skfolio.org/auto_examples/clustering/plot_4_nco.html) · [PyPI](https://pypi.org/project/skfolio/)
- Riskfolio-Lib（BSD-3-Clause）。阅读 `HCPortfolio` 和 `AuxFunctions`，用其 `WᵀΣW` 计算核对簇间协方差的定义。它从层次聚类树切分标的，提供核密度拟合去噪及多种风险目标。本策略使用图谱聚类、固定 MP 上缘及两层有约束的最小方差。仅参考方法，另写实现。[GitHub 配置源码](https://github.com/dcajasn/Riskfolio-Lib/blob/master/riskfolio/src/HCPortfolio.py) · [GitHub 去噪源码](https://github.com/dcajasn/Riskfolio-Lib/blob/master/riskfolio/src/AuxFunctions.py) · [PyPI](https://pypi.org/project/riskfolio-lib/)
- AFML 练习笔记（BSD-3-Clause）。这是最小方差 NCO 的独立练习，本策略依据 C422 论文构造最小生成树和谱聚类。未使用其代码或数据。[练习笔记](https://github.com/boyboi86/AFML/blob/master/AFML%2016.1.1.ipynb)
- Quantopian 的 MlFinLab 分支（保留所有权利）及 QuantConnect 的 NCO 示例（页面未注明复用许可）。仅查阅。QuantConnect 示例加入了去市场因子和趋势倾斜，本策略保留市场特征向量并只优化方差。两个平台的代码、数据和结果均未进入本实现。[Quantopian](https://github.com/quantopian/mlfinlab) · [QuantConnect](https://www.quantconnect.com/terminal/cache/embedded_backtest_86a893516efe1d0620c5fb91dfa7864f.html)
- 论文作者发布的复现代码与数据包均未找到。检索包括论文全名、`2306.05667 spectral clustering github García Medina Mexican markets code replication`、`Nested Clustered Optimization QuantConnect Quantopian notebook`、`nested clustered optimization random matrix theory skfolio Riskfolio-Lib PyPI`。

## 数据、区间与成交

- 资产池固定为 `config.yaml` 中的 20 只美国上市 ETF，涵盖美股大盘、小盘和行业、发达及新兴市场股市、房地产、国债、信用债及商品。用 BIL 作为超额夏普的参照和交易日历。价格与公司行动仅取自 [Yahoo Finance](https://finance.yahoo.com/)，经 [yfinance（Apache-2.0）](https://github.com/ranaroussi/yfinance) 取得。匿名行情请求限定于 Yahoo Finance 图表接口；原始表序列化为 CSV，文件首行记录 UTC 抓取时间，后续运行读取 `data_cache/` 的快照。
- 下载 2008-01-01 至 2025-12-31，2010 年以前的数据只用于预热。以 2010-01-04 至 2017-12-29 为 IS，2018-01-02 至 2025-12-31 为 OOS。OOS 从 IS 末的实际模拟仓位接续，后续仍按固定参数滚动估计。基准使用相同资产池、成交日和摩擦设定，每月调回等权。
- 每月首个交易日开盘，用上月最后交易日收盘及此前数据生成的目标成交。调仓数量根据当日开盘价格和开盘时组合价值确定，当日收盘只用于收盘估值和之后的信号。每边收费 5 bps、滑点 5 bps，均按成交金额扣除。先扣减卖出数量，买入按扣费后可用资金计算，现金余额非负。每日按现存仓位计价，现金不计息；支持碎股，期末按市值计价。
- `auto_adjust=False`，采用 Yahoo 已统一拆分单位的开盘与收盘价。用当日开盘和除息分配计算隔夜总收益，再用开收盘价格比计算盘中收益。仅原有仓位享有当日分配，模型等价于在除息日开盘按报价再投资。`Adj Close` 不参与信号或成交。BIL 同样按总收益口径计算，其同期收益只在汇总超额夏普时使用。
- 年化收益和波动率使用 252 个交易日。超额夏普用每日组合收益减 BIL 的日收益后计算。最大回撤以各段期初价值为初始峰值。换手是成交买卖金额之和除以各自成交前的开盘组合价值，再按 252 个交易日年化；交易次数按每个发生实质成交的标的计数。

## 运行与前视检查

在本目录执行 `/workspace/investment-system/strategies/.venv/bin/python strategy.py`。

- 信号只读至信号日收盘，默认隔一个交易日索引在下一交易日开盘成交。窗口参数和费用写在配置中。
- 改写一个实际调仓日的收盘价后，该日开盘的目标权重、换手和成交笔数逐项相同。默认配置逐次检查扣除摩擦后的资金守恒和现金下限。
- 信号输入为历史行情和已生效的除息事件，无财报和宏观数据发布滞后。成交日所用信息截至开盘，BIL 当日总收益在收盘后才参与统计。
- 拆分统一单位后只使用比例和对应的同单位分配；全部数据使用同一个下载口径，无全样本插值或未来收盘补价。收益使用当期开盘、收盘和已生效分配。
- 参数在运行前固定。稳健性变体只接收 IS 数据及其预热期，完整回测的 IS 逐日结果与截断数据上的默认参数运行逐项对照。OOS 不参与选参。
- `PARAM_COMBOS_TRIED: 5`，含默认配置、210 日与 294 日的窗口敏感性、使用未去噪的样本协方差作为消融、费用和滑点同时加倍。所有比较在 IS 内完成。等权基准和默认配置的截断数据检查不增加参数组合。

## 已知缺陷与局限

- 无独立非作者审查
- 资产池是事后选定的一组存续 ETF，缺少退出标的和时点成分记录，有幸存者偏差及选择偏差。各类资产的代表性也受限于这组代理 ETF。IS/OOS 边界为回顾性设定，OOS 是历史模拟。
- 开盘即时成交、碎股、固定线性摩擦和分配在除息日开盘再投均为简化。现金没有计息。模型未纳入支付日与结算时点、税费、开盘容量、部分成交或动态冲击成本。
- Yahoo 历史行情、除息记录与拆分比例可能事后修订。当前下载快照不包含历史版本。缺失或无效行情会使回测停止，Yahoo 若同时漏报整个市场的一个交易日，BIL 日历也可能漏掉该日。
- 论文墨西哥样本、周频窗口、横截面波动归一化、Tracy–Widom 筛选、Ledoit–Wolf 对照、无约束权重和相邻窗口有效前沿风险检验均未复现。本策略使用美国 ETF、单位噪声方差的 MP 近似及纯多头约束，不能用结果判断论文报告的自然非负权重是否重现。论文对照了相邻窗口风险，本回测检验的是随后实际收益路径。[论文全文](https://arxiv.org/pdf/2306.05667)
- MP 上缘依赖近似独立、同方差的噪声假设。相关结构会变化，最小生成树和簇数可能随样本跳变，簇内与簇间共享同一估计误差。纯最小方差可能集中在低波动债券或单一利率风险，即使聚类稳定也可能在利率冲击中失效。


## 审查说明

进入仓库前的审查为作者（Codex）自审，不是独立第三方审查。审查记录见 REVIEW_codex_self.md。
