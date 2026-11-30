# 927 · 动态风险度量下的多资产风险预算

研究用途 · 已回测 · 待 Gatekeeper 审查

## 论文与策略

**Risk Budgeting Allocation for Dynamic Risk Measures** — Silvana M. Pesenti, Sebastian Jaimungal, Yuri F. Saporito, Rodrigo S. Targino，2023。采用 2024 年 10 月修订的 arXiv 第 5 版，CC BY-SA 4.0。[论文](https://arxiv.org/abs/2305.11319) · [全文与许可](https://arxiv.org/html/2305.11319v5)

论文第 2–4 节通过条件扭曲风险度量递推后续风险，定义各资产的动态边际风险贡献，并证明在给定条件下可逐期向后求解带对数风险预算惩罚的凸问题。第 5–6 节用一个策略网络与两个估计条件分布和后续风险的评价网络求解。数值实验采用五种模拟资产、12 个月度决策点和受 Heston 启发的随机波动率模型。资产收益冲击用 Student-t copula 建模，每月含四个模拟步长。作者测试等额与不等额风险预算，并用模拟情景检查贡献是否收敛至预算。实验的配置取决于所设市场过程，部分尾险权重的影响难以概括，神经网络估计受计算和显存限制。[论文第 2–6 节及附录 E](https://arxiv.org/html/2305.11319v5)

本策略沿用五资产等风险预算、月度决策、对数惩罚及式 (17) 的单期风险度量 `ρ(L) = p·ESα(L) + (1−p)·E[L]`。正式配置采用论文示例中的 `α = 0.75` 与 `p = 0.50`。用截至信号收盘的 252 个同步日总回报构造所有完整的两阶段历史路径，每阶段为相邻的 21 个交易日。以第一阶段 SPY 收益相对该窗口路径中位数的位置划分第二阶段的两个子状态。每个子状态独立求解等风险贡献，并计算单位组合价值的后续风险。

各阶段用窗口中的横截面资产收益向量减去各资产在该节点的样本均值，按零漂移估计当期损失。对子状态的后续风险，第一阶段情景使用各资产实际历史总收益因子 `1+rᵢ` 乘以单位后续风险，再加至第一阶段的中心化损失。这样第一阶段配置同时反映当期尾部和后续风险承担能力。每个节点用 SciPy 优化正敞口，按经验尾部生成切平面并检查目标上下界和各资产贡献，随后将敞口归一化。每月只执行第一阶段的目标权重，再滚动重估。两阶段历史状态树、零漂移估计和 ETF 池均为本研究设定。

## 开源同类实现

按论文题名和编号、作者仓库、复现包、GitHub、PyPI、投资组合教程及 QuantConnect／Quantopian 风格笔记本检索。关键词包括 `"Risk Budgeting Allocation for Dynamic Risk Measures" GitHub Pesenti`、`"2305.11319" code replication`、`CVaR risk parity risk budgeting skfolio Riskfolio-Lib PyPI` 和 `QuantConnect Quantopian conditional CVaR dynamic risk budgeting`。该论文的官方复现包为 none found。以下实现用于研究对照，策略代码为独立编写。

- **skfolio（BSD-3-Clause）**。阅读凸风险预算求解器和 CVaR 示例。其单期模型用加权对数约束、CVXPY 和样本收益，示例按时间划分数据并核对风险贡献。本策略采用对数惩罚、时间顺序和贡献核对，并在两个子状态与根节点递推经验风险。[源码](https://github.com/skfolio/skfolio/blob/main/src/skfolio/optimization/convex/_risk_budgeting.py) · [教程](https://skfolio.org/auto_examples/risk_budgeting/plot_2_risk_budgeting_CVaR.html) · [PyPI](https://pypi.org/project/skfolio/) · [许可](https://github.com/skfolio/skfolio/blob/main/LICENSE)
- **Riskfolio-Lib（BSD-3-Clause）**。阅读 `rp_optimization` 的 CVaR 分支，确认了以 VaR 阈值和超额损失表达情景尾部风险的做法。本策略对每次滚动窗的损失直接排序，使用准确的分数尾部质量构造切平面。[源码](https://github.com/dcajasn/Riskfolio-Lib/blob/master/riskfolio/src/Portfolio.py) · [PyPI](https://pypi.org/project/riskfolio-lib/) · [许可](https://github.com/dcajasn/Riskfolio-Lib/blob/master/LICENSE.txt)
- **RL-ElicitableDynamicRisk（仓库未声明许可）**。Coache、Jaimungal 与 Cartea 的相关论文配套仓库。阅读投资组合代理和风险度量的可读源码，参考其用条件 VaR 和 CVaR 估计多期风险的思路。本策略将状态离散为两个历史节点并求解显式凸优化。[仓库](https://github.com/acoache/RL-ElicitableDynamicRisk)

## 数据、样本与执行

- 免费数据来自 Yahoo Finance，经 yfinance 获取 SPY（美国股票）、EFA（发达市场除美国与加拿大股票）、IEF（美国中期国债）、VNQ（美国房地产）与 GLD（黄金）的日线，另取 BIL 作为超额 Sharpe 的短债代理。每个标的的原样返回表直接保存为 `data_cache/` 下的 CSV，第一行记录 UTC 抓取时间。[Yahoo Finance](https://finance.yahoo.com/) · [yfinance，Apache-2.0](https://github.com/ranaroussi/yfinance/blob/main/LICENSE.txt)
- 行情覆盖 2007-07-02 至 2025-12-31，含模型预热。回测为 2010-01-04 至 2025-12-31。样本内为 2010-01-04 至 2019-12-31，样本外为 2020-01-02 至 2025-12-31。跨越分界时延续现有份额、现金和分派应收。
- 月末收盘后生成信号，默认滞后一个交易日，于次月首个交易日按观测开盘价估值并确定零碎份额。按每边成交金额扣 5 bps 成本与 5 bps 滑点。卖出收入可用于同一轮买入，可用现金设下限为零。空余现金收益设为零。
- 使用 yfinance 的 `auto_adjust=False` 拆股调整开收盘报价与分派记录。信号与 BIL 使用 `(当日收盘价 + 当日每份分派) / 前收盘价 − 1`。回测在除息日收盘将分派记于开盘前已有份额，20 个交易日后转入可用现金。分派包含数据中给出的现金资本利得。
- 基准使用同一资产池、执行时间和摩擦进行月度等权再平衡。年化按 252 个交易日计算。换手为买卖成交额合计占交易前开盘组合价值的日均比率年化。成交笔数按标的及成交日计，排除低于开盘组合价值百亿分之一的浮点残差。

## 运行与稳健性

在本目录执行以下命令。程序输出数据时间、复权口径、样本内敏感性检验、分期指标及基准，最后一行为 `RESULTS_JSON`。[正式运行日志](logs/official_backtest.log)

```bash
/workspace/investment-system/strategies/.venv/bin/python strategy.py
```

`PARAM_COMBOS_TRIED: 7`。一组为运行前固定的正式参数，六组替代设定只使用样本内数据。分别将 ES 权重改为 0.40 或 0.60、滚动窗口改为 231 或 273 日、把两阶段模型改为单阶段、把成本和滑点各提高至 10 bps。单阶段检验去掉后续风险项，保留同一 21 日期限与中心化处理。正式结果来自默认配置。

## 前视自查

- **信号滞后与成交量。** 逐次核对信号窗止于月末收盘，成交发生在设定滞后后的开盘。单独扰动首个样本外成交日的收盘和分派，开盘目标权重、成交量和现金均保持相同。逐笔检查了现金下限与费用恒等式。
- **数据可用时间。** 信号只使用已经结束的日线和已到除息日的分派。成交日分派按此前份额在收盘记入应收，到账后才可用于交易。BIL 当日收益只用于事后指标。模型仅使用市场价格和公司行动。
- **拆股及调整。** 同一标的的价格和分派采用一致的拆股调整单位。对样本内 SPY 开盘、收盘和分派按同一拆股比例重标，日收益、换手和成交笔数一致。
- **IS 与 OOS 隔离。** 移除全部样本外行后，样本内的日收益、换手和成交笔数逐日一致。样本外信号按固定规格滚动估计，稳健性分支在 IS 结束处截断输入。

## 已知缺陷与局限

- 无独立非作者审查
- 当前仍存续的 ETF 构成回顾性固定资产池，有生存者与选择偏差。股票与房地产敞口可能在压力期集中，IEF 与 GLD 的对冲关系也会变动。
- 样本划分是研究开始时对既有历史的回顾性分段，样本外经历的市场结构与未来可能不同。
- 本研究省略了论文中十二期策略、连续市场状态下的条件分布估计、随机波动率与 copula 模拟、两个评价网络及不等额预算实验。两状态、两阶段的月度滚动方案只在每棵经验树内递推，滚动重估会改变下一月策略。节点内对收益去均值可能掩盖压力状态下的持续亏损。 [论文](https://arxiv.org/html/2305.11319v5)
- 252 日重叠路径的有效独立样本较少，中位数状态粗略，尾部相关性和样本风险贡献可能失稳。固定的 21 日期限与实际交易月长度有偏差。开盘跳空会使成交组合偏离上一个收盘的风险估计。
- Yahoo 价格和公司行动来自当前抓取的历史快照，可能遭更正、回填或供应商调整。跨标的日期一致性检查无法识别供应商对全部标的共同漏报的会话。
- 开盘价成交、零碎份额、即时复用卖出收入、固定摩擦与分派到账延迟是模拟假设。盘前流动性、市场冲击、税费及实际分派支付日可影响结果。BIL 是有费用和价格波动的短债 ETF，超额 Sharpe 受代理选择影响。


## 审查说明

进入仓库前的审查为作者（Codex）自审，不是独立第三方审查。审查记录见 REVIEW_codex_self.md。
