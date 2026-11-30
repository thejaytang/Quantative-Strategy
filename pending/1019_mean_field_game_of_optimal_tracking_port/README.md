# 1019 · Mean Field Game of Optimal Tracking Portfolio

研究项目 JOB-20261125-quant-strategy-burn，候选 C441。已回测，待 Gatekeeper 审查。

## 论文与策略

**Mean Field Game of Optimal Tracking Portfolio**，Lijun Bo, Yijie Huang, Xiang Yu，2025。首稿为 2025 年 5 月，另读了 2026 年 4 月的 v3。论文采用 arXiv 非独占分发许可，使用其研究思想。[候选原文](https://arxiv.org/abs/2505.01858) · [v1 全文](https://arxiv.org/html/2505.01858v1) · [v3 全文](https://arxiv.org/html/2505.01858v3) · [许可](https://arxiv.org/licenses/nonexclusive-distrib/1.0/license.html)

论文将市场指数与群体平均财富混合为基准，优化累计最大短缺的折现增量。第 2–4 节给出连续时间模型、反射状态、带 Neumann 边界的 HJB 方程、对偶扩散及均衡固定点。第 5 节以单一风险资产、几何布朗运动市场指数和给定的漂移、波动率做一年期数值示例，先判断初始状态所在区域，再用蒙特卡洛估计反射过程的期望、迭代固定点并反求原状态。数值例使用模拟路径，无实证 ETF 样本。v3 第 6 节给出有限参与者的近似纳什均衡，第 7 节将放松群体同质性列为后续研究。[论文全文](https://arxiv.org/html/2505.01858v3)

每月用截至信号收盘的最近 120 个交易日构造重叠的 21 个交易日历史路径。每条路径起点归一为 1，以 SPY 总回报路径和等资本分配、各自买入持有的行业 ETF 路径均值组成基准，默认权重为 80% 和 20%。组合路径是各行业总回报路径按起始目标权重加权的结果。对每条路径求截至各日的非负累计最大短缺，将增量以连续年折现率 1 折现后取等权均值。20% 同业权重和年折现率沿用论文数值示例。线性规划还按信号时点的权重变动加计预计双向摩擦，求解纯多头、目标权重合计 100%、单一行业至多 35% 的组合。历史路径、ETF 权重约束和摩擦均为本项目的离散化设计。

线性规划为每条路径使用一个折现短缺变量，由 HiGHS 对偶单纯形法求解。每轮检查候选权重在所有历史路径上的折现短缺，对低估的路径加入由当前最大短缺日期导出的下界约束，直到每条路径的低估误差都在数值容差内。

## 开源同类实现

- 原论文复现代码为 none found。检索使用 `"Mean Field Game of Optimal Tracking Portfolio" code replication notebook`、`"2505.01858" GitHub PyPI QuantConnect Quantopian` 及 `"Mean Field Game of Optimal Tracking Portfolio" supplementary replication`，并查阅论文的数值步骤和作者研究页面。
- `sparseIndexTracking`（GPL-3）及 `spIndexTrack.R` 用单期负相对收益的平方和、稀疏惩罚和主化最小化算法构造指数跟踪组合。借鉴其只惩罚落后于基准的方向，本项目求折现累计路径短缺，以线性规划处理权重与换手。代码为独立编写。[GitHub 仓库](https://github.com/dppalomar/sparseIndexTracking) · [R 源码](https://raw.githubusercontent.com/dppalomar/sparseIndexTracking/master/R/spIndexTrack.R)
- `Riskfolio-Lib`（BSD-3-Clause）及教程 6 演示以外部指数日收益定义跟踪误差上限，并在此约束下做均值–方差配置。借鉴其单独对齐基准收益与投资标的的做法，本项目将市场和同行混合基准直接纳入路径目标。代码为独立编写。[GitHub 仓库](https://github.com/dcajasn/Riskfolio-Lib) · [PyPI](https://pypi.org/project/riskfolio-lib/) · [教程 6](https://github.com/dcajasn/Riskfolio-Lib/blob/master/examples/Tutorial%206%20-%20Index%20Tracking-Replicating%20Portfolios.ipynb)

## 数据、样本与成交

- Yahoo Finance 免费日线经 yfinance 读取，标的为 XLB、XLE、XLI、XLK、XLP、XLU、XLV、XLY，SPY 为市场和买入持有比较基准，BIL 仅用于超额夏普。下载自 2009-01-02 开始，用于建立初始窗口。回测自 2010-01-05 起至 2025-12-31，样本内至 2019-12-31，样本外自 2020 年首个交易日起，组合跨界连续运行。
- `auto_adjust=False` 保留 Yahoo 的拆分口径 Open、Close 和公司行动。信号总回报使用当日收盘与当日除息的现金分配，按收盘再投入。策略用同口径的开盘价估值并确定模拟成交数量，用收盘价计量表现。现金分配归除息前持仓所有，除息日收盘确认应收款，自除息日起满 30 个日历日后的首个交易日收盘转为可用现金。SPY 自样本首日开盘买入并扣一次单边摩擦，此后按总回报指数口径再投入分配。BIL 按相同的总回报口径计算每日参考收益。[yfinance 文档](https://ranaroussi.github.io/yfinance/reference/yfinance.price_history.html) · [Apache-2.0 许可](https://github.com/ranaroussi/yfinance/blob/main/LICENSE.txt)
- 每月首个交易日收盘计算信号，下一交易日开盘按权重和开盘价格计算数量并成交。卖出资金扣除摩擦后参与当期开盘买入，按可用现金同比例缩减买入，手续费 2 bp、滑点 3 bp，均按每笔买卖金额扣除。允许零碎份额，闲置现金收益为零。换手为买卖金额之和除以成交前可投入价值，再按每年 252 个交易日年化，成交数按标的逐次计数。
- 首次运行把 yfinance 返回的完整原表直接序列化为带 `# fetched_at=` 时间戳的 CSV，存于 `data_cache/`，以后使用同一快照。Yahoo 行情接口原响应为 JSON，缓存的 CSV 保留 yfinance 表的原列和数值。月初识别和每日估值以共同市场交易日期为准，缺少个别 ETF 报价时停止。

```bash
/workspace/investment-system/strategies/.venv/bin/python strategy.py
```

## 稳健性与前视自查

`PARAM_COMBOS_TRIED: 6`，包括默认参数及五项样本内复跑。分别将回看窗口改为 100 或 140 个交易日、将同业权重改为 10% 或 30%，以及将手续费和滑点同时加倍。每次只改一组设定。各组的 `mean_peak_shortfall` 都使用默认混合基准，计算实际净回报相对该基准的 21 日路径最大短缺，再取路径均值。正式结果固定使用 `config.yaml` 默认值。

- 信号滞后。信号切片包含当日收盘并在当日结束。开盘成交使用该开盘的价格与当时可用现金；当日收盘仅用于之后的估值和更新信号。
- 数据可得时间。信号使用已经收盘的交易日价格和除息事件。除息后才确认分配，支付采用显式滞后。BIL 只参与事后绩效衡量。策略没有宏观发布数据输入。
- 拆分与分配。Yahoo 的拆分统一比例会同时作用于受影响的相邻历史价格及同口径现金分配，模型比较的是无量纲收益。开盘按同一单位换算持仓价值和数量，不使用跨全样本的复权因子拟合或 `Adj Close` 信号。
- IS/OOS。稳健性仅接收至 IS 截止日的价格和公司行动。官方权重逐月滚动求解，切分前后的参数相同，OOS 新收盘仅能影响之后的交易。

以缓存片段抽查了开盘成交对同日收盘改动的独立性、现金分配的确认与支付时点、拆分口径的等比例缩放，以及截断未来数据后历史结果的一致性。

## 已知缺陷与局限

- 无独立非作者审查
- 行业池为事后固定的存续 ETF，有生存偏差和行业覆盖偏差。为避开 XLF 的 2016 年实物分配给开盘和持仓建模带来的歧义，设定排除了金融板块。样本也没有单列房地产和通信服务。[XLF 当年文件](https://www.sec.gov/Archives/edgar/data/1064641/000119312516719418/R2.htm)
- IS/OOS 划分为事后研究设计，OOS 仅代表留出的一段历史，后续研究仍可能因反复观察相同区间而过拟合。
- 日线开盘价、同一开盘卖出后即时提供购买力、零碎份额及固定线性摩擦都是简化。没有计入盘口深度、开盘竞价成交不确定性、结算限制、税费和随规模变化的冲击。应收款的支付滞后是规则假设，SPY 比较基准按合成总回报再投入，现金处理与行业组合存在差异。
- Yahoo 历史报价和公司行动可能回溯修订，当前快照不提供逐时点历史版本，也缺少分配的原始公告时间和支付日。供应商拆分或分配口径有误时会污染收益；当全部标的共同缺报时，仅以 SPY 日期为日历可能无法发现遗漏。
- 历史情景重叠且依赖近期市场状态，无法覆盖未见路径。单边目标可能让组合集中在近期占优板块，承担较高跟踪偏离；投资限制和开盘跳空也可能使实际基准短缺偏离模型。
- 同行使用固定 ETF 的平均路径，省略实际资金群体的相互反馈、布朗运动参数、连续时间控制、反射对偶 PDE、资本注入或超越区域的阈值和近似纳什均衡证明，所得结果只适用于本项目的离散约束问题。[原论文](https://arxiv.org/abs/2505.01858)
