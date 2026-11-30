# 740 · The Sherman-Morrison-Markowitz Portfolio

研究用途。已回测，待 Gatekeeper 审核。

## 论文与策略

The Sherman-Morrison-Markowitz Portfolio，Steven E. Pav，2026。https://arxiv.org/abs/2601.18124

论文第 2 节推导了条件配置在最大化无条件夏普比率时的解。给定条件均值 $\mu$ 和协方差 $\Sigma$，未中心化二阶矩 $A_2=\Sigma+\mu\mu^\top$。Sherman–Morrison 恒等式给出 $A_2^{-1}\mu=\Sigma^{-1}\mu/(1+\mu^\top\Sigma^{-1}\mu)$。因此，同一状态下两个组合方向相同，条件最大夏普比率的平方决定风险暴露缩放。论文还讨论了期望约束、正交分解、有限基组合和二阶 Kelly 近似。

论文第 3.1.1 节用三维高斯特征、两项合成资产和已知协方差做蒙特卡洛积分。该例没有实盘资产样本或日历区间，论文指出相对传统 Markowitz 的夏普改善很小，并将条件矩估计、推断及更完整的模型实现列为后续工作。[论文全文](https://arxiv.org/html/2601.18124v1)

本实现采用第 2.3 节的离散状态思路。用 SPY 截至信号日收盘的过去 63 个交易日总回报正负划分两种状态。在过去 189 个已结束的日度开盘到开盘收益样本中，按各收益区间对应的历史信号日状态挑选同状态样本。标普 500 行业 ETF 的样本收益先扣除同期 BIL 收益，再将条件一阶矩和未中心化二阶矩向同窗口的合并样本矩收缩，合并样本以 63 个等效观测加权。用二阶矩减去均值外积获得协方差，再向对角矩阵收缩 10%。

月末求解 $\Sigma^{-1}\mu$，将负方向截为零，再把正方向归一化并乘以 $1/(1+\mu^\top\Sigma^{-1}\mu)$，剩余目标权重配给 BIL。截断后若无正预期超额收益的方向，全部目标权重配给 BIL。该规则保留了论文随状态变化的风险暴露调整，并以滚动估计、仅做多与月度执行近似原问题。截断属于实施约束，论文的连续条件矩、期望约束与正交分解保留在理论层面。

## 开源同类实现

- PyPortfolioOpt（MIT）。阅读 `EfficientFrontier.max_sharpe()` 的源码与使用示例。它用中心化协方差和变量替换求解满仓最大夏普问题，在所有预期超额收益均非正时退出。参考了对正超额收益可行性的检查。本实现按状态滚动估计，使用二阶矩缩放并保留 BIL 权重。代码独立编写。[GitHub](https://github.com/PyPortfolio/PyPortfolioOpt) · [PyPI](https://pypi.org/project/pyportfolioopt/) · [源码](https://pyportfolioopt.readthedocs.io/en/latest/_modules/pypfopt/efficient_frontier/efficient_frontier.html)
- QuantConnect LEAN（Apache-2.0）。阅读 `MaximumSharpeRatioPortfolioOptimizer` 的收益、协方差、边界约束与等权回退。它提供传统最大夏普配置的对照思路。本实现无有效风险方向时转入 BIL，使用乘数控制行业暴露，并在逐日回放中执行月度调仓。代码独立编写。[GitHub 源码](https://github.com/QuantConnect/Lean/blob/master/Algorithm.Framework/Portfolio/MaximumSharpeRatioPortfolioOptimizer.cs)
- 原论文复现包检索结果为 `none found`。检索使用 `"2601.18124" github replication code Steven Pav`、`"The Sherman-Morrison-Markowitz Portfolio" GitHub code` 和 `"Sherman-Morrison-Markowitz" portfolio PyPI QuantConnect Quantopian`。

## 数据、样本与成交

- 使用 Yahoo Finance 通过 yfinance 取得的免费日线和公司行动，行情缓存于 `data_cache/`。行业池为最早发行的九只 Select Sector SPDR ETF，代码见 `config.yaml`。SPY 为状态输入和买入持有基准，BIL 为短债投资及超额收益参考。[yfinance 文档](https://ranaroussi.github.io/yfinance/reference/yfinance.price_history.html) · [发行方行业基金说明](https://www.sectorspdrs.com/api/documents/by-fullname/General%20Documents/2025%20Investing%20With%20Sector%20SPDRs)
- 数据从 2007-06-01 预热。正式回测为 2008-10-01 至 2025-12-31。样本内截至 2017-12-29，样本外从 2018-01-02 开始，沿用同一条回测路径上的既有仓位。样本外是历史留出段，早于论文发表。
- 月末交易日收盘生成信号，默认延迟一个交易日，在下一个交易日开盘按开盘价和当时的组合价值确定成交数量。旧仓承受隔夜变动，开盘成交后由新仓承受当日盘中变动。每边佣金 2 bps、滑点 3 bps，按开盘成交额分别计提并合计扣除。先卖出再按可用现金等比例缩减买入，允许小数份额，余额现金零息，期末保留仓位。SPY 基准在样本首日开盘买入并计入同样的单边摩擦。
- 开收盘采用 Yahoo Finance 的拆分调整口径。用前收、当期开盘和当期除息现金分派计算隔夜总回报，时间上将分派视为在除息日开盘再投资。盘中以当日收盘除以开盘计量。实现处理已公布的股息和资本利得分派，模拟中没有额外计入税费或股息到账等待。[Yahoo Finance 调整口径](https://help.yahoo.com/kb/SLN28256.html)
- 固定行业池用 ETF 的历史市场价格和分派反映当时的成分及行业表现。行业基金事后仍存续，且固定排除了后来上市的 XLRE 与 XLC，基金选择、行业分类演变和存续偏差仍可能影响结论。

## 前视自查与稳健性

- 信号与成交时间逐项核对。信号输入止于月末收盘，日度训练标签的最后一个开盘最多到信号日当天。调仓以之后的开盘估值和成交，成交日收盘仅用于盘中收益与未来信号。改动成交日收盘的检查保持当日开盘成交额与现金余额一致。
- 数据可用性逐项核对。SPY 与行业 ETF 的日线在对应时点使用，BIL 收益与行业训练标签同步结束，分派以公开除息日归属。模型只依赖市场行情和公司行动，无低频发布数据。公司行动采用下载时的历史快照，数据商事后订正仍是限制。
- 拆分口径逐项核对。模拟使用同一份额基准中的价格比例及同基准的每份分派，价格和分派共同缩放时历史权重与成交额不变。脚本对报告的拆分日检查明显的未调整跳变。
- 样本独立性逐项核对。先用截断至样本内的行情独立运行所有变体，再以固定默认参数运行全区间，并用逐日完全相等断言比较全区间的样本内前缀。样本外滚动只使用决策当时可得的数据。
- `PARAM_COMBOS_TRIED: 5`。包含固定的正式设定及四组样本内对照，分别为 168 日、210 日、去掉二阶矩缩放的同状态 Markowitz、佣金与滑点同时翻倍。默认 189 日的样本内重跑用于检查时间边界，属于同一参数组合。

## 指标与风险

`sharpe` 使用零基准的日收益，`sharpe_excess` 使用相对于 BIL 的日收益差，均按 252 个交易日年化。换手为开盘买卖成交额之和除以交易前组合价值后年化，成交次数按非零标的成交计数。标准输出包含样本内、样本外、全样本、SPY 基准和样本内敏感性，末行是 `RESULTS_JSON`。

条件均值和逆协方差对样本噪声敏感，单个状态样本稀少时更依赖合并窗口。截断可能造成少数行业集中，状态切换、隔夜跳空和月度持有期间的行业共振均可能放大回撤。分派在除息日再投资、可按开盘价以小数份额成交及固定摩擦均是回测近似。BIL 有费用和净值波动，风险暴露缩放本身也可能很小。

在本目录运行

```bash
/workspace/investment-system/strategies/.venv/bin/python strategy.py
```


## 审查说明

进入仓库前的审查为作者（Codex）自审，不是独立第三方审查。审查记录见 REVIEW_codex_self.md。
