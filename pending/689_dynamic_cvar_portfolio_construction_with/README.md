# 689 动态因子情景与 CVaR 行业配置

已回测，待审。仅供研究。

## 论文与策略思路

**Dynamic CVaR Portfolio Construction with Attention-Powered Generative Factor Learning**，Chuting Sun, Qi Wu, Xing Yan，2023。[arXiv:2301.07318](https://arxiv.org/abs/2301.07318) · [期刊版，2024](https://doi.org/10.1016/j.jedc.2024.104821)

论文用标普 500 指数作为共同因子。作者先拟合市场收益，再在推断出的市场冲击条件下逐只拟合股票收益，并以变换后的高斯变量建模不对称厚尾。两个训练阶段均用 Attention-GRU 预测时变参数，并与固定尾部参数交替优化。模型读入 200 个日收益，预测未来 21 个交易日的联合收益分布。训练标签按日滚动，月度目标互有重叠。作者将训练段最后 20% 留作提前停止验证集，用多个初始种子训练，在每个月度预测点模拟情景，并在全额投资、只做多和目标期望收益约束下最小化 CVaR。论文在 95% 置信水平实验中使用 10,000 个情景。[论文第 2–5 节及附录](https://arxiv.org/html/2301.07318)

论文样本为 1999-05-05 至 2021-09-22，以 2013-02-20 划分训练和测试。论文从 2020-04-06 的道琼斯工业平均指数成分股中筛出历史完整的 28 只股票，名单对较早区间存在回溯选样。首版第 5.1 节注明价格取自 Yahoo Finance。论文实证集中在同一市场和测试区间，使用单一市场因子，未提供逐笔成交、费用与分红到账模型。[现版数据设置](https://arxiv.org/html/2301.07318#S5.SS1) · [首版数据来源](https://arxiv.org/pdf/2301.07318v1)

本基线保留滚动预测联合收益、模拟一个月情景、按月做多并最小化 95% CVaR 的框架。每次取 252 个日总对数收益，前 21 日初始化零均值 EWMA 方差。之后各收益以截至前一交易日的波动估计标准化，半衰期为 20 个交易日。用滚动窗口内的标准化收益提取三个主成分，对因子得分和残差分别去中心化，再各自抽取 7 日连续区块。因子列共享同一组区块，残差各列也共享同一组区块，因子与残差的起点独立抽取。将两组冲击重构为资产收益，以信号收盘更新后的波动率缩放整个 21 日情景，再把累计对数收益转为简单收益。

以固定日期种子生成 2,048 个情景，用 SciPy HiGHS 解样本平均 CVaR 的线性规划。目标 ETF 权重合计为 100%，单一行业上限为 30%，省略期望收益目标。用 PCA、EWMA 和经验抽样近似条件分布，省略 Attention-GRU、参数化厚尾变换和两步迭代训练，也采用自然月调仓。这是基于论文设计的行业 ETF 基线。

## 开源同类实现

- 论文官方代码和同模型复现包 `none found`。查阅 arXiv 正文、条目代码栏及期刊页，并以 `"2301.07318" "GF-AGRU" GitHub replication`、`"attention-powered generative factor learning" "Chuting Sun" code`、`"GF-AGRU" Sun Ma Yan CVaR GitHub QuantConnect Quantopian`、`QuantConnect CVaR portfolio optimization research notebook`、`PyPortfolioOpt EfficientCVaR PyPI` 和 `Riskfolio-Lib principal components CVaR` 检索论文代码、GitHub、教程、研究笔记本与 PyPI。
- PyPortfolioOpt 的 `EfficientCVaR`（MIT）展示了损失符号、VaR 阈值、逐情景松弛变量及尾部概率权重，与论文式 (5) 对应。参考其建模形式，自行用 SciPy 写稀疏线性规划，接入滚动生成的月度情景与次日开盘模拟。[源码](https://github.com/PyPortfolio/PyPortfolioOpt/blob/main/pypfopt/efficient_frontier/efficient_cvar.py) · [许可证](https://github.com/PyPortfolio/PyPortfolioOpt/blob/main/LICENSE) · [PyPI](https://pypi.org/project/pyportfolioopt/)
- Riskfolio-Lib 教程 8（BSD-3-Clause）展示先估计因子载荷、再优化 CVaR 等风险度量的流程。教程对输入因子做主成分回归并比较风险调整目标。本基线直接在滚动行业收益内估计主成分，以过滤后的因子与残差区块生成条件情景，并最小化尾部风险。[教程](https://github.com/dcajasn/Riskfolio-Lib/blob/master/examples/Tutorial%208%20-%20Portfolio%20Optimization%20using%20Risk%20Factors%20and%20Principal%20Components%20Regression%20%28PCR%29.ipynb) · [许可证](https://github.com/dcajasn/Riskfolio-Lib/blob/master/LICENSE.txt) · [PyPI](https://pypi.org/project/riskfolio-lib/)
- `factor-driven-cvar-portfolio` 的情景脚本展示了将历史标准化冲击按当前波动重新缩放的思路。该脚本用滚动标准差生成一次性情景矩阵。本基线在每个信号窗口内用前一交易日的 EWMA 方差标准化，再生成因子和残差区块。仓库未见明确许可证，仅作方法对照。[情景脚本](https://raw.githubusercontent.com/rene-math97/factor-driven-cvar-portfolio/main/Phase2/2.3/Historical_Simulation_with_Volatility.py)

实现代码独立编写。

## 数据、分段与模拟成交

- 行情和现金分配来自 yfinance 免费日线，首次请求从 2007-06-01 开始，缓存写入 `./data_cache/`。资产池取 1998 年首发的九只 Select Sector SPDR 行业 ETF（XLB、XLE、XLF、XLI、XLK、XLP、XLU、XLV、XLY）。规则使用早于样本的公开名单。九只基金均存续至今，存在基金系列选择和幸存者偏差，也无法代表后来新增的行业基金。基金底层成分及行业划分按历史变化。基准使用同资产、同日期、同成交规则的月度等权组合。[SEC 披露](https://www.sec.gov/Archives/edgar/data/1064641/000095012312013525/b30061a1nvcsr.htm) · [yfinance 下载接口](https://ranaroussi.github.io/yfinance/reference/api/yfinance.download.html)
- 评估期为 2009-01-02 至 2025-12-31。样本内为 2009-01-02 至 2016-12-30，样本外为 2017-01-03 至 2025-12-31。样本外是历史留出期，沿用前段仓位和滚动估计规则。
- 每个自然月末交易日收盘计算信号，默认滞后一个交易日于次月首个交易日开盘模拟成交。用该开盘价及可用资金计算分数份额，旧仓承担收盘至开盘的变化。同一开盘的卖出净额可用于买入。每笔买卖按开盘名义金额扣单边 2 bps 手续费及 3 bps 滑点，包含首次配置。先为两项摩擦留出金额，再确定可负担的目标配置。未使用现金零利息，现金始终非负，期末按收盘估值。
- 使用 `auto_adjust=False` 的拆分调整开收盘价和同单位现金分配。信号日总收益为当日收盘价加当日每份现金分配，再除以上一收盘价减一。模拟在除息日按开盘前份额确认股息或资本利得分配，统一于除息 45 个日历日后的首个交易日开盘前转作可用现金，以固定延迟近似付款时点。XLF 于 2016-09-19 分派 XLRE。Yahoo 将其记作类似拆分的价格调整，本基线沿用该处理，近似把实物分派价值纳回 XLF。[XLF 事件披露](https://www.sec.gov/Archives/edgar/data/1064641/000119312516719418/R3.htm)
- 普通夏普用零利率，超额夏普以日收益减 BIL 同日总收益后计算。BIL 仅作绩效计算的现金代理。波动率、收益及换手按一年 252 个交易日年化。双边换手为买卖金额绝对值之和占开盘组合价值的比例。成交计数按单只 ETF 的买入或卖出计一笔，忽略小于或等于开盘可配置价值 `1e-10` 倍的差额。

## 前瞻自查与稳健性

- **信号滞后。** PCA、EWMA 和抽样只读取信号日收盘及更早的收益。成交份额在成交开盘确定，成交日收盘价只用于新仓估值。两次成交之间份额保持不动，市值权重随价格变化。
- **数据可得性。** 输入为已收盘交易日的行情与当日生效的分配，无财报、宏观变量或回填。除息日确认的分配在约定延迟前无法为买入提供资金。BIL 当日收益只用于事后绩效比较。日线快照无法恢复供应商的逐日历史版本和实际发布时间。
- **拆分与复权。** 当日收益使用同口径的相邻价格和当日分配。模拟以拆分调整单位计算份额。同一基金的未来拆分若共同缩放历史开收盘价与分配，则模拟份额反向缩放，历史占比、成交金额和收益保持一致。XLF 的实物分派使用上述数据商近似。
- **分段。** 默认配置在运行前固定。样本内仅逐项比较两个和四个主成分、94% 和 96% CVaR 置信水平，以及因子和残差共享同一区块起点的成对抽样。最后一种保留标准化历史冲击的同期联合关系，用于检验拆开抽样这一建模选择。`PARAM_COMBOS_TRIED: 6`，含默认和五个样本内变体。其余条件一致。等权是预设基准。结果行始终报告默认规格，样本外收益不参与选择。

自查用实际快照修改了样本分界后的收盘价，比较分界前的结果、次日开盘份额和对应信号，并重标度 XLF 行情及现金分配检验拆分单位的一致性。另用构造的除息事件检查旧份额的分配权益、延迟到账和开盘现金约束。

## 风险与复现

一个滚动年度只涵盖有限历史压力事件。区块抽样保留短期相关性，区块之间的走势按独立抽样处理，跨越数周的风险状态可能被打断。独立抽取因子与残差可能遗漏两者在极端行情下的同时放大。PCA 载荷和波动率在市场突变后才更新，压力期的行业相关性及开盘跳空可能超出模拟范围。最小化尾部风险可能降低上涨期收益。日线开盘价、固定滑点、分数份额和统一分配延迟是成交简化，未计税收、盘口深度或大额资金冲击。

在本目录运行 `/workspace/investment-system/strategies/.venv/bin/python strategy.py`。输出包括行情抓取时间、价格口径、样本内稳健性、正式分段指标和同池等权基准。最后一行为 `RESULTS_JSON`。


## 审查说明

进入仓库前的审查为作者（Codex）自审，不是独立第三方审查。审查记录见 REVIEW_codex_self.md。
