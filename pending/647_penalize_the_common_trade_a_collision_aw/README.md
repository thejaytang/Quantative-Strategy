# 647 · 跨资产 ETF 动量的共性交易惩罚

研究状态为已回测，待审查。

## 论文来源

**Penalize the Common Trade: A Collision-Aware Layer for Learned Portfolios**  
Eric Benhamou, Jean-Jacques Ohana, Beatrice Guez, Ethan Setrouk, Chamyl Saadi, Thomas Jacquot  
2026 · [arXiv:2611.03453](https://arxiv.org/abs/2611.03453)

## 策略思路

每个以周五为界的完整交易周，用该周最后一个交易日的复权收盘价更新信号。计算各 ETF 过去 52 周的累计总回报，并用过去 104 个周收益向量估计样本协方差矩阵。取第一特征向量逐资产载荷的绝对值，使惩罚对特征向量符号翻转保持不变。

每个决策日分别对动量和载荷做横截面 z-score，按 `z(动量) − 0.75 × z(|PC1 载荷|)` 排序，等权做多前三名。同分时按配置中的资产顺序打破平局。该规则采用论文第 4 节式（20）的排名惩罚，保留其 52/104 周窗口、系数、宽度和自融资交易方程。无惩罚动量采用相同的资产、窗口、执行与费用，作为对照。

本实现将论文的周末收盘成交改为下一交易日开盘成交，并按日收盘估值。用 BIL 代替论文的 SHY 计算超额夏普。实证范围限于价格驱动的排名和风险比较，论文的冲击博弈、反馈机制以及基于机构持仓和资金流的识别作为研究背景。稳健性诊断采用有限的样本内变体，省去论文的全区间波动率匹配、置换、逐资产剔除和自助抽样。[论文全文，第 4–6 节](https://arxiv.org/html/2611.03453v1)

## 开源同类实现

以 `"Penalize the Common Trade" "2611.03453" code replication`、`"8efbf1c8aef2969" ETF GitHub`、`cross asset momentum top three PCA covariance GitHub`、`"Asset Class Momentum" QuantConnect` 和 `PCA portfolio optimization PyPI skfolio` 检索 arXiv、GitHub、作者或复制包页面、QuantConnect 教程及 PyPI。论文作者的公开代码和原始快照下载链接均为 `none found`。下列资料仅用于理解方法和核对执行时点，策略代码独立编写。

- **GTAA（MIT）**。阅读信号和回测源码，参考完整窗口和固定排名顺序的做法。该项目用四种月度回报和趋势筛选，在月末形成组合。本策略采用论文的周频动量和 PC1 惩罚，按下一交易日的开盘价进行资金约束和成交模拟。[仓库](https://github.com/patrickspencer/gtaa) · [信号源码](https://raw.githubusercontent.com/patrickspencer/gtaa/main/gtaa/signals.py) · [回测源码](https://raw.githubusercontent.com/patrickspencer/gtaa/main/gtaa/backtest.py)
- **Tactical Asset Allocation（仓库 README 标注 MIT）**。阅读特征与回测源码。该项目对滚动相关矩阵的元素再做扩展窗口 PCA，将结果作为模型输入。其回测注释描述下一日开盘执行，核心循环却在收到当日收益后计算目标并将当日收益应用到新权重。本策略对每个 104 周样本协方差矩阵直接取 PC1，并将信号收盘、开盘成交和收盘估值分别处理。[仓库](https://github.com/zulfayqar-khan/tactical-asset-allocation) · [特征源码](https://raw.githubusercontent.com/zulfayqar-khan/tactical-asset-allocation/master/features/engineering.py) · [回测源码](https://raw.githubusercontent.com/zulfayqar-khan/tactical-asset-allocation/master/backtesting/engine.py)
- **QuantConnect Asset Class Momentum 教程**。其月度动量前三名等权轮动提供了无惩罚对照的实现思路。本策略把对照也设为周频并统一成交时点与费用，以单独比较惩罚项。[教程](https://www.quantconnect.com/research/15338/asset-class-momentum/)
- **skfolio（BSD-3-Clause）**。查阅其协方差、截面变换和滚动验证接口作为工具参考。本策略用 NumPy 直接估计样本协方差和分解特征向量。[PyPI](https://pypi.org/project/skfolio/)
- **AI Quant Forge 同论文实验说明**。其运行说明指出，有限仓位、不同资产覆盖及收盘成交均会改变对照。本策略采用原论文十只资产、三只等权配置，并用实际开盘价模拟成交。[实验说明](https://aiquantforge.com/articles/penalize-the-common-trade-a-collision-aware-layer-for-learned-portfolios)

## 数据与回测口径

- **数据与样本**。通过 yfinance 免费获取美国上市 ETF 的日频数据。固定资产池为 SPY、QQQ、IWM、EFA、EEM、VNQ、IEF、TLT、GLD 和 DBC，BIL 只用于计算超额收益。下载窗口为 2007-06-01 至 2026-07-24，2012-01-03 之前的行情用于预热。行情快照、原始下载时间和校验信息由本地 `data_cache/` 和运行输出提供。
- **样本切分**。样本内为 2012-01-03 至 2019-12-31，样本外为 2020-01-02 至 2026-07-24。策略与基准都从现金开始，跨越分界时沿用当时的仓位。切分按日收盘收益归属日期执行。两个区间均与论文的历史样本重叠。
- **成交与费用**。周末信号至少滞后一个交易日，默认在周五边界之后首个实际交易日的开盘成交。周五休市时使用该周最后一个交易日的收盘生成周度信号。原仓承担收盘至开盘的收益，按开盘价先标记原仓并确定新仓数量，新仓随后承担开盘至收盘的收益。模拟允许分数单位，按买卖合计金额各计 5 bp 手续费和 5 bp 滑点。成交额通过自融资方程求解，使现金始终非负。期末按收盘价估值。
- **价格与指标**。`yfinance auto_adjust=True` 使用拆股和分配复权的开盘、收盘序列。分配随总回报口径计入一次。BIL 首日取开盘至收盘收益，其后取收盘至收盘收益。日频指标按每年 252 个交易日年化，换手率为买卖合计金额除以开盘交易前组合价值后的年化均值。交易笔数按有实际金额变化的 ETF 计数。

## 前视偏差自查

- **信号时间**。周线只包含该周最后一个实际交易日及之前的收盘价。每次估计只使用信号周及之前的历史，成交安排在周五边界之后。成交日收盘价只进入成交后的估值。
- **数据发布时间**。模型输入为已结束交易时段的行情，不含宏观发布、财报、资金流或机构持仓数据。BIL 仅在事后评价中使用。历史行情采用当次下载快照，Yahoo 的历史修订仍可能影响结果。
- **拆股和复权**。策略用同一 ETF 的价格比率估计收益并计算开盘前后价值变动。未来分配或拆股对较早价格施加的同一缩放因子会在这些比率中抵消。开盘及收盘沿用同一复权口径。历史价格错误和供应商修订仍构成数据风险。
- **样本内外隔离**。官方参数固定为论文的配置。变体只读取截至 2019-12-31 的数据并只报告样本内结果。样本外沿用同样的滚动规则。论文曾在包含这些日期的数据上选定惩罚系数，因此本次样本外切分是历史模拟的时间隔离，前瞻独立性仍需后来日期检验。

## 稳健性与风险

`PARAM_COMBOS_TRIED: 8`，含官方配置、无惩罚基准以及六个样本内变体。变体包括惩罚系数 0.50 和 1.00、协方差窗口 78 和 130 周、将手续费提高至 15 bp，以及以同期各资产周收益波动率的截面 z-score 替代 PC1 惩罚。变体不参与选择官方配置。

资产池沿用论文事后选定的长历史 ETF，存在幸存者偏差。领先特征值与次大特征值接近时，PC1 可能随小幅行情变化而旋转。宏观共振、久期和高波动也会影响 PC1，因此仅凭价格无法识别共同交易或 AI 拥挤。前三名排序对边界得分敏感，三只 ETF 仍可能集中于同一资产类别。论文对回撤改善的区间估计跨过零。线性费率和开盘参考价无法覆盖市场冲击、容量约束和开盘成交价差。[论文第 5–6 节](https://arxiv.org/html/2611.03453v1)

## 复现

在本目录运行，脚本打印数据时间、复权口径、样本内稳健性、策略与基准的分期指标，最后输出 `RESULTS_JSON`。

```bash
/workspace/investment-system/strategies/.venv/bin/python strategy.py
```


## 审查说明

进入仓库前的审查为作者（Codex）自审，不是独立第三方审查。审查记录见 REVIEW_codex_self.md。
