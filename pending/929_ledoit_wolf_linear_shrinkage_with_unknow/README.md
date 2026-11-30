# 929 · 未知均值下的 Ledoit–Wolf 线性收缩

研究状态为已回测，待审查。策略用过去约一个季度的日收益估计协方差，再求解纯多头最小方差组合。标的数量接近观测日数时，样本协方差的特征值容易受估计误差影响。把样本协方差向平均方差乘单位矩阵收缩，能降低优化器对这些误差的敏感度。等权基准使用同一组 ETF、同样的月度成交时点、佣金和滑点。

## 论文与实现

*Ledoit-Wolf linear shrinkage with unknown mean*，Benoit Oriol, Alexandre Miot，2023。[arXiv 论文页](https://arxiv.org/abs/2304.07045) · [2023 初版及其 arXiv 非独占分发许可](https://arxiv.org/abs/2304.07045v1)。2025 修订版的 arXiv 页面标注 CC BY-NC-SA 4.0，期刊 PDF 标注 CC BY-NC 4.0。

实现采用定义 3 的 `LW_u`。每个滚动窗口分别去均值，用 `n−1` 作样本协方差分母，用引理 4、7、9 的有限样本系数校正协方差噪声，再把收缩强度约束在 `[0, 1]`。随后用 SciPy SLSQP 求解 `min wᵀΣw`，约束为非负权重和权重之和为 1。论文第 4 节用单位矩阵或标准化 Wishart 矩阵作总体协方差，在多元高斯和 Student t 数据上比较协方差损失。本文将估计量用于真实 ETF 历史收益，月度再平衡、资产池和回看窗口均为本研究设定。

## 开源同类实现

- **Olivier Ledoit 的 `cov1Para.m`（MIT）**。核对了去均值、自由度修正、平均方差目标和强度截断。主规格独立实现 Oriol–Miot 的噪声校正。[代码](https://github.com/oledoit/covShrinkage/blob/main/cov1Para.m)
- **scikit-learn `LedoitWolf`（BSD-3-Clause）**。核对了标准实现的中心化、`n` 分母和收缩系数。样本内对照独立实现论文定义 6 的 `LW_s`，其余流程沿用主规格。[代码](https://github.com/scikit-learn/scikit-learn/blob/main/sklearn/covariance/_shrunk_covariance.py) · [PyPI](https://pypi.org/project/scikit-learn/)
- **PyPortfolioOpt `risk_models.py`（MIT）**。参照其对恒定方差、恒定相关和市场因子目标的区分。本策略采用论文的恒定方差目标，独立求解月度权重。[代码](https://github.com/PyPortfolio/PyPortfolioOpt/blob/main/pypfopt/risk_models.py)
- **Quantopian 协方差估计讲义（许可不明确，仅阅读）**。参考其用样本外观测评估估计方法的思路。本策略使用历史价格、月初开盘模拟和带成本的组合收益评估。[讲义](https://notebook.community/quantopian/research_public/notebooks/lectures/Estimating_Covariance_Matrices/notebook)
- **yfinance（Apache-2.0）**。调用现有价格解析器读取 Yahoo Finance 的公开图表端点。未摘用上述参考实现的源代码。[依赖许可](https://github.com/ranaroussi/yfinance/blob/main/LICENSE.txt)

以论文全名、`2304.07045 Oriol Miot GitHub replication` 和 `Ledoit Wolf unknown mean implementation` 检索 GitHub、论文页面和公开包，未发现本论文 `LW_u` 的作者复现代码。

## 数据、时间和成交

- 行情来自 Yahoo Finance，经 yfinance 读取每日开盘、收盘和分配数据。现金类比较序列为 BIL 的每日收盘总收益，仅用于超额夏普。首次运行把 yfinance 原始表序列化为带抓取时间的 CSV，缓存位于 `data_cache/`。清晰标记的下载区块负责缓存和行情读取。[Yahoo Finance BIL 历史数据](https://finance.yahoo.com/quote/BIL/history/)
- 固定股票风险资产池含 55 只美国上市 ETF，由 Select Sector SPDR、Vanguard、Fidelity MSCI、iShares US、iShares Global 五组产品各覆盖 11 个板块。产品在回测前已上市，名单按产品线和板块设定，代替候选建议的标普 500 市值前 100 名个股。固定设计和幸存者风险见末节。[2018 年板块 ETF 调整记录](https://finance.yahoo.com/news/changes-ahead-24-sector-etfs-183000409.html)
- 预热行情从 2018-07-02 起。样本内为 2019-01-02 至 2023-12-29，样本外为 2024-01-02 至 2025-12-31。样本外沿用滚动规则及分界前的持仓和现金。
- 月首交易日开盘再平衡。`lag_sessions: 1` 使窗口末日为该开盘之前一个交易日的收盘，主规格回看 63 个交易日。成交量由当日开盘价、开盘时旧仓市值和可用现金确定。卖出先行，买入按可用现金同比例缩减。买卖单边佣金为成交金额的 2 bps，买价高于开盘 5 bps，卖价低于开盘 5 bps。允许碎股并保留剩余现金，现金不计息。
- 使用 Yahoo 的拆股调整后开盘价和收盘价，`auto_adjust=False`。日信号收益为 `(当日收盘 + 当日现金分配) / 前日收盘 - 1`。估值使用独立的价格和现金分配，分配按除息日开盘前的持仓于当天收盘计入现金。历史拆股的价格缩放与持仓单位口径一致。[Yahoo 复权说明](https://help.yahoo.com/kb/SLN28256.html)
- 输出含样本内、样本外、全样本和等权基准。波动率、夏普和换手以每年 252 个交易日年化，换手按买卖开盘名义金额之和除以成交前组合价值计算，成交笔数按实际变动的标的计数。最后一行 `RESULTS_JSON` 中的 `benchmark` 为全样本等权指标。

从本目录运行：

```bash
/workspace/investment-system/strategies/.venv/bin/python strategy.py
```

## 稳健性与前视自查

实际运行 5 个不同参数组合，即 1 个默认主规格和 4 个样本内检验。样本内分别测试 53 与 73 日窗口、将单边滑点提高到 15 bps、以及替换为 `LW_s`。等权基准为固定参照，主规格始终使用 `LW_u`、63 日窗口和 5 bps 滑点。

- **信号滞后**。历史窗口只到配置所指定的先前收盘。改变成交日收盘价会改变当日收盘估值，但开盘下单量与换手保持一致。
- **数据可用时间**。信号使用已经结束的交易日行情，无宏观数据或财报发布时间依赖。成交日开盘只读开盘价和先前持仓现金，除息现金到收盘才入账。BIL 的同期收益只参与事后绩效计算。
- **拆股与复权**。收益和交易模拟使用统一拆股尺度，收盘后现金分配独立登记。未来拆股引起的历史价格尺度变化在同一标的的收益比例及成交金额中相消。
- **样本分割**。稳健性循环只接收分界前的数据，默认规格在这组检验前固定，样本外仅作默认规格和基准的回放。

## 已知缺陷与局限

- 无独立非作者审查
- 固定板块 ETF 产品线及样本划分均为事后研究设计。选用的产品在样本前已存在，但本研究只覆盖所列产品，未构建含清盘基金的全市场历史基金池，仍可能存在选择和幸存者偏差。样本外为回溯切分，无独立前瞻测试。
- 多家 ETF 追踪相同或近似板块，成分重叠且受指数分类、基金规则变更影响。名义维度高于独立风险因子数量。最小方差组合可能集中在少数防御板块或单只基金，并可能在上涨市场中落后。
- 论文以已知总体协方差的蒙特卡洛实验衡量协方差误差。本研究未复现模拟、理论证明、`LW_r`、`LW_m` 或非线性估计量。市场波动聚集和相关性变化可能违背论文的独立同分布、矩条件及高阶相关条件。协方差估计改善也未必带来更好的组合回报。
- 开盘同时执行、允许碎股、卖出款即时支持买入、除息日收盘即收取现金，都是成交和结算简化。固定滑点忽略开盘竞价深度、冲击成本、交易中断、现金支付延迟和税费。BIL 是带有费用及价格波动的代理，只用于指标对照。
- Yahoo 历史价格、拆股和现金分配可能修订，缓存保存单次回放使用的供应商快照，缺失任一标的日行情时中止。yfinance 图表解析器接口变动可能影响从空缓存重跑。


## 审查说明

进入仓库前的审查为作者（Codex）自审，不是独立第三方审查。审查记录见 REVIEW_codex_self.md。
