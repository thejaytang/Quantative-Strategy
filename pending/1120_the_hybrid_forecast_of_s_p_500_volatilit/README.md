# C580｜标普 500 混合波动率预测

已回测，待 Gatekeeper 审查。研究对象是用标普 500 波动率预测调整 SPY 的多头敞口。

## 论文与策略

Natalia Roszyk、Robert Ślepaczuk（2024），**The Hybrid Forecast of S&P 500 Volatility ensembled from VIX, GARCH and LSTM models**。arXiv 论文许可为 CC BY-NC-ND 4.0。[论文](https://arxiv.org/abs/2407.16780)

论文使用 Yahoo Finance 的 S&P 500 和 VIX 日线，主数据覆盖 2000-01-03 至 2023-12-21。作者以 22 个交易日的滚动对数收益标准差为标签，比较 GARCH、LSTM、LSTM-GARCH 及加入 VIX 的混合模型。GARCH 阶数由 AIC 网格选定为 (2,2)。LSTM 使用 22 日输入序列、两层各 128 个单元和按训练窗拟合的 Min-Max 缩放，按 252 个观测定期重拟合。论文的预测评估区间从 2015-02-13 起，主要比较 MAE 和 RMSE，并进行了敏感性分析和 LIME 局部解释。[论文全文](https://arxiv.org/html/2407.16780v1)

本实现保留了对数收益、滚动波动率、GARCH(2,2) 预测和 VIX。GARCH 用零均值高斯似然估计，预测未来 22 个交易日的平均条件方差，再转换为年化波动率；与当天指数收益、5/22/66 日历史波动率和 VIX 一起输入随机森林。森林拟合随后 22 个交易日收盘对收盘对数收益平方均值的年化平方根。GARCH 和森林各按 252 个交易日扩展窗重拟合。目标 SPY 权重为 10% 年化目标波动率除以预测波动率，上限 100%，剩余为现金。

## 开源同类实现

用 `2407.16780 Roszyk Ślepaczuk GitHub replication code`、`GARCH LSTM VIX SP500 realized volatility GitHub`、`arch PyPI GARCH S&P 500 rolling forecast` 和 `QuantConnect Quantopian volatility targeting GARCH VIX notebook` 检索论文代码、复现包、教程和策略笔记本。作者的公开复现包为 none found。以下参考均用于阅读方法，代码独立编写。

- **arch（NCSA 许可）**。分析式预测教程用未来冲击的条件二阶矩递推多步 GARCH 方差，并演示如何用截断样本做滚动或扩展估计。本实现延续这些时间边界，使用 SciPy 独立实现 GARCH(2,2) 递推和似然估计，再将整期预测输入森林。[预测教程](https://arch.readthedocs.io/en/latest/univariate/forecasting.html) · [滚动预测笔记本](https://arch.readthedocs.io/en/latest/univariate/univariate_volatility_forecasting.html) · [PyPI](https://pypi.org/project/arch/) · [许可证](https://github.com/bashtage/arch/blob/main/LICENSE.md)
- **VolatilityForecast（公开可读，未声明代码许可）**。其预处理将 VIX、滚动 GARCH 和次日标签对齐。项目用 Student-t GARCH(1,1) 和带注意力的 LSTM 预测 Garman–Klass 日内波动。本实现采用高斯 GARCH(2,2)、前瞻多日收盘收益平方和随机森林，训练时逐个排除尚未完整观测的标签。[仓库](https://github.com/r0gerthaaat/VolatilityForecast) · [GARCH 实现](https://github.com/r0gerthaaat/VolatilityForecast/blob/master/src/models/rolling_garch.py) · [预处理](https://github.com/r0gerthaaat/VolatilityForecast/blob/master/src/data/data_preprocessor.py)
- **sp500-realized-vol（MIT 许可）**。该项目用预测波动率与 VIX 的差构建合成方差互换，并讨论重叠标签和持有期对统计量的影响。本实现把 VIX 当作输入，由 SPY 日线逐日计算组合收益，限定实际模拟调仓时点并计入逐笔摩擦。[仓库](https://github.com/kaikiikeda/sp500-realized-vol) · [回测实现](https://github.com/kaikiikeda/sp500-realized-vol/blob/main/src/volforecast/backtest.py)

## 数据、样本与成交

- 免费公开 Yahoo Finance 日线，经 yfinance 获取 `^GSPC`、`^VIX`、`SPY` 和 `^IRX`。`^GSPC` 从 1985 年开始供 GARCH 预热，其他序列从 2004 年开始。缓存保存 yfinance 原始返回表的完整 CSV 字节和 UTC 获取时间，重复运行优先读取 `data_cache/` 内的快照。
- IS 为 2008-01-02 至 2015-02-12，OOS 为 2015-02-13 至 2023-12-21。全样本回测连续运行，跨过界日时延续原有仓位。森林从 2004 年以后积累完整前瞻标签，每次重拟合仅使用截至当期已经观测完的窗口。
- 每周首个交易日开盘调仓，默认使用上一交易日收盘后生成的预测。成交数量基于 SPY 当日开盘、持有份额和可用现金。单边手续费 2 bps，滑点 3 bps，均按成交金额扣除。允许碎股。现金闲置收益为零。
- SPY 按 Yahoo 拆股调整的 `Open` 与 `Close` 计价，分配额另计。除息日前持有的份额获得分配应收款，除息日收盘时纳入组合价值，满 60 个日历日后转为可用现金。指数收盘价按发布口径使用。基准首日开盘以相同费用买入 SPY 并持有，分配款留存现金。超额夏普以至少滞后一交易日的 `^IRX` 贴现收益率换算为同期国库券代理收益，按日历间隔折算。换手率按成交额除以开盘成交前组合价值并年化。

## 前视检查与稳健性

- **信号滞后**。预测在收盘数据和当日 VIX 收盘值发布后生成，最早在下一 SPY 交易日开盘使用。成交日的收盘价只用于成交后的估值。
- **数据可得时间**。历史模型输入只使用对应信号日及之前的收盘数据。国库券代理收益使用滞后报价，分配额在除息日收盘后记入应收款。
- **拆股与分配**。SPY 的拆股调整口径统一应用于开盘、收盘及份额。样本内 SPY 拆股事件字段为零。分配额独立计入。用实际除息日作前视检查时，修改当日收盘价与分配额仅影响估值，开盘成交量、换手和可用现金保持一致。
- **IS/OOS**。森林的 22 日前瞻训练标签必须在重拟合时刻成熟。回测比较仅使用 IS 数据重算得到的官方规格预测与逐日仓位收益，要求与全样本的 IS 前缀一致。OOS 阶段按固定计划重拟合。
- 正式脚本共运行 6 个参数组合。官方规格之外的预测窗口 17/27 日、目标波动率 9%/11% 及成本和滑点同时加倍均仅在 IS 运行。正式输出来自 `config.yaml` 默认规格。开发时曾用同一批参数组合检查复权开盘的实现，随后移除成交路径对当日收盘复权因子的依赖，保留预设模型与参数。

```bash
/workspace/investment-system/strategies/.venv/bin/python strategy.py
```

## 已知缺陷与局限

- 无独立非作者审查
- 标的与研究区间均为事后固定选择。SPY 是持续存在的单一 ETF，无成分股横截面筛选，仍存在标的选择与存续偏差。结果覆盖的市场及危机路径有限。
- OOS 起点沿用论文中的回溯切分，整段历史已公开。该时序隔离衡量历史泛化，无法提供前瞻样本证据。重叠的前瞻标签降低了独立样本数。
- 论文研究次日的回看波动率预测，没有 SPY 成交策略。本实现改用真正的前瞻多日标签、随机森林和周度目标波动率头寸，省略 LSTM、Min-Max 缩放、GARCH 阶数搜索、逐日 GARCH 重拟合、论文的模型比较与 LIME 分析。论文的输入数据计数也存在口径差异。
- Yahoo 快照含可能修订的历史行情和公司行动，缺少逐日历史发布版本。VIX 的 30 日隐含波动含风险溢价，标普指数风险与 SPY 实际持有期风险存在基差。高斯对称 GARCH 和树模型在尾部波动及结构变化时可能低估风险，周度调仓会滞后于盘中冲击。
- 成交为日线开盘价加固定摩擦的模拟，未建模竞价成交概率、市场冲击、结算、碎股可得性或税费。分配到账用固定 60 日近似，分配中涉及的拆股口径延续数据源，空闲现金按零收益，基准分配款留存现金。`^IRX` 折算值近似国库券收益，和实际可获得的现金回报有差异。
