# 1083_ a_nonlinear_target_factor_model_with_att

仅供研究，待 Gatekeeper 审查。

## 论文与策略

Alessio Brini、Ekaterina Seregina，2026，*A Nonlinear Target-Factor Model with Attention Mechanism for Mixed-Frequency Data*。arXiv 非独占分发许可。 [原文](https://arxiv.org/abs/2601.16274)

论文 v2 第 2–5 节从时间与横截面加权的线性因子模型出发，以非线性 MPTE 编码器处理不同频率的变量观测。实证使用 2025 年 3 月版本的 FRED-MD 和 FRED-QD，覆盖 1959 年第一季度至 2025 年第一季度的 48 个序列，逐个预测 13 项季度指标。模型以两年为输入窗，纳入预测季度内已发布的前两个月观测。作者按时间划分训练、验证与留出样本，在训练结束后冻结模型，并与 AR、MIDAS、OLS、XGB 和前馈网络比较。不同目标的相对表现有差异。线性推断依赖注意力权重集中度等条件，理论保证未扩展到混频非线性编码器。 [论文 v2 全文](https://arxiv.org/html/2601.16274v2)

本策略保留两年混频上下文、按上下文相似度动态加权、目标导向的低维投影与样本外冻结。每个频率各自以最近已可用的一期作为查询，对同期以前的向量按标准化后的距离和时间衰减加权。把最近向量及加权历史向量送入两成分偏最小二乘回归（PLS），预测下一次开盘至下次调仓开盘的 SPY 与 SHY 总收益差。预测为零时两只 ETF 各占一半，预测差在正负两个百分点之间时线性调整 SPY 权重，到边界后饱和。收益差标签、股债配置与撮合属于本研究设计。

## 开源同类实现

- Brini 与 Seregina 的 MPTE 作者仓库，公开可阅，未声明代码许可。阅读了 FRED 长表转换、上下文窗口、训练样本标准化与 Transformer 编码器。借鉴保留各频率窗口、以训练样本估计标准化尺度的思路。自行编写按发布日期切窗和基于距离的加权，并用 PLS 估计目标相关因子。未复制代码或下载仓库数据。 [作者仓库](https://github.com/Alessiobrini/mixed-panels-transformer-encoder)
- statsmodels `DynamicFactorMQ`，BSD-3-Clause。对照了按月频和季频构造输入的源码及 Chad Fulton 的混频预测示例。保留各频率以自身时钟进入模型的思路，分别聚合两个原生窗口。示例以状态空间方法和 EM 估计动态因子，本策略采用距离加权与 PLS，不使用全样本平滑。示例网页未单列许可，作为阅读参考。 [源码](https://www.statsmodels.org/stable/_modules/statsmodels/tsa/statespace/dynamic_factor_mq.html) [示例](https://www.chadfulton.com/topics/statespace_large_dynamic_factor_models.html) [PyPI 与许可证](https://pypi.org/project/statsmodels/)
- 策略调用 scikit-learn 的 `PLSRegression`（BSD-3-Clause）拟合监督式低维投影，未复制其源码。 [接口文档](https://scikit-learn.org/stable/modules/generated/sklearn.cross_decomposition.PLSRegression.html) [许可证](https://github.com/scikit-learn/scikit-learn/blob/main/COPYING)
- 完整的 ETF 轮动复现包、QuantConnect 或 Quantopian 笔记本及专用 PyPI 包为 `none found`。检索包括 `"A Nonlinear Target-Factor Model with Attention Mechanism for Mixed-Frequency Data" GitHub replication`、`Brini Seregina 2601.16274 MPTE PyPI`、`FRED-MD FRED-QD mixed frequency nowcast Python GitHub PyPI` 和 `site:quantconnect.com macroeconomic data FRED regime asset allocation`。

## 数据、样本与成交

- Yahoo Finance 经 `yfinance` 提供 SPY、SHY、BIL 日线和分配记录。SPY 买入持有为基准，初次开盘买入也扣费。BIL 用作同期每日超额 Sharpe 的参考。FRED 公开 CSV 提供每日美国国债利率 `DGS3MO`、`DGS2`、`DGS10`、联邦基金有效利率 `DFF` 及三组双边汇率 `DEXJPUS`、`DEXUSUK`、`DEXCAUS`。FRED CSV 原始响应和 yfinance 返回的完整表格以带抓取时间的 CSV 缓存在 `data_cache/`。
- 月频块包括 10 年减 3 个月、10 年减 2 年的期限利差、短端国债利率与有效联邦基金利率之差，以及 10 年期收益率的月均变化。季频块包括有效联邦基金利率季均变化、三组双边汇率季均值的对数变化。以已结束的月或季度内的公开观测自行聚合。月末和季末加 14 个自然日后才把对应聚合值纳入信号，覆盖日频 H.15 和周频 H.10 的常规发布时间。 [H.15 发布说明](https://www.federalreserve.gov/releases/h15/) [H.10 发布说明](https://www.federalreserve.gov/releases/h10/)
- 行情与特征预热从 2009 年开始。绩效样本为 2015-01-02 至 2025-12-31。IS 截至 2020-12-31，OOS 从 2021-01-04 起。IS 用当时已结束的月度标签做扩展窗拟合，OOS 冻结分样日可取得的训练样本和标准化参数。组合连续运行。
- 月末最后一个交易日收盘后生成信号，默认下一交易日开盘成交。以成交日开盘价、开盘市值与可用现金计算份额，允许碎股，单边佣金 2 基点、滑点 3 基点，按成交名义金额分别计提。成交日收盘价用于收盘估值。组合仅做多，现金始终非负。
- 使用 Yahoo 的拆股调整开盘价与收盘价，在每个除息日开盘将当日分配按开盘价再投资，以相同累积因子向前构造总收益开盘与收盘序列。训练标签使用总收益开盘比值，模型特征来自 FRED。`turnover` 为年化买卖名义金额之和除以各次成交前组合市值，`n_trades` 为有模拟成交的标的笔数。

## 前视自查与稳健性

- 核对了信号与开盘成交的交易日间隔、各频率聚合窗口及可用日、训练标签结束日，以及 OOS 冻结边界。截断 IS 后独立重建的默认信号与模拟成交逐日一致。扰动成交日收盘价后，模拟成交份额保持一致。逐笔重算确认现金非负。更改 OOS 开盘价后，目标权重保持一致。等比例缩放历史价格与分配得到相同的总收益路径，改变后续分配也未改变先前的复权值。
- `PARAM_COMBOS_TRIED: 5`。包括官方配置、相似度温度 0.75 和 1.25、仅按时间衰减的对照，以及佣金和滑点同时翻倍。四个替代组合只运行 IS，官方配置在运行前固定，稳健性结果随脚本输出。

```bash
/workspace/investment-system/strategies/.venv/bin/python strategy.py
```

## 已知缺陷与局限

- 无独立非作者审查
- 固定资产池按今天仍存续的美国 ETF 回溯选出，存在事后选样与幸存者偏差。回顾性划分的 OOS 仍会受研究设计选择影响。
- FRED 特征是金融价格和利率的自行聚合。与论文的实体经济统计和原生季度目标存在差异。用保守且固定的滞后近似历史可用时点，未逐日重放逐项发布记录。FRED 和 Yahoo 的历史纠错仍可能改变重跑结果。
- 未复现 Transformer、变量嵌入、学习式注意力、辅助面板迁移效率检验，以及论文的宏观预测比较和消融全套实验。这里的相似度、衰减与仓位映射是固定设计。
- PLS 只由有限且相关的月度收益样本估计。政策与市场结构变化可能使冻结后的因子失效。SPY 与 SHY 都可能下跌，通胀或利率冲击可同时损害股债组合。
- 模拟把除息日分配视为开盘立即再投资。碎股、开盘成交、即时结算、线性费用与零息余款是简化，未覆盖税费、订单深度、开盘流动性与随成交量变化的冲击。
