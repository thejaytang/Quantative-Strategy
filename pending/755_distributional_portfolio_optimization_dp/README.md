# 755 · 分布鲁棒均值–方差配置

研究状态为已回测，待审查。

## 论文与策略

*Distributional Portfolio Optimization (DPO): A Unified Framework for Distributions over Weights, Returns, and Parameters*  
Miquel Noguer i Alonso，2026。 [论文](https://arxiv.org/abs/2605.30464)

论文用联合概率结构描述权重、未来收益和参数的不确定性。第 6 节给出 Wasserstein 分布鲁棒优化，第 10.2 节用后验可信集校准半径。第 11.1 节用 1996 年 1 月至 2024 年 12 月的 25 只道指股票做月度再平衡，每次估计用 60 个月历史。论文的实证使用高斯–正态逆 Wishart 后验，部分对照在最近 24 个月验证窗里校准半径，费用按被动漂移后的换手事后扣减。样本依赖全期可用的成分股。论文的校准结论主要来自第 11.6 节的受控模拟，等权和协方差收缩在其股票实验中是有竞争力的基准。 [论文全文，第 6、10.2、11.1、11.6 和 12 节](https://arxiv.org/html/2605.30464v1)

每月用最近 252 个交易日总收益估计日均值 $\mu$ 和 Ledoit–Wolf 收缩协方差 $\Sigma$。在高斯模型下，固定窗口内估计的协方差，并对均值使用平坦先验，得到均值的条件后验 $N(\mu,\Sigma/n)$。共享协方差的两个高斯分布之间，欧氏地面距离下的 $W_2$ 等于均值差的欧氏范数。每个窗口用固定种子的 Sobol 准随机点近似该距离的 95% 后验分位数，乘以配置的半径倍率。正式规格的倍率为 1，风险厌恶系数为 5。

在非负且总和为 1 的权重上，最小化半径 $\varepsilon$ 的 $W_2$ 球内最坏的负均值加方差损失。对固定权重 $w$，可达的均值与标准差扰动受半径 $\varepsilon\lVert w\rVert_2$ 的圆盘约束。沿 $w$ 方向平移并缩放投影即可达到用于最坏损失的圆盘边界，因此均值下降与标准差上升共享运输预算。程序用一维求根得到最坏扰动，再用 SciPy SLSQP 求权重。这个日频均值–方差实现沿用论文的后验校准思想，将论文的 $W_1$ 线性损失、CVaR 和联合均值–协方差后验简化为上述 $W_2$ 目标和条件均值后验。研究范围为滚动单期配置。 [论文第 6.2、10.2 节](https://arxiv.org/html/2605.30464v1) [Wasserstein 均值–方差研究](https://arxiv.org/abs/1802.04885)

## 开源同类实现

- **skfolio（BSD-3-Clause）**。阅读了 `DistributionallyRobustCVaR` 的源码与教程。它围绕训练样本的经验分布构造 Wasserstein 球，对半径做敏感性比较，并设有等权对照。本实现采用共享运输预算的均值–方差损失和逐窗后验半径，按月走步并只在样本内评估半径变体。 [GitHub](https://github.com/skfolio/skfolio) [源码](https://github.com/skfolio/skfolio/blob/main/src/skfolio/optimization/convex/_distributionally_robust.py) [教程](https://skfolio.org/auto_examples/distributionally_robust_cvar/plot_1_distributionally_robust_cvar.html) [PyPI](https://pypi.org/project/skfolio/)
- **Robust-portfolio-selection（未见许可证）**。阅读了 Blanchet、Chen 和 Zhou 方法的第三方复现笔记本，参考了运输预算与权重范数的关系。该笔记本采用目标收益约束、滚动月收益和第三方行情文件。本实现独立推导共享预算的效用目标，以历史道指快照固定股票池，逐日模拟开盘成交。 [GitHub](https://github.com/naderatrchin/Robust-portfolio-selection)
- **QuantConnect Research**。查看了基础均值–方差笔记本，它在估计窗上构建有效前沿并求最大夏普。本实现使用后验半径的最坏情形效用及逐月执行。 [QuantConnect 笔记本](https://github.com/QuantConnect/Research/blob/master/Analysis/03%20Mean-Variance%20Portfolio%20Optimization%20.ipynb)
- 论文作者公开复现包和直接对应的 QuantConnect／Quantopian 实现为 `none found`。查阅了 arXiv 源文件清单和作者公开 GitHub 仓库列表，并搜索了 `"2605.30464" "github" portfolio`、`"pit_backtest.py" "Noguer"`、`"experiment5_calibration.py" DPO`、`Wasserstein robust portfolio mean variance Python QuantConnect Quantopian PyPI`。以上资料仅作方法参考，代码独立编写。 [arXiv 源文件](https://arxiv.org/src/2605.30464v1) [作者公开仓库](https://github.com/MiquelNoguerAlonso?tab=repositories)

## 数据与执行

- **股票池与存续偏差**。按 DIA 年报截至 2020-10-31 的普通股持仓市值排序，取前 25 只并固定至样本结束。由于报告中的各股持有份额相同，这一排序对应报告时点的价格权重。该报告于 2020-12-18 公开，早于首次信号。模型没有用评估期内的数据完整性或存续情况来选择股票。固定名单仍有初始指数筛选和价格权重偏差，无法代表随时间更换股票的道指成分股。回测要求整个固定池有报价，出现缺价时停止，未建模退市补偿。 [DIA 年报](https://www.sec.gov/Archives/edgar/data/1041130/000119312520321524/d41971dn30d.htm) [申报时间](https://www.sec.gov/Archives/edgar/data/1041130/000119312520321524/0001193125-20-321524.txt)
- **价格来源与样本**。行情全部由 `yfinance` 从 Yahoo Finance 取得并缓存于 `./data_cache/`，输出保留缓存的原始 UTC 取数时间。预热从 2019-10-01 开始，评估从 2021-01-04 至 2025-12-31。样本内至 2023-12-29，样本外从 2024-01-02 开始，分界时延续已有份额和现金。基准为同一股票池、同一执行口径的月度等权组合。同期 BIL 日总收益仅用于计算超额夏普比率。 [yfinance 日线说明](https://ranaroussi.github.io/yfinance/reference/api/yfinance.download.html)
- **信号与成交**。每月最后一个交易日收盘后生成权重，默认滞后 1 个交易日，在下月首个交易日开盘定量并模拟成交。以开盘价格估值，并联合求解交易后的投资金额和费用。旧仓位承担隔夜价格变动，新仓位从成交后的开盘开始计收益。现金及费用约束禁止融资。成本和滑点各为 5 个基点，按实际买卖金额双边计提，包含首笔建仓。换手为实际双边成交额相对开盘成交前组合价值的年化比例。交易笔数按标的计，变动须大于成交前价值的 $10^{-8}$。年化按每年 252 个交易日计算。
- **复权口径**。使用 `auto_adjust=False` 的 Yahoo 拆股调整后开盘和收盘价。每股现金分配在除息日开盘前归旧仓位，作为模拟现金结算。信号的日总收益以当日收盘价加分配额除以前收盘价再减一。样本内的分拆沿用 Yahoo 已经折入价序列的分拆系数，并随同拆股统一份额单位。 [Yahoo 复权说明](https://help.yahoo.com/kb/SLN28256.html)

## 稳健性与前视自查

`PARAM_COMBOS_TRIED: 7` 包含正式规格和六组单项变体。将窗口改至 231 或 273 个交易日，将半径倍率改至 0.75、1.25 或 0，另将成本提高至 15 个基点并维持 5 个基点滑点。零半径是同估计窗和收缩协方差下的普通均值–方差对照。六组变体只在样本内运行。正式 `RESULTS_JSON` 始终用配置的默认规格。

- **信号滞后**。每次估计只读取截至信号日收盘的数据，成交份额由后续交易日开盘价决定。扰动样本外首个成交日及之后的收盘价，核对首笔样本外成交份额和整个样本内结果一致。
- **数据可用时点**。股票池取自首个信号前公开的文件。开盘时可见的报价用于定量，除息金额按当日生效信息计入。收盘价收盘后才进入估计窗。模型没有依赖财报或宏观数据发布时点的信号。
- **拆股和分拆**。检查了缓存中的拆股和分拆事件、事件前后价格连续性，以及对单个标的统一改写份额单位时的收益不变性。日线日期与 NYSE 日历核对，包含临时休市。 [2019–2021 日历](https://ir.theice.com/files/doc_news/archive/15638cee-2935-4422-bcb4-a3733587eb8b.pdf) [2022–2024 日历](https://ir.theice.com/press/news-details/2021/NYSE-Group-Announces-2022-2023-and-2024-Holiday-and-Early-Closings-Calendar/default.aspx) [2024–2026 日历](https://ir.theice.com/press/news-details/2023/NYSE-Group-Announces-2024-2025-and-2026-Holiday-and-Early-Closings-Calendar/default.aspx) [2025-01-09 临时休市](https://ir.theice.com/press/news-details/2024/The-New-York-Stock-Exchange-Will-Close-Markets-on-January-9-to-Honor-the-Passing-of-Former-President-Jimmy-Carter-on-National-Day-of-Mourning/default.aspx)
- **样本内外**。将行情截断到样本内末日时，正式规格的样本内逐日结果一致。正式规格在样本外只作滚动估计。本次样本外为历史留出，区间早于论文的发表日。

## 风险与运行

条件可信半径依赖高斯与固定协方差假设，无法量化真实收益分布落入球内的频率。厚尾、序列相关、市场状态转换和股价权重集中都可能削弱分散效果。开盘成交使用可分割份额和固定滑点，未模拟市场冲击、排队及税务。除息日即刻计入现金忽略实际支付时差。行情及分拆系数来自事后下载的供应商快照，可能被修订。

在本目录运行

```bash
/workspace/investment-system/strategies/.venv/bin/python strategy.py
```


## 审查说明

进入仓库前的审查为作者（Codex）自审，不是独立第三方审查。审查记录见 REVIEW_codex_self.md。
