# 680_optimal_portfolio_allocation_with_uncert

## 思路与来源

**Optimal portfolio allocation with uncertain covariance matrix**，Maxime Markov, Vladimir Markov，2023。[arXiv:2311.07478](https://arxiv.org/abs/2311.07478)

论文把未来均值和协方差视为随机量，在条件高斯收益下最大化 CARA（常数绝对风险厌恶）期望效用。第 4.1–4.2 节的 Wishart 模型把固定协方差时的线性方差惩罚改成凸的对数风险惩罚。论文主要是推导与示例，附录 B 模拟二维 Wishart 矩阵，附录 C 用 2008、2016、2020、2022 年标普 500 成分股的月度波动率与相关性说明压力状态。文中未给出可直接照搬的 ETF 样本、再平衡回测或通用参数标定。[论文全文](https://arxiv.org/pdf/2311.07478)

本策略将式 (36) 的闭式目标用于滚动历史样本，用 SciPy SLSQP 数值求解，每月调整美国大盘股、美国小盘股、发达市场股票、美国长债和黄金的配置。令 `Σ` 为最近 `L=252` 个日收益的年化样本协方差，`μ` 为同一窗口的年化算术均值。在日收益独立同分布的近似下，均值估计误差用对角矩阵 `Σ₀ = diag(diag(Σ)) × 252/L` 表示。最大化 `μᵀw − (a/2)wᵀΣ₀w + (α/(2a)) log(1 − (a²/α)wᵀΣw)`，对数参数必须为正。仅做多，风险资产权重之和至多为 1，余量留作零利率现金，保留模型调整总风险敞口的能力。

默认采用附录 A 提到的一年协方差窗口。`a=4`、`α=8` 为预先设定的研究假设，未用历史绩效标定。`α` 刻画未来协方差的不确定性，取值超过五维非奇异 Wishart 分布的下界 `4`，与样本数 `L` 分开。用有限滚动样本估计输入，直接代入论文的公式。策略省略连续分布的重新积分、分块协方差模型、双状态模型，以及效用函数中的可选换手罚项。摩擦直接计入模拟成交。

## 开源同类实现

- Riskfolio-Lib（BSD-3-Clause）的 `wc_stats` 可用区块自助法估计参数不确定性，形成盒状或椭球集合。`wc_optimization` 求集合内最坏情形。本策略借鉴估计与求解分离的做法，按 Wishart 边际期望效用计算风险。[源码](https://raw.githubusercontent.com/dcajasn/Riskfolio-Lib/master/riskfolio/src/Portfolio.py) · [许可证](https://github.com/dcajasn/Riskfolio-Lib/blob/master/LICENSE.txt) · [PyPI](https://pypi.org/project/riskfolio-lib/)
- skfolio（BSD-3-Clause）的 `MeanRisk` 把协方差不确定集估计器接入方差求解，可对名义方差加最坏情形惩罚。`WalkForward` 示例展示了历史估计和随后评估的时间顺序。本策略同样按时间滚动，并用固定参数和论文的对数惩罚，保留可变现金权重。[求解器源码](https://raw.githubusercontent.com/skfolio/skfolio/main/src/skfolio/optimization/convex/_mean_risk.py) · [方差实现](https://raw.githubusercontent.com/skfolio/skfolio/main/src/skfolio/optimization/convex/_base.py) · [示例](https://github.com/skfolio/skfolio/blob/main/README.rst) · [许可证](https://github.com/skfolio/skfolio/blob/main/LICENSE) · [PyPI](https://pypi.org/project/skfolio/)
- QuantConnect 的组合构建教程用标准均值–方差模型，展示了将信号和目标权重交给不同阶段的做法。本策略自行模拟滞后开盘成交，目标由式 (36) 给出。[QuantConnect 教程](https://www.quantconnect.com/docs/v1/algorithm-framework/portfolio-construction)

论文复现代码未找到。检索覆盖 arXiv 的代码栏目、GitHub、复现包、QuantConnect、Quantopian 和 PyPI，使用了 `"2311.07478" Markov github replication code`、`"Optimal portfolio allocation with uncertain covariance matrix" QuantConnect Quantopian PyPI` 和 `portfolio covariance uncertainty set Riskfolio-Lib skfolio` 等关键词。仅参考上述思路，代码独立编写。

## 数据、样本与成交

- 使用 yfinance 获取 SPY、TLT、GLD、IWM、EFA、BIL 的公开日线及公司行动。预热从 2007-06-01 开始，统计期为 2009-01-01 至 2025-12-31 内的交易日。样本内至 2017-12-31，样本外为 2018–2025 年，沿用切分点前的仓位和历史窗口。按研究日历回溯划分，样本外包含论文发表前的历史。
- 基于 Yahoo 已调整拆并份额的开盘、收盘报价，从相邻时点的比值构造总收益。现金分配和资本利得分配按除息日开盘再投资，模拟为总收益份额，不模拟派息到账时间。这些分配只进入当天及其后的收益。BIL 仅作为超额夏普的短债代理。基准为同一资产池、同样成交规则和费率的月度等权组合。
- 正常每月首个交易日开盘再平衡，默认信号截止于上一交易日收盘。到执行日以开盘价标记旧仓、确定模拟成交数量，成交日收盘只用于日终计价。买卖每边收取 2 基点费用和 3 基点滑点，按开盘成交额扣减。对扣费后的目标总值求解，确保现金非负。按总买卖金额除以调仓前组合价值计算换手，再年化。交易笔数按产生实际模拟买卖的标的逐笔统计。

## 前视偏差自查

- 信号滞后。滚动窗口只取截止于信号日收盘的已实现日收益。开盘成交使用当时的价格和既有仓位，成交日收盘不会改变该日成交数量。
- 数据可得时间。信号仅依赖历史日线和届时已生效的 ETF 公司行动。BIL 当日收盘后的收益只参与事后统计。
- 拆分与调整。不开启 yfinance 的 `auto_adjust` 和 `repair`，不使用 `Adj Close`。后来拆分对更早的同基准价格和分配金额作等比例变换，在比值中抵消。分配额仅进入其除息日对应的隔夜收益。
- 样本隔离。官方参数预先固定，按历史窗口顺序重估统计量。敏感性和替代模型只运行至样本内截止日，样本外结果不参与选型。

## 稳健性、限制与复现

`PARAM_COMBOS_TRIED: 6` 包括一组官方参数、四组逐项邻域敏感性（`a=3, 5`，`α=5, 12`）和一组式 (37) 的二次风险替代模型（`α → ∞`）。研究用途，待审查。

选择今天仍有完整历史的五只成熟 ETF，存在幸存者偏差和资产池的事后选择偏差。滚动均值在市场转折时可能滞后，Wishart、条件高斯和独立日收益近似也可能低估极端共振。点差与冲击成本会随市场变化，固定费率、开盘价和分数份额是模拟假设。数据供应商可能修订历史报价，可用同一份缓存复跑。

在本目录运行，行情快照和抓取时间保存在 `./data_cache/`。程序将官方指标及样本内稳健性结果写至标准输出，官方运行留档见 `logs/official.log`。

```bash
/workspace/investment-system/strategies/.venv/bin/python strategy.py
```


## 审查说明

进入仓库前的审查为作者（Codex）自审，不是独立第三方审查。审查记录见 REVIEW_codex_self.md。
