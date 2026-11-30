# 1066_generating_drawdown_realistic_financial

已回测。待审查。

## 论文与策略思路

**Generating drawdown-realistic financial price paths using path signatures**，Emiel Lemahieu, Kris Boudt, Maarten Wyns，2023。许可为 CC BY 4.0。[arXiv:2309.04507](https://arxiv.org/abs/2309.04507)

论文用分数布朗运动和真实价格路径检验回撤的路径签名近似。实证部分使用 1989 年 1 月至 2022 年 5 月的标普 500、美国国债、GSCI 和 FTSE NAREIT 调整收盘价，将不同权重的买入持有组合切成 20 个交易日的重叠窗口。作者先用 Elastic Net 拟合签名特征与区间内累计回撤的关系，再将可微的回撤近似加入变分自编码器的路径重构损失。增加签名阶数的边际改善逐渐减小，普通 VAE 在论文实验中低估了严重回撤的尾部。作者将组合配置回测留作后续研究。[论文第 5–7 节及附录](https://arxiv.org/abs/2309.04507)

本策略保留由跨资产路径刻画回撤、以 20 个交易日为风险窗口的思路。每月首个交易日收盘后，用时间和 SPY、AGG、VNQ、GLD 四只 ETF 最近 20 个交易日的对数总回报构成路径，计算总增量和二阶对数签名的成对有向面积。通过欧氏距离寻找 24 段相似历史路径，并取各段后续 20 个交易日的跨资产联合价格路径作为情景。选中的后续区间彼此不重叠，且至迟在当前特征窗口的起点收盘时已完整可见。所有特征尺度固定。

每个情景从历史成交时点的开盘价起算。在 0% 至 100% 的风险资产总权重间按 2.5 个百分点枚举，SPY、AGG、VNQ、GLD 在风险部分内等权，其余配置 SHY。对每档权重计算各情景的逐日峰值回撤均值，再对最差四分之一的情景取均值。选择该尾部均值不超过 2% 的最高风险权重，若无满足约束的档位则配置 SHY。策略仅做多且无杠杆。相似情景直接来自历史观测。签名用于建立相似度，回撤直接计算。

## 数据与成交

- 唯一数据源为 Yahoo Finance，通过 yfinance 下载日线开盘价、收盘价和公司行动记录。下载范围从 2004-11-19 到 2025-12-31，2010 年前的数据用于预热和建立情景库。原始 yfinance 表逐字段写入 `data_cache/` 下的 CSV，首行为 `# fetched_at=<ISO time>`。同一配置后续运行读取该快照。[Yahoo Finance](https://finance.yahoo.com/)
- 样本内为 2010-01-04 至 2017-12-29，样本外为 2018-01-02 至 2025-12-31。样本内按时间扩展情景库。进入样本外后，库内情景的最后观测日固定在样本内边界以内，仍使用当时已知的最近行情生成查询。跨分割日延续组合。
- 每月首个交易日收盘后计算信号，默认于下一个交易日开盘成交。成本为买卖各 2 bps，滑点为买卖各 3 bps。按开盘估值确定交易金额，先卖再买，买入规模按扣费后的可用现金同比例缩减。剩余现金利率为零。
- 采用 Yahoo 的拆分标准化开盘价、收盘价与分配金额。除息日用前收盘价与已公告、当日生效的每份分配金额计算调整因子 `1 − 分配金额 / 前收盘价`，将隔夜价格比率除以该因子。日内估值用当日收盘价与开盘价的比率。此口径模拟分配额在除息参考价再投资。现金分配不重复计入。[Yahoo 复权约定](https://help.yahoo.com/kb/SLN28256.html)
- 基准是 SPY、AGG、VNQ、GLD 月度等权组合，使用相同的成交时点及费用。BIL 的日总回报用于超额夏普。收益统计以 252 个交易日年化，期间最大回撤从该期间的期初估值起算。双边换手为买卖金额之和除以开盘估值并年化，`n_trades` 为非零实际模拟成交腿数，忽略浮点舍入量级的差额。

## 开源同类实现

未找到原论文的公开复现代码。检索覆盖作者项目页、GitHub 论文复现仓库、PyPI 签名库及 QuantConnect／Quantopian 风险示例。检索词包括 `2309.04507 GitHub code Emiel Lemahieu`、`Generating drawdown-realistic financial price paths replication`、`conditional signature financial time series generation GitHub`、`Signatory iisignature PyPI Chen identity` 和 `QuantConnect Quantopian drawdown risk model notebook`。策略独立编写，参考资料如下。

- Signatory（Apache-2.0）。阅读了分段签名计算和路径增强示例。原论文用该库计算可微签名。本策略从分段线性路径直接计算一阶增量与二阶反对称项，无需 PyTorch 或高阶签名。[GitHub](https://github.com/patrick-kidger/signatory) · [PyPI](https://pypi.org/project/signatory/)
- iisignature（MIT）。文档说明了分段线性路径的签名及对数签名口径。本策略用 NumPy 实现用到的低阶计算。[GitHub](https://github.com/bottler/iisignature)
- Conditional Sig-Wasserstein GANs（未找到仓库许可证）。阅读了条件签名模型代码，借鉴其将路径区分为前置观测窗口和后续情景窗口的建模思路。该项目用回归与对抗训练生成条件路径。本策略在当前签名附近检索已完成的实际历史窗口。[GitHub](https://github.com/SigCGANs/Conditional-Sig-Wasserstein-GANs)
- LEAN 组合最大回撤示例（Apache-2.0，仅作对照）。该示例在已实现回撤突破阈值时退出。这里依据历史相似情景的尾部回撤设定下月风险预算，未引入 LEAN 的代码或数据。[GitHub](https://github.com/QuantConnect/Lean/blob/master/Algorithm.Framework/Risk/MaximumDrawdownPercentPortfolio.py)
- 作者项目页（保留所有权利）列出论文和下载链接。[Emiel Lemahieu](https://emiellemahieu.github.io/blog/generating-drawdown-realistic-markets-using-path-signatures)
- yfinance（Apache-2.0）用作 Yahoo 公开日线数据客户端。下载和原始快照读取封装在数据获取区块内。[GitHub](https://github.com/ranaroussi/yfinance)

## 运行与稳健性

在策略目录运行以下命令。

```bash
/workspace/investment-system/strategies/.venv/bin/python strategy.py
```

`PARAM_COMBOS_TRIED: 6`。包含一组默认规格和五组单独变动的样本内检查。相似情景数分别改为 16 和 32，平均回撤预算分别改为 1.5% 和 2.5%，另将成本与滑点同时加倍。默认配置在回测前确定，依据论文的风险窗口和本研究的配置规则设定。每月 41 个候选权重属于同一配置内的决策网格。官方 `RESULTS_JSON` 使用默认参数。

### 前视偏差自查

- **信号滞后。** 用前缀样本复算既有信号与成交，核对月初收盘信号对应下一交易日开盘。对成交日收盘价加扰动，核对该日开盘成交金额及剩余现金保持一致。
- **发布时间。** 只用当时已完成的收盘与开盘数据。按除息日应用已公告分配。邻居样本的结果窗口必须成熟，且受样本内截止日约束。BIL 仅用于事后统计。
- **拆分及复权。** 检查 Yahoo 拆分标准化口径，并用快照中的 `Adj Close` 相邻日比率交叉检查总回报，包含 BIL 拆分。复权因子仅从前收盘和当日公司行动推算，成交日收盘价只用于日终估值及后续信号。
- **样本内外。** 对样本内截断数据独立复算，核对与完整回测在样本内的一致性。样本外情况可影响当期特征，但不得进入历史邻居的结果窗口。所有替代配置只在样本内运行。

## 已知缺陷与局限

- 无独立非作者审查
- 标的池事后固定且仅含存续至今的 ETF，存在幸存者偏差。AGG 包含多种债券，GLD 跟踪黄金，两者与论文中的美国国债和 GSCI 敞口有实质差异。四类资产的 ETF 存续期也短于论文指数样本。[原论文](https://arxiv.org/abs/2309.04507)
- 样本外切分为回溯设定。即使样本外情景库冻结，研究设计仍可能受已知市场历史影响。冻结的情景库可能缺少新市场状态。
- 日线和公司行动为下载时可见版本，可能存在历史修订、漏记或误记。没有逐日历史快照和逐次分配公告时间。除息日再投资近似忽略了从除息到实际到账的时间差、税费和付款规则。Yahoo 报价中的拆分标准化按比例抵消，供应商录入错误仍可能影响结果。
- 开盘同时成交、连续份额和以固定 bps 计费均为简化假设。实际开盘竞价、价差、流动性、市场冲击和部分成交可能改变成本与权重。日线回撤遗漏日内低点。SHY 有期限风险，BIL 有基金费率和价格波动。
- 邻居数量有限，即使结果区间互不重叠，也可能来自相同市场阶段。二阶特征不能完整区分路径。20 日情景长度与实际月度间隔可能不同。条件尾部风险估计无法涵盖历史中从未出现的冲击或保证实际回撤上限。
- 未复现原论文的分数布朗运动实验、较高阶签名回归、VAE 路径生成或分布检验。这里直接复用真实历史情景，不能推断论文生成模型的效果。[原论文](https://arxiv.org/abs/2309.04507)
