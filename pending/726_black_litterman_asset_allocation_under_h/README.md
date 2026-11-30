# 726 隐截断偏正态 Black–Litterman 跨资产配置

已回测，待 Gatekeeper 审查。仅供研究。

## 论文与配置思路

Jungjun Park、Andrew L. Nguyen（2023），*Black-Litterman Asset Allocation under Hidden Truncation Distribution*。[arXiv:2310.12333](https://arxiv.org/abs/2310.12333)

论文第 2 节用半正态共同因子和独立高斯扰动表示零阈值的隐截断偏正态收益。第 3 节对均值使用高斯先验和观点似然，证明纳入观点后的预测收益仍服从隐截断偏正态分布。作者借鉴 Simaan 的方法，固定目标收益和非球形因子暴露，再最小化球形方差。第 4 节报告了 2004 年 12 月至 2022 年 11 月 13 只美国股票的 217 个对数月收益观测，用极大似然估计偏度参数，用市值权重反推均衡收益，并用四条示例绝对或相对观点比较有效前沿。预印本未注明行情供应商。表中允许负权重，实证部分展示样本内的配置前沿，未做滚动样本外或成本后检验。[论文全文](https://arxiv.org/pdf/2310.12333)

本策略将论文的零阈值模型应用于美国股票、发达市场股票、新兴市场股票、美国国债、投资级公司债、黄金与美国房地产 ETF。先验超额收益为 `γ C w_policy`，其中 `w_policy` 是配置中预先给定的跨资产政策权重，`C` 是最近 252 个交易日相对 BIL 的简单日收益协方差，按 21 日换算并向对角矩阵收缩 20%。沿用论文的 `γ=2.5`、`τ=0.025` 和 1% 月度观点误差标准差。观点矩阵取单位阵，各资产的绝对观点用过去 252 个交易日相对 BIL 的总回报比换算成 21 日动量。

以 `R = M + b (|Z| − E|Z|) + ε` 表示给定均值 `M` 时的收益，其中 `Z` 为标准正态，`ε` 是独立高斯扰动。用滚动窗口估计边际三阶中心矩，按 21 日缩放并向零收缩 50%，再取带符号立方根匹配半正态三阶矩，得到共同因子载荷 `b`。按协方差度量缩放 `b`，使该因子在任意方向解释的方差份额至多为 50%。对 `M` 的高斯后验与独立扰动卷积，增加预测方差并保留居中的半正态因子，因此可用 `wᵀb` 的立方计算任意权重下的三阶中心矩。

以均值、方差和带符号的三阶中心矩构成效用，详细式子为 `均值 − (γ/2) × [方差 − 偏度偏好 × 三阶中心矩 / 0.04]`。默认偏度偏好为 0.50，负三阶矩降低效用。SciPy 每月求解满仓、只做多、单只 ETF 目标上限 40% 的配置。本实现聚焦论文实证采用的零阈值特例，以固定政策权重替代市值权重，以滚动矩匹配替代极大似然估计，并将有效前沿上的硬性均值和因子暴露目标改为效用权衡。将日协方差和三阶矩线性换算到月度属于近似，依赖跨日高阶相关较弱。

## 开源同类实现

论文专属公开复现代码 `none found`。检索使用 `"Black-Litterman Asset Allocation under Hidden Truncation Distribution" Jungjun Park Nguyen code github`、`"2310.12333" GitHub replication notebook`、`"s11579-025-00387-1" data availability code replication`、`Black Litterman QuantConnect LEAN Python notebook` 和 `PyPortfolioOpt Black Litterman PyPI`。期刊页面的代码与数据供应说明均为可向作者索取。[期刊页面](https://link.springer.com/article/10.1007/s11579-025-00387-1)

- **PyPortfolioOpt（MIT）**。阅读 `bl_returns`、`bl_cov` 和配置教程，参考用线性方程解更新高斯均值和预测协方差，以及用独立误差表示各观点的置信度。这里用固定政策组合及滚动 ETF 动量生成输入，并将均值后验与半正态冲击组合，教程中的高斯模型、示例观点及历史市值均未用于回测。[源码](https://github.com/PyPortfolio/PyPortfolioOpt/blob/main/pypfopt/black_litterman.py) · [教程笔记本](https://github.com/PyPortfolio/PyPortfolioOpt/blob/main/cookbook/4-Black-Litterman-Allocation.ipynb) · [PyPI](https://pypi.org/project/pyportfolioopt/) · [许可证](https://github.com/PyPortfolio/PyPortfolioOpt/blob/main/LICENSE)
- **QuantConnect LEAN（Apache-2.0）**。阅读收益滚动窗口、均衡先验和观点合并方法。LEAN 的示例由外部 alpha 观点驱动，默认使用高斯 BL 和最大夏普优化器。本实现使用 ETF 动量、半正态三阶矩效用和独立的次日开盘成交模拟。[源码与许可证声明](https://github.com/QuantConnect/Lean/blob/master/Algorithm.Framework/Portfolio/BlackLittermanOptimizationPortfolioConstructionModel.py)

两项实现只作方法参考，策略和回测代码在本目录独立编写。

## 数据、样本与成交

- 使用 yfinance 获取 Yahoo Finance 公开日线和公司行动。配置资产为 SPY、EFA、EEM、IEF、TLT、LQD、GLD、VNQ。BIL 是滚动超额收益及超额夏普的短票 ETF 参考。基准为同一组资产按政策权重每月再平衡，采用相同开盘、成本和滑点规则。[yfinance 下载接口](https://ranaroussi.github.io/yfinance/reference/api/yfinance.download.html)
- 行情预热从 2008-01-02 开始。样本内为 2010-01-04 至 2018-12-31，样本外为 2019-01-02 至 2025-12-31，并承接样本内末日的组合状态。样本外为按时间切分的历史试验，其中一部分早于论文公开日期。
- 每月首个交易日开盘成交，默认信号截点为前一个交易日的收盘。开盘用旧头寸的开盘市值、目标权重和费用求解可支付的成交数量，允许分数份额。买卖各按成交额计入 2 个基点成本和 3 个基点滑点。开盘至收盘的价格变化归新头寸，隔夜涨跌归旧头寸。
- 下载时使用 `auto_adjust=False`，采用 Yahoo 已按拆分统一口径的开盘、收盘和分派数据。现金分派按除息日开盘价即时再投资，用截至当天开盘的累计分派因子构造开盘及收盘总回报价格。计算开盘价的过程不读取同日收盘价。首日策略、基准和 BIL 均从开盘起计量，其余收益为收盘到收盘。[Yahoo 拆分调整说明](https://help.yahoo.com/kb/SLN28256.html)
- 年化使用 252 个交易日。超额夏普用逐日策略收益减 BIL 收益的均值和标准差计算。换手率把买卖金额合计除以成交前开盘组合市值，再取日均并年化。`n_trades` 是有实质金额变化的单标的模拟成交次数。各期回撤从该段期初计起。

## 稳健性与前视自查

`PARAM_COMBOS_TRIED: 5`，包括默认规格、偏度偏好 0.25 和 0.75、去掉半正态因子的高斯 BL，以及成本与滑点同时翻倍。四种变体均只运行样本内窗口，输出见 `ROBUSTNESS`。`RESULTS_JSON` 始终使用配置中的默认规格。

- **信号和成交时点**。逐次核对调仓使用上一交易日及更早的收盘。将 2017-12-01 的原始收盘价上调 50%，该日目标权重、开盘价及开盘成交数量完全一致，当日估值收益随收盘变动。逐次检查现金非负以及开盘市值、成交后价值与费用之间的恒等式。
- **发布时间**。输入为已结束交易日的行情与已到除息日的公开分派，未使用宏观或财报序列。测试中更改 2017-12-04 的分派金额，较早开盘及收盘调整序列逐点一致。
- **拆分与复权**。核对 EEM 的 2008-07-24 拆分和 BIL 的 2017-11-30 反向拆分，开盘价格比保持连续。逐资产等比例缩放价格和分派后，样本内收益、换手和成交计数在数值容差内一致。
- **样本内外分离**。独立截断至样本内末日，逐日结果与全期运行的样本内前缀完全一致。样本外继续使用逐月滚动的当时窗口，默认参数在查看样本外结果前固定。

## 风险与复现

固定基金池使用今天可获取历史的存续 ETF，存在基金存续和资产覆盖偏差，未复原当年全部基金及成分。动量可能失效，极端观测会影响三阶矩，单个半正态因子难以捕捉复杂尾部共振，固定政策权重也只是跨资产均衡的代理。Yahoo 的历史数据可能事后修订。BIL 是带费用和交易波动的短票 ETF。开盘成交与除息日再投资是回测假设，未模拟市场冲击、税费、实际分红到账与再投资时间。

在本目录运行以下命令。首次运行下载公共数据，之后从 `data_cache/` 读取原行情及抓取时间。最后一行输出 `RESULTS_JSON`。

```bash
/workspace/investment-system/strategies/.venv/bin/python strategy.py
```


## 审查说明

进入仓库前的审查为作者（Codex）自审，不是独立第三方审查。审查记录见 REVIEW_codex_self.md。
