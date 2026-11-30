# 903_portfolio_optimization_in_incomplete_mar

本研究把不完全市场中一组资产的价格区间纳入配置决策。每月从历史收益估计下一月的情景分布，再用均值最大熵（MEM）拟合各资产共用的单调畸变函数。得到的模型价格进入仅做多的均值–方差优化，实际回测则按次一交易日的开盘价成交。

## 论文与实现

- *Portfolio optimization in incomplete markets and price constraints determined by maximum entropy in the mean*，Argimiro Arratia，Henryk Gzyl，2025 年 arXiv 版。arXiv 版本使用非独占分发许可。期刊版刊于 *Computational Economics* 56，929–952（2020）。[arXiv](https://arxiv.org/abs/2507.07053) · [arXiv 许可](https://arxiv.org/licenses/nonexclusive-distrib/1.0/) · [期刊版](https://doi.org/10.1007/s10614-019-09954-3)
- 论文第 4.2 节使用七只股票在 2000-01-01 至 2016-12-29 的日线，以过去一个月的日低价均值和日高价均值代理买卖报价上下界。作者使用五年滚动历史，在相隔约一年的时点检验单月配置，并分别研究指数效用和均值–方差目标。[论文第 4.2 节](https://arxiv.org/html/2507.07053#S4.SS2)
- 本实现使用 60 个已结束月份的联合收益情景。以信号日收盘价为尺度，对各资产的边际情景排序，将共同的畸变密度写为非负增量的累加，显式要求其积分为一。无界 MEM 使用论文附录的 Poisson 型熵目标，并对区间越界加入固定的 L1 惩罚（250），使归一化和单调约束始终成立。折现使用最近一个已结束月份的 BIL 总回报。权重优化保留同月收益情景的跨资产协方差，风险厌恶系数固定为 150。
- 采用固定的跨资产 ETF 池 SPY、IWM、EFA、EEM、IEF、TLT、GLD，连续按月调仓，并以公开开盘价模拟成交及现金流。模型价格用于估计收益及生成目标权重。先按信号日的收盘价把模型价格对应的份额换算为市值权重，再用成交日开盘时的组合价值和价格确定份额。

## 开源同类实现

以题名、arXiv 编号和作者名检索 GitHub、作者论文页、期刊补充材料及复现包，也检索了 PyPI、教程和 QuantConnect／Quantopian 风格笔记本。原文直接复现代码检索结果为 none found。检索词包括 `"2507.07053" code replication`、`"maximum entropy in the mean" "Gzyl" portfolio GitHub`、`maxentropy linear expectation constraints PyPI` 和 `Quantopian QuantConnect entropy pooling Meucci`。

- **skfolio EntropyPooling（BSD-3-Clause）**。阅读了带不等式约束的对偶实现，包括解析梯度、约束尺度和求解后的概率检查。该项目按情景调整后验概率以满足投资观点，本实现沿用论文的资产边际分位数与单调累积增量来校准价格区间。[源码](https://github.com/skfolio/skfolio/blob/main/src/skfolio/prior/_entropy_pooling.py) · [许可](https://github.com/skfolio/skfolio/blob/main/LICENSE)
- **PythonCharmers maxentropy（BSD-3-Clause）**。阅读了拟合目标矩的对偶目标和梯度，参考了用矩残差检查收敛的做法。该项目拟合指定的期望值，本实现处理带惩罚的价格区间及单调密度。[源码](https://github.com/CharmersTraining/maxentropy/blob/master/src/maxentropy/base.py) · [许可](https://github.com/CharmersTraining/maxentropy/blob/master/LICENSE.md) · [PyPI](https://pypi.org/project/maxentropy/)

实现独立编写。上述项目用于理解数值方法。

## 数据和回测规则

- **数据**。通过 yfinance 的行情请求组件和报价解析器访问 Yahoo Finance 的公开日线。下载区间为 2007-11-01 至 2025-12-31，较早数据用于预热。每个代码的原始响应可在 `data_cache/` 的 CSV 中无损还原，首行记录 UTC 抓取时间。程序使用 SPY 的日线日期并要求该日历上的各项行情齐备。
- **样本**。IS 为 2014-01-02 至 2019-12-31，OOS 为 2020-01-02 至 2025-12-31。OOS 延续进入样本外前的组合，允许按固定窗口使用届时已公布的历史。基准为首个回测交易日开盘买入并持续持有 SPY，初次买入承担相同费用。超额 Sharpe 使用 BIL 的日总回报。
- **复权**。用 Yahoo Finance 提供的 `Adj Close / Close` 统一乘以每日开、高、低、收，得到拆股及现金分派复权的总回报口径。成交份额以相同复权单位记账。
- **信号和成交**。月末交易日收盘后计算信号。日低、高均值使用刚结束月份的交易日，包含信号日。下一个交易日按开盘价估算成交数量，当日收盘仅用于日末估值。买卖各扣 5 bps 手续费与 5 bps 滑点。先卖后买，若扣费后现金不足则同比例缩减买量。支持零碎份额，剩余现金按零利息处理。
- **口径**。换手率为双边开盘成交名义金额除以开盘组合价值并按 252 个交易日年化。交易次数按有成交的代码和方向计数。程序在终端末行输出 `RESULTS_JSON`。

## 防前视自查

- **信号滞后**。校准情景、买卖区间及 BIL 折现只取截至信号日的收盘数据。次一交易日开盘价进入成交函数，成交量计算不读当日收盘。检查时扰动切点后的行情，比较切点前已生成的目标权重和日收益。
- **数据发布时间**。使用美国市场的日线，信号统一在月末收盘后生成。BIL 折现取已收盘的历史价格，无需估计宏观序列的首次发布时间。BIL 日收益仅在计算当日超额收益时使用。
- **拆股和分派调整**。各资产的区间、折现及历史收益使用价格比值；发生在信号日以后的共同复权乘数会在各资产内部抵消。通过缩放既往价格检查了权重和收益的不变性。供应商回补和修订仍可能改变历史价格比值。
- **IS／OOS 分离**。默认参数固定；敏感性函数接收截断到 IS 的行情。检查了单独运行 IS 与完整运行中的 IS 日序列是否一致。

## 稳健性与复跑

共运行 4 个参数或模型组合（`PARAM_COMBOS_TRIED: 4`）。正式结果始终使用 60 个月 MEM 参数。仅在 IS 检验 48 和 72 个月 MEM 窗口，并使用相同 60 个月情景和风险厌恶系数检验直接采用信号日收盘价的替代方案。

在本目录运行：

```bash
/workspace/investment-system/strategies/.venv/bin/python strategy.py
```

## 已知缺陷与局限

- 无独立非作者审查
- ETF 池是事后固定的，包含已存续并具有长历史的基金。存在存续与资产配置选择偏差。IS／OOS 是回溯划分，缺少预注册的前瞻检验。
- 过去一个月的日高、低均值反映了区间内的价格路径与波动，也会受趋势和分派影响，无法提供某一时刻的盘口深度、价差或可成交数量。用线性规划检查默认样本，硬区间在各次调仓均无可行解。模型价格由带惩罚的松弛问题估计，输出 `MEM_BAND_SLACK` 展示越界程度。
- 共同的分位数畸变函数校准的是边际价格。该回测没有构造或检验跨资产的联合风险中性测度，也没有复现论文的有界 MEM、指数效用、原股票样本或独立单期试验。[论文](https://arxiv.org/abs/2507.07053)
- 月度情景使用有限历史估计，收益均值和协方差会受结构性变化影响，仅做多约束仍可能形成集中配置。BIL 是短期国债总回报代理，含基金费用与价格波动。
- 复权价格和分派记录可能由 Yahoo Finance 事后修订。快照记录的是下载时间，缺少历史版本和原始交易报价。分派再投资与零碎份额采用复权序列近似。若 yfinance 内部行情接口发生变化，重新抓取可能需要更新下载模块。
- 开盘统一成交、固定费用和滑点简化了开盘竞价、冲击、价差、容量、部分成交和结算过程。卖出款视作立即可用于买入，税费与现金利息未建模。


## 审查说明

进入仓库前的审查为作者（Codex）自审，不是独立第三方审查。审查记录见 REVIEW_codex_self.md。
