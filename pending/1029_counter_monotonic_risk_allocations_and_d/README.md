# 1029_ counter_monotonic_risk_allocations_and_d

C455 研究策略。每月在美国股票 ETF SPY 和短期美国国债 ETF SHV 之间配置。股票相对收益的经验分布经概率失真后决定股票敞口，股票与国债的联合尾部损失限制敞口上限。

## 论文与改编

**Counter-monotonic risk allocations and distortion risk measures**，Mario Ghossoub, Qinghua Ren, Ruodu Wang，2024。预印本采用 arXiv 永久非独占分发许可。[论文](https://arxiv.org/abs/2407.16099) · [全文](https://arxiv.org/html/2407.16099) · [许可](https://arxiv.org/licenses/nonexclusive-distrib/1.0/)

论文第 2 节将失真风险度量定义为基于生存概率的 Choquet 积分。第 4–5 节比较同单调、反单调和无约束的风险分担。对符合符号约束的总风险，在有独立均匀随机化变量及共同凸失真函数时，随机划分状态可给出风险寻求参与者的最优分担。第 6 节命题 4 把最优失真估值与凸成本的边际量联系起来。例 4、例 5 分别用幂失真与 Wang 变换分析服从均匀分布的非负收益；附录 A 给出了参与者数量效应随失真函数而改变的例子。论文数值例子采用理论分布，没有市场数据、历史样本或成交模型。

- 每月用过去 252 个交易日 SPY 与 SHV 的同步收盘总回报，计算日收益差 $x=r_{SPY}-r_{SHV}$。借用论文例 4 的 $h(p)=1-(1-p)^\alpha$，对收益使用对偶失真 $g(p)=p^\alpha$。将日收益差由小到大排序后，以相邻生存概率的失真差分加权。默认 $\alpha=1.015$，较差分位取得略大的权重，$\alpha=1$ 对应算术均值。
- 令 $s$ 为上述失真均值乘以 252。以 1 个百分点为步长搜索股票权重 $w\in[0,1]$，最大化 $ws-0.50(w-0.50)^2/2$。50% 的中性股票权重和二次惩罚系数为固定研究假设。SHV 的目标权重为 $1-w$，组合为纯多头。
- 对每档权重以同日 SPY 和 SHV 收益构成组合情景。日 5% ES 是最差 5% 概率质量内的平均组合损失，边界情景按概率份额纳入。默认限额为 2%。如果没有一档权重满足限额，则采用经验 ES 最小的一档。
- 本研究把论文的概率失真和二次配置思路用于滚动的有符号 ETF 相对收益。ES 约束与中性权重是本研究的设定。原论文中的多参与者、收益状态随机划分、反单调帕累托分担与相应的精确 Yaari 对偶效用解均未复现。

## 开源同类实现

- 论文作者代码及专用复现包为 `none found`。查阅了 arXiv 正文、代码资料区和搜索结果，覆盖 GitHub、PyPI、QuantConnect 和 Quantopian 风格的教程或笔记本。检索词包括 `"2407.16099" code reproduction GitHub`、`"Counter-monotonic risk allocations and distortion risk measures" replication code`、`empirical spectral distortion risk measure portfolio sorted scenarios`、`site:quantconnect.com OR site:quantopian.com expected shortfall portfolio optimization notebook CVaR`。
- **Riskfolio-Lib，BSD-3-Clause。** 阅读 `owa_cvar` 与 `owa_wcvar`，参考了有序情景加权和尾部边界情景的分数权重。此处直接取失真函数在概率区间上的差分，并把组合 ES 作为配置约束。未采用该库的权重计算代码或通用优化器。[源码](https://raw.githubusercontent.com/dcajasn/Riskfolio-Lib/master/riskfolio/src/OwaWeights.py) · [许可](https://raw.githubusercontent.com/dcajasn/Riskfolio-Lib/master/LICENSE.txt) · [PyPI](https://pypi.org/project/riskfolio-lib/)
- **skfolio，BSD-3-Clause。** 阅读经验 `value_at_risk`、`cvar` 和滚动回测文档，参考了尾部度量对离散概率的处理以及再平衡之间的仓位漂移。此处自行计算幂失真目标及 ES 限额，并逐日模拟开盘按资金约束成交。未采用其数据、交叉验证框架或源码。[度量源码](https://raw.githubusercontent.com/skfolio/skfolio/main/src/skfolio/measures/_measures.py) · [回测教程](https://skfolio.org/user_guide/backtesting_and_evaluation.html) · [许可](https://raw.githubusercontent.com/skfolio/skfolio/main/LICENSE) · [PyPI](https://pypi.org/project/skfolio/)

## 数据与回测口径

- 通过 yfinance 获取 Yahoo Finance 免费日线及公司行动。SPY 和 SHV 用于信号、仿真与基准，BIL 仅用于超额夏普。数据自 2007-07-02 起，较早部分为预热。原始表按下载时的列和行顺序写入 `data_cache/` 下的 CSV，首行记录 UTC 下载时间。yfinance 项目许可证为 Apache-2.0。[Yahoo Finance](https://finance.yahoo.com/) · [价格口径](https://ranaroussi.github.io/yfinance/advanced/price_adjustment.html) · [yfinance 许可](https://github.com/ranaroussi/yfinance/blob/main/LICENSE.txt)
- 样本内为 2009-01-02 至 2018-12-31，样本外为 2019-01-02 至 2025-12-31，全期连续运行，样本外承接样本内末仓位。基准每月按相同流程恢复至 50% SPY、50% SHV。
- 每月首个交易日开盘成交。默认信号滞后 1 个交易日，滚动窗口止于前一交易日收盘。以该次开盘的合成总回报价格估值并定量，先卖出，再按可用现金同比例缩减买入。成交从初始现金起算，允许碎份额，闲置现金利率取零。
- 单边费用 5 bp，滑点 5 bp，均按成交名义金额计入。换手率为买卖名义金额之和除以成交前开盘组合价值，按年化报告。`n_trades` 按有成交的 ETF 腿计数。
- 使用 Yahoo 已作拆股调整的开、收盘价，按除息日开盘再投资现金分配和资本利得分配，向前构造总回报序列。超额夏普从组合日收益中扣除 BIL 日总回报，首日按开盘至收盘，其余按收盘至收盘。年化采用 252 个交易日。

运行命令

```bash
/workspace/investment-system/strategies/.venv/bin/python strategy.py
```

## 稳健性检查与前视自查

- `PARAM_COMBOS_TRIED: 6`。默认配置运行全期。其余五组只运行样本内，逐项改变幂指数至 1.000 或 1.030、日 ES 限额至 1.5% 或 2.5%，以及同时将费用和滑点加倍。默认配置固定，基准不计作策略参数试验。
- 信号滞后。决策窗口排除成交日，开盘规模计算只使用开盘估值和当时可用的模拟资金。成交日收盘价只参与当日收盘估值和后续信号。
- 数据可得时间。开盘和收盘价格按对应时点使用。模拟将分配金额视作除息开盘时已知，供应商历史表未提供原始公告时间。策略信号没有宏观发布序列，BIL 只参与事后统计。
- 拆股及复权。沿用 Yahoo 拆股调整，以除息开盘和当日分配向前累计，收益与规模比例对历史价格单位的统一缩放不敏感。未使用 Yahoo 事后后复权的 `Adj Close` 水平。
- 样本分隔。稳健性计算仅接收截至 2018-12-31 的数据，各次后续月度信号仅使用自己的历史窗口。没有全样本拟合，也没有用样本外结果来决定默认参数。
- 自查以成交日及其后的收盘价扰动检验信号和开盘成交，以截断至样本内末日的数据复算样本内路径，并检查价格单位缩放和各次成交的现金约束。

## 已知缺陷与局限

- 无独立非作者审查
- SPY、SHV 和 BIL 是事后选定且延续至今的少数基金，存在存续与工具选择偏差。IS/OOS 切分是历史回顾，两段数据也早于或跨越预印本的发布时间。样本外指时间切分，不能等同于论文发布后的前瞻检验。
- 基于公开历史回填数据，无法逐日核对当时所见报价、分配记录和供应商后续修订。除息日开盘再投资近似忽略实际到账日、税和再投资费用。
- 模拟按可分割份额及确定的开盘价成交，忽略开盘竞价排队、部分成交和随规模变化的冲击。费用与滑点均为固定估计。
- 经验分布依赖过去一年的有限情景，5% 尾部仅涵盖少量观测，行业集中度、市场制度转换和股债同跌可能使实际损失超过估计限额。SHV 与 BIL 均有基金费用、利率波动及跟踪误差。
- 原论文的独立随机化、财富分配、参与者数量效应、Wang 变换和逆 S 型失真未纳入。经验 ES 约束、二次惩罚的中性权重和离散权重网格均属本实现的建模选择。
