# 781 · 自适应预期收益区间的跨资产配置

研究用途。已回测，待 Gatekeeper 审查。

## 论文与策略

**A Krasnoselskii-Mann Proximity Algorithm for Markowitz Portfolios with Adaptive Expected Return Level**，Yizun Lin, Yongxin He, Zhao-Rong Lai，2024。[arXiv:2409.13608](https://arxiv.org/abs/2409.13608)

论文式 (7) 用历史收益矩阵同时选择权重和组合预期收益，约束后者落在指定区间，并最小化组合收益围绕该预期收益的平方偏差与权重的 L1 惩罚之和。算法 1 使用带惯性的原始–对偶邻近迭代。第 6 节用 18 个月滚动窗口逐月更新权重，在 Kenneth R. French Data Library 的五组美国和一组欧洲月度组合上测试。美国数据覆盖 1971 年 7 月至 2023 年 5 月，欧洲数据覆盖 1990 年 11 月至 2023 年 5 月。论文做了参数敏感性和比例摩擦实验，也指出模型价格无法体现真实市场冲击。第 6.1 节在这些实验数据上比较参数，其参数选择未报告独立的历史留出期。[论文第 3–7 节](https://arxiv.org/html/2409.13608v2)

本策略使用公开 ETF 日线构造已结束月份的总回报，以过去 18 个月的算术平均收益乘 12 估计年化收益，并把月度协方差向其对角矩阵收缩 10%。保留论文的预期收益区间联立约束。以 `ρ = μᵀw` 消去显式变量 `ρ` 后，直接以 SLSQP 最小化组合方差。权重非负、合计为一，单只 ETF 权重上限为 35%，因此论文的 L1 项在本约束下是常数。默认区间为年化 3% 至 10%，沿用论文端点的数值并将其作为 ETF 实验的年化设定。每次调仓用当时的估计计算权重约束下可达到的收益边界。区间有交集时在交集内最小化方差，区间不相交时取最近的可行边界。研究按候选所述用通用优化器，并采用跨资产 ETF 代替蓝筹股池。原文使用的 Kenneth R. French Data Library 组合及其底层数据均未进入本回测。[数据图书馆说明](https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/data_library.html)

## 开源同类实现

- PyPortfolioOpt（MIT）。阅读 `EfficientFrontier.efficient_return()`，参考其在求解前计算可行收益边界的做法。该函数把外部指定的最低收益写成单侧约束，用 CVXPY 求解。本策略在每期同时约束上下界，显式处理不可达区间，并用 SLSQP 求解。[源码](https://github.com/PyPortfolio/PyPortfolioOpt/blob/main/pypfopt/efficient_frontier/efficient_frontier.py) · [许可证](https://github.com/PyPortfolio/PyPortfolioOpt/blob/main/LICENSE) · [PyPI 与教程入口](https://pypi.org/project/pyportfolioopt/)
- QuantConnect LEAN（Apache-2.0）。阅读组合构建模型和最小方差优化器，参考滚动收益矩阵、净权重约束和 SLSQP 的配置方式。LEAN 的示例优化器约束固定的收益等式，并在优化失败时返回等权。本策略使用可达到的收益区间、协方差收缩和显式的开盘成交模拟，意外的求解失败会中止运行。[组合构建源码](https://github.com/QuantConnect/Lean/blob/master/Algorithm.Framework/Portfolio/MeanVarianceOptimizationPortfolioConstructionModel.py) · [求解器源码](https://github.com/QuantConnect/Lean/blob/master/Algorithm.Framework/Portfolio/MinimumVariancePortfolioOptimizer.py) · [许可证](https://github.com/QuantConnect/Lean/blob/master/LICENSE)
- 论文专用复现代码为 `none found`。查找了 arXiv 和期刊论文页、GitHub、复现包、教程、PyPI 及 QuantConnect／Quantopian 笔记本。检索词包括 `"2409.13608" GitHub replication code notebook PyPI`、`"MPAERL" "KMPA" portfolio GitHub replication`、`"Krasnoselskii-Mann Proximity Algorithm" "MPAERL" code` 和 `QuantConnect mean variance optimization historical returns Quantopian notebook`。上述项目提供方法参考，策略代码独立编写。[期刊论文页](https://www.global-sci.com/ijnam/article/view/10600)

## 数据、样本与成交

- 使用 yfinance 获取 Yahoo Finance 免费日线及公司行动。固定资产池见 `config.yaml`，涵盖美国、发达市场及新兴市场股票、房地产、国债、公司债、黄金、商品和短期国库券 ETF。BIL 同时用于计算超额夏普。行情与下载时间缓存在 `data_cache/`。基准为同一资产池的月度等权组合，使用相同的开盘执行和摩擦。[yfinance 日线接口](https://ranaroussi.github.io/yfinance/reference/yfinance.price_history.html)
- 行情从 2007 年 7 月开始预热。样本内为 2010-01-04 至 2017-12-29，样本外为 2018-01-02 至 2025-12-31。样本外接续样本内末期仓位，部分样本外日期早于论文发表，属于历史留出检验。
- 月末最后一个交易日收盘后计算目标权重，默认在下一个交易日开盘再平衡。开盘价格与当时已有仓位决定成交数量。旧仓承担当日开盘前的价格变动，新仓承担成交后的盘中变动。佣金和滑点分别为每边 2 bps 和 3 bps，按开盘成交额扣除。先卖后买，购买按含费用的可用现金等比例缩减，允许小数份额，现金零息，期末按收盘价估值。
- 采用 yfinance `auto_adjust=False` 的拆分调整开收盘价。同一份额口径下，现金股息和资本利得分配在除权日开盘计入原仓位并等价再投资。信号与估值使用一致的总回报口径。[Yahoo Finance 调整说明](https://help.yahoo.com/kb/SLN28256.html)

## 前视自查与稳健性

- **信号滞后**。月度估计只包含截至月末收盘的完整月份。成交按信号后指定交易日的开盘执行，成交日收盘只影响盘后估值及之后才形成的信号。
- **数据可得性**。使用交易所日线和已公告的除权日分配，无需宏观或财报发布日期。分配从除权日开盘起计入，且仅归属隔夜已有仓位。回溯快照可能包含数据商后续订正。
- **拆分和分配**。开盘、收盘和现金分配使用统一拆分口径。拆分因子不重复应用，代码对较大拆分检查明显的未调整隔夜跳变。统一缩放历史价格和每份分配不会改变收益率或成交金额的比例。
- **样本内外隔离**。敏感性检验只接收截断后的样本内行情。完整路径用固定默认参数运行，并逐日核对它的样本内前缀与独立运行一致。样本外继续使用决策时已结束的滚动窗口。
- **`PARAM_COMBOS_TRIED: 7`**。包含一组正式参数和六组样本内对照，分别单独改为 16 或 20 个月、年化下界 2% 或 4%、移除收益区间、将佣金和滑点同时提高一倍。默认样本内重跑用于边界审计，属于同一组参数。固定等权基准用于比较。

独立自查改动了成交日收盘和之后的分配，检查当日及此前的信号、开盘成交数量和费用保持一致。另将 BIL 行情与每份分配等比例缩放，检查总回报与模拟路径保持一致，并确认现金余额非负。

## 指标与风险

`sharpe` 对零收益基准计算，`sharpe_excess` 用相对 BIL 的每日总回报差，两者按 252 个交易日年化。换手按开盘买卖成交额之和除以交易前组合价值并年化。成交次数按非零标的成交计数。程序输出样本内、样本外、全样本及基准指标，末行是 `RESULTS_JSON`。

固定名单由目前仍存续、在预热期已上市的基金组成，仍有基金选择和存续偏差。短窗口的均值和协方差容易受异常月份及市场状态切换影响。区间不可达时选择边界可能使仓位集中在少数基金。ETF 存在跟踪误差、流动性与商品展期风险。除权开盘立即再投资、小数份额和固定滑点是模拟假设，实际分配到账与开盘成交条件可能不同。BIL 有费率和价格波动。

在本目录运行

```bash
/workspace/investment-system/strategies/.venv/bin/python strategy.py
```


## 审查说明

进入仓库前的审查为作者（Codex）自审，不是独立第三方审查。审查记录见 REVIEW_codex_self.md。
