# 750_single_period_portfolio_selection_via_in

已回测，待 Gatekeeper 审查。本项目用于研究。

## 策略与论文

原论文为 *Single-Period Portfolio Selection via Information Projection*，Bo-Yu Yang、Michael Gastpar，2026。[arXiv](https://arxiv.org/abs/2605.03184) · [v2 全文及附录](https://arxiv.org/html/2605.03184v2)

论文定理 2 将有限状态下的常数相对风险厌恶（CRRA）效用最大化写成 Rényi 信息投影，Rényi 阶数就是风险厌恶系数。定理 3 的 Blahut–Arimoto 式方法交替更新辅助状态概率与组合权重。论文以 100 个合成状态和 50 个合成资产比较迭代误差，状态概率来自 Dirichlet 分布。其数值研究考察的风险厌恶系数为 0.5、1 和 1.5。论文将收益分布估计留给应用者，并指出风险厌恶系数大于 1 时变分问题为极小极大问题，局部收敛分析依赖内点条件。

每月用最近 252 个交易日的收盘到收盘总回报作为等概率联合状态，并保留同一天各资产的相关变动。若状态回报向量为 \(R_j\)，则组合毛回报为 \(q_j=1+R_j^\top w\)。先按 \(r_j\propto p_j q_j^{1-\rho}\) 更新状态权重，再在纯多头、权重和为一的约束下最小化 \(-\sum_j r_j\log q_j\)。默认采用论文实验中的 \(\rho=0.50\)，并用原 CRRA 目标的一阶最优性差距检查收敛。固定状态概率后的组合子问题用 SLSQP 求解。实现直接使用论文第 IV 节的毛回报与辅助概率更新，省略显式对称扩展与附录中的指数梯度和 Armijo 步长搜索。月度调仓与滚动经验分布是本研究对单期模型的应用。

## 开源同类实现

- 查阅作者出版页及论文全文，并搜索 `"2605.03184" github implementation code`、`"Blahut-Arimoto" "information projection" portfolio CRRA Python` 和 `QuantConnect Quantopian maximum CRRA portfolio optimization Kelly Cover algorithm`。原论文配套代码和可直接复现论文的相关平台笔记本均未找到。[作者出版页](https://yang-bo-yu.github.io/publications/pub.html)
- `universal-portfolios` 的 BCRP 以价格相对值直接做对数收益优化，并把输入整段的事后最优权重用于静态基准。其对数目标对应论文 \(\rho=1\) 的特例。本策略借鉴价格相对值表示，每次仅向求解器提供信号日前可用的窗口（含信号日收盘），并在状态概率与组合权重之间交替求解。许可为 Feedback MIT License，未复制源码。[BCRP](https://github.com/Marigold/universal-portfolios/blob/master/universal/algos/bcrp.py) · [优化例程](https://github.com/Marigold/universal-portfolios/blob/master/universal/tools.py) · [PyPI](https://pypi.org/project/universal-portfolios/)
- `azapy` 的 `KellyEngine` 用经验收益估计对数效用，提供精确非线性、指数锥和二阶近似三种求解路径。借鉴其基于历史收益场景约束多资产权重的建模方式。本策略使用日频联合场景和论文的 CRRA 状态倾斜；优化约束为纯多头且全额配置，并单独模拟次日开盘成交。许可为 GPL-3.0，未复制源码。[KellyEngine](https://github.com/Mircea-MMXXI/azapy/blob/main/azapy/Engines/KellyEngine.py) · [PyPI](https://pypi.org/project/azapy/)

## 数据与回测设定

- 资产池为 SPY（美国股票）、EFA（发达市场非美股票）、IEF（中期美国国债）、GLD（黄金）。基准为同一资产池月度等权，采用相同成交时点与费率。BIL 日度总回报仅用于超额 Sharpe。数据来自 yfinance 的公开日线和分配记录，快照及原始获取时间保存在 `data_cache/`。[yfinance 下载参数](https://ranaroussi.github.io/yfinance/reference/api/yfinance.download.html)
- 数据自 2007-07-02 起用于预热，回测从 2010-01-04 至 2025-12-31。样本内截至 2018-12-31，样本外自 2019-01-02 起。分界处延续原组合。样本外是按时间切分的历史模拟，早于论文发表。
- 月末最后一个交易日收盘后确定目标权重，下一交易日开盘按当时价格计算份额并模拟成交。单边每笔按成交额计 2 bp 费用加 3 bp 滑点，开盘已有头寸和可用现金共同提供资金，成交前扣足两项成本。模型允许小数份额。
- `auto_adjust=False` 读取 Yahoo 拆股归一的开收盘及分配金额。用相邻价格和除息日分配向前连乘构造总回报，假设现金分红与资本利得分配在除息日开盘按该开盘价再投资。开盘标记只依赖上一个收盘标记、当日开盘及当日除息额。该分析单位近似实际再投资，忽略付款到账限制、税费和结算周期。成交日收盘仅用于当天收盘估值以及之后的信号。[Yahoo 复权说明](https://help.yahoo.com/kb/SLN28256.html)
- 年化采用 252 个交易日。换手率为买卖成交额绝对值之和除以成交前组合价值，再年化。交易数按成交金额超过数值容差的标的变动计数。

## 稳健性与前视自查

- `PARAM_COMBOS_TRIED: 4`。使用固定默认组合进行正式回测。稳健性区块仅在样本内考察 \(\rho=0.25\)、\(\rho=0.75\)，并将手续费和滑点同时加倍。未用样本外表现选择参数。
- 信号滞后。每个目标用截至信号日收盘的 252 个收益状态，成交至少晚一个交易日。开盘份额及成本只使用开盘可用信息。
- 数据可用时间。ETF 收盘价按收盘后可用处理，现金分配按除息日开盘可用处理；策略不读取存在发布日期或修订滞后的宏观及财报字段。
- 拆股与复权。历史拆股归一单位在价格比例中抵消，程序检查拆股日异常跳变。分配只从对应除息日开始影响总回报路径。
- 样本隔离。稳健性只估计和模拟样本内目标。正式规格事先固定，样本外只用每个信号时点以前的滚动数据更新分布。

## 风险

ETF 池是事后固定的存续品种，存在选择和幸存者偏差。低风险厌恶系数和经验收益均值可能产生高度集中的权重。滚动经验分布可能遗漏尾部事件，对结构变化及估计误差敏感。日收益状态用来决定月度持仓，存在时域错配。开盘报价及固定滑点只能近似实际成交，Yahoo 历史价格和分配也可能修订。

## 运行

```bash
/workspace/investment-system/strategies/.venv/bin/python strategy.py
```

运行会打印数据获取时间、价格调整口径、稳健性结果、正式分段指标与基准，最后一行为 `RESULTS_JSON`。


## 审查说明

进入仓库前的审查为作者（Codex）自审，不是独立第三方审查。审查记录见 REVIEW_codex_self.md。
