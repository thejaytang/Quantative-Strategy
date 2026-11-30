# 1020 Portfolio Time Consistency and Utility Weighted Discount Rates

候选 C443。研究回测，已回测，待审查。

## 论文与策略思路

**Portfolio Time Consistency and Utility Weighted Discount Rates**，Oumar Mbodji, Traian A. Pirvu，2023。许可为 arXiv 永久非独占分发许可。 [论文](https://arxiv.org/abs/2402.05113) · [许可](https://arxiv.org/licenses/nonexclusive-distrib/1.0/)

论文在有限期限内联合决定消费和一只风险资产的配置。投资者采用幂效用和广义双曲贴现，未来的自己可以重新决策。论文以次博弈完美策略刻画这种均衡，先求效用加权贴现率 (Q) 的不动点，再用它作为线性抛物方程的输入，求出价值函数分量 (v)。风险资产权重含两项，即经典 Merton 权重和价值函数对数价格梯度。原文第 7 节及附录 9.1 使用蒙特卡洛积分，对常系数和局部波动率随价格变化的 CEV 市场做数值比较。输入来自论文设定，实证样本和历史成交均未提供。原文讨论了未截断 CEV 的套利与低价格处波动率发散问题，并对波动率设置上下界。

本策略用滚动 60 个交易日的 SPY 总回报对数波动率设定每月的 CEV 波动率尺度。沿用论文的效用指数 −5、价格弹性 −0.4、波动率上下界 15% 和 45%、广义双曲贴现参数及 10 年规划期限。权益风险溢价按原文常系数示例的夏普比率 0.2777 乘波动率 0.30 固定为 8.331%。每次信号用已知利率作为模型期限内的常数利率。配置参数在运行前固定，历史数据不用于拟合。

在对数价格网格，用三点正态求积、线性插值和梯形积分逼近附录的条件期望。逐时间层求贴现率固定点，同时用同一转移矩阵向后计算线性方程。股票目标权重按式 (5.17) 和 (9.33) 取 Merton 项加 `∂log(v)/∂log(S)`，然后限制在 0–100%。程序对固定点收敛和贴现率理论界限做检查。实际回测仅执行股票和现金配置，消费流只在模型价值函数内体现。作为对照，在样本内将贴现改为起点瞬时贴现率相同的指数形式。

## 开源同类实现

按论文标题和编号 `2402.05113 replication code` 查询作者代码与复制包，并搜索 `Merton CRRA portfolio consumption Python GitHub`、`Merton portfolio consumption PyPI`、`Merton hyperbolic discount portfolio QuantConnect` 及 `Merton continuous time consumption portfolio Quantopian`。未找到这篇论文的原作者代码或直接复制包。查阅了以下两个相关实现，代码均自行编写。

- **financialkit**（MIT）。阅读 `merton_fraction`、确定性等价和消费率的源码。用其中的常系数闭式公式检查 Merton 项。本文沿用该闭式公式作为基准项，并加入局部波动率状态、有限期限和效用加权贴现。 [GitHub](https://github.com/cpoli/financialkit) · [PyPI](https://pypi.org/project/financialkit/) · [源码](https://cpoli.github.io/financialkit/_modules/financialkit/portfolio/systems/growth.html)
- **merton-hjb-solver**（MIT）。阅读 C++ 隐式差分和 Python 闭式求解器。该项目展示如何从终值向后求解，并以常系数解析式检查数值结果。它的风险比例由常系数公式给定，价值网格的状态为财富。本策略使用相对对数价格作为状态，并为贴现率另求不动点。 [GitHub](https://github.com/pratycodes/merton-hjb-solver)

## 数据与回测口径

- 交易资产为 SPY，余下资金持现金。Yahoo Finance 经 yfinance 提供 SPY、BIL 日线与公司行动。FRED 的 `TB3MS` 是按银行贴现率报价的三个月国库券月度序列，按 91 天期限换成连续复利年率，作为模型和现金收益的近似。BIL 的日总回报仅用于计算超额夏普。 [Yahoo Finance SPY](https://finance.yahoo.com/quote/SPY/history/) · [Yahoo Finance BIL](https://finance.yahoo.com/quote/BIL/history/) · [FRED TB3MS](https://fred.stlouisfed.org/series/TB3MS) · [FRED CSV](https://fred.stlouisfed.org/graph/fredgraph.csv?id=TB3MS)
- 数据起点为 2007-06-01，用于指标预热。回测区间为 2008-01-01 至 2025-12-31，按实际交易日计。样本内截至 2017-12-31，样本外从 2018-01-01 起。样本外沿用样本内最后一日的仓位和现金。全样本基准在首个交易日开盘买入 SPY，按相同摩擦计费后持有至样本结束。
- 每月首个交易日收盘生成信号，下一交易日开盘调仓。成交数量按该次开盘报价、开盘估值及手头现金计算。买卖均按 SPY 成交名义金额扣 2 bps 费用及 3 bps 滑点，买入量受扣费后的可用现金约束。按开盘前一交易日已知的利率及跨越的日历天数计提现金收益。
- Yahoo 的 OHLC 使用其拆股统一口径。读取 `auto_adjust=False` 的 `Open`、`Close` 和现金分配数据。信号和 BIL 日回报用当日收盘加当日现金分配与前收盘的比值。SPY 除息日权益按除息前持有的份额计算，在除息日收盘计入现金。开盘成交使用 Yahoo 开盘价，股份允许按比例成交。
- 在本目录运行 `/workspace/investment-system/strategies/.venv/bin/python strategy.py`。默认读取本地 `config.yaml`。`data_cache/` 保存带抓取时间的原始输入，FRED 保存响应 CSV 字节，Yahoo 保存 yfinance 返回表未经策略处理的 CSV 序列化。默认复用缓存，输出分别记录各数据时间。`turnover` 为成交名义金额除以成交前开盘组合价值的逐日合计，`n_trades` 为实际模拟成交次数。CAGR、波动率和夏普按每年 252 个交易日换算。

## 参数试验与前视自检

`PARAM_COMBOS_TRIED: 5`，包括默认配置、45 日和 75 日波动率窗口、同起始贴现率的指数贴现、以及更细的 100 时间步和 161 状态点网格。变体仅使用样本内数据。样本外及全样本的正式结果使用预定默认配置。SPY 买入持有基准独立于模型变体。

- 信号滞后。波动率只读取截至信号日收盘的收益，目标权重按配置向后平移一个交易日。成交数量和费用仅由成交日开盘观测与此前现金和份额决定。
- 发布时间。TB3MS 的月份标签被转换为该月月末加 20 个日历日，再向后匹配至此时点已有的观测。H.15 常规发布在美股收盘后。现金收益使用前一交易日对齐的值。 [H.15 发布说明](https://www.federalreserve.gov/releases/h15/)
- 拆股与分配。使用 Yahoo 拆股统一口径的开收盘和当日现金分配。份额以该统一口径记录，历史信号用相邻日回报比例。检查了 BIL 于 2017-11-30 并股前后的连续价格，未重复应用并股比例。开盘规模不使用当日收盘或由当日收盘反推的复权因子。
- 样本隔离。程序将只含样本内日期的数据送入全部敏感性试验，并逐日核对默认样本内权重和净收益与全样本运行的同日期输出。每次求解的未来路径由当日输入和转移模型产生。

## 已知缺陷与局限

- 无独立非作者审查
- SPY 与 BIL 是事后固定的存续 ETF。无需使用现有成分股倒推指数历史，仍存在标的存续、市场选择和样本选择偏差。样本切分为事后确定的回顾性分割，且大部分历史早于论文公开。
- FRED 普通 CSV 提供当前修订版本。20 日滞后是针对发布时点的保守代理，无法逐月追溯首次发布和历史修订。Yahoo 可能回补或更正行情、拆股和分配记录。缓存保留具体下载版本。
- 回测用月度开盘、任意小数份额、固定摩擦和零市场冲击近似执行。现金收益按估计利率计提，未计税费、资金门槛及其与实际货币市场工具之间的利差。分配在除息日收盘作为现金入账，简化了真实支付及资金可用时点。
- 论文中的模拟是连续时间、固定终点和联合投资消费问题。本策略每月重启固定期限，只执行截断后的权益配置。网格边界截断、离散步长、数值微分、固定风险溢价和用历史波动率设定的单因子 CEV 均会影响配置。原文预承诺策略、蒙特卡洛图表及消费路径未复刻。 [论文](https://arxiv.org/abs/2402.05113)
- 权重会受波动率下界和长期固定权益溢价主导。局部波动率近似忽略跳跃、状态依赖溢价和利率变动，极端行情下仍可能有较大股票敞口。样本内对照只提供对贴现、窗口和网格的有限敏感性信息。
