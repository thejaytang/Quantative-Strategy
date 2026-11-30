# 622 Portfolio Choice with Competing Precautionary and Accumulation Goals

研究用途，待审查。

## 来源与思路

*Portfolio Choice with Competing Precautionary and Accumulation Goals*，Steven Campbell, Agostino Capponi, Ananya Parashar，2026。采用 2026 年 9 月修订版的可选积累目标框架。https://arxiv.org/abs/2606.03158

论文研究同一笔财富如何兼顾随机到期的应急支出和固定到期的积累目标。应急事项到来且财富足够时必须全额支付。积累目标到期时，家庭比较支付带来的达标收益与支付后应急能力的损失。论文先解单目标问题，再把支付后的延续价值嵌入双目标 HJB 方程，在对数财富网格上用隐式差分和 Howard 策略迭代求解。第 7 节是美国家庭情景的数值校准，包含 JOLTS、家庭开支、替代率、大学费用和文献中的季度市场矩，没有 ETF 历史交易回测。论文的退休校准引用了私人交易数据研究。本实现的阈值和市场情景由独立研究设定及公开 ETF 行情构建。https://arxiv.org/html/2606.03158v2#S7

本策略用离散月度 Bellman 递推保留论文的两个状态（应急事项仍待定、应急事项已处理）。每月用最近 60 段已结束的调仓开盘至调仓开盘区间，构建 SPY、SHY 配对总回报情景。以 BIL 为计价基准，在六档纯多头股债权重中选择使两项达标概率加权和最高的一档。应急事项按年强度 0.20 的独立指数时钟建模，应急金额均匀分布于周期起始财富的 65%–95%。积累金额均匀分布于 104%–126%。积累目标权重设为 0.40，低于论文等权基准，使保留应急资金可能优于支付积累目标。若到期时应急事项仍待定，先求仅有应急目标的延续价值，再对积累金额逐个比较支付与保留财富。求解将该延续期截为 60 个月，在截点以当前能否承担应急金额结算剩余概率。

积累目标以 36 个月为一个周期，每到预定的新周期按当时组合的 BIL 折算财富重设基准。应急冲击和支付只在求解情景中发生，历史回测衡量月度配置的无提款收益。论文的连续市场、长期家庭金额分布及无限期应急问题由上述离散模型替代。转移模型内忽略调仓摩擦，历史执行逐笔扣除成本。市场模型假设配对月度情景独立同分布并在一次求解中保持固定，下月用当时可用数据重新估计。

## 开源同类实现

- `matimacazaga/goal_based_wealth_management` 的 `main.py` 实现 Das 等人的单一固定目标递推。参考了逐档比较候选组合期望延续价值的思路。本策略另写成 SPY/SHY 联合经验转移，加入随机应急事件、必付和到期选择两种支付决策。仓库未列明许可证，未复制源码。https://github.com/matimacazaga/goal_based_wealth_management
- `ArturSepp/GoalBasedAllocation` 的 `riccati_solver.py` 根据财富与目标轨迹的距离计算状态相关风险敞口，提供对照。该 MIT 项目使用状态切换、跳跃扩散和均值方差目标，本策略使用离散达标概率与两种目标支付分支。未复制源码或引入该包。https://github.com/ArturSepp/GoalBasedAllocation · https://pypi.org/project/goal-based-allocation/
- 论文原版代码及独立复现包 `none found`。检索了作者发表页、GitHub、PyPI、教程、QuantConnect 和 Quantopian，检索词包括 `"2606.03158" code implementation`、论文全标题加 `calibration replication supplementary`、`goal based wealth management dynamic programming Python` 和 `goal-based dynamic programming wealth notebook`。作者补充材料提供推导与数值说明。https://ananya-parashar.github.io/assets/pdf/portfolio-choice-online-supplement.pdf

## 数据、执行与前视自查

- 数据来自 Yahoo Finance 的 SPY（股票）、SHY（短期美国国债）和 BIL（短期国库券），通过 `yfinance` 拉取并保存在本目录 `data_cache/`。重复运行优先使用带拉取时间的缓存快照。重新下载时，供应商的历史复权价格可能有微小差异。BIL 用于定义目标的计价单位和计算超额 Sharpe。行情预热自 2007 年 7 月起，回测为 2013–2025 年。2013–2018 年为样本内，2019–2025 年为样本外。基准按相同日程和成本再平衡至 60% SPY、40% SHY。
- **信号与数据时点**。每月第一共同交易日收盘生成信号，使用当日收盘估值和截止该时点已完成的历史开盘区间。默认下一共同交易日开盘按当时开盘价和组合开盘价值定量。每笔按公允开盘名义金额扣 2 bp 成本和 3 bp 滑点，先计卖出所得再安排买入，总支出受现金与卖出所得约束。成交日收盘只用于收盘估值。没有宏观发布数据、修订值或实际家庭支出信号。
- **拆股与分红**。开盘、收盘都使用 `yfinance auto_adjust=True` 的总回报复权价格。用可分割的合成份额模拟股息再投资，收益和目标状态仅取同一资产在已观察日期之间的价格比例，未来公司行动对较早日期的共同缩放在比例中抵消。模型没有裸价成交、股息现金到账延迟或税务处理。
- **样本切分**。样本外为回溯式切分，沿用固定的官方配置并延续组合路径。每期市场输入只用过去已结束的月度情景。稳健性运行截断在样本内末尾，分别单独改用应急强度 0.15、0.25，积累目标权重 0.35、0.45，并将成本和滑点同时翻倍。含官方配置共 `PARAM_COMBOS_TRIED: 6`。稳健性结果随运行输出。
- **口径**。年化指标按 252 个交易日计算。换手率为买卖名义金额之和除以调仓前开盘组合价值的年化累计值。交易笔数按每个有金额变化的 ETF 单独计数。超额 Sharpe 按每日收益扣除同日 BIL 总回报后计算。

## 风险与运行

固定选择目前仍存在的三只基金，存在事后选品与幸存者偏差，样本长度也受 BIL 上市时间约束。短期美债 ETF 仍承担利率和价格波动风险。经验情景遇到结构变化可能失效，应急风险可能与市场下跌相关。目标分布、截断尾部和财富网格均是近似，目标临界点附近的权重可能对设定敏感。股仓可达 100%，资金不足且临近到期时，达标概率目标可能诱导更高的权益敞口。收益指标反映无提款组合表现，无法估计现实家庭的达标率。

在本目录执行 `/workspace/investment-system/strategies/.venv/bin/python strategy.py`。最后一行输出官方配置的 `RESULTS_JSON`。


## 审查说明

进入仓库前的审查为作者（Codex）自审，不是独立第三方审查。审查记录见 REVIEW_codex_self.md。
