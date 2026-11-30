# 1075 原油多因子分位数回归

研究用途。已回测，待独立审查。

## 来源与思路

Econometric Model Using Arbitrage Pricing Theory and Quantile Regression to Estimate the Risk Factors Driving Crude Oil Returns，Sarit Maitra, Vivek Mishra, Sukanya Kundu, Manav Chopra，2023。arXiv v2 采用 CC BY-SA 4.0。[原文](https://arxiv.org/abs/2309.13096) · [全文](https://arxiv.org/pdf/2309.13096)

原文第 3–5 节使用五年月频数据估计 WTI 现货超额收益的同期因子暴露，以三个月期美债作为无风险参考、SPY 作为股市代理，并以条件中位数为基准分析其他分位数。作者还检验异方差、序列相关及参数稳定性，并针对 2020 年 4 月和 5 月的极端残差加入事件哑变量。原文报告了非正态残差和异方差，结论也指出短样本会限制对部分因子关系的解释。参见[原文第 3–7 节](https://arxiv.org/pdf/2309.13096)。

本策略保留多因子线性条件分位数、超额收益和因子变化量。每月拟合最近 24 个已结算的月度样本，预测下一持有区间 USO 相对 BIL 的对数超额收益中位数。预测大于零时持有 USO，其余时间持有零利息美元现金。标签采用两次预定执行日的开盘总回报价格，回归只纳入终点开盘已发生的样本。模型在每个训练窗内独立标准化，基准分位数回归无正则化，全程固定持仓阈值和超参数。

输入为 SPY 相对 BIL 的月度对数收益、XLI 相对 SPY 的月度对数收益、VIX 月度对数变化、5 年减 3 个月美债利差月度变化、5 年盈亏平衡通胀率的月度变化，以及 USO 的 12 个月对数动量。XLI 相对表现和盈亏平衡通胀率分别代理工业景气和通胀预期。允许的 FRED CSV 端点曾对所试工业生产历史版本参数返回同一份修订后数据，故采用市场价格代理，避免用修订后统计拟合过去的信号。

## 开源同类实现

- 论文专用代码或复现包：none found。检索使用 `"2309.13096" github code replication Maitra`、`"Econometric Model Using Arbitrage Pricing Theory" quantile regression replication`、`crude oil quantile regression rolling forecast GitHub QuantConnect Quantopian PyPI`。
- statsmodels 官方分位数回归教程（BSD-3-Clause）用 Engel 数据展示条件中位数和多分位拟合，方法接近原文。其同样本拟合和显著性展示用于解释，本实现改用逐月前推预测，不移植代码。[教程](https://www.statsmodels.org/stable/examples/notebooks/generated/quantile_regression.html) · [许可](https://github.com/statsmodels/statsmodels/blob/main/LICENSE.txt)
- scikit-learn 官方分位数回归教程（BSD-3-Clause）展示分位数与均值目标的区别，并以 `alpha=0` 用线性规划求解分位数。策略调用现有的 `QuantileRegressor` 接口，用真实月度标签和仅依赖训练窗的标准化替换教程的合成数据与同样本示例。未复制示例代码。[教程](https://scikit-learn.org/stable/auto_examples/linear_model/plot_quantile_regression.html) · [源码及许可](https://github.com/scikit-learn/scikit-learn/blob/main/COPYING)

## 数据、时间与执行

- Yahoo Finance 经 yfinance 提供 USO、SPY、XLI、BIL 和 `^VIX` 日线。FRED CSV 提供 DGS5、DGS3MO 和 T5YIE。请求开端为 2007-06-01，用于特征和训练预热。报告样本为 2014-01-02 至 2025-12-31。IS 截至 2019-12-31，OOS 从 2020 年首个交易日开始，沿用此前的头寸。USO 买入持有作为基准，在报告首日开盘进入并计入同样的单边费用。[DGS5](https://fred.stlouisfed.org/series/DGS5) · [DGS3MO](https://fred.stlouisfed.org/series/DGS3MO) · [T5YIE](https://fred.stlouisfed.org/series/T5YIE)
- 每月首个交易日收盘形成信号，下一交易日开盘成交。VIX 使用上一证券交易日的收盘，以覆盖可能晚于 ETF 的收盘时间。每条 FRED 收益率观测推迟 7 个自然日才可用，只向前取最新可用的观测，且观测日距信号日最多 14 个自然日。期限利差的两端来自同一观察日。
- yfinance 以 `auto_adjust=True` 返回统一的拆分及分红复权价格。执行量由成交日开盘价格和开盘前现金决定，费用按成交金额收取。单边佣金 5 基点，另加单边滑点 5 基点；买入时事先预留两项支出。模拟使用复权份额和零利息现金，无融资产生。期末按收盘计价。`sharpe_excess` 扣除 BIL 日总回报，换手为相对成交前市值的单边名义金额之和按 252 个交易日年化。
- FRED 保留原始响应字节，Yahoo 保留 yfinance 返回的完整表的首次 CSV 序列化。缓存位于 `data_cache/`，每份 CSV 首行记录 UTC 抓取时间。相同参数可直接使用缓存复算。下载只允许 FRED 和 Yahoo Finance 行情主机。

```bash
/workspace/investment-system/strategies/.venv/bin/python strategy.py
```

## 参数与前视自查

`PARAM_COMBOS_TRIED: 6`。默认组合为 24 个月与 0.50 分位。IS 敏感性分别使用 18、30 个月的训练窗与 0.45、0.55 分位，每次改变一项。另在 IS 将佣金和滑点各加倍。正式结果始终使用默认组合，替代组合只运行到 IS 截止日。

- 信号滞后和数据可用时间：检查成交日严格晚于信号日，回归训练标签的退出开盘已到达，FRED 和 VIX 均遵循上述延迟。用截断到 IS 的数据重建特征与已成熟标签，检查前缀与完整输入一致。
- 拆分及复权：信号只用同一标的的相对价格变化；复权单位价格的共同缩放会由份额或价格比抵消。用 USO 2020 年 4 月 29 日一拆八的反向拆分检查复权行情连续性。[发行人公告](https://www.sec.gov/Archives/edgar/data/1327068/000117120020000310/i20281_uso-8k.htm)
- IS/OOS：默认参数预设，IS 变体独立截断。OOS 逐月使用当时已结束的样本更新系数，保留时间先后次序。

## 已知缺陷与局限

- 无独立非作者审查
- USO、BIL、SPY 与 XLI 均为事后固定的存续标的，存在代理选择和存续偏差。IS/OOS 边界为事后设定，期间包含论文已经讨论的疫情冲击。OOS 是历史逐期推演，未经历前瞻部署。
- USO 的期货展期、抵押品利息、费率和合约安排会令收益偏离 WTI 现货，2020 年合约安排曾变动。XLI 还含股市估值风险，盈亏平衡通胀率还受风险溢价和流动性影响。
- 省略原文的货币、失业率、汇率、能源价格、政策及地缘不确定性和疫情因子，也省略 PCA、分位数归一化、事件哑变量、因果影响、结构稳定性等诊断。原文的同期暴露无法单独证明预测能力。短滚动窗对异常样本、制度变化和共线性敏感，单一标的也容易出现大幅回撤。
- 复权总回报数据隐含分配再投入。Yahoo 和 FRED 历史行情可能有事后勘误。FRED 的固定延迟用来覆盖常规发布时差，CSV 快照没有每条观测的逐日历史版本。
- 模拟允许任意小数份额，按开盘日线加固定滑点成交，未模拟开盘竞价、冲击成本、容量、限价拒单、实际结算时滞或税费。现金不计息，BIL 则含基金费用和市场价波动。
