# 1063_explaining_exchange_rate_forecasts_with

仅供研究，已回测，待审查。

## 原论文与策略思路

**Explaining Exchange Rate Forecasts with Macroeconomic Fundamentals Using Interpretive Machine Learning**，Davood Pirayesh Neghab, Mucahit Cevik, M. I. M. Wahab，2023。[arXiv:2303.16149](https://arxiv.org/abs/2303.16149) · [arXiv 非独占分发许可](https://arxiv.org/licenses/nonexclusive-distrib/1.0/)

论文第 3、4 节使用 2009 年 1 月至 2021 年 12 月的加元兑美元汇率与十项指标，比较 Ridge、LASSO、Extra Trees、XGBoost、LightGBM 和 GRU，并用特征重要性、SHAP 和消融研究分析驱动因素。全样本按 30 个月滚动窗口切成约 24 个月训练和 6 个月测试，按 6 个月推进。论文用 MAE 和 NRMSE 评估汇率水平预测，发现原油、黄金和加拿大股市的重要性会随经济阶段和预测期限变化。[论文全文](https://arxiv.org/abs/2303.16149)

本策略沿用跨资产因子、加元自身滞后变化、Ridge 和 24 个月训练窗口。用 5 日和 60 日的原油、黄金、加拿大股指、美国股指及加元基金变化预测 FXC 相对 BIL 的未来 5 个开盘到开盘交易日的对数总收益差。每周第一个美国交易日收盘后滚动重拟合 Ridge，预测大于零则目标为 FXC，其余目标为 BIL。模型标准化和拟合只使用当时可用的训练样本。输出首次预测的截距和各项系数乘标准化特征值，便于追溯线性预测。

组合映射、ETF 相对收益标签和每周重拟合是本回测的设计。C505 候选条目提出月度切换，本实现采用论文研究过的五日预测尺度并按周切换。原论文的多模型比较、SHAP、经济周期分组、特征消融、低频宏观变量及汇率水平预测误差未复现。[论文全文](https://arxiv.org/abs/2303.16149)

## 开源同类实现

检索了论文题名和编号、作者名及 `code replication`，并用 `CAD USD WTI gold TSX machine learning forecasting`、`FX macro forecasting QuantConnect Quantopian` 和 `site:pypi.org exchange rate forecasting macroeconomic fundamentals` 查找 GitHub、作者实现、复现包、教程和 Python 包。未找到本论文的公开作者实现。下列项目和文档用于研究，策略代码独立编写。

- Rahulgathani 的 EUR/USD 宏观与 SHAP notebook（MIT）将汇率和宏观输入对齐，比较分类模型并分析因子贡献。参考了因子归因的展示思路。原 notebook 有按观测日连接宏观数据的例子，本策略改用按可用日连接的市场代理、滚动 Ridge 和随预测切换基金的逐日模拟。[GitHub](https://github.com/rahulgathani/Macro-Impact-FX-Prediction-EURUSD-ML-SHAP)
- Modjeska 与 Murphy 的多币种预测项目（GPL-3.0）包含加元，其随机森林 notebook 将模型与朴素预测对比，并有打乱时间序列的训练/测试切分。本策略按可实现的未来相对收益拟合，只使用已到期的训练标签，并以 FXC 买入持有为投资基准。[GitHub](https://github.com/dmodjeska/predict_fx_rate_movements)
- Aaron Skinner 的原油与 USD/CAD 项目（未见许可声明）用 ARIMAX 和 VAR 区分同期关联与滞后预测，公开的 R 文件为空。这里只参考其说明中的滞后设计，采用交叉资产 Ridge 和净成本模拟。[GitHub](https://github.com/AaronSkinner489/Exploring-the-Impact-of-Oil-Prices-on-the-USD-CAD-Evidence-from-VAR-and-ARIMAX-models)
- Amat、Michalski 与 Stoltz 的另篇论文复现包（CC BY 4.0）说明了月频基本面实时版本与修订版本的区别。本策略用有观测时间的市场价格代理，未引入该包的数据或程序。[Mendeley Data](https://data.mendeley.com/datasets/yxystdn2hz/2)
- QuantConnect 汇率教程库（Apache-2.0）提供按历史样本估计一次 OLS 的外汇示例。这里只读其方法说明，使用独立的每周重拟合与开盘成交逻辑。[GitHub](https://github.com/QuantConnect/Tutorials)
- scikit-learn（BSD-3-Clause）提供本机已有的 Ridge 与 StandardScaler。按每个训练窗口调用库接口。[PyPI](https://pypi.org/project/scikit-learn/)

## 数据与回测设定

- Yahoo Finance 经 `yfinance` 公开下载日线。FXC 为加元敞口，BIL 为美国短期国库券基金。`CL=F`、`GC=F` 为原油和黄金期货连续报价，`^GSPTSE`、`^GSPC` 为加拿大和美国股指。期货和股指仅作特征。原油用保留符号且适应负价的对称变化率，其余代理用对数收益。[Yahoo Finance](https://finance.yahoo.com/)
- 默认下载自 2007-06-01，回测范围为 2010-01-01 至 2025-12-31 内的美国交易日。IS 截至 2018-12-31，OOS 自 2019-01-01 起。拆分用于历史绩效报告和限制敏感性试验。OOS 按固定规则继续使用当时已经实现的历史训练标签顺序更新模型。所有正式超参数在运行前固定。
- 每周首个美国交易日收盘后生成信号，下一交易日开盘模拟成交。四个外部市场因子的日线至少延迟一个自然日后才纳入，可向前使用最多距原观测日七天的价格。FXC 当日收盘及当日除息可在收盘后计算信号。
- 开盘先卖出旧基金，再按开盘价和可用现金计算新基金份额，允许小数份额。同一目标不反复成交。单边费用 5 bp、滑点 10 bp，分别按开盘名义金额扣除。除息当日只为开盘前已有份额记录应收款，经过 30 个自然日后的首个可用交易日才计入可用现金。已结转现金在下一次切换时使用，留存现金无息。期末以收盘价估值，无强制清仓。
- `auto_adjust=False` 使用 Yahoo 已按拆分统一单位的开盘与收盘报价。回测对现金分红与资本利得分配逐项入账。训练标签与 BIL 超额收益基准以对应价格和分配计算总收益。买入持有基准为首个回测日开盘买入 FXC，采用相同费用与分配处理。
- 年化使用 252 个交易日。换手率为每日买卖名义金额除以成交前开盘组合价值后取年化均值。交易次数按成交的买卖腿分别计数。IS 和 OOS 绩效按连续模拟的每日收益切片。

```bash
/workspace/investment-system/strategies/.venv/bin/python strategy.py
```

首次运行把 yfinance 返回的原始表未经策略处理直接序列化为 CSV，首行记录 UTC 抓取时间。后续运行复用 `data_cache/` 中对应日期范围的快照。`DATA_FETCHED_AT` 为所用快照中最晚的时间。正式指标在终端最后一行的 `RESULTS_JSON`。

## 稳健性与前视自查

- `PARAM_COMBOS_TRIED: 6`。包含正式配置和五个仅用 IS 数据的预定试验。逐次把 60 日窗口换成 40 或 80 日，把 Ridge 系数 α 从 10 换成 1 或 100，以及把费用和滑点同时加倍。每次只改对应设定，试验输出未用于决定正式配置。
- **信号与成交**。周内首次交易日以截至当日的数据触发，信号对应的成交始终滞后至少一日。成交份额只用开盘报价和当时的可用现金，成交日收盘只参与后续计算和估值。
- **可用时间**。外部市场价格按可用日向后对齐。模型输入没有按观测月份回填的宏观发布序列。每条训练标签须在预测日收盘前结束，其起点为该训练样本对应的延迟成交开盘。
- **拆分与分配**。Yahoo 的拆分统一单位在价格与分配金额中一致使用。BIL 在 2017 年 11 月有反向拆分，已统一单位的历史价格未二次乘除拆分系数。成交使用开盘报价，未用当日收盘推算复权开盘。
- **IS/OOS**。敏感性分支在构造输入与标签前截断到 IS 末日。标准化和 Ridge 每次仅拟合当时窗口内已完成的训练标签。正式 OOS 由预定规则逐期更新。
- **运行自查**。单独截断到 IS 的运行与正式结果在 IS 内逐日一致。扰动 OOS 的价格和分配不影响 IS，扰动同日外部因子不影响已生成信号所用特征，单改成交日收盘价不影响成交。另核对了反向拆分附近的价格连续性和两只基金的总收益口径。

## 已知缺陷与局限

- 无独立非作者审查
- 固定股票池与基金标的按当代可查数据回看挑选，存在事后选择和存续偏差。未纳入已关闭的同类基金，也未验证向其他币种的推广性。
- 2019 年切分为回顾性设计，OOS 前段与原论文的数据期重合。论文所报告的因子及其历史关系参与了本策略的研究设计。五项敏感性检查无法消除研究选择偏差。
- FXC 有基金费率、现金管理、分配和跟踪偏差。BIL 的收益受基金费用、市场价偏离和利率影响。连续期货具有滚动断层，尤其是 2020 年原油异常期，无法当作当期现货或可复制的期货持有收益。
- Yahoo 是事后下载的历史快照，可能修订价格与企业行动，未保存当时版本或精确上架时间。因子以一个自然日的缓冲和七日上限近似可用性。跨市场假日及早收市会改变不同因子的信息年龄。
- 开盘标记加常数摩擦、同一开盘切换、零现金利息、按固定延迟结转分配，以及可使用小数份额均为简化。未刻画实际分配支付日期、报价深度、开盘冲击、部分成交、税费或结算限制。模型的理论总收益标签与模拟现金收付口径存在差异。
- 标签跨度重叠，周内假日使实际持有期与五日模型目标不同。Ridge 系数依赖历史状态，分解的是线性预测；系数变化不能确立因果关系。
- 原论文的两国宏观变量、现货和定盘价、不同模型与经济阶段、SHAP 和消融结论均未完整复现。投资绩效和论文的汇率预测误差衡量的是不同任务。[论文全文](https://arxiv.org/abs/2303.16149)
