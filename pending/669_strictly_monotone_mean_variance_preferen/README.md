# 669 严格单调均值–方差跨资产配置

## 论文与策略

*Strictly monotone mean-variance preferences with applications to portfolio selection*，Yike Wang, Yusha Chen, Jingzhen Liu, Zhenyu Cui，2024 年首发。本文依据 2026 年 4 月 2 日修订的 v3。 [arXiv 摘要](https://arxiv.org/abs/2412.13523) · [论文全文 v3](https://arxiv.org/html/2412.13523v3)

普通均值–方差可能因收益方差上升而给严格占优的结果更低评分。论文 §2 的严格单调均值–方差（SMMV）在对偶问题中令各情景的密度权重至少为正数 ζ，并保持其平均值为 1。最低权重使收益改善始终能提高效用。月末用最近 252 个交易日为情景终点，计算各资产 21 个交易日的重叠总收益。每个情景等概率，优化器以同一个截断点衡量所有资产合成后的组合收益，并对阈值以下的缺口平方计罚。

对给定组合情景收益 `f`，阈值 `a` 满足 `mean(max(a − f, 0)) = (1 − ζ) / θ`。最大化 `ζ·mean(f) + (1 − ζ)·a − θ/2·mean(max(a − f, 0)²)` 即可求出组合配置，此处省略了与权重无关的常数。密度权重为 `ζ + θ·max(a − f, 0)`。代码用排序和累积和求每组候选权重对应的阈值，并将解析梯度传给 SciPy SLSQP。

论文 §3.3 用三组各含五个合成状态的例子比较 MV、MMV 和 SMMV，涉及一至两个风险资产，示例利率为零，未使用市场行情、日期样本或实际成交费。§3.2 在无权重约束时用鞍点的 KKT 条件求线性系统，若不存在满足下界的风险中性密度，可能无解。§4 假设连续价格过程和布朗运动，在指定条件下 SMMV 与 MV 策略一致，条件不满足时可能失去良定性，论文进一步讨论带惩罚的辅助问题。本实现用 §2 的有限情景效用与 §3 的单期决策滚动配置公开 ETF，设多头满额约束、每只风险资产权重上限 50%，BIL 可占 100%。以 BIL 自身的历史收益承担防守配置，省去原文的确定性无风险资产和连续时间控制。默认 `θ=10` 来自 §3.3，常数 `ζ=0.20` 是表 7 中的一个设定。ETF 池、窗口、持有期近似和权重约束为本研究事先设定。

## 开源同类实现

- 论文专用代码或复现包检索结果为 `none found`。检索词包括 `"2412.13523" code GitHub replication supplementary`、`"strictly monotone mean-variance" GitHub Python PyPI QuantConnect Quantopian` 和 `"monotone mean-variance" portfolio optimization Maccheroni`。同时检索了教程、QuantConnect 组合构建文档和 PyPI，找到下列通用情景优化器。
- PyPortfolioOpt 的 `EfficientSemivariance.max_quadratic_utility`，MIT。参考了在组合层面计算各情景的平方缺口、配合多头权重约束的做法。其缺口以预先给定的基准收益为阈值。本实现采用随组合权重调整的阈值，并显式保留 ζ 的最低边际权重。 [源码](https://raw.githubusercontent.com/PyPortfolio/PyPortfolioOpt/main/pypfopt/efficient_frontier/efficient_semivariance.py) · [许可证](https://raw.githubusercontent.com/PyPortfolio/PyPortfolioOpt/main/LICENSE)
- Riskfolio-Lib 的 `Portfolio.optimization`，BSD 3-Clause。其 `SLPM` 将低于固定最低收益的缺口汇总为范数，展示了如何用组合收益情景表达下行风险。本实现直接求解论文的截断二次效用，阈值由密度均值约束确定。 [源码](https://raw.githubusercontent.com/dcajasn/Riskfolio-Lib/master/riskfolio/src/Portfolio.py) · [许可证](https://raw.githubusercontent.com/dcajasn/Riskfolio-Lib/master/LICENSE.txt)

参考上述实现的数学建模思路。优化、数据流水和成交回测均独立编写。

## 数据与执行

- 仅使用 yfinance 的免费日线。SPY 和 EFA 覆盖美国及发达市场股票，IEF 和 TLT 覆盖不同久期的美国国债，GLD 和 DBC 覆盖黄金和广义商品，BIL 为短期国库券 ETF。缓存写入 `./data_cache/`。 [yfinance 下载文档](https://ranaroussi.github.io/yfinance/reference/api/yfinance.download.html)
- 下载范围为 2007-06-01 至 2025-12-31。计分始于 2009-01-02，样本内到 2018-12-31，样本外从 2019-01-02 到 2025-12-31。样本外承接已有仓位，参数固定，情景窗口按当时已收盘的数据滚动更新。SPY 基准在首个计分日开盘买入并持有，应用相同的成交摩擦。超额 Sharpe 使用各日策略收益减去同期 BIL 总收益。
- 月末最后一个交易日收盘生成权重，默认在其后第一个交易日开盘模拟成交。先以开盘价对原有资产估值，再用当时的资金和开盘价决定成交量。先卖后买，买入由可用资金约束。每笔单边名义金额计 2 bp 成本及 5 bp 滑点。按复权单位模拟零碎份额；剩余现金收益为零。
- yfinance `auto_adjust=True` 给出拆股和分配调整后的开盘价及收盘价。信号和估值只用同一资产的相对价格变动，成交用开盘时的名义金额；发生在信号以后、对整段历史施加的同一复权倍数会抵消。分配收益已包含在复权收益内。供应商对历史行情的更正仍可能影响重跑。
- `turnover` 为双边成交名义额除以成交前组合价值，逐日累计后按 252 个交易日年化。`n_trades` 逐标的计数，忽略小于或等于成交前组合价值 `1e-8` 的浮点残差。第一日从开盘计量，后续从前收盘计量。年化收益率按 252 个交易日几何换算，回撤包含各计分段期初价值。

## 稳健性与前视自检

`PARAM_COMBOS_TRIED: 7`。正式配置之外，在样本内单独检查 `θ=8`、`θ=12`、`ζ=0.10`、`ζ=0.30`、双倍成本和滑点，以及用普通 MV 目标替换 SMMV 的对照。各检查沿用同一信号和成交时点。正式配置事先固定，样本外只运行这一套策略参数。输出同时报告截断生效的信号数，便于判断严格单调约束在何时改变目标函数。

- 信号滞后和成交量。每个滚动情景最后一个观测为信号日收盘，信号与成交至少相隔一个交易日。成交量只取成交日开盘估值，日内损益在成交后计入。扰动成交日收盘价后，当天目标权重和成交金额保持一致。
- 数据可用时间。月末信号在收盘数据出现后计算。BIL 取与策略同区间的市场收益来计算超额 Sharpe，无宏观公告、发布日期或经济数据修订。样本内独立截断重跑，并与正式路径的样本内逐日结果核对。
- 拆股与复权。使用同一复权口径的开收盘价，只用相对价格变动，分配收益计入一次。按资产分别对历史开收盘价施加固定倍数后，信号权重和逐日结果保持一致。
- 样本内外。参数事先设定，稳健性数据物理截断至 2018-12-31，样本外滚动估计只用各决策时点已知收益。不按全样本结果挑选资产权重参数。

## 风险与复现

固定 ETF 池由目前仍有历史数据的产品组成，存在事后选池和幸存者偏差。样本外按历史日期切分，全部计分日期早于本实现所用的论文 v3 发布日期。重叠收益情景相关，有效样本数低于情景数，历史尾部也可能漏掉新冲击。优化对预期收益敏感，BIL 会波动，商品期货展期、利率和汇率都能影响 ETF 收益。固定摩擦假设无法覆盖开盘冲击、容量、税费或实际成交差异。

在本策略目录运行 `/workspace/investment-system/strategies/.venv/bin/python strategy.py`。正式指标由最后一行 `RESULTS_JSON` 输出。


## 审查说明

进入仓库前的审查为作者（Codex）自审，不是独立第三方审查。审查记录见 REVIEW_codex_self.md。
