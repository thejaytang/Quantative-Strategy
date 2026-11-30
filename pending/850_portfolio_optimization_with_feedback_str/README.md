# 850_portfolio_optimization_with_feedback_str

研究用途，待审。每月在 SPY 与短债利率代理现金之间重新分配。状态由过去 252 个交易日的 SPY 累计对数总回报和已实现波动率描述。以两个状态特征的历史尺度计算高斯核相似度，在核加权情景与等权情景之间收缩，再对未来 21 个交易日的组合总值最大化平均 CRRA 效用。股票权重范围为 0 至 100%，其余为现金。

## 论文与改编

Yaacov Kopeliovich、Michael Pokojovy（2024），*Portfolio Optimization with Feedback Strategies Based on Artificial Neural Networks*。候选 C493 对应的 arXiv 版本采用 CC BY-NC-SA 4.0。 [论文记录](https://arxiv.org/abs/2411.09899) [论文全文](https://arxiv.org/html/2411.09899v1)

论文将风险资产与无风险资产的配置写成 Merton 型连续时间控制问题，直接以模拟期末的等弹性效用训练前馈网络。GBM 和 Heston 的补充脚本用 2021–2023 年数据校准，Heston 以 VIX 平方代理方差，现金利率固定为 5%，并以一年模拟路径上的理论权重和效用作对照。预印本的股票示例使用标普 500 指数和 VIX，期刊版及补充实现还考察 USO 和 OVX。论文对 Heston 的理论比较限于对数效用，并指出神经网络在低方差区更易偏离理论权重，且出现额外的时间依赖。 [论文全文](https://arxiv.org/html/2411.09899v1) [期刊页面](https://www.sciencedirect.com/science/article/pii/S1544612324012145)

本实现保留状态反馈、自融资和经验效用最大化，采用 C493 的离散改编。用 SPY 的历史实现波动代替模型方差，使用已走完的历史持有期代替 Heston/GBM 模拟路径，用一维求根代替 ANN 和 Adam。正式风险厌恶系数 2 取自论文的 GBM 实验网格。每次从最近 1,260 个已完成情景起点重新计算尺度和条件分布，允许样本外时钟向前推进时更新历史信息。所有规则与配置在首次回测前锁定。

## 开源同类实现

- 作者补充仓库 StochVolPortfolioML，CC BY-NC-SA 4.0。阅读了入口、GBM/Heston 运行脚本和效用实现，确认用校准后的路径反复模拟、以期末效用更新网络。本实现独立编写，采用真实历史情景、离散月度配置和风险权重约束。 [补充仓库](https://github.com/mpokojovy/StochVolPortfolioML) [入口](https://github.com/mpokojovy/StochVolPortfolioML/blob/main/main.R) [GBM](https://github.com/mpokojovy/StochVolPortfolioML/blob/main/runs/GBM.run.R) [Heston 股票示例](https://github.com/mpokojovy/StochVolPortfolioML/blob/main/runs/Heston01.run.R) [Heston 原油示例](https://github.com/mpokojovy/StochVolPortfolioML/blob/main/runs/Heston02.run.R) [效用实现](https://github.com/mpokojovy/StochVolPortfolioML/blob/main/lib/portfolio_lib.R)
- Tidy Finance 的 *Parametric Portfolio Policies*，仓库采用 CC BY-NC-SA 4.0。阅读了 Python 实现中的滞后状态、幂效用目标与权重优化。该教程用横截面公司特征拟合权重倾斜。本实现使用单 ETF 的时序状态和滚动情景，以公开行情独立回测。两份参考均只用于理解方法。 [教程源码](https://github.com/tidy-finance/website/blob/main/chapters/parametric-portfolio-policies.qmd) [许可](https://github.com/tidy-finance/website/blob/main/LICENSE.md)

核对了论文补充、GitHub、教程、PyPI 及 QuantConnect/Quantopian 相关条目。检索包括论文完整标题、`StochVolPortfolioML replication`、`CRRA expected utility portfolio optimization rolling Python` 和 `QuantConnect Quantopian CRRA portfolio allocation`。

## 数据、样本与执行

- SPY 与 BIL 的日线、拆分和分派来自 Yahoo Finance，经 Apache-2.0 许可的 yfinance 读取。FRED DTB3 为三个月期美国国库券二级市场贴现率。按 91 天到期及 360 天贴现基准换算为每日复利现金代理，利息按相邻开盘之间的日历天数计入。BIL 的总回报用来计算超额 Sharpe。 [Yahoo Finance](https://finance.yahoo.com/) [yfinance](https://github.com/ranaroussi/yfinance) [FRED DTB3](https://fred.stlouisfed.org/series/DTB3) [H.15 发布时点](https://www.federalreserve.gov/releases/h15/) [贴现定价公式](https://www.treasurydirect.gov/marketable-securities/understanding-pricing/)
- 下载范围为 2007-06-01 至 2025-12-31 以覆盖预热窗。回测从 2014-01-02 至 2025-12-31。样本内截止 2019-12-31，样本外从 2020-01-02 开始，跨分割日连续持有。
- 每月首个交易日开盘按此前一交易日收盘后的目标权重调仓。以当日开盘价和可用现金确定数量，以开盘价加上方向性滑点并另计费用的等价现金影响结算。单边佣金 1 bps、单边滑点 3 bps，每次按实际变动名义金额扣除。模型允许碎股，计入开盘跳空，现金下限为零。基准为期初开盘按同样摩擦买入 SPY 后持有。
- yfinance 使用 `auto_adjust=False`。Yahoo 的开收盘价为拆分统一口径，在除息日开盘把公布分派归给开盘前的份额并按该开盘价合成再投资。信号使用由这些事件和价格相对比率逐日累乘得到的总回报。默认 `data_cache/` 保存 yfinance 原始表的完整 CSV 序列化与 FRED 原始 CSV 响应，首行为 UTC 取得时间。
- 年化使用 252 个交易日。换手为当日实际 SPY 成交额占开盘调仓前组合总值的比例之和再年化，成交次数为发生实际模拟买卖的次数。各期间最大回撤以该期间起点的组合总值为初始峰值。

## 前视自查

- **信号与成交。** 信号截止前一交易日收盘，训练情景要求结束开盘已发生。成交数量、滑点与费用以成交日开盘及此前持仓和现金为基础。成交日收盘价用于事后估值。
- **数据发布。** DTB3 观测日起推三个美国联邦工作日，才允许在开盘用于前向现金计息。现金情景由当期开盘已可用利率累积。H.15 通常在美东时间 16:15 发布。 [H.15 发布说明](https://www.federalreserve.gov/releases/h15/)
- **拆分与分派。** 统一拆分单位在价格比率和自融资数量换算中抵消。分派按已公告的除息事件在当日开盘开始计入，滚动状态只用截至信号日的回报。
- **样本分割。** 稳健性变体在样本内截止日截断计算。正式配置固定，样本外每次更新所用情景均要求在当次信号时已结束。

## 运行与稳健性

```bash
/workspace/investment-system/strategies/.venv/bin/python strategy.py
```

`PARAM_COMBOS_TRIED` 为 7，包含正式配置、分别调低和调高风险厌恶、缩短和延长状态窗、去掉状态反馈的等权情景，以及双倍摩擦。六个变体均仅在样本内运行。SPY 买入持有为固定基准。

## 已知缺陷与局限

1. 无独立非作者审查
2. SPY 与 BIL 是事后固定选择的存续 ETF。SPY 可观察到当时指数调整对基金价格的影响，研究仍有 ETF 选择和美国股市暴露偏差。
3. 样本内外切分为回顾性设计，样本外结果是历史前推检验。单次切分对不同市场路径和经济机制的代表性有限。
4. 历史情景使用重叠持有期，相似度权重会放大特定时期影响。固定 21 日情景与实际月间隔有差异。风险厌恶、历史窗和收缩参数对结果有影响，状态分布可发生结构变化。
5. 模拟使用开盘价、碎股、固定线性摩擦、除息日立即按开盘价再投资，以及简单的现金利息计入。实际分派支付日晚于除息日。缺少税、开盘竞价深度、容量和市场冲击建模。DTB3 合成现金忽略票据市价和滚动摩擦；BIL 超额口径亦受 ETF 市价、费率和期限影响。
6. Yahoo 与 FRED 的快照可追溯修订。当前实现缺少逐日数据版本及每笔分派公告时间，三个联邦工作日为发布时间的保守代理。Yahoo 拆分调整依赖来源单位一致性。
7. 原论文的连续时间动态、Heston/GBM 校准、欧拉路径模拟、神经网络和解析权重对照未复现。实现也省略借贷、做空、USO/OVX 和交易摩擦在效用目标中的内生优化。 [原论文](https://arxiv.org/abs/2411.09899) [作者补充实现](https://github.com/mpokojovy/StochVolPortfolioML)


## 审查说明

进入仓库前的审查为作者（Codex）自审，不是独立第三方审查。审查记录见 REVIEW_codex_self.md。
