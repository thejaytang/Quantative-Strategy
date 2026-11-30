# 598 · 主成分误差约束下的行业 ETF 配置

研究用途。已回测，待 Gatekeeper 审查。

## 论文与策略思路

**Principal component error in high-dimensional factor models**  
Alex Bernstein, Lisa R. Goldberg, Nicholas Gunther, Alec N. Kercheval, Tian Lan, Yian Lin, Dayi Yao  
2026 · [arXiv:2609.20550](https://arxiv.org/abs/2609.20550)

论文以 (Y=BF+Z) 表示收益，将样本主方向的平方正弦误差分为因子子空间外的偏离和子空间内的旋转贡献。在资产数趋于无穷、观测数固定的条件下，Theorem 2 用谱尾特征值均值与该方向样本特征值的比值估计前者。后者依赖潜在因子路径的分布。第 8 节用美国股票风险特征设定三个模拟因子，对照已知的总体方向。实验使用厚尾的 Student-t 收益和 1,000 条路径，其中一个实验固定 63 个观测，将资产数从 100 提高到 50,000。谱尾比值在有限样本下可能低估实际角误差。模拟用于研究误差，组合权重和执行方式由本策略另行定义。 [论文全文](https://arxiv.org/html/2609.20550v3)

1. 在每月首个交易日，取截至上个交易日收盘的 63 个日总收益率，计算横截面资产的样本相关矩阵。默认以最大的三个特征值为候选，对其余可估计谱取均值 `ell`。
2. 只保留超过 `ell × (1 + sqrt(p/(n−1)))²` 的候选方向。这里 `p` 是资产数，`n` 是观测数。这也给候选方向的 `ell / 特征值` 设置了由样本维度比决定的上限。对保留的特征值扣掉 `ell`，重构系统协方差，以对角项补足个体方差，再用样本波动率还原协方差尺度。
3. 用重构矩阵估计组合风险，在满仓、只做多、单只目标权重至多 12% 的约束下，加上相对等权的二次惩罚后最小化风险。惩罚系数为 0.25，方差项用横截面方差中位数归一化。风险预测使用因子暴露和协方差，收益均值只用于窗口内中心化。

63 日和三因子候选数来自论文示例。相关矩阵、有限样本谱边界、对角残差和权重约束是本策略的研究设定。27 只 ETF 的样本用于检验风险配置，理论的固定样本量高维极限及不可观测的空间内旋转误差留在模型假设中。

## 开源同类实现

- 作者的 MIT 复现包。阅读了逐路径谱尾比值 notebook 和模拟模块。该 notebook 在时间域对偶 Gram 矩阵上计算尾部均值，中心化时排除其结构零值，并用模拟真值对照误差。本策略独立实现在资产域的相关谱上剔除结构零维度，用比值约束风险因子。 [代码仓库](https://github.com/alexbstl/factor_lab_pc_concentration_code) · [逐路径 notebook](https://github.com/alexbstl/factor_lab_pc_concentration_code/blob/main/notebooks/ex-3_pathwise_formula31_flplot_mono_sharedB.ipynb)
- skfolio 的 BSD-3-Clause 协方差去噪。参考其在相关矩阵谱上使用 Marchenko–Pastur 上边界，并恢复原波动率尺度的思路。该实现用核密度拟合噪声方差，并将尾部特征值统一为平均值。本策略用论文启发的尾部均值直接定标，截去弱方向并用单资产对角项补足方差。公式和执行逻辑独立实现。 [实现源码](https://github.com/skfolio/skfolio/blob/main/src/skfolio/moments/covariance/_denoise_covariance.py) · [教程文档](https://skfolio.org/generated/skfolio.moments.DenoiseCovariance.html) · [PyPI 及许可证](https://pypi.org/project/skfolio/)
- QuantConnect 的相关案例展示了如何把 PCA 用于组合分散。该示例用成分股历史、拓扑聚类和簇等权构建组合。本策略以公开 ETF 日线估计因子协方差，再求解带约束的风险配置。该示例仅用于检索比较。 [QuantConnect 研究示例](https://www.quantconnect.com/research/18987/portfolio-construction-using-topological-data-analysis/p1)

检索词包括论文完整标题和 `2609.20550 GitHub replication`、`skfolio DenoiseCovariance Marchenko Pastur PyPI`、`PCA portfolio QuantConnect Quantopian sector allocation`。作者公开的是论文模拟复现，回测使用独立实现和公开行情。

## 数据、样本与成交

- 标的采用 9 只早期 Select Sector SPDR 和 18 只在 2012 年招股书与 2018 年服务协议附件中都列名的 SPDR S&P 细分行业 ETF。两份名单在策略计量开始前已公开。固定历史池减少用当前成分股回溯的偏差，但只覆盖单一发行人的这批美国股票 ETF，并依赖 Yahoo 保留的基金历史。ETF 成分股会按各基金规则变更，基金也可能重新划分行业或变更指数。 [原始板块基金名单](https://www.sec.gov/Archives/edgar/data/1064641/000095012311101705/b89324a1nvcsr.htm) · [2012 招股书](https://www.sec.gov/Archives/edgar/data/1064642/000119312512437488/d429564d485bpos.htm) · [2018 附件](https://www.sec.gov/Archives/edgar/data/1064642/000119312518241260/d595761dex99hv.htm)
- 唯一行情来源是 yfinance 免费日线与公司行动，下载快照及 UTC 抓取时间保存在 `./data_cache/`。策略使用 Yahoo 的拆分复权开收盘价，关闭自动股息复权和回溯修复，再以除息日开盘价把当日现金分派向前链式再投资。原有头寸在除息日开盘获得这部分总收益，开盘新买入的头寸只承担之后的收益。税费、实际到账延时和分派再投资摩擦属于事件模拟的局限。 [yfinance 行情接口](https://ranaroussi.github.io/yfinance/reference/yfinance.functions.html) · [分派日期说明](https://www.ssga.com/us/en/institutional/resources/documents/etf-dividend-distributions)
- 预热从 2018-08-08 开始。计量区间为 2019-01-02 至 2025-12-31。样本内为 2019-01-02 至 2022-12-30，样本外为 2023-01-03 至 2025-12-31，沿用此前的组合状态。历史分割用于评估滚动模型，样本外区间也早于论文发表。
- 默认使用截至上一交易日收盘的信号，在月首交易日开盘按开盘估值和剩余现金计算模拟成交数量。成交名义额的每一边扣 3 bps 成本和 5 bps 滑点。允许模拟零碎单位，先预留双边摩擦，再按目标权重分配，现金下限为零。调仓后用当日收盘估值。样本末按市值计量。
- 基准是同日开盘、同费率建仓并持有的 SPY。超额夏普以同期 BIL 日总收益为基准，首日对齐为开盘至收盘。换手率为买卖名义额之和除以开盘组合价值，再按交易日年化。成交笔数按有实质变化的标的逐笔计数。

## 前视自查

- **信号滞后**。每个窗口右端为开盘成交日往前推配置的交易日数，默认推一日。开盘定量使用已确定的权重、当日开盘报价和已有持有数量。成交日收盘参与当日收盘估值。
- **数据可用时间**。历史基金名单先于预热。因子只读取已经结束的日线，分派作为除息日生效的已宣告公司行动处理。BIL 只用于事后收益评价。Yahoo 历史快照可能含数据供应商的事后修订。
- **拆分和复权**。拆分已经反映在同一标的的开收盘计价基准中。共同的价格缩放在收益、归一化价格及成交权重中抵消。现金分派的再投资因子逐日向前累乘。
- **样本内外**。默认设定在回测前固定。每次估计只用当时可见的滚动窗口。稳健性函数收到截至样本内末的行情切片。样本外逐日滚动，保留历史窗口和原有头寸。

## 稳健性与风险

`PARAM_COMBOS_TRIED: 7`（默认规格一次，加六个只跑样本内的预设变体）。单独改用 42 日或 84 日窗口、两个或四个候选主成分、未经 PCA 过滤的样本协方差，以及双倍成本与滑点。正式结果来自默认的 63 日和三个候选主成分。

行业 ETF 之间的成分重叠会集中共同风险，相关结构变化可能使前期因子失效。谱阈值在厚尾、相关噪声和有限观测下可能错筛因子，最小方差目标也可能在股市急涨时落后宽基。真实开盘的价差、可成交量和冲击会随标的与日期变化，回测用固定费率近似这些摩擦。

## 运行

在本策略目录运行。首次下载行情，后续复用原始快照。终端依次给出价格处理方式、样本内稳健性、默认规格的 IS/OOS/全区间及基准结果，最后一行为 `RESULTS_JSON`。

```bash
/workspace/investment-system/strategies/.venv/bin/python strategy.py
```


## 审查说明

进入仓库前的审查为作者（Codex）自审，不是独立第三方审查。审查记录见 REVIEW_codex_self.md。
