# 909_optimal_two_parameter_portfolio_manageme

研究状态 **已回测**，待审查。

## 论文来源

*Optimal two-parameter portfolio management strategy with transaction costs*，Chutian Ma、Paul Smith，2024。arXiv 永久非独占许可。 [论文](https://arxiv.org/abs/2411.07949) [v2 全文](https://arxiv.org/html/2411.07949v2)

论文第 2 节用独立的标准高斯信号与噪声生成单资产收益，假设只有当期信号与随后实现的收益相关。它对信号施加 AR(1) 形式的指数滤波，并用对称阈值在单位多仓和单位空仓之间切换。第 3 至 6 节在目标收益相关性约束下最大化两次切换之间的期望持续时间，以换仓频率衡量成本。定理 1 给出零额外平滑的局部最优结果。第 6 节区分了局部最优与固定带宽下的相关性比较，第 7 节指出多期信号预测性和更一般仓位仍待研究。论文图示使用模拟序列，没有资产实证样本或实证日期。 [论文全文](https://arxiv.org/html/2411.07949v2)

## 开源同类实现

- `none found`。用 `"2411.07949" github code replication notebook pypi quantconnect`、`"Chutian Ma" "Paul Smith" portfolio signal filtering no trade zone code`、`QuantConnect Quantopian hysteresis momentum upper lower threshold notebook` 检索了论文关联代码、作者发布、GitHub、教程、复现包、笔记和 PyPI，未找到该论文的公开复现。
- **pysystemtrade，GPL-3.0。** 阅读了缓冲带生成及 `apply_buffer` 如何在带内延续仓位。它围绕动态期货目标仓位设带，并支持交易至带边或目标。这里的带固定在标准化信号空间，越界才在 SPY 与现金间切换。只参考设计。 [带宽代码](https://github.com/pst-group/pysystemtrade/blob/develop/systems/buffering.py) [仓位缓冲代码](https://github.com/pst-group/pysystemtrade/blob/develop/systems/accounts/account_buffering_subsystem.py)
- **statsmodels AutoReg，BSD-3-Clause。** 阅读了 `AutoReg` 文档与条件最小二乘实现，核对含截距的一阶滞后回归构造。这里用 NumPy 独立拟合一次，固定系数和残差尺度，并将随后每日的单步创新量交给换仓规则。只参考方法。 [文档](https://www.statsmodels.org/stable/generated/statsmodels.tsa.ar_model.AutoReg.html) [源码](https://github.com/statsmodels/statsmodels/blob/main/statsmodels/tsa/ar_model.py) [PyPI](https://pypi.org/project/statsmodels/)

## 信号与仓位

1. 每个交易日收盘后，计算 SPY 过去 63、126、252 个交易日的累计对数收益。各项先除以截至前一交易日的 63 日收益标准差与对应期限的平方根之积，再等权平均为趋势分数。
2. 用回测开始前的数据将趋势分数拟合为含截距的 AR(1)。用拟合残差的样本标准差缩放每日趋势创新量，即当日趋势减去前一日趋势给出的预测。回测开始后使用固定系数和尺度。取论文第 2 节的方差归一化指数滤波递推，默认 `alpha=0`，保留创新量本身。
3. 信号达到 `+1.0` 时切换至 SPY，达到 `-1.0` 时切换至现金，带内延续上次目标。阈值引用论文图 1 的示例。以现金起步，用下一交易日开盘成交。与原文相比，这里选用可观测价格形成信号，以现金替代空头仓位，用实际价格路径及显式费用计算收益。

## 数据、样本与成交

- 数据为 Yahoo Finance 免费 SPY 和 BIL 日线及公司行动，经 yfinance 下载。`data_cache/` 中的 CSV 保留 yfinance 返回表的全部原始列，首行为 `# fetched_at=<ISO time>`，脚本报告最早一份快照的采集时间。 [Yahoo Finance](https://finance.yahoo.com) [yfinance Apache-2.0 许可](https://github.com/ranaroussi/yfinance/blob/main/LICENSE.txt)
- 使用 Yahoo 已作拆股调整的开盘和收盘价。分红和资本利得分配以除息日为准，以除息日前一日收盘价计算分配比例，并将分配调整因子向前累积。开盘和收盘使用同一日因子。成交数量只由开盘价、上述因子、成本和可用现金决定。持仓隔夜跨越除息日时计入分配调整。 [Yahoo 复权说明](https://help.yahoo.com/kb/finance-for-web/adjusted-close-sln28256.html)
- 配置请求日线从 2005-01-01 至 2025-12-31。SPY 的 AR(1) 校准截至 2008-12-31，最初的日线用于指标预热。样本内为 2009-01-02 至 2018-12-31，样本外为 2019-01-02 至 2025-12-31。仓位和资金连续通过分界，分期统计以各段起点重新计量收益及回撤。
- 交易费用和滑点分别为单边 5 bps。滑点使买价提高、卖价降低，费用按滑点后的成交金额计算。开仓按现金余额倒算可负担的份额，平仓卖出全部份额，现金余额始终非负。允许零碎份额，闲置现金收益为零。
- 基准从样本内第一天开盘起买入并持有 SPY，使用相同费率及滑点。超额 Sharpe 从每日策略收益减去 BIL 的收盘到收盘总收益后计算。年化按 252 个交易日，换手为按未加滑点的开盘价估值的单边成交金额占成交前资金的比例之年化均值。

## 稳健性与前视自查

- `PARAM_COMBOS_TRIED: 7`，包括默认规格。六个替代设定只在样本内运行，分别为阈值 `0.75`、`1.25`，平滑参数 `0.10`、`0.20`，费用与滑点同时翻倍，以及用校准期标准化的原始趋势替代 AR(1) 创新量。默认规格预先固定。
- **信号滞后与数据可得性。** 日线收盘数据进入当晚的信号，至少延后一个交易日开盘成交。因子所需的除息额按开盘前公告已知处理。BIL 当日收盘只用于事后绩效对照。策略没有宏观或财报型输入。
- **拆股与分配。** 拆股采用 Yahoo 的统一份额口径，分配比例以此前收盘为分母。改动成交当天的收盘不改变当日开盘价格或成交规模，且当日最终估值会反映该收盘变动。
- **样本切分。** AR(1) 校准在样本内和样本外之前一次完成，稳健性限定在样本内。截断样本外数据后检查样本内的信号和仓位保持一致。

## 运行

在此目录运行 `/workspace/investment-system/strategies/.venv/bin/python strategy.py`。脚本打印样本内、样本外、全期、基准和稳健性结果，最后一行为 `RESULTS_JSON`。

## 已知缺陷与局限

- 无独立非作者审查
- SPY 与 BIL 是事后固定选定且存续的 ETF。回测没有逐期可选资产全集，也没有检验标的更换、基金清盘或指数之外的市场表现。校准窗口和样本内外边界是对历史的回溯切分。
- 原论文的零额外平滑结论依赖独立高斯信号、单期预测性和单位多空仓位等设定。真实价格构成的创新量会受波动聚集、短期冲击和结构变化影响。没有复现论文的模拟图、期望持续时间优化、约束收益前沿或相关性改进下界。 [论文全文](https://arxiv.org/html/2411.07949v2)
- AR(1) 系数和残差尺度固定为校准期估计，多期限累计收益本身存在重叠，创新量也可能保留自相关。趋势创新可能频繁跨阈、产生费用并在上涨时长期暴露不足。
- 开盘模型假设开盘价格加固定滑点即可成交，支持零碎份额及即刻资金结算。没有建模开盘集合竞价的成交能力、流动性冲击、税、资金利息、股息实际到账日或再投资摩擦。BIL 也有费用和价格波动，只是无风险收益率的代理。
- Yahoo 快照不是逐日保存的历史版本，价格、分配额、除息日及拆股记录可能被事后更正。调整依赖当前快照的拆股口径和历史除息记录。除息日的分配处理是总收益近似，可能与实收现金时点及供应商 `Adj Close` 存在差异。


## 审查说明

进入仓库前的审查为作者（Codex）自审，不是独立第三方审查。审查记录见 REVIEW_codex_self.md。
