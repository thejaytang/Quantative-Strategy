# 1130_ comparing_deep_learning_models_for_the_t

研究状态：已回测，待审。候选 C590。

## 来源与思路

- **Comparing Deep Learning Models for the Task of Volatility Prediction Using Multivariate Data**，Wenbo Ge, Pooia Lalbakhsh, Leigh Isai, Artem Lensky, Hanna Suominen，2023，CC BY 4.0。[论文](https://arxiv.org/abs/2306.12446)
- 原文对标普 500、纳斯达克 100、黄金、白银和 WTI 原油预测未来波动率。各资产的起始日期不同，结束日期均为 2018-12-31。历史波动率目标是未来 22 个交易日日对数收益率的总体标准差。隐含波动率任务以次日波动率指数为目标。原文以 70/15/15 的时序划分调参和测试，对比持续性、GARCH、MLP、CNN-LSTM、TCN、TFT 等模型，以 MSE 和重复训练后的显著性检验评价预测。原文把外生数据按最近历史记录对齐，并指出不同开源模型实现的控制条件及超参数覆盖范围有限。
- 本研究用 SPY、QQQ、GLD、SLV、USO 代理上述资产，保留 22 日历史波动率标签和相对持续性基准的对数残差预测。每日以 `log(High / Low)^2 / (4 log 2)` 估计 Parkinson 区间方差，取五只基金的 1、5、22 日均方差换算波动率，再取对数，与同窗口的累计对数总收益一起作为联动特征。训练窗内标准化后做多输出 Ridge，联合输入五只基金的特征，为各自的预测目标估计系数。以当日可得的过去 22 日波动率复原预测波动率，取倒数并归一化成纯多头权重。波动率计算使用 1% 年化下限。原文是预测研究，周度配置为本研究增加的检验。

## 开源同类实现

- 检索 GitHub、论文配套代码、PyPI 与 QuantConnect 研究笔记。原论文配套代码 none found；检索词包括 `"2306.12446" github implementation`、`Wenbo Ge volatility prediction source code`、`HAR realized volatility Parkinson Yahoo Python`、`QuantConnect Parkinson volatility forecast`、`PyPI scikit-learn Ridge`。
- `realized-vol-forecast`（MIT）。参考时序切分和重叠标签的隔离思路。其股票任务用次日 Garman–Klass 波动率并含多个模型。本策略逐个核对 22 日标签结束位置，并在进入留出期后冻结最后一次拟合。独立编写实现。[项目](https://github.com/AlexLong152/realized-vol-forecast)
- `vol-decomposition-har`（未找到许可文件，仅阅读）。其源码用 HAR 的日、周、月特征和滚动回归，以波动率阈值控制单资产暴露。本策略以收盘时点为特征锚点，用多资产 Ridge 和开盘份额模拟；公式和实现均独立编写。[项目](https://github.com/hemanthreddyllm/vol-decomposition-har)
- QuantConnect 的 QQQ–TLT 研究笔记（未见单独许可，仅阅读）。文章也把波动率预测用于配置，但另设 CNN-LSTM 和动态目标。本策略按候选规定独立实现五资产归一化配置。未采用该站的数据、模型、权重或代码。[研究笔记](https://www.quantconnect.com/research/20371/volatility-targeted-qqq-tlt-rotation-with-a-multi-scale-cnn-lstm-forecast/p1)
- scikit-learn（BSD-3-Clause）。通过公开 API 使用 Ridge 和标准化器。[PyPI](https://pypi.org/project/scikit-learn/)
- yfinance（Apache-2.0）。通过公开 API 获取日线和公司行动。[项目](https://github.com/ranaroussi/yfinance)

## 数据、回测与时间对齐

- Yahoo Finance 免费日线与公司行动，使用 yfinance，原始下载表序列化缓存于 `data_cache/`，文件首行记录 UTC 抓取时间。BIL 的日总收益只用于超额 Sharpe。没有宏观或财报特征。[Yahoo Finance](https://finance.yahoo.com/)
- 预热数据从 2008-01-01 起请求。回测区间 2012-01-03 至 2025-12-31，IS 截至 2018-12-31，OOS 从下一交易日开始。IS 每个信号月第一次调仓决策时重估，使用最近 756 个标签已完整实现的训练样本。最后一次拟合截至 IS 最后一个收盘，随后冻结标准化与系数。OOS 继续更新当时可见的滚动特征，沿用前一日的仓位和现金。
- **信号与发布时点**。每周首个交易日开盘调仓，权重来自至少一个交易日前收盘，默认一个交易日。日内最高价、最低价、收盘价和当日分派进入下一次可用信号。下单数量只用开盘价、开盘前份额和现金。当日分派在收盘记给前一收盘仍持有的份额。
- **拆分与复权**。用 Yahoo 已作拆分调整的 OHLC，`auto_adjust=False`。分派按除息日独立计入总收益，开盘数量和估值使用拆分调整后的等价份额。特征为同资产的价格比率和收益率；后续拆分对更早整段价格和分派的共同缩放在这些计算及组合估值中抵消。`Adj Close` 不参与权重、数量或估值。[Yahoo 复权说明](https://help.yahoo.com/kb/SLN28256.html)
- **样本隔离**。每个训练行有 22 个交易日的标签形成期，标签结束日不得晚于拟合时点，最终拟合的标签不得跨越 IS 截止日。稳健性检验的行情和标签均在 IS 截止日截断。固定规格的留出期预测误差只用标签能在 OOS 内完整观察的记录。
- **成交与指标**。单边成本 2 bps，单边滑点 3 bps，在开盘成交名义金额上扣除。模型以开盘估值计算扣费后可投资金额，允许碎股，无借贷，现金不计息。等权基准使用同一资产池、调仓时点、成本和滑点。换手率为年化双边成交金额占开盘组合价值的比例，成交笔数按有实质数量变动的标的计，收益为每日收盘间净收益。

## 运行与稳健性

```sh
/workspace/investment-system/strategies/.venv/bin/python strategy.py
```

默认 Ridge 惩罚系数为 10，IS 内比较 3 和 30，另用未经拟合的过去 22 日波动率做持续性预测替代方案。默认配置预先固定，敏感性检验仅报告 IS。运行输出 IS、OOS、全期和等权基准指标，最后一行为 `RESULTS_JSON`。`PARAM_COMBOS_TRIED: 4` 包括默认规格、两个惩罚系数和持续性替代方案。

## 已知缺陷与局限

- 无独立非作者审查
- 五只基金事后固定且均存续，存在产品选择和幸存者偏差。SPY 与 QQQ 成分重叠，黄金与白银可能同向波动。倒波动率权重未使用资产间相关性，不能保证等风险贡献。
- ETF 信号和收益包含基金管理费、跟踪误差和市场交易时段差异。USO 有期货展期与合约配置风险，2020 年的基金结构变化和反向拆分使其与现货 WTI 的差异尤其明显。
- OOS 为回顾性留出期，部分时期早于论文发表。训练标签重叠，预测误差并非相互独立，未做显著性检验。冻结模型可能在后续市场结构变化时失效。
- 以可得日线估算波动率，Parkinson 区间方差看不到隔夜跳空，累计收益和目标则包含隔夜变化。简化模型未复现原论文的隐含波动率任务、宏观变量、GARCH 与深度网络比较、调参和重复训练。原文的预测精度结论不能外推为本配置的收益结论。[论文](https://arxiv.org/abs/2306.12446)
- Yahoo 历史 OHLC 和公司行动可能事后修订，快照不是逐日留档。模拟按除息日收盘计入分派，简化了实际支付延迟与税务。模拟使用分数份额及固定费率，忽略集合竞价的成交容量、部分成交和随市场状态变化的滑点，现金无收益。
