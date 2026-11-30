# 918_autonomous_sparse_mean_cvar_portfolio_op

每月从美国行业 ETF、发达市场股票、美国国债与黄金 ETF 中构建稀疏多头组合。目标函数同时控制历史情景中的尾部损失（CVaR）和预期收益偏离目标值的平方。资产数量和单只权重都有上限。

## 论文来源

Autonomous Sparse Mean-CVaR Portfolio Optimization，Yizun Lin, Yangyu Zhang, Zhao-Rong Lai, Cheng Li，2024。arXiv 版为 CC BY 4.0。[原论文](https://arxiv.org/abs/2405.08047)

论文用过去 60 个月的收益估计均值和 99% CVaR，在只做多、权重和为一的约束下控制资产数量。作者用连续尾部惩罚近似基数约束，以近端交替线性化最小化和内层不动点近端迭代求解，并用不同基数下的入选重叠度衡量自主稀疏性。第 4 节的六组月度实验来自 Kenneth R. French 数据库，五组美国样本覆盖 1971 年 7 月至 2023 年 5 月，欧洲样本覆盖 1990 年 11 月至 2023 年 5 月。作者另做了比例费用实验。[论文全文，第 3–4 节及附录](https://arxiv.org/html/2405.08047v1)

本研究用公开 ETF 日收益作为情景，每月更新。二元变量直接约束资产个数，分段线性插值逼近平方项，用 SciPy 混合整数线性规划求解。保留论文的 99% 置信水平，并按每月 21 个交易日将论文的 2% 月收益目标换算为日目标。以当期等权组合的经验 CVaR 除以等权收益目标偏差的平方，作为目标项权重。CVaR 和偏差绝对值在计算权重前均设 2.5 bps 下限。正式设定用过去 252 个交易日收益，最多 4 只 ETF，单只目标权重最多 40%。

## 开源同类实现

- 作者 ASMCVaR 复现实验包，公开仓库未声明代码许可证。阅读了 `MainFun.m`、`PALMstrategy.m` 和 `FPPAforPALM.m`，参考滚动窗口、权重漂移后计费以及基数变化时比较入选集合的设计。独立实现整数基数约束和滞后开盘成交。MATLAB 的热身分支在均值估计中纳入被评估月，本实现等历史窗口可用后才发信号。[作者仓库](https://github.com/linyizun2024/ASMCVaR) [MATLAB 复现实验](https://github.com/linyizun2024/ASMCVaR/tree/main/Codes_for_Experiments_in_Paper)
- PyPortfolioOpt 的 `EfficientCVaR`（MIT），阅读 `min_cvar` 和 `efficient_return`，参考用共同的 VaR 阈值和逐情景非负松弛变量表达经验尾部风险。该实现用连续权重并支持收益下限，本研究用二元基数约束和软性收益目标。自写求解和回测代码。[源码文档](https://pyportfolioopt.readthedocs.io/en/latest/_modules/pypfopt/efficient_frontier/efficient_cvar.html) [PyPI](https://pypi.org/project/pyportfolioopt/) [许可证](https://github.com/PyPortfolio/PyPortfolioOpt/blob/main/LICENSE)
- QuantConnect 的 Louis Szeto 示例（帖文未标明代码许可证）演示连续权重和线性收益取舍。Thomas Wiecki 的 Quantopian 笔记（CC BY 4.0）演示以平均绝对偏差构造线性规划。两项均为只读对照。本实现使用经验 CVaR、平方收益偏差和整数基数约束。[QuantConnect 示例](https://www.quantconnect.com/forum/discussion/11712/mean-cvar-portfolio-construction-model/) [Quantopian 笔记](https://notebook.community/d00d/quantNotebooks/Notebooks/quantopian_research_public/drafts/Vanderbei)

## 数据与执行

- Yahoo Finance 免费日线，经 yfinance 匿名读取图表端点，覆盖九只长期存续的美国行业 ETF、EFA、IEF、GLD，以及 SPY 和 BIL。下载区间从 2008-11-01 开始以预热，评估区间为 2010-01-04 至 2025-12-31。IS 截至 2019-12-31，OOS 从 2020 年首个交易日开始，沿用当时已经建立的头寸。SPY 为买入并持有基准，首日开盘一次性买入并收取相同的摩擦成本，分派结算后留作现金；BIL 日总回报仅用于超额 Sharpe 计量。
- 每月首个交易日开盘成交，权重只使用截至上一个交易日收盘的收益数据。按成交日开盘价计算可支配资金和份额，卖出所得可支持同次开盘买入。买卖分开收取每边 5 bps 费用和 5 bps 滑点，可支配现金保持非负。每日收盘价用于收盘估值。
- 信号和 BIL 使用 Yahoo 分红及拆股复权收盘价的相邻比率。同日快照中的后续机械复权因子对相邻历史价格相同，在收益比率中抵消。成交和日终估值采用 Yahoo 拆股口径的 Open、Close，分派按除息日前一交易日的份额计入应收，除息日起至少 90 个日历日后才释放为现金。份额采用拆股后的等价单位，普通现金分派包含基金资本利得分派。
- 重现命令为 `/workspace/investment-system/strategies/.venv/bin/python strategy.py`。原始 yfinance 返回表保存在 `data_cache/`，CSV 首行保留 UTC 抓取时间。缺失或非正价格会使程序停止。`turnover` 是每笔开盘成交名义金额除以该次成交前可支配组合价值后的区间累加，`n_trades` 以单只 ETF 的买卖方向计数。收益指标以日收益计算，年化因子为 252。

## 稳健性与前视自查

- `PARAM_COMBOS_TRIED: 5`。正式设定加四项固定的 IS 检查，分别为 3 只、5 只、97.5% CVaR 和每边 15 bps 费用加 15 bps 滑点。基数变化时额外报告 IS 信号入选集合的平均重叠。正式设定在查看结果前固定，稳健性比较截止于 IS 最后交易日。
- 权重窗口一直截止在信号日收盘，成交延后一交易日；开盘使用当时价格与可用现金，填充数量与当日收盘独立。财报与宏观发布时间不进入信号，日线价格在该交易日收盘后使用；分派按除息日记录，延后结算。拆股单位与复权口径如上。IS/OOS 按日历预先分段，各窗口只包含当时已经出现的历史数据。

## 已知缺陷与局限

- 无独立非作者审查
- ETF 池是事后固定的存续基金样本，排除了退市产品和后来新设的行业基金，存在存续偏差。回测使用基金行情，缺少逐日基金成分用于分析底层资产变化。
- OOS 是事后日历切分，包含疫情、通胀和利率制度变化，样本长度有限。SPY 是股票市场基准，而组合允许债券、黄金和海外股票，风险暴露各异。
- 历史报价、拆股、分派与复权因子来自 Yahoo 的当前快照，可能受后续修订与漏记影响。缺少逐时历史版本和独立报价交叉检查。XLF 在 2016 年的类拆股记录沿用 Yahoo 报价口径，实物分派流程未单独重建。
- 开盘成交允许碎股，使用统一费率且同次卖出时可循环用款。价差、市场冲击、部分成交、税负与实际结算时间没有建模。分派按固定保守滞后模拟现金到账，可能与实际支付日期不一致。空闲现金没有利息。
- 日线 99% CVaR 在 252 日窗口中由少数尾部情景决定。均值估计、集中配置和跨资产相关性变化均可能使目标权重不稳定。极端行情的损失可超出历史样本范围。
- ETF 数据替代论文的研究组合，频率、窗口、基数、费用处理与收益项定标均不同。未复现连续尾部近似、PALM／不动点求解、原数据、论文的对手模型及显著性检验。整数求解容差和分段线性逼近会影响选入集合，基数之间的重叠是本样本的经验量。


## 审查说明

进入仓库前的审查为作者（Codex）自审，不是独立第三方审查。审查记录见 REVIEW_codex_self.md。
