# 964_mean_variance_hybrid_portfolio_optimizat

已回测，待审查。研究任务 JOB-20261125-quant-strategy-burn，候选 C380。

## 论文与策略思路

**Mean-variance hybrid portfolio optimization with quantile-based risk measure**，Weiping Wu, Yu Lin, Jianjun Gao, Ke Zhou，2023。arXiv 非独占分发许可。 [论文](https://arxiv.org/abs/2303.15830) · [v2 全文](https://arxiv.org/pdf/2303.15830) · [许可](https://arxiv.org/licenses/nonexclusive-distrib/1.0/license.html)

原文分别以谱风险和 VaR 补充均值–方差目标，在给定预期终值及预算下优化终值分布。作者用分位数优化和鞅表示求连续时间策略，在确定性市场参数下给出闭式解，并讨论随机参数下的偏微分方程。第 4 节采用 Cui 等人引用的标普 500、新兴市场和小盘股年度统计量校准固定参数的几何布朗运动，假设无风险利率为 3%，模拟 10,000 条路径。该节未给出底层股指时间序列的起止日期。论文指出，从连续时间转为离散交易以及预承诺策略的时间一致性仍待解决。 [论文第 2–5 节](https://arxiv.org/pdf/2303.15830)

本策略保留三类股票风险敞口和论文式 (2.1) 的指数谱，使用共同交易日上的收益情景来估计组合尾部，保留跨市场相关性。每月用过去 252 个交易日计算各 ETF 相对 BIL 的超额日收益，枚举步长 5 个百分点且总和为 100% 的多头权重。每组权重的评分等于向零收缩 25% 后的平均超额日收益，减去 3 倍样本方差，再减去 0.020 倍谱风险。谱风险取升序组合收益的加权负值，经验分位数各区间的权重是原文指数谱的积分，衰减参数沿用原文的 10。得分最高的配置用于下次调仓。BIL 的权重为股票配置后的余额。

每月重新估计单日收益情景。目标收益、连续时间终值优化、状态价格密度、鞅复制、随机参数偏微分方程及仿真校准均未复现。方差及谱风险系数、均值收缩、网格步长和执行参数均为本研究预先设定的实现选择。

## 开源同类实现

用论文标题及 `2303.15830 code GitHub replication` 查找原作者页面和复现包，并用 `Riskfolio-Lib ordered weighted average`、`PyPortfolioOpt EfficientCVaR PyPI`、`QuantConnect mean CVaR`、`Quantopian portfolio allocation` 查找相关实现和教程。未找到该论文的正式公开复现代码。以下为实际查阅的相关实现和示例，代码均为独立编写。

- Riskfolio-Lib（BSD-3-Clause）以排序后的收益和风险权重计算 Tail Gini。借鉴了将排序收益与分位权重分开计算的做法。本文按原文指数谱的解析积分计算权重，并把谱风险与均值、方差合并到逐月目标中。 [源码](https://github.com/dcajasn/Riskfolio-Lib/blob/master/riskfolio/src/RiskFunctions.py) · [PyPI](https://pypi.org/project/riskfolio-lib/) · [许可](https://raw.githubusercontent.com/dcajasn/Riskfolio-Lib/master/LICENSE.txt)
- PyPortfolioOpt（MIT）的 `EfficientCVaR` 以资产历史收益为情景，通过辅助变量优化最差尾段的平均损失。借鉴了先聚合资产情景收益、再评估组合尾部风险的思路。本文用指数谱加权全体分位数，并在小规模权重网格上求解混合目标。 [源码](https://github.com/PyPortfolio/PyPortfolioOpt/blob/main/pypfopt/efficient_frontier/efficient_cvar.py) · [PyPI](https://pypi.org/project/pyportfolioopt/) · [许可](https://raw.githubusercontent.com/PyPortfolio/PyPortfolioOpt/main/LICENSE)
- QuantConnect 的 Mean CVaR 论坛线程展示了 CVaR 在组合构建中的用途，未找到独立的代码许可。Quantopian 的公开组合分配示例包含协方差驱动的最小方差和有效前沿，未找到仓库代码许可。两者仅供查阅，均未采用其中的代码、数据或参数。 [QuantConnect 线程](https://www.quantconnect.com/forum/discussion/11712/mean-cvar-portfolio-construction-model/) · [Quantopian 示例](https://github.com/quantopian/algorithm-component-library/blob/master/portfolio_allocation.py)

## 数据、成交与指标

- 通过 yfinance 获取 Yahoo Finance 的美国上市 ETF 日线和公司行动。SPY、EEM、IWM 分别代表标普 500、新兴市场和美国小盘股，BIL 代表短期美国国库券。缓存保留 yfinance 返回表的全部行和列，以未经策略转换的 CSV 字节保存，首行记录 UTC 采集时间。
- 初始数据从 2007-07-01 请求，用于滚动窗口预热。回测样本为 2009-01-02 至 2025-12-31。样本内为 2009-01-02 至 2017-12-29，样本外为 2018-01-02 至 2025-12-31。
- 每月首个交易日开盘成交。默认由上一个交易日收盘及此前数据计算目标权重。按成交日开盘价和开盘组合市值计算数量，先卖后买。买入预算不足时按比例缩减买入数量。单边成本 2 bps、滑点 3 bps，按开盘名义成交额扣除。支持小数份额，剩余美元现金无利息。
- 使用 Yahoo 拆股调整口径下的 `Open`、`Close` 和每份额分配，下载时设置 `auto_adjust=False`。纳入除息日分红及数据中列出的资本利得分配。情景收益以现金分配加上当日收盘价计算，模拟则把前收盘持有份额应得的分配在除息日开盘成交后记入现金。`Adj Close` 只存于原始缓存。
- 基准从样本首日开盘买入 SPY 并持有，计入建仓摩擦，收到分配后留在现金。`sharpe_excess` 使用同期 BIL 含分配日收益，按超额日收益的标准差计算。周转率按买入加卖出金额除以开盘组合市值并年化，成交数按每笔资产成交计数。各区间回撤自该区间期初重算。

在策略目录运行以下命令。最后一行是默认参数的 `RESULTS_JSON`。

```bash
/workspace/investment-system/strategies/.venv/bin/python strategy.py
```

## 稳健性与前视自检

`PARAM_COMBOS_TRIED: 7`。包括一个默认方案和六个仅样本内的稳健性方案。分别测试谱风险系数 0.015 和 0.025、窗口 210 和 294 个交易日、用论文的 10% 尾部 VaR 替代指数谱，以及交易成本与滑点同时翻倍。各方案指标见运行输出，默认方案保持预先设定的配置。

- 信号与执行。信号窗口截止于成交日前一个交易日的收盘。成交数量只使用历史目标、开盘价、开盘前仓位及现金，成交日收盘仅用于日终估值。
- 数据可用时间。日线、除息分配日收益在当日收盘后才能进入信号。除息日本身的分配在开盘成交后入账。本策略没有宏观公告或基本面数据依赖。
- 拆股和调整。信号用同一拆股单位下的相邻期价格与分配之比，成交和估值也使用同一份额单位。未来拆股对历史报价的统一缩放在收益率及按金额分配权重时抵消。
- 样本切分。稳健性窗口截断在样本内末日。默认策略在切分日接续此前仓位，样本外信号只使用在当时已经结束的窗口，无全样本拟合或按样本外指标选参。

## 已知缺陷与局限

- 无独立非作者审查
- 固定 ETF 池由事后选择，基金持续存续和长期数据可得性会产生幸存者偏差。三类股票风险敞口可能在市场压力期同时下跌。
- 样本外切分为事后设定。历史区间、市场环境和资产选择仍可能影响结论，滚动日收益情景可能低估未在窗口中出现的尾部风险，均值估计亦容易受单一市场阶段影响。
- 每月重新优化的是基于历史日收益的离散配置。原文的终值约束、连续调整、状态价格密度、闭式策略、静态对照、模拟路径与时间一致性问题均未复现。该实现的历史回测无法直接检验原文的终值分布结论。
- 开盘成交与结算均为简化假设。模型允许小数份额和卖出所得当日使用，按固定费率估算滑点，未建模开盘流动性、市场冲击、部分成交、税费或结算延迟。分配于除息日日终计为可用现金，实际支付较晚时会高估短期可用现金。BIL 自带费用和短债价格波动，基准收到现金分配后未再投资。
- Yahoo 日线与公司行动为单次抓取的历史快照，缺少逐时点历史版本。补录、日期更正、报价精度和公司行动数据错误都可能影响重跑结果。


## 审查说明

进入仓库前的审查为作者（Codex）自审，不是独立第三方审查。审查记录见 REVIEW_codex_self.md。
