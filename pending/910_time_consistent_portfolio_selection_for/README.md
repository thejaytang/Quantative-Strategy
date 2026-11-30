# 910_time_consistent_portfolio_selection_for

研究状态 **已回测**。新策略，待 Gatekeeper 评审。

## 思路与原论文

**Time-Consistent Portfolio Selection for Rank-Dependent Utilities in an Incomplete Market**，Jiaqin Wei, Jianming Xia, Qian Zhao，2024。预印本许可为 CC BY-NC-ND 4.0。[论文](https://arxiv.org/abs/2409.19259)

论文在常系数布朗运动市场中研究 CRRA 投资者如何在给定终期财富的秩依效用下取得确定性严格均衡。固定概率扭曲下，均衡至多一个，非零解须满足存在条件。随时间变化的扭曲可以产生多个均衡，论文以奇异非线性常微分方程的最大正解确定初值范围，再正向求解并按初始效用选取均衡。图 4.1 使用给定漂移和波动率的一资产模型及正态分位数扭曲，没有实证交易样本、行情数据或历史回测。

本策略采用论文的 CRRA 效用及生存概率的秩依加权，效用指数沿用论文数值例的 γ = −2。每月用截至信号日的 252 个同日 ETF 总收益向量构造等概率历史场景。对候选配置先计算每个场景的组合收益，再从低到高排序。设第 i 档的生存概率从 (N−i+1)/N 降到 (N−i)/N，以对应两个 Prelec 扭曲值之差对该档的效用加权。Prelec 指数 α 固定为 0.85，是 C333 离散方案中的研究设定。[Prelec，The Probability Weighting Function，1998，Econometrica 版权](https://www.jstor.org/stable/2998573)

ETF 权重大于等于零、总和为一，无杠杆。用等权、历史目标权重和窗口内效用最高的单 ETF 配置作为可行起点，运行有迭代上限的 SLSQP，并按同一窗口的秩依效用选择可行目标。每次调仓重新估计当前窗口，不跨期求解均衡路径。

## 开源同类实现

用论文题名及 `"2409.19259" code replication GitHub notebook Wei Xia Zhao portfolio`、`GitHub notebook portfolio optimization rank-dependent expected utility Prelec scenario Python cumulative prospect theory cptopt implementation alternative`、`site:pypi.org portfolio "cumulative prospect theory" OR "rank dependent utility" Python optimization` 和 `site:quantconnect.com OR site:quantopian.com "rank-dependent utility" portfolio OR "cumulative prospect theory" optimization` 检索论文链接、GitHub、PyPI、教程、复现包及笔记本。原论文的官方实现及专门复现均为 none found。以下参考均未复制代码或采用其数据、参数和回报。

- **cptopt**（Apache-2.0，见包元数据）。阅读 `utility.py` 与 `optimizer.py`，参考其对每个候选组合重新排序场景，以及用原始目标比较候选解的做法。本策略按一种生存概率扭曲和整段财富上的 CRRA 效用加权，使用 Prelec 和多起点 SLSQP。cptopt 则分开处理相对参考点的收益与损失，采用前景理论效用和不同的求解算法。[代码库](https://github.com/cvxgrp/cptopt) · [许可元数据](https://raw.githubusercontent.com/cvxgrp/cptopt/master/setup.cfg)
- **Cvxportfolio**（模拟器文件为 GPL-3.0-or-later）。阅读 `simulator.py` 中策略输入、成交、费用和后续估值的顺序。本策略以先前收盘产生目标，以次日开盘确定数量与成交，卖出后再按可用现金缩放买入，费用及滑点都在同次成交扣除。[代码库](https://github.com/cvxgrp/cvxportfolio) · [模拟器及许可声明](https://raw.githubusercontent.com/cvxgrp/cvxportfolio/master/cvxportfolio/simulator.py)

## 数据与样本

- 仅使用 Yahoo Finance 公共日频数据。通过 yfinance 取得开盘价、收盘价及现金分配事件。缓存保留原始返回表的 CSV 序列化字节，首行记录 UTC 抓取时间，重复运行优先读取同一批缓存。[Yahoo Finance](https://finance.yahoo.com) · [yfinance（Apache-2.0）](https://github.com/ranaroussi/yfinance)
- 固定研究池为 XLB、XLE、XLF、XLI、XLK、XLP、XLU、XLV、XLY 和 BIL。BIL 为组合内的短期国债 ETF，也是计算超额夏普的日总收益参照。策略无宏观数据输入。SPY 基准在起始日同一开盘按相同费率买入并持有，分配款留作现金。
- 下载从 2007-06-01 开始，2009-01-02 至 2025-12-31 为回测区间。IS 为 2009-01-02 至 2018-12-31，OOS 为 2019-01-02 至 2025-12-31。仓位跨样本边界连续，OOS 每期仍按当时已有的滚动窗口计算信号。
- `auto_adjust=False`。以 Yahoo 已按拆分统一单位的 Open 和 Close 成交及估值。信号收益为当日收盘加上当日每份现金分配后除以前一收盘再减一。现金分配归隔夜持有份额，在除息日收盘计入现金。拆分无需再次改变份额。

## 成交、成本与前视自查

- 每月首个交易日开盘执行此前第 1 个交易日收盘的目标。信号只读至该收盘的历史收益。成交数量只用成交日开盘、已有份额和当时现金。成交日收盘只参与收盘估值与后续信号。
- 成交额每边收取 5 bps 成本和 5 bps 滑点。卖出扣费后所得可用于同一开盘的买入，买单按现金同比缩放，包含两项扣减且现金不得为负。按分数份额计算，剩余现金不计息。年化换手率按买卖成交额合计相对于成交前开盘估值计算。交易数按各 ETF 成交计数。
- 收盘行情和同日除息分配最早用于该日收盘信号，分配现金不能参与同日开盘成交。无财报、经济序列或其他需另行等待发布的数据。
- 拆分前已公开价格在最新快照中可能统一缩放。同一窗口中的拆分前价格和每份分配按同一比例变化，日收益比率不变。公允价值与分数份额在一致的价格单位下计算，避免用由当日收盘推导的复权开盘价。核对了快照拆分日的价格衔接及分配记录。
- 正式规格固定。每次拟合只使用当前窗口。其他规格只在 IS 日期生成目标和模拟成交，未以 OOS 结果调整正式规格。截断至 IS 末日重新生成目标与全样本运行一致。改动首个 OOS 日的收盘及当日分配，未改变该日开盘成交量。

## 运行与稳健性

```bash
/workspace/investment-system/strategies/.venv/bin/python strategy.py
```

实际运行 `PARAM_COMBOS_TRIED: 8`，包含正式规格及七个仅在 IS 执行的单项变化。考察 210 与 294 日窗口、Prelec 指数 0.80 与 0.90、效用指数 −1 与 −3，并以 α = 1 的普通期望效用作为替代方法。各规格使用相同的交易池、执行规则和费用。正式 `RESULTS_JSON` 始终使用 `config.yaml` 的主规格。

## 已知缺陷与局限

- 无独立非作者审查
- ETF 池为事后固定的存续基金，存在可得性、存续及选择偏差。未覆盖后来推出的独立行业基金和已退市基金。指数成分、行业定义与基金历史暴露均可能改变。
- OOS 分界为回顾性设置，不能视为事先登记的前瞻检验。原论文发布时间晚于样本起点，部分 OOS 时段也位于发表之前。
- 论文的连续时间、自我博弈和确定性严格均衡没有实证对应，本策略未求奇异 ODE 或其正解族，也未复现图 4.1 的模型路径。论文没有解决随机均衡策略的存在问题。滚动调仓不提供时间一致性或严格均衡保证。
- 日情景估计用于月持有决策，隐含近期分布代表下一期的假定，未直接模拟整月收益路径。尾部权重对少数观测、极端值和市场状态变化敏感。没有单基金持仓上限，可能集中于某个行业或 BIL。排序目标在相邻场景换序处不可微，多起点 SLSQP 只给出可行的数值近似，权重可能随窗口或初值显著变化。
- Yahoo 数据是事后快照，无法重现当时的数据修订和公司行动口径。XLF 在 2016 年向份额持有人分派 XLRE，Yahoo 以拆分因子处理，本策略未单独模拟收到和处置 XLRE 份额。BIL 的短债 ETF 收益有费用和价格波动，不能等同于无风险利率。[XLF 事件申报](https://www.sec.gov/Archives/edgar/data/1064641/000119312516719418/R2.htm)
- 开盘成交、恒定成本、分数份额和卖款当场再用均为简化。未模拟实际结算、付款日、税收、流动性、冲击或部分成交。现金分配提前至除息日收盘可用，可能影响后续调仓。SPY 基准分配现金不再投入，长样本下与现金分配再投资口径有差异。


## 审查说明

进入仓库前的审查为作者（Codex）自审，不是独立第三方审查。审查记录见 REVIEW_codex_self.md。
