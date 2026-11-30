# 1001 马尔可夫区制切换 VaR 组合保险

研究项目 `JOB-20261125-quant-strategy-burn`，候选 C417，已回测，待审查。

## 论文与策略思路

*Value-at-Risk-Based Portfolio Insurance: Performance Evaluation and Benchmarking Against CPPI in a Markov-Modulated Regime-Switching Market*，Peyman Alipour、Ali Foroush Bastani，2023，CC BY 4.0。[arXiv:2305.12539](https://arxiv.org/abs/2305.12539) · [许可](https://creativecommons.org/licenses/by/4.0/)

原文第 2–4 节用两状态连续时间马尔可夫链调制风险资产的几何布朗运动，各状态有自己的漂移和波动率，无风险资产按固定利率增长。作者用特征函数和 FFT 求合计对数收益的左尾分位数，按折现底线以上的安全垫和风险资产相对无风险资产的尾部损失确定风险敞口。第 6 节使用给定区制参数、4% 固定利率和一年期限生成蒙特卡洛路径，比较日、周、月调仓以及 90%、95%、99% 的置信水平。该实验没有历史资产样本，也没有待取得的专有市场数据。作者指出受限 CPPI 在多数模拟场景下表现更稳健，并提出用跳跃项和灵活底线改进模型。[原文第 2–7 节](https://arxiv.org/pdf/2305.12539)

本实现保留两状态条件收益分布、动态 VaR、底线和初始风险权重匹配的 CPPI。默认按 252 个交易日的 SPY 总回报重新拟合带区制均值与方差的离散高斯马尔可夫模型。用信号日收盘的过滤概率和转移矩阵推演 21 个交易日，通过递推计算各状态累计停留天数的概率，将对应的条件正态分布混合，求 5% 左尾分位数。拟合失败时，用同一窗口的单状态正态分位数，并输出回退次数。

每年首个调仓信号把组合价值的 100% 设为该年 12 月 31 日的名义底线。按信号时可得的短端利率折现，以安全垫占比除以相对现金的损失分位数，得到 SPY 目标权重，并限制在 0 到 100%。安全垫用尽时，目标权重归零。CPPI 每个年度周期用同一个模型信号匹配 VBPI 的起始权重，再固定该年度的乘数，以自己的安全垫调仓。两条路径都采用相同的资金和成交假设。

## 开源同类实现

用论文全名、`2305.12539 VBPI MATLAB replication`、`VBPI portfolio insurance GitHub Python`、`CPPI portfolio insurance PyPI`、`CPPI portfolio insurance QuantConnect Quantopian` 查找作者代码、复现包、教程和笔记本。论文页与搜索结果中，作者的可运行复现包为 `none found`。

- **statsmodels 区制切换教程**（BSD-3-Clause）。阅读了转移矩阵、切换均值和切换方差的示例。通过公开 API 拟合区制，用滚动窗口的终点过滤概率推演未来收益分布，省去教程的全段平滑图和示例数据。[教程](https://www.statsmodels.org/stable/examples/notebooks/generated/markov_regression.html) · [许可](https://github.com/statsmodels/statsmodels/blob/main/LICENSE.txt)
- **AssetManagementToolkit**（查阅时未见明确许可证）。阅读了固定到期 CPPI、风险敞口上限和缺口统计的实现。参考安全垫与底线的分工，独立实现下一期开盘的份额计算与成交费用，配置用可得短端利率和年度重设底线。仅参考思路。[项目](https://github.com/nutdnuy/AssetManagementToolkit) · [CPPI 源码](https://raw.githubusercontent.com/nutdnuy/AssetManagementToolkit/main/src/asset_management_toolkit/allocation/cppi.py)
- **edgetrader CPPI 教程**（查阅时未见明确许可证）。项目说明展示了 EDHEC 风格的风险资产与安全资产分配。本实现以论文的初始风险权重匹配法建立 CPPI 对照，全部成交与计息逻辑独立实现。[项目](https://github.com/edgetrader/constant-proportion-portfolio-insurance)
- **PyInsurance 1.1.5 与 MeridianAlgo 7.1.0**（均为 MIT）。PyPI 示例分别展示带锁定和注资的 TIPP、固定乘数 CPPI。这里采用年度固定名义底线、动态 VaR 和自融资约束，仅参考接口与方法说明。[PyInsurance](https://pypi.org/project/pyinsurance/1.1.5/) · [MeridianAlgo](https://pypi.org/project/meridianalgo/7.1.0/)

## 数据、成交与评估

- **市场与样本**。Yahoo Finance 的 SPY（日度风险资产）与 BIL（超额夏普参照），通过 yfinance（Apache-2.0）获取。FRED 的 DGS3MO（美国三个月期国债恒定期限收益率，美国公共领域，来源要求署名）用作合成美元现金计息和底线折现。[SPY](https://finance.yahoo.com/quote/SPY/history/) · [BIL](https://finance.yahoo.com/quote/BIL/history/) · [yfinance](https://github.com/ranaroussi/yfinance) · [DGS3MO](https://fred.stlouisfed.org/series/DGS3MO)
- **区间**。下载预热行情自 2006-01-01 起，回测配置区间为 2008-01-01 至 2025-12-31。IS 截至 2018-12-31，OOS 自 2019-01-01 起，均按实际交易日计。正式回测是一条连续路径，模型在 OOS 继续按相同规则用当时已有的数据滚动拟合。
- **信号与成交**。默认在每月首个交易日的前一交易日收盘形成信号，月初开盘按当时开盘价和可用资金计算分数份额。费用和滑点分别为每边 2 和 3 bps，按实际成交额扣除。计息基于上一收盘可得利率，按日历时间分为隔夜和日内。BIL 仅作收益参照。合成现金无需下单并受非负约束。
- **价格与公司行动**。使用 `auto_adjust=False` 的 Yahoo 拆股调整口径开盘价与收盘价。SPY 估计收益和 BIL 参照以当日收盘加每份分配额、除以前收盘计算；SPY 的模拟现金在除息日收盘按隔夜份额入账。历史 `Adj Close` 留在原始缓存，模型和成交均弃用该列。yfinance 返回的原表直接写 CSV；FRED 保留下载的 CSV 字节；两者第一行记录实际获取时间。[Yahoo 历史行情口径](https://finance.yahoo.com/quote/SPY/history/)
- **利率发布时间**。H.15 通常于美国东部时间 16:15 发布。每个收盘可用的 DGS3MO 观测日须不晚于两个 SPY 交易日前；遇缺值只沿用已经过滞后门槛的历史观测，最长 10 个日历日。[H.15 发布说明](https://www.federalreserve.gov/releases/h15/)
- **指标**。CAGR、波动率和单边换手按每年 252 个交易日年化。普通夏普以零收益为参照，超额夏普的分子和分母均来自策略减 BIL 的逐日超额收益。成交数为非零 SPY 成交笔数，最大回撤含每段起始价值。`benchmark` 是 CPPI 全样本指标，分段指标另行打印。

## 稳健性与前视检查

`PARAM_COMBOS_TRIED: 4`，包括一个正式规格和三个只运行 IS 的对照。对照分别将左尾概率改为 3.5%、6.5%，或将每边费用和滑点合计提高到 15 bps。论文的 95% 置信水平和月度调仓是默认选择，稳健性结果不参与选择。CPPI 是固定基准，不参与参数搜索。

- 信号时序用信号索引和成交索引的差值约束，VaR 窗口截止信号日收盘。份额求解只接收开盘价、冻结的目标权重、可用资金和费率。当日收盘及分配现金流在成交之后才用于估值。
- 利率可用日期按观测日和配置滞后检查。BIL 当日回报仅用于当日业绩比较。
- 历史数据按拆股口径统一份额，现金分配通过除息日事件处理；模型只读取信号日前及当日的收益。处理不依赖未来分配调整因子。
- 所有稳健性路径在估计和回放之前截取 IS。正式规格在 OOS 固定，过去已实现的 OOS 观察可进入后续滚动窗口。IS/OOS 分界只有统计意义。
- 自检时扰动成交日的收盘价和分配额，两条路径的当日开盘成交规模保持一致；追加经扰动的未来收益后，历史区间的信号和回放结果保持一致。检查了实际样本中的 BIL 反向拆股日，并确认整列 `Adj Close` 缺失时输入收益不变。

在本目录运行：

```bash
/workspace/investment-system/strategies/.venv/bin/python strategy.py
```

## 已知缺陷与局限

- 无独立非作者审查
- SPY 与 BIL 为事后固定、仍存续的美国 ETF，存在市场和产品选择偏差。回溯式 OOS 分界与单一美国市场样本无法替代前瞻检验。
- 日线开盘成交、分数份额、线性成本和除息日收盘入账均为简化。实盘的成交量、价差、冲击、税费、分配到账延迟及现金工具的费用和跟踪误差均未建模。
- Yahoo 行情与 FRED 利率来自当前公开历史快照，历史修订或供应商差错仍可能影响结果。两交易日滞后代理发布时间，无法覆盖补发或更正。恒定期限三个月收益率是现金与一年以内底线折现的近似，无法锁定整个年度的贴现收益。
- 原文连续时间模型、FFT 反演、固定利率、蒙特卡洛路径、日周调仓及 Omega、Kappa 和模拟终值短缺分布均未复现。月度 VaR 使用固定交易日跨度，未随假日和执行延迟修正。两状态正态模型可能在转折期估计不稳，退化后使用单状态回退，尾部、跳跃及危机相关性可能被低估。
- 底线是风险预算目标。月中缺口、低利率下的低股票敞口、利率重定价、交易成本与跌破底线后转入现金都可能削弱保护或错过随后上涨。CPPI 乘数按年度起点匹配，若当时安全垫或匹配权重为零，该年度 CPPI 乘数固定为零。
