# 966 · 稳健回收平均风险价值（RecAV@R）

研究策略，已回测，待审查。每月以过去的股票和债券 ETF 联合收益为情景，重新估计多头权重。优化同时约束不同负债回收比例对应的尾部平均损失，并允许对历史情景的概率重新分配，以检验对经验分布估计误差的敏感度。

## 论文与实现

*Robust portfolio selection under Recovery Average Value at Risk*，Cosimo Munari, Justin Plückebaum, Stefan Weber，2023。[arXiv:2303.01167](https://arxiv.org/abs/2303.01167) · [arXiv 非独占分发许可](https://arxiv.org/licenses/nonexclusive-distrib/1.0/)

原文第 2–4 节定义回收风险、均值约束及混合与盒状分布不确定性。第 5.1 节用两状态例子比较 AVaR 与 RecAV@R。第 5.2 节用正态与 Student-t 收益边际分布、Student-t copula、固定负债和 50,000 个模拟情景计算有效前沿。论文没有历史市场样本期。

本实现保留第 4.2 节和第 5.2 节的两个要素。目标是最小化不同回收档位中最大的最坏情景 AVaR，收益约束使用同一概率盒中的最坏期望。用截至月末的 252 个交易日收益作为联合情景，基准概率为每个情景 `1/n`，允许各自在 `[(1−δ)/n, (1+δ)/n]` 内变动，且总和保持为 1。默认 `δ=0.30`。回收档位为 90% 和 100%，对应最差 2.5% 和 5% 的尾部概率质量。情景负债取资金的 2% 加历史当日已知的 DTB3 日融资成本代理，仅进入优化。

在配置的尾部质量下，可同时把所有入尾情景的概率提高到上限，并由尾部之外的情景补足概率总和。因此最坏 AVaR 等价于等概率样本上将尾部质量缩至原值的 `1/(1+δ)` 倍，仍按实际尾部质量做分数加权。最坏期望等于样本均值减去 `δ` 乘以相对中位数的平均绝对偏差。两者都写成线性约束，由 SciPy HiGHS 求解。滚动收益下限取窗口的平均日融资成本与等权组合最坏期望收益中的较低值，使等权组合始终可行。权重合计为 1，单项上限为 50%。这些 ETF、期限、回收尾部质量、负债与收益目标是研究设定。

## 开源同类实现

检索了论文的 arXiv 和期刊页面、作者与论文标题、GitHub、PyPI、教程和 QuantConnect/Quantopian 风格笔记本。原文的公开复现包或 RecAV@R 实现为 `none found`。检索词包括 `"2303.01167" GitHub notebook replication code`、`"Recovery Average Value at Risk" GitHub Python`、`"RecAV@R" portfolio QuantConnect Quantopian notebook` 和 `CVaR portfolio optimization PyPortfolioOpt Riskfolio-Lib PyPI`。

- PyPortfolioOpt `EfficientCVaR`（MIT）。阅读了 `efficient_return` 中用辅助变量线性化尾部损失及约束期望收益的写法。本实现改用多个回收档位、对称概率盒和最坏期望下限，并单独编写月度回测。[源码](https://pyportfolioopt.readthedocs.io/en/latest/_modules/pypfopt/efficient_frontier/efficient_cvar.html) · [PyPI](https://pypi.org/project/pyportfolioopt/) · [许可](https://github.com/PyPortfolio/PyPortfolioOpt/blob/main/LICENSE)
- Riskfolio-Lib `Portfolio`（BSD-3-Clause）。对照了历史情景的 CVaR 约束和尾概率约定。本实现使用不同回收门槛下的最坏尾部损失，以及针对盒状概率约束的线性规划。[源码](https://riskfolio-lib.readthedocs.io/en/latest/_modules/Portfolio.html) · [PyPI](https://pypi.org/project/riskfolio-lib/) · [许可](https://github.com/dcajasn/Riskfolio-Lib/blob/master/LICENSE.txt)
- QuantConnect 的 Mean CVaR Portfolio Construction Model（未找到帖子附件的代码许可）。检索时阅读了公开说明，未引入该站的数据、代码或回报数字。[论坛帖](https://www.quantconnect.com/forum/discussion/11712/mean-cvar-portfolio-construction-model/)

策略的优化与撮合代码均为独立编写。

## 数据、执行与样本

- 资产池为 SPY、IWM、EFA、EEM、BND、TLT、LQD。Yahoo Finance 日线与公司行动通过 yfinance 获取，涵盖开盘价、收盘价、分红和资本利得分配。BIL 日总回报用于超额 Sharpe。FRED 的 `DTB3` 为三个月国库券二级市场贴现率，从观察日延后七个自然日才可用，按最近可用值向前延续。非负年贴现率以 252 个交易日近似换算为日成本。[yfinance 许可（Apache-2.0）](https://github.com/ranaroussi/yfinance/blob/main/LICENSE.txt) · [Yahoo 拆股约定](https://help.yahoo.com/kb/SLN28256.html) · [FRED DTB3](https://fred.stlouisfed.org/series/DTB3)
- 原始数据从 2010-01-01 起用于预热。回测从 2012-01-03 至 2025-12-31。样本内截至 2019-12-31，样本外从 2020 年首个交易日起。样本外沿用同一组配置，模型按当时可见窗口滚动求解，持仓连续跨过分界。
- 月末交易日收盘后形成权重，下一交易日开盘调整。按开盘价格估值并为手续费和滑点预留现金，再确定各资产的模拟调整量。单边手续费为 2 bps，滑点为 3 bps，均按买卖的美元名义金额计。剩余现金按零息处理，禁止融资和卖空。
- 价格使用 yfinance `auto_adjust=False` 的拆股统一口径 OHLC。分红与资本利得分配按除息日开盘再投资，建立自起点向前累积的模拟总回报单位。开盘调整数量只用当时的开盘价和截至当时的分配信息，收盘价用于估值和收盘后的信号。
- 基准为 60% SPY 与 40% BND，按同一开盘时点、手续费和滑点恢复固定权重。换手率为买入加卖出的名义金额除以成交前开盘组合价值并年化。每个有非零调整的 ETF 计一笔模拟成交，忽略浮点尘埃。
- 在本目录运行 `/workspace/investment-system/strategies/.venv/bin/python strategy.py`。`data_cache/` 保存 yfinance 未经筛选的表格 CSV 和 FRED 原始响应 CSV，两者都在数据前附加 UTC 获取时间。程序输出样本内、样本外及全区间统计，最后一行是 `RESULTS_JSON`，其中 `benchmark` 为基准的全区间统计。

## 稳健性与前视自查

- `PARAM_COMBOS_TRIED: 7`。包括一组固定主规格与六组仅在样本内运行的对照。分别使用 210 和 294 个交易日、0.20 和 0.40 的概率盒宽度、手续费与滑点各 10 bps，以及仅保留 100% 回收档位的 AVaR。基准为预先定义的比较组合。所有对照沿用相同的数据可用规则，主规格基于配置中的固定取值。
- 信号滞后。滚动窗口截止到发出信号的月末收盘，成交发生在至少一个交易日之后。成交规模和现金校验只用成交日开盘估值。
- 数据可用性。ETF 收益到收盘后使用，DTB3 先按观察时间加发布缓冲再按日期向前延续，缺失值不向历史回填。
- 拆股与复权。开盘和收盘使用同一拆股单位。未来分红和资本利得分配不进入过去的累计因子。拆股对同一资产的历史单位缩放在相邻收益比值和美元头寸中抵消。
- 样本分离。稳健性循环仅接收截至 2019 年末的输入。全区间主规格使用每次信号发生时已知的历史窗口，样本外结果不参与参数选择。
- 将输入截断至样本内终点重算，结果与全区间运行的样本内权重和每日路径一致。另用改动成交日收盘、改变拆股计量单位和模拟利率发布日期的用例检查时序。

## 已知缺陷与局限

- 无独立非作者审查
- 固定 ETF 池为事后选择，资产均在数据获取时继续存在。排除退市或合并基金可能引入幸存者偏差。样本内外分界也为事后设定，样本外仍是回顾性检验。
- 历史行情和行动数据可被 Yahoo 修订。FRED 使用获取时的历史序列，七日缓冲无法消除更晚的数据修订与异常发布延迟。DTB3 的折现率换算仅是融资代理，BIL 回报也受基金费用、利率和价差影响。
- 开盘模拟允许碎股与按给定价差同时成交，忽略盘口、流动性容量、市场冲击、结算延迟和税费。分配除息即再投资，忽略实际支付日期差异和再投资成本。融资代理只进入目标与约束，投资组合没有真实负债现金流。
- 历史情景数量有限，较窄尾部由少量观测决定。概率盒保留原有情景集合，无法生成样本中未曾发生的冲击；集中度上限和自适应收益目标也可能使权重在环境切换时突变。优化器使用每日历史收益衡量风险，实际权重按月更新。
- 原文的混合分布不确定性、参数化 copula 模拟、连续回收水平、有效前沿扫描和偿付资本分析未在 ETF 回测中复现。[论文](https://arxiv.org/abs/2303.01167)


## 审查说明

进入仓库前的审查为作者（Codex）自审，不是独立第三方审查。审查记录见 REVIEW_codex_self.md。
