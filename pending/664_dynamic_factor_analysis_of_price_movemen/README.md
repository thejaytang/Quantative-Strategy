# 664 美国行业 ETF 动态因子配置

## 论文来源

**Dynamic Factor Analysis of Price Movements in the Philippine Stock Exchange**  
Brian Godwin Lim, Dominic Dayta, Benedict Ryan Tiu, Renzo Roel Tan, Len Patrick Dominic Garces, Kazushi Ikeda  
2025（预印本）。[arXiv:2510.15938](https://arxiv.org/abs/2510.15938)

论文从 2015 年至 2020 年的菲律宾股市日收益中提取共同因子。个股价格来自 fastquant 封装的 Phisix API，PSEi 来自 Stooq，删除缺失率超过 1% 的股票后保留 72 只。作者用卡尔曼方法和极大似然估计状态空间模型，参考 Bai–Ng 信息准则与 BIC 选择阶数，并用 PSEi 和 Barron’s 提供的 CAPM β 做外部对照。双因子规格采用 VAR(2) 和资产特有误差 AR(5)，也用于 2021 至 2022 年菲律宾 GDP 增长率临近预测，预测部分在样本外使用滤波因子。论文指出高斯误差、横截面独立及固定条件方差的假设可能限制模型。 [论文全文](https://arxiv.org/html/2510.15938v1)

## 模型与配置规则

研究假设是共同因子的近期走势可为行业轮动提供信号。每个月末对九只美国行业 ETF 的日总回报拟合双因子 VAR(2) 状态空间模型。用评分段之前连续 252 个交易日的均值、标准差和 EM 极大似然估计参数。固定这些参数，用随后 84 个交易日的收益逐日更新卡尔曼状态。以最近 63 日的平均滤波状态乘以行业载荷，再乘回训练期的行业标准差，得到各行业近期共同收益成分。按该成分降序选取四只等权做多。用因子与载荷的乘积打分可消除因子符号翻转对排序的影响。

本研究移植了论文的共同收益分解和双因子 VAR(2)，用独立白噪声简化行业特有误差，以 EM 计算似然估计，并固定模型阶数。实证任务从菲律宾股市的因子解释与 GDP 临近预测改为美国 ETF 的行业排序和月度配置。

## 开源同类实现

- 作者的 DynamicFactorAnalysis（MIT）。阅读了 `DynamicFactorModel` 和菲律宾股价示例。示例通过信息准则挑选模型、用 Powell 求解、用平滑状态解释历史收益，并把外部 β 用于诊断。借鉴了状态方程与载荷解释。此处固定阶数，滚动估计，评分用后续滤波状态，也未使用仓库数据。 [项目](https://github.com/briangodwinlim/DynamicFactorAnalysis) · [模型代码](https://github.com/briangodwinlim/DynamicFactorAnalysis/blob/main/dynamicfactoranalysis/DynamicFactorModel.py) · [示例](https://github.com/briangodwinlim/DynamicFactorAnalysis/blob/main/examples/DynamicFactorModel/DynamicFactorModel.ipynb) · [许可证](https://github.com/briangodwinlim/DynamicFactorAnalysis/blob/main/LICENSE)
- statsmodels（BSD 3-Clause）。阅读了动态因子教程的标准化、状态空间设定和滤波输出，并使用已安装库的 `DynamicFactorMQ.fit_em` 和 `extend` API。教程用低频经济数据演示共同周期，本研究用日频行业收益和独立的逐日滤波评分段。回测代码均为本目录编写。 [教程](https://www.statsmodels.org/stable/examples/notebooks/generated/statespace_dfm_coincident.html) · [DynamicFactor API](https://www.statsmodels.org/stable/generated/statsmodels.tsa.statespace.dynamic_factor.DynamicFactor.html) · [DynamicFactorMQ API](https://www.statsmodels.org/stable/generated/statsmodels.tsa.statespace.dynamic_factor_mq.DynamicFactorMQ.html) · [EM API](https://www.statsmodels.org/stable/generated/statsmodels.tsa.statespace.dynamic_factor_mq.DynamicFactorMQ.fit_em.html) · [PyPI](https://pypi.org/project/statsmodels/) · [许可证](https://github.com/statsmodels/statsmodels/blob/main/LICENSE.txt)
- 另查阅了 GitHub 上以 PCA 和卡尔曼时变载荷做残差交易的 `dynamic-factors`、动态行业 β 的 ETF-Risk-Lab，以及 PyPI 上着重混合频率预测的 `dfm-python`。QuantConnect 的行业因子轮动使用订阅数据，其因子文档所列行业 ETF 统计套利也交易残差。另有 QuantConnect 课程示例以动量或 XGBoost 轮动。以上项目均未复用代码或数据，检索范围内未找到同规格的开盘成交回测。 [dynamic-factors](https://github.com/MiniKetch/dynamic-factors) · [ETF-Risk-Lab](https://github.com/vivek-v-rao/ETF-Risk-Lab) · [dfm-python GitHub](https://github.com/minkeymouse/dfm-python) · [dfm-python PyPI](https://pypi.org/project/dfm-python/) · [QuantConnect 轮动](https://www.quantconnect.com/research/17896/factor-sector-rotation-with-kavout/) · [QuantConnect 因子文档](https://www.quantconnect.com/docs/v2/writing-algorithms/datasets/quantconnect/factors) · [QuantConnect 课程示例](https://github.com/jsboige/CoursIA/blob/main/MyIA.AI.Notebooks/QuantConnect/partner-course-quant-trading/kit-transitoire/README.en.md)

## 回测口径

- 数据取自 yfinance 的免费日线，缓存于 `data_cache/`。XLB、XLE、XLF、XLI、XLK、XLP、XLU、XLV、XLY 为固定行业池。SPY 从首日开盘买入持有。BIL 的日总回报仅用于计算超额 Sharpe。
- 数据从 2008-01-01 开始供预热。样本内为 2010-01-01 至 2020-12-31，样本外为 2021-01-01 至 2025-12-31。实际起止取交易日。样本外延续年末原有仓位，模型按相同规则滚动更新。样本划分为历史回放。
- 月末收盘后形成目标，默认下一交易日开盘模拟成交。旧仓计入前收至开盘的变化，按开盘市值和可用资金定量，先卖后买。成交后以当日收盘估值。单边交易成本 5 bp，滑点 5 bp，两者均按每笔名义成交额计提。现金不计息，允许零碎份额和分红再投资的总回报近似。
- 使用 `auto_adjust=True` 的总回报口径，以调整收盘价比值计算模型输入，以调整开盘价与前收之比计算隔夜收益，以同日调整收开之比计算日内收益。权重和成交金额按开盘可用资金计算。未来拆股与分红引起的共同调整尺度会在同一 ETF 的相邻价格比值中抵消。成交日收盘仅用于成交后的估值。
- 年化按 252 个交易日。换手为买卖名义额之和除以成交前组合市值后的日均值，再年化。交易笔数按实际成交的 ETF 买卖条目计。SPY 适用同一成本，首日 BIL 收益从开盘起算。
- 行业池在样本开始前已上市。回溯时选择沿用至今的九只基金，仍存在幸存者与资产池选择偏差。行业分类、指数权重和基金覆盖范围也会随时间变化。

## 前视自检与稳健性

- 每次训练和标准化都截止于评分段之前，评分最后一笔输入是信号日收盘，成交至少晚一个交易日。模型估计使用训练段内的平滑状态，评分使用逐日滤波状态。截断或改动首个样本外信号日之后的收益，得到了相同的因子评分。
- 信号输入仅为已收盘的行业行情。成交用当时的开盘价定量，BIL 只作事后绩效比较。改变成交日收盘价，开盘换手和笔数保持一致。
- 拆股和分红的复权价格仅用于计算同一基金的价格比值。对同一基金的开盘及收盘序列同步乘一个常数，模拟结果一致。
- 样本内分别把趋势窗口改为 42 日和 84 日，把训练窗口改为 315 日，并将成本和滑点同时提高到三倍。四个变体均只运行样本内。`PARAM_COMBOS_TRIED: 5` 包含默认规格。正式输出使用预设的默认规格。

## 风险与运行

共同因子可解释同期走势，其持续性仍需检验。滚动估计容易受极端收益、行业共振及结构变化影响。EM 到达迭代上限时使用已获得的有限估计并在输出中计数。策略集中于少数美国行业，承担股票市场回撤和行业轮动风险。开盘价格、固定滑点和零碎份额是模拟假设，未建模流动性冲击、税负和实际分红再投资时点。状态为待复核。

在本目录运行以下命令。

```bash
/workspace/investment-system/strategies/.venv/bin/python strategy.py
```


## 审查说明

进入仓库前的审查为作者（Codex）自审，不是独立第三方审查。审查记录见 REVIEW_codex_self.md。
