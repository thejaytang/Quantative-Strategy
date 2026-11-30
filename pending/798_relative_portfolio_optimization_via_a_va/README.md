# 798 相对风险价值约束下的 ETF 配置

已回测。新策略，待 Gatekeeper 审查。

## 论文与策略

Relative portfolio optimization via a value at risk based constraint，Nicole Bäuerle、Tamara Göll，2025。[arXiv 摘要](https://arxiv.org/abs/2503.20340) · [论文全文](https://arxiv.org/pdf/2503.20340)

论文第 2 节 Remark 2.1 给出单投资者问题，在满足期末财富至少达到基准财富一定比例的概率约束下，最大化自身期末财富的期望对数。第 3–4 节将基准扩展为其他投资者的期末财富，并在无套利完备市场中求纳什均衡。第 5 节的数值例子采用一只模型股票和零利率债券，期限为 4 年，股票漂移率 3%、波动率 20%。论文的数值例子没有证券行情样本或实盘调仓规则。均衡的存在性和唯一性依赖参数，部分期末财富复制策略只对特定状态集合给出显式表达式。[期刊版及数据声明](https://doi.org/10.1007/s10203-025-00541-w)

本研究采用第 2 节的单投资者形式。用最近 252 个已完成交易日的复权收盘收益构建重叠的 21 日情景，模拟近一个月的期末财富。每个情景中，组合和基准均从目标权重出发，买入后持有至情景末。基准权重是 60% SPY 和 40% AGG。组合至少要在 95% 的历史情景中达到基准期末财富的 98%，并在满足约束的权重中最大化期末财富的平均对数。全量枚举三只 ETF 的 1 个百分点权重网格，仅做多且权重之和为 1，无须假定收益服从正态分布。情景模型使用成本前收益，实际回测逐笔计入费用及滑点。该离散配置将竞争者替换为固定基准，省略完备市场状态价格、连续动态复制和多人博弈。

## 开源同类实现

- PyPortfolioOpt 的 `EfficientCVaR`（MIT）。参考同一组历史收益情景下对候选组合施加风险约束的建模方式。该实现用辅助变量约束最差尾部的平均损失。本策略按期末财富低于相对门槛的次数约束经验 VaR，目标为期望对数财富。[源码](https://github.com/PyPortfolio/PyPortfolioOpt/blob/main/pypfopt/efficient_frontier/efficient_cvar.py) · [许可证](https://github.com/PyPortfolio/PyPortfolioOpt/blob/main/LICENSE) · [PyPI](https://pypi.org/project/pyportfolioopt/)
- skfolio 的 `Tracking Error` 教程（BSD-3-Clause）。参考资产与基准情景逐日对齐、按时间切分的做法。示例在跟踪误差 RMSE 约束下最小化 CVaR，并允许做空。本策略将基准纳入单边概率约束，采用仅做多的滚动优化。[教程与示例代码](https://skfolio.org/auto_examples/mean_risk/plot_10_tracking_error.html) · [许可证](https://github.com/skfolio/skfolio/blob/main/LICENSE) · [PyPI](https://pypi.org/project/skfolio/)
- 原论文配套代码或直接复现包未找到。检索了 arXiv 与期刊附件、GitHub、PyPI、QuantConnect 和 Quantopian，使用了 `"2503.20340" portfolio code notebook replication`、`"Bäuerle" "Göll" "relative portfolio optimization" code`、`benchmark relative portfolio optimization value at risk QuantConnect Quantopian`。策略及回测代码独立编写。

## 数据与回测

- 行情为 yfinance 的免费公开日线。SPY、QQQ、AGG 是固定美国上市 ETF。BIL 的总回报仅用于衡量日超额夏普。分红和资本利得分配按除息日开盘再投资，使用 Yahoo 已按拆并股统一单位的开收盘价和分配金额。一笔未来拆并股对之前价格单位的同比例变动会在收益比值中抵消。分配按除息日确认是总回报建模口径，忽略支付日与除息日之间的资金占用。[yfinance 日线接口](https://ranaroussi.github.io/yfinance/reference/yfinance.price_history.html)
- 数据自 2008-01-01 起请求，用于滚动预热。样本内为 2010-01-04 至 2018-12-31，样本外为 2019-01-02 至 2025-12-31，两段之间连续持仓。使用当前可取得的固定 ETF 历史，未重建当时可选基金池，因此仍有基金筛选和存续偏差。策略未使用现行成分名单回填历史证券。
- 每月首个交易日开盘调仓。默认信号截止于前一交易日收盘。用调仓日开盘价与此前已持有的份额估值，按扣除预计交易摩擦后的资金确定目标份额，先计卖出资金再分配买入，不允许现金为负。当天收盘只用于成交后的估值和后续信号。单边每笔名义金额收 2 bps 费用与 3 bps 滑点。60/40 基准使用相同的开盘时点和摩擦。允许零碎份额。
- 策略和基准均报告样本内、样本外及全样本。收益波动、夏普和换手按 252 个交易日年化。换手按开盘买卖名义金额之和相对调仓前组合价值计算。交易数按单个 ETF 的非零成交计算。最大回撤以相应区间开始时的组合价值为起点。BIL 当日总回报只用于事后比较。
- 在本目录运行 `/workspace/investment-system/strategies/.venv/bin/python strategy.py`。原始行情与下载时间缓存在 `data_cache/`。

## 稳健性与前视自查

- 共运行 6 组不同设定，含正式默认设定。只在样本内分别测试基准财富比例 97.5%、98.5%，约束置信水平 92.5%、97.5%，以及费用和滑点均加倍。默认参数事先固定，样本外按同一规则逐月更新历史情景。正式结果始终使用默认设定。
- 信号窗口结束于成交前的收盘。行情按交易所日期对齐，滚动情景只含当时已有的收盘记录。没有宏观数据、财报或 BIL 的事后收益进入信号。成交金额只使用当日开盘、除息日已生效的分配和前期组合。拆股已在 Yahoo 行情统一处理，代码只对除息日分配做向前收益处理。
- 敏感性计算使用物理截断至样本内末日的行情。脚本将截断行情上的正式设定结果与全期路径的样本内片段逐日比较。额外自查确认，改变成交日收盘价不影响当日开盘成交份额，按拆股比例统一缩放行情与分配金额不改变回测收益。

## 风险

21 日情景互相重叠，有效独立样本较少。经验概率约束对市场结构变化、跳空和历史中未出现的情景较敏感，允许门槛以下的损失继续扩大。相对基准的约束也可能与绝对亏损并存。对数收益估计容易集中于近期表现较好的资产，实际月度长度和开盘成交时点也与 21 日收盘情景略有差异。回测的恒定滑点与除息日再投资近似可能偏离实际执行。


## 审查说明

进入仓库前的审查为作者（Codex）自审，不是独立第三方审查。审查记录见 REVIEW_codex_self.md。
