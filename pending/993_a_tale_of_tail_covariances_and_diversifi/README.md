# 993 尾部协方差跨资产配置

状态为已回测，待 Gatekeeper 审阅。

## 论文与策略

*A Tale of Tail Covariances (and Diversified Tails)*，Jan Rosenzweig，2023 年，CC BY 4.0。[arXiv 论文](https://arxiv.org/abs/2302.13646) · [全文](https://arxiv.org/html/2302.13646v1) · [许可证](https://creativecommons.org/licenses/by/4.0/)

论文用高阶矩强化极端收益在样本中的影响，以近似互信息框架下的尾部独立成分分析（ICA）。式（10）将收益与另一资产的奇次幂配对，得到通常不对称的尾部协方差矩阵。原文使用经分红与拆股调整的 Russell 3000 个股日收益，并将个股非交易日的收益置零，在 2014 年 10 月至 2018 年 9 月估计 500 个独立成分，在 2018 年 10 月至 2022 年 9 月检验尾部分散效果。实证用 Correa 法估计边际熵，并对照四阶与二十阶矩目标。论文没有说明行情供应商、历史成分股的选取规则及执行成本，也指出压缩最极端收益会使较小幅度的大变动更常见。

本研究在 ETF 基底上估计论文式（10）的四阶切片。令 `X` 为最近 252 个日总收益经逐列去均值后的矩阵，`T = Xᵀ(X³)/252`，立方逐元素计算。将 `T` 的每列除以该列对应立方收益的样本标准差，得到 `P`。`Pᵀw` 衡量组合收益对各标的尾部的暴露。最小化 `||Pᵀw||²` 的二次形式，先按 `PPᵀ` 的平均对角值统一缩放，再加入 `0.05 I` 正则项。每月用 SciPy SLSQP 求权重，约束为满配、只做多、无杠杆，单只目标权重上限 30%。窗口、正则和上限在运行前固定；方法保留尾部协方差切片，简化了原文的白化、ICA 联合求解和熵比较。

## 开源同类实现

- Riskfolio-Lib Tutorial 37（BSD-3-Clause）以公开复权日收益估计历史共峰度，示范用峰度风险作静态组合的比率优化。本研究借鉴高阶矩估计与配置联动的思路，采用四阶矩的非对称二维切片和滚动约束二次规划。[教程](https://github.com/dcajasn/Riskfolio-Lib/blob/master/examples/Tutorial%2037%20-%20Mean%20Kurtosis%20Optimization.ipynb) · [PyPI](https://pypi.org/project/riskfolio-lib/) · [许可证](https://github.com/dcajasn/Riskfolio-Lib/blob/master/LICENSE.txt)
- `highOrderPortfolios`（GPL-3.0）的 `MVSK.R` 用完整高阶矩构造样本目标与梯度，并以逐次凸近似求解。参考了在投资约束内显式定义高阶风险目标的做法。本研究只对论文指定的切片作标准化及正则化，可直接求解凸二次目标。[R 源码](https://github.com/dppalomar/highOrderPortfolios/blob/master/R/MVSK.R) · [CRAN 与许可证](https://cran.r-project.org/web/packages/highOrderPortfolios/index.html)

原文配套实现和复现包的搜索结果为 `none found`。检索了 arXiv、GitHub、PyPI、教程与 QuantConnect／Quantopian，搜索词包括 `"A Tale of Tail Covariances" Rosenzweig code github paper QuantConnect Quantopian replication`、`"2302.13646" github notebook tail covariance Jan Rosenzweig cokurtosis implementation`、`"tail ICA" "Rosenzweig" GitHub replication source code python arxiv` 和 `portfolio co-kurtosis fourth moment portfolio optimization open source Riskfolio-Lib kt semi cokurtosis GitHub PyPI tutorial`。代码独立编写。

## 数据与样本

- 只使用 yfinance 下载的 Yahoo Finance 免费日线及公司行动。固定资产池为 SPY、IWM、EFA、EEM、VNQ、IEF、TLT、GLD、DBC，覆盖美国及海外股票、美国房地产、美国国债、黄金和商品。基准是同池月度等权，按相同开盘机制和费率计算。BIL 只用于超额 Sharpe，现金本身不计息。[Yahoo Finance](https://finance.yahoo.com/) · [yfinance（Apache-2.0）](https://github.com/ranaroussi/yfinance)
- 2013-05-01 起下载数据供预热，计入回测的日期为 2014-10-01 至 2025-12-31。IS 截至 2018-09-28，OOS 从 2018-10-01 开始。训练样本的时间切分沿用论文，测试期延伸至 2025 年底。两段沿用同一持仓路径，OOS 的每次更新仅使用已过去的数据。
- `auto_adjust=False` 拉取 Yahoo 拆股后同一份额基准的开盘、收盘和分配数据。用前一收盘减去当日除息分配作为隔夜分母，收开之比用于日内估值，两段相乘为总收益口径。分配包含 Yahoo 记录的分红及资本利得，按除息日的乘数复权处理。[Yahoo 调整因子说明](https://help.yahoo.com/kb/SLN28256.html)
- ETF 是以今天仍存续且有足够历史的基金事后设定的。结果受到生存者偏差、基金选择和资产池暴露重叠的影响。

## 信号、模拟成交与前视自查

- **信号滞后** 月度信号用截至上月最后一个交易日收盘的连续窗口。默认在下一个交易日开盘成交，`lag_sessions` 最小为 1。
- **可得时间** 收盘日线在收盘后用于信号。除息调整使用除息日开盘时适用的分配，依赖供应商准确记录已公告金额。BIL 只在收盘后计入绩效，无宏观公布时滞输入。
- **成交与复权** 以前一收盘、当日开盘及当日已生效的分配标记旧仓，再按当日开盘组合金额和目标权重计算模拟买卖量。先卖后买，双边对实际成交额分别扣除 5 bps 成本和 5 bps 滑点，买入支出受卖出后现金和费用约束。成交日收盘进入日内估值及之后的信号。拆股由 Yahoo 统一到同一份额基准；模型使用比值，历史价格和分配的同比缩放会抵消。
- **IS/OOS 隔离** 默认参数在运行前固定。稳健性只获得截至 IS 末日的数据，权重逐月滚动；官方 OOS 沿用前序持仓和未使用未来信息的估计窗口。
- 收益与波动按每年 252 个交易日年化。超额 Sharpe 用与 BIL 的逐日收益差计算，首日两者均从开盘计起。换手按调仓买卖金额之和除以成交前组合金额并年化。每笔超过浮点误差阈值的单标的买入或卖出计一笔。期末按最后收盘估值。`TAIL` 另报样本中收益最低及最高 5% 交易日的平均收益。

前视自查使用实际下载的快照。修改一个调仓日的收盘及之后的行情后，该日开盘的目标权重和成交输入一致。用截至 IS 末日的原始数据独立重算，所得路径与完整模拟的 IS 部分一致。同比缩放价格和分配后的收益比值保持一致，并抽查了 SPY 除息及 BIL 拆股附近的报价。逐月核对了扣费与现金约束。

## 稳健性

运行 5 组规格，包含 1 组官方默认规格。仅在 IS 分别测试 189 和 315 个交易日的窗口、同一约束及正则下的普通最小方差对照、成本与滑点同时加倍。月度等权是固定基准。`ROBUSTNESS` 输出 IS 检验，`RESULTS_JSON` 来自默认参数的完整路径。

## 运行

在本目录执行，首次将 yfinance 返回的原始表完整转存为带获取时间的 CSV，之后复用 `data_cache/` 中的快照。

```bash
/workspace/investment-system/strategies/.venv/bin/python strategy.py
```

## 已知缺陷与局限

- 无独立非作者审查
- 固定 ETF 池是事后选取且仅覆盖存续基金，结果无法代表 Russell 3000 历史成分股。基金之间可能有共同的权益、利率或其他因子暴露，商品基金还承受期货展期风险。
- IS/OOS 为回溯设定，样本外前段早于论文发表。疫情、加息和其它市场状态在此历史窗口内出现的次数有限。
- 简化了论文的 500 成分 ICA、白化、边际熵估计和二十阶对照，以 ETF 切片估计风险。目标只约束一类混合矩；尾部协方差小并不蕴含独立性，也不能直接控制最大损失。不同标的的尾部代理可能重复，正负暴露可能抵消。`k=2` 同时衡量两侧尾部，极端日稀少使估计对个别行情和市场状态敏感。[原文](https://arxiv.org/abs/2302.13646)
- 日频开盘价近似可成交价，允许分数份额，假设固定滑点及交易成本。未模拟开盘竞价容量、流动性冲击、税费、未成交或现金利息，权重在两次调仓之间可能漂移。除息采用合成再投资，现金分配到账时差及实际再投资价格可能影响结果。
- 使用供应商当前提供的历史快照。历史日线、拆股及分配金额可能被补报或修订，无法追溯每个报价日的数据版本；缺失日线会中止运行。BIL 含基金费率和短债价格波动，作为现金收益参考有误差。


## 审查说明

进入仓库前的审查为作者（Codex）自审，不是独立第三方审查。审查记录见 REVIEW_codex_self.md。
