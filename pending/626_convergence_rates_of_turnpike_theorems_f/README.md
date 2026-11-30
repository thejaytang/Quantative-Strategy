# 626_ convergence_rates_of_turnpike_theorems_f

研究回测 · 已回测，待审查

## 论文与适用边界

Convergence Rates of Turnpike Theorems for Portfolio Choice in Stochastic Factor Models — Hiroki Yamamichi，2025。[arXiv:2512.00346](https://arxiv.org/abs/2512.00346)

论文研究完全市场中连续时间的终值效用最大化。第 2.1 节用鞅对偶与 Malliavin 微积分把最优反馈分成短视需求和跨期对冲需求。第 2.2 节证明一般随机因子模型下的短视需求收敛率。第 2.3 节在短利率为二次函数、风险价格为一次函数且因子服从稳定多元 OU 过程的条件下，用矩阵 Riccati 方程把结论扩展到对冲需求。收敛速度由零息债券价格的衰减与高财富下效用函数接近幂效用的速度共同决定。第 2.4 节比较终值财富的线性分享与帕累托最优分享规则。

原文是理论推导，未使用市场数据，也未提供实证样本、ETF 参数、估计流程或实盘成交设定。对冲项的收敛结论限定在指定的二次期限结构、系数稳定性及效用条件下，且论文未证明对因子状态的一致收敛。本策略沿用两类需求相加的结构，以受约束的离散配置规则替代一般效用、完全市场、连续调整及 Riccati 解。历史回测检验配置规则在所选 ETF 上的表现，无法检验论文的渐近收敛定理。

## 策略方法

每月更新三个美国国债期限结构因子，分别是 3 个月利率、10 年减 3 个月利差，以及两倍 2 年利率减去两端利率的曲率。以最近 252 个美股交易日为估计窗口，窗口结束于当次信号的 FRED 可用日期上限。仅保留连续两个美股交易日都有完整收益率曲线的日对。窗口内标准化后，用 VAR(1) 近似 OU 动态，并限制转移矩阵的谱半径。用岭回归估计各风险 ETF 相对 BIL 的条件日超额收益，同时估计收益残差的协方差及其与因子创新的交叉协方差。把最新可用的曲线状态预测至信号日，用于计算当期需求。

短视项使用条件超额收益及收缩后的残差协方差。对冲项来自持有未来投资机会的价值。用短利率加上无约束短视组合的确定性等价增益近似每日机会价值。设条件溢价为 \(\mu(y)\)、日协方差为 \(\Sigma\)，则单日近似为 \(\ell(y)=r_{日}(y)+\mu(y)^\top\Sigma^{-1}\mu(y)/(2\gamma)\)。对从下一期状态开始的 63 个交易日的 \(\ell\) 之和求状态梯度，再乘以 \((1-\gamma)\) 和风险 ETF 残差与因子创新的交叉协方差。把得到的对冲分数与条件超额收益一起放入均值方差目标。风险厌恶系数为 5，风险 ETF 权重各在 0% 至 60% 之间，总计至多 100%，剩余配置给 BIL。模型参数在运行前固定，权重随历史窗口更新。

## 开源同类实现

原文对应的作者代码或直接复现包为 none found。检索覆盖 arXiv、GitHub、期刊复现附件、QuantConnect／Quantopian 研究笔记和 PyPI。检索词包括 `"2512.00346" Yamamichi replication code GitHub`、`Campbell Viceira VAR intertemporal hedging portfolio replication`、`QuantConnect Quantopian treasury yield curve VAR asset allocation` 和 `PyPI statsmodels VAR intertemporal hedging`。

- 阅读了 `VAR_setup.py`、`dynamics.py` 与项目说明。该项目把 VAR 收益预测输入多期模型预测控制，并在优化中约束仓位。这里借鉴预测与配置分离的思想，改为预测国债曲线、估计收益与利率创新的联动，并用延续价值梯度生成对冲需求。未复制其代码。 [VAR-MPC GitHub，AGPL-3.0](https://github.com/adilfaisal01/portfolio-optimization)
- 阅读了 statsmodels 的 VAR 教程与参数说明，采用固定滞后阶数及稳定性约束的思路。这里用 NumPy 自行在连续日对上拟合 VAR(1)，以便保留节假日缺口而无需把不连续观测当作相邻样本。未复制示例代码。 [VAR 教程，BSD-3-Clause](https://www.statsmodels.org/stable/vector_ar.html) · [PyPI](https://pypi.org/project/statsmodels/)
- 查阅了 Chen、Ju、Miao 的动态配置复现包说明。该包用 MATLAB 和 Fortran 重现不确定性偏好下的表格与图形，部分例程依赖 IMSL。这里保留了单独检查投资期限的做法，并使用独立数据与实现。复现包代码许可未列明，未使用其代码或数据。 [Review of Economic Dynamics 复现包](https://ideas.repec.org/c/red/ccodes/12-77.html)
- Campbell 等人的连续时间 VAR 研究也把投资需求分成短视和跨期对冲两项。它的示例采用单个风险资产、预期超额收益 AR(1) 和固定无风险利率。这里估计多维国债曲线及多只 ETF 的联动，构建无杠杆、仅多头的月度配置。 [NBER 工作论文 9547](https://www.nber.org/papers/w9547)

## 数据、样本与成交

- 使用 yfinance 的 SPY、SHY、IEF、TLT 和 BIL 日线。开盘与收盘统一采用 `auto_adjust=True` 的总回报复权价格，份额以同一复权口径计量，分配收益通过复权反映。成交估值使用对应交易日的复权开盘价，收盘价用于收益计算和估值。 [yfinance 接口](https://ranaroussi.github.io/yfinance/reference/api/yfinance.download.html)
- 国债利率使用 FRED 免费 CSV 的 DGS3MO、DGS2、DGS10。输入从 2008 年开始，信号只能用观察日期距当日收盘至少 7 个日历日的数据。七日缓冲覆盖所用序列在 H.15 公告中列明的延迟与更正。FRED CSV 为现行历史版本，逐日历史版本无法从该文件重建。 [FRED CSV](https://fred.stlouisfed.org/graph/fredgraph.csv?id=DGS3MO,DGS2,DGS10) · [H.15 发布时间](https://www.federalreserve.gov/releases/h15/) · [H.15 公告](https://www.federalreserve.gov/feeds/H15.html)
- 2010 至 2019 年为 IS，2020 至 2025 年为 OOS。以美股交易日为准，数据截至 2025-12-31。样本外沿用同一规则滚动估计，并延续样本内末尾的组合。基准为每月恢复至 60% SPY、40% IEF 的组合，使用相同日期和成交成本。
- 每月最后一个美股交易日收盘后计算信号，下一个美股交易日开盘按当时的开盘价、原仓位和现金计算成交份额。费用为单边 2 bps，滑点为单边 3 bps，按买卖金额分别合计扣除。允许碎股，成交前计入买卖两侧摩擦成本并约束现金余额非负。
- `sharpe_excess` 用日收益减 BIL 同期日收益，首日双方均从开盘计量。`turnover` 是以开盘组合价值为分母的买卖双边金额占比，经 252 个交易日年化。`n_trades` 按每笔有实际份额变动的 ETF 买入或卖出计数，忽略浮点舍入导致的极小差额。

## 前视自检与稳健性

- 信号与成交相隔至少一个交易日，成交份额只由开盘价决定，成交日收盘价只参与日终估值。
- 宏观数据按观察日期执行七个日历日的可用性截止，并在拟合前裁切。配对的收益观测也截止于该日。FRED 的现行历史版本仍存在未记录更正的可能。
- 收益和仓位变化基于同一 ETF 的相对价格与开盘金额。同一 ETF 历史复权价格整体乘上常数时，模型、收益和成交金额保持一致。复权口径仍依赖 Yahoo 的公司行动处理与分配再投资假设。
- 稳健性仅在裁切至 IS 的数据上运行。默认参数的 IS 逐日结果与全程运行的 IS 前缀逐项相同，OOS 未用于选择任何参数。滚动估计在每个信号日只读当时可用的窗口。
- `PARAM_COMBOS_TRIED: 7`。默认配置计一次。其余六组逐项测试 210／294 个交易日的估计窗、42／84 个交易日的对冲期限、零对冲期限的纯短视版本，以及费用和滑点同时翻倍。脚本输出这些 IS 数值和默认配置的评估结果。

## 风险与复现

固定 ETF 集合是在回顾时选取的存续产品，存在选择偏差和幸存者偏差。收益预测与跨期对冲系数会受到样本误差、利率体制切换和股债相关性变化的影响。滚动稳定性约束不能保证真实曲线均值回归。长期国债 ETF 对利率、期限溢价和凸性敏感，BIL 也有基金费用和价格波动。固定成本、开盘参考价及复权分配再投资均为研究假设。

在本目录运行以下命令。首次下载后缓存保存在 `data_cache/`，终端最后一行输出 `RESULTS_JSON`。使用同一缓存可精确复现结果，重新下载时 Yahoo 复权历史的细微变化可能使结果略有差异。

```bash
/workspace/investment-system/strategies/.venv/bin/python strategy.py
```


## 审查说明

进入仓库前的审查为作者（Codex）自审，不是独立第三方审查。审查记录见 REVIEW_codex_self.md。
