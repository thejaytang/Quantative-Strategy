# 1098｜绿色转型时点风险下的最优组合

研究状态为已回测，待复核。

## 论文与策略

Emma Kroell, Mogens Steffensen (2026). *Optimal portfolio choice under green transition timing risk*. CC BY 4.0。[论文](https://arxiv.org/abs/2610.33597)

论文以布朗扩散描述平时的资产收益，并用恒定强度的一次性事件描述绿色转型。事件发生时，绿色资产按假定幅度上涨，棕色资产下跌。投资者对转型时间存在模型不确定性，对扭曲后的事件强度施加相对熵惩罚。论文分别求解转型前和转型后的连续时间配置。第 6 节用两个假想资产、预设波动与相关系数和 10 年期限进行数值展示，并用 R 的 deSolve 解微分方程。论文没有历史资产样本、样本划分或微观碳排放数据要求。

本实现采用第 4.1 节式 (20)–(22) 的稳健对数效用。每月滚动估计相对 BIL 的年化扩散漂移与协方差，用 504 个交易日并将样本漂移向零收缩 50%。先求纯多头且无杠杆的转型后扩散最优组合，再从终端价值差为零开始求解标量 HJB 微分方程。每一步在相同约束下求转型前权重，保留对数跳幅、最坏情景强度和转型前后延续价值差。风险资产未占用的权重分配给 BIL。

设扩散增长项为 `g(w) = wᵀμ − ½wᵀΣw`，延续价值差 `D` 为转型后减转型前。最坏情景的强度乘数为 `θ = exp(−ε[log(1 + wᵀκ) + D])`，转型前目标为 `g(w) + λ(1 − θ)/ε`。对剩余期限积分时，`D` 的导数为转型后与转型前的最优增长项之差。

第 6 节提供情景尺度。默认每年参考跳跃强度为 0.10，假定 ICLN 跳涨 10%、XLE 跳跌 20%，规划期限为 10 年，模糊厌恶参数固定为 2。实现采用两只现成行业基金替代假想股票，并沿用数值例中转型前后扩散参数相同的设定。每月重新启动相同的规划期限。历史中没有指定转型发生日，整个回测采用转型前策略，成交收益来自实际市场数据。

## 数据与成交

- 行情仅取自 Yahoo Finance，经 yfinance 获取 ICLN（全球清洁能源）、XLE（美国传统能源行业）、BIL（美国短期国库券）与 SPY（大盘基准）的日线和公司行动。绿色和棕色标签是由 ETF 投资范围设定的情景代理。[ICLN](https://finance.yahoo.com/quote/ICLN/) · [XLE](https://finance.yahoo.com/quote/XLE/) · [BIL](https://finance.yahoo.com/quote/BIL/) · [SPY](https://finance.yahoo.com/quote/SPY/)
- 2009 年起下载前置数据。正式样本为 2012-01-03 至 2025-12-31，样本内截至 2019-12-31，样本外从 2020-01-02 连续承接样本内仓位。SPY 首个正式交易日开盘买入并持有，初次买入计入费用。各期按每年 252 个交易日年化，超额夏普基于逐日减去 BIL 同口径收益，换手为年化双边成交额除以对应开盘组合价值，成交笔数按各标的非零模拟成交统计。
- 每月首个交易日收盘形成信号。默认下一交易日开盘按当时开盘价值定额，先卖出，再将买入额限制在扣费后的可用资金内。单边交易成本 2 基点、滑点 3 基点，均按实际成交金额扣除。允许零碎份额，未投入的现金不计息，费用后现金不为负。
- 下载使用 `auto_adjust=False`。使用 Yahoo 已按拆股调整的开盘与收盘价，将除息日分派按开盘价再投资于前一收盘已持有的仓位。信号使用按同口径构造的收盘到收盘收益。执行只用开盘报价和当时有效的公司行动。CSV 保留 yfinance 返回的原始表，首行记录抓取时间。
- 运行命令为 `/workspace/investment-system/strategies/.venv/bin/python strategy.py`。在本目录执行，参数来自 `config.yaml`，行情缓存置于 `data_cache/`。默认结果由末行 `RESULTS_JSON` 输出。

## 开源同类实现

- 通过 arXiv、GitHub、PyPI、公开复制包和 QuantConnect/Quantopian 风格的研究笔记搜索本论文的作者代码与相关实现。论文原版公开代码 `none found`。检索词包括 `"2610.33597"`、`"green transition timing risk" Kroell code replication`、`robust portfolio optimization worst case scenario entropy log utility portfolio`。
- Cvxportfolio（GPL-3.0-or-later）。阅读模拟器的开盘定额、历史信息与当期收益分开传递、逐笔成本处理。这里独立实现按下一开盘定额和现金约束，并用论文的单跳对数效用决定目标权重。[模拟器](https://github.com/cvxgrp/cvxportfolio/blob/master/cvxportfolio/simulator.py) · [行情接口](https://raw.githubusercontent.com/cvxgrp/cvxportfolio/master/cvxportfolio/data/market_data.py) · [PyPI](https://pypi.org/project/cvxportfolio/)
- Riskfolio-Lib（BSD-3-Clause）。阅读 `wc_optimization` 如何显式界定最坏情景的作用范围。其不确定集作用于收益均值或协方差。本策略扭曲一次性转型的到达强度，按论文求解延续价值。[实现](https://github.com/dcajasn/Riskfolio-Lib/blob/master/riskfolio/src/Portfolio.py) · [PyPI](https://pypi.org/project/riskfolio-lib/)
- AI Quant Forge 对同一论文的研究文章（未见代码许可）展示了单股代理、离散贝尔曼近似与历史未观测跳跃这一评估限制。本实现采用 ETF，直接求解连续时间对数效用的标量方程。[文章](https://aiquantforge.com/articles/optimal-portfolio-choice-under-green-transition-timing-risk)
- QuantConnect 的 Sortino 研究笔记（未见代码许可）用滚动求解评估另一类目标函数，仅作为检索对照。这里的目标函数与成交逻辑均为独立实现。上述研究未引入第三方片段、行情、权重或回测结果。[研究笔记](https://www.quantconnect.com/research/15928/sortino-portfolio-optimization-with-alpha-streams-algorithms/p0)

## 稳健性与前视检查

- `PARAM_COMBOS_TRIED: 6`。在固定默认规格之外，5 组对照仅在样本内运行。参考强度分别改为 0.075 或 0.125，模糊厌恶分别改为 1.5 或 2.5，另将强度设为零以衡量转型项的增量作用。其余设定固定。脚本输出实际运行的样本内对照结果，官方样本外与全段使用默认规格。
- 信号窗口截止于信号日收盘，成交遵循配置的交易日滞后。改变成交日收盘价会改变收盘估值，开盘成交额、笔数和现金保持一致。截去样本外数据后，样本内目标权重与成交结果完全一致。
- 行情是唯一时序输入。除息分派按公开除息日生效，改变某日分派对较早日期的收益无影响。统一缩放单只标的的行情与分派单位，收益与开盘估值因子保持一致。实际检查了 XLE 拆股日的价格连续性，以及交易费用与开盘组合价值的勾稽关系。

## 已知缺陷与局限

- 无独立非作者审查
- 基金池是事后固定的四只存续 ETF，存在存续与代理选择偏差。成分股、指数定义和地域暴露随时间变化，两个行业基金还暴露于油价、利率、汇率和政策因素。ETF 分类没有逐期公司碳排放测量，也不能证明真实事件会产生假定方向的收益。
- 样本外切点为回顾性切分，整个价格样本早于论文发表。测试度量的是持有情景对冲的历史表现，无法据此估计转型强度或识别对冲在真实转型时的效果。
- 单次转型、常数强度、固定跳幅、布朗扩散和转型前后相同扩散参数均为模型假设。实现限制为对数效用、纯多头、固定滚动期限和月度成交，未覆盖论文的通用幂效用、可做空配置、实际转型后的切换及连续再平衡。历史漂移估计和所选收缩强度会显著影响仓位。
- 开盘价代表假定可成交价。统一基点、无税、零碎份额、简化现金结算与卖出后同开盘买入都可能低估成交摩擦，尤其在流动性紧张时。分派按除息日开盘立即再投资，忽略实际到账等待、再投资成本和税。BIL 有自身价格波动、费用与跟踪误差。
- Yahoo 日线和公司行动是当前历史快照，历史价格与分派可能被供应商更订。拆股在源报价中已处理，比例计算能抵消同一标的单位缩放，不能消除事后数据修订。
