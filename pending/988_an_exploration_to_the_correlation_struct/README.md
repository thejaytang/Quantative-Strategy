# 988_ an_exploration_to_the_correlation_struct

研究状态为已回测，待 Gatekeeper 审查。

Garvit Arora, Shubhangi Tiwari, Ying Wu, Xuan Mei（2024），*An Exploration to the Correlation Structure and Clustering of Macroeconomic Variables*。原文许可为 CC BY 4.0。 [arXiv](https://arxiv.org/abs/2401.10162) · [原文全文](https://arxiv.org/html/2401.10162v3) · [许可](https://creativecommons.org/licenses/by/4.0/)

## 研究假设与方法

论文研究宏观变量之间的相关结构及其在银行压力情景中的变化。历史示例使用 2003 至 2022 年的两年窗口，每年推进一次。作者将 44 项美国宏观指标转为 132 项变化量，发现若干压力时段的变量聚类簇数较少。论文没有给出 ETF 配置规则或投资业绩。

本研究检验宏观市场代理变量的聚类收缩能否用于 SPY 与 IEF 的月度轮动。对利率用 3、6、12 个月差分，对其他序列用相同期限的对数差分，共得到 30 个特征。在每个 24 个月窗口内标准化各列，优先拆分第二特征值最大的簇，特征值低于 1 时停止。用变量与前两个未旋转主成分的平方余弦决定二分。每次二分后依次检查各变量能否转入相似度更高的簇，有移动即更新两个受影响簇的主成分。重新分配时相似度并列的变量保留原归属，并跳过会产生空簇的操作。

当前簇数比此前 24 个滚动簇数的中位数至少低 1 时，目标为 100% IEF，否则为 100% SPY。这个中位数规则、逐月更新频率、公开代理面板和资产配置均为 C401 的策略化设定。阈值按设计固定，论文中的银行组合与 CCAR 情景未纳入回测。

## 开源同类实现

以论文完整标题、`2401.10162 code replication GitHub`、`VARCLUS Python PyPI`、`FRED macro regime PCA clustering walk-forward`、`QuantConnect Quantopian macro regime clustering notebook` 检索。论文作者的原版代码或复现包未找到。以下实现和教程只用于方法对照，策略代码独立编写。

- **VarClusHi，GPL-3.0。** 核对了按第二特征值选择分裂对象、按主成分相关幅度分组的做法。该库先做 quartimax 旋转，再在两个新簇之间搜索解释方差的改进。本策略按论文使用未旋转主成分，并依平方余弦在所有现有簇之间按顺序检查归属。 [GitHub](https://github.com/jingtt/varclushi) · [源码](https://raw.githubusercontent.com/jingtt/varclushi/master/varclushi/varclushi.py) · [PyPI](https://pypi.org/project/varclushi/)
- **Macro Regime Allocation，MIT。** 阅读了按年度截断训练面板再向前评估的脚本。该项目利用 PCA 与 K-means 聚类月份，并预测状态条件下的收益。本策略按月滚动聚类变量，比较簇数，使用固定配置规则。其数据、优化器和业绩均未使用。 [GitHub](https://github.com/tejaspandya9598/macro-regime-allocation) · [滚动脚本](https://raw.githubusercontent.com/tejaspandya9598/macro-regime-allocation/main/scripts/walkforward_regimes.py)
- **QuantConnect PCA 教程，代码许可未注明。** 查阅其先用历史利率变化切分训练与测试样本的示例。该示例用主成分做收益预测，本研究用平方余弦聚类变量。教程代码及平台数据均未使用。 [教程](https://www.quantconnect.com/forum/discussion/6868/from-research-to-production-principle-component-analysis/p1)

## 数据与回测口径

- Yahoo Finance 经 yfinance 获取 SPY、IEF、BIL、XLI、XLY、XHB、HYG 和 LQD 的日线。工业、可选消费和住宅建筑 ETF，以及 HYG/LQD 总回报比率，分别代理景气、消费、住宅和信用风险。Yahoo 价格使用 `auto_adjust=False` 的拆股调整 OHLC。股息及资本利得分派按除息日计入此前持有份额的现金，月度调仓时可再投入。信号 ETF 的总回报由收盘价与当日分派逐日链接。 [Yahoo Finance](https://finance.yahoo.com/)
- FRED 按月取各日度序列的最后有效观测。使用美国 3 个月、2 年、10 年期国债收益率、10 年盈亏平衡通胀率、日元兑美元汇率和 VIX。全部信号特征使用同一参考月，最早在参考月后的下一个月末使用，覆盖日度及周度数据的通常发布时间。 [FRED CSV](https://fred.stlouisfed.org/graph/fredgraph.csv?id=DGS10) · [H.15](https://www.federalreserve.gov/releases/h15/about.htm) · [H.10](https://www.federalreserve.gov/Releases/H10/)
- 原始输入从 2008-01-01 开始，回测日期范围为 2014-01-01 至 2025-12-31，以实际交易日为准。2014 至 2019 年为样本内，2020 至 2025 年为事后划定的样本外。跨分界点沿用同一路径的资产与现金。
- 月末交易日收盘后产生信号，下一交易日开盘成交。卖出后用当时现金及卖出净额计算可买的分数份额。每边佣金 2 bps、滑点 3 bps，卖价扣滑点，买价加滑点，佣金按滑点后的金额收取。闲置现金不计息，月度调仓也可把已收到的分派投入当期目标。现金保持非负。
- 基准为持续持有 SPY，以相同的月度时点和成本再投入分派。超额夏普用 BIL 日总回报。波动率、夏普、换手率按每年 252 个交易日年化，CAGR 按日历时长计算。换手率为买卖双边开盘名义额除以交易前组合开盘价值，成交笔数按买卖方向分别计数。
- 首次运行将 FRED 响应原始 CSV 字节与 yfinance 直接返回的表格保存至 `data_cache/` 的 CSV，首行记录抓取时间。后续按配置的日期区间复用这些快照。

在本目录执行。

```sh
/workspace/investment-system/strategies/.venv/bin/python strategy.py
```

## 稳健性与前视检查

- `PARAM_COMBOS_TRIED: 5`，含默认配置和 4 组独立敏感性比较。只对样本内重跑 21、27 个月窗口，收缩门槛提高到 2 簇，以及佣金和滑点同时翻倍。正式结果始终来自默认配置。
- 信号滞后。逐笔检查了月末信号与随后开盘成交的日期。在改变成交日收盘价的测试中，成交笔数、开盘换手和分派金额一致。
- 数据可用性。报价和收益率取同一个已结束参考月并整月延迟。改动截至决策日尚未可用的后续特征，较早的信号一致。
- 拆股与分派。按同一因子缩放拆股调整价格和分派，回测路径一致。除息日的分派只计入前一日持有份额。价格校验与特征构造均不使用事后修复。
- 样本内外。比较基线只取当月之前的窗口簇数。单独截断样本内重算默认策略，结果与完整路径的对应区间逐日一致。样本外结果未参与参数选择。

## 已知缺陷与局限

- 无独立非作者审查
- 固定的事后 ETF 池只含存续产品，存在幸存者偏差与代理变量选择偏差。HYG/LQD 的相对收益同时受久期和指数构成影响。SPY 与 IEF 的二元配置遗漏其他类型的防御资产。
- 事后划定的样本外属于历史演练。研究假设来自作者已经观察到的压力时期，疫情等重合事件无法作为独立证据。
- 公开市场代理没有覆盖论文完整的产出、收入、就业、商业地产与银行组合数据，未复现原有 44 项变量、内部场景、CoStar 案例及监管压力测试结果。聚类收缩反映同步性，簇数相同也可能对应不同成员。 [原文第 3 节](https://arxiv.org/html/2401.10162v3#S3)
- FRED 为当前快照，历史报价仍可能被源方更正。延迟针对发布时间，无法还原数据更正前的所有历史版本。Yahoo 数据也可能事后更正，分派假设以除息日代替实际到账日。
- 24 个月窗口及相互重叠的差分会产生序列依赖，簇数对窗口、异常值和第二特征值的阈值敏感。按固定顺序重新分配会受变量排列和数值近似影响。一个月数据延迟加月末调仓可能错过快速冲击。
- 模拟开盘同刻先卖后买，按固定滑点和分数份额成交，忽略结算占款、开盘竞价流动性、冲击成本和税费。BIL 本身也有管理费与价格波动。
- IEF 有利率久期风险。股票和国债可能同时下跌，簇数收缩也可能出现在反弹或变化已经反映在价格之时。


## 审查说明

进入仓库前的审查为作者（Codex）自审，不是独立第三方审查。审查记录见 REVIEW_codex_self.md。
