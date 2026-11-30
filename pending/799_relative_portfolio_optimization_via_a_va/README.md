# 799_ relative_portfolio_optimization_via_a_va

研究回测，待审核。

## 思路与来源

Relative portfolio optimization via a value at risk based constraint，Nicole Bäuerle, Tamara Göll，2025。https://arxiv.org/abs/2503.20340

原文第 2–4 节在无套利、完备的连续时间市场中求解竞争者终值相互约束时的最优投资与 Nash 均衡。每位投资者最大化对数或幂效用，并要求自己的终值以给定概率达到对手终值的指定比例。第 3.2 节与附录使用状态价格密度和 Black–Scholes 模型推导部分均衡的复制策略。第 5 节以一只模拟股票和零利率债券举例，期限为 4 年，股票漂移率为 3%、波动率为 20%，没有实证样本。均衡的存在性及唯一性取决于参数，约束可能使较小的投资者在尾部承担较大损失。https://arxiv.org/html/2503.20340v2 · https://doi.org/10.1007/s10203-025-00541-w

本实现保留终值比例的概率约束和对数效用。竞争对手固定为 60% SPY、40% AGG，投资者在 SPY、QQQ、AGG 三只 ETF 中做多，目标权重之和为 1。每月以信号收盘为窗口终点，从最近 252 个交易日收益构造重叠的 21 个交易日买入持有情景。对每个情景，用相同价格路径计算候选组合与基准的终值倍数 `G_p` 和 `G_b`。在至少 95% 的情景满足 `G_p ≥ 0.97 × G_b` 的 1 个百分点权重网格上，选择平均 `log(G_p)` 最大的组合。情景等权，允许违反约束的数量向下取整。基准权重本身总能满足约束。模型采用单投资者、离散时间及历史情景，省去多方均衡、状态价格密度与连续复制。21 个交易日近似一个月，实际两次调仓之间的交易日数量随日历变化。情景计算使用毛收益，回测成交时扣除摩擦。

## 开源同类实现

- MOSEK Portfolio Optimization Cookbook，第 7 章基准相对优化。公开 notebook 使用主动权重和二阶锥跟踪误差约束。采用在相同资产路径上刻画基准偏离的思路，本实现限制相对终值的违约概率，目标采用对数效用。Notebook 标注 CC BY 4.0。https://docs.mosek.com/portfolio-cookbook/benchmarkrel.html · https://raw.githubusercontent.com/MOSEK/PortfolioOptimization/main/python/notebooks/ch7_benchmark_relative_mvo/ch7_benchmark_relative_mvo.py
- MOSEK Portfolio Optimization Cookbook，第 8 章 CVaR 示例。Notebook 通过等概率模拟情景求解平均尾部损失并计算 VaR。本实现采用已结束的历史持有期、相对终值和直接违约计数。Notebook 标注 CC BY 4.0。https://raw.githubusercontent.com/MOSEK/PortfolioOptimization/main/python/notebooks/ch8_cvar_risk_measure/ch8_cvar_risk_measure.py
- Riskfolio-Lib 的 `Portfolio.py` 分别定义了基准跟踪误差和 CVaR 上限。本实现以基准定义逐情景门槛，通过权重网格直接求解概率约束。项目采用 BSD 3-Clause。https://pypi.org/project/riskfolio-lib/ · https://raw.githubusercontent.com/dcajasn/Riskfolio-Lib/master/riskfolio/src/Portfolio.py · https://github.com/dcajasn/Riskfolio-Lib/blob/master/LICENSE.txt
- QuantConnect 的 Sparse Optimization 研究教程用相对基准偏差构建稀疏投资组合，包含 Huber 损失及向下跟踪误差示例。用于比较基准相对目标的定义，本实现采用预先固定的终值比例门槛。https://www.quantconnect.com/docs/v2/research-environment/applying-research/sparse-optimization

以论文全名、`2503.20340 Bäuerle Göll replication code GitHub Zenodo`、`benchmark relative value at risk portfolio optimization` 等词检索作者页面、论文附录、代码仓库、PyPI 及 QuantConnect／Quantopian 风格教程。未找到该论文的公开作者代码或直接复现包。策略代码独立编写。

## 数据、执行与划分

- yfinance 免费日线，SPY（美国大盘股）、QQQ（纳斯达克 100）、AGG（美国综合债券 ETF）。BIL 是超额 Sharpe 的短债代理。原始日线与公司行动缓存于 `data_cache/`，记录下载的 UTC 时间。
- 预热从 2008 年首个交易日开始。回测覆盖 2010-01-04 至 2025-12-31。样本内为 2010–2017 年，样本外为 2018–2025 年。正式规格预先固定，样本外继续滚动使用当时的历史数据，沿用样本内期末仓位。
- 每月首个交易日开盘执行，默认用前一交易日收盘后的信号。成交额按开盘价和开盘时的组合价值定量；原仓位承担当日隔夜价格变化，新仓位承担开盘后的变化。以可用资金约束各腿成交额，允许碎股，并逐笔扣除单边 2 bp 费用和 3 bp 滑点，现金保持非负。60/40 基准在相同的时间按月复位，采用相同的费用和滑点。
- yfinance `auto_adjust=False` 取得已经按拆股统一单位的历史开盘价、收盘价和分配额。总回报按时序逐日累积，除息日开盘对隔夜持仓按当日开盘价自动再投资分配，作为总回报近似。实际支付日可能更晚。成交规模只使用当时的开盘价、既有仓位和分配，不读取成交日收盘值。BIL 使用首日开盘至收盘、其后收盘至收盘的总回报。
- 自查覆盖信号滞后、数据可用时间、拆股与分配、样本划分。模型只取信号日前及当日已结束的价格情景。没有宏观发布或财报输入。分配使用除息事件，拆股单位缩放在价格及分配比值中相消。另行检查了 BIL 的实际拆股日，并通过扰动成交日收盘价检查当日开盘的成交量不变。程序对照仅含样本内行情的正式规格与全样本运行的样本内前缀，要求逐日完全一致。行情来自下载时快照，历史修订记录不可见。
- `PARAM_COMBOS_TRIED: 6`。含 1 套正式规格、4 套单参数样本内敏感性检查（210／294 日回看、0.965／0.975 终值比例）及 1 套样本内成本压力测试（费用和滑点各翻倍）。权重网格是每次调仓的求解空间。所有替代规格均在截断的样本内行情上运行，正式结果固定使用 `config.yaml` 的主规格。

## 风险

资产池由今天仍存续的代表性 ETF 构成，存在事后品种选择和存续偏差。SPY 与 QQQ 的重叠会产生美国大盘成长股集中风险，AGG 也承受利率与信用风险。重叠情景并不独立，经验违约比例容易低估制度变化与尾部事件。相对门槛无法衡量越线后的亏损幅度，也无法限制与基准同步下跌。网格约束可能导致权重跳变。现金分配再投资、碎股与开盘成交是模拟假设，固定滑点未反映市场冲击，结果未计税。

## 运行

在本目录执行 `/workspace/investment-system/strategies/.venv/bin/python strategy.py`。输出包含样本内敏感性检查、正式组合和基准的分段统计及末行 `RESULTS_JSON`。换手率为按每年 252 个交易日年化的双边成交额除以开盘组合价值；交易次数按有成交的标的腿统计。


## 审查说明

进入仓库前的审查为作者（Codex）自审，不是独立第三方审查。审查记录见 REVIEW_codex_self.md。
