# 920 Precision versus Shrinkage

研究用途。以美国行业 ETF 为例，比较稀疏精度矩阵与线性收缩协方差能否降低同一资产池的组合波动。主策略用 Graphical Lasso 直接估计条件相关结构，再将精度矩阵换回原收益尺度并求解仅做多、权重合计为一的全局最小方差组合。基准用 Ledoit–Wolf 估计协方差，沿用相同的目标函数、资产池、调仓时点和摩擦假设。

## 论文与移植

Precision versus Shrinkage: A Comparative Analysis of Covariance Estimation Methods for Portfolio Allocation，Sumanjay Dutta, Shashi Jain，2023，CC BY 4.0。[论文原文](https://arxiv.org/abs/2305.11298)

原文使用 2015 年 1 月至 2022 年 12 月 Nifty 500 成分股的日线和盘中数据，比较日、周、月预测期限。日频实验以 150 天估计精度矩阵，并用次日盘中收益计算组合方差。其 CV1 准则选择使验证折组合方差最低的惩罚强度，论文另行比较了最小化节点条件方差的 CV2，并用 MCS 和 SPA 检验估计器的预测能力。

本策略沿用日频 150 个观测值、精度矩阵估计和以验证折组合方差选参的思路。将随机五折和连续参数搜索改为按时间顺序排列的五个 21 交易日验证块和有限网格。每一折以紧邻验证块的前 150 个交易日估计权重，以原收益尺度计算验证损失。`config.yaml` 固定网格，五折均在回测样本开始前，入选的惩罚强度贯穿 IS 和 OOS。评估期内在每月首个交易日用截至当日收盘的 150 个日对数总收益更新矩阵。组合使用非负权重，对照组使用缩向等方差对角目标的 Ledoit–Wolf 线性收缩。

## 开源同类实现

- 作者公开的 R 脚本未声明代码许可证。阅读后采用论文所述的验证折组合方差准则。公开的 `cv1` 片段在训练折上计算方差，同时引用仓库未附的 `niftyreturns.csv`。本实现使用时间靠后的验证折，逐折以训练数据标准化并还原资产收益尺度。未复制该仓库代码或使用其数据。[作者仓库](https://github.com/sumanjaydutta/Gaussian-Graphical-Models_Codes) · [交叉验证脚本](https://raw.githubusercontent.com/sumanjaydutta/Gaussian-Graphical-Models_Codes/main/newcrossval_daily.r)
- scikit-learn 的稀疏逆协方差示例采用标准化和 Ledoit–Wolf 对照，以似然交叉验证设定 Graphical Lasso 惩罚。本实现调用库的 `LedoitWolf`，对 Graphical Lasso 则自行求解，并按后续验证折的组合方差选参。库和示例源码采用 BSD 3-Clause。[估计器示例](https://scikit-learn.org/stable/auto_examples/covariance/plot_sparse_cov.html)
- Boyd 等人的 ADMM 论文第 6.5 节提供精度矩阵的特征值更新式。配套的 MATLAB `covsel` 示例未声明代码许可证，论文由出版社保留版权。本实现依据公式独立编写，保持精度矩阵对角线不受惩罚，检验原始和对偶残差以及返回矩阵的正定性。[ADMM 论文](https://stanford.edu/~boyd/papers/pdf/admm_distr_stats.pdf) · [MATLAB 示例](https://web.stanford.edu/~boyd/papers/admm/covsel/covsel.html)
- skfolio 的 BSD 3-Clause 示例使用 `WalkForward` 做时间有序的验证。本实现采用相同的时间顺序约束，独立实现开盘成交和现金约束，未引入 skfolio 或其示例数据。[项目仓库](https://github.com/skfolio/skfolio) · [模型选择示例](https://skfolio.org/user_guide/model_selection.html)

## 数据与成交

- 通过 yfinance 获取 Yahoo Finance 免费公开日线和公司行动。资产池固定为原有的九只美国标普行业 ETF：XLB、XLE、XLF、XLI、XLK、XLP、XLU、XLV、XLY。BIL 的日总收益仅用于超额夏普，剩余现金按零利息模拟。[Yahoo Finance](https://finance.yahoo.com/)
- 从 2008 年 1 月起下载数据用于预热与校准。正式 IS 为 2010 年 1 月 4 日至 2017 年 12 月 29 日，OOS 为 2018 年 1 月 2 日至 2025 年 12 月 31 日。OOS 延续 IS 最后的组合状态。单一开盘买入或卖出按标的计一次模拟成交，换手为双边成交额除以调仓前开盘组合价值，再按每年 252 个交易日年化。
- 使用 Yahoo 已按拆分调整的开盘价和收盘价（`auto_adjust=False`），按除息日开盘将分配计入隔夜旧仓位，并假设开盘再投资。成交规模由开盘组合价值和开盘时可用现金决定。每笔买卖收取 2 bps 成本和 3 bps 滑点，先卖后买，买入额按可用现金缩减。
- 下载与缓存位于独立的数据读取函数，`./data_cache/` 中的 CSV 是 yfinance 返回表格未经字段筛选的序列化，首行保留实际抓取时间。重复运行读取相同快照。

在本目录运行 `/workspace/investment-system/strategies/.venv/bin/python strategy.py`。

## 稳健性与参数试验

`PARAM_COMBOS_TRIED: 9`。五个样本开始前的 Graphical Lasso 网格点包含最终正式规格，另有两个邻近惩罚强度（正式值乘以 0.65 和 1.50）、一个将成本和滑点同时翻倍的情景，以及一个 Ledoit–Wolf 基准。三个敏感性情景只用 IS。正式结果始终按 `config.yaml` 的校准和成交规则生成。

## 前视自查

- **信号滞后**。每月首个交易日收盘后拟合，下一交易日开盘模拟成交。在开盘成交额算完之后才使用当日收盘价计算日内收益。
- **可得时间**。仅使用美国 ETF 已结束的日线形成信号。分配按已公布的除息生效日归属于隔夜旧仓位。BIL 只用于事后绩效比较。
- **拆分与分配**。历史开收盘价沿用 Yahoo 拆分尺度，收益和成交以价格比及金额表述。同比例缩放价格和每份分配会抵消。分配仅在除息日进入估值，计算开盘成交时无需当日收盘价或 Yahoo 的 `Adj Close`。
- **IS/OOS 分隔**。校准截至 2009 年末，稳健性输入在 OOS 边界截断，固定规格逐月滚动更新。脚本逐日比对仅使用 IS 数据产生的正式规格结果和完整回测的 IS 前缀。

## 已知缺陷与局限

- 无独立非作者审查
- 固定资产池事后设定。九只基金在样本前已成立并持续存续，存在幸存者和选择偏差。样本未包含后来独立设立的房地产和通信服务行业 ETF，历史行业重分类也会改变基金暴露。
- IS/OOS 分界是回顾性设定。两个区间来自同一美国市场历史，无法提供前瞻性检验。行情快照缺少逐时可得的历史版本，价格、分配记录及拆分调整仍可能被供应商更正。
- 开盘模型使用单一价格、可分割头寸和固定摩擦，假设卖出所得即时可用、除息收益在开盘完整再投资。未刻画付款日、税费、买卖价差和市场冲击随规模变化、流动性限制或真实成交率。BIL 有自身费用、波动和跟踪误差。
- 九维行业 ETF 远低于论文的高维个股设定，仅做多约束会改变估计器的相对排序。未复现盘中数据、日与周调仓、50 个月收益估计、Nifty 500 样本、其他精度和协方差方法、CV2、合成网络与估计误差实验、MCS 或 SPA 检验。
- 共同市场因子和行业轮动可能破坏局部平稳与稀疏假设。最低波动配置可能集中在少数行业，遇到相关性突变、跳空和极端行情仍会回撤。单次早期校准可能对市场状态敏感，样本比较不足以证明估计器的统计优势。


## 审查说明

进入仓库前的审查为作者（Codex）自审，不是独立第三方审查。审查记录见 REVIEW_codex_self.md。
