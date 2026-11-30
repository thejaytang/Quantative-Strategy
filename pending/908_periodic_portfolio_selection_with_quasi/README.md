# 908 周期性评估与准双曲折现组合选择

已回测，待审查。仅供研究。

## 论文与策略

**Periodic portfolio selection with quasi-hyperbolic discounting**，Yushi Hamaguchi, Alex S.L. Tse，2024，CC BY 4.0。[arXiv 预印本](https://arxiv.org/abs/2410.18240)

原论文第 2–5 节设定无限期、连续时间、完备 Black–Scholes 市场，包含一只服从几何布朗运动的风险资产和一项固定利率的货币市场工具。每个评估期末以期初组合价值的 `γ` 倍为参考点，收益效用为 `x^α`，损失效用为 `−k|x|^α`。准双曲折现给远于下一次评估的效用额外乘以 `β`。作者借助定价核和静态预算约束刻画期末收益分布，分别求解可承诺、天真和成熟三类决策者；成熟决策者对应静态平均场博弈的均衡。第 6 节用设定的漂移、波动率、利率和一年评估期做数值比较，无历史行情、实证样本或实证回测。第 7 节将福利评估留给后续研究，第 5 节也将有利投资机会下的均衡唯一性留作待证明的问题。[论文全文](https://arxiv.org/html/2410.18240v1)

本研究采用天真决策者的思路。自然季度的参考点为上一季度末收盘组合价值，回测首期从现金开始。每月重新评估 SPY 和 SHY 的纯多头、无杠杆权重。情景来自过去 1,260 个交易日的等权、同期股债连续窗口；剩余期限按每月 21 个交易日估计。情景先以原组合权重度过信号到开盘成交的间隔，再按候选权重持有至季度末。默认采用论文图 1 的 `α = 0.5`、`k = 1.25`、`γ = 1`、`β = 0.4` 和年折现率 `δ = 0.3`。季度频率、ETF、历史窗口、权重网格和成本为本研究设定。

令 `d = exp(−δ/4)`，用完整季度情景估计每个候选权重的季度总收益因子 `G`。后续季度使用指数折现，以 `A = max_w d·E[U(G−γ)]/(1−d·E[G^α])` 计算延续价值；假定未来季度的情景分布相同，季度内以固定初始权重持有，忽略往后各季度的交易成本。本季度对每个权重评估 `E[U(Y−γ)] + β·A·E[Y^α]`，其中 `Y` 包含已实现的季度损益、现有持仓过渡期情景和估算调仓成本。选取效用最大的权重，随后按月重新求解。实证方案用离散网格和经验概率替代连续复制、定价核、效用凹化和均衡求解；亏损时的仓位变化由效用与情景共同决定。

## 开源同类实现

原论文的官方或第三方直接复现 **none found**。检索了论文及作者页面、GitHub、教程、Zenodo／OSF 复现包、QuantConnect／Quantopian 和 PyPI。检索词包括 `"2410.18240" GitHub software code portfolio Hamaguchi Tse replication`、`"Periodic portfolio selection with quasi-hyperbolic discounting" code Matlab author replication Zenodo OSF`、`site:github.com portfolio optimization cumulative prospect theory Python S-shaped utility`、`site:pypi.org "prospect theory" portfolio optimization cptopt` 和 `QuantConnect Quantopian prospect theory portfolio optimization notebook`。

- **cvxgrp/cptopt**，包元数据声明 Apache-2.0。查阅示例及效用类。示例以模拟的联合收益比较多种非凸优化方法，效用类对收益排序并扭曲累计概率。本研究借鉴按联合情景评估非线性效用的思路，用等概率历史区块、二维资产的权重网格和季度延续价值，保留原论文的普通期望。独立编写代码。[项目](https://github.com/cvxgrp/cptopt) · [示例](https://raw.githubusercontent.com/cvxgrp/cptopt/master/example.py) · [效用类](https://raw.githubusercontent.com/cvxgrp/cptopt/master/cptopt/utility.py) · [包元数据](https://raw.githubusercontent.com/cvxgrp/cptopt/master/setup.cfg)
- **VFI Toolkit for MATLAB**，GPL-3.0。查阅有限期值迭代入口中的准双曲折现分支。天真决策分支区分当前策略与指数折现下的延续策略，成熟决策分支使用自身政策的延续价值。这里借鉴区分两种价值的建模方式，用同质效用下的标量固定点和逐月网格搜索，独立编写代码。[源码入口](https://github.com/vfitoolkit/VFIToolkit-matlab/blob/master/ValueFnIter/FHorz/ValueFnIter_Case1_FHorz.m) · [项目及许可证](https://github.com/vfitoolkit/VFIToolkit-matlab)

## 数据与执行

- 通过 yfinance（Apache-2.0）读取 Yahoo Finance 公开日线。SPY 和 SHY 用于配置，BIL 仅用来计算超额 Sharpe。基准为 60% SPY／40% SHY，按相同月度时点、成本和价格口径再平衡。[Yahoo Finance](https://finance.yahoo.com/) · [yfinance 项目及许可证](https://github.com/ranaroussi/yfinance)
- 行情从 2003-01-01 开始请求，用于策略热身。默认回测区间为 2010-01-04 至 2025-12-31。样本内（IS）截至 2018-12-31，样本外（OOS）从 2019-01-02 起。正式回测连续运行，OOS 承接此前持仓。
- 成交与估值使用 `auto_adjust=False` 的拆分调整 Open 和 Close。上一收盘持有的单位在除息日开盘按分配金额再投入原 ETF。现金股息和资本利得分配采用相同处理。情景和日收益沿用同一总收益口径。
- 每月首个交易日读开盘价前，以前一交易日收盘及此前的数据选权重。默认相隔一个交易日，于当日开盘成交，按开盘价格计算数量。手续费为单边 2 bps，滑点为单边 3 bps，均按买卖名义额计。模拟允许分数单位，用当次净卖出所得买入，在开盘预算中同时预留两项成本。现金余额至少为零，且按零利率计息。
- 年化指标使用 252 个交易日。Sharpe 使用组合日收益。超额 Sharpe 使用组合日收益减 BIL 日总收益后的均值和标准差。换手率为买入与卖出名义额之和相对于开盘组合价值的年化比例。每个调仓日每只 ETF 的一笔净买卖计一笔，排除除息再投资和浮点舍入量。

在本目录运行 `/workspace/investment-system/strategies/.venv/bin/python strategy.py`。首次运行将下载的原始表存入 `data_cache/`，同一数据配置复跑使用相同 CSV 与抓取时间。

## 稳健性与前视自查

- `PARAM_COMBOS_TRIED: 7`。正式配置一组，另有六组仅在 IS 运行。每次只改变一项模型设定，分别将历史窗口改为 1,008 或 1,512 日、将 `β` 改为 0.25 或 0.55。另两组分别改用指数折现（`β = 1`），以及用单边 6 bps 手续费和 9 bps 滑点。正式输出采用预设默认规格。静态基准单独列示，候选权重网格用于逐次求解。
- **信号滞后**。情景窗口止于信号日收盘。模拟中修改首个成交日的收盘价，信号权重和开盘成交数量保持一致。逐次检查了开盘数量、费用和现金守恒。
- **数据可用时间**。输入为已结束交易日的行情和已生效的分配事件；开盘只用开盘报价及当日生效的除息信息。月度和季度归属取自该交易日的公历日期。宏观数据、财报、指数成分和 BIL 收益均未参与信号。
- **拆分与分配**。情景使用同一拆分尺度的相邻价格比值，拟合与估值使用同一尺度的分配额。模拟未来拆分造成的共同历史缩放后，截点前的回测路径一致。抓取时点和调整口径随正式指标输出。
- **IS/OOS**。截断 OOS 数据后，默认规格重算的 IS 路径与完整运行逐日一致。滚动估计可在 OOS 使用当时已知的历史行情。行为参数全期固定，稳健性输入截在 IS 末。

## 已知缺陷与局限

- 无独立非作者审查
- SPY、SHY 和 BIL 是事后固定的存续基金，存在事后选择和幸存者偏差。OOS 切点也在历史期结束后设定。
- SHY 有利率久期和 ETF 跟踪风险，BIL 的总收益也只是短期无风险收益的近似。两只配置标的让组合对美股及美国短债的历史关系敏感。
- 重叠区块共享大量收益观测，有效情景数较少。等概率历史区块、同期股债联动及独立同分布的未来季度是假设，分布突变和罕见尾部事件可能欠表示。季度剩余交易日数用固定月长度估算，权重网格允许集中到单只 ETF。
- 简化成交用单一开盘价、固定费率与滑点，忽略盘口、冲击、部分成交、整手限制、交收时差和税负。分配按除息日开盘再投入，实际到账可能更晚。信号内用收盘权重估算成本，后续季度延续值采用无摩擦情景。
- Yahoo 快照按当前历史数据生成，可能包含后来的报价或分配修订。重新抓取也可能受数据可用性和供应方历史更正影响。
- 经验 ETF 模型省略了连续复制、定价核、论文的主要终值分布推导及成熟决策者的均衡求解。季度评估与月度调仓、持有至季度末的情景近似、无杠杆及费用都可能改变风险承担机制。原论文的结论来自理论和数值比较，并把福利评估留给后续研究。[论文全文](https://arxiv.org/html/2410.18240v1)


## 审查说明

进入仓库前的审查为作者（Codex）自审，不是独立第三方审查。审查记录见 REVIEW_codex_self.md。
