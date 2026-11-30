# 902 · 跳跃扩散下的均值—方差配置

研究状态：待审查。按月在股票 ETF SPY 与短债 ETF BIL 之间配置。股票权重取决于三项：目标终值折现后与当前组合价值的差距、股票预期超额收益、含跳跃的年化方差。目标缺口较小或风险较高时，模型降低股票权重。组合仅做多，且无杠杆。

## 论文与实现

**Two Stochastic Control Methods for Mean-Variance Portfolio Selection of Jump Diffusions and Their Relationship**，Qiyue Zhang, Jingtao Shi，2025，arXiv:2508.01138v1，CC0 1.0 Universal。[论文](https://arxiv.org/abs/2508.01138)

论文研究一个无风险资产和一个风险资产，假定系数是确定性的连续时间函数，风险资产的超额漂移为正，且布朗扩散与补偿泊松随机测度相互独立。作者将终值均值—方差问题嵌入线性二次控制问题，通过随机极大值原理和动态规划分别求出相同的状态反馈解，并推导有效前沿及伴随过程与价值函数之间的关系。预印本没有市场样本、交易规则、校准参数或实证回测。[论文全文，第 2–6 节](https://arxiv.org/pdf/2508.01138)

采用式 (3.17) 的风险敞口结构：用当前组合价值归一化目标缺口，乘以超额漂移，再除以总瞬时方差。每年首个调仓对应的信号收盘，以当时的组合价值、已知短利率及年化 10% 的预设溢价设定当年名义终值。每月以当时已知短利率平坦外推，将该固定终值折现。实现将目标缺口和超额漂移的负值截为零，股票权重限于 0 至 100%，其余配置 BIL。

每次使用最近 252 个 SPY 日简单总回报。当收益与窗口均值的绝对差超过窗口样本标准差的 3 倍时，将其归为跳跃。全窗口均值估计补偿后的漂移，非跳跃日估计扩散方差；跳跃幅度相对非跳跃日均值计算，用年化跳跃频率乘以跳跃幅度的二阶原点矩估计跳跃方差。两项方差相加。零跳跃样本的跳跃方差为零。估计、配置约束、年内重估、ETF 替代及月度执行均是实证设定。有效前沿、连续交易下的最优性和两种控制原理的等价性由论文推导，本项目使用两者共同导出的反馈式做离散回测。

## 开源同类实现

- Yanick Annema 的跳跃扩散校准（MIT）。参考用阈值识别跳跃、用非跳跃样本估计扩散波动率。该实现以对数收益校准并用于期权定价。本项目以均值为中心对简单收益划分跳跃，并把跳跃二阶矩接入论文的配置方程。[校准源码](https://github.com/YanickAnnema/jump-diffusion-pricing/blob/main/src/jump_diffusion/calibration.py)
- Juan David Ospina Arango 等的跳跃扩散估计（MIT）。阅读了混合似然、跳跃概率与幅度分开估计的做法。该实现支持不同的跳跃分布及全局优化。本项目使用滚动阈值和经验二阶矩，避免在短窗口内拟合整套跳跃分布。[估计器源码](https://github.com/jdospina/jump-diffusion-estimation/blob/main/src/jump_diffusion/estimation/maximum_likelihood.py) [PyPI](https://pypi.org/project/jump-diffusion-estimation/)
- 未找到论文的作者实现或直接复现包。检索词包括论文完整标题、`2508.01138 Zhang Shi github replication`、`Merton jump diffusion threshold calibration Python`、`Quantopian Zipline jump diffusion portfolio mean variance` 和 `QuantConnect jump diffusion mean variance`。独立编写模型和回测代码，未移植参考实现的代码或数据。

## 数据、成交与区间

- Yahoo Finance 提供 SPY/BIL 日线及公司行动，通过 yfinance（Apache-2.0）的公开日线接口获取。FRED 的 DGS3MO（三个月期美国国债恒定期限收益率）只用于信号和折现。H.15 在美东时间 16:15 发布，代码最多使用截至信号日前第二个交易日有记录的观察值，并按过去已见值向前填补空缺。[Yahoo Finance](https://finance.yahoo.com/) [yfinance](https://github.com/ranaroussi/yfinance) [FRED CSV](https://fred.stlouisfed.org/graph/fredgraph.csv?id=DGS3MO) [H.15 发布时间](https://www.federalreserve.gov/releases/h15/)
- 预热从 2007-06-01 起。回测为 2009-01-01 至 2025-12-31，样本内截至 2017-12-31，样本外为 2018-01-01 至 2025-12-31，边界按实际交易日取样。组合从样本内延续到样本外，继续以逐月滚动窗口更新估计。
- 月末收盘价与当时已知的利率生成权重，下月第一个交易日开盘成交。模拟按成交日开盘价和开盘组合价值定量，先卖出，再将买入量等比例缩至扣费后现金可支付的范围。买卖各侧按成交名义金额扣除 2 bps 成本和 3 bps 滑点。未使用现金按零利息处理。每个实际成交的资产计一笔，换手率按买卖名义金额合计除以开盘组合价值，再按 252 个交易日年化。
- 价格基于 `auto_adjust=False` 的 Yahoo 拆分调整日线。按照除息日开盘价把当日现金分派和资本利得分派计入前向总回报单位。开盘调整因子只使用该开盘价及截至开盘的公司行动字段，收盘总回报用于收盘后信号。无需以当日收盘价反推开盘复权因子。SPY 买入并持有基准以首日开盘建仓，扣除一次同等摩擦。超额夏普使用策略和 BIL 的每日总回报之差，按其自身波动率年化。
- `data_cache/` 中的 FRED CSV 保留响应字节，Yahoo CSV 保留 `yfinance` 返回的完整原始数据表。首行记录数据抓取时间。运行时 Yahoo 接口返回 HTTP 429，本次使用同一工作区保存的逐标的 Yahoo 原始响应表快照，逐字节复制并保留其原始时间戳。FRED 由本脚本直接下载。标准命令优先读本目录缓存，由脚本重新计算信号、成交及指标。

```bash
/workspace/investment-system/strategies/.venv/bin/python strategy.py
```

## 参数检查

`PARAM_COMBOS_TRIED: 9`。默认规格是唯一对完整区间运行的规格。样本内逐项改动窗口（231 或 273 个交易日）、跳跃阈值（2.5 或 3.5 倍）、终值溢价（8% 或 12%）；另外比较使用全窗口方差的纯扩散方案，以及单边滑点提高 10 bps 的情景。各项参数互不叠加。样本内结果和样本外指标均未用于选择默认配置。

## 前视自查

- 信号的收益窗口止于月末收盘。冻结权重后在下一交易日开盘按当时价格定量。成交日收盘只进入当日估值及后续信号。
- DGS3MO 使用两个交易日的发布缓冲。若数据源修订历史观察值，普通 FRED CSV 无法还原逐日历史版本。
- Yahoo 开盘价和收盘价已统一拆分基准。前向复权只使用当日或更早的分派，未使用 Yahoo 后复权收盘。检查 BIL 2017-11-30 的 1 比 2 反向拆分时，原始日线价格连续。
- 从样本内截断数据单独运行敏感性分析。默认参数固定，无全样本拟合；信号滚动地使用当时数据。该回溯切分及标的选择本身存在研究者偏差。

## 已知缺陷与局限

- 无独立非作者审查
- 固定选择目前仍存续的 SPY 和 BIL，存在事后标的筛选及存续偏差。仅覆盖美国股票和短债。样本外为事后确定的历史区间，大部分早于论文发布，缺少独立的前瞻样本。
- 论文假定确定性系数、正的风险溢价、连续交易和理想无风险资产。本项目使用滚动估计、固定年度终值、月度再平衡及权重截断，未求解含交易摩擦的离散约束问题，也未重建论文的有效前沿。[论文](https://arxiv.org/abs/2508.01138)
- 短窗口下漂移和尾部估计噪声较大。阈值可能遗漏小跳跃，或把高波动时期的扩散误识别为跳跃。模型对波动聚集、跳跃相关性和结构突变的表达有限。[阈值校准（MIT）](https://github.com/YanickAnnema/jump-diffusion-pricing/blob/main/src/jump_diffusion/calibration.py) [混合似然估计（MIT）](https://github.com/jdospina/jump-diffusion-estimation/blob/main/src/jump_diffusion/estimation/maximum_likelihood.py)
- 开盘以日线价格近似成交，假设零股和即时可用卖出款，未模拟开盘深度、价格冲击、结算和税负。现金分派按除息日开盘名义再投资，省略实际派息到账日期。BIL 有费用、跟踪误差和短期市值波动，DGS3MO 只近似理论无风险利率。
- SPY 买入并持有是全股票基准，与本策略承担的股票风险不同。
- 公开行情、派息记录与 FRED 观察值可能修订。公司行动缺少逐笔公告时间，两个交易日缓冲也无法证明早期数据版本或个别迟报的实际可见时间。Yahoo 网络限流时需要已有的本地快照。


## 审查说明

进入仓库前的审查为作者（Codex）自审，不是独立第三方审查。审查记录见 REVIEW_codex_self.md。
