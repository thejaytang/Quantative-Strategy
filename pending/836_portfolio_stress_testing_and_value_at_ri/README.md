# 836 市场状态条件 VaR 与组合压力测试

研究策略以标普 500 ETF（SPY）持有量为调节对象。每周用当前市场状态重加权已有的历史损失，估计持有 SPY 的十日 VaR 和更长窗口内的峰值损失。两项估计分别限制权益比重，其余配置于短期美国国债 ETF（SHV）。策略只做多，无杠杆。

## 论文与改编

Krishan Mohan Nagpal（2024），*Portfolio Stress Testing and Value at Risk (VaR) Incorporating Current Market Conditions*。预印本采用 CC BY-NC-SA 4.0 授权。本文参考方法并独立编写实现。 [arXiv 摘要页](https://arxiv.org/abs/2409.18970) · [全文](https://arxiv.org/html/2409.18970v1)

论文将历史市场特征与后续组合损益类别联合建模，用坐标上升变分推断估计状态和类别后验，再按类别概率重加权历史损益。VaR 算例考察 2020 年，逐日使用 250 个历史观测估计一日和十日 VaR，比较 95% 和 97.5% 两个置信水平。其特征包括美债收益率变化、VIX 或美元指数变化与美元兑日元短期波动。压力测试算例对标普 500 指数和十年期美债各半的组合使用 1,000 个历史观测，在未来 45 日内找不超过 15 日的最重损失，并按损失严重程度和利率方向分类以推导风险因子冲击。论文以算例说明风险估计对市场变化的反应，特征选择和配置规则留给使用者。 [论文第 3、4 节](https://arxiv.org/html/2409.18970v1)

- 使用 SPY 的 60 日对数收益、60 日已实现波动、VIX 对数水平和十年减两年利差。每周以信号日前 756 个交易日单独标准化和拟合三成分、共享协方差的有限变分高斯混合。该估计器只拟合市场特征。逐个历史样本的软归属替代论文中对损益类别的联合后验。
- 以当前状态概率混合各状态的经验损失分布。各状态的历史样本权重按软归属归一化，并加入相当于 20 个观测的均匀权重，避免历史样本稀少的状态完全决定尾部分位数。收益采用开盘至开盘口径。十日 VaR 使用最近 250 个完整结果，峰值损失使用最近 1,000 个完整结果，后者保留论文的 45 日展望和最多 15 日损失区间。两者均取 95% 分位数。
- SPY 目标权重取 100%、4% 除以十日 VaR、10% 除以压力损失三者中的最小值。分位数为零时该约束不起作用。4% 和 10% 是预先固定的 SPY 损失预算。SHV 损益与两资产相关性不进入预算，调仓规则也由本策略指定。压力部分估计 SPY 路径损失，省略论文的多风险因子冲击、分类高斯条件情景和带约束情景。

## 开源同类实现

用论文标题、作者名及 `2409.18970` 搭配 `GitHub replication Python notebook` 查找作者代码和复现包，未找到。另以 `BayesianGaussianMixture variational concentration prior`、`regime conditional VaR HMM`、`QuantConnect Quantopian market regime notebook` 检索官方教程、PyPI、GitHub 和研究笔记本。以下参考仅用于方法比较和依赖库 API，策略代码独立编写。

- scikit-learn 官方有限混合教程和源码（BSD-3-Clause）。教程比较有限 Dirichlet 混合与 Dirichlet 过程在成分权重上的差异。本策略调用已安装库的有限混合估计器，固定成分数、使用共享协方差，并逐期估计历史损失权重。 [教程](https://scikit-learn.org/stable/auto_examples/mixture/plot_concentration_prior.html) · [源码](https://github.com/scikit-learn/scikit-learn/blob/main/examples/mixture/plot_concentration_prior.py) · [PyPI](https://pypi.org/project/scikit-learn/)
- *Unsupervised Discovery of Market Regimes*（未发现许可证，仅参考思路）。阅读了标准化与 GMM 拟合工具。该项目以标普收益、VIX 和利差识别每周状态，展示全样本标准化和滚动标准化的差异。此处采用逐信号回看窗，使用软归属估计损失尾部，省略全样本拟合、硬标签和 HMM 解码。 [GitHub](https://github.com/nickdatak/Unsupervised-Discovery-of-Market-Regimes)
- *Regime-Conditional Value-at-Risk via Hidden Markov Models*（未发现许可证，仅参考思路）。该项目将滚动风险预测与无条件 VaR 比较，并指出危机状态样本稀少。此处以均匀先验平滑加权的经验分位数，另在样本内运行无条件分位数对照。 [GitHub](https://github.com/Qassim-Ali/Regime-Conditional-VAR-using-HMM)
- Quantopian 归档笔记本和 QuantConnect 的 HMM 教程（未确认笔记本许可，仅调研）。它们展示状态识别的用途。策略未引入这两个来源的代码、数据或模型。 [Quantopian 归档](https://quantopian-archive.netlify.app/notebooks/notebooks/quantopian_notebook_385) · [QuantConnect](https://www.quantconnect.com/docs/v2/research-environment/applying-research/hidden-markov-models)

## 数据与回测口径

- 行情由 yfinance 从 Yahoo Finance 获取，包括 SPY、SHV、BIL 的日线和分派。VIXCLS 与 T10Y2Y 由 FRED 公共 CSV 提供。首次运行将未经过策略转换的 yfinance 表格和原始 FRED CSV 缓存在 `data_cache/`，每个文件首行记录实际抓取时间。 [Yahoo Finance](https://finance.yahoo.com/) · [VIXCLS CSV](https://fred.stlouisfed.org/graph/fredgraph.csv?id=VIXCLS) · [T10Y2Y CSV](https://fred.stlouisfed.org/graph/fredgraph.csv?id=T10Y2Y)
- 下载区间为 2007-06-01 至 2025-12-31。正式评估区间为 2012-01-03 至 2025-12-31。2018-12-31 及以前为样本内，2019 年首个交易日起为样本外。样本外沿用已固定规则，逐周以当时可见的数据重新拟合，组合在分界处连续持有。
- 每周首个交易日开盘再平衡，使用前一交易日收盘后可得的信号。开盘价和开盘前的持仓价值决定数量。先卖后买，每笔买卖金额收取 2 个基点成本和 3 个基点滑点，买入受可用现金限制。剩余现金不计息。
- 使用 Yahoo 拆股调整的开盘和收盘报价。在除息日以已知的每份现金分派和前一收盘价向前累乘复权因子，近似分派再投资。模拟以相应的总回报单位记量。开盘数量计算不读取当天收盘价。 [Yahoo Finance 历史报价口径](https://finance.yahoo.com/quote/AAPL/history/?frequency=1mo&period1=1606780800&period2=1767225600)
- 基准为首日开盘买入 SPY 并持有到期，入场按同样费率扣费。超额夏普使用同期 BIL 收益。年化指标以 252 个交易日计算。换手以每次买入和卖出金额之和除以成交前开盘组合价值，再年化。成交数按资产和成交日计数。风险诊断只统计该评估区间结束前已实现的 SPY 损失，峰值及十日预测的观测窗口会重叠。

运行命令（在策略目录内）

```bash
/workspace/investment-system/strategies/.venv/bin/python strategy.py
```

## 稳健性与前视自查

`PARAM_COMBOS_TRIED: 5`。正式配置运行一次。756 日拟合窗替换为 630 日和 882 日各一次，另用等权经验损失替代状态条件分布一次，并将单边成本与滑点同时加倍一次。四项对照均只模拟样本内。脚本最后一行 `RESULTS_JSON` 始终报告默认配置和 SPY 基准。

- **信号时间**。权益特征截至信号日收盘，标准化和状态拟合在信号日之前截止。训练损失窗口必须在信号日开盘时或更早已经结束。信号与成交之间相隔一个交易日。
- **发布时间**。FRED 观测仅向前填充，随后额外滞后两个 ETF 交易日。输入是目前可下载的历史序列，未获取逐日发布档案或原始版本。
- **拆股与复权**。按 Yahoo 的拆股调整单位处理，不重复应用拆股事件。检查了 BIL 在 2017-11-30 的反向拆股，原始报价已反映拆股。分派因子只使用除息日金额和前一收盘价，未来分派不会重写较早的开盘及收盘价格。信号与持仓估值同用这一复权口径。
- **样本分离**。模型滚动更新只读取信号时可知的数据；四项稳健性对照的训练和评价均截止于样本内。分界日期和正式参数固定，样本外统计仅用于报告。

## 已知缺陷与局限

- 无独立非作者审查
- SPY、SHV 和 BIL 是事后选定且存续的 ETF。无存续个股池筛选，仍有基金选择和存续偏差，无法从本样本判断对其他资产和地区的适用性。
- 样本分界属回溯设计，对疫情等市场事件已有历史认知。滚动样本外估计并非事前登记或实盘测试。
- Yahoo 会更正行情与公司行动。FRED CSV 是最新历史版本，两日滞后只能近似原始发布时间。T10Y2Y 的底层来源在 2019 年变更，历史修订和供应商回填的影响未量化。 [FRED 利差说明](https://fred.stlouisfed.org/series/T10Y2Y)
- 使用分数总回报单位、开盘成交及固定费率。未建模开盘流动性、买卖价差的时变变化、容量、部分成交、税费或现金分派到账日。SHV 有利率、流动性和基金风险，BIL 也只能近似无风险收益。
- 市场状态可能突变，历史尾部样本有限且窗口重叠，极端损失能够超过估计。共享协方差和固定先验可能掩盖状态差异，变分拟合也可能停在局部解或达到迭代上限。样本内对照显示，状态条件化对目标权重的增量影响有限。输出报告权重变化和达到迭代上限的次数。
- VaR 和压力预算仅按 SPY 测算。周度调仓会延迟响应，隔夜跳空也可能在调仓前发生。防御配置可能在快速反弹期间落后于买入持有。
- 本策略改变了论文的组合、特征、归一化、更新频率、价格及损益定义，仅保留按状态重加权及压力窗口。未复现论文的日频 VaR 算例、损益类别联合 CAVI、利率方向分类、风险因子冲击估计或带约束情景。 [论文全文](https://arxiv.org/html/2409.18970v1)


## 审查说明

进入仓库前的审查为作者（Codex）自审，不是独立第三方审查。审查记录见 REVIEW_codex_self.md。
