# Wasserstein-Kelly 跨资产 ETF 配置

编号 `930_wasserstein_kelly_portfolios_a_robust_da`，候选 C359。研究用途，已回测，待审。

## 论文与策略

*Wasserstein-Kelly Portfolios: A Robust Data-Driven Solution to Optimize Portfolio Growth*，Jonathan Yu-Meng Li，2023。预印本采用 arXiv 非独占分发许可。[arXiv 摘要页](https://arxiv.org/abs/2302.13979) · [论文全文](https://arxiv.org/html/2302.13979) · [许可证](https://arxiv.org/licenses/nonexclusive-distrib/1.0/license.html)

论文第 2 节在联合对数收益的经验分布周围构造 Wasserstein 球，选择使球内最坏分布下预期对数增长最高的纯多头权重。以对数收益为运输对象，任何有限场景下的资产总收益倍数均为正。第 3 节用 CVXPY 求解二阶模型，以 2019 年的 252 个交易日估计权重，在 2020-01-01 至 2023-02-20 评估固定比例配置，实验包含 1,000 组随机抽取的标普 500 股票，每组 10 只。预印本第 3 节给出股票范围和日期，未注明具体行情供应商。[论文第 2–3 节](https://arxiv.org/html/2302.13979)

本实现保留二阶 Wasserstein 球、长期对数增长目标与纯多头满仓约束，明确采用欧氏运输距离。每月用滚动 252 个日对数收益向量等权构成经验分布。半径为 `δ × abs(窗口内样本与资产的平均对数收益)`，预先固定 `δ = 0.20`，取自论文实验网格。对平均值取绝对值使滚动均值为负时半径仍有效。

给定权重，利用对数增长函数对场景向量的凸性及平方运输代价的凸性，每个经验样本的运输可以集中到其条件均值。内层迭代求满足球半径和一阶最优条件的对抗位移，外层用 SLSQP 与解析梯度在权重单纯形上优化。该求解器针对二阶欧氏情形。将论文的固定股票组合实验改为滚动 ETF 配置，并加入开盘成交、摩擦和现金分配。

## 开源同类实现

- **OPES（MIT）**。阅读了 `KLRobustKelly` 源码及 Kelly 比较教程。将其在相同执行条件下并列比较稳健模型与普通 Kelly 的思路用于样本内对照。本实现允许联合对数收益场景在二阶 Wasserstein 球内移动，半径仅由当期滚动窗口决定。教程的 KL 散度与按全期长度定半径的做法均未采用。代码独立编写。[GitHub](https://github.com/opes-core/opes) · [源码](https://github.com/opes-core/opes/blob/main/opes/objectives/distributionally_robust.py) · [教程](https://github.com/opes-core/opes/blob/main/docs/docs/examples/which_kelly_is_best.md) · [PyPI](https://pypi.org/project/opes/)
- **skwdro（BSD-3-Clause）**。阅读了组合优化类和半径敏感性示例。参考其固定样本与目标、单独改变半径的实验设计。本实现用历史 ETF 对数收益和二阶模型，示例用合成场景与 Wasserstein 均值–CVaR 损失。代码独立编写。[GitHub](https://github.com/iutzeler/skwdro) · [源码](https://github.com/iutzeler/skwdro/blob/dev/skwdro/operations_research/_portfolio.py) · [示例代码](https://github.com/iutzeler/skwdro/blob/dev/examples/builtin_models/portfolio.py) · [教程](https://skwdro.readthedocs.io/latest/examples/Builtin/portfolio.html) · [PyPI](https://pypi.org/project/skwdro/)
- 未找到 C359 的作者代码、同题复现包或 QuantConnect／Quantopian 笔记本。查阅作者研究页并检索 `"2302.13979" "Wasserstein-Kelly" code implementation github`、`"Wasserstein-Kelly" portfolio implementation site:github.com OR site:pypi.org OR site:quantconnect.com OR site:quantopian.com`，以及 `github distributionally robust Kelly portfolio Wasserstein log utility python implementation`。[作者研究页](https://www.jonli.net/research/)

## 数据、成交与统计

- 固定资产池为 SPY、QQQ、TLT、GLD。行情仅使用 Yahoo Finance 经 yfinance 下载的免费日线及公司行动。下载窗口为 2008-01-01 至 2025-12-31，2010 年前的数据用于预热。样本内（IS）为 2010-01-04 至 2017-12-29，样本外（OOS）为 2018-01-02 至 2025-12-31。两段共用连续的历史配置路径。
- Yahoo 开盘和收盘价采用拆股调整单位，`auto_adjust=False`。信号用 `log((当日收盘价 + 除息分配) / 上一交易日收盘价)`。除息分配包括现金股息及单独列示的资本利得分配。成交按拆股调整后的开盘价计算数量，前收盘的持有份额获得除息分配，收盘计入可用现金。现金在两次调仓间不计息。
- 每月首个交易日开盘调仓。默认用前一交易日收盘后形成的权重。先用当日开盘估值，再以开盘价定量，卖出所得与可用现金覆盖买入及其费用。用当日收盘价估值。单边成本 1 bp，单边滑点 2 bps，均按成交金额计入。
- SPY 基准在相同日期和执行规则下恢复到 100% SPY 权重，使派发现金在月度调仓时再投入。超额夏普用 BIL 当日总回报计算，仅用于事后度量。首日的 BIL 回报从开盘起算。年化使用 252 个交易日，换手率为各次双边成交金额与开盘调仓前价值之比的期间合计。每个 ETF 每次成交方向计一笔。
- 缓存保存 yfinance 返回的原始表，按 CSV 序列化保留列和数值。Yahoo 的底层接口返回 JSON。CSV 首行记录 UTC 抓取时间，同一配置再次运行重用快照。

## 稳健性与前视自查

默认共 6 组参数（`PARAM_COMBOS_TRIED: 6`），含正式配置和 5 组只跑 IS 的对照。半径敏感性检查使用 `δ = 0.10、0.30、0.40`。另测 `δ = 0` 的普通 Kelly 以及成本 5 bps、滑点 10 bps 的高摩擦情景。SPY 是独立基准。正式输出始终使用默认配置。

- **信号滞后。** 回看窗口的最后一行对应成交前一交易日或更早。成交量的输入为当日开盘价、已有份额、前日可用现金和已定权重。除息当日的收盘价及分配均在开盘成交之后入账。
- **数据可得时间。** 信号使用截至信号日收盘可见的日线，分配按除息日纳入收盘收益。没有宏观或财报输入。BIL 收盘回报只用于估算事后超额夏普。
- **拆股与价格。** 交易及估值使用同一拆股调整单位，拆股因子对拆股前价格和份额的缩放在比率与金额中抵消。快照中的拆股事件仅出现在度量代理 BIL。股息和资本利得按每份现金处理，模型不使用 Yahoo 的后向股息调整价格列。
- **样本隔离。** 稳健性回测的行情在 OOS 起点截断。正式模型的回看窗口随时间向前滚动，OOS 可以使用该时点之前的新观测；参数、资产池和日期边界均固定。

## 复现

在此目录执行：

```bash
/workspace/investment-system/strategies/.venv/bin/python strategy.py
```

程序打印抓取时间、价格口径、仅样本内的稳健性结果、三段正式统计及 SPY 基准。最后一行是 `RESULTS_JSON`。

## 已知缺陷与局限

- 无独立非作者审查
- 固定资产池事后选取，四只基金均存续至今。没有退市基金、历史可选资产池或动态纳入规则，存在存续与选择偏差。SPY 与 QQQ 还存在成分重叠。
- IS/OOS 边界为回溯设定。OOS 是历史留出期，市场环境、基金选择与实验设定仍可能受到研究者对历史的了解影响。
- Yahoo 提供事后维护的历史快照。报价、拆股及分配记录可能修订，缺少逐时点历史版本及分配公告时刻。除息日收盘计入现金简化了实际到账日。不同快照也可能有价格或分配差异。
- 理想化开盘成交允许碎股和用同一开盘卖出款买入；费率按金额线性计提。实际排队、冲击、部分成交、税费及资金结算均未建模。模拟日波动和回撤基于收盘，不包含盘中极值。
- 滚动 252 日的经验分布将历史场景等权处理，忽略序列依赖及结构性变化。小半径或接近零的样本均值仍可产生集中配置，满仓权重也可能放大下行风险。半径没有按统计覆盖率校准，理论的独立样本与轻尾假设难以在金融市场成立。
- 论文覆盖一般阶数和范数，并报告 1,000 组股票抽样的横截面结论。本研究求解欧氏二阶特例，只检验一条 ETF 配置路径。固定比例、股票抽样和原论文的样本结果均未复现。交易摩擦在模拟中扣除，但未进入优化目标。
- BIL 含费用和市值波动，只是短期国债回报的代理。其市场回报及现金分配时点与可直接获得的无风险利率存在差异。


## 审查说明

进入仓库前的审查为作者（Codex）自审，不是独立第三方审查。审查记录见 REVIEW_codex_self.md。
