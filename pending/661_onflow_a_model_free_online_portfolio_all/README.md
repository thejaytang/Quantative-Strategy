# 661 Onflow 在线跨资产配置

研究回测 · 已回测 · 待审阅

## 论文与策略

Onflow: a model free, online portfolio allocation algorithm robust to transaction fees — Gabriel Turinici, Pierre Brugiere，2023 年首次提交。该标题见 2026 年修订稿及期刊版。2023 年初稿标题为 *Onflow: an online portfolio allocation algorithm*。 [arXiv 论文](https://arxiv.org/abs/2312.05169) · [2023 年初稿](https://arxiv.org/abs/2312.05169v1) · [Annals of Finance 期刊版](https://doi.org/10.1007/s10436-026-00480-5)

Onflow 在每个交易日收盘后用刚实现的资产总回报更新组合。用 softmax 将模型参数映射为合计为 1 的多头权重。对当日组合对数收益减去平滑后的双边换手惩罚，在参数空间求解梯度流。实现遵循论文算法 A1 和式 (9)–(12)，延续前一日的模型参数，以实际仓位在当日收盘的漂移后权重作为费用惩罚的参照。用 SciPy `odeint` 积分，采用论文低费用示例的 `tau=0.05` 和默认平滑常数 `a=1e-6`。费用惩罚的系数为设定的手续费与滑点之和。

论文在对数正态框架下推导最优配置，并对 1965–1987 年 Old NYSE 的 36 只股票做双资产和多资产实验，还比较了 2020–2025 年的高波动股与加密资产。这里将算法应用于五只跨资产 ETF，同时把论文的收盘成交假设改为下一交易日开盘成交。基准采用同一资产池的每日等权再平衡，沿用论文中的等权 CRP 对照。论文指出，真实梯度下的理论收敛结论有分布、零费用等条件，费用与积分时长之间的参数关系也缺乏一般性选取准则。

## 开源同类实现

在 GitHub、作者资料、论文与复现包索引、PyPI、QuantConnect 和 Quantopian 的教程与笔记搜索中，Onflow 官方源码及直接复现均为 **none found**。使用的关键词包括 `"Onflow" "2312.05169" implementation replication`、`"Onflow" "Turinici" source code GitHub Zenodo`、`"Onflow" "portfolio allocation" PyPI`，以及按平台限定的 `"Exponential Gradient" portfolio allocation OLPS notebook`、`"Universal Portfolio" "Exponential Gradient" online portfolio selection`。作者页面提供讲义和演讲，与论文公式交叉阅读。 [作者资料](https://turinici.com/reinforcement-learning-in-finance-online-portfolio-allocation-and-policy-gradient-approaches-nanmath-conference-nov-2023)

- **Universal Portfolios（Feedback MIT）**。阅读了 EG 的乘法更新及其基类逐期更新的顺序。这里也在观察一期收益后才产生后续目标权重，更新则用带费用项的 softmax 梯度流，成交为滞后一日的开盘事件。 [GitHub 项目](https://github.com/Marigold/universal-portfolios) · [EG](https://github.com/Marigold/universal-portfolios/blob/master/universal/algos/eg.py) · [时序基类](https://github.com/Marigold/universal-portfolios/blob/master/universal/algo.py) · [PyPI](https://pypi.org/project/universal-portfolios/)
- **OLPS MATLAB 工具箱（Apache-2.0）**。阅读了 EG 的历史切片以及等权 CRP 的漂移和成本处理，采用等权 CRP 作为对照。这里独立按开盘名义金额求解费用后的目标配置，并先计入原仓位的隔夜变动。 [GitHub 项目](https://github.com/OLPS/OLPS) · [EG](https://github.com/OLPS/OLPS/blob/master/Strategy/eg_run.m) · [等权 CRP](https://github.com/OLPS/OLPS/blob/master/Strategy/ucrp_run.m)

策略与回测代码均独立编写。行情由脚本从公开来源获取或读取本地快照。

## 数据与回测设置

- **数据**　通过 yfinance 免费下载 Yahoo Finance 日线开盘价、收盘价和分派事件。配置资产为 SPY、QQQ、IWM、TLT、GLD，BIL 仅用于计算超额 Sharpe。行情快照及原始抓取时间保存在 `data_cache/`。
- **样本**　全段为 2010-01-04 至 2025-12-31。样本内为 2010-01-04 至 2019-12-31，样本外为 2020-01-02 至 2025-12-31。预先读取 2009 年 12 月的行情以提供样本首日所需的前收盘数据。首个样本日从现金建等权仓位。
- **成交与费用**　交易日 \(t\) 收盘后形成权重，默认在下一交易日开盘成交。开盘先以当时的价格重估原仓位，再按开盘名义金额定量，卖出所得扣费后为买入提供资金。买卖各按名义金额收取 5 bps 手续费与 2 bps 滑点。求解目标投资额时预留两项支出，现金保持非负。等权基准采用相同的资产、开盘时点和成本。
- **价格口径**　用 Yahoo 已做拆股归一化的开盘、收盘及每份派息数据。隔夜总回报用“当日开盘价加当日除息分派”除以前收盘价。分派包括股息和可获得的资本利得分派，并按除息日开盘自动再投资。开盘后买入的份额只获得开盘至收盘的涨跌。价格相对值按单资产计算，共同的拆股缩放因子抵消。
- **指标**　按每年 252 个交易日年化。普通 Sharpe 使用组合日收益，超额 Sharpe 使用组合日收益减去同日 BIL 总回报后的均值和标准差。换手率为年化买卖金额之和相对成交前组合价值的比例。成交笔数按各 ETF 上有实质买卖的次数计，含建仓。

## 稳健性与前视自检

共跑 **5 组** Onflow 参数。除正式配置外，样本内测试了 `tau` 为 `0.025`、`0.075` 和 `0.10` 的三组邻近参数，以及手续费和滑点提高至 15 bps 和 6 bps 的压力情景。正式配置在查看样本外结果之前固定。样本外承接样本内的期末仓位、待成交信号和在线学习状态，随后仍逐日更新。

- **信号与成交**　收盘信号记入下一交易日的待成交队列。成交量只依赖当时的开盘估值、已知目标、费用和可用资金。当日收盘进入成交后估值及后续模型更新。
- **发布时间**　行情信号只用到信号日已结束的交易时段。除息日分派按已公告事件在开盘应用。BIL 仅用于事后计算指标。策略没有宏观或财务报表信号。
- **公司行动**　使用收益率和开盘相对估值，避免以回溯调整后的绝对价格作为筛选或定量阈值。分派只作用于除息日开盘前的仓位。Yahoo 快照可能包含历史更正，亦不提供每条分派记录的历史公告时间戳。
- **样本隔离**　稳健性分支只读样本内切片，默认策略用固定参数向前推进，没有全样本拟合。

自检时修改成交日的收盘价，当日开盘定量和现金余额保持一致，后续信号随之变化。对同一资产的历史价格及每份分派统一缩放，价格相对值保持一致。截断样本外数据后，样本内逐日结果完全一致。正式运行的每次开盘调整均有足额资金覆盖两项费用。

## 风险

固定 ETF 池由回顾时仍有连续行情的基金构成，存在资产池选择和幸存者偏差。SPY、QQQ、IWM 有共同的美国股票风险。模型追求对数增长，可能累积集中敞口，并对市场状态转变反应迟缓。开盘成交模型假定能按开盘价调整分数份额，实盘的竞价时限、流动性、冲击、税费和派息实际到账日都会影响结果。BIL 是短期国债 ETF，含基金费用和价格波动。

## 复现

在本目录使用以下命令复现。

```bash
/workspace/investment-system/strategies/.venv/bin/python strategy.py
```

程序输出行情抓取时间、价格口径、样本内稳健性结果、正式回测各期指标与等权基准。最后一行输出 `RESULTS_JSON`。


## 审查说明

进入仓库前的审查为作者（Codex）自审，不是独立第三方审查。审查记录见 REVIEW_codex_self.md。
