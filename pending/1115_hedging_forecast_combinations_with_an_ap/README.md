# 1115_hedging_forecast_combinations_with_an_ap

已回测，待审查。对应候选 C575。

## 研究思路

每月预测九只美国行业 ETF 相对 SPY 的下一持有期总收益。四组随机森林分别使用中长期动量、相对强弱和风险特征、股债市场状态，以及这些特征的合并集合。按对冲后的预测排名，等权配置前三只行业 ETF。预测系数允许为负，所模拟的 ETF 配置始终为多头。

**原论文** *Hedging Forecast Combinations With an Application to the Random Forest*，Elliot Beck, Damian Kozbur, Michael Wolf，2023，CC BY 4.0。[arXiv](https://arxiv.org/abs/2308.15384)

论文将预测组合的均方误差表示为组合误差的方差加上偏差平方。它约束组合权重之和为 1、绝对值之和不超过 κ，允许用负权重抵消预测偏差。作者按 6,000 至 100,000 条观测的条件筛选 Penn Machine Learning Benchmarks，实证使用其中 14 个人工或真实横截面回归数据集。作者比较了多种训练样本量，使用 500 棵树、每种设置 100 次随机切分、树在训练样本上的残差、二次逆收缩协方差（QIS）和默认 κ = 2。作者另报告，其时间序列实验中的对冲随机森林整体未胜过普通随机森林。[论文全文](https://arxiv.org/pdf/2308.15384)

本策略沿用均方误差目标、权重约束和默认 κ = 2。组合对象是固定定义的四组森林，单棵树在各自森林内等权。森林每月使用最近 60 个已兑现月度标签重训，至少需要 24 个月。组合权重使用此前实际发出的预测和已兑现收益估计，最多取最近 36 个预测月，至少需要 18 个月。误差协方差使用 Ledoit–Wolf 线性收缩，约束优化使用 SciPy SLSQP。

## 开源同类实现

- 第一作者 Elliot Beck 的 R 包 **hedgedrf**（GPL-3，经 CRAN GitHub 镜像审阅）。源码以 ranger 获得全体训练样本上的逐树残差，以 QIS 估计协方差，再用 CVXR 求满足净权重和总敞口约束的最优解。这里借鉴目标和约束，独立编写 Python 实现，将权重分配给整组森林，以逐月兑现的误差和线性收缩替代训练残差和 QIS。 [hedgedrf 源码和许可声明](https://github.com/cran/hedgedrf)
- **scikit-learn**（BSD-3-Clause）。直接调用公开的随机森林接口，参考时间序列切分源码和文档中的训练截止与间隔规则。这里按每个标签实际兑现的开盘日筛选，处理整月的多 ETF 面板，独立编写切分逻辑。 [随机森林接口](https://scikit-learn.org/stable/modules/generated/sklearn.ensemble.RandomForestRegressor.html) [时间序列切分文档](https://scikit-learn.org/stable/modules/generated/sklearn.model_selection.TimeSeriesSplit.html) [切分源码](https://github.com/scikit-learn/scikit-learn/blob/main/sklearn/model_selection/_split.py) [许可证](https://github.com/scikit-learn/scikit-learn/blob/main/COPYING)
- **yfinance**（Apache-2.0）是数据客户端。PyPI、GitHub、QuantConnect 和 Quantopian 检索使用了论文全名、`2308.15384` 和 `hedged random forest Beck Kozbur Wolf replication notebook tutorial`，未找到可直接作同类策略参考的独立 Python 复现。 [yfinance 项目页及许可证](https://pypi.org/project/yfinance/)

## 数据、样本与回测规则

- Yahoo Finance 免费日线和公司行动由 yfinance 下载。固定行业池为 XLB、XLE、XLF、XLI、XLK、XLP、XLU、XLV、XLY。SPY 用于标签和被动买入持有基准，IEF 用于利率环境特征，BIL 的日总收益仅用于超额夏普。完整下载表按原样序列化为 CSV，缓存首行记录 UTC 获取时间。 [Yahoo Finance 历史行情](https://finance.yahoo.com/quote/SPY/history/)
- 数据自 2007-06-01 起用于预热，回测为 2014-01-02 至 2025-12-31。样本内截至 2019-12-31，样本外从 2020-01-02 起，延续上一日配置。默认设定固定，样本外按相同规则滚动更新模型和预测权重。
- 月末收盘后用当日及此前数据产生信号，在下一交易日开盘调整。使用当日开盘价计算数量，先卖后买，按可用资金缩减买入，现金下限为零。每笔单边成交收 3 bps 费用和 4 bps 滑点，按开盘名义金额扣减。基准首次开盘建仓采用相同费用和滑点。
- 使用 Yahoo Finance 拆分调整后的开盘和收盘价。分红和资本利得分配在除息日开盘按该开盘价再投资于隔夜持有份额。该规则同时用于总收益特征、标签和组合估值。期末按收盘估值。换手率为年化双边成交名义金额占成交前组合价值的比例。

## 稳健性与前视自查

`PARAM_COMBOS_TRIED: 5`。正式回测用 κ = 2。样本内另外运行 κ = 1.5、κ = 2.5、四组森林预测等权、费用及滑点各翻倍四种设定。各设定的指标由运行脚本打印在 `ROBUSTNESS` 下。

- **信号滞后**。特征为截至月末收盘的向后窗口，次一交易日才调整，调仓数量只读取当日开盘价和已有份额。标签为本次调仓开盘至下次调仓开盘的相对总收益。训练和估权都要求终点开盘已发生。
- **数据发布时间**。只用日线行情和已发生的除息事件，收盘行情在信号时点后才能用于下一交易日成交。分配从除息日起计入，BIL 只作事后绩效度量。
- **拆分与调整**。使用供应商拆分后的统一份额单位，收益与特征用价格比率。在除息前买入并持有到除息日的份额享有该笔分配，开盘新买入的份额从成交后才开始计收益。
- **样本分离**。所有稳健性回测以截断于样本内的原始表为起点。脚本再逐项比较完整数据与截断数据下的样本内预测、已兑现误差以及每日成交和收益。

在本目录运行：

```bash
/workspace/investment-system/strategies/.venv/bin/python strategy.py
```

## 已知缺陷与局限

- 无独立非作者审查
- 行业池在研究时固定，集中于留存至今的九只早期行业 ETF，存在存续偏差，也缺少后来成立的行业基金。基金内部成分、行业边界和权重随时间变化。
- 样本内与样本外分界、特征组、滚动窗口和组合规则均为回顾性研究设定。样本外是按历史时序复演，未经过前瞻跟踪。
- 历史日线与公司行动可能被供应商修订。下载快照缺少逐时点发布版本和支付日，整市场若同日缺报，也可能影响由价格日历推断的月末。
- 模拟用开盘价加固定摩擦、可分割份额与同一开盘的售出资金，忽略成交量约束、开盘竞价容量、交收限制、税务、残余现金利息和期末清算。除息日即时再投资早于实际支付。
- 论文的逐树加权、QIS、PMLB 随机切分与预测 RMSE 对照实验未复现。行业收益相关，跨行业误差并非独立，周期切换会使误差均值、协方差和权重不稳定。预测误差改善也未必带来排序或净收益改善。
- 组合始终偏向美国股票市场，前三行业的集中度可能增加回撤。SPY 的行业权重和投资目标与轮动组合不同。
