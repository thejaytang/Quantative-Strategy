# 698_dependency_network_based_portfolio_desig

研究策略，已回测，待审。

## 研究思路

用股票之间的预测误差方差贡献构建依赖网络，检验网络中连接度较高的股票能否组成有竞争力的多头组合。每月在滚动窗口内为每对股票拟合含截距的 VAR(1)，计算 10 日广义预测误差方差分解（GFEVD）。将贡献份额按接收方逐行归一化，每条无向边的成本为 `1 − 两个方向中较大的贡献份额`。用 SciPy 求最小生成树，按节点的度降序选取五只股票。同度时优先选择树上相邻边的总贡献强度较大的股票，再按代码字母顺序打破平局。对入选股票计算同一窗口内日收益的历史 95% VaR，以 `max(−5% 分位数, 0.001)` 的倒数归一化配权。

## 论文来源与实现差异

- **Dependency Network-Based Portfolio Design with Forecasting and VaR Constraints**，Zihan Lin, Haojie Liu, Randall R. Rojas，2025。[arXiv](https://arxiv.org/abs/2507.20039) · [全文](https://arxiv.org/pdf/2507.20039)
- 论文从 Yahoo Finance 收集 2020–2024 年标普 500 成分股的日线，以缺失或无效数据低于 10% 的规则筛出 490 只。论文第 5 节报告了 2022 年 6 月至 2023 年 10 月期间的对照实验。这里实现论文表 1 的基础 **MST + VaR** 规格，保留 120 个交易日窗口、成对 VAR(1)、10 日分解、度数前五和历史 VaR 倒数配权。论文另有 ARIMA、NNAR 和 AllAgree 择时规格，本研究只检验基础规格。
- 公式（6）未明确说明相关残差的冲击识别及归一化细节。本实现明确采用 Pesaran–Shin 广义冲击和 Diebold–Yilmaz 逐行归一化，令分解对股票输入顺序不敏感。股票范围缩小，并将论文的日度模拟改为月度再平衡。用含分配收益的 SPY 买入并持有替代标普 500 价格指数。 [Diebold–Yilmaz 原文](https://www.econstor.eu/bitstream/10419/45422/1/638343968.pdf)

## 开源同类实现

- **PyConnectedness**（GPL-3.0-or-later）。查阅 `generalized_fevd`、`normalize_fevd` 和 Diebold–Yilmaz 2012 复现笔记，确认冲击需要按残差标准差缩放，以及广义分解的行归一化。该项目用面板 VAR 度量跨市场波动率溢出。本实现逐对拟合股票收益，另将份额转成树的边成本，并独立编写 NumPy 实现。 [分解源码](https://github.com/zstoi/PyConnectedness/blob/main/src/pyconnectedness/connectedness/decomposition.py) · [复现笔记](https://github.com/zstoi/PyConnectedness/blob/main/examples/replicate_dy2012.ipynb) · [PyPI](https://pypi.org/project/pyconnectedness/)
- **Information-Filtering Networks for Portfolio Construction**（仓库未标明许可证）。查阅笔记生成脚本和滚动回测代码，参考其训练窗口与收益区间的边界、区间内权重随价格漂移、按交易额计费。该项目用相关性网络偏向外围资产。本研究以 GFEVD 网络的高连接度节点为主规格，并将绝对相关性树作为样本内对照。成交显式使用下一交易日开盘价。 [研究笔记源码](https://github.com/bball2591/graph_portfolio_optimizer/blob/main/notebook/build_notebook.py) · [回测源码](https://github.com/bball2591/graph_portfolio_optimizer/blob/main/src/backtester.py)
- 检索论文标题及 `2507.20039 GitHub replication`、`generalized FEVD VAR Python PyPI` 和 `minimum spanning tree portfolio centrality QuantConnect Quantopian`，未找到 C269 作者发布的完整复现代码。以上参考仅用于研究思路和方法核对。 [论文代码索引](https://www.catalyzex.com/paper/dependency-network-based-portfolio-design)

## 数据、样本与成交

- 股票池在样本前固定为 SPY 2019-09-30 投资明细中市值至少 20 亿美元的 28 只股票，每家发行人保留明细中市值最大的股类。该明细在 2019-11-27 已发布。用 Yahoo 的连续代码 `META` 读取同期的 `FB` 历史。申报文件只用于定义候选名单，历史行情和分配数据由 yfinance 获取，缓存于 `data_cache/`。 [SPY 年报](https://www.sec.gov/Archives/edgar/data/884394/000119312519302203/d818891dn30d.htm) · [SEC 申报日期](https://www.sec.gov/Archives/edgar/data/884394/000119312519302203/0001193125-19-302203-index.htm)
- 2019 年行情用于预热。样本内为 2020-01-02 至 2025-07-31，样本外为 2025-08-01 至 2026-10-30。主规格连续持有，切分时延续前一日的头寸。样本外开始日在论文发布日期之后。SPY 基准按全样本首个开盘买入并持有，开仓按相同费率扣费。超额夏普以 BIL 的同期分配再投资日收益计算，首日使用开盘至收盘收益。
- 月末收盘后，用截至该收盘的 120 个日收益生成权重。默认在下一交易日开盘，以该开盘的组合价值和开盘价确定成交数量。卖出先释放扣费后的资金，买单按可用现金同比缩减。每边费用 5 bps，滑点 5 bps，均按开盘成交金额扣除。模拟允许小数份额，残余现金不计息。
- yfinance 以 `auto_adjust=False` 返回已经统一到拆股后口径的开盘价和收盘价。以当日除息生效的现金分配及前一交易日收盘价递推前向总回报因子，同时调整开盘和收盘。成交使用同一口径的合成份额，分配在除息时通过价格序列反映，这是总回报再投资假设。成交日的收盘价只在收盘估值及后续信号中使用。按实际交易日计，两边成交金额除以开盘价值后年化为换手率，成交数按标的和成交日统计。 [Yahoo 复权约定](https://help.yahoo.com/kb/SLN28256.html)

## 稳健性与前视自查

- `PARAM_COMBOS_TRIED: 7`。主规格运行一次。六个附加试验只在样本内执行，分别将窗口改为 100 或 140 日、FEVD 期数改为 8 或 12 日、边成本改为 `1 − |Pearson 相关系数|`、费用与滑点同时翻倍。各组仅改动所列项目，主结果始终使用配置中的基础规格。
- **信号时点**　滚动窗口止于信号日收盘，成交至少滞后一个交易日。开盘交易函数仅接收开盘价和已生成的权重。
- **数据可用时间**　股票池依据样本前公开申报。模型只使用已收盘日线，没有财务或宏观数据发布滞后假设。BIL 只进入绩效统计。
- **拆股与复权**　关闭 yfinance 的自动复权和修补。统一拆股口径对同一股票的单位缩放会在收益及小数份额的计价中抵消。除息调整因子递推只依赖当日已生效的分配和前收盘价。扰动成交日收盘价后，开盘成交数量和费用一致。
- **样本内外隔离**　附加试验的收益矩阵和成交日线均在样本内截止。主规格在全期只滚动重估，超参数固定。扰动样本外开收盘价及分配数据后，样本内权重、成交和收益逐项一致。

## 风险与局限

固定的大盘股子集有规模和行业偏差，无法代表标普 500 成分的历史进出。名单不按当前成分或未来行情筛选，Yahoo 对停牌、退市、改名以及公司行动的覆盖仍有限，数据缺失会中止而非静默删股。单独估计两股的 VAR 容易混入共同因子的影响，强连接不等于因果。取最强方向构树会丢失方向和大量边，中心股集中使行业和市场风险更难分散。历史 VaR 倒数是单股配权规则，不控制组合层面的损失或尾部相关。研究还面临模型估计误差、尾部样本有限、开盘滑点假设、企业分拆和供应商历史行情修订等风险。

## 复跑

在本目录运行，`dates.end` 使用最后一个纳入样本的交易日。

```sh
/workspace/investment-system/strategies/.venv/bin/python strategy.py
```

`logs/official.log` 保存默认配置的运行输出。脚本输出样本内、样本外及全样本指标和 SPY 基准，最后一行为 `RESULTS_JSON`。


## 审查说明

进入仓库前的审查为作者（Codex）自审，不是独立第三方审查。审查记录见 REVIEW_codex_self.md。
