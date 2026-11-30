# 1026 跳跃扩散乘数组合保险

研究项目 `JOB-20261125-quant-strategy-burn`，候选 C451，已回测，待审查。

## 论文与策略思路

*On the optimal design of a new class of proportional portfolio insurance strategies in a jump-diffusion framework*，Katia Colaneri、Daniele Mancinelli、Immacolata Oliva，2024。预印本采用 arXiv.org perpetual non-exclusive license。[候选论文](https://arxiv.org/abs/2407.21148) · [全文](https://arxiv.org/html/2407.21148v1) · [许可](https://info.arxiv.org/help/license/index.html)

原文第 2 节用 2006–2013 年标普 500 指数说明固定乘数 CPPI 的缺口风险和现金锁定，乘数为 10，利率固定为 3.5%。第 3–5 节在可以连续交易、无交易成本、无风险利率恒定的非完备市场中，以到期安全垫的 S 型效用为目标。作者用凹化和最坏情形鞅对偶共同求解状态价格密度与风险乘数。第 6 节给定模型参数，对固定负跳跃、Kou 双指数和 Merton 对数正态跳跃分别做数值实验，并扰动跳跃幅度检验缺口风险。历史示例用于说明问题，主要实验为模型路径，无须专有历史数据。一般方程可能无解或有多解，固定跳跃幅度估错时可能跌破底线。[原文第 2–7 节](https://arxiv.org/html/2407.21148v1)

本实现保留固定到期底线、安全垫和推论 6.1 的乘数方程。每个信号日以最近 60 个交易日的 SPY 简单总收益估计负跳频率、负跳幅度与扩散方差。每天的负尾阈值取 2.5% 与此前 60 日下行半标准差的三倍两者中较大值。加一个 252 日内发生一次跳跃的先验观测，跳幅取窗口内最大标记跌幅与 5% 两者中较大值。扩散方差来自未标记日收益，年化波动率下限为 5%。

固定跳前年化超额漂移假设为 8%，使用论文数值例的曲率参数 0.60。令正值 `g` 代表负跳幅度的绝对值，`λ` 代表年化频率，将 `0.08 − 0.60 × σ² × m − λ × g × (1 − g × m)^(-0.60)` 的单调根约束在非负区间内。端点取零或上端点。上端点是乘数上限 6 与跳跃约束两者中较小值，跳跃约束要求 `1 − g × m` 为正。

每个日历年度首次开盘调仓时，以对应信号日已知组合价值的 90% 为年底名义底线，首年以初始资金计算。按信号日可得的美国三个月期国债收益率和实际剩余日数连续折现。SPY 目标权重为乘数乘以正安全垫比例，上限为 100%，其余分配至 SHV。安全垫非正时目标全部转至 SHV，后续信号可因安全垫转正而重新配置。全年连续持有，每年重设底线。

## 开源同类实现

以论文全名、`2407.21148 Colaneri Mancinelli Oliva replication code`、`CPPI jump diffusion dynamic multiplier GitHub`、`CPPI portfolio insurance PyPI`、`CPPI portfolio insurance QuantConnect Quantopian notebook` 查找作者代码、复现包、教程和笔记本。作者可运行的复现包与该方程的直接复现为 `none found`。

- **financialkit**（MIT）。阅读了离散固定乘数 CPPI 的源码，参考底线、安全垫和杠杆约束。其每个网格点先确定敞口，再以该区间价格变动更新组合。本实现用真实 ETF 开盘价、滞后目标、双边资金约束及滚动负跳方程。仅参考方法。[源码](https://cpoli.github.io/financialkit/_modules/financialkit/portfolio/systems/growth.html) · [PyPI](https://pypi.org/project/financialkit/) · [许可](https://github.com/cpoli/financialkit/blob/main/LICENSE)
- **AssetManagementToolkit**（查阅时未见明确许可证）。阅读了动态 CPPI 中以既往收益估计波动率并缩放乘数的实现，参考其滚动输入和调仓前安全垫。这里用事件阈值拆分扩散与负跳，再求解推论 6.1，按实际开盘价格分别计算两只 ETF 的份额和成本。仅参考方法。[项目](https://github.com/nutdnuy/AssetManagementToolkit) · [源码](https://raw.githubusercontent.com/nutdnuy/AssetManagementToolkit/main/src/asset_management_toolkit/allocation/cppi.py)

## 数据、成交与评估

- Yahoo Finance 日线由 yfinance（Apache-2.0）获取。SPY 是风险资产，SHV 是短债储备资产，BIL 提供超额夏普参照。FRED 的 DGS3MO 是美国公共领域数据，用于底线折现。H.15 常规公布时间为美国东部 16:15。可用利率的观测日至少早于信号日两个股票交易日，仅向前沿用已到可用期的观测，观测最大年龄 10 个日历日。[SPY](https://finance.yahoo.com/quote/SPY/history/) · [SHV](https://finance.yahoo.com/quote/SHV/history/) · [BIL](https://finance.yahoo.com/quote/BIL/history/) · [yfinance](https://github.com/ranaroussi/yfinance) · [DGS3MO](https://fred.stlouisfed.org/series/DGS3MO) · [H.15](https://www.federalreserve.gov/releases/h15/)
- 下载预热始于 2007-06-01。回测配置区间为 2008-03-03 至 2025-12-31。IS 截至 2018-12-31，OOS 自 2019-01-01 起。正式回测沿用分界前的仓位和资金，输入窗口继续滚动。
- 每个 ISO 周的首个交易日以及每年首个交易日开盘执行，节假日后顺延。目标权重用前一交易日收盘已知信息确定，份额按成交日开盘标记的资金和开盘价计算。先卖出，再将买入金额按可用资金约束同比缩放。每笔成交按成交额扣除每边 2 bps 费用和 3 bps 滑点。允许分数份额，现金不计息且保持非负。
- 使用 `auto_adjust=False` 下 Yahoo 提供的拆股标准化开盘价和收盘价。SPY 信号和 BIL 收盘至收盘收益按当日收盘加每份分配再除以前收盘计算。SPY 和 SHV 的持仓分配按除息日前已有份额在除息日收盘入现金，当日开盘成交无法使用该笔分配。`Adj Close` 保留在下载原表，计算时弃用。缓存保存 yfinance 返回表直接序列化的 CSV、FRED 原始 CSV 字节及各自的 UTC 获取时间。[Yahoo 历史价格](https://finance.yahoo.com/quote/SPY/history/)
- 基准在首个开盘买入 SPY、承担相同费用和滑点、持有至样本结束，分配留在现金中。年化指标用 252 个交易日。超额夏普以策略减 BIL 的逐日收益计算。换手为买卖成交额之和除以开盘调仓前价值，再按 252 日年化。成交数按有成交的 ETF 腿计。同一日可能有两腿。底线统计按收盘价值及当日可用利率估值。

## 稳健性与前视检查

`PARAM_COMBOS_TRIED: 5`。正式规格与四个预设的 IS 对照各计一次。对照分别为 45 日窗口、75 日窗口、15 bps 的每边合计摩擦，以及乘数固定为 3 的 CPPI。SPY 买入持有基准独立于参数试验。正式参数固定，对照仅用 IS 数据。

- **信号与数量**。逐笔核对了执行日和信号日的交易日间隔。扰动 2020-03-02 的两只 ETF 收盘价和分配金额后，当日的目标权重、开盘数量和成交额保持一致。全样本现金保持非负。
- **公布时间**。逐日核对利率观测日与两个交易日的截止日期。改动晚于截止日期的观测值，信号日及其此前的可用利率保持一致。
- **拆股与分配**。删除 `Adj Close` 后所有模型输入保持一致。按同一比例换算交易价格与分配金额后，组合收益保持一致。BIL 观测到的反向拆股没有造成机械跳变。
- **IS/OOS**。截断 OOS 数据后，IS 乘数和逐日回放结果与正式路径的 IS 部分完全一致。稳健性对照先截断 OOS 数据，再计算乘数和回放。

在本目录执行以下命令。

```bash
/workspace/investment-system/strategies/.venv/bin/python strategy.py
```

## 已知缺陷与局限

- 无独立非作者审查
- SPY、SHV 和 BIL 为事后固定的存续产品，存在市场和产品选择偏差。回溯式 IS/OOS 分界无法替代前瞻样本。
- 只应用原文固定负跳跃的乘数方程，省去 S 型效用凹化、最坏情形状态价格密度、Kou/Merton 分布、连续交易及历史与模拟路径的复现。实证模型混合滚动方差、最大标记跌幅和固定漂移先验，阈值可能漏掉跳跃，也可能把高波动日误分类为跳跃。理论上的底线结论依赖模型假设，不能外推到周度成交。
- 年底名义目标按年度重设，会把此前亏损带入新的底线。周内跳空、信号后到成交前价格变化、利率重定价、成本、储备 ETF 波动和现金锁定均可能造成缺口或错过反弹。三个月期收益率只是最长约一年底线的贴现代理，SHV 的收益与贴现利率存在基差。
- 日线开盘、分数份额、线性滑点和卖出后即时使用所得都是模拟假设，未建模实际到账和交收延迟、盘口深度、冲击、税费。除息日收盘入现金会早于实际分配到账。底线检查使用日收盘，可能漏掉日内缺口。
- Yahoo 与 FRED 公开历史快照可能有数据更正，分配和拆股使用供应商当前记录。两交易日滞后覆盖常规公布时差，无法追溯所有延期或更正。
