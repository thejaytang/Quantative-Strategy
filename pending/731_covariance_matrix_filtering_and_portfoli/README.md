# 731_covariance_matrix_filtering_and_portfoli

已回测，待 Gatekeeper 审查。

## 论文与策略

Christian Bongiorno, Damien Challet（2023），*Covariance matrix filtering and portfolio optimisation: the Average Oracle vs Non-Linear Shrinkage and all the variants of DCC-NLS*。[arXiv:2309.17219](https://arxiv.org/abs/2309.17219)

样本协方差中较小的特征值容易受噪声影响，使最小方差组合对个别方向配置过多。Average Oracle（AO）用历史上相邻两段收益的相关结构估计特征值。对每一对窗口，先对前段相关矩阵做特征分解，再把后段相关矩阵投影到前段特征向量上，取投影矩阵的对角线，按前段特征值顺序逐位平均。每月用该平均谱替换最近 240 个交易日相关矩阵的特征值，将重构矩阵对角线归一化后乘回近期各资产波动率，得到组合协方差估计。

论文比较了 AO240、AO1200、DCC-QIS、DCC-QuEST、单因子版本及杠杆、换手约束。主要实验从当日市值前 500 的美股中随机抽取 100 只，按 5 或 20 个交易日再平衡，起始日期抽自 2000–2021 年，另有千股连续回测。论文收取 5 bps 交易成本，并单独考察价格漂移产生的换手。其筛选还要求证券在下一阶段继续上市。作者的分析指出，AO 的优势取决于相关结构变化，底层结构稳定时非线性收缩也可能表现更好。[论文方法与实证](https://arxiv.org/html/2309.17219) · [AO 校准方法](https://arxiv.org/abs/2111.13109)

本回测保留 AO240 的特征值投影。用样本内回测开始前最后 1,512 个交易日校准，逐个配对相邻的 240 日估计窗口和 20 日响应窗口，窗口按 20 日步长取样，随后冻结该谱。标的为固定跨资产 ETF，按日历月调仓，只做多，目标权重之和为 1，单项上限为 25%。目标函数为年化方差加上 0.02 倍的权重变动平方和，权重变动以信号日收盘时实际组合权重为基准。候选条目中的重叠窗口 Ledoit–Wolf 均值作为样本内对照。实证范围缩小为一条连续路径，省略个股市值筛选及 DCC、因子模型和随机化实验。

## 开源同类实现

- Christian Bongiorno 的 Average Oracle Cleaning 校准笔记本。阅读了历史相邻窗口的选取、相关矩阵投影及按特征值位置求均值。公开项目未见明确授权文件，代码独立编写。这里使用固定 ETF 和确定的窗口步长，所有校准窗口均在评估开始前结束。笔记本以整对窗口的数据完整性筛选股票，本回测固定标的并对缺失报价报错。[项目与笔记本](https://gitlab-research.centralesupelec.fr/2019bongiornc/average-oracle-cleaning)
- Olivier Ledoit 的 covShrinkage，MIT 许可。阅读了 `QIS.m` 的谱排序、逆谱平滑及保持迹的重构。它是论文的非线性收缩对照，本回测的主模型采用历史窗口投影，未移植 MATLAB 代码。[GitHub](https://github.com/oledoit/covShrinkage)
- PyPortfolioOpt，MIT 许可。参考了 `risk_models.py` 对 Ledoit–Wolf 常方差目标的封装及年化步骤。样本内对照直接调用 scikit-learn，对三个重叠窗口的协方差取均值，组合约束与主模型一致。[GitHub 源码](https://github.com/PyPortfolio/PyPortfolioOpt/blob/main/pypfopt/risk_models.py) · [PyPI](https://pypi.org/project/pyportfolioopt/)
- Portfolio Optimizer 的公开 AO 教程展示了确定性校准窗口和小型跨资产 ETF 上的应用。这里采用预设日频窗长及本地计算。[教程](https://portfoliooptimizer.io/blog/covariance-matrix-forecasting-average-oracle-method/)
- QuantConnect LEAN 的均值方差优化器示例展示了如何从收益矩阵构造可替换的组合优化器。本项目独立实现月度信号和次日开盘模拟。[LEAN 源码](https://github.com/QuantConnect/Lean/blob/master/Algorithm.Framework/Portfolio/UnconstrainedMeanVariancePortfolioOptimizer.py) · [Apache 2.0 许可](https://github.com/QuantConnect/Lean/blob/master/LICENSE)

## 数据、样本与成交

- 通过 yfinance 下载免费公开 Yahoo Finance 日线。标的包括 SPY、IWM、EFA、EEM、VNQ、IEF、TLT、LQD、TIP、GLD、DBC。BIL 提供同期日总收益作为超额夏普的参照。缓存位于 `data_cache/`，运行时显示实际下载时间。
- 价格历史从 2008-01-01 起请求。评估期为 2016-01-04 至 2025-12-31，样本内最后交易日为 2023-12-29，样本外首个交易日为 2024-01-02，按同一条组合路径连续估值。参数在查看样本外结果前固定，早于论文发表的部分是回溯模拟。
- 月末最后一个交易日收盘后生成目标权重，默认晚 1 个交易日于下月首个交易日开盘模拟成交。原仓位承担从前收盘到当日开盘的变动。成交数量按当日开盘和当时现金计算，先卖后买，买入按可用现金同比缩减。买卖分别以开盘价加减 2 bps 滑点，并按实际成交金额收取 5 bps 成本。使用分数份额，现金收益设为零。
- 日线开盘与收盘均采用 `auto_adjust=True` 的总收益复权口径，包含拆股和分配调整。份额以同一复权口径计量。基准为同一 ETF 池月度等权组合，使用相同的成交延迟、费率及估值规则。普通夏普使用组合净日收益，超额夏普使用扣除同期 BIL 日收益后的序列，两者按 252 个交易日年化。换手为实际买卖开盘名义金额之和除以交易前开盘组合价值，再按 252 个交易日年化。交易笔数按每只 ETF 的每次成交计数。

## 稳健性与前视自查

- `PARAM_COMBOS_TRIED: 5`。正式参数 1 组。对照仅在样本内运行，共 4 组，含 200 与 280 日 AO 回看、重叠窗口 Ledoit–Wolf，以及成本和滑点各翻倍。Ledoit–Wolf 对照在 240 日内使用三个间隔 60 日的 120 日窗口。等权基准无待选参数。正式结果使用预设的 240 日 AO。
- 信号及发布时点。估计和权重锚点只使用信号日及之前的收盘信息。开盘信息只用于模拟成交、确定成交数量及计算成本。BIL 只在日收盘后用于同期绩效计算，无滞后发布的财务或宏观字段。
- 拆股和分配。信号使用相邻收盘价格比，同一日开盘和收盘使用相同复权系数。观察区间结束后发生的分配和拆股若对区间内各价格乘以共同因子，会在价格比及头寸价值中抵消。Yahoo Finance 的历史修订仍可能影响复现。
- 样本隔离。冻结谱校准使用 2009-12-30 至 2015-12-31 已完成的配对窗口。样本外仅更新当时可见的滚动相关矩阵、波动率及漂移权重。稳健性路径在样本内截止，基准与样本外统计均不参与参数选择。

## 风险

固定 ETF 的选择发生于回溯研究，且只包含有长期历史的存续产品，存在基金层面的选择和幸存者偏差。ETF 内部成分由各基金定义，历史收益同时反映基金自身的跟踪误差和费用。跨资产相关性会在通胀、利率和流动性冲击中突变，固定 AO 谱可能失效。不同资产名称也可能共享久期、美元或股市风险。开盘滑点以固定基点近似，实际成交受开盘竞价、价差、规模和市场冲击影响。

## 运行

```bash
/workspace/investment-system/strategies/.venv/bin/python strategy.py
```


## 审查说明

进入仓库前的审查为作者（Codex）自审，不是独立第三方审查。审查记录见 REVIEW_codex_self.md。
