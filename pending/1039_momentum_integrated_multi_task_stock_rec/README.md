# 1039 Momentum-integrated Multi-task Stock Recommendation

研究用途。已回测，待审查（新策略）。

## 论文与方法

*Momentum-integrated Multi-task Stock Recommendation with Converge-based Optimization*，Hao Wang, Jingshu Peng, Yanyan Shen, Xujia Li, Quanqing Xu, Chuanhui Yang, Lei Chen，2025 年首发，2026 年修订。两版论文均为 CC BY 4.0。[arXiv](https://arxiv.org/abs/2509.10461) · [首版全文](https://arxiv.org/html/2509.10461v1) · [修订版全文](https://arxiv.org/html/2509.10461v2)

论文在上证 50、沪深 100 和沪深 300 的 Qlib Alpha360 样本上，用共享主干预测次日收益和五类动量形态，同时引入 Adaptive-k ApproxNDCG 和 CQB。原实验用 2007–2014 年训练、2015–2016 年验证及 2017–2020 年测试，并在沪深 300 上用 Qlib Top50 进行日频模拟。首版明确说明动量训练标签用到信号日后两个交易日的收盘价。

本策略使用共享的浅层神经网络。输入是当日已知的日线价格特征，包括 20/60 日收益、短期收益、相对开高低价及动量线的起止变化。收益头预测下一可执行开盘到随后一日开盘的收益，动量头预测截至随后一日收盘的五类动量形态。默认以 4 日相对收益度量动量，使用 6 个连续动量观测点。动量类按论文排列为转弱、持续负值、震荡、持续正值、转强。按日聚合真实形态，由高到低累计整组，直到覆盖至少 20% 的训练股票，再把这些形态的等级增益归一化为训练目标。以预测形态的期望等级构造截面 softmax 分布，用交叉熵约束排序。收益头用于选股，动量头和截面损失在训练时约束共享表示。使用固定 L2 与 L-BFGS 替代 CQB，以类别交叉熵和截面分布交叉熵替代论文的 ApproxNDCG 项。

## 开源同类实现

- 论文首版提供的官方匿名代码链接返回 HTTP 401，代码授权无法确认。检索公开 GitHub 镜像、复现包和 PyPI 未找到能读取的 MiM-StocR 实现。检索词包括 `MiM-StocR-E6BA`、`MiM-StocR GitHub Wang stock code`、`MiM-StocR replication package PyPI QuantConnect Quantopian`。[论文代码链接](https://anonymous.4open.science/r/MiM-StocR-E6BA)
- Microsoft Qlib（MIT）。阅读了 Alpha360 特征加载器和 TopkDropoutStrategy。参考了以当时价格归一化历史特征、前一会话评分用于执行及分开处理不可成交股票的设计。本策略自行构建少量相对价格特征和每月等权重配，不使用 Qlib 数据包、跌出名单数量限制或撮合代码。[特征加载器](https://github.com/microsoft/qlib/blob/main/qlib/contrib/data/loader.py) · [组合代码](https://github.com/microsoft/qlib/blob/main/qlib/contrib/strategy/signal_strategy.py) · [许可证](https://github.com/microsoft/qlib/blob/main/LICENSE) · [PyPI](https://pypi.org/project/pyqlib/)
- 论文基线 HIST 的作者仓库提供按股票抽取序列表示再做截面共享的模型，可用作比较。它还用概念关联图及市值输入，本策略用共享网络和价格特征表达截面关系。仓库未见明确代码许可证。[HIST 模型](https://github.com/Wentao-Xu/HIST/blob/main/model.py)
- QuantConnect 的 Python 写作教程用月初开盘后执行滞后动量，Quantopian 的公开示例展示如何从截面分数挑选尾部股票。两者与论文的辅助动量学习不同，公开页面未标明适用于所列内容的许可证，仅读作对照。[QuantConnect 教程](https://cdn.quantconnect.com/docs/i/Quantconnect-Writing-Algorithms-Python.pdf) · [Quantopian 示例](https://github.com/quantopian/research_public/blob/master/template_algorithms/long_short_equity_template.py)

策略代码独立编写。

## 数据、回测与复跑

- 行情由 yfinance 从 Yahoo Finance 获取，数据从 2012-06-01 开始，首段用于预热和拟合。研究股票池为按编号预先定义的沪市 600000–600039 和深市 000001–000039，逐日按已知的有效行情筛选。对照是沪深 300 ETF `510300.SS`，首日开盘买入后持有。`^IRX` 取上海开盘前最近一个美国交易日的收益率报价，将年化百分比除以 100 和 252 得到简单日利率，只用于超额夏普。[Yahoo Finance](https://finance.yahoo.com/quote/510300.SS/) · [Yahoo 历史行情口径](https://ca.finance.yahoo.com/quote/510300.SS/history/)
- 样本内为 2015–2016 年，按季度用截止当时已成熟的样本训练。样本外为 2017–2020 年，模型和特征标准化在首次样本外信号时冻结。标签必须早于或等于模型的拟合截止收盘。
- 调仓发生在每月首个交易日开盘，使用截至前一中国交易日收盘的评分和可选名单。按预测收益取前 20% 等权做多。数量按调仓日开盘定价，卖出后按可用现金对买入等比例缩减。默认单边佣金 10 bp、滑点 10 bp，股票卖出额外计 10 bp 的印花税。缺开盘打印、全天零成交的填充行和触及近似开盘涨跌幅阈值的对应方向均无模拟成交。
- `auto_adjust=False` 的开高低收已由 Yahoo 按拆股统一计量。用除息日已生效的现金分配在当日开盘价再投资，构建向前累积的总收益价格；分配日缺开盘价时用此前最近收盘价。使用相对价格特征及可分割价格单位，开盘估值和数量均不读取成交日收盘价。长时间没收盘报价的仓位按配置暂计零，报价恢复后恢复盯市。
- 在策略目录运行 `/workspace/investment-system/strategies/.venv/bin/python strategy.py`。行情原表的 CSV 缓存在 `data_cache/`，首行为 `# fetched_at=<ISO time>`。输出包括样本内、样本外、全期、基准和样本内稳健性结果，末行为 `RESULTS_JSON`。换手率是年化双边成交金额比，成交次数按股票和方向计数。样本内外分段沿用同一连续组合，基准同样在全期首日建仓。
- 事前固定主方案。样本内稳健性比较动量参数 `(3,5)`、`(5,7)`、去掉辅助任务及佣金滑点翻倍。运行时打印 `PARAM_COMBOS_TRIED`，主方案和四项对照合计 5 个组合。

## 前视偏差自查

- 信号和调仓名单截至前一交易日收盘。变更此后行情未改变当期特征或截至该日成熟的训练数据。开盘价格用于目标数量，收盘价用于事后估值。零成交行只用于判定不存在开盘打印，成交量大小不参与选股或数量计算。
- 日线在对应市场时点后使用，分配金额假定在除息日开盘前已公开。`^IRX` 用上海开盘前已结束的美国会话报价，仅用于绩效比较。训练标签在两日后收盘成熟，配置增加滞后时相应顺延。
- 拆股后统一计量对相对特征和可分割仓位的收益相抵，现金分配的前向调整只使用除息日开盘或最近已知收盘。扰动成交日收盘和缩放价格单位的检查符合该口径。
- 首个样本外调仓使用 2016-12-30 收盘时已成熟的训练样本，此后保持同一模型及标准化参数。稳健性输入截断至样本内结束日。

## 已知缺陷与局限

- 无独立非作者审查
- 编号块事后确定，且偏向早期沪深主板和少数行业。Yahoo 可能缺失整段退市股票、代码更替及历史行情，保存下来的股票仍可能带来幸存者偏差。研究股票池不含逐日沪深 300 成分，历史成分名单也未作为筛选条件。
- 样本内外界限为回溯设定，样本外为历史留出期。固定模型可能随市场机制和股票结构变化失效。
- 除息开盘再投资、可分割数量、把各股首笔成交价当作同步执行、当日卖出资金同日可用和零现金利息均为简化。无法模拟竞价排队、成交容量、最小佣金、整手、停牌中断、ST 和 IPO 等不同涨跌幅规则或退市清算。停牌报价和短期沿用旧价、长期零估值均可能偏离最终损益。
- Yahoo 历史行情及公司行动可能事后修订，缺少历史数据版本、配股和现金到账时间等完整记录。美元 `^IRX` 和人民币收益存在币种及利率口径差异。
- 未复现论文的 Alpha360 特征全集、历史指数成员、训练样本、LSTM/GAT/HIST、CQB、ApproxNDCG 和日频 Top50。固定随机种子和优化迭代预算未覆盖多次初始化。月频持有与一日预测期限不同，也可能使信号在持有期内衰减。
