# 749 路径签名日频跨资产配置

仅供研究。运行状态为已回测，审查状态为待审。

## 来源与思路

Owen Futter, Blanka Horvath, Magnus Wiese（2023），*Signature Trading: A Path-Dependent Extension of the Mean-Variance Framework with Exogenous Signals*。[arXiv](https://arxiv.org/abs/2308.15135)

论文将历史资产和外生信号组成带时间坐标的联合路径，把动态仓位写成路径签名的线性泛函。第 3–4 节用 Hoff lead–lag 变换的期望签名和 shuffle 乘积计算有限期损益矩，直接求解均值–方差问题。第 5 节的配对及外生信号实验使用合成数据。市场数据示例展示 TLT 的 2006 年 MACD(10,20) 路径，并用 20 个交易日的投资期比较动量策略和三阶签名策略。该节未给出市场实验完整的数据起止日期及独立样本外切分。论文也指出，期望签名容易受估计噪声和市场状态切换影响，滚动拟合和仓位缩放需要另行研究。[论文第 4–5 节](https://arxiv.org/html/2308.15135)

本实现每天用过去 60 个交易日的 ETF 对数总回报、滞后的 VIX 对数变动和归一化时间构造路径。NumPy 计算一阶净变动、分段线性路径二阶反对称坐标（Lévy 面积），以及从二阶 Hoff lead–lag 坐标得到的已实现二次协变。例如，先出现股市下跌再出现 VIX 上升，与顺序相反但净变动相同的路径，会产生不同的面积。

拟合目标是有限期的组合损益。每日将可用签名特征与下一次开盘可执行、随后持有至再下一次开盘的资产相对等权收益相乘。沿互不重叠的 20 日区块累加该损益基底，用区块末的平均损益作为收益项，对区块末和区块内第 5、10、15 日的累计损益方差施加惩罚，并对协方差作岭正则化。目标函数纳入主动仓位与等权底仓的损益协方差。模型直接估计策略损益矩，省略论文的高阶期望签名、连续时间解和签名有效前沿。中途损益方差用于衡量区块内风险，实际最大回撤仍取决于价格路径和成交。

拟合使用未扣交易摩擦的线性敞口。执行时围绕等权组合缩放主动权重，使目标满足只做多、无杠杆及单资产 65% 上限。每天开盘均可调整，只有当买卖双边合计的目标变动达到开盘组合价值的 5% 才撮合，以减少小额换手。权重上限约束目标，盘中价格变动会造成漂移。

## 开源同类实现

- 作者仓库 `owenfutter/signature_trading`。阅读了 `SigTrader`、`numpy_method.py`，并比较 PyTorch 分支中经验协方差与 shuffle 公式两条路径。借鉴直接拟合损益矩及区分拟合与应用的设计，使用已经结束的 20 日开盘收益区块替代高阶张量估计。仓库未见明确许可，代码独立编写。[作者仓库](https://github.com/owenfutter/signature_trading)
- Gaëtan Ecrepont 的 `gaetanX21/sig-trading`（MIT，2023）。阅读了 `src/trading_strategy.py` 的归一化时间、lead–lag、损益矩和逐步生成仓位代码。采用归一化时间的研究思路，独立实现低阶坐标、区块内风险和滞后开盘撮合。[复现仓库](https://github.com/gaetanX21/sig-trading) · [MIT 许可](https://raw.githubusercontent.com/gaetanX21/sig-trading/main/LICENSE)
- 查阅 `Signatory`（Apache-2.0）的在线签名教程和 `iisignature`（MIT）的分段线性路径计算说明，作为低阶签名定义的参考。运行环境无需安装上述包，未复制其代码。[Signatory](https://pypi.org/project/signatory/) · [在线签名教程](https://signatory.readthedocs.io/en/stable/pages/examples/online.html) · [iisignature](https://pypi.org/project/iisignature/)
- 使用 `2308.15135 QuantConnect Quantopian replication notebook`、`path signature trading portfolio mean variance` 检索平台笔记本，未找到与此论文匹配的平台复现。

## 数据、样本和成交

- 免费 Yahoo Finance 日线经 `yfinance` 获取。资产池为 SPY（美国大盘股）、TLT（美国长期国债）和 GLD（黄金）。`^VIX` 是外生信号，BIL 总回报用于计算超额夏普。未投入资金按零收益处理。缓存保存在 `data_cache/`，日志保留首次取数时间。[yfinance 接口](https://ranaroussi.github.io/yfinance/reference/api/yfinance.download.html)
- 下载窗口为 2007-06-01 至 2025-12-31。2013 年前用于预热及初期拟合。样本内为 2013-01-02 至 2018-12-31，样本外为 2019-01-02 至 2025-12-31。样本内按季度扩展拟合，首个样本外开盘前以样本内末日为截止点重拟合一次并冻结标准化参数和系数。跨界时延续原有仓位及现金。比较基准每天检查相同资产的等权目标，并采用同样的换手阈值、撮合和费用。
- 每个信号使用截至当日收盘的数据，默认下一交易日开盘成交。VIX 比 ETF 信号日额外滞后一交易日。按当时开盘价及开盘估值确定名义成交量。按每边 3 bps 滑点调整买卖价格，再对成交金额收取每边 2 bps 手续费。先卖出，再按可用现金同比例缩减买入。支持模拟零碎份额。
- Yahoo 开收盘价已处理拆分。ETF 从 `auto_adjust=False` 的行情和公司行动数据自行计算总回报，隔夜总回报因子为当日开盘价除以扣除当日除息分配的前收盘价，日内因子为当日收盘价除以开盘价。分配在除息日按总回报口径反映在已有资产价值中。这一口径简化了真实的分红到账和再投资时点。[Yahoo 复权计算](https://stage.help.yahoo.com/kb/adjusted-close-sln28256.html)

## 前视偏差自检

- **信号及数量**。签名截断在信号日收盘，撮合至少滞后一交易日。扰动成交日收盘价后，该日的开盘权重、成交及现金均保持一致。
- **数据发布时间**。Cboe 的 VIX 常规时段日终值可能晚于 ETF 收盘。扰动某日 VIX 值时，最早受影响的是第二个交易日开盘。开盘估值使用该开盘已生效的除息分配。BIL 日回报只参与事后绩效计算。[Cboe 指数方法](https://cdn.cboe.com/resources/indices/governance/Volatility_Index_Methodology_Cboe_Volatility_Index.pdf)
- **拆分与复权**。估值按同标的价格比计算，持仓按美元价值传递。同标的未来拆分对早期价格和分配额的共同缩放会抵消。对样本内历史价格和分配作模拟拆分缩放，原样本内权重、换手和日收益保持一致。供应商纠错和分配历史仍可能改变结果。
- **样本与拟合**。只使用末次开盘已发生的完整训练区块。扰动样本外价格后，样本内序列保持一致。拟合截止点检查确认样本外沿用样本内末日参数。稳健性试验的数据截断在样本内末日。

## 运行和稳健性

在本目录运行 `/workspace/investment-system/strategies/.venv/bin/python strategy.py`。

共运行 7 组策略参数。默认配置用于正式结果。六个样本内场景为 45 日和 75 日窗口、风险厌恶系数 4 和 8、仅保留一阶签名，以及手续费和滑点同时翻倍。先完成上述样本内敏感性检查，再按固定默认配置跑样本外。等权基准单独报告。换手率用成交前的开盘组合价值标准化并年化，成交笔数按实际发生的单资产买卖计数。超额夏普使用组合与 BIL 的日收益差。

固定资产池由当前存续且历史较长的 ETF 组成，存在回溯选品及存续偏差。非重叠训练区块仍可能有序列相关，二阶特征和系数可能随市场状态变化而失效。拟合阶段省略了实际成交约束及费用，日频调仓仍可能产生较高换手。开盘价、固定滑点和零碎份额简化了真实流动性。


## 审查说明

进入仓库前的审查为作者（Codex）自审，不是独立第三方审查。审查记录见 REVIEW_codex_self.md。
