# 1074_macroeconomic_forecasting_and_sovereign

状态为已回测，待 Gatekeeper 审查。仅供研究。

## 策略思路

每月估计美国劳动力市场在未来三个自然月内是否会触及压力阈值。输入为实时萨姆指标、未季调 CPI 同比和 10 年减 2 年期美国国债利差月均值，以及这三项各自的三个月变化。用训练窗内的均值和标准差标准化六个特征，取前两个主成分，再用 L2 正则化、类别加权的 Logit 计算风险分数。标签为未来三个参考月中任一月的实时萨姆指标达到 0.50 个百分点。分数达到 0.50 时配置 IEF，否则配置 SPY。组合仅做多，每次持有一只 ETF。

## 论文来源与改编

*Macroeconomic forecasting and sovereign risk assessment using deep learning techniques*，Anastasios Petropoulos, Vassilis Siakoulis, Konstantinos P. Panousis, Loukas Papadoulas, Sotirios Chatzis，2023，CC BY 4.0。[arXiv 原文](https://arxiv.org/abs/2301.09856)

原文用 1973 年 1 月至 2018 年 12 月的美国月频数据预测九项宏观和金融变量。它用当前及滞后的存款、商业贷款和同业贷款增长率刻画银行体系传导，比较逐变量贝叶斯模型平均、带 dropout 的 ReLU 网络及贝叶斯 ReLU、LWTA 网络。原文将 2006–2018 年作为样本外，比较一次性训练和逐月重估的预测误差，并指出财政变量容易受危机中的政策决策影响，深层模型的经济解释也较困难。论文未给出足以重建整个面板的逐系列来源、历史版本或发布日期，而且报告的观测总数、切分比例与日历区间并不完全一致。[原文第 3–6 节](https://arxiv.org/pdf/2301.09856)

本策略保留多变量月频输入、利用共同变化提取信息和按时间顺序评估的思路。用公开的三组指标和主成分 Logit 替代原文的银行数据、九变量联合预测及深层网络，将目标改成美国劳动力压力，并自行定义股债轮动。论文以预测误差评价模型，ETF 持仓和成交规则属于本研究的设计。

## 开源同类实现

在 arXiv、作者与机构页面、GitHub、CRAN、PyPI 和 QuantConnect 研究笔记中检索。论文专用复现包为 `none found`。检索词包括 `"2301.09856" GitHub code Petropoulos forecasting replication`、`GitHub macroeconomic recession FRED PCA logistic regression`、`statsmodels dynamic factor coincident notebook`、`PyPI macroeconomic nowcasting dynamic factor` 和 `QuantConnect recession macroeconomic FRED SPY IEF notebook`。以下参考仅用于研究，策略代码独立编写。

- **Recession Probability Model**（MIT）。阅读笔记本的同比变换、劳动力和期限利差特征、未来窗口标签及 Probit 筛选。参考未来窗口标签的定义方式。这里采用三个月的实时萨姆标签、显式成熟日、固定特征和正则化 Logit。[GitHub 笔记本](https://github.com/SecondOrderEdge/Recession_Probability_Model/blob/main/Recession_Probability_Model.ipynb) [MIT 许可证](https://github.com/SecondOrderEdge/Recession_Probability_Model/blob/main/LICENSE)
- **statsmodels 动态因子示例**（BSD-3-Clause）。阅读其变换、标准化和共同因子估计步骤。这里每次仅在已经成熟的训练数据中估计标准化和 PCA，且使用静态主成分代替状态空间和卡尔曼滤波。[官方笔记本](https://www.statsmodels.org/stable/examples/notebooks/generated/statespace_dfm_coincident.html) [BSD-3-Clause 许可证](https://github.com/statsmodels/statsmodels/blob/main/LICENSE.txt)
- **BMS**（BSD-3-Clause）。论文的对照实现，提供贝叶斯模型平均与模型空间抽样。本策略用固定维度的主成分和正则化分类器处理有限样本。[CRAN 软件包及许可证](https://cran.r-project.org/package=BMS)
- **NowcastBox**（MIT）。查阅其混频面板、历史版本和按时点评估接口。这里使用固定保守发布日期、月频特征和单一风控分类目标。[PyPI 软件包及许可证](https://pypi.org/project/nowcastbox/0.1.2/)
- **QuantConnect Research**（公开文档，示例代码许可未明确）。只读查阅把历史衰退分期与 SPY 叠加的示例。本策略以信号当时可获取的输入做前瞻分类，独立实现成交模拟。[研究示例](https://www.quantconnect.com/docs/v1/research/alternative-data)
- **yfinance PriceHistory**（Apache-2.0）。使用本地库读取 Yahoo Finance 日线和公司行动，指定纽约时区，由 Yahoo Finance 的公开图表端点提供数据。[库接口文档](https://ranaroussi.github.io/yfinance/reference/yfinance.price_history.html) [项目及许可证](https://github.com/ranaroussi/yfinance)

## 数据、训练与成交

- **数据。** yfinance 下载 SPY、IEF、BIL 的日线和分配记录。FRED 公开 CSV 提供实时萨姆指标、未季调 CPI-U、10 年减 2 年期国债利差。宏观历史从 1976 年 6 月请求，价格从 2007 年 12 月请求以保留前收盘和首个信号。`data_cache/` 保存带 `# fetched_at=` 首行的 FRED 原始响应及 yfinance 返回表的原始 CSV 序列化。`DATA_FETCHED_AT` 为本次所用快照的最近下载时间。[SAHMREALTIME](https://fred.stlouisfed.org/graph/fredgraph.csv?id=SAHMREALTIME) [CPIAUCNS](https://fred.stlouisfed.org/graph/fredgraph.csv?id=CPIAUCNS) [T10Y2Y](https://fred.stlouisfed.org/graph/fredgraph.csv?id=T10Y2Y)
- **样本。** 回测为 2008-01-02 至 2025-12-31。IS 截至 2018-12-31，OOS 从 2019-01-02 起。IS 月度扩展训练，至少使用 180 个成熟且可用的月份。OOS 沿用截至 IS 末的模型、标准化尺度和主成分。IS 与 OOS 以成交日划分，组合跨界连续运行。基准为首日开盘买入并持有 SPY，同样承担初始成交摩擦。超额夏普以 BIL 的日总回报为参照。
- **数据可用时间。** 每月以自然月末前七天为特征截止日。实时萨姆指标及 CPI 在参考月末后 45 天才可用，利差均值在参考月末后七天才可用。按可用日期向过去查找各系列完整特征，距可用日超过 75 天视为缺失。训练标签等第三个目标月结束再过 45 天才可用，带缺失的目标窗口剔除。这样历史最新月份、异步发布与训练标签分别受同一时序约束。[实时萨姆数据口径](https://fred.stlouisfed.org/series/SAHMREALTIME) [BLS CPI 发布与修订说明](https://www.bls.gov/opub/hom/cpi/presentation.htm)
- **信号与成交。** 月末最后一个实际交易日收盘生成信号，下一交易日开盘模拟成交。每边收取 2 bps 成本及 3 bps 滑点。切换先卖后买，买入单位由扣除卖出费用后的现金及买入开盘价和费用决定。允许碎股和同一开盘净额结算，现金余额下限为零。相同目标继续持有，样本末按收盘估值。换手为每边成交额占成交前组合开盘价值的比例，按 252 个交易日年化。每次买或卖计一笔。
- **价格口径。** 读取 Yahoo 已拆分调整的 OHLC，现金分红和资本利得分配在除息日按前一收盘价减去分配额的基准再投资，开盘及收盘使用同一因子。成交规模只用开盘价、此前持有单位和已知除息数据。成交日收盘价用于当日收盘估值。回测以合成总回报单位计量。[yfinance 日线接口](https://ranaroussi.github.io/yfinance/reference/yfinance.price_history.html)

## 稳健性与前视自查

- `PARAM_COMBOS_TRIED: 4`，含默认两主成分，以及三个仅在 IS 运行的对照，分别取一个、三个主成分，以及每边额外增加 10 bps 成本（总摩擦 15 bps）。默认参数由候选改编设计预先确定，OOS 只运行默认组合。程序打印 IS、OOS、全期和基准指标，最后一行为 `RESULTS_JSON`。
- 核对信号与成交间隔、按发布日期筛选特征及标签、拆分与除息调整、IS/OOS 边界。通过截断未来宏观观测比较早期决策，通过更改 IS 之后成熟的标签比较 OOS 决策，并通过改变成交日收盘价检查开盘买入单位。

在本目录执行 `/workspace/investment-system/strategies/.venv/bin/python strategy.py`。

## 已知缺陷与局限

- 无独立非作者审查
- 固定选择今天仍存在的 SPY、IEF 和 BIL，存在事后选池及幸存者偏差。美国股债相关性会随通胀和利率制度变化。IEF 有久期风险，股债可以同步回撤。
- OOS 切分是回顾性的，且在研究设计时已知重大历史事件。极端劳动力压力在训练样本中稀少，三个月重叠标签会减少有效独立样本数。类别加权后的分数可用于同一模型的排序与阈值判断，绝对概率缺乏校准。萨姆阈值衡量就业压力，覆盖范围与 NBER 定义的衰退及主权信用事件均有差异。
- FRED 发布滞后是固定近似。实时萨姆指标采用 FRED 收录的当时失业率历史，早期记录为回溯计算。未季调 CPI-U 避开常规季调修订，但偶发勘误、利差来源历史变化、发布日期错配和数据商回溯修订仍可能影响结果。未逐笔重建首次发布快照，假期与停摆会延误发布，缺失特征可能沿用较早月份。[萨姆指标说明](https://fred.stlouisfed.org/series/SAHMREALTIME) [BLS 统计勘误](https://www.bls.gov/errata/) [利差数据说明](https://fred.stlouisfed.org/series/T10Y2Y)
- 开盘完全成交、固定摩擦、碎股、即时分红再投资和同一开盘净额结算均作简化处理。模拟省略结算期、税费、流动性约束和市场冲击，ETF 现金分配和拆分依据 Yahoo 记录。[yfinance 日线接口](https://ranaroussi.github.io/yfinance/reference/yfinance.price_history.html)
- 原文的九变量联合预测、银行传导变量、动态神经网络、贝叶斯基准和预测误差比较均未复现，研究结论仅适用于此公开数据改编的美国股债轮动。[原文](https://arxiv.org/abs/2301.09856)
