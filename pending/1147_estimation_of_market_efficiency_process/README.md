# 1147_estimation_of_market_efficiency_process

研究状态：已回测，待审查。

## 思路与原论文

候选 C608 来自 Maria Kulikova 与 Gennady Kulikov（2023）的 *Estimation of market efficiency process within time-varying autoregressive models by extended Kalman filtering approach*。该预印本采用 arXiv 永久非独占许可，期刊版刊于 2022 年。 [arXiv:2310.04125](https://arxiv.org/abs/2310.04125) · [全文](https://arxiv.org/html/2310.04125v1)

作者以标普 500 综合指数和道琼斯工业平均指数的月度对数收益估计弱式效率的变化。摘要及表 2 的样本为 1927 年 11 月至 2020 年 6 月，正文的数据说明和部分图延伸至 2020 年 7 月。作者先用 80 个月滚动自相关与 Ljung–Box 检验刻画序列依赖，再比较线性卡尔曼滤波与扩展卡尔曼滤波（EKF），以及同方差、GARCH 和系数漂移设定。论文通过创新项似然和 MATLAB `fmincon` 标定参数，并用滚动自相关作为跟踪参照。作者在同方差模型比较中选择了无漂移的式（5）。 [原论文第 3–4 节及附录](https://arxiv.org/html/2310.04125v1)

本研究实现式（5）–（7）的两维 EKF，状态为时变 AR(1) 系数 β 和去均值的月度对数收益。β 按无漂移随机游走更新，协方差传播保留状态依赖的过程噪声载荷。对 SPY 和 DIA 分别估计 β，两者各从一半资金起步，独立运行。上月收盘后 β 大于零时，对应部分持有 ETF。β 小于或等于零时，对应部分持有现金。两部分的权重随后随各自收益变化。

均值与同方差收益噪声用标定期的样本均值和样本方差估计并冻结。β 初值为零，初始协方差为单位矩阵。默认的 β 过程方差为 `0.0001`，收益测量噪声方差采用论文的 `0.000001`。过程方差和零阈值在运行前固定，样本外只做单向状态更新。ETF、固定标定期和多头／现金映射是本研究的设定。原论文考察系数跟踪与效率检验，未给出这套配置的交易规则或业绩。 [原论文第 4 节及附录](https://arxiv.org/html/2310.04125v1)

## 开源同类实现

查找原论文专用的作者代码及复现包，结果为 `none found`。检索覆盖 arXiv／期刊、GitHub、PyPI 以及 QuantConnect／Quantopian 教程，使用 `2310.04125 Kulikova Kulikov MATLAB code replication`、`time-varying autoregressive Kalman Python GitHub`、`FilterPy extended Kalman PyPI`、`QuantConnect Quantopian Kalman adaptive market equity autoregression` 等查询。实现独立编写，以下资料用于方法对照。

- **statsmodels 自定义状态空间示例 Model 1（BSD-3-Clause）**。参考时变回归如何把随机游走系数与观测噪声分开。示例以外生变量作观测载荷，并展示整段平滑状态。本策略采用原论文的非线性状态转移，在固定标定后逐月更新，只使用当时的滤波状态。 [示例源代码](https://www.statsmodels.org/stable/examples/notebooks/generated/statespace_custom_models.html) · [许可证](https://github.com/statsmodels/statsmodels/blob/main/LICENSE.txt)
- **FilterPy EKF（MIT）**。参考预测与观测更新的分工，以及标量观测下的 Joseph 型协方差更新。本策略按论文单独计算非线性预测、转移雅可比和状态依赖的噪声载荷。 [EKF 源代码](https://filterpy.readthedocs.io/en/latest/_modules/filterpy/kalman/EKF.html) · [PyPI](https://pypi.org/project/filterpy/) · [许可证](https://github.com/rlabbe/filterpy/blob/master/LICENSE)
- **Kalman Filter-Based Granger Causality（BSD-3-Clause）**。该相邻方法用线性滤波递推估计多变量时变 AR 系数，再比较预测误差做 Granger 检验。本研究只估计两个独立的单变量系数，未采用其实现或数据。 [GitHub](https://github.com/alphanumericslab/kalman-granger-causality)

## 数据、样本与成交

- 数据全部来自 Yahoo Finance 的免费日线，通过 yfinance 获取 SPY、DIA 和 BIL。SPY、DIA 使用默认配置指定期间内的共同历史，BIL 从其可得日期开始。下载块在 `data_cache/` 保存 yfinance 原始返回表的完整 CSV，每个文件首行记录 UTC 抓取时间。同一日期范围再次运行会使用这些快照。 [yfinance 历史接口](https://ranaroussi.github.io/yfinance/reference/yfinance.price_history.html) · [yfinance Apache-2.0 许可证](https://github.com/ranaroussi/yfinance/blob/main/LICENSE.txt)
- 历史请求范围为 1998-02-01 至 2025-12-31。标定使用截至 2004-12-31 的完整月收益。2005–2007 年用于滤波预热。IS 为 2008-01-02 至 2020-12-31，OOS 为 2021-01-04 至 2025-12-31。OOS 沿用上一交易日的头寸和滤波状态，不重新建仓或标定。
- SPY 和 DIA 使用 `auto_adjust=False` 返回的 Yahoo 拆分调整开盘价和收盘价。现金分配单独处理。信号把除息日的 `(收盘价 + 每份现金分配) / 前收盘价` 连乘为月度总收益，再取对数。成交数量使用当日开盘价。交易日收盘仅用于估值及其后可用的信号。
- 当月最后一场交易的收盘数据只影响下一交易日或之后的成交。默认滞后一个交易日，即下月首个交易日开盘模拟成交。买入价加 3 bps 滑点，卖出价减 3 bps，两边各按成交额扣除 2 bps 手续费。买入数量根据开盘执行价和扣费后预算计算，允许分数份额，现金不透支。
- 除息日前收盘持有者在除息日收盘确认现金分配应收，延迟 60 个日历日后在首个交易日转成可用现金。空仓现金不计息。买入并持有基准同样初始等权、各自持有 SPY 和 DIA，并在月初再投资已到账分配，使用相同的成本与滑点。超额 Sharpe 从日收益扣除 BIL 的 `Adj Close` 日收益，BIL 不参与信号或成交。
- 年化按 252 个交易日计算。换手率为每日成交份额按开盘价计价的合计额除以交易前开盘组合市值，再进行年化。成交笔数含分红再投资，区间边界无需模拟清仓。

## 稳健性与前视自查

`PARAM_COMBOS_TRIED: 4`。默认配置运行全区间。两个过程方差敏感性设定分别取默认值的一半和两倍，另一个设定将手续费和滑点同时提高至两倍。三组变体只用截断后的 IS 数据，默认配置在运行前确定。

- **信号滞后**。逐月核对信号的实际执行日期，并扰动首个成交日的收盘价。当日开盘目标、成交笔数及开盘成交额均保持一致。
- **数据可得时间**。模型仅用月末已结束交易的日线和当时已生效的除息金额。测试覆盖除息日买入未获当期分配、前一日持有者确认应收，以及模拟到账前现金不可再投入。
- **拆分与复权**。检查了快照的拆分字段。SPY 和 DIA 的样本中无拆分事件。BIL 的反向拆分前后 `Adj Close` 连续，用于当日收盘后的业绩比较。
- **IS/OOS 隔离**。对 IS 末日及一个 OOS 月中的日期分别截断输入，重算后与完整运行的信号和逐日成交结果吻合。均值和方差只从评价开始前的标定样本得到。

在本目录运行以下命令。标准输出包含成交数、基准、稳健性和末行 `RESULTS_JSON`。

```sh
/workspace/investment-system/strategies/.venv/bin/python strategy.py
```

## 已知缺陷与局限

- 无独立非作者审查
- SPY 与 DIA 是事后固定的存续 ETF，存在标的选择和幸存者偏差。两者高度重叠，研究只反映美国大型股市场的一段历史。
- OOS 边界是回顾性划定的，未做前瞻实盘试验。部分 OOS 数据已早于 arXiv 发布日。月度样本和仓位切换有限，跨市场及长期稳定性仍不确定。
- 开盘价与分数份额是假设成交，使用固定滑点、固定费率和全额成交。未建模盘口深度、市场冲击、税费或卖款结算。分配应收按固定天数到账，和实际付款日可能有差异。闲置现金零收益会影响与 BIL 的比较。
- Yahoo 历史收盘、除息、拆分及 BIL 复权因子可能被修订。当前缓存是一次性历史快照，未保留每个交易时点的数据版本。多数历史日线只核对了 ETF 间的一致性，共同缺失的交易日可能无法检出。
- 本研究以 ETF 总收益替代原文指数收益，采用同方差模型和预样本矩估计。未复现世纪尺度样本、GARCH EKF、漂移模型比较、滚动显著性检验或原作者的似然联合标定。 [原论文](https://arxiv.org/abs/2310.04125)
- β 的符号是研究中的配置规则。β 接近零时容易翻转，且状态模型没有限制每期 β 的取值或要求统计显著。正自相关也可能意味着下跌延续。多头策略可能在下行期持有，现金状态也可能错过反弹。
