# 890 · Black–Litterman 多因子 ETF 配置

仅供研究。已回测，待审。

## 论文与策略

Fanyu Zhao（2023），*Portfolio Construction using Black-Litterman Model and Factors*，CC BY 4.0。[arXiv](https://arxiv.org/abs/2311.04475) · [全文 PDF](https://arxiv.org/pdf/2311.04475) · [许可](https://creativecommons.org/licenses/by/4.0/)

论文使用 Yahoo Finance 的 20 只因子 ETF、SPY 和 13 周国库券收益率，覆盖 2020-04-01 至 2023-08-01。§2.4 和 §4.2 的动态方法用滚动 Markowitz 权重反推均衡收益，再用 LSTM 从 126 日序列预测未来 10 日表现最好的 ETF，以单一观点和固定幅度更新组合。论文对 LSTM 未作独立验证切分，并指出短样本、均值与协方差估计误差和角点解等问题。§4.1 的周度逆向组合属于独立的对照实验。[论文 §2–6](https://arxiv.org/pdf/2311.04475)

本实现沿用表 1 的全部 20 只 ETF、SPY 基准、滚动 Markowitz 先验、Black–Litterman 更新、`τ = 1/252` 和每 10 个交易日再平衡。先验使用最近 252 日的 BIL 超额收益和向对角矩阵收缩的协方差，按 10 日尺度做均值方差优化，再从先验权重反推均衡收益。风险厌恶系数 4 对应论文不带 `1/2` 的目标中的 `λ = 2`。先验和后验均仅做多，目标权重合计为 100%，单只 ETF 的目标上限为 30%。

观点模型采用多输出岭回归。特征为各 ETF 与 SPY 的 21、63、126 日累计对数超额收益及 21 日实现波动率。用最近 504 个标签已成熟的会话拟合，预测从预定成交开盘至下次再平衡开盘的 10 日 BIL 算术超额总回报，对每只 ETF 形成绝对观点。观点噪声来自训练窗口内部的三段前推误差，每段六个间隔 10 个交易日的观察。对误差二阶矩进行收缩，加入按资产方差计的下限，再除以观察数作为观点均值不确定性的近似。用更新后的均值和预测协方差做第二次均值方差优化。

## 开源同类实现

独立编写实现。查阅 arXiv、作者网站、GitHub、PyPI 和平台示例，检索词包括 `"2311.04475" GitHub code replication`、`"Fanyu Zhao" "Black-Litterman"`、`PyPortfolioOpt Black-Litterman notebook`、`Riskfolio-Lib augmented Black Litterman` 和 `Black Litterman QuantConnect Quantopian notebook`。论文官方代码或可识别的同论文复现包为 `none found`。

- PyPortfolioOpt（MIT）。核对逆向优化、用线性方程求后验均值及将均值估计不确定性加到预测协方差的步骤。示例用市值先验、手填置信度和最大夏普目标。本实现用滚动 Markowitz 先验和历史前推预测误差，后验优化使用上限约束的均值方差目标。[模块源码](https://github.com/PyPortfolio/PyPortfolioOpt/blob/main/pypfopt/black_litterman.py) · [示例笔记本](https://github.com/PyPortfolio/PyPortfolioOpt/blob/main/cookbook/4-Black-Litterman-Allocation.ipynb) · [PyPI](https://pypi.org/project/pyportfolioopt/)
- Riskfolio-Lib（BSD-3-Clause）。比较其传统、扩展和贝叶斯因子版本，核对协方差、均衡收益和观点噪声的角色。本文的因子是可直接持有的 ETF，每个观点直接作用于一种 ETF，省去扩展模型的外部因子与载荷层。[参数估计源码](https://github.com/dcajasn/Riskfolio-Lib/blob/master/riskfolio/src/ParamsEstimation.py) · [PyPI](https://pypi.org/project/riskfolio-lib/)
- LEAN（Apache-2.0）。只读比较其把多个信号聚合为观点、随后交给优化器的接口。本实现直接从日行情估计观点，显式模拟滞后、开盘成交与现金约束，运行时无需 LEAN。[组合构造源码](https://github.com/QuantConnect/Lean/blob/master/Algorithm.Framework/Portfolio/BlackLittermanOptimizationPortfolioConstructionModel.py)

## 数据与回测

- 数据源为 Yahoo Finance 的免费美元日线和公司行动，通过 yfinance 下载。原始下载表完整保存为 `data_cache/` 内的 CSV，首行记录 UTC 获取时间。`auto_adjust=False`，使用 Yahoo 拆股归一的开盘、收盘和分派字段。模型用相邻价格比率和当日分派计算总回报，执行在除息日开盘前向原持仓计入现金。[Yahoo Finance](https://finance.yahoo.com/)
- 预热自 2017-08-01 开始。IS 由 2020-04-01 至 2023-12-29，OOS 由 2024-01-02 至 2025-12-31，组合在边界连续持有。SPY 基准在相同首日开盘买入后持有，分派留作现金。超额夏普使用 BIL 的日总回报，普通夏普使用零无风险利率。换手为买卖开盘名义金额合计除以交易前组合价值的年化日均值，交易数按实际变动的 ETF 笔数计。
- 收盘生成目标，默认下一交易日开盘按当时价格和组合价值定量。买卖均按开盘名义金额扣佣金 2 bps、滑点 3 bps，调整目标规模以同时支付各项摩擦。模拟支持碎股，现金余额保持非负，闲置现金无息，期末按收盘计价。
- 共运行 5 个策略参数组合，包括默认配置和仅在 IS 运行的四个对照。岭惩罚分别改为 0.25 与 1.00，另检查仅用 Markowitz 先验和双倍佣金及滑点。官方结果始终使用默认岭惩罚 0.50。SPY 基准独立计算。

```bash
/workspace/investment-system/strategies/.venv/bin/python strategy.py
```

## 前视自查

- 信号与成交按交易日序号核对。收盘特征最长只到信号当日，开盘成交量根据当时的市值、现金和目标计算，当日收盘用于事后估值。
- 发布时点依赖美股 ETF 日线，不使用有另行发布日期的基本面或宏观序列。分派用于实际除息日期的收益和现金流。训练标签的退出开盘在信号收盘前已出现，前推校准每段训练标签也在该段第一笔预测前成熟。
- 价格只以同一拆股单位下的相邻价格比率和相对分派进入模型。后续拆股带来的共同缩放在过去的比率中抵消，模型不使用价格绝对高低或事后的复权收盘值。
- IS 和 OOS 使用同一固定规格。OOS 可随着标签逐步成熟滚动更新系数。所有敏感性与替代方案只计算 IS，参数和日期未按 OOS 表现选取。

## 已知缺陷与局限

- 无独立非作者审查
- 固定资产池来自 2023 年论文并追溯至更早年份，包含回顾性选择和可能的生存者偏差。无历史成分变动或退市基金对照。中国 ETF 的美国交易时段与底层市场错位，也可能有汇率、政策和市场结构风险。
- OOS 是事后划分的历史留出期，且只有两个日历年。论文的报告期避开 2020 年第一季度冲击，本实现从 2020 年 4 月才开始计入组合表现，冲击期行情仍可进入预热和建模。SPY 对跨资产组合只有部分可比性。
- Yahoo 历史行情和分派可能事后修订，缓存记录的是一次获取的快照。除息日直接计入现金早于实际支付日。BIL 含管理费和小幅价格波动，近似现金利率。
- 开盘价加固定双边摩擦是简化成交模型，未模拟排队、停牌、分批执行、流动性和市场冲击，也未模拟真实结算、税费与整数股。权重上限是再平衡时目标，日内和周期内都会漂移。
- 滚动收益、协方差和线性预测可随行情制度失效。训练标签相互重叠，校准样本虽按预测周期错开，仍可能相关。观点均值误差除以观察数可能低估不确定性。高相关 ETF 和共同风险因子可导致集中；VIXY 有期货展期损耗，商品 ETF 及能源股票代理与现货暴露不同。
- 论文的 LSTM 分类、单一固定幅度观点、静态手工市值权重、隐含贝塔及其他权重方法对照、独立的周度逆向对照、不同风险厌恶情景和 Ledoit–Wolf 收缩及方差放大实验均未复现。本文采用岭回归、误差校准、多观点、固定协方差收缩、权重上限与显式开盘执行。公式的 10 日风险尺度以日尺度协方差乘以 10，忽略收益序列自相关。[论文 §2–6](https://arxiv.org/pdf/2311.04475)


## 审查说明

进入仓库前的审查为作者（Codex）自审，不是独立第三方审查。审查记录见 REVIEW_codex_self.md。
