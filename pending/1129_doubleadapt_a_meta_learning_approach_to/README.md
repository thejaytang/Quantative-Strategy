# 1129_ doubleadapt_a_meta_learning_approach_to

研究用途，对应候选 C589，待 Gatekeeper 审查。

## 思路与论文来源

DoubleAdapt: A Meta-learning Approach to Incremental Learning for Stock Trend Forecasting · Lifan Zhao, Shuming Kong, Yanyan Shen · 2023。论文引用许可为 arXiv 非独占分发许可，会议版版权归作者并授权 ACM 出版。 [arXiv](https://arxiv.org/abs/2306.09862) · [许可](https://arxiv.org/licenses/nonexclusive-distrib/1.0/) · [KDD 2023](https://doi.org/10.1145/3580305.3599315)

论文用两个适配器处理市场分布漂移。数据适配器变换特征和收益标签，模型适配器学习每次增量拟合的初始参数。模型先在较早、标签已兑现的样本上做一步更新，再用较晚样本的预测误差改善两个适配器。论文在中证 300 和中证 500 上使用 Qlib Alpha360（过去 60 日的量价、VWAP 等六类数据），依次用 2008–2014 年训练、2015–2016 年验证、2017 年至 2020 年 7 月测试。论文采用 20 个交易日的任务间隔、八头适配、温度 10 和标签惩罚 0.5，并在附录讨论任务间隔、学习率和头数的敏感性。 [论文全文](https://arxiv.org/html/2306.09862)

本实现将这个训练次序用于美股横截面预测。输入为多期限价格趋势、波动、日内区间、收盘位置和相对成交量，以当日截面标准化。固定余弦门控混合八组可学习的逐特征仿射变换及标签仿射变换。线性预测器从可学习的初值出发，在最近的已知标签上做一步梯度更新。外层每 20 个交易日以较晚的已知标签计算误差，通过内层更新求精确梯度，并同时更新初值及数据适配器。标签为从计划开盘成交到五个交易日后开盘的对数总回报，按起始信号日的截面标准化。每五个交易日按模型得分选取前 20% 等权做多。

## 开源同类实现

- 作者的 Qlib 实验分支（MIT）。阅读实验入口和说明，参考任务滚动、按标签周期截断训练数据和标签标准化。这里独立编写 NumPy 模型，以固定美股篮子、开盘撮合和定期等权替换中证成分、Qlib 价格处理及 TopkDropout。另检索到向 MIT 许可的 Microsoft Qlib 提交的同一方法的合并请求。 [论文中的仓库地址](https://github.com/SJTU-Quant/qlib/) · [实验入口](https://github.com/SJTU-DMTai/qlib/tree/main/examples/benchmarks_dynamic/incremental) · [MIT 许可证](https://github.com/SJTU-DMTai/qlib/blob/main/LICENSE) · [合并请求](https://github.com/microsoft/qlib/pull/1560/files)
- 作者的独立 DoubleAdapt API（公开仓库未列明许可证）。阅读 `src/net.py`、`src/model.py` 和 README，参考多头门控、训练标签变换、推断时逆变换和成熟标签掩码。这里用固定原型、对角变换以及混合后仿射函数的精确逆，由解析梯度实现，无代码移植。 [官方 API](https://github.com/SJTU-DMTai/DoubleAdapt)
- PyPI `pyqlib`（MIT）作为上游工具包参考，未安装、导入或使用其数据。 [PyPI](https://pypi.org/project/pyqlib/)
- 查到的第三方 GitHub 项目包括台湾股票课程项目和通用时间序列实现，两个仓库均未列明许可证，未采用代码或数据。 [台湾股票课程项目](https://github.com/yukunlin1124/deep_learning_stock_trading) · [通用时间序列实现](https://github.com/graceyangfan/DoubleAdapt)
- 用 `DoubleAdapt stock replication tutorial notebook yfinance`、`DoubleAdapt PyPI pyqlib`、`DoubleAdapt QuantConnect Quantopian Kaggle notebook implementation` 检索教程、复现包和笔记本；未找到另外适用的 QuantConnect、Quantopian、Kaggle 或独立 PyPI 实现。

## 数据、回测与时序自查

- 通过 `yfinance` 获取 Yahoo Finance 的免费日线、成交量和公司行动。配置列出固定的 30 只跨行业美股。SPY 为买入持有基准，BIL 的日总回报用于超额夏普。原始下载表按标的保存到 `data_cache/`，每个 CSV 的首行记录抓取时间。[Yahoo Finance](https://finance.yahoo.com/)
- 数据预热自 2013 年开始。回测范围为 2016-01-01 至 2025-12-31 内的交易日。IS 为 2016–2019 年，OOS 为 2020–2025 年。仿真在分界处连续运行，预先固定模型规格；进入 OOS 后只按既定规则使用当时已成熟的标签更新。现金余额不计息。
- 信号滞后与可得时间。信号仅用截至交易日收盘的价格和成交量，无基本面或宏观发布项。标签止于信号后 `signal_lag_sessions + horizon_sessions` 个交易日的开盘，保守地等到该日收盘才可加入内外层样本。每次预测按 `signal_lag_sessions` 延迟，默认在下一交易日开盘成交。买卖数量取决于当日开盘价、开盘资产价值及当时可用现金，先卖后买，买单按含费可用现金等比例缩减。
- 拆分和分红。使用 Yahoo 的拆分调整 OHLC，并以除息日的分红、资本利得分配和上一交易日收盘构造从样本起点向前累乘的总回报因子。有分配的当日开盘估值只使用该因子和开盘价。当日收盘价仅进入收盘估值和此后的信号，未来的分配因子不会乘入过去的数据。拆分的历史单位调整在同一标的的价格比值和等权美元头寸中相消，成交量使用对自身历史的比值，并在已报告拆分时重新积累成交量特征。
- 成交双边佣金各 5 bps，滑点各 5 bps。卖出价按开盘价减滑点，买入价按开盘价加滑点，佣金按成交额计算。换手率为双边开盘成交名义额占开盘交易前资产价值的日比例，按 252 个交易日年化。每个标的每次有成交的买卖记为一笔，样本末按收盘市值计价。
- `PARAM_COMBOS_TRIED: 4`。默认支持窗为 20 个交易日，运行正式全段。稳健性仅用 IS，支持窗分别改为 15 和 25 日，另保留 20 日并把佣金和滑点各加倍。各支持窗共用外层更新日历，待预热数据充足时开始更新。SPY 是固定基准。对独立截断的 IS 数据重跑同一默认规格，逐日核对默认全段在 IS 内的结果。

在本目录运行 `/workspace/investment-system/strategies/.venv/bin/python strategy.py`。

## 已知缺陷与局限

- 无独立非作者审查
- 资产篮子为事后固定的长历史美国大型股。没有历史成分及退市标的，有幸存者偏差，结果只适用于该选定篮子。SPY 与该组合的行业配置不同。
- OOS 是回顾性切分，且只有单一美国市场及一个固定篮子。OOS 为按时间顺序更新的走步实验，期间的成熟标签会用于后续更新。没有前瞻跟踪或独立样本的证据。
- Yahoo 下载是最新历史快照，可能含历史更正、公司行动误差、四舍五入和重述。公司行动用除息日、拆分调整价格和合成再投资处理，实际股息支付、到账及税务时点可能不同。遇到不完整的固定面板会停止回测。
- 开盘数据来自日线而非逐笔撮合。模拟允许碎股、即时以卖出净额支付买入、全额成交，未模拟拍卖流动性、费用下限、冲击成本或停牌处理。固定滑点无法覆盖压力市场。
- 用小型量价特征代替 Alpha360 和 VWAP，用线性内层、固定原型、对角数据适配及精确梯度代替原论文的神经网络和一阶近似。使用一次按时间顺序预热，省略离线任务洗牌、多轮早停、多模型基线和多随机种子比较。预测窗口、再平衡频率、投资组合规则以及报告指标也与论文不同。 [论文全文](https://arxiv.org/html/2306.09862)
- 外层更新依赖近期已知标签，可能遗忘旧状态，或在突发制度变化和短暂噪声中失效。窗口和成本的局部敏感性只覆盖有限替代设定。 [论文结论与附录](https://arxiv.org/html/2306.09862)
