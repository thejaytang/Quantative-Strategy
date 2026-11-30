# 1104_copula_based_deviation_measure_of_cointe

## 研究思路

在经济关系较近的 ETF 对中先筛选价格协整，再用 Copula 判断两条相对市场的收益价差是否同时处在相反尾部。当一条 ETF 腿相对偏弱、另一条偏强时，下一交易日开盘模拟买入偏弱腿。每对的目标权重上限为组合的三分之一，空闲资金保留现金。

- 原论文为 Alexander Shulzhenko（2023），*Copula-based deviation measure of cointegrated financial assets*，CC BY 4.0。[arXiv](https://arxiv.org/abs/2312.02081)
- 第 4 节定义 \(S^i_t=r_{BASE,t}-\hat\beta_i r_{i,t}\)，提出历史配对筛选、边缘拟合、概率积分变换、Copula 拟合和双条件概率尾部判据。文中给出模拟分布图与解析例子，将正式实证和阈值选择留给后续研究。没有给出市场实证样本、样本期间、具体调仓规则或论文回测可供复现。[论文全文](https://arxiv.org/html/2312.02081)
- 本实现使用 SPY 作为基准资产。ETF 对通过过去 252 个交易日的美元总回报指数对数水平做单向 Engle–Granger 检验，显著性门槛 0.10，残差检验固定一阶滞后。用同一窗口估计 SPY 日对数收益对各腿日对数收益的含截距 OLS 斜率，保留正斜率。每 21 个交易日重新拟合一次，当天收盘打分时拟合窗口截至前一交易日。
- 对两条价差应用经验秩边缘，使用最大伪似然拟合 Gaussian、Clayton、Gumbel Copula，并与独立模型按 BIC 比较。两个条件概率均由解析偏导给出。按论文价差公式，正斜率下较高的价差对应相对偏弱的原始 ETF 腿，因此双尾条件同时成立时买入条件百分位较高的价差所对应的腿。任一条件百分位向中位数回归、达到 10 个交易日持有上限或重新拟合时未通过筛选，触发退出。

## 开源同类实现

- `graysonsking/copula-pairs-trading`，MIT。阅读了模型拟合和信号逻辑，参考了训练窗口内拟合经验边缘与将退出条件独立于进场阈值的思路。该项目对资产收益直接建模，使用 Johansen 筛选和单侧条件概率；这里沿用原论文的基准价差和双条件概率，并用历史窗口内的 BIC 选择 Copula。代码自行实现。[GitHub](https://github.com/graysonsking/copula-pairs-trading) · [MIT 许可](https://github.com/graysonsking/copula-pairs-trading/blob/main/LICENSE)
- Hudson & Thames `ArbitrageLab` 的 `BasicCopulaTradingRule`，BSD-3-Clause。阅读了类实现和教程，参考了双条件进入、任一条件可触发退出的状态逻辑。这里对基准收益价差做每日打分，增加协整失效和持有期限退出，并在滞后开盘做可用现金约束的多头模拟。代码自行实现。[GitHub 教程与示例](https://github.com/hudson-and-thames/arbitragelab/blob/master/docs/source/trading/basic_copula.rst) · [PyPI](https://pypi.org/project/arbitragelab/) · [BSD-3-Clause 许可](https://github.com/hudson-and-thames/arbitragelab/blob/master/LICENSE.txt)
- QuantConnect 的同类研究笔记列出 ETF 滚动拟合的用法，发布页面的代码许可未明确。仅浏览文档，未使用其代码或数据。[Pairs Trading Copula Vs Cointegration](https://www.quantconnect.com/research/15298/pairs-trading-copula-vs-cointegration/)
- 未找到原论文官方代码或针对其 arXiv 版本的复现包。检索词包括 `"Copula-based deviation measure of cointegrated financial assets" "Shulzhenko" code package github 2312.02081`、`pairs copula benchmark conditional probability open source PyPI arbitragelab QuantConnect copula pairs notebook Python paper replication` 和 `site:quantconnect.com copula pairs trading research notebook Quantopian copula statistical arbitrage`。

## 数据与回测设定

- Yahoo Finance 经 `yfinance` 获取免费美元日线及公司行动。固定候选对为 EWA/EWC（澳大利亚与加拿大股票）、IWM/IJR（美国小盘）及 XLE/VDE（美国能源）。SPY 是基准资产及被动持有比较基准，BIL 总回报用于超额夏普比率。下载表逐标的保存到 `data_cache/`，CSV 首行记录 UTC 抓取时间。
- 行情从 2009 年开始，用于预热。样本内 2011-01-01 至 2023-12-31，样本外 2024-01-01 至 2025-12-31，按其中的实际交易日统计。样本外沿用连续策略状态，只用当时已经结束的交易日滚动拟合。
- 每边手续费 2 bps，滑点 3 bps，两项均按开盘成交金额扣除。收盘目标滞后一个交易日，按下一交易日开盘价和开盘时组合价值计量成交数量，先卖后买，买入上限包含全部费用。仅当目标改变时调仓。成交笔数为单标的单边成交次数，换手为总成交金额除以当日成交前开盘组合价值并按每日序列年化。
- 成交与估值采用 Yahoo 已拆股归一的 Open/Close（`auto_adjust=False`）。信号和 BIL 日收益用当日收盘加当日分配现金，相对前收计算总回报。不使用 `Adj Close` 或其比值推算开盘价。原持仓在除息日收盘计入分配现金，SPY 基准同样计算。夏普比率以日收益和日波动率按 252 个交易日年化。闲置现金利息计为零。
- 官方参数一次。稳健性仅在样本内运行，分别检查入场尾部阈值 0.075、0.125（默认 0.10）以及双倍手续费与滑点，合计 `PARAM_COMBOS_TRIED: 4`。各滚动窗口内的 Copula 家族选择属于固定算法。

```bash
/workspace/investment-system/strategies/.venv/bin/python strategy.py
```

## 前视自检

- 信号只读取当日收盘和之前的信息，滚动拟合排除打分日。只在滞后的开盘模拟成交，当天收盘价只用于当日结束估值和生成其后的信号。
- 使用交易所日线和除息日公司行动，没有宏观数据或财报公布滞后。除息金额在模拟除息日收盘才计入现金，当天开盘成交数量不依赖该金额。
- 旧拆股归一价格中的未来拆股比例是每个标的历史期间的共同价格单位变换。在收益比率、含截距协整回归和以同一价格单位计量的比例成交中抵消。公司行动金额与报价使用 Yahoo 同一拆股单位。
- 样本内稳健性输入截断在样本内最后交易日。脚本比较官方样本内前缀和从截断行情独立重跑的每日结果。

## 已知缺陷与局限

- 无独立非作者审查
- 固定 ETF 对为事后选取，基于现存且历史较长的基金，存在存续和选择偏差。样本外是回顾性时间划分，样本短且市场状态有限。
- Yahoo 行情和公司行动可能被修订，缓存是抓取时快照。缺乏历史版本和实际分配到账日，现金于除息日收盘入账可能早于实际可用日期。
- 使用开盘价按固定基点模拟成交，允许碎股和同开盘卖出后买入。忽略买卖报价、流动性、冲击非线性、结算和税。现金利息为零，且期末按收盘估值。
- 论文讨论了参数边缘、非线性协整、EFGM 和完整联合极大似然。本研究使用经验边缘、线性协整和有限的 Copula 家族。多头轮动保留市场方向敞口，承担行业、国家、汇率及风格风险。均值回归假设、单向协整检验和 Copula 尾部分位都可能随市场状态失效。多个窗口与基金对的检验未做多重检验校正。
