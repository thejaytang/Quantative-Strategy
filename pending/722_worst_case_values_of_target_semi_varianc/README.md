# 722 最坏情形目标半方差组合

研究用途，待评审。

## 论文与策略

Jun Cai, Zhanyi Jiao, Tiantian Mao（2024），*Worst-case values of target semi-variances with applications to robust portfolio selection*。 [arXiv 预印本](https://arxiv.org/abs/2410.01732)

论文把低于目标收益的缺口平方，在满足给定均值、方差和对称性等条件的分布中取最大期望，再选择使这一上界最小的组合。预印本第 6 节使用标普 500 四个行业的 12 只大市值股票，价格窗口从 2019 年初到 2023 年初。论文描述了 252 个交易日的初始估计和每日滚动再平衡。关于初次样本外收益的年份以及后续「此前 755 个交易日」的表述，与该节给出的起点和初始窗口存在时间顺序上的歧义。本实现独立规定滚动窗口与成交时点。论文的损失以日收益的相反数表示，本文将其改写为用收益直接度量缺口。 [预印本全文，第 3、5、6 节](https://arxiv.org/html/2410.01732v2)

默认模型采用第 3 节定理 3.1 的对称分布精确上界，并保留第 5 节 M-TSV-S 的预期收益下限。令 `d` 为目标日收益减去组合估计日收益，`s` 为组合日波动率。若 `d ≤ 0`，上界为 `s²/2`。若 `0 < d < s`，上界为 `(s+d)²/2`。若 `d ≥ s`，上界为 `s²+d²`。每次取最近 252 个收盘到收盘的日收益估计均值与样本协方差，按 ETF 权重得到组合的一阶和二阶矩。SciPy 在纯多头、权重和为一的可行域内最小化上界。求解时增加非负辅助变量表示 `max(d, 0)`，把分段函数在 `d = 0` 处的折点转化为线性约束。

日收益目标采用滞后的 13 周美债年化报价除以 252。预期日收益下限取两个值中的较低者，即日目标减去 200 个年化基点折算的日收益，以及同窗口的等权组合均值。这样每次信号都有可行的多头组合。当所有候选收益分布只给定均值和方差时，作为样本内对照使用 `s² + max(d, 0)²`。论文还推导了非负支持、非对称和受期望超额收益约束的不确定集。正式规格仅采用对称 M-TSV-S，以宽基股票、成长股、长期国债和黄金 ETF 替代论文个股，并改为月度再平衡。

## 开源同类实现

- PyPortfolioOpt `EfficientSemivariance`（MIT）先计算每个历史情景的组合收益，再用正负辅助变量分离相对于目标的缺口。这个实现说明了为何风险应在组合层面计算。这里用滚动均值与协方差计算最坏分布风险，并独立实现辅助变量求解。 [GitHub 实现](https://github.com/PyPortfolio/PyPortfolioOpt/blob/main/pypfopt/efficient_frontier/efficient_semivariance.py) · [教程](https://pyportfolioopt.readthedocs.io/en/latest/GeneralEfficientFrontier.html) · [PyPI](https://pypi.org/project/pyportfolioopt/) · [MIT 许可证](https://github.com/PyPortfolio/PyPortfolioOpt/blob/main/LICENSE)
- Riskfolio-Lib 教程 11（BSD 3-Clause）展示如何显式指定最坏情形的均值与协方差不确定集，并对比箱型与椭球型建模。本文使用相同的「先定义不确定集、再求最坏风险」思路，在每个窗口中固定两阶矩，并令满足对称性的收益分布变化。教程中的多资产样本、估计方法和代码均未用于本回测。 [GitHub Notebook](https://github.com/dcajasn/Riskfolio-Lib/blob/master/examples/Tutorial%2011%20-%20Worst%20Case%20Mean%20Variance%20Portfolio%20Optimization.ipynb) · [BSD 3-Clause 许可证](https://github.com/dcajasn/Riskfolio-Lib/blob/master/LICENSE.txt)
- 原论文公开复现包未找到。查阅了作者论文页、GitHub、PyPI 和 QuantConnect／Quantopian 示例。检索词包括 `"2410.01732" GitHub code replication`、`"Worst-case values of target semi-variances" Cai Jiao Mao code`、`PyPI semivariance portfolio optimization` 和 `QuantConnect Quantopian mean semivariance portfolio notebook`。策略和模拟代码独立编写。 [Jun Cai 论文页](https://www.math.uwaterloo.ca/~jcai/2021-09-publication.html) · [Zhanyi Jiao 主页](https://zhanyij.github.io/)

## 数据与执行

- yfinance 免费日线，资产池为 SPY、QQQ、TLT、GLD，`^IRX` 提供 13 周美债报价，BIL 的同期日总收益用于计算超额夏普。候选描述中的 FRED 最新历史 CSV 可能含事后修订，因此目标改用有交易日期的 `^IRX` 行情，并额外延迟一个股票交易日。缺当天报价时按时间取上一个可用报价。`^IRX` 报价按百分数年率使用，线性换算为日目标。快照缓存于 `data_cache/`。 [Yahoo Finance 短债报价](https://finance.yahoo.com/quote/%5EIRX/) · [FRED DGS3MO 说明](https://fred.stlouisfed.org/series/DGS3MO)
- 2009-01-02 起下载数据以预热。样本内（IS）为 2011-01-03 至 2018-12-31，样本外（OOS）为 2019-01-02 至 2025-12-31。持有状态和估计窗口在分段处连续运行。正式规格和样本内试验均预先写入配置。
- 信号只使用每月最后一个交易日收盘及此前的数据。下一月首个交易日开盘时执行该信号，默认滞后一个股票交易日。成交量以当时开盘价、隔夜后持有价值和现金预算计算。买卖两边各收取 2 个基点费用和 3 个基点滑点，首次建仓同样扣除。允许分数份额，用当次卖出款支付买入，以同一个开盘预算求得扣费后的目标持有价值。成交后现金余额保持非负。
- 使用 `auto_adjust=False` 的 Yahoo 拆股调整开盘价和收盘价，以及单列的分派事件。旧份额承担隔夜变动，在除息日开盘按已生效的分派金额和开盘价再投资，随后执行当期调仓，新份额承担开盘到收盘的变动。分派再投资用同一开盘价近似，包含在收益中。 [Yahoo 复权说明](https://help.yahoo.com/kb/SLN28256.html)
- 对照为同一资产池的月度等权组合，使用相同成交、估值和费率。以 252 个交易日年化。超额夏普用扣费后日收益减 BIL 同期日收益，回撤纳入每段开始前的价值，换手按买卖金额之和除以成交前组合价值并年化。交易笔数逐标的统计发生的调仓和首次建仓。

## 前视自查与稳健性

- 信号和定量。月末权重只看截至信号日收盘的收益。开盘定量只用当时的开盘信息。成交日收盘价用于成交后估值，并可进入未来信号。
- 数据可用时点。利率先按观察日期向后对齐，再延迟一个股票交易日。基金分派在除息日开盘生效。BIL 只用于事后的超额收益统计。
- 拆股与复权。各资产在同一拆股口径下使用价格比例和分派比例。未来拆股同比例缩放此前的价格与分派，复权单位的变化不影响这两类比例。回测不使用按当日收盘价生成的总回报复权因子来做当日开盘定量。
- 样本隔离。每次优化只用信号日前窗。所有变体仅在 IS 运行，包括 210 和 294 日窗口、100 和 300 个年化基点的下限缓冲、双倍费用和滑点，以及取消对称假设的两矩上界。正式 `RESULTS_JSON` 使用配置中的默认规格。
- `PARAM_COMBOS_TRIED: 7`，包含默认规格和六个样本内变体。等权对照按固定规则单独计算。

用正式数据做了扰动测试。改动成交日收盘价后，开盘成交量、费用和现金保持一致。改动信号日的短债报价时，门槛到下一股票交易日才变化。模拟拆股单位缩放后，历史收益与信号保持一致。截去或扰动样本外数据后，样本内的每日结果保持一致。整个默认回测的现金余额均为非负数。

## 风险与复现

固定 ETF 池存在事后选择和幸存者偏差。四只基金在样本开始前已经成立，回测未建模基金清盘或利用历史成分列表筛选。滚动矩估计对利率周期、资产均值和相关性突变敏感。对称性可能低估偏斜风险，且组合在部分月份会集中于少数基金。开盘成交、固定滑点、分数份额及除息日再投资都是研究近似，历史价格和公司行动仍可能被数据源事后修正。样本内与样本外属于历史分段，研究公式发表于样本开始之后。

在本目录运行 `/workspace/investment-system/strategies/.venv/bin/python strategy.py`。


## 审查说明

进入仓库前的审查为作者（Codex）自审，不是独立第三方审查。审查记录见 REVIEW_codex_self.md。
