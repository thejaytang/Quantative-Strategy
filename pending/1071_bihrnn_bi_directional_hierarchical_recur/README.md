# 1071_bihrnn_bi_directional_hierarchical_recur

研究状态为已回测，待 Gatekeeper 审查。

## 原始研究

Maya Vilenko（2025），**BiHRNN -- Bi-Directional Hierarchical Recurrent Neural Network for Inflation Forecasting**。[arXiv:2503.01893](https://arxiv.org/abs/2503.01893)，[arXiv.org perpetual non-exclusive license](https://arxiv.org/licenses/nonexclusive-distrib/1.0/license.html)。

论文使用美国 CPI-U、加拿大 CPI 和挪威 CPI。美国数据有九层分类，美国、加拿大和挪威的总指数各有 476、121 和 172 条月度对数变化观测。论文将各序列按时间顺序分为前 75% 和后 25%，并以预测误差和相关系数比较模型。BiHRNN 先训练基础模型，再将父类和子类的模型参数冻结为锚点，在各节点的 GRU 预测误差上加入双向参数惩罚。论文还用 Optuna 设置超参数，并对加拿大部分缺失的消费篮子权重做回归补全。美国样本中，论文报告的改善主要出现在细分项，并指出总指数单独建模有竞争力。论文评估的是 CPI 预测，SPY/TIP 配置规则由本策略提出。[论文全文](https://arxiv.org/html/2503.01893)

## 策略与模型

以美国总 CPI 为根，核心 CPI、食品与饮料、能源为第一层，住房中的 shelter 和居家食品分别挂在核心 CPI、食品与饮料下。用未季调指数的 12 个月对数差分度量同比通胀，保留论文的月度频率和默认 12 期输入窗口。

每个节点使用自己的历史同比序列。先拟合独立岭回归，再在同一训练窗口内对节点斜率加入向父节点和子节点锚点收缩的惩罚。同一父节点的直接子节点等权，两个方向的惩罚强度相同。节点的均值、尺度、独立斜率和收缩后斜率均由当时可用的训练样本计算。这里用线性系数收缩实现跨层级信息共享，也用第一层预测在配置时交叉确认。

月末收盘用当时允许的最新 CPI 月份做输入，直接预测下个持仓月的同比通胀。只有总指数和三个第一层分项中至少两个的预测同比均高于各自最近可用的同比时，才配置 TIP。其余情况下配置 SPY。每期集中持有一只 ETF，无杠杆。若该月输入窗口缺数，则沿用此前配置。训练从历史预热数据起扩展至样本内末期。样本外继续输入新公布的观测，沿用样本内末期的所有模型参数。

## 数据、样本与执行

| 项目 | 口径 |
| --- | --- |
| CPI | FRED 免费 CSV，使用 BLS 的月度未季调 `CPIAUCNS`、`CPILFENS`、`CPIFABNS`、`CPIENGNS`、`CUUR0000SAH1`、`CUUR0000SAF11`，从 1998 年 1 月起预热。 |
| 交易与基准 | Yahoo Finance 经 yfinance 获取 SPY、TIP、BIL 日线与分派。从 2007 年 12 月起读取行情，买入持有 SPY 为基准，BIL 总回报用作超额夏普的参照。 |
| 回测区间 | 样本内为 2008-01-02 至 2018-12-31，样本外为 2019-01-02 至 2024-12-31。 |
| CPI 发布滞后 | 在月份 M 的最后一个交易日收盘，最多使用 M−5 及更早的 CPI。该统一延迟覆盖已查到的 2016 年 5–8 月总 CPI 和核心 CPI 在 2016-10-18 发布的更正。统计期为 2016 年 5 月的数据最早在 2016 年 10 月月末使用。 |
| 成交时点 | 月末收盘生成信号，下一交易日开盘成交。先卖后买，用开盘价与可用现金确定买入数量，当日收盘用于计价。目标相同则不换仓。 |
| 成本 | 每笔买卖按单边收取 2 bps 手续费和 3 bps 滑点。滑点使买入价格上浮、卖出价格下浮。买入数量预留全部费用，现金余额始终非负。 |
| 价格调整 | `auto_adjust=False`。使用 Yahoo 按拆股统一口径的开盘和收盘价格，按除息日给原仓位计入分红及资本利得分派。留在同一资产时按开盘价再投资，换仓时将分派计入买入前的现金。 |
| 指标 | 日频按 252 个交易日年化。超额夏普使用策略日回报减去 BIL 日回报。换手按开盘成交总名义额除以成交前资产金额后年化，买卖两腿分别计入笔数。基准在起始日同样计入买入成本。 |

[FRED CSV](https://fred.stlouisfed.org/graph/fredgraph.csv?id=CPIAUCNS,CPILFENS,CPIFABNS,CPIENGNS,CUUR0000SAH1,CUUR0000SAF11) · [Yahoo Finance](https://finance.yahoo.com/) · [BLS CPI 发布及更正规则](https://www.bls.gov/opub/hom/cpi/presentation.htm) · [BLS 2016 年 10 月更正](https://www.bls.gov/bls/errata/cpi-price-corrections-10182016.htm)

## 开源同类实现

- Maya Vilenko 的论文代码。公开仓库未声明许可证。阅读了美国双向模型的训练配置、流程和损失实现，参考了 12 个月序列以及先固定基础参数、再进行双向收缩的思路。策略重新实现训练和执行，未使用原仓库的数据、检查点或代码。[Maya-Thesis](https://github.com/mayavilenko/Maya-Thesis)
- Barkan 等人的前身 HRNN。公开仓库未声明许可证。阅读了 `hierarchical_gru.py` 和 `model/h_gru_model.py`，其中按层训练并向父节点的 GRU 参数收缩。策略加入子节点方向，用当时可用的样本拟合岭回归锚点，无需 TensorFlow 或 PyTorch。[CPI_HRNN](https://github.com/AllonHammer/CPI_HRNN)
- Nixtla 的 HierarchicalForecast，Apache-2.0。查阅其向上汇总和向下分配的统计预测接口。本策略借鉴了区分层级方向的做法，CPI 节点用于参数共享与方向确认，各预测值无需满足加总约束，也无需安装该包。[HierarchicalForecast](https://pypi.org/project/hierarchicalforecast/)
- QuantConnect 的 CPI 示例，论坛示例未见独立代码许可证。只阅读了按公布日期识别通胀环境的说明。策略使用预测和两个固定 ETF，数据从 FRED 与 Yahoo Finance 直接下载。[Consumer Price Index Strategy](https://www.quantconnect.com/forum/discussion/14270/consumer-price-index-strategy/p1)
- Quantopian 风格的 ETF 配置示例，公开 Gist 未声明许可证。仅比较了静态跨资产配置和本策略的条件配置思路。[Quantopian backtest - 10 asset classes](https://gist.github.com/shankarps/bd06ca02642815da7174db3c423bfd90)

## 运行与敏感性检查

在本目录运行下列命令。首次执行下载公开数据，随后重用 `data_cache/`。文件首行记录 UTC 下载时间，后续内容分别保留 FRED 响应原始字节和 yfinance 返回的原表首次 CSV 序列化。脚本最后输出 `RESULTS_JSON`。

```bash
/workspace/investment-system/strategies/.venv/bin/python strategy.py
```

默认规格以 12 个月窗口、0.20 层级惩罚和配置中的交易成本运行。样本内检查 9 与 15 个月窗口、0.10 与 0.40 层级惩罚、仅用总 CPI，以及双倍手续费和滑点。正式结果始终由默认配置生成。开发期间的两个月滞后版本共运行过 7 个组合，发现 2016 年更正的时点问题后全部作废。修正版运行 7 个组合，包括默认规格与六个样本内对照。累计 `PARAM_COMBOS_TRIED: 14`，复跑同一规格不另算。

## 前视偏差自查

- **信号与成交**。按交易日历在月末收盘确定信号，成交日严格晚于信号日。成交日在开盘估值、扣减卖出成本并计算买入数量。当日收盘仅用于记录当天回报。
- **数据可用时点**。训练标签和特征均使用信号截止月及更早的未季调 CPI，样本外模型的训练标签最晚到 2018 年 7 月。五个月滞后适用于全部信号和训练标签，覆盖已查到的 2016 年全国总指数和核心指数更正。FRED 返回当前版本，仍有罕见历史更正的剩余风险。[BLS 更正公告](https://www.bls.gov/bls/errata/cpi-price-corrections-10182016.htm) · [FRED 数据更新说明](https://fred.stlouisfed.org/help/data/understanding-the-data/how-does-fred-update-its-database)
- **拆股与分派**。使用 Yahoo 统一拆股单位的价格与分派。分派在除息日记入原仓位，未来分派和后复权价格均不进入信号或开盘定量。
- **样本隔离**。样本内每次拟合都截断在当时可用的最后观测。样本外冻结参数与缩放量，敏感性检查只接收样本内数据。经济规则和修正后的统一滞后按论文思路及数据时间要求固定。

## 已知缺陷与局限

- 无独立非作者审查
- 使用当前仍存续的 SPY、TIP、BIL 回溯历史。三只 ETF 在样本开始前已上市，事后固定券种仍有资产选择和幸存偏差。比较结果不能代表包含已清盘基金的历史市场。
- IS/OOS 日期是回溯设定的，样本外也早于论文公开，因而属于时间切分的历史模拟。单一美国样本和少量通胀周期限制了推断，且固定参数可能无法适应结构变化。
- FRED 的当前版本无法逐次重建初次公告。未季调口径避开常规季调重算，固定延迟覆盖文档中的已知更正，并会牺牲信号时效。意外长延误及未记录的历史更正仍可能影响结果。Yahoo 也可能更正历史行情或公司行为。重现时应保留同一缓存。[BLS CPI 处理说明](https://www.bls.gov/opub/hom/cpi/presentation.htm)
- 成交按日线开盘模拟，支持碎份额，采用固定手续费和滑点。分派以除息日计入并在开盘处理，简化了实际到账、结算、税费和开盘流动性。未建模市场冲击与容量。
- 总 CPI 或分项的预测能力不能直接推出 TIP 相对 SPY 的表现。TIP 受实际利率与久期影响，SPY 受盈利、估值与风险偏好影响，两者都可能在高通胀时下跌。
- 原论文的 GRU、Optuna、消费权重、加拿大缺权重填补、多国样本及完整 CPI 树均未复现。采用六条美国序列、同比率、直接多步线性预测和等权收缩。部分节点篮子重叠，模型只利用层级关系做系数收缩，预测值之间不保证加总一致。[原论文](https://arxiv.org/abs/2503.01893)
