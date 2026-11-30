# 1107 · Optimal probabilistic forecasts for risk management

C567｜已回测，待审查。

## 论文与策略

**Optimal probabilistic forecasts for risk management**，Yuru Sun、Worapree Maneesoonthorn、Ruben Loaiza-Maya、Gael M. Martin，2023 年，CC BY-NC-ND 4.0。[原论文](https://arxiv.org/abs/2303.01651)

论文在可能设定有误的概率模型中，直接用目标尾部的评分规则估计参数。第 4 节对 1996-08-14 至 2020-07-30 的 12 个标普指数做日收益预测，以前 1,000 个观测为初始训练窗、后 5,000 个观测为样本外评价，使用扩展窗口。数据来自 Yahoo Finance 和 Global Financial Data。第 5 节用 Yahoo Finance 的 VIX 现货收盘序列拟合 HAR-GARCH，再用 Cboe 的逐合约开盘和收盘价研究 2008-09-24 至 2021-05-28 的近月期货日内对冲。[原论文第 4–5 节](https://arxiv.org/html/2303.01651v1)

- **SPY 左尾**。用百分比对数总收益拟合零均值、正态 GARCH(1,1)，最小化 5% 分位数损失（QS）。从同一预测分布计算次日 5% VaR 和 ES，以 ES 的损失幅度判断是否超过 3%。
- **VIX 右尾**。在对数 VIX 现货上使用日、5 日和 22 日的滞后均值构造 HAR 均值，配合正态 GARCH(1,1) 误差。用当前估计窗口的经验第 80 百分位界定右尾。超过边界的观测计入对数密度，其余观测计入落在边界以下的对数概率（CLS80）。若次日 VIX 的条件第 80 百分位超过论文使用的 40 点，触发高波动警示。
- **配置**。每 21 个交易日用最近 1,000 个已知观测重估两套模型，期间逐日更新条件方差。每周首个交易日开盘按警示数量配置 SPY 权重。零、一、两个警示分别对应 100%、70%、40%，剩余配置 SHY。首个评价日也按滞后信号开盘建仓。

本实现采用论文的 QS、CLS、HAR-GARCH 和 VIX 分位数规则。滚动窗口、定期重估、SPY 的零均值限制，以及结合两种预测的 ETF 配置规则属于本地实现。3% ES 门槛和三级权重是固定研究假设。SHY 用于减持权益后的资金配置，原论文用近月 VIX 期货获得波动率敞口。

## 开源同类实现

原论文复现代码：none found。检索范围包括作者主页、GitHub、PyPI、复现归档和 QuantConnect／Quantopian 风格示例。所用检索词包括 `"Optimal probabilistic forecasts for risk management" replication code`、`"2303.01651" GitHub`、`censored likelihood GARCH VaR Python GitHub PyPI` 和 `QuantConnect Quantopian VIX regime equity bonds notebook`。以下参考均用于阅读，模型和回测代码独立实现。

- **arch（NCSA）**。阅读 GARCH 递推和 VaR 教程，参考其对条件方差、标准化分位数以及预测起点与目标日对齐的说明。这里使用自己的方差递推、平稳参数约束和尾部评分目标。教程展示的是常规似然估计和基于预设样本边界的预测。[GitHub](https://github.com/bashtage/arch) · [VaR 教程](https://arch.readthedocs.io/en/latest/univariate/univariate_volatility_forecasting.html) · [PyPI](https://pypi.org/project/arch/)
- **scoringrules 加权评分文档（Apache-2.0）**。参考对截尾对数评分与条件评分的定义，保留非尾部事件的总体概率项。这里用正态对数累积分布直接计算 CLS，并将目标函数用于 HAR-GARCH 参数估计。[加权评分文档](https://github.com/frazane/scoringrules/blob/main/docs/weighted_scores.md)
- **Focused Bayesian Prediction（CC BY 4.0）**。作者公开的相关论文复现包条目采用面向尾部的贝叶斯预测。本策略用频率学派的滚动评分优化，参考范围限于复现包说明。[Monash 复现包](https://bridges.monash.edu/articles/dataset/Focused_Bayesian_Prediction/13078409)
- **yfinance（Apache-2.0）**。作为 Yahoo Finance 日线下载依赖使用。下载表完整保存在缓存，收益和成交由本策略计算。[yfinance](https://github.com/ranaroussi/yfinance)

## 数据、样本与执行

| 项目 | 口径 |
| --- | --- |
| 数据 | Yahoo Finance 日线，经 yfinance 下载 SPY、SHY、VIX 现货（`^VIX`）和 BIL。每只标的保留 yfinance 原始日线表的完整 CSV 序列化，首行记录 UTC 下载时间，缓存在 `data_cache/`。 |
| 预热与评价 | 价格请求从 2004-01-01 开始。评价区间为 2008-09-24 至 2025-12-31。样本内截至 2023-03-06，样本外从 2023-03-07 开始。样本外继承已有仓位。 |
| 信号与报价时点 | 等待当日 ETF 和 VIX 日线收盘数据。默认移后一个 SPY 交易日执行。周内首次开盘是常规调仓时点，节假日顺延至当周首个交易日。成交数量按开盘价、开盘前已有仓位的价值与可用资金计算。 |
| 价格与分配 | yfinance 使用 `auto_adjust=False`。采用 Yahoo 已做拆分调整的开收盘价，分红和资本利得分配按除息日开盘再投资模拟总收益。VIX 采用指数点位。 |
| 成本与订单模型 | 每笔单边名义金额计 2 基点成本及 3 基点滑点。卖出和买入同按开盘报价加计摩擦，调仓规模预留费用，现金余额保持非负。允许小数份额和同一开盘成交，只做多。 |
| 基准与指标 | SPY 首日开盘买入并持有，计入首笔成本和滑点。超额夏普用 BIL 同期日总收益作代理。年化按 252 个交易日，换手率年化并累计买卖双边名义金额，成交笔数按实际调整的标的腿计数。 |

[Yahoo Finance](https://finance.yahoo.com/)

## 运行与稳健性

在本目录运行。

```bash
/workspace/investment-system/strategies/.venv/bin/python strategy.py
```

脚本输出样本内、样本外、全期及 SPY 基准，最后一行是默认规格的 `RESULTS_JSON`。稳健性覆盖 900 与 1,100 日的估计窗、两套模型改用普通高斯对数评分，以及将单边滑点升至 10 基点。四个变体都仅在样本内运行。输出同时提供 VaR 突破率、VIX 分位数覆盖率及分位数损失的诊断。默认规格和四个变体合计 `PARAM_COMBOS_TRIED: 5`。

## 前视偏差自查

- **信号滞后**。每次滚动拟合及状态更新的最后输入为预测起点的收盘数据。目标权重按交易日移位，至少延后一日于开盘执行。开盘后的价格只参与表现计量。
- **数据发布时间**。VIX 收盘可能晚于 ETF 收盘，执行等到后续交易日开盘。信号只使用市场日线，无宏观数据发布时间假设。BIL 仅用于事后绩效归因。
- **拆分与价格调整**。使用供应商按拆分统一量纲的 OHLC，依赖价格比而无绝对 ETF 价格门槛。核对 BIL 的 2017-11-30 反向拆分附近价格连续。隔夜分配和开盘估值使用前收盘、当日开盘及当日除息金额。未来分配的后复权因子没有进入信号或成交。
- **样本内外隔离**。稳健性模型输入截断至样本内。样本外只按固定规则用当时已有的历史数据滚动重估。脚本比较追加样本外数据前后的样本内预测，要求相同至数值容差。

## 已知缺陷与局限

- 无独立非作者审查
- SPY、SHY 和 BIL 是事后固定且存续的 ETF。回测未覆盖停售、清盘或更换标的，也没有历史候选宇宙可衡量幸存者偏差。
- 样本切点和模型规格为回溯研究设定。样本外区间并非事前登记的盲测，且可覆盖的市场状态有限。
- Yahoo 数据是当前下载的历史快照，缺少逐时点数据版本。历史价格、分配及 VIX 可能事后更正。除息日开盘即时无成本再投资属于简化，实际收到现金的日期与成交规模可能不同。
- 开盘成交假设有充足的流动性，使用固定成本、滑点和小数份额。未建模开盘价差变化、滑点随规模和压力变化、部分成交、市场冲击、结算等待和税负。
- SHY 承受短端利率风险，权益与短债可能一起下跌。周度调仓和隔夜间隔会带来响应延迟，防御性减仓可能错过快速反弹。BIL 是有费用和价格波动的短票据 ETF 代理。
- 未复现论文的专有行业指数样本、近月 VIX 期货对冲、概率触发分支、模拟实验和正式的覆盖率或 ES 优势显著性检验。对数正态 VIX 与正态收益模型仍可能低估跳跃、偏态及极端厚尾。窗口内的尾部观测较少，数值优化可能停于局部解。
