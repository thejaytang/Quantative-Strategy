# 919_dynamic_black_litterman

已回测，待审查。

## 研究思路与论文

*Dynamic Black-Litterman*，Anas Abdelhakmi、Andrew Lim，2024 年首次提交，当前 arXiv 版本于 2025 年修订。arXiv 采用非独占分发许可。[预印本](https://arxiv.org/abs/2404.18822) · [全文](https://arxiv.org/pdf/2404.18822) · [许可](https://arxiv.org/licenses/nonexclusive-distrib/1.0/license.html) · [期刊版，INFORMS 版权](https://pubsonline.informs.org/doi/10.1287/opre.2024.1010)

论文将前瞻观点视为未来累计对数收益的含噪观测。价格按几何布朗运动变化时，纳入观点的条件价格过程可用多维布朗桥表述。随着价格实现，观点对剩余期限的条件漂移发生变化。连续时间最优策略还含有对冲观点状态变化的需求。第 7 节用五项风险资产、固定利率资产和一年投资期限做蒙特卡洛实验。先验收益参数参考澳洲 S&P/ASX 50 股票的 CAPM 估计，价格路径和观点在实验中生成。作者按不同频率离散再平衡，并考察定期修订观点。论文未提供可直接复用为历史 ETF 检验的滚动样本和前瞻观点档案。[第 3、5–8 节](https://arxiv.org/pdf/2404.18822)

本研究在月度调仓间隔内保留尚未到期的观点。六条绝对或相对观点分为 63 和 126 个交易日两组，沿固定交易日序号滚动发行，各组在到期时独立更新。发行值为当时的均衡对数收益加过去 126 或 252 个交易日的跨资产动量偏移，动量跳过发行日前最近五个交易日，并按预测期限缩放。调仓时扣除各条观点发行以来实际实现的对数收益，从而根据价格进展更新剩余期限的条件收益。观点并列纳入同一个高斯条件模型，潜在收益的共同信息按剩余期限重叠天数计算，观点误差在组内使用发行时的协方差，组间误差假设独立。

均衡超额收益由滚动 252 日相对 BIL 的协方差与配置中的固定政策权重反推。协方差向对角矩阵收缩 20%。用未来 21 个交易日的条件对数收益分布换算简单收益的均值和协方差，求解只做多的均值方差权重，每项风险资产的目标权重上限为 40%，剩余权重配置 BIL。风险厌恶系数 5 和观点噪声倍数 0.60 取自论文第 7.2 节的示例。其他默认配置在运行前固定。该离散模型保存观点期限、已实现路径和高斯更新，连续时间最优对冲由月度约束下的均值方差配置近似替代。

## 开源同类实现

- **期刊配套复现资料**。期刊补充页列有数学附录和代码压缩包。下载压缩包时返回 HTTP 403，复用许可未能确认。实现依据可读的论文与附录推导，独立编写模拟器。[补充页](https://pubsonline.informs.org/doi/suppl/10.1287/opre.2024.1010) · [原始压缩包](https://pubsonline.informs.org/doi/suppl/10.1287/opre.2024.1010/suppl_file/opre.2024.1010.cd.zip)
- **PyPortfolioOpt（MIT）**。阅读 `black_litterman.py` 和配置笔记本，参考反推均衡收益、绝对与相对观点的矩阵表示，以及求解线性方程得到后验。库的示例更新单一期望收益的估计，本实现直接条件化未来已实现收益，按各观点剩余期限计算交叉协方差。[源码](https://github.com/PyPortfolio/PyPortfolioOpt/blob/main/pypfopt/black_litterman.py) · [配置笔记本](https://github.com/PyPortfolio/PyPortfolioOpt/blob/main/cookbook/4-Black-Litterman-Allocation.ipynb) · [PyPI](https://pypi.org/project/pyportfolioopt/) · [MIT 许可](https://github.com/PyPortfolio/PyPortfolioOpt/blob/main/LICENSE)
- **alphamodel（Apache-2.0）**。阅读状态依赖的观点误差估计与多期配置示例，参考持续更新观点的做法。该项目用隐马尔可夫状态更新置信度并求解多期情景配置。本研究使用预定期限、发行时固定的观点误差方差和实际价格进展，逐月求解，使用独立下载的 Yahoo 行情。[项目](https://github.com/roprisor/alphamodel) · [状态与观点源码](https://raw.githubusercontent.com/roprisor/alphamodel/master/alphamodel/ss_bl_hmm.py) · [多期配置示例](https://raw.githubusercontent.com/roprisor/alphamodel/master/examples/bl/bl_frontier_hmm_mps_spy.py) · [Apache-2.0 许可](https://github.com/roprisor/alphamodel/blob/master/LICENSE)

检索覆盖论文作者与期刊、GitHub 复现包、PyPI、BL 教程以及 QuantConnect 和 Quantopian 笔记本。检索词包括 `"Dynamic Black-Litterman" "Abdelhakmi" GitHub code replication`、`"Multi-period portfolio optimization with investor views under regime switching" github`、`PyPortfolioOpt PyPI Black Litterman cookbook` 和 `Black Litterman Quantopian QuantConnect notebook multiple horizons portfolio optimization`。上述材料用于研究思路，策略代码独立编写，实验行情由本策略从 Yahoo 下载。

## 数据与成交

- 数据来自 Yahoo Finance，通过 yfinance 下载 SPY、EFA、EEM、IEF、TLT、LQD、GLD、VNQ 和 BIL 的免费日线与公司行动。BIL 是短期国库券代理，也用于计算超额夏普。原始 yfinance 表在选择字段或计算收益之前序列化为 CSV，保存在 `data_cache/`，首行记录 UTC 抓取时间。[Yahoo Finance](https://finance.yahoo.com/)
- 2008-01-02 起预热，2010-01-04 至 2025-12-31 为回测区间。样本内截至 2017-12-31，之后的交易日为样本外。正式模拟跨分界日连续运行。基准为同一组风险资产的固定政策权重组合，按相同开盘时点与费率逐月恢复政策权重。
- 每月首个交易日开盘成交，目标权重使用前一交易日已完成的收盘与分派数据。以成交当日开盘报价和当时组合价值估算数量，先卖后买。当剩余现金不足以支付买入和费用时，等比例缩减买单。单边佣金为 2 个基点，买价上调及卖价下调各 3 个基点，佣金按含滑点的成交额计。现金余额无利息。
- 使用 Yahoo 已拆股归一化但未作现金分派复权的 OHLC。信号用逐日将股息和资本利得分派加入收盘收益的总回报序列。模拟在除息日收盘将分派记入除息日前持有份额对应的现金，开盘成交不能使用本日分派。日末用同一拆股基准的收盘价估值。换手按单笔成交的开盘名义金额双边加总并年化，成交次数按产生实际模拟数量变化的 ETF 逐笔累计。

## 稳健性与前视自查

`PARAM_COMBOS_TRIED: 7`。包括固定默认规格和六个样本内变体，分别将观点噪声倍数改为 0.40 或 0.80，将动量系数改为 0.20 或 0.40，用先验漂移替代已实现的观点进展，以及将佣金与滑点同时加倍。正式 `RESULTS_JSON` 始终使用配置中的默认值。

- **信号延迟**。每次求解仅收到信号日及以前的收盘序列。成交数量只用开盘报价和此前可用现金。改变成交日收盘和分派的检查验证了该日成交数量独立于两者。
- **数据发布时间**。收盘价与同日已经发生的分派在收盘后才用于信号，分派在该次开盘之后记账。策略只使用交易数据与公司行动，无宏观数据或财报发布日输入。
- **拆股与复权**。信号用同一资产的价格比值，现金与数量始终使用同一拆股单位。检查了数据中的拆股日及历史价格和分派等比例换单位时的结果一致性。
- **样本内外分离**。稳健性计算仅接收截至样本内的行情。程序逐日比较单独运行的默认样本内结果与正式路径的样本内前缀。模型按历史窗口滚动估计，未用全样本拟合参数。

在本目录运行以下命令。已有 CSV 时复用该行情快照，最后一行输出 `RESULTS_JSON`。

```bash
/workspace/investment-system/strategies/.venv/bin/python strategy.py
```

## 已知缺陷与局限

- 无独立非作者审查
- ETF 池与政策权重为事后固定选择，涵盖持续存续的基金，有幸存者偏差及资产分组偏差。固定权重仅是均衡代理，缺少历史市值或时点权重。
- 样本内外划分为回顾性历史切分。划分后不调参，但缺少前瞻检验，样本外覆盖的市场环境有限。
- Yahoo 日线与公司行动是回溯抓取快照，可能有修订、回补和历史拆股归一化。缺少供应商时点版本与逐笔报价，无法独立确认所有原始值的首次发布时间。同时缺失于全部标的的交易日不能从该快照识别。
- 模拟允许分数份额与按开盘价附近统一成交，固定佣金和滑点忽略深度、冲击、部分成交、结算与税费。除息日收盘即可使用分派现金，早于实际派息日时会提前释放再投资资金。BIL 仍有价格波动、分派与基金费用，只有现金余额按零息处理。
- 并行观点由同一组价格与重叠历史生成，实际误差可能跨期限相关。高斯增量、固定发行误差、滚动协方差与动量外推无法充分描述尾部或结构突变。动态扣除已实现进展可能放大反向调仓和换手。
- 未复现论文的布朗桥首达时间、修订观点的随机到达和动态规划、连续对冲、原始蒙特卡洛实验及其澳洲股票 CAPM 校准。月度配置忽略持有期间后续观点改版对当前最优政策的影响。[论文全文](https://arxiv.org/pdf/2404.18822)


## 审查说明

进入仓库前的审查为作者（Codex）自审，不是独立第三方审查。审查记录见 REVIEW_codex_self.md。
