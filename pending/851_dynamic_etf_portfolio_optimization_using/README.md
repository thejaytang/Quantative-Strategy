# 851_ dynamic_etf_portfolio_optimization_using

研究策略，已回测，待 Gatekeeper 审查。使用多期限下行风险预测动态配置股票行业、海外股票、美国国债和黄金 ETF。

## 论文来源与取舍

Dynamic ETF Portfolio Optimization Using enhanced Transformer-Based Models for Covariance and Semi-Covariance Prediction(Work in Progress) — Jiahao Zhu, Hengzhi Wu（2024），CC BY-NC-SA 4.0。[arXiv 摘要页](https://arxiv.org/abs/2411.19649) · [全文](https://arxiv.org/html/2411.19649v1)

原文先按存续年限和近三年收益筛选申万一级行业相关 ETF、国际指数基金和货币市场基金，再把滚动协方差及半协方差矩阵的下三角压缩输入 Transformer。文中比较了标准 Transformer、Autoformer、Reformer 和 Informer，以对称性及非负特征值约束预测，并在重建矩阵后裁剪负特征值。评估包括矩阵预测误差、相对历史矩阵基线的组合表现和 Sortino 比率。第 4.1 节给出的数据跨度为 2022-03-21 至 2024-03-21，却给出 2022-03-12 至 2024-02-12 的训练期和 2024-02-12 至 2024-03-12 的测试期。精确窗口及调仓频率保密，正文未给出可复现的基金清单及成交成本规则。数据声明所链接的是标普 500 财报电话会议资料，页面未见明确许可证。[论文的数据声明所链接的仓库](https://github.com/GeminiLn/EarningsCall_Dataset)

本实现保留滚动风险矩阵、下三角向量化、预测后半正定处理和用预测矩阵配置 ETF 的思路。以零收益为下行阈值，对截断后的各资产收益求外积均值。用过去 5、21、63 个交易日的半协方差共同预测未来 21 个交易日的半协方差。多输出岭回归使用历史特征与已结束的预测窗口作为训练样本，按每 5 个交易日取样，最多回看 756 个交易日，采用固定正则强度。反向填充对称矩阵后，将负特征值裁为零，并向对角矩阵收缩 10%。以该矩阵做全投资、无杠杆、无卖空的最小半方差优化，单只 ETF 的目标权重上限为 25%。这是跨资产线性预测的简化研究，未复刻原文神经网络、样本基金筛选、总协方差对照或 Sortino 实验。

## 开源同类实现

- PyPortfolioOpt（MIT）。阅读其 `semicovariance` 的阈值截断和矩阵二阶矩计算。原文以均值说明阈值，本实现固定阈值为零，在滚动历史矩阵之上另外做前向预测及对角收缩。矩阵运算、优化和执行均独立实现。[源文件](https://github.com/PyPortfolio/PyPortfolioOpt/blob/main/pypfopt/risk_models.py) · [许可证](https://github.com/PyPortfolio/PyPortfolioOpt/blob/main/LICENSE) · [PyPI](https://pypi.org/project/pyportfolioopt/)
- Autoformer 官方骨干（MIT）。阅读模型的历史趋势／季节分解、解码器历史片段及未来占位方式。它是原文比较的通用预测架构，本实现用显式界定的历史特征与标签拟合岭回归，未移植骨干或使用其数据、代码和权重。[源文件](https://github.com/thuml/Autoformer/blob/main/models/Autoformer.py) · [许可证](https://github.com/thuml/Autoformer/blob/main/LICENSE)
- CovRegpy（PyPI 标示 CC BY-NC 4.0）。查阅 DCC 文件作为动态矩阵预测的补充参考。本实现使用截断收益的多期限矩阵回归，未采用逐资产 GARCH 或 DCC 似然，未复用代码。[源文件](https://github.com/Cole-vJ/CovRegpy/blob/main/CovRegpy_DCC.py) · [PyPI 及许可证声明](https://pypi.org/project/CovRegpy/)
- QuantConnect Sortino 研究笔记介绍页（页面未列明笔记本许可证）。仅阅读公开说明，确认其月度滚动配置针对策略收益序列。本实现预测 ETF 的下行风险矩阵，使用权重上限和单独的开盘成交仿真，未采用平台的代码、数据或模型权重。[公开说明](https://www.quantconnect.com/research/15928/sortino-portfolio-optimization-with-alpha-streams-algorithms/)
- 查找论文的完整复现包，检索了 `"2411.19649" github Zhu Wu covariance code replication`、`"Jiahao Zhu" "Hengzhi Wu" "semi-covariance" code github ETF Transformer`、`rolling covariance sector ETF research notebook QuantConnect Quantopian` 及 PyPI 的 `PyPortfolioOpt`、`CovRegpy`。未发现该论文的专用复现包或作者 ETF 模型代码。

## 数据与回测设置

- 仅使用 Yahoo Finance 的公开日行情与公司行动，由 yfinance 读取。固定池为 XLB、XLE、XLF、XLI、XLK、XLP、XLU、XLV、XLY、EFA、IEF、GLD，均于预热期之前已上市。BIL 总回报用作超额夏普的短期国债代理，等权组合用相同 ETF、调仓时钟和成本作为比较基准。首次拉取以带 UTC 获取时间的 CSV 保存 yfinance 返回的完整原始行情表，后续运行复用同一快照。
- 2008 年起预热，回测为 2012-01-03 至 2025-12-31。IS 截至 2019-12-31，OOS 自 2020 年首个交易日起。IS 内按时点滚动拟合，进入 OOS 后固定用截至 IS 末日的系数及标准化统计量，输入风险矩阵仍随公开日行情更新。跨分割点延续原有仓位。
- 每月首个交易日开盘成交。信号只用上一交易日收盘及以前的信息，数量按开盘市值和开盘价格确定。按每笔成交名义金额收取 5 基点成本及 5 基点滑点。买卖以同一开盘价建模，并按成本与滑点后的资金约束求解。闲置现金收益设为零。
- 使用 Yahoo 的拆分归一化开盘价、收盘价和按除息日列示的现金分配数据。持有隔夜的资产按 `(开盘价 + 当日分配) / 前收盘价` 计回报，日内按 `收盘价 / 开盘价` 计回报。分配对原有仓位在除息日开盘按模型再投资，开盘新买入不获得已除息分配。信号只使用两段回报相乘得到的收盘到收盘总回报。
- 换手以买卖双边成交总额除以当日开盘前成本组合市值，并按交易日年化，计入首次建仓。交易次数按单只 ETF 的有效成交笔数统计。夏普与超额夏普分别以组合日收益和扣除同期 BIL 日收益后的序列估计。

在本策略目录内运行

```bash
/workspace/investment-system/strategies/.venv/bin/python strategy.py
```

## 稳健性与前视自查

- `PARAM_COMBOS_TRIED: 4`，含配置中的正式 Ridge 规格、两个 IS 正则强度敏感性情景，以及只用过去 63 个交易日样本半协方差的 IS 对照。等权基准是固定规则，未用于参数选择。正式规格预设，其他情景仅使用 IS 行情和收益。
- 信号与成交。预测和优化的输入截至上一交易日收盘，成交数量只使用开盘报价与开盘前仓位，成交日收盘只计入当日收盘估值。
- 数据可用时间。模型仅使用已收盘的日行情。除息日现金分配用于总回报计算，BIL 同日回报只在事后计算绩效指标。没有按观察日冒充发布日期的宏观序列。
- 拆分与调整。拆分归一化只通过各标的相邻价格与分配的比值进入模型和仿真，后续同比分母归一化本身不改变过去的收益。成交数量公式不使用由成交日收盘计算的复权系数。
- IS/OOS。每次训练只使用标签完整结束的历史训练行。OOS 冻结于 IS 的拟合边界，敏感性运算在时间和数据上均截于 IS。

## 已知缺陷与局限

- 无独立非作者审查
- 固定 ETF 池于事后构造，包含目前可获得长历史的现存基金，无法涵盖当时全部已清盘或合并基金，存在幸存者及选池偏差。
- IS/OOS 分割是回顾性的，三个 IS 对照只能说明有限的局部敏感性。没有多市场或跨时期的独立前瞻复跑，也没有估计模型或绩效差距的置信区间。
- 开盘用日线报价近似全部按时成交，允许分数份额、同一开盘卖出后买入；成本和滑点固定，未建模订单规模、盘口流动性、部分成交、交割期限或税费。除息日再投资简化了现金分配的实际支付日。
- Yahoo 日行情及公司行动采用当前历史快照，可能被补录、修订或出现遗漏。逐日版本、原始公告和实际支付记录未重建。BIL 是有费用和价格波动的 ETF，超额夏普对其定价和分配有依赖。
- 原文的短测试期、未披露窗口、基金清单及成交规则限制了原设定的复现。这里使用不同国家与资产、固定资产池、零阈值、线性预测及固定 OOS 参数，省略原文 Transformer 变体、风险矩阵预测误差对照、总协方差对照与 Sortino 实验。[原论文](https://arxiv.org/abs/2411.19649)
- 下行半协方差是各资产截断收益的二阶矩，组合层面存在盈亏抵销时只是代理指标。训练标签重叠，独立信息量低于训练行数。有限样本和线性模型可能无法捕捉尾部相关性跳升、结构突变及利率冲击。权重上限只约束调仓目标，期间权重会漂移。


## 审查说明

进入仓库前的审查为作者（Codex）自审，不是独立第三方审查。审查记录见 REVIEW_codex_self.md。
