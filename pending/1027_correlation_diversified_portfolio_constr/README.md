# 1027_ correlation_diversified_portfolio_constr

每月重新估计跨资产收益相关性。将每只基金视为一个节点，两只基金过去 756 个交易日的日对数总回报若具有至少 0.23 的 Pearson 相关系数，就在两者之间连边。选取节点数最多、任意两只基金之间均无边的子集，再按样本波动率的倒数归一化配权。使用有符号的相关系数，因此负相关资产可以同时入选。组合只做多。

## 原论文与复现范围

**Correlation-diversified portfolio construction by finding maximum independent set in large-scale market graph**，Ryo Hidaka、Yohei Hamakawa、Jun Nakayama、Kosuke Tatsumura，2023 年。arXiv 版本采用 arXiv 永久非独占许可。 [论文](https://arxiv.org/abs/2308.04769)

论文先用 TOPIX、TOPIX 1000、Nikkei 225、TOPIX 100 的市场图比较求解器，再用 2023 年 5 月 TOPIX 成分中连续上市的 1,747 只股票做组合回溯。收益评价期为 2013-04 至 2023-03。作者每月用过去三年的日收益构图，使用 FPGA 上的弹道模拟分叉算法求解 QUBO，每张图运行十次，从满足约束的解中选节点最多的集合。全段回溯共比较 38 个阈值与配权组合，结合组合宽度要求选出 0.23 阈值及逆波动率配权。论文还将该组合与日本指数比较，并指出低连通度股票的市值偏小。 [论文第 2–5 节](https://arxiv.org/abs/2308.04769)

本实验沿用月频、相关图、约三年窗口、0.23 阈值和逆波动率配权。标的改为美国上市的跨资产 ETF/ETP。分支定界直接求解小图的最大独立集，用剩余候选数构造上界。按当前候选子图的度数优先分支，度数相同时按代码字母顺序处理，保留第一个达到最大规模的解。

## 开源同类实现

搜索覆盖论文标题及 `2308.04769 replication code`、`maximum independent set portfolio diversification GitHub`、`simulated bifurcation portfolio PyPI`、`QuantConnect Quantopian uncorrelated assets notebook`。未找到作者公开的完整回测复现包。以下参考均为只读，策略代码独立编写。

- **NetworkX**（BSD-3-Clause）。核对了论文引用的近似求解器。其 clique removal 使用 Ramsey 近似找候选独立集，再选规模最大的候选。这里针对小图用分支定界求最优，按固定顺序处理并列解。 [实现](https://networkx.org/documentation/stable/_modules/networkx/algorithms/approximation/clique.html) [许可](https://github.com/networkx/networkx/blob/main/LICENSE.txt)
- **Simulated Bifurcation for Python**（MIT）。查阅了二元 QUBO 到 Ising 模型的接口和并行随机近似求解方法。它提供论文同类的 CPU/GPU 求解思路，本实验直接处理图的边约束。 [GitHub](https://github.com/bqth29/simulated-bifurcation-algorithm) [PyPI](https://pypi.org/project/simulated-bifurcation/)
- **Network-Portfolio-v2**（AGPL-3.0）。比较了以日对数收益构建相关网络的方法。该项目用绝对相关加权整张图，再把中心性纳入均值方差优化。本实验使用有符号阈值及对子约束，再对入选标的配权。 [GitHub](https://github.com/TMFNK/Network-Portfolio-v2)
- **QuantConnect Uncorrelated Assets**（文档仓库 Apache-2.0）。教程按标的的绝对相关性之和选固定数量基金，再做等权组合。此处用图上的逐对阈值，入选数量随图变化，并自行模拟次日开盘撮合。 [教程](https://www.quantconnect.com/docs/v2/research-environment/applying-research/uncorrelated-assets) [文档仓库](https://github.com/QuantConnect/Documentation)

## 数据、样本与成交

- 数据来自 Yahoo Finance，通过 `yfinance` 下载美元日线。基金池固定为 31 只，覆盖美国行业与宽基股票、海外股票、国债、信用债、房地产、商品和美元。SPY 自样本首日开盘买入并持有，计入初始买入摩擦。BIL 收盘总回报只用于计算超额夏普。 [Yahoo Finance](https://finance.yahoo.com/)
- 预热数据从 2010-01-01 起请求。IS 为 2013-04-01 至 2023-12-31，OOS 为 2024-01-01 至 2025-12-31。实际起讫按有报价的交易日确定。默认组合连续运行，OOS 首日承接 IS 末日的证券头寸与现金。
- `auto_adjust=True` 使用经拆分与分配调整的 `Open`、`Close`。成交数量和回报均以同一复权单位模拟。原始下载表完整序列化为 CSV，缓存在 `data_cache/`，首行保留下载时间。
- 上月末交易日收盘后生成信号，默认滞后一交易日，在下一月首个交易日开盘定量和成交。使用开盘估值计算目标金额，先卖后买。买入金额按扣除手续费和滑点后的可用资金同比缩减。手续费单边 10 bps，滑点单边 5 bps，买卖都计入。缺失开盘价的标的不动，缺失收盘价用最近可得的收盘价估值，信号窗口缺失报价的标的暂不纳入当期图。
- 以日收益和 252 个交易日年化波动率及夏普。超额夏普用每日组合收益减 BIL 日收益后计算。换手率为每次双边成交额除以成交前开盘组合价值再作年化。成交笔数按每个标的每次非零成交计数。

在策略目录运行以下命令。

```bash
/workspace/investment-system/strategies/.venv/bin/python strategy.py
```

## 稳健性与前视自检

`PARAM_COMBOS_TRIED: 5`，含一组默认参数和四组单独运行的 IS 对照。对照把阈值分别改为 0.20、0.26，或改用 504 个交易日的窗口，或将手续费与滑点都加倍。各次对照只传入 IS 截止日前的行情，按各自路径从相同初始现金运行。默认规格按论文和配置固定，`RESULTS_JSON` 输出默认规格及 SPY 的分段和全期指标。

- **信号与成交时差**。再平衡信号最多使用上月末收盘。修改首个成交日及后续的收盘价后，当天的目标和开盘撮合输入完全一致。检查了每次再平衡的现金余额及缺失开盘价处理。
- **数据可用时间**。信号只用上一交易日及此前的日线。首个成交时点使用当日开盘可观察报价。BIL 当日收盘价仅参与事后指标计算。策略不使用有额外公布滞后的财务、宏观或成分变更字段。
- **拆分与复权**。信号按同一标的相邻收盘价之比计算。对各标的分别将整段开盘和收盘价乘以同一正因子，重跑整个 IS，权重、组合收益和成交统计一致至浮点精度。历史报价的回填和非统一修订仍可能影响结果。
- **IS 与 OOS**。对比完整行情和截到 IS 末日的独立运行，IS 权重和逐日模拟结果完全相同。参数敏感性计算只运行到 IS 末日，未以 OOS 挑选参数。

## 已知缺陷与局限

- 无独立非作者审查
- ETF/ETP 池为事后固定的存续产品，存在幸存者偏差和品种选择偏差。缺少可追溯的历史基金池，无法纳入已清盘或合并的基金。本文的时间切分也是回顾性的，OOS 未经历事前登记且仅覆盖两年。
- 原文使用东京股票和日本指数，选股与比较均建立在其历史市场、成分名单及流动性条件上。此处没有复现其股票样本、最少组合宽度要求、38 组参数搜索、量子启发式硬件与求解器对照、日股市值归因或指数表现。跨资产美元基金的结果不能外推至原论文市场。 [论文](https://arxiv.org/abs/2308.04769)
- 历史相关性在市场压力下可能突变。最大独立集只限制窗口内的逐对相关性，并列方案的取舍取决于求解顺序，可能产生明显的成分切换或集中风险。逆波动率容易提高短久期债券的权重。多个基金也可能共享底层资产，国际基金有汇率敞口，期货型基金有展期和结构风险。
- 成交用复权开盘价及分数份额模拟，假定同日卖出资金可用于买入。忽略税费、结算时差、最小交易单位、冲击随流动性变化等约束。开盘缺失报价时暂用最近收盘价作开盘估值，陈旧报价可能掩盖实际损失。剩余现金收益按零计。
- Yahoo Finance 是回溯快照，历史行情、拆分和分配调整可能被修订。调整价格近似分配再投资，不模拟现金分配支付日。数据缺少逐时版本记录与独立行情核对。
- SPY 是美国股票基准，与跨资产组合的敞口和风险水平不同，不能单独归因图筛选的贡献。BIL 是短期国债基金代理，其费用、久期和价格波动会影响超额夏普。
