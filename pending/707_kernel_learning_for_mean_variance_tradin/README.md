# 707_ kernel_learning_for_mean_variance_tradin

## 思路与论文

通过近期多资产收益路径学习 ETF 的周度权重。高斯径向基核衡量两条路径的相似度。模型用历史持有期的资产收益构造损益特征，联合估计策略损益的均值与方差，再通过带正则项的线性方程求得权重函数。权重投影到非负且总和至多为 1 的集合，剩余资金留作零息现金。

- *Kernel Learning for Mean-Variance Trading Strategies*，Owen Futter、Nicola Muca Cirone、Blanka Horvath，2025。 [arXiv:2507.10701](https://arxiv.org/abs/2507.10701)
- 原文第 2–3 节在再生核希尔伯特空间中以损益特征表示动态头寸，优化终值损益的均值、方差与策略范数。第 4 节先模拟有路径记忆的漂移，再用 Databento 的 MSFT 五分钟行情做实验，训练期为 2020–2023 年，测试期为 2024 年初至 2025 年 3 月。该实验将未来价格变动和噪声组合成已设定预测能力的合成信号，用于比较方法。第 5–6 节比较了截断签名及签名核，并讨论了路径尺度、正则项、数值稳定性和 Gram 矩阵随样本数二次增长的开销。原文把交易摩擦写入目标函数列为后续研究。 [论文全文](https://arxiv.org/html/2507.10701v1)
- 本实现采用 C271 的日频 ETF 改写。每周只有一个持有区间，令 `x_i` 为决策日的多资产日收益路径、`r_i` 为之后已结束的开盘至开盘收益向量。损益 Gram 矩阵元素为 `k(x_i, x_j) * (r_i · r_j)`，用中心化协方差和正则项求解均值–方差目标。相似度在每次训练窗口内按特征标准差缩放。连续时间积分简化为单区间收益，签名核简化为固定长度路径上的 RBF。头寸投影与费用只作用于回测执行。策略输入均为实际历史行情。

## 「开源同类实现」

- `sig-trading`（MIT），第三方对论文所比较的 Futter 等人 2023 年方法的实现。阅读了 `TradingStrategy.fit`、`trade` 和 `compute_pnl`，借鉴以路径特征表示头寸、用后续价格变动计算损益的结构。这里把截断签名与显式矩估计改为 RBF 损益 Gram 矩阵，采用滚动训练和次日开盘撮合。 [仓库](https://github.com/gaetanX21/sig-trading) [核心实现](https://raw.githubusercontent.com/gaetanX21/sig-trading/main/src/trading_strategy.py)
- `sigkernel`（Apache-2.0），论文使用的签名核库。阅读了 `SigKernel.compute_Gram`，了解路径批次与逐步核计算的结构。这里使用固定维度路径的 RBF 与 CPU 上的对称线性求解。 [仓库](https://github.com/crispitagorico/sigkernel) [核心实现](https://raw.githubusercontent.com/crispitagorico/sigkernel/master/sigkernel/sigkernel.py)
- `KSig`（Apache-2.0），论文列举的 GPU 签名核组件。其接口把逐点相似度扩展到序列签名。本策略直接对按时间排序的路径向量计算相似度。 [仓库](https://github.com/tgcsaba/ksig)
- `scikit-learn`（BSD-3-Clause），直接调用库的 `rbf_kernel` 计算训练及预测相似度，其公式作用于整条标准化路径。损益矩阵、拟合与撮合代码为独立编写。 [RBF 接口](https://scikit-learn.org/stable/modules/generated/sklearn.metrics.pairwise.rbf_kernel.html) [PyPI](https://pypi.org/project/scikit-learn/)
- 原文专属公开复现包、QuantConnect/Quantopian 完整复刻与策略专属 PyPI 包均为 `none found`。检索词包括 `"Kernel Learning for Mean-Variance Trading Strategies" Futter github code replication`、`"2507.10701" implementation github QuantConnect Quantopian PyPI`、`"signature trading" "Futter" github implementation code portfolio`、`"kernel ridge regression" portfolio QuantConnect Quantopian RBF strategy backtest ETF`、`site:pypi.org signature kernel sigkernel ksig`。

## 数据与执行

- 通过 yfinance 下载 SPY、QQQ、IWM、TLT 的日线，以及用于超额 Sharpe 的 BIL。行情与抓取时间缓存在 `data_cache/`。下载起点为 2008-01-02，绩效区间为 2014-01-07 至 2025-12-31。IS 截至 2020-12-31，OOS 自 2021-01-01 起，两个区间共享连续持仓过程。SPY 买入持有基准从同一绩效起点开盘建立，初始买入也扣成本。
- 使用 Yahoo 的拆股口径日线。按除息日开盘价将该日现金分配再投资，向前构造一致的开盘与收盘总收益序列。缓存保留原始开盘价、收盘价与每份现金分配合计额。使用同一价格口径计算信号、持有期收益和估值。除息日再投资是建模假设，真实现金发放日、税费、市场冲击及交易量约束会影响结果。 [yfinance 下载接口](https://ranaroussi.github.io/yfinance/reference/api/yfinance.download.html)
- 每周首个交易日收盘决策，默认下一个交易日开盘成交。调整组合所需数量由成交日开盘市值、目标权重和可用资金决定，单边佣金 2 个基点、滑点 3 个基点，按开盘成交名义金额分别计提。允许零碎的总收益份额，现金保持非负。收盘价仅用于收盘估值及后续决策。
- 资产池按今天仍存续的宽基和国债 ETF 固定回溯，存在事后筛选与幸存者偏差。三只股票 ETF 的暴露重叠，四只基金也难以代表其他地区和资产类别。

## 前视检查与稳健性

- 信号路径止于决策日收盘，训练标签只用在该收盘前已到达结束日开盘的历史区间，成交时只读该期开盘值。信号使用历史行情，BIL 只用于同期绩效统计。当天分配在除息日开盘记入收益口径。
- Yahoo 的拆股比例对过去同一份额区间的价格和每份现金分配作等比调整，收益比值与按市值计算的权重对这一尺度不敏感。开盘总收益序列的构造只用当日开盘、当日分配和此前累计因子。历史供应商修订仍可能改变重跑结果。
- 四十日路径、二百六十周训练窗口与其余默认值预先固定。每次标准化和拟合都在已结束的滚动样本上进行。到了 OOS，模型可以学习此前已结束的 OOS 区间，超参数固定。所有敏感度运行均止于 IS 末日。
- 自查中截断 OOS 后重算，IS 权重逐期相同。改动成交日收盘价及后续行情，该笔成交的目标与数量口径保持一致。对单只 ETF 价格及现金分配同时等比缩放，权重和日度收益保持一致。逐笔复算确认现金余额非负。
- `PARAM_COMBOS_TRIED: 6`。含官方默认组合、30/50 日路径、0.002/0.008 正则项，以及佣金和滑点同时翻倍。五个敏感度组合逐一更改一项设置，结果只在脚本输出中报告。
- 周度收益分布、资产相关性及路径相似度会随市场状态变动。训练目标使用未扣费收益，实测仍可能受换手拖累。历史周度观察数有限，重复使用同一历史会产生研究选择偏差。

## 复现

```bash
/workspace/investment-system/strategies/.venv/bin/python strategy.py
```

输出包括行情抓取时间、复权口径、IS 稳健性、策略与 SPY 分段指标及末行 `RESULTS_JSON`。`turnover` 为年化买卖名义金额之和相对成交前组合市值，`n_trades` 为有模拟成交的标的笔数，`sharpe_excess` 使用每日收益减去 BIL 日收益后计算。运行状态为已回测，研究结论待审阅。


## 审查说明

进入仓库前的审查为作者（Codex）自审，不是独立第三方审查。审查记录见 REVIEW_codex_self.md。
