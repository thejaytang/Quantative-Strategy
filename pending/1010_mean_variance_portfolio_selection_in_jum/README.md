# 1010 · 跳跃扩散下的多资产均值–方差配置

研究状态为待审查。策略按月在股票、国债、黄金和商品 ETF 之间分配权重，允许配置短期国库券 ETF BIL。模型分别估计日常波动和跨资产共跳，计算未来一个月的收益与风险，再求只做多、无杠杆的组合。

## 论文与方法

**Mean-variance portfolio selection in jump-diffusion model under no-shorting constraint: A viscosity solution approach**，Xiaomin Shi, Zuo Quan Xu，2024。预印本采用 arXiv 非独家分发许可。[论文](https://arxiv.org/abs/2406.03709) · [全文](https://arxiv.org/html/2406.03709v1) · [许可](https://arxiv.org/licenses/nonexclusive-distrib/1.0/)

原文第 2 节用独立的布朗运动和补偿泊松随机测度描述多资产价格，假定市场系数确定、有界，总瞬时协方差一致正定，现金利率为零或可确定性贴现。它在给定期末期望财富的条件下最小化期末财富方差，并限制风险资产头寸非负。第 3 至 5 节把目标转为随机线性二次控制。当跳跃令财富跨越目标边界时，边界两侧的价值函数相互影响，因此需要一对耦合常微分方程来构造 HJB 方程的黏性解和最优状态反馈。第 6 节给出按跳跃符号划分的解析特例。预印本只有理论与模型示例，没有市场标的、历史样本、实证校准参数、交易规则或回测。[论文第 2–6 节](https://arxiv.org/html/2406.03709v1)

本实现沿用非负头寸、联合扩散与跳跃风险及期末均值–方差目标。用月初建仓后持有的单期模型近似，将风险资产权重限制在单纯形上，使用固定风险厌恶系数在预期收益与方差之间取舍。组合每月重估，省略连续状态反馈、目标边界穿越控制、耦合方程和理论有效前沿。窗口、阈值、收缩、持有期限及风险厌恶均为回测设定，因为论文未给出实证参数。

1. 用截至信号收盘的最近 252 个日对数总回报。每列以中位数和 MAD 估计中心及稳健标准差，在三倍稳健标准差处截尾。截尾保留扩散样本，超出截尾边界的有符号差额保留为同日联合跳跃向量。经验跳跃强度为存在非零差额的天数占比，跳幅以该日的整组向量估计。
2. 用截尾样本估计扩散漂移及协方差，对扩散协方差做 10% 的对角收缩。对同日跳跃向量逐元素计算相对价格跳幅 `expm1(J)`，以整个窗口的均值和外积均值估计泊松跳跃的一阶矩和联合二阶矩。用复合泊松和独立高斯扩散的指数矩计算固定 21 个交易日终值简单收益的期望及协方差。
3. 将预期收益与同一模型的 BIL 预期收益之差乘以 0.25，降低滚动漂移估计误差对权重的影响。SciPy SLSQP 在非负、权重总和为 1 的约束下，最大化收缩后的预期超额收益减去 `8 × 组合方差 / 2`。目标权重是扣费前的配置，扣费通过成交现金约束实现。

## 开源同类实现

- 论文的作者代码或直接复现包未找到。检索词包括完整论文标题、`2406.03709 Shi Xu companion code replication GitHub Zenodo`、`Merton jump diffusion threshold calibration Python GitHub`、`PyPortfolioOpt long-only mean variance PyPI` 和 `QuantConnect Quantopian mean variance jump diffusion allocation notebook`。
- Yanick Annema 的跳跃扩散校准（MIT）。参考用历史对数收益阈值分离扩散、跳跃强度和跳幅的思路。该实现用单资产非跳跃日估扩散，用高斯跳幅做期权定价。本项目用多资产 MAD 截尾和同日有符号超额幅度，用经验联合跳幅的指数矩估计组合风险。[校准源码](https://github.com/YanickAnnema/jump-diffusion-pricing/blob/main/src/jump_diffusion/calibration.py) · [许可](https://github.com/YanickAnnema/jump-diffusion-pricing/blob/main/LICENSE)
- PyPortfolioOpt（MIT）。参考把非负与满投资约束、协方差估计和二次效用分别处理的做法。该库的目标直接接收均值和协方差。本项目以滚动联合扩散–跳跃模型估计终值矩，用 SciPy 独立求解，并加入延迟成交与现金约束。[求解源码](https://github.com/PyPortfolio/PyPortfolioOpt/blob/main/pypfopt/efficient_frontier/efficient_frontier.py) · [PyPI](https://pypi.org/project/pyportfolioopt/) · [许可](https://github.com/PyPortfolio/PyPortfolioOpt/blob/main/LICENSE)
- 模型和回测独立编写，参考实现仅用于方法比较。

## 数据、样本与成交

- 使用 Yahoo Finance 经 yfinance（Apache-2.0）取得 SPY、QQQ、EFA、EEM、IEF、TLT、TIP、GLD、DBC 和 BIL 的日线与公司行动。`data_cache/` 中逐标的 CSV 保存 `yfinance` 返回的完整原始表，首行记录抓取时间。运行时优先读本目录快照，`DATA_FETCHED_AT` 为所用数据的最晚抓取时间。[Yahoo Finance](https://finance.yahoo.com/) · [yfinance](https://github.com/ranaroussi/yfinance)
- 预热起点为 2007-07-01。回测为 2009-01-02 至 2026-10-30。样本内截至 2024-06-28，样本外从 2024-07-01 起。样本外延续原有份额并按同一规则更新滚动输入。样本外日期晚于预印本首次公开时间。[论文提交日期](https://arxiv.org/abs/2406.03709)
- 默认使用最近月末交易日 `t` 的收盘信号，在下月首个交易日 `t+1` 开盘按开盘价和开盘组合价值计算成交量。模拟先卖后买，买入按可用现金等比例缩减。买卖每侧均扣 2 bps 成本和 3 bps 滑点，未投资现金按零收益模拟。期间权重自然漂移，期末按收盘估值。
- 采用 `auto_adjust=False` 的 Yahoo 拆股调整开收盘。用除息日开盘价及当时已生效的股息与资本利得分派构造前向总回报单位，模拟原份额对分派的再投资。新成交的份额从开盘后才参与收益。开盘调整不使用当日收盘或 Yahoo 后复权收盘。
- SPY 基准在回测首日开盘扣除同等单边费用买入，持有至期末。超额夏普取每日组合收益与 BIL 总回报之差的均值除以该差值的标准差，再以 252 个交易日年化。首日 BIL 比较收益从开盘起算。换手率把买卖金额之和除以成交前开盘组合价值并年化，每个有实际成交量的 ETF 在该日计一笔。最大回撤包含各评估区间起始价值。

```bash
/workspace/investment-system/strategies/.venv/bin/python strategy.py
```

## 参数检查与前视自查

- `PARAM_COMBOS_TRIED: 7`。默认配置和六组单项稳健性情景。敏感性比较 210、294 个交易日的回看和 2.5、3.5 倍的阈值。对照用未截尾收益估计纯扩散模型，另将成本和滑点各翻倍。所有对照输入截断在样本内，完整区间只用默认规格。SPY 买入持有为基准，不计入策略参数组合。
- 信号只读取相应月末当日和以前的收盘数据，收盘后的目标权重在至少一个交易日后使用。成交量使用成交日开盘信息，成交日收盘只进入当日估值和后续信号。
- 未用宏观、基本面或其他有发布滞后的输入。每日收盘价在该日闭市后进入信号，现金分派采用开盘生效的除息日。数据源未提供公司行动首次记录时间。
- 前向总回报因子只累积至当日，基准和策略使用相同口径。历史拆股造成的统一价格单位缩放会同时作用于拆股前的价格和现金分派，在收益比率和名义金额式成交中抵消。
- 默认参数在首次运行前写入配置，样本内结果和样本外指标均未用于选择默认配置。样本外逐月重估时仅使用当时已有的滚动数据。
- 自查中改变首个成交日收盘价，首笔信号权重与成交份额保持一致。截断样本外原始记录后复算的样本内日结果完全一致。另检查未来分派、拆股缩放和实际拆股日的连续性，并逐次核对成交、费用和现金余额。

## 已知缺陷与局限

- 无独立非作者审查
- 固定标的由当前仍存续且有较长历史的 ETF 事后选取，存在存续和资产选择偏差。样本内外边界亦为回溯设定。公开预印本之后的样本外区间较短，缺少独立前瞻样本。
- 提供的是完全投资、按月执行的单期配置研究。固定期限、经验跳幅分布、正则化、ETF 作为低风险持仓及交易成本均为额外假设。未复现原文的连续时间状态反馈、财富跨越边界的动力学、耦合 HJB 方程或有效前沿。[论文](https://arxiv.org/abs/2406.03709)
- 截尾识别可能将波动聚集误认成跳跃，或遗漏小幅及非同步跳跃。短窗口内共跳、尾部和漂移的估计噪声较大。固定窗口内的参数平稳、跳跃与扩散独立以及泊松强度恒定都是近似，约束优化仍可能集中于少数资产。[阈值校准，MIT](https://github.com/YanickAnnema/jump-diffusion-pricing/blob/main/src/jump_diffusion/calibration.py) · [二次效用，MIT](https://github.com/PyPortfolio/PyPortfolioOpt/blob/main/pypfopt/efficient_frontier/efficient_frontier.py)
- 日线开盘价近似可成交价格。模拟允许零股份额和即时使用卖出款，以固定基点近似摩擦，省略开盘深度、冲击、税负和结算延迟。现金分派在除息日开盘名义再投资，省略实际派息到账延迟。BIL 有费用、跟踪差异和日内波动。SPY 全股票基准与多资产策略的风险敞口不同。
- Yahoo 行情、历史拆股调整和分派数据可能更正，缓存缺少逐时点版本，不能估计修订影响。预期共同日历由标的报价日期交叉核对，全部标的同时漏报时可能无法发现。
