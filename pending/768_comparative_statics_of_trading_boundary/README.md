# 768 · 有限期限下的交易边界比较静态

仅供研究。状态为已回测，待审。

## 论文与策略

**Comparative Statics of Trading Boundary in Finite Horizon Portfolio Selection with Proportional Transaction Costs**，Jintao Li, Shuaijie Qian，2024。 [arXiv](https://arxiv.org/abs/2412.13669)

论文设定一只服从几何布朗运动的股票和一项恒定利率的无风险资产，买卖均承担比例成本，到期效用以扣除卖出费用的财富计算。作者用财富齐次性把连续时间问题化为债券对股票金额比率上的双障碍 HJB 问题。两条边界界定买入、卖出和不交易区间。按买卖成本分别调整后的边界随成本单调移动。在无杠杆的情形，原始区间也随成本扩张。原始边界在杠杆情形，尤其是临近到期时，可能表现不同。初版第 3 节和修订版第 4 节采用给定漂移率、波动率、利率及两年期限画出边界。论文没有历史市场样本。比较原理覆盖对数效用和无消费的 CRRA 设置，带消费的一般幂效用比较原理仍是开放问题。 [2024 年初版全文](https://arxiv.org/html/2412.13669v1) · [修订版全文](https://arxiv.org/html/2412.13669v2)

本策略检验带比例摩擦的有限期配置在 SPY 和现金代理上的历史表现。保留论文无消费的 CRRA 目标、到期清算成本和越界后回到边界的机制。将债券对股票金额比换成 SPY 市值权重，限制在 0–100%，允许滚动估计的预期风险溢价为负。终值相对风险厌恶系数 3 为预设的研究选择。两年期限对应 504 个交易日。初始参数固定后只做滚动估计，未按回测收益选参。

每月在首个能取得有效输入的交易日收盘，用最近 252 个交易日的 SPY 对数总收益估计日均值和波动率，将当时可用的现金利率与估计参数固定到下一次校准。每次校准向前规划 504 个交易日，并为随后各日按剩余期限查询边界。采用 401 个等距权重点、线性插值和 7 点 Gauss–Hermite 求积，从终值向前进行 Bellman 递推。成交摩擦进入每一步的买卖优化，终值包含假设清算的卖出成本。当期预期延续价值分别扣除对应的买入或卖出成本后求极值，得到两条权重边界。市场回测实行滚动规划，样本末日按收盘估值。连续时间 HJB、消费和杠杆留在论文模型中。 [离散动态规划参考](https://arxiv.org/html/2003.01809)

## 开源同类实现

- QuantConnect LEAN 的自定义再平衡回归示例（Apache-2.0）。阅读了每周检查持仓偏离和触发再平衡的函数，借鉴了把偏离检查与调仓时点分开的做法。示例采用固定偏离阈值、等权目标及即时执行。本策略每天收盘检查由递推得出的双边界，下个交易日开盘只调至对应的一侧。 [QuantConnect 源码](https://github.com/QuantConnect/Lean/blob/master/Algorithm.Python/PortfolioRebalanceOnCustomFuncRegressionAlgorithm.py)
- Nicholas Moehle 和 Stephen Boyd 的 Merton 示例。阅读了公开 notebook 中的有限期预算递推、长期消费目标及 `quad_over_lin` 风险项。参考了在有限期内显式约束各期资产权重的做法。示例以合成资产求确定性等价凸优化，本策略在随机收益节点上递推终值效用并分别处理买卖费用。Notebook 未标明代码许可证。 [论文与代码入口](https://stanford.edu/~boyd/papers/ce_merton.html) · [Notebook](https://gist.github.com/moehle/562ce94ebef52f70bacee093ef7b5cba)
- PyPI 的 `portfolio-forecast` 0.1.0（MIT）。阅读了发布源码中的 `simulate_rebalancing_MVO`，其中比较持仓漂移后的权重与目标权重，超过固定换手阈值时在指定日期收盘换仓，且不计成交成本。本策略使用剩余期限相关的交易边界、次日开盘定量及双向摩擦。 [PyPI 源码包](https://pypi.org/project/portfolio-forecast/0.1.0/#files)

论文作者的同题代码和复现包为 `none found`。检索覆盖论文与期刊附件、GitHub、Zenodo、QuantConnect／Quantopian 教程、notebook 和 PyPI。检索词包括 `2412.13669 Li Qian code replication package`、`Merton no trade region proportional transaction costs finite horizon dynamic programming Python notebook`、`QuantConnect Quantopian no trade band rebalancing` 和 `PyPI portfolio no trade band rebalancing transaction costs`。策略代码独立编写。

## 数据、样本与成交

- 通过 `yfinance` 获取免费 Yahoo Finance 日线。SPY 为风险资产，`^IRX` 为 13 周美国国库券折价收益率代理。按 91 天票据的折价报价换算每交易日利息。现金代理按上个交易日收盘已可用的报价，在下一交易日开盘前记入一交易日利息。该日收益序列同时是超额夏普的参照。 [yfinance 接口](https://ranaroussi.github.io/yfinance/reference/yfinance.price_history.html) · [Cboe IRX](https://www.cboe.com/us/indices/dashboard/irx/) · [票据定价口径](https://treasurydirect.gov/marketable-securities/understanding-pricing/)
- 取数起点为 2003-01-01，用于预热。正式样本为 2005-01-03 至 2025-12-31。样本内截至 2015-12-31，样本外为 2016-01-04 至 2025-12-31。样本外承接此前头寸、现金与信号，模型继续用当时可得的历史窗口更新。样本外是回溯时间切分，部分区间早于论文发表。
- 收盘后按当时实际权重检查区间，默认下一交易日开盘成交。开盘定量使用该开盘价、既有份额及可用现金。开盘跳空使原定方向已无需调整时，取消该次成交。买入与卖出各按名义金额扣 5 基点费用及 3 基点滑点，允许小数份额，买入受现金约束。基准在同一首日开盘按相同摩擦买入 SPY 并保持份额，分配留作现金计息。
- 使用 `auto_adjust=False` 的拆分调整开盘价、收盘价及同单位的每份分配。计算信号时用当日收盘与每份分配计算总收益。模拟中按前一收盘持有的份额计算分配，除息日收盘时才加入现金。支付日和结算周期采用此简化处理。
- 年化以 252 个交易日计。普通夏普使用日收益，超额夏普使用日收益减现金代理收益。换手为每次成交的名义金额占成交前开盘组合价值的比例，按日汇总后年化。成交次数按非零买卖计。各段回撤包含本段初始资本。

## 稳健性与前视自查

共运行 7 个不同参数组合，含默认组合。稳健性实验只用样本内及其预热数据。分别测试 210、294 日估计窗口，378、630 日规划期限，将费用及滑点同时加倍，并将权重网格加密到 801 点。正式结果始终采用配置文件中的默认组合，基准单独计算。

- **信号滞后**。每个成交关联更早的收盘信号。程序逐笔检查交易日间隔。成交时只使用开盘价，随后用当日收盘价估值。
- **数据可用时间**。`^IRX` 市场报价至少延迟一个日历日才可用于信号，最长沿用 10 个日历日。用于计息的报价再晚用一个 SPY 交易日。做向后合并并检查报价年龄。Yahoo 历史快照可能包含日后修正。
- **拆分与分配**。模拟开盘价与收盘价使用相同拆分单位，未来拆分对早期价格和每份分配的共同缩放在收益比率和模拟市值中抵消。开盘定量独立于当日收盘估值及分配。
- **IS／OOS 隔离**。程序对样本内专门生成的边界和逐日模拟记录，与全期运行的同一段逐项精确比较。所有替代参数运行的数据在样本内末日硬截断。

另用历史数据做了扰动检查。改变成交日收盘价和每份分配，开盘成交数量及费用保持一致。改变同日利率报价，当日利率输入和现金收益保持一致。统一缩放价格和每份分配，边界、收益和换手保持一致。

## 风险与复现

滚动漂移估计易受短期行情影响。模型假设校准期内对数收益独立且波动率稳定。权重网格和有限期限滚动会改变近似边界，短期收益及大幅跳空可能偏离模型。现金代理假设可按国库券报价计息，实际现金利率和交易摩擦可能不同。模拟未计税、冲击成本或开盘成交容量。SPY 是事后仍存续的单只 ETF，存在资产选择及幸存者偏差。

首次运行将两条市场序列及各自获取时间保存于 `data_cache/`，相同日期区间复用缓存。在本目录运行以下命令，末行输出默认参数的 `RESULTS_JSON`。 [正式回测日志](logs/official.log)

```bash
/workspace/investment-system/strategies/.venv/bin/python strategy.py
```


## 审查说明

进入仓库前的审查为作者（Codex）自审，不是独立第三方审查。审查记录见 REVIEW_codex_self.md。
