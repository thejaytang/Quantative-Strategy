# 766_optimal_investment_and_consumption_in_a

当前状态为已回测，待 Gatekeeper 审查。研究对象为标普 500 ETF 在不同市场波动状态下的风险配置。

## 论文与研究方法

**Optimal Investment and Consumption in a Stochastic Factor Model**，Florian Gutekunst, Martin Herdegen, David Hobson，2025。论文首发于 2025 年，阅读版本为 2026 年 10 月修订稿。 [arXiv](https://arxiv.org/abs/2509.09452)

论文研究不完备市场中，幂效用投资者如何在无限期限内同时选择风险资产比例和消费率。有限状态部分以连续时间马尔可夫链表示因子，通过矩阵 HJB 方程和非奇异 M 矩阵判定适定性。扩散部分用上下解和渐近估计论证解的存在及策略的最优性。第 5 节将有界反射扩散离散为三对角马尔可夫链并做不动点迭代。第 7 节使用给定参数对 Kim–Omberg、Heston 和 Vasicek 模型做数值演示，没有历史行情样本或交易回测。Heston 示例的风险厌恶系数为 2，风险配置在其方差稳态分布的主要区间内近似恒定。数值方案采用有界反射近似及常相关变换，对不满足逐状态适定性的扩散模型仍可能需要单独论证。 [论文全文，第 2–5、7 节](https://arxiv.org/pdf/2509.09452)

本实现沿用幂效用、有限状态和跨期配置，保留 Heston 示例的风险厌恶系数 2。将连续时间无限期消费问题简化为以现金为计价单位的月频终值效用问题，风险资产比例限于 0–100%。月末用 SPY 最近 60 个交易日总回报的年化样本标准差，按校准期三分位阈值判定低、中、高波动状态。每个状态下，按校准样本等概率保留下一次开盘之间的股票相对现金回报与下一状态的配对。计算时将各状态的回报均值统一平移到预设的 4% 年度相对现金溢价所对应的月度值，保留离散度、尾部形状与状态转移的配对关系。4% 是研究假设，状态分布以样本估计。

目标权重由 12 个月的 Bellman 递推给出。给定本月状态、下一状态 `j` 和一个月相对现金回报 `x`，对股票权重 `w` 计算 `(1 + w*x)^(1 - R)` 与下一状态续期值的乘积。期末续期值取 1。对每个状态求上述乘积期望的最小值，并在每次回溯中更新续期值。`R > 1` 时这等价于最大化期末 CRRA 效用。每月使用从 12 个月递推所得的首期权重，交易摩擦在执行模拟中扣除。

## 开源同类实现

- 作者官方数值实现 `flogut/optimal-consumption`。阅读了说明、`optimal_consumption.py` 和 `example.py`，其中用三对角系统求解消费率，并用消费率的对数导数得到跨期对冲权重。借鉴有限状态、区分单期配置与跨期配置的思路。这里使用历史月度联合情景和终值效用递推，权重约束为仅做多，交易模拟由本脚本独立实现。仓库未列明代码许可，未复制源码。 [作者代码](https://github.com/flogut/optimal-consumption)
- `kkg98/volatility-managed-portfolios` 是 Moreira 和 Muir 的相关研究复现。阅读了 `volatility_managed_portfolios.R` 的月度波动信号、滞后和逆方差缩放。借鉴以历史波动控制下一期风险的时间顺序。复现包以因子收益做无条件波动率缩放和回归，本实现以校准期分位数和 CRRA 递推生成 SPY 权重，再模拟开盘成交。仓库未列明代码许可，未复制源码或使用其因子数据及结果。 [相关复现](https://github.com/kkg98/volatility-managed-portfolios)

检索覆盖论文链接、GitHub、复现包、教程和笔记本、QuantConnect/Quantopian 及 PyPI。使用的检索词包括 `"2509.09452" GitHub code software replication Gutekunst OR Herdegen`、`site:github.com Merton portfolio stochastic volatility Heston optimal consumption CRRA numerical portfolio allocation python Jupyter`、`QuantConnect LEAN volatility managed portfolios Moreira Muir inverse variance Quantopian github implementation` 和 `site:pypi.org CRRA portfolio optimization Merton utility volatility expected utility python`。

## 数据、时间切分与成交

- 行情来自 yfinance 免费日线。SPY 用于风险资产及买入持有基准，`^IRX` 的 13 周美国国库券折价收益率用于现金代理及超额 Sharpe。现金折算按 91 天折价债券和 ACT/360 报价基准换算，再按实际经过的日历天数计息。两类数据和抓取时间缓存在 `data_cache/`。 [SPY 行情](https://finance.yahoo.com/quote/SPY/) · [^IRX 行情](https://finance.yahoo.com/quote/%5EIRX/) · [美国财政部折价计算](https://treasurydirect.gov/marketable-securities/understanding-pricing/)
- 取数自 1998-12-01 至 2025-12-31，期初用于预热。校准上限为 2009-12-31，完整月度收益的最后终点为 2009-12-01 开盘。IS 为 2010-01-01 至 2017-12-31，OOS 为 2018-01-01 至 2025-12-31，实际交易日范围由脚本输出。波动区间与联合情景仅用校准期估计，整个评估期沿用该模型与默认参数。IS/OOS 使用一条连续轨迹，跨年仓位延续。
- 月末最后交易日收盘生成信号，默认次一交易日开盘确定份额并成交。交易前按该开盘价估值，再计算扣除费用后的目标权重。每次买卖按成交名义额扣除手续费 2 bps 和滑点 3 bps；买入金额受现金余额约束。基准在首个评估日开盘按同等费率买入 SPY，期末按收盘价估值。成交笔数为发生买卖的交易日数，年化换手为每日绝对成交名义额占开盘成交前组合价值的比例取均值后乘以 252。
- 使用 yfinance `auto_adjust=False` 的拆股统一口径开盘和收盘价。除息日将已有份额对应的分派在当日开盘价下折算为额外份额。这是总回报模拟约定，实际分红的付款时间和再投资价格可能不同。日收益包括涨跌、分派、现金利息及摩擦，年化按 252 个交易日计算；`sharpe_excess` 对日收益减去相同期间的 `^IRX` 现金代理收益后计算。

## 前视自查

- **信号滞后与成交份额。** 波动窗口截止月末收盘，信号日期严格早于开盘成交日期。开盘价和当时的现金与份额参与规模计算，当日收盘价仅用于成交后估值及之后的信号。
- **发布时间。** `^IRX` 使用至少早一个日历日的最近可用收盘报价，仅向前沿用；SPY 使用已收盘行情与已生效的除息事件。现金代理按可用市场报价计息，无宏观发布或修订数据输入。
- **拆股与分红。** 份额和价格采用统一拆股口径，跨期收益用比值，后续拆股造成的共同计量单位变动相消。分派按除息日开盘处理，预先持有的份额才获得该分派。
- **IS/OOS 隔离。** 所有用于拟合的月度情景结束于首个 IS 信号之前。四项敏感性评估只运行至 IS 末日。脚本将独立 IS 轨迹与默认全期轨迹的 IS 部分逐日比较。

## 稳健性及风险

共运行 5 个参数组合。包含默认参数、风险厌恶系数 1.5 和 2.5、采用同一校准情景的单月短视策略，以及手续费和滑点各乘 3 的压力测试。四项变体均只报告 IS。最后一行 `RESULTS_JSON` 固定报告默认配置。

单一预设 ETF 避免了用现今成分股回填历史股票池的做法。事后选择美国大盘指数和持续存续的 SPY 仍有市场与标的选择偏差。月度行情样本有限，波动区间内的历史分布和跨期关系可能变化，现金代理与实际现金利率可能不同。模拟采用可分割份额，并假设开盘成交能用固定 bps 描述，实际开盘流动性及卖出后回补成本可能更差。时间切分为研究回溯，模型规则在论文发表后形成，OOS 用于检验冻结模型在后续历史区间的表现。

## 复现

在本目录运行。

```bash
/workspace/investment-system/strategies/.venv/bin/python strategy.py
```


## 审查说明

进入仓库前的审查为作者（Codex）自审，不是独立第三方审查。审查记录见 REVIEW_codex_self.md。
