# 871_enhancing_portfolio_optimization_with_de

研究状态为新策略，待审查。

## 论文与策略思路

C542 · *Enhancing Portfolio Optimization with Deep Learning Insights*，Brandon Luo、Jim Skufca，2026，CC BY 4.0。[arXiv:2601.07942](https://arxiv.org/abs/2601.07942)

论文第 3 节在 VTI、AGG、DBC 和 VIX 指数收盘序列上复现牛津 LSTM，直接最大化组合夏普比率，用 softmax 产生多头权重。原始行情覆盖 2006 年 2 月至 2020 年 4 月，初始训练截至 2010 年，后续每两年重训。延长实验截至 2023 年底，并比较不同资产池、扩展后的宏观特征和带迁移学习的 Transformer。后者以 1986 年起的股票、债券、黄金及历史波动代理预训练，再用 ETF 样本微调。第 4 至 5 节报告 LSTM 的效果随资产池和市场时期变化，追加宏观特征也未解决疫情期间的模型弱点。[论文全文](https://arxiv.org/pdf/2601.07942v1)

本研究保留多资产多头、状态变量、504 个交易日回看和直接优化组合夏普的思路。每个信号把最近 504 个交易日划成 24 个连续的 21 日窗口。每个窗口含四只 ETF 的累计总收益与日收益波动率，以及窗口末端的滞后 VIX 和美国十年期收益率。两个注意力头分别从均匀和偏近期的权重出发学习汇总历史窗口，将结果与最新窗口一并输入 softmax 配置层。目标权重与等权先验混合。训练直接最大化历史单日开盘间组合收益的夏普比率，并对参数施加 L2 惩罚。采用单层注意力池化和固定的等权先验，省去编码器、解码器、预训练和微调。可持有的第四只资产为短债 ETF SHY，VIX 只作特征。

## 开源同类实现

作者专属代码或复现包，none found。查找了 arXiv 全文及代码索引、GitHub、PyPI、教程和 QuantConnect 研究笔记。检索词包括 `"Enhancing Portfolio Optimization with Deep Learning Insights" Luo Skufca GitHub`、`"2601.07942" code replication notebook`、`"Deep Learning for Portfolio Optimization" Zhang Zohren Roberts GitHub`、`deepdow SharpeRatio PyPI` 和 `site:quantconnect.com regime asset allocation hidden markov ETF research notebook`。

- `hskad/Deep-Learning-Based-Portfolio-Optimization` 是牛津前作的公开复现，未找到许可证。查阅特征、模型及滚动评估源文件，参考其用按时序切分的窗口训练 softmax 配置器及以负夏普作为损失的思路。本实现以注意力汇总多资产与状态窗口，标签对应滞后开盘后的持有区间，并在开盘仿真中独立扣费。[GitHub](https://github.com/hskad/Deep-Learning-Based-Portfolio-Optimization)
- `deepdow`（Apache-2.0）。查阅损失源文件和入门教程，参考其区分特征窗口、间隔及未来收益区间的方式。该库的夏普损失按样本的持有区间计算，本实现将连续单日组合收益组成时间序列计算训练夏普，以 NumPy 和 SciPy 独立编写。两项参考均仅采用方法思路。[GitHub](https://github.com/jankrepl/deepdow) · [损失源文件](https://github.com/jankrepl/deepdow/blob/master/deepdow/losses.py) · [PyPI](https://pypi.org/project/deepdow/) · [入门教程](https://deepdow.readthedocs.io/en/latest/auto_examples/end_to_end/getting_started.html)

## 数据与回测设置

- 数据只来自经 `yfinance` 获取的 Yahoo Finance 免费公开日行情与公司行动。固定池为 VTI、AGG、DBC、SHY，状态指标为 `^VIX` 和 `^TNX`，超额夏普参照为 BIL。等权基准用同一资产池、每日开盘调仓及相同费用。首次运行将 `yfinance` 原始行情表序列化成带 UTC 获取时间的 CSV，后续可直接使用同一快照。
- 2006-03-01 起为预热与初始训练。回测区间为 2011-01-01 至 2025-12-31，按美股实际交易日计算。IS 截至 2019-12-31，OOS 自 2020 年首个交易日起，跨界延续仓位。IS 在每两个日历年开始时扩展重拟合。OOS 开始时按首个 OOS 成交对应的信号收盘和 IS 末日两者中较早的时点拟合，之后冻结模型和标准化统计量。
- 每个交易日收盘生成信号，下一交易日开盘按该开盘报价和已有仓位定量成交。先卖后买，费用后可用资金不足时等比例缩减买入。交易费用为单边 1 基点，滑点为单边 4 基点，均按实际买卖名义金额计入；剩余现金收益为零。除息日的现金分配按开盘成交前的仓位在该日收盘入账，当天开盘新买的份额没有当次分配。
- 使用 `auto_adjust=False` 取得 Yahoo 拆分归一化的开盘价、收盘价及分配数据。信号收益使用前收盘到含分配的当日收盘比值，训练标签使用成交开盘到下一开盘的收益并加上后一日的每份分配。BIL 的同期收盘到收盘总收益只用于超额夏普。年化换手以买卖成交总额除以开盘成交前组合价值后按交易日年化，交易笔数按单只 ETF 的有效成交统计。

在本目录执行以下命令。

```bash
/workspace/investment-system/strategies/.venv/bin/python strategy.py
```

## 稳健性与前视自查

- `PARAM_COMBOS_TRIED: 4` 包括预先固定的正式规格、420 日和 588 日回看，以及滑点提高至 9 基点的情景。三个替代规格只在 IS 计算，未用于选择正式参数。等权为固定基准。
- 信号与成交。信号使用该日收盘及之前的数据，成交数量使用之后的开盘价、已有份额和可用现金。成交日收盘用于估值和下一信号。
- 数据可用时间。指数日收盘额外滞后一个 ETF 交易日，短缺报价只从此前值向前延续。分配最早在除息日收盘计入资金与模型输入。特征无按观察期填入的月度或季度宏观数据。
- 拆分与调整。开盘成交采用拆分归一化份额，比值与现金分配按同一份额尺度计算，模型不使用 `Adj Close` 或由成交日收盘计算的复权系数。
- IS 与 OOS。标准化与训练仅用标签区间已经结束的样本，后一开盘日的标签到该日收盘才进入训练。OOS 只进行推断并模拟成交，稳健性计算截断在 IS 边界。

## 已知缺陷与局限

- 无独立非作者审查
- 事后选定的固定 ETF 池存在存续及产品选择偏差。仅覆盖美股上市基金和单一历史样本，未检验向其他资产池的迁移。
- OOS 分界为研究者事后设定，包含疫情及加息时期。时间切分可以约束拟合，却无法重建事前选定模型、特征和资产池的过程。
- 开盘仿真假定可按公开开盘价成交并使用零碎份额，买卖所得和除息分配可较实际结算更早使用。采用固定比例费用和滑点，未模拟盘口深度、开盘竞价冲击、税费或市场容量。
- Yahoo 事后补报、更正、公司行动记录误差和指数历史修订可能改变结果。信号只用两个市场状态指标，没有包含论文的 21 项宏观与金融指标及其历史发布版本。
- 单层注意力池化、固定软权重约束、无预训练和在 OOS 冻结模型均不同于原文。未进行原文采用 ICE BofA 债券指数和 Kaggle 现货金等数据的替代资产实验，也未复现均值方差等其余基准、滚动夏普显著性检验和多随机种子分析。训练优化的是未扣费样本夏普，日度策略实绩对换手和摩擦敏感。注意力模型可过拟合，利率、波动及资产相关性发生结构变化时可能失效。[原论文](https://arxiv.org/abs/2601.07942)


## 审查说明

进入仓库前的审查为作者（Codex）自审，不是独立第三方审查。审查记录见 REVIEW_codex_self.md。
