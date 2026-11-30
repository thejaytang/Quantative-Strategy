# 793_ a_nested_factor_model_for_equity_markets

已回测，待审核。

## 思路与论文来源

若行业资产共同波动升高，指数的未来风险也可能升高。策略用 SPY 和九只美国行业 ETF 估计共同方差，以粗糙波动率模型预测未来五个交易日的日均方差，按年化波动率目标配置 SPY。权重为 `min(1, 0.12 / 预测年化波动率)`，余额为不计息现金。组合仅持有 SPY 多头和现金，行业 ETF 只提供信号。

- **标题** A Nested Factor Model for Equity Markets: Reconciling Multifractal Stock Returns and Rough Index Volatilities
- **作者** Othmane Zarhali, Cecilia Aubrun, Emmanuel Bacry, Jean-Philippe Bouchaud, Jean-François Muzy
- **年份** 2025
- **原文** [arXiv 2505.02678](https://arxiv.org/abs/2505.02678)

论文以收益的市场因子及个股残差为第一层，再将二者的对数波动率分解为共同与特异成分。第 5 节拟合协方差的非对角元素，以因子载荷加权资产方差来近似因子方差，再用对数平稳分数布朗运动的 GMM 拟合粗糙度。第 7 节使用 Yahoo Finance 日度 OHLC 和 Garman–Klass 日内方差。最新修订稿的指数比较覆盖 2016 年初至 2020 年初，个股特异成分另用 1994 年初至 2026 年初持续纳入标普 500 的 243 只美股。论文还直接以指数的日内方差代理市场波动因子。方差代理的渐近论证依赖较大的横截面和模型假设，论文的实证目标是解释粗糙度差异。 [原文第 5 至 8 节](https://arxiv.org/html/2505.02678#S5)

本策略每次用截至信号日的 504 个交易日估计九只行业 ETF 的总回报协方差，在载荷为非负的约束下，用秩一矩阵拟合非对角元素。对每天的行业 Garman–Klass 方差按载荷平方加权，并按载荷四次方和归一。用窗口内 SPY 与行业代理方差均值之比对齐量纲，再对两者的对数方差各赋一半权重。对混合序列的二阶结构函数做对数回归，按斜率的一半估计 Hurst 指数，并限制在 `[0.02, 0.45]`。用最近 200 个交易日的混合对数方差做有限记忆粗糙预测，带对数转方差的高斯修正。用窗口内 SPY 收盘到收盘对数收益平方与混合日内方差的均值之比校准预测的方差水平。

九只行业 ETF 使这种横截面近似可在公开日线上重复计算，也会保留行业特有波动。结构函数回归代替论文的 GMM，省略个股残差、分布高斯化和连续时间联合校准。预测核来自 Gatheral、Jaisson 和 Rosenbaum 的 *Volatility is rough*。目标波动、混合权重、窗口和执行规则是固定的研究设定。 [预测论文第 5 节](https://arxiv.org/html/1410.3394#S5)

## 开源同类实现

- Jim Gatheral 的 QuantMinds 2024 官方粗糙波动率工作坊，GPL-3.0。阅读第一讲 R 笔记本，参考用对数波动率增量的矩估计粗糙度，以及把历史对数方差送入预测核。其示例用高频实现核评估波动率预测；本策略用公开 ETF 日线与滚动窗口，并将核密度按日区间积分。 [官方工作坊](https://github.com/jgatheral/RoughVolatilityWorkshop)
- Florian Bourgey 的同一工作坊 Python 版，GPL-3.0。阅读第一讲，核对历史权重按最近日到最远日排列，以及方差预测的高斯修正。该示例的回归参数和预测比较面向整段示例数据；本策略逐次用历史窗口估参，预测与到期实现值独立处理。两份工作坊代码均未复制。 [Python 工作坊](https://github.com/fbourgey/RoughVolatilityWorkshop2024)
- 其他筛选结果包括无明确许可证的 `Volatility-is-rough` 高频复现笔记本，以及提供 Hurst 分析的 PyPI `hurst` 和 `fractvol`。本策略用二阶结构函数和预测核，未采用这些库或复现代码。 [高频复现](https://github.com/morelhugo/Volatility-is-rough) · [hurst](https://pypi.org/project/hurst/) · [fractvol](https://pypi.org/project/fractvol/)
- 原论文的公开代码和 QuantConnect、Quantopian 上的同类复现均未找到。检索词包括 `"2505.02678" code github Zarhali Aubrun`、`"Reconciling Multifractal Stock Returns" GitHub`、`rough volatility forecasting Gatheral RFSV notebook`、`rough volatility forecast site:quantconnect.com OR site:quantopian.com` 和 `rough volatility forecasting Hurst site:pypi.org`。

## 数据与执行

- 数据由 yfinance 从 Yahoo Finance 下载。SPY 用于信号、模拟成交和买入持有基准。九只行业 ETF 为 XLB、XLE、XLF、XLI、XLK、XLP、XLU、XLV、XLY。BIL 总回报仅作为超额夏普的事后无风险代理。数据从 2007-07-02 开始预热，回测日期为 2010-01-04 至 2026-11-23。样本内为 2010-01-04 至 2016-12-30，样本外为 2017-01-03 至 2026-11-23。样本外继承样本内期末配置，连续复利。缓存保存在 `data_cache/`，日志打印实际下载时间。
- 每个自然周首个交易日开盘调仓，仓位信号使用上一交易日及更早的已结束日线。信号最早在该日收盘后的数据发布后可用，模拟成交发生在下一交易日开盘。模型输入均为交易所日线和已生效的分配，未使用财报、宏观数据或发布时点更晚的信号。BIL 数据仅参与事后评价。
- 使用 `auto_adjust=False` 的 Yahoo Finance OHLC，其报价已由数据源按拆股统一，波动率和组合价值用价格比率计算。股息与资本利得分配只从各自的除息日开盘计入原有头寸，并按当时开盘价模拟再投资。成交量由当日开盘价、配置信号和开盘估值确定，按分数份额模拟，预留费用和滑点后现金保持非负。单边佣金为成交金额的 2 bps，买卖各按开盘价施加 3 bps 不利滑点。 [Yahoo 价格调整口径](https://help.yahoo.com/kb/SLN28256.html)
- 基准于首日开盘买入 SPY 并持有，初始成交用相同佣金和滑点。换手为开盘成交名义金额除以成交前组合价值，按 252 个交易日年化。`n_trades` 统计实际发生的模拟买卖。夏普使用日收益，超额夏普使用策略日收益减 BIL 日总回报。最大回撤从各区间前一收盘的初始值起算。

## 稳健性与前视自检

- `PARAM_COMBOS_TRIED: 7`。固定主组合外，只在样本内检查 420 与 588 日的校准窗口、10% 与 14% 的目标波动率、仅用 SPY 的方差输入，以及佣金、滑点各升至 5 bps 的情景。无择优步骤，`RESULTS_JSON` 使用 `config.yaml` 的固定主组合。
- 信号窗口止于计划成交日前一个交易日收盘，数量在模拟成交日开盘确定，之后才按当日收盘结算盈亏。脚本检查日线前缀独立重跑的样本内结果、成交日收盘扰动时开盘买卖的数量不变、分配只从除息日开盘计入，以及统一调整历史价格单位时收益与方差的不变性。
- 所有模型参数均逐次用截至信号日的历史窗口估计，稳健性计算限于样本内。样本外是按日期切分的历史留出段。论文在该段期间发表，策略设计也发生在事后，样本外历史结果和未来实盘表现之间仍有差距。

## 风险与局限

固定名单使用持续存续且覆盖整段样本的 ETF，存在事后选标的与存续偏差。未用今天的指数成分回建历史。历史 OHLC 和分配记录来自单个数据快照，可能有源端更正。开盘价、分数份额、除息日立即再投资和恒定交易成本均为模拟假设，实际成交可能受开盘流动性和报价跳空影响。

日线区间方差对微观噪声、极端波动和隔夜跳空的响应有限。共同因子代理受横截面相关性、行业权重变化及少量资产的影响，Hurst 估计对采样和尺度选择敏感。降低 SPY 暴露会减少部分股市风险，也可能错过快速反弹。现金不计息会影响利率较高时期的相对表现。

在本目录复现回测。

```bash
/workspace/investment-system/strategies/.venv/bin/python strategy.py
```


## 审查说明

进入仓库前的审查为作者（Codex）自审，不是独立第三方审查。审查记录见 REVIEW_codex_self.md。
