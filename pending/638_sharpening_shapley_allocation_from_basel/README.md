# 638 · 沙普利尾部风险配置

**研究状态：已回测，待 Gatekeeper 审查。**

## 论文与策略

Sharpening Shapley Allocation: from Basel 2.5 to FRTB，Marco Scaringi、Marco Bianchetti，2025。阅读版本为 2025 年 12 月 24 日修订的 v3。 [arXiv 论文](https://arxiv.org/abs/2511.12391)

论文第 2.3.4 节用各个子组合的边际风险变化分摊组合总风险。第 2.4 节讨论负贡献的处理，第 2.5 节讨论多层级归因。第 3 节比较精确枚举和配对反向排列的蒙特卡洛估计，第 4 节用高斯样本检验包括 ES 在内的风险度量。第 5 节及附录以一家银行的内部交易簿作案例。Basel 2.5 部分使用最近与压力期各 250 条历史风险因子观测，归因对象是 1% VaR 加压力 VaR。复杂的增量风险资本（IRC）因计算负担被剔除。FRTB 部分用同一交易簿中的股票头寸，范围限于标准法的股票 Delta 敏感度。附录给出了风险和相关性汇总，研究所需的逐笔头寸、原始情景和完整样本日历未随文发布。 [论文第 2–5 节与附录](https://arxiv.org/pdf/2511.12391)

C223 将风险归因改为跨资产 ETF 的月度配置。每个月用截至上月末的 252 个日收益，按全组合等权基准构造所有子组合的损失。子组合保留成员在全组合中的固定权重，缺席仓位视为零，因此子组合损益在相同日情景下可以相加。对每个子组合计算 97.5% 历史期望损失（ES，也称 CVaR），边界日按剩余尾部概率加权。精确枚举全部 256 个子集，按论文公式对风险边际增量加权。原始有符号贡献之和等于全组合 ES。

策略借鉴论文的 Shapley Maximum Proportional 思路，将负贡献截为零，再把正贡献归一为风险份额。取倒数前，将每个份额的下限设为等份风险预算的一半。归一化倒数得到只做多的 ETF 权重。若所有贡献均非正，则使用等权。倒数配置是风险预算启发式，配置后的边际风险贡献可能相差很大。实证范围为单层 ETF 资产配置，用历史 ES 取代监管资本公式。银行交易簿、层级分摊和监管压力资本估计均省略。

## 开源同类实现

- Double Quant（GPL-3.0）。读了 `ExpectedShortfallValueFunction`、`BinaryEnumerationCalculator` 和尾部计算。该实现将子集成员收益取均值，再按经验分位数筛选尾部。这里沿用公开的博弈概念并独立实现代码，按论文固定成员权重，按概率质量处理分位边界，并将归因转换成逐月滞后配置。 [GitHub](https://github.com/11D-Beyonder/double-quant) · [风险归因说明](https://github.com/11D-Beyonder/double-quant/blob/main/docs/application/risk.md) · [PyPI](https://pypi.org/project/double-quant/)
- Princeton University `shapley_allocations`。读了 `find_simulation_tail`、`calc_shapley_value` 和 `calc_shapley_var`。它对电力情景先抽取全体参与者的共同尾部，再计算情景归因。这里也保留同一日期的跨资产依赖，但对每个固定权重子集单独确定损失尾部。仓库未见明确许可证，仅参考思路。 [研究代码](https://github.com/PrincetonUniversity/shapley_allocations/blob/main/shapley_allocations/shapley/shapley.py)
- QuantConnect 的研究教程用蒙特卡洛估计 ES。这里直接对已发生的 ETF 日收益估计经验 ES，再计算精确 Shapley 值。Riskfolio-Lib 与 skfolio 提供 CVaR 风险预算或层级配置，其风险预算与本策略的离散子集归因不同。仅参考方法说明。 [QuantConnect 教程](https://www.quantconnect.com/docs/v2/research-environment/indicators/custom-indicators) · [Riskfolio-Lib](https://pypi.org/project/riskfolio-lib/) · [skfolio 文档](https://github.com/skfolio/skfolio/blob/main/docs/user_guide/optimization.rst)
- 论文作者的公开代码或复现包未找到。检索了 arXiv 资料页、GitHub、PyPI、QuantConnect 和 Quantopian，检索词包含 `2511.12391 replication GitHub`、`Sharpening Shapley Allocation Scaringi Bianchetti code` 和 `Shapley expected shortfall CVaR portfolio risk attribution`。

## 数据与成交

- 免费 yfinance 日线。SPY、EFA、EEM 覆盖美国、发达市场和新兴市场股票，IEF、TLT 覆盖美国国债，GLD 代表黄金，DBC 代表广义商品，VNQ 代表美国房地产。BIL 的复权日收益用作超额 Sharpe 的现金代理。基准为同一资产池、同一开盘日程和摩擦下的月度等权组合。
- 数据从 2008-01-02 开始预热。回测区间为 2010-01-04 至 2025-12-31，2018 年最后一个交易日为 IS 的最后一天，2019 年第一个交易日进入 OOS。持仓和历史窗口跨过分界日连续滚动，历史 OOS 指时间切分的回放。
- 以每月第一个交易日的前一交易日收盘确定目标。默认滞后一交易日，在新月份首个交易日开盘按开盘价计算名义金额，先卖再买，并按可用现金缩减买入。每边成本 3 个基点，另按开盘价计 5 个基点的不利滑点。允许碎股，现金不计息。
- 使用 `yfinance auto_adjust=True` 的分红与拆股复权开盘和收盘价。信号只读已结束日的收盘收益率。模拟先用上一收盘到当日开盘的比例计算已有头寸开盘市值，成交后再按当日开盘至收盘的比例估值。未来复权因子对较早的同一 ETF 价格成比例缩放，因而在这些比值中抵消。分红按数据源的总回报口径隐含再投资。研究未用宏观发布、财报或事后修订的基本面数据。 [yfinance 参数](https://ranaroussi.github.io/yfinance/reference/api/yfinance.download.html) · [Yahoo Finance 复权规则](https://help.yahoo.com/kb/SLN28256.html)
- 年化换手按每期买卖成交额之和除以成交前组合价值，包含建仓。超额 Sharpe 由策略与 BIL 的逐日收益差计算。交易次数按实际模拟成交的 ETF 买卖方向累计。

## 稳健性与风险

共 6 组参数配置，含 1 组默认全区间回测以及 5 组仅在 IS 运行的稳健性检查。窗口分别改为 210 日和 294 日，置信度分别改为 97% 和 98%，另将成本与滑点同时翻倍。默认参数按候选设计及预设规则固定。每个稳健性检查单独修改指定参数。

前视自查覆盖四项。信号窗口结束于下单前的收盘，扰动首个成交日的收盘价时，开盘模拟成交量保持相同。输入仅为当时已结束的交易日和执行时的开盘报价，无宏观或财务数据发布时点。对较早的开盘与收盘序列施加相同的逐资产复权比例，较早区间的收益和换手保持一致。单独截取 IS 数据重跑默认参数，逐日结果与正式路径的 IS 部分完全一致。

252 日窗口的 2.5% 尾部只有约六个完整日的概率质量，极端收益与相关性变化可显著影响估计。风险份额下限限制倒数权重的集中度，但仍可能产生长久期国债或黄金集中。ETF 存续及资产池的事后选择可能造成幸存者偏差，固定资产池未包含关闭的产品。开盘跳空、买卖价差、冲击成本、税费和复权修订也可能改变结果。

从本目录运行 `/workspace/investment-system/strategies/.venv/bin/python strategy.py`。首次下载与缓存均使用公开 yfinance 价格，缓存保存在 `data_cache/`。


## 审查说明

进入仓库前的审查为作者（Codex）自审，不是独立第三方审查。审查记录见 REVIEW_codex_self.md。
