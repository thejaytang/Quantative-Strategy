# 1022_ mitigating_extremal_risks_a_network_base

以共同极端下跌构建 ETF 依赖网络。季度末优先选择规模最大的独立集，使入选资产两两之间均无超过阈值的尾部依赖边，再以历史组合预期损失（Expected Shortfall，ES）决定多头权重。状态为待审。

## 论文与研究方法

Mitigating Extremal Risks: A Network-Based Portfolio Strategy，Qian Hui, Tiandong Wang，2024。[arXiv](https://arxiv.org/abs/2409.12208) · [正文](https://arxiv.org/html/2409.12208v1) · [arXiv 非独占分发许可](https://arxiv.org/licenses/nonexclusive-distrib/1.0/)

原文使用 R quantmod 从 Yahoo Finance 获取沪深 300 深圳部分的 113 只股票。以 2023 年 242 个交易日的复权收盘价计算对数收益，用式（7）的径向极端观测角度乘积均值估计 EDM，并根据网络拓扑选定 0.15 连边阈值。作者按行业或 Girvan–Newman 社群拆图，以贪心法求各子图独立集，再用 MATLAB 线性规划最小化个股 VaR 或 ES 的加权和，并加上最低收益及权重上限。样本外比较采用 2024 年第一季度的六个十交易日区间。作者指出，按行业拆图会忽略跨行业的边，实证覆盖与市场摩擦仍有扩展空间。[原文第 1.1、2–5 节](https://arxiv.org/html/2409.12208v1)

本实验在每个季度最后一个交易日收盘后重估。取过去 252 个交易日的对数收益，把负收益转成非负损失，并按每只 ETF 在同一窗口的下行均方根缩放。每对资产取欧氏半径最大的 10% 观测，平均其单位方向向量的坐标乘积；EDM 达到 0.15 即连边。资产池较小，可在全图搜索确切的最大独立集。多个解同样大时，优先选择内部两两 EDM 总和较小的组合，最后按代码顺序确定。

在入选资产的同一历史窗口上，以日简单收益场景最小化 95% 组合 ES。多头权重之和为 1，单只目标权重上限为 30%；若入选资产不足四只，取 30% 与等权权重两者中的较高者。组合 ES 直接从联合收益情景计算。研究设定省略了原文的最低收益门槛和 VaR 加权方案。

## 开源同类实现

- 原作者的直接复现包未检索到（none found）。检索覆盖论文页、GitHub、PyPI 和 QuantConnect／Quantopian 笔记本，使用 `"2409.12208" "github" Hui Wang extremal dependence network replication code`、`"Qian Hui" "Tiandong Wang" "extremal dependence" GitHub code maximum independent set portfolio` 和 `site:quantconnect.com OR site:quantopian.com tail dependence portfolio independent set extremal network notebook`。
- skfolio（BSD-3-Clause）在经验尾部集中度代码中对各边际做秩变换，再通过阈值和计数估计条件同尾概率。本实现吸收了单独处理边际尺度与尾部样本的思路；用窗口内下行均方根与论文的径向角度统计量自行估计 EDM。[实现源码](https://skfolio.org/_modules/skfolio/distribution/copula/_utils.html) · [PyPI](https://pypi.org/project/skfolio/)
- NetworkX（BSD-3-Clause）的 `max_weight_clique` 使用分支定界求最大权团，单位权重时可在补图中求最大独立集。本实现参考其精确搜索的思路，直接围绕原图的邻接约束独立编写搜索，并以剩余顶点数剪枝及用历史 EDM 打破同规模平局。[实现源码](https://networkx.org/documentation/stable/_modules/networkx/algorithms/clique.html) · [许可证](https://github.com/networkx/networkx/blob/main/LICENSE.txt)
- 两个开源项目均只用于方法比对，代码独立编写。价格、成交以及回测均在本实验中重新处理。

## 数据、样本和成交

- 通过 `yfinance` 获取 Yahoo Finance 免费日线。固定资产池包括九只原始美国行业 ETF，以及 EFA、EEM、VNQ、GLD、IEF、TLT 和 LQD。基准为 SPY，按起始日开盘一次买入并持有，承担相同的单边成本。BIL 每日总收益用于超额夏普。信号仅使用市场价格和公司行动。[Yahoo Finance](https://finance.yahoo.com/)
- 价格预热自 2008-07-01 起。样本内（IS）为 2010-01-04 至 2024-12-31，样本外（OOS）为 2025-01-02 至 2025-12-31，日期按实际交易日计算。OOS 延续 IS 的持仓并按固定参数滚动估计，其第一天以此前收盘组合价值为基准。
- 使用 Yahoo 已拆股调整的开盘价和收盘价。现金分红和资本利得分配按除息日开盘价再投资，从历史起点逐日累乘因子，构造总回报开盘价与收盘价。`yfinance` 的原始返回表直接写入 `data_cache` 的 CSV，首行记录 UTC 获取时间。
- 默认季度末收盘后产生权重，延迟一个交易日，按下一交易日开盘价定数量并模拟成交。以开盘总回报价格计算已有头寸价值和目标金额，先卖后买；资金不足时按比例缩减买入量。只做多，允许零碎份额，剩余资金不计息。单边费用 5 bp、滑点 5 bp，均按成交名义金额计提。收盘仅用于当日估值及其后可用的信号。
- 日均收益和样本标准差按 252 天年化；`sharpe_excess` 使用每日组合收益减 BIL 同期收益。`turnover` 为成交金额绝对值之和除以成交前开盘组合价值后的年化总和；`n_trades` 按实际发生的标的买入或卖出次数计数。

## 复跑与稳健性

```bash
/workspace/investment-system/strategies/.venv/bin/python strategy.py
```

`PARAM_COMBOS_TRIED` 为 5，包含正式配置和四个只在 IS 运行的对照。每次只改变一项，分别用 0.12、0.18 连边阈值、315 日窗口，以及将费用和滑点各加倍。正式配置固定采用 0.15 阈值和 252 日窗口。脚本还报告策略与 SPY 的日损失 VaR 和 ES，并在末行输出正式 `RESULTS_JSON`。

## 前视偏差自检

- 逐笔核对再平衡日与对应信号日，权重在季度末收盘后才形成。扰动成交日收盘价只改变当日估值，成交量与换手不变。先卖后买的测试覆盖费用扣除与非负现金。
- 价格采用日线可用时点，分红与资本利得分配最早于除息日进入调整因子。BIL 只参与事后衡量超额收益。用实际拆股日检查价格连续性，另用合成除息样本核对总回报计算。改动未来现金分配后，过往调整价格与信号保持一致。
- 用截断到 IS 末日的原始表复算，IS 的调整价格、目标权重与每日模拟结果和完整运行的 IS 部分逐项一致。稳健性评估的输入按 IS 末日截断，正式 OOS 沿用预设参数。

## 已知缺陷与局限

- 无独立非作者审查
- 固定 ETF 清单由事后选定，存在存续偏差及资产池选择偏差。ETF 跨期的指数分类与成分也可能变化。SPY 的股票敞口高于本跨资产组合，回测无法单独归因于网络筛选。
- IS/OOS 是回溯划分，OOS 仅覆盖一个自然年。滚动窗口可以使用 OOS 期间已公布的历史价格，参数固定；历史结果仍不足以判断新市场状态下的表现。
- 与原文相比，本实验改用美元 ETF、小规模全图和组合情景 ES，省略原文的行业／社群分割、网络拓扑阈值筛选、个股 VaR／ES 加权和与收益约束。经验径向尾部样本较少；下行尺度、半径分位和连边阈值均会改变图结构，无边只代表统计量低于阈值。在危机中，关系可能突然变化，组合也可能因独立集偏小而集中。[原文](https://arxiv.org/abs/2409.12208)
- 开盘价为模拟成交代理。模型允许零碎份额和即时卖出资金再使用，通过固定基点近似滑点与费用，省略了开盘竞价排队、成交量约束、价格冲击、税费和结算延迟。现金分配假设在除息日开盘即再投资，实际到账有时差。
- Yahoo 历史价格与公司行动可能被修订，非逐时点历史快照。拆股口径依赖供应商；全市场同日漏报无法仅凭这批价格识别。BIL 是短期国库券 ETF，含基金成本、价差和价格波动。
- 本地快照用于复跑。Yahoo Finance 对行情再分发设有限制。[数据来源说明](https://help.yahoo.com/kb/SLN2310.html)
