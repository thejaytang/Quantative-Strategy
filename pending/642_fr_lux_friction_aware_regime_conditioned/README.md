# 642 FR-LUX 波动率与流动性区制配置

研究项目 JOB-20261125-quant-strategy-burn，候选 C224。状态为已回测，待 Gatekeeper 审查。

## 原论文

**FR-LUX: Friction-Aware, Regime-Conditioned Policy Optimization for Implementable Portfolio Management**  
Jian'an Zhang，2025。  
https://arxiv.org/abs/2510.02986

论文第 2 节把配置建模为带摩擦的马尔可夫决策过程。策略根据波动率与流动性区制生成目标权重，奖励扣除线性交易成本、协方差型二次冲击和下行风险惩罚。作者用带 KL 项和交易流变化惩罚的 PPO 更新策略，并在训练中平衡四种区制。第 4 节按四种区制和五档成本构造情景，使用三组随机种子及训练、验证和测试框架。第 4.1 节描述价格、成交量和流动性特征，正文没有列出具体资产、数据供应商、原始样本起止日或切分日期。第 6.4 节讨论区制识别误差、成本标定漂移、资产池选择和模型稳定性。 [论文全文](https://arxiv.org/html/2510.02986v1)

## 开源同类实现

FR-LUX 官方代码或复现包的检索结果为 `none found`。论文第 4.9 节提及预处理脚本、配置、日志和绘图代码，正文与 arXiv 条目没有给出可定位的发布地址。检索覆盖 arXiv、GitHub、PyPI、QuantConnect 和 Quantopian 风格笔记本。检索词包括 `"FR-LUX" "2510.02986" code replication package Zhang GitHub PyPI`、`"FR-LUX" "Jian'an Zhang" github reproduction replication package code`、`site:github.com "2510.02986" OR "friction-aware, regime-conditioned" "FR-LUX"`、`site:pypi.org "FR-LUX" portfolio optimization`、`cvxportfolio transaction costs portfolio optimization paper examples` 和 `QuantConnect Quantopian notebook volatility regime asset allocation liquidity transaction cost`。

- **Cvxportfolio** 的单期优化示例将收益预测、协方差风险和交易成本放进同一个目标，并显式区分优化成本和仿真扣费。当前示例及库采用 GPL-3.0-or-later，文件保留早期 Apache-2.0 声明。本策略采用这一建模思路，用月度区制目标、仅多头资金约束和开盘成交替代示例的多空配置。代码独立编写。 [代码仓库](https://github.com/cvxgrp/cvxportfolio) · [单期优化源码](https://github.com/cvxgrp/cvxportfolio/blob/master/examples/paper_examples/rank_and_spo.py) · [PyPI](https://pypi.org/project/cvxportfolio/)
- **Regime-switching RL model for Portfolio Optimization** 的状态包括前期信息和当前权重，PPO 奖励以权重变动的 L1 范数计费。区制脚本存在向后填补，环境按目标权重计算日收益。本策略借鉴滞后观测与 L1 摩擦的思路，用历史滚动阈值划分四种可观测区制，按开盘漂移后权重确定实际成交并逐日盯市。仓库未找到许可声明；代码独立编写。 [代码仓库](https://github.com/Arsh624/Regime-switching-RL-model-for-Portfolio-Optimization) · [环境源码](https://raw.githubusercontent.com/Arsh624/Regime-switching-RL-model-for-Portfolio-Optimization/main/env_portfolio.py) · [区制源码](https://raw.githubusercontent.com/Arsh624/Regime-switching-RL-model-for-Portfolio-Optimization/main/generate_regimes.py)

## 信号与组合

用 SPY 过去 60 个交易日的日总收益标准差衡量波动率。将每日绝对收益除以当日收盘价与成交量的乘积，再对该比值取 60 日均值，作为 Amihud 型非流动性代理。每项指标用此前 252 个交易日的滚动中位数判定高低，阈值窗口排除信号日。四种区制的首字母表示波动率，次字母表示非流动性。区制进入固定的跨资产目标权重。高波动下减少权益比重，提高国债、黄金或超短债比重。高非流动性还提高滑点和冲击。

月度优化目标由与当期目标权重的二次偏差、按实际费率与惩罚倍数缩放的 L1 交易量和协方差型二次冲击相加得到。目标偏差用历史协方差（向对角矩阵收缩 25%）加权，并加入对角正则项。冲击矩阵按同一收缩协方差的平均方差归一化。L1 惩罚使小幅偏离可能停留在不交易区间。实际成交约束包括仅做多和交易成本扣除后的现金非负。这个跨资产凸优化保留了原论文的区制条件、显式成本和不交易区间，以固定目标及滚动协方差替代 PPO、KL 信赖域和 CVaR 或回撤训练项。目标权重、成本系数和日期切分是本研究的固定设定，未拟合模型参数。

## 数据与执行

- 唯一行情来源是 yfinance 的 Yahoo Finance 免费日线。资产池为 SPY、IWM、EFA、IEF、GLD 和 BIL，BIL 同时作为超额夏普的现金替代基准。行情缓存及下载时间保存在 `data_cache/`。数据预热从 2008-01-02 开始，回测覆盖 2010-01-04 至 2025-12-31。样本内截至 2018-12-31，样本外从 2019-01-02 开始并承接期初资产状态。
- 每月首个交易日开盘调仓。默认使用前一交易日收盘可得的信号和协方差。持有部分先按隔夜变动更新，再按本次开盘价计算可买卖的份额。模拟先出售再以可用资金限制买入，允许零碎份额。收盘价只影响当日收盘估值及之后的信号。闲置现金收益为零，BIL 配置按 ETF 行情变化。
- 双向佣金 2 基点，滑点通常为 3 基点，高非流动性时为 6 基点。二次冲击基准系数为 10 基点，高非流动性时放大至 20 基点。线性费率乘以实际成交额，二次冲击按开盘组合价值乘以实际交易权重的二次型扣费。策略和基准采用相同的成交时点及费率。基准为同一资产池月度等权。
- 使用 `auto_adjust=False` 的 Yahoo 拆分归一化开盘价、收盘价及分派事件。现金分红与资本利得分派在除息日开盘对原持有份额按总收益口径立即再投资。市况中的成交额只用样本内无拆分的 SPY 收盘价乘成交量。不用事后股息复权的价格水平计算成交额，也不需要用成交日收盘价构造开盘复权因子。
- 换手为年度化双边成交额占开盘组合价值之比。交易次数按单只 ETF 的实际成交计数。收益、波动率和夏普按每年 252 个交易日年化，超额夏普从策略日收益中减去 BIL 同日总收益。

## 稳健性与前视自查

实际运行的策略参数组合共 7 组（`PARAM_COMBOS_TRIED: 7`），含默认 1 组和仅样本内运行的 6 组。敏感性检查分别将特征窗口改为 45 或 75 日，将 L1 惩罚倍数改为 0.75 或 1.25。另将佣金、滑点和冲击系数同时翻倍，并比较一个保持区制成本但使用固定目标权重的版本。等权基准独立运行一次，不参与参数比较。正式输出始终取配置中的默认参数。

- **信号滞后**。调仓记录检查信号日期严格早于成交日，开盘仓位和当时现金决定成交数量。改动一次调仓日的收盘价与成交量后，该日开盘成交及此前路径逐项一致。
- **发布时间**。收盘价和全天成交量最早在该交易日结束后可用。除息日事件用于当日原持有份额的总收益记账。策略不使用宏观数据或修订后的财务报表作信号。
- **拆分与复权**。开盘与收盘采用同一拆分口径，现金分派随除息日生效，不使用整段历史的股息复权因子。成交额代理只允许样本内无拆分的 SPY。
- **样本切分**。稳健性计算的输入在样本内截止日物理切断。程序逐日对照默认参数的独立样本内路径与正式回测的样本内前缀，要求两者完全一致。样本外滚动特征只吸收当时已经发生的历史。

## 局限与复跑

当前仍存续的 ETF 构成事后固定资产池，存在存续和资产选择偏差。Yahoo Finance 历史数据也可能回补或修正。成交额代理无法观测真实价差、深度和市场冲击，固定费率与二次型属于近似，开盘集合竞价、分派再投资时点、税费、结算和容量都可能使模拟偏离实际。60 日特征与月度调仓可能滞后于突变。区制与目标权重的关系依赖先验，样本外仍是历史留出期。

在本目录执行以下命令。

```bash
/workspace/investment-system/strategies/.venv/bin/python strategy.py
```

标准输出依次包含数据时间和复权口径、样本内稳健性、默认策略及基准指标，最后一行为 `RESULTS_JSON`。本次运行记录在 `logs/official.log`。


## 审查说明

进入仓库前的审查为作者（Codex）自审，不是独立第三方审查。审查记录见 REVIEW_codex_self.md。
