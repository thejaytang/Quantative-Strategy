# 1011_ optimizing_sparse_mean_reverting_portfol

已回测，待审查。策略在固定美股池里构建稀疏多空价差，等待整个篮子偏离自身均衡后入场。信号取决于篮子价差的时间序列。

## 论文与实现

**Optimizing Sparse Mean-Reverting Portfolio**，Sung Min Yoon，2024。许可为 arXiv 非独占分发许可 1.0。 [arXiv 原文](https://arxiv.org/abs/2406.17155) · [许可](https://arxiv.org/licenses/nonexclusive-distrib/1.0/)

论文对时间序列水平值应用 Box–Tiao VAR(1) 可预测性指标，加入最低方差与稀疏性要求，并用半定规划松弛和主特征向量恢复篮子。实证使用 2010-01-04 至 2020-02-28 的标普 500 个股期权隐含波动率，从剔除缺失值后剩下的 448 只股票中随机选 12 只。2010–2018 年用于估计，2019 年至 2020 年 2 月为日频测试。稀疏例使用 5 只股票。论文将隐含波动率视为可由期权篮子合成，以 Jurek–Yang 连续调仓规则和按合约计费来比较稀疏与非稀疏篮子。 [论文第 2–5 节](https://arxiv.org/html/2406.17155v1)

本研究采用 C431 的公开行情适配。每月首个交易日用截至前一交易日收盘的 252 个对数价格水平，估计同期协方差及前向一阶交叉协方差。候选篮子穷举固定股数的支持集。在每个支持集的零和子空间里，取可预测性比率最小的广义特征向量，再按绝对权重之和归一。用 1% 的价差水平标准差下限及 2–63 个交易日的 AR(1) 半衰期筛选候选，选择合格候选里可预测性最低的篮子。这个筛选法每个支持集只检查一个最优方向。没有合格篮子时，当月不开新仓。

目标毛敞口为权益的 75%，开仓时多空美元等额。收盘价差达到拟合均值上方或下方 2 个标准差时，择向做空或做多篮子。持仓使用开仓信号对应的篮子与均衡，直到收盘达到或穿越均值，或达到 63 个持仓交易日。持仓期内复权单位固定，月度更新用于后续开仓。持有期间价格变动可使净敞口偏离零。

## 开源同类实现

- **ArbitrageLab**（BSD-3-Clause）。阅读了 `sparse_mr_portfolio.py` 的 Box–Tiao、贪心搜索、带方差下限的 SDP 及 OU 半衰期模块。参考了把可预测性优化与半衰期评估分开处理的做法。本实现保留前向交叉协方差，用固定支持集枚举和零和广义特征问题替代 SDP，并增加独立的逐日成交模拟。 [源代码](https://github.com/hudson-and-thames/arbitragelab/blob/master/arbitragelab/cointegration_approach/sparse_mr_portfolio.py) · [文档](https://hudson-and-thames-arbitragelab.readthedocs-hosted.com/en/latest/cointegration_approach/sparse_mr_portfolio.html) · [PyPI](https://pypi.org/project/arbitragelab/) · [许可](https://github.com/hudson-and-thames/arbitragelab/blob/master/LICENSE.txt)
- **Maurits Brinkman 的 `quant-stuff`**（MIT）。阅读了用 Yahoo 复权股票价格做稀疏篮子的 `greedy_search.py`。参考了在股票价格水平上搜索篮子的做法。本实现逐月用过去窗口拟合、枚举所有固定规模支持集、筛选方差与半衰期，并推迟成交。 [源代码](https://github.com/MauritsBrinkman/quant-stuff/blob/main/greedy_search.py) · [许可](https://github.com/MauritsBrinkman/quant-stuff/blob/main/LICENSE)
- 未找到 Yoon 的官方实现或原样复现包。检索词包括 `2406.17155 Sung Min Yoon GitHub code replication`、`sparse mean reverting portfolio Box Tiao Python`、`PyPI sparse mean reverting portfolio` 和 `QuantConnect Quantopian sparse mean reversion Box Tiao`。上述两个实现均只参考方法，代码独立编写。

## 数据、执行和时序自检

- **数据与样本。** 通过 yfinance 读取 Yahoo Finance 的免费美股日线。12 只股票覆盖消费、银行及能源。SPY 为买入持有基准，BIL 的同期总回报仅用于超额 Sharpe。2010–2011 年为预热数据，2012–2018 年为 IS，2019–2025 年为 OOS，按实际交易日计量。缓存保留 yfinance 原始表的 CSV 及 UTC 抓取时间。 [Yahoo Finance](https://finance.yahoo.com/) · [yfinance 下载文档](https://ranaroussi.github.io/yfinance/reference/api/yfinance.download.html)
- **信号延迟与成交数量。** 信号用当日收盘生成，默认延迟 1 个交易日，按下一交易日开盘估值、定量与成交。日末收盘只用于盯市和生成新信号。先计上一收盘的空头借券费，再检查开盘抵押，抵押不足时用当日开盘价平掉原仓。开仓和退出均以开盘市值计算每条腿的费用和周转额；全期末尾按收盘盯市，未强制平仓。
- **数据可用时间。** 股票日线仅在收盘后用于拟合与信号，成交日仅用当时的开盘价及已有持仓。没有基本面、成分变更、宏观发布时间或异时区收盘信号。BIL 只用于事后绩效计算。
- **拆股与复权。** `auto_adjust=True` 将开盘及收盘统一为拆股及分红复权口径。Yahoo 对普通分红的回溯调整使用除息前收盘价。对数价格用拟合窗均值去中心。同一股票在整个历史前缀乘同一个常数时，价差信号、开盘名义金额和盯市保持不变，成交数量按同一口径缩放。仍依赖 Yahoo 对历史公司行动记录的准确性。 [Yahoo 复权方法](https://help.yahoo.com/kb/SLN28256.html) · [yfinance 下载文档](https://ranaroussi.github.io/yfinance/reference/api/yfinance.download.html)
- **IS/OOS 隔离。** 默认设置在查看结果前固定。滚动估计只使用当时已有行情，OOS 继续同一逐日流程并承接前期持仓。OOS 回报以 IS 最后一个收盘的权益为起点。敏感性和成本试验只运行到 IS 结束，不根据试验选择主规格。

自检对比了完整输入和删去 OOS 行的输入，得到相同的 IS 路径。逐只股票按不同常数重标复权价格后，成交、周转和回报在数值误差范围内一致。扰动首次成交日收盘价后，开盘成交数量、现金和周转保持一致。逐笔成交检查覆盖现金、空头抵押及费用恒等式。

佣金与滑点各按单边成交金额的 5 bps 计入，空头借券假设为年化 50 bps、按实际日历天数计提。以现金和空头抵押检查限制成交，闲置现金无息。周转是每日成交额除以交易前权益后加总。`n_trades` 统计实际执行的单条腿，开仓、减仓或平仓各自计数。基准使用相同的交易费及滑点，首日开盘买入 SPY 并持有。

## 复跑与稳健性

```sh
/workspace/investment-system/strategies/.venv/bin/python strategy.py
```

`PARAM_COMBOS_TRIED: 6`。含一组正式规格及五组仅 IS 的比较：篮子大小分别改为 4 或 6，入场阈值分别改为 1.75 或 2.25，另将佣金和滑点各翻倍。结果由脚本直接打印，正式输出使用 `config.yaml` 的主规格。

## 已知缺陷与局限

- 无独立非作者审查
- 股票池是事后确定的存续大盘股，既非逐日历史标普 500 成分，也未纳入退市、停牌或无法借券的历史股票，存在幸存者和资产池选择偏差。
- 回顾性样本及拆分均未预注册，OOS 是时间顺序检验。股票与时期选择可能受事后信息影响，OOS 不能代表实时前瞻检验。
- 权重来自美国上市股票的复权价格，论文实证来自个股期权隐含波动率。期权合成、期限与行权价、对冲、合约成本、原论文样本与连续 Jurek–Yang 调仓均未复现。本结果只检验股票适配版。 [原论文](https://arxiv.org/abs/2406.17155)
- 每个支持集仅保留最低可预测性方向，再筛选价差方差和半衰期，可能遗漏同一支持集里的合格方向。窗口内半衰期不保证真实平稳或样本外收敛。行业相关性、模型选择误差和结构突变均可能使价差持续漂移。
- 所有腿按同一交易日的日线开盘价估值及模拟成交，假设可分割、足量、同步执行；未建模停牌、冲击、税费、券源及变动借券费。抵押与借券费计提是简化模型，盘中追加保证金未模拟。
- 复权价格以合成单位模拟再投资与空头分红负担，未单列实际派息日现金流或复杂公司行动。Yahoo 历史行情可修订，当前快照无法重现首发记录。缓存中的抓取日期可用于核对数据版本。
