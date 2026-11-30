# 1035_ on_merton_s_optimal_portfolio_problem_wi

论文为 Yaacov Kopeliovich、Michael Pokojovy、Julia Bernatska 的 *On Merton's Optimal Portfolio Problem with Sporadic Bankruptcy for Isoelastic Utility*（2024 年 arXiv v2，CC BY-SA 4.0）。[论文及许可](https://arxiv.org/abs/2403.15923) · [全文](https://arxiv.org/html/2403.15923v2)

## 开源同类实现

- 作者补充仓库 MertonAbsorbing 的许可正文为 CC BY-NC-SA 4.0，许可文件顶部另有指向 BY-SA 的链接。阅读了对数效用图的 Python 脚本和庞巴迪示例的 R 脚本。R 脚本用复权收盘价的对数差估计漂移和波动率，再以固定利率和破产强度求单一权重。本策略借鉴这一估计思路，使用滚动窗口、动态代理及有限期限幂效用模型开展月度 ETF 回测。代码独立实现，作者仓库仅作方法参考。[作者仓库](https://github.com/mpokojovy/MertonAbsorbing) · [许可正文](https://github.com/mpokojovy/MertonAbsorbing/blob/main/license) · [Python](https://github.com/mpokojovy/MertonAbsorbing/blob/main/merton.py) · [R](https://github.com/mpokojovy/MertonAbsorbing/blob/main/example.R)
- Econ-ARK HARK（Apache-2.0）的 `ConsPortfolioModel` 和配套教程展示了离散期 CRRA 投资组合选择以及无劳动收入风险下的 Merton–Samuelson 极限。该极限用于理解无破产强度的对照。本策略的目标是终值效用，采用连续时间的吸收式跳跃模型计算配置，独立实现数值求解和交易仿真。[模型源码](https://github.com/econ-ark/HARK/blob/main/HARK/ConsumptionSaving/ConsPortfolioModel.py) · [教程](https://docs.econ-ark.org/examples/ConsPortfolioModel/RiskyAssetConsumerType.html) · [PyPI](https://pypi.org/project/econ-ark/)
- 另以 `Merton portfolio CRRA QuantConnect Quantopian`、`Merton sporadic bankruptcy replication Python` 和 `Merton portfolio CRRA PyPI` 搜索教程、社区笔记及复现包。符合本题破产模型的实现仅找到作者补充仓库。

## 策略思路

每月在标普 500 ETF（SPY）和短期美债 ETF（BIL）之间配置。用过去约三个交易年度的 SPY 日对数总回报估计年化方差，并用年化平均对数回报加半个年化方差估计 GBM 漂移。用过去 63 个交易日的 BIL 日对数总回报均值估计年化防御收益率。SPY 相对 BIL 的预期超额漂移越高，模型越倾向增配 SPY。方差和信用压力提高时，模型倾向降低 SPY 权重。

论文用耦合 HJB 方程求解终值等弹性效用最大化。模型中的个股服从几何布朗运动，独立的泊松到达触发股票价值归零，其后只持无风险资产。论文第五节使用 2021-01-29 至 2024-01-29 的庞巴迪 BBD-B.TO 日收盘历史和评级研究提供的固定违约率，比较不同效用和期限下的配置权重。本回测采用论文的归一化价值方程、最优权重条件和系数方程（式 39–41），加入多头限制，在每次决策时冻结当时的估计值，以一年为期限从到期条件反向积分。数值求解保留破产强度与权重之间的非线性关系。默认相对风险厌恶系数为论文示例中的 2。回测使用实际 ETF 价格，跳跃损失只进入权重决策。[论文全文](https://arxiv.org/html/2403.15923v2)

计算 HYG、IEI 与 BIL 的 21 个交易日对数总回报，再从 HYG 回报中减去 IEI 回报的 75% 和 BIL 回报的 25%。将相对回报跌幅除以假定的三年信用久期，并加 1% 的年化基础强度。组合只持 SPY 和 BIL，HYG 与 IEI 只提供信号。候选条目提出的 FRED 高收益债利差自 2026 年 4 月起只保留三年观察值，原始数据的公开分享受许可约束，因此采用 ETF 相对回报取得更长的公开研究样本。[候选信用利差系列](https://fred.stlouisfed.org/series/BAMLH0A0HYM2)

## 数据与回测

- 数据来自 Yahoo Finance 的免费 yfinance 日线，SPY、BIL、HYG、IEI 均以美元报价。首次运行将 yfinance 返回的完整表序列化为 CSV，保存到 `data_cache/` 并记录 UTC 下载时间。重跑使用该快照。[SPY](https://finance.yahoo.com/quote/SPY/history/) · [BIL](https://finance.yahoo.com/quote/BIL/history/) · [HYG](https://finance.yahoo.com/quote/HYG/history/) · [IEI](https://finance.yahoo.com/quote/IEI/history/)
- 输入历史从 2007-06-01 开始。正式回测为 2011-01-03 至 2025-12-31。样本内截止日设为 2017-12-31，最后一个交易日为 2017-12-29。样本外从 2018-01-02 开始，承接样本内期末持仓。预热期仅供滚动估计。
- 月末最后一个交易日收盘后确定目标。默认延迟一个交易日，在下月首个交易日开盘按当时开盘复权价和已有仓位计算数量。成本 2 bp、滑点 3 bp，均按每个方向的成交名义金额扣除。先求出扣费后的可投资金额，再配置两个 ETF，可持零现金且不借款。每日用复权收盘价估值。
- 用 yfinance `auto_adjust=True` 的分红、拆股复权开盘和收盘价格模拟总回报。使用同一开盘口径和建仓费率的 SPY 买入持有作为基准。超额夏普扣除对应区间的 BIL 回报。换手为买卖名义金额之和除以开盘组合价值，按交易日年化。非微量的单个 ETF 买卖各算一笔。

在此目录运行以下命令。最后一行输出 `RESULTS_JSON`，使用 `config.yaml` 的默认设置。

```bash
/workspace/investment-system/strategies/.venv/bin/python strategy.py
```

## 稳健性与前视自检

- `PARAM_COMBOS_TRIED: 5`，含默认配置。仅在样本内运行四组变体，分别将相对风险厌恶系数改为 1.5、2.5，将破产强度置零，以及将成本和滑点各加倍。变体结果未用于选择默认设置。
- **信号滞后**。月末权重只读当日及之前的历史收盘价。扰动样本外价格后，样本内信号和结果保持一致。单独改动成交日收盘价会改变当日估值，该次开盘数量和换手保持一致。
- **数据可得时间**。四种输入均为当日 ETF 收盘行情，按收盘后可见处理，在下一交易日或其后开盘执行。开盘价只用于当时的成交量计算。未使用有额外发布时滞的信用、评级或宏观数据。
- **拆股和复权**。信号只用单个 ETF 的价格比率，成交使用可按比例缩放的小数份额。同比例改动一个 ETF 的整段历史价格，信号、回报和换手保持一致。除权收益由复权曲线体现。
- **样本内外隔离**。变体在代码中截断至样本内末日。默认设置按时间滚动，无全样本拟合，样本外表现未参与选择。截断至样本内末日重新计算时，得到相同的样本内信号和回报。

## 已知缺陷与局限

- 无独立非作者审查
- ETF 名单及样本内外边界为事后确定。固定选择四只延续至今的基金可能引入存续和选择偏差。样本外属于事后划分的历史区间，尚无前瞻检验。
- ETF 相对跌幅包含票息、期限错配、利率曲线、流动性与基金折溢价的影响。久期和基础强度是近似假设，代理值无法解释为 SPY 的真实违约概率。压力升高也可能与股票波动和漂移估计重复反映同一冲击。
- 论文假定固定系数、外生且独立的泊松跳跃、个股完全损失以及事后风险资产永久退出。此处用宽基 ETF、滚动冻结参数和月度仓位更新，未重现原论文的庞巴迪样例，也未在历史收益中注入虚拟破产或验证 SPY 的吸收过程。BIL 仍有价格和费用风险。长窗口漂移估计误差较大，月度更新可能错过快速变化的市场状态。[论文全文](https://arxiv.org/html/2403.15923v2)
- 论文第五节正文与表 1 的固定破产强度取值不一致，作者的 R 脚本采用表 1 的取值。本策略独立设定基础强度及其信用压力修正。[论文全文](https://arxiv.org/html/2403.15923v2) · [作者 R 脚本](https://github.com/mpokojovy/MertonAbsorbing/blob/main/example.R)
- 复权开盘为总回报仿真价格，允许小数份额和即时内部调拨。忽略实际分红到账与结算时差、开盘深度、冲击、价差波动、部分成交、税费和成交失败。固定 bp 滑点只是一种成本近似。
- Yahoo 的历史行情和公司行动可能被更正。缓存固定本次研究的数据版本，但缺少逐日存档的原始发布时间戳和历史数据版本。纯比例复权的抵消不能消除数据供应商的历史更正。
