# 878_directionally_correct_views_in_portfolio

这项研究检验把可事前计算的行业趋势观点纳入收益分布后，是否能改善美股行业配置。每月用过去 252 个交易日的总回报方向构造各行业的绝对收益观点。观点幅度为同期年化波动率的 0.35 倍，符号来自累计回报，统一置信度为 0.25。

## 论文与实现

**Directionally Correct Views in Portfolio Optimization**，Ojas Kumar, Sreejit Dey, Sarvesh Ravichandran Iyer, Sandeep Juneja（2026）。arXiv v1，CC BY-NC-ND 4.0。 [论文](https://arxiv.org/abs/2610.31074)

论文将历史均值向未来真实均值移动，以衡量准确观点的潜在价值。印度 NSE 主实验使用 2006–2025 年日频收盘价齐全的股票，按 2023 年末市值筛出 20 只，以 2006–2023 年估计历史分布，以 2024–2025 年实现收益均值构造实验观点并评估结果。Markowitz 分支用最小 KL 散度重新分配历史情景概率，据此计算后验协方差，再求纯多头的最大夏普权重。论文还用多个随机种子训练端到端 LSTM，并按单向 20 个基点计入成本。作者将如何在决策时取得方向正确的观点留作后续研究。 [论文实验与附录](https://arxiv.org/html/2610.31074)

本实现以过去 252 个交易日联合收益作为等概率历史情景。先以样本均值和协方差为先验，用 Black–Litterman 更新方式将带置信度的动量观点转换为后验均值目标。再用最小 KL 散度对联合情景进行指数倾斜，使其均值匹配目标，并从同一组概率估计协方差。最后在权重非负、权重和为一的约束下最大化预期收益与波动率之比。预期均值均非正时，选择该比率最高的单一资产。配置按月滚动估计。20 个基点成本沿用论文假设，其余数值是为 ETF 实验预设的研究参数。

## 开源同类实现

- PyPortfolioOpt 的 Black–Litterman 源码，MIT。参考了绝对观点的线性更新和随资产方差缩放观点误差的约定。这里采用滚动样本均值先验，将均值交给经验分布的熵投影，再从加权情景估计风险。 [源码](https://github.com/PyPortfolio/PyPortfolioOpt/blob/main/pypfopt/black_litterman.py)
- skfolio 的 EntropyPooling 源码，BSD-3-Clause。参考了 KL 投影的对偶表达和历史情景支持集的限制。这里仅实现均匀先验下的均值等式约束，直接归一化指数概率，配合独立的滚动调仓与开盘成交模拟。 [源码](https://github.com/skfolio/skfolio/blob/main/src/skfolio/prior/_entropy_pooling.py)
- 在 arXiv、GitHub、PyPI、教程和 QuantConnect/Quantopian 风格笔记本中检索。论文专属复现包为 `none found`，使用了 `"2610.31074" github replication code`、`"Directionally Correct Views in Portfolio Optimization" Kumar Dey Iyer Juneja code`、`Black Litterman momentum sector ETF portfolio notebook QuantConnect Quantopian` 和 `entropy pooling PyPI historical scenarios` 等检索词。以上参考用于理解方法，策略代码独立编写。

## 数据与回测设定

- yfinance 提供 Yahoo Finance 的公开日频行情及分派事件。资产池固定为九只较早推出的美国行业 ETF（XLB、XLE、XLF、XLI、XLK、XLP、XLU、XLV、XLY）。基准为首日开盘买入并持有的 SPY，超额夏普使用 BIL 日总回报。每个标的的原始 yfinance 表以带下载时间的 CSV 缓存在 `data_cache/`。 [Yahoo Finance](https://finance.yahoo.com)
- 行情预热始于 2009 年，正式回测涵盖 2011-01-03 至 2025-12-31。样本内截至 2019-12-31，样本外始于 2020-01-02，样本外沿用前一日的组合状态。
- 每月首个交易日开盘调仓，默认使用上一交易日收盘时可得的指标。按成交日开盘价值计算交易规模，每侧按开盘名义成交额计收成本 20 个基点和滑点 5 个基点。调仓后现金保持非负，零碎现金不计息。SPY 基准的初始建仓采用相同摩擦。
- `auto_adjust=False` 保留 Yahoo 拆分调整后的开收盘价。不再重复调整拆分。以除息日已知的现金分派下调前收盘基数，向前计算总回报。原有仓位承担前收盘至开盘的变动，开盘调仓后的仓位只承担开盘至收盘的变动。年化按 252 个交易日，换手率为双边名义成交额占开盘前组合价值的年化比例，成交笔数按每次调仓中有实质变动的 ETF 计数。

## 稳健性与前视偏差自查

- `PARAM_COMBOS_TRIED: 7`，含一个默认组合和六个仅样本内的替代组合。置信度分别检验 0.20 和 0.30，动量窗口分别检验 231 和 273 个交易日，另检验零观点置信度与双倍摩擦。正式输出始终采用 `config.yaml` 中的默认参数。
- 信号窗口止于开盘成交日之前的滞后收盘，成交日收盘仅用于日终估值和之后的信号。行业 ETF 历史价格在收盘后使用，除息日分派金额视为开盘前已知。BIL 仅用于事后衡量超额波动与收益，策略无宏观或财报发布时间输入。
- 按各标的收益比率计算动量、协方差和组合价值变动。未来拆分对既往价格的统一比例缩放在比率中抵消，分派调整只在除息当日进入递推。默认参数事前固定，每次估计只读当时的历史窗口，敏感性和替代方案只运行至样本内结束日。

在策略目录运行以下命令。

```bash
/workspace/investment-system/strategies/.venv/bin/python strategy.py
```

## 已知缺陷与局限

- 无独立非作者审查
- 行业 ETF 名单及样本分界均在事后设定。固定存续基金有可得性偏差和幸存者偏差，行业指数的成分与行业分类随时间变动，样本外区间也属于历史留出样本。
- Yahoo 历史行情及分派数据使用下载时的快照，可能包含随后修订。数据无逐笔时点版本，分派公布时刻、特殊公司行动和真实分派到账日未单独建模。分派回报按除息日视作即时再投资，可能与可用资金的实际时点有差异。
- 开盘成交采用日线开盘、固定比例摩擦和分数份额，假设调仓能以该价格完成。模型没有成交量限制、部分成交、市场冲击、税费细分或现金利息。BIL 是有价格波动和费用的短债 ETF 代理。
- 论文的准确观点使用未来实现均值。这里的历史趋势代理没有同等信息保证，也未复现印度股票样本、事后观点插值、固定 Markowitz 配置、协方差观点理论实验或端到端 LSTM。 [论文](https://arxiv.org/abs/2610.31074)
- 短期历史均值、协方差和动量方向都可能不稳定。行业共振或趋势反转可导致集中配置和较大回撤。熵投影依赖历史联合情景，无法覆盖样本之外的尾部风险。样本内敏感性覆盖有限。


## 审查说明

进入仓库前的审查为作者（Codex）自审，不是独立第三方审查。审查记录见 REVIEW_codex_self.md。
