# 865_joint_return_and_risk_modeling_with_deep

研究状态为待审查。

## 论文与策略

- **标题**　Joint Return and Risk Modeling with Deep Neural Networks for Portfolio Construction
- **作者**　Keonvin Park
- **年份**　2026
- **URL**　[https://arxiv.org/abs/2603.19288](https://arxiv.org/abs/2603.19288)
- **许可**　CC BY 4.0。[论文全文](https://arxiv.org/html/2603.19288v1)

论文将十只美国股票的多元日对数收益序列输入 LSTM，用其输出预测收益，并以预测值估计动态协方差。论文的正文还给出滚动波动率公式，伪代码则把波动率和协方差写成隐状态的函数。组合使用顺序二次规划，在权重和为一的纯多头约束下最大化预测收益与预测波动率之比。

本实现沿用股票池、跨资产 LSTM 和纯多头最大夏普目标。共享的 LSTM 和全连接隐藏层联合输出收益均值、低秩因子和严格为正的对角方差。用多元高斯负对数似然联合训练，协方差由因子外积加对角方差构成。每月以当时已完成的最近 756 个标签重新训练。输入为过去 20 个交易日的日对数收益，预测目标为计划入场开盘至其后第 20 个交易日开盘之间的各股简单总收益。论文以单日对数收益和均方误差训练收益预测器，本实现采用约一个月的标签和联合似然，以配合月度调仓，并补足风险输出的数学定义。训练、推断和回测使用本地 NumPy、SciPy 与 pandas。

## 开源同类实现

以论文全名、作者和 `2603.19288` 搭配 `GitHub`、`replication code`、`CatalyzeX` 检索，未找到作者代码或该论文的复现包。另查找了 PyPI、GluonTS 教程，以及 QuantConnect 和 Quantopian 的 `LSTM mean variance portfolio` 与 `covariance estimation` 研究笔记。下列参考用于理解方法，未复制代码，未使用数据或权重。

- **GluonTS DeepVAR**（Apache-2.0）。阅读估计器和训练网络，借鉴递归状态同时参数化均值和低秩加对角协方差、用联合分布打分的思路。这里直接建模美股收益，只预测一个固定跨度，无协变量、边际分布变换或递归采样。[GitHub](https://github.com/awslabs/gluonts) · [训练网络](https://github.com/awslabs/gluonts/blob/dev/src/gluonts/mx/model/deepvar/_network.py) · [估计器](https://raw.githubusercontent.com/awslabs/gluonts/dev/src/gluonts/mx/model/deepvar/_estimator.py) · [PyPI](https://pypi.org/project/gluonts/)
- **RIEnet Torch**（MIT）。阅读模型说明及可训练层源码，了解其如何把时变协方差结构纳入组合决策。该项目清理样本相关矩阵的谱并求全局最小方差权重，这里联合估计条件均值和风险，通过顺序二次规划求纯多头最大夏普权重。[GitHub](https://github.com/bongiornoc/RIEnet-torch) · [可训练层](https://raw.githubusercontent.com/bongiornoc/RIEnet-torch/main/src/rienet_torch/trainable_layers.py) · [PyPI](https://pypi.org/project/rienet-torch/)
- **QuantConnect Research**（Apache-2.0）和 **Quantopian 协方差讲义**（公开可读，未找到明确许可）。前者的 LSTM 与均值—方差是独立案例，后者讨论样本协方差不稳定；二者均未提供本论文的联合训练实现，本策略不依赖其交易引擎、样例数据或代码。[QuantConnect Research](https://github.com/QuantConnect/Research) · [Quantopian 仓库](https://github.com/quantopian/research_public) · [协方差讲义](https://notebook.community/quantopian/research_public/notebooks/lectures/Estimating_Covariance_Matrices/notebook)

## 数据、样本与执行

- 使用 yfinance 匿名读取 Yahoo Finance 的免费日线与公司行动。股票池为 AAPL、MSFT、GOOGL、AMZN、TSLA、NVDA、META、JPM、V、UNH，BIL 的复权收盘收益仅用于计算超额夏普。原始下载表在任何策略转换前写入 `data_cache/`，CSV 首行记录实际抓取时间，复跑使用同一份快照。[Yahoo Finance](https://finance.yahoo.com/) · [复权规则](https://help.yahoo.com/kb/SLN28256.html)
- 取数范围为 2010 年 1 月至 2024 年 1 月末。十只股票均有行情后开始积累训练历史。样本内从 2016 年 1 月首次开盘成交起至 2019 年末。样本外从 2020 年首个交易日至 2024 年 1 月末，承接前一期仓位和现金。按论文数据章节的起止月份设定下载范围和分割。
- 每月首个交易日收盘生成信号，默认下一交易日开盘成交。以该开盘价、成交前仓位和可用现金确定数量，先计卖出收入，再按可用资金同比缩减买入。佣金和滑点每边各 5 个基点，均按成交额扣除。卖出款可立即用于同次再平衡。等权基准使用相同股票池、调仓日及执行规则。
- 特征用含拆股与股息调整的 `Adj Close`。训练标签用 `Open × Adj Close / Close` 的比值。成交和估值使用仅拆股调整的开收盘价，现金股息按前一收盘的持仓在除息日计入应收，最早于 90 个自然日后转为可用现金。策略及基准的闲置现金收益为零。
- 以 252 个交易日年化。换手为买卖成交额之和除以成交前的可调仓市值，再按日均值年化。每个有实际成交量的股票方向计一笔，忽略浮点舍入量。

## 样本内敏感性

`PARAM_COMBOS_TRIED: 4`。包含默认 20 日输入窗口、15 日与 25 日输入窗口，以及沿用默认信号但佣金和滑点各加倍至 10 个基点的情景。三个变体均只运行样本内。样本外和最终 `RESULTS_JSON` 沿用预先固定的默认配置。

## 前视自查

- **信号和成交。** 月度触发只比较当期和上期交易日所属月份。预测输入和归一化仅使用信号日收盘及此前的数据，训练标签的退出开盘最晚在当日。成交数量只由下一交易日的开盘报价和当时可用的资金决定，成交日收盘用于后续估值。
- **数据可用时间。** 不使用财报和宏观序列。股息在除息日收盘确认，当日开盘不可用，并按固定延迟转为现金。BIL 在回测计算超额表现时使用，不参与预测或下单数量。
- **拆股与复权。** 股数和报价使用一致的拆股单位，股息金额也使用该单位。对预测信号和标签只使用同一股票的价格比或对数差，同一历史前缀被后续公司行动统一乘上的因子会抵消。该推论不涵盖供应商对个别行情或公司行动记录的事后更正。
- **样本隔离。** 三个变体只接收截断至 2019 年末的价格和收益数组。默认参数在样本外固定，逐月训练可使用先前已实现的样本外标签。程序比较独立的样本内模拟与完整模拟的样本内前缀，逐行一致后才输出正式结果。

在本目录执行以下命令。

```bash
/workspace/investment-system/strategies/.venv/bin/python strategy.py
```

## 已知缺陷与局限

- 无独立非作者审查
- 使用论文事后选定的存续大盘股。无法重建历史成分、曾经退市的股票或当时的选股决策，存在存续偏差与股票池选择偏差。
- 沿用论文事后公布的样本切割，样本外仍为回顾性历史检验。它与作者的研究时段重叠，且集中在同一美股股票池和少数市场环境，未进行独立前瞻验证。
- 论文未公开可定位的实现及详细训练设定，正文和伪代码对风险估计表述不同。本实现改用联合高斯似然、低秩风险、月度执行和较长目标期。因需预热、META 上市较晚和成交起点不同，评估窗口也不同。未重现论文的预测方向准确率、预测误差、波动比较及历史均值—方差基准。[论文全文](https://arxiv.org/html/2603.19288v1)
- Yahoo 快照无逐日历史版本，供应商可能追溯修订价格、拆股或分红。无法重建历史发布时间，且多只股票和 BIL 同时缺失的交易日无法由报价并集识别。
- 开盘按单一报价、固定摩擦和分数股模拟，假设同次成交卖出款可立即再投入。未模拟竞价排队、成交量限制、结算期、市场冲击和税费。90 天股息收款是简化假设，未逐笔匹配实际到账时间。预测使用股息调整后的总收益，模拟现金股息按应收及可用时间单独处理。
- 较长的重叠收益标签会降低有效样本量。条件高斯和低秩结构可能低估尾部风险，滚动样本内的条件均值仍有较大估计误差。最大夏普配置可能集中于单一股票，且固定约 20 日的预测跨度与各月实际调仓间隔并不总一致。
- BIL 仅近似无风险收益，其价格、费用与分派会使超额夏普不同于使用短期国债利率的口径。


## 审查说明

进入仓库前的审查为作者（Codex）自审，不是独立第三方审查。审查记录见 REVIEW_codex_self.md。
