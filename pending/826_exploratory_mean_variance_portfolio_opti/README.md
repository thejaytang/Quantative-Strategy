# 826_ exploratory_mean_variance_portfolio_opti

研究用途，已回测，待 Gatekeeper 审查。

## 论文与研究思路

**Exploratory Mean-Variance Portfolio Optimization with Regime-Switching Market Dynamics**，Yuling Max Chen, Bin Li, David Saunders，2025。预印本许可 CC BY 4.0。[arXiv 摘要页](https://arxiv.org/abs/2501.16659) · [全文](https://arxiv.org/html/2501.16659v1)

论文让一个连续时间马尔可夫链同时影响股票的漂移、波动率和融资利率，用动作分布的熵正则化期末均值–方差目标。最优探索策略为高斯分布。作者用解析价值函数的鞅性质构造正交条件（OC）训练，并与时序差分（TD）比较。原文第 4.4 和 5.2 节使用 Yahoo Finance 的 S&P 500 指数 `^GSPC` 和三个月国库券利率 `^IRX`，从 2006 年 1 月至 2017 年 11 月构造 24 个高度重叠的十年窗口，使用 Viterbi 路径作为状态标签，每月调仓，将上一个窗口的参数用作训练初值，并测试不同的杠杆与卖空限制。第 5.2 节的训练和评估描述涉及同一组滚动窗口，未给出独立且不重叠的历史留出评估。第 6 节讨论了将市场噪声与探索噪声分开的扩展。[原文第 3–6 节](https://arxiv.org/html/2501.16659v1)

本研究保留两状态市场、月度调仓、状态相关收益与风险，以及对动作分布的熵正则。每次用截至信号日的最近 252 个交易日，以 SPY 总回报拟合均值与方差均可切换的高斯马尔可夫模型。窗口内的平滑概率用于加权估计 SPY、TLT、IEF、GLD 的状态条件收益矩，状态矩向窗口总体矩收缩。预测从窗口末端的过滤概率出发，按转移矩阵预测随后 21 个交易日的平均状态占比。以此合成代表性日收益分布，将状态均值差计入协方差。预期收益向零收缩，协方差向其对角线收缩，再将日收益和协方差按 252 日年化。拟合失败时使用同窗口总体矩，运行会报告触发次数。

动作由非负、权重合计为 100%、单个 ETF 权重最高 70% 的 10 个百分点网格组成。按年化预期收益减去风险惩罚给动作评分，再对评分除以温度后做 softmax。这个分布是离散的熵正则效用解。持有该分布的期望权重，成交没有随机抽签。温度以年化效用单位表示，默认 0.02，意味着效用相差 0.02 的两个动作，其概率之比为 `e`。这是离散、单期、无杠杆的跨资产近似，省略了连续时间价值函数、期末目标约束、随机动作成交及 OC/TD 强化学习。

## 开源同类实现

检索覆盖论文附注、GitHub 复现库、QuantConnect/Quantopian 风格研究笔记与 PyPI。主要检索词包括完整论文标题、`2501.16659 EMVRS OC learning GitHub replication`、`hidden Markov regime switching mean variance ETF QuantConnect Quantopian` 和 `statsmodels switching variance filtered probabilities PyPI`。策略和撮合代码独立编写。

- **作者的 EMVRS 仓库**由论文第 1 节脚注列出，访问返回 404，代码许可无法确认。方法、训练样本和投资约束依据论文全文，未使用仓库代码或数据。[作者链接](https://github.com/MaxGniluynehc/EMVRS)
- **Regime-Switching Tactical Asset Allocation with Hidden Markov Models** 的公开仓库未标明许可证。阅读了 `allocation.py`、`backtest.py` 和状态过滤实现，参考窗口内平滑估计与决策点过滤之间的区分，以及把状态均值差纳入预测协方差。该实现使用月度特征、扩张窗口、普通均值–方差优化和波动率目标。本研究采用滚动日频窗口、未来状态占比、离散动作熵和逐日开盘撮合。仅参考思路。[GitHub](https://github.com/cookfishbro/regime-switching-allocation)
- **RS-Portfolio-Opt-Python**（Apache-2.0）展示了以切换状态估计因子收益及组合矩的另一种实现。本研究用 ETF 回报直接估计状态矩，不引入 Fama–French 数据或因子回归。[GitHub](https://github.com/gcosta151/RS-Portfolio-Opt-Python)
- **statsmodels**（BSD-3-Clause）。通过现成的 `MarkovRegression` API 拟合状态切换模型。官方教程以全段平滑概率做历史图示，本研究只在每次历史训练窗内提取平滑概率，预测起点为截点过滤概率。[官方教程](https://www.statsmodels.org/stable/examples/notebooks/generated/markov_regression.html) · [PyPI](https://pypi.org/project/statsmodels/) · [许可证](https://github.com/statsmodels/statsmodels/blob/main/LICENSE.txt)
- **QuantConnect Hidden Markov Models** 教程用 SPY/TLT 展示方差切换和状态轮动，页面代码的许可未单独核实。仅作只读对比，本研究未采用该站的代码、数据或模型权重。[教程](https://www.quantconnect.com/docs/v2/research-environment/applying-research/hidden-markov-models)

## 数据、成交与时间自查

- **资产与样本。** 仅用 Yahoo Finance 的免费美国 ETF 日线，由 yfinance 获取。SPY 为美股，TLT 与 IEF 为长久期和中久期美国国债，GLD 为黄金，BIL 仅用于超额 Sharpe 的短债比较。2007-06-01 起抓取暖机数据，正式区间为 2009-01-02 至 2025-12-31。IS 截至 2017-12-29，OOS 自 2018-01-02 开始。基准是同四只 ETF 每月等权，使用同一成交及费用规则。[yfinance 接口说明](https://ranaroussi.github.io/yfinance/reference/yfinance.price_history.html)
- **信号滞后与数据可得时间。** 默认用上月最后一交易日收盘及以前的数据生成目标，下月首个交易日开盘成交。开盘价用于估值、计算数量及成交。当日收盘数据仅用于成交后的计值及更晚信号。输入为已经结束的交易及已生效的现金分配，无宏观或财报公布时点输入。除息日的分配在收盘计入现金，只归属于开盘前持有的份额，最早下一交易日用于买入。
- **拆股与分配。** yfinance 关闭自动分红复权和行情修补。模型用已按拆股统一单位的开收盘价、除息日现金分红和资本利得分配，构造日总回报。模拟以 Yahoo 的拆股统一单位持有分数份额，逐笔显式计入分配。未来拆股对价格和分配的同倍缩放在收益比率、权重及成交金额中抵消。[yfinance 行情调整说明](https://ranaroussi.github.io/yfinance/advanced/price_repair.html)
- **费用、滑点与现金。** 每条实际成交腿按开盘名义金额计提手续费 2 bps 和滑点 3 bps。先卖出，扣除成本后按比例缩放买入以使现金非负。两次调仓之间权重随行情漂移。现金利率为零。实际成交腿按发生非零金额变化的 ETF 计，初始建仓计入，期末按收盘计值。换手按买卖名义金额之和占成交前开盘组合价值折算成年率。Sharpe 使用日收益，超额 Sharpe 使用与 BIL 的同期日收益差。两者均按 252 个交易日年化。
- **IS/OOS 隔离。** 默认参数在运行前写入配置。稳健性只在 IS 数据前缀上运行，正式 OOS 延续 IS 仓位并仅按当时可得的数据滚动更新。划分是回顾性历史留出，部分样本早于论文发表。

## 稳健性与运行

`PARAM_COMBOS_TRIED: 7`，包括一个默认规格和六个仅在 IS 运行的变体。分别比较 210 日与 294 日回看期、0.015 与 0.025 的熵温度、仅使用窗口总体矩的无状态切换对照，以及手续费和滑点均为默认三倍的成本压力测试。等权基准独立于策略参数试验。正式结果对应默认配置。

在本目录执行 `/workspace/investment-system/strategies/.venv/bin/python strategy.py`。首次运行在 `data_cache/` 保存 yfinance 返回的原始表格 CSV 与抓取时间，后续使用同一快照。终端打印 IS、OOS、全样本、基准和 IS 稳健性指标，末行是 `RESULTS_JSON`。

## 已知缺陷与局限

- 无独立非作者审查
- 资产池由研究者事后固定，只包含存续 ETF，有资产选择与存续偏差。历史划分未预注册，OOS 只是回顾性留出。样本与少量变体不足以判断统计显著性。
- 省略原论文的连续时间控制、期末目标、正交条件和时序差分训练、随机高斯动作和杠杆测试。本研究的绩效无法检验原文关于 OC 学习的结论。[原论文](https://arxiv.org/abs/2501.16659)
- 两状态高斯模型以美股回报推断共用状态，可能漏掉债券或黄金独有的冲击。尾部风险、收益估计误差和相关性结构变化会影响配置。预测以 21 日的平均状态占比混合单日风险，省略多日收益的复利、状态路径协方差以及下月交易日数变化。动作网格和温度会影响权重。
- Yahoo 历史快照可能修订，数据无逐日版本记录，开盘价与分配事件口径也可能存在来源误差。
- 模拟允许分数份额、以同一个开盘价定量并全部成交，用固定 bps 近似费用和滑点。真实开盘流动性、冲击、税费及分配实际到账日可能不同。除息日收盘折算现金、现金零利率、BIL 作为短债近似均为研究假设。


## 审查说明

进入仓库前的审查为作者（Codex）自审，不是独立第三方审查。审查记录见 REVIEW_codex_self.md。
