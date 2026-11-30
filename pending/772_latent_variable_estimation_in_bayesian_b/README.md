# 772 共享潜变量 Black–Litterman 行业 ETF 配置

已回测，待 Gatekeeper 审查。仅供研究。

## 论文与策略

*Latent Variable Estimation in Bayesian Black-Litterman Models*，Thomas Y.L. Lin、Jerry Yao-Chieh Hu、Paul W. Chiou、Peter Lin，2025。[arXiv 原文](https://arxiv.org/abs/2505.02185) · [论文全文](https://arxiv.org/pdf/2505.02185) · [ICML 论文集](https://proceedings.mlr.press/v267/lin25g.html)

论文把传统 Black–Litterman 的观点与观点误差建模为潜变量。共享潜变量模型（SLP-BL）把资产特征和收益关联到同一个未知收益均值，得到高斯后验均值和预测协方差。论文还提出特征影响观点模型（FIV-BL），适用于宏观等外部特征，涉及额外的协方差先验和混合分布。第 4 节回测采用 SLP-BL，以历史均值为先验，使用九项价格和成交量指标，并测试 50、80、100、120、150 个交易日的估计窗口。实证样本是 2004-04-13 至 2024-02-22 的 11 只行业 ETF，以及 1994-01-05 至 2024-02-22 曾属于道琼斯工业平均指数的 41 只股票。两组资产池均随纳入日期变动。论文的实证部分采用月度多头最大夏普配置，着重检验统计估计和换手，未给出逐笔成交、费用或用于挑选参数的独立样本内规程。[论文第 3–4 节及附录 A、F](https://arxiv.org/html/2505.02185v1)

本实现沿用 SLP-BL 定理 3.2 和推论 3.2.1。默认从最近 100 个已完成的日收益估计历史均值和协方差，协方差向对角线收缩 10%，先验均值的协方差为风险协方差乘以 0.05。用 20 日与 60 日总收益、相对 20 日均线偏离、20 日总收益波动率、14 日 RSI 作为各行业的特征。对每日特征做窗口内标准化，并与下一次可成交开盘至随后一个开盘的总收益配对。先以逐资产岭回归和论文附录的带宽规则估计对角特征误差方差，加上样本均值的方差作为下限项，再用带岭惩罚的跨资产广义最小二乘拟合条件均值。以先验和特征误差的精度合并两个均值估计。预测协方差包含日收益风险和后验均值不确定性。

每月以同一组预测矩求完全投资、只做多的最大夏普目标，沿用论文附录 F 的零利率优化口径。若所有预测均值非正，最大夏普解取预测夏普最高的单只 ETF。保留行业 ETF 实验及闭式高斯更新，简化为五项仅依赖价格和分派的特征，使用同单位且可执行时点对齐的收益标签，并明确区分权重估计、开盘成交和收盘估值。100 日、五项特征、收缩、岭惩罚和先验系数为预先指定的研究设定。[论文算法与参数指南](https://arxiv.org/pdf/2505.02185)

## 开源同类实现

用论文全名及 `2505.02185 GitHub code replication` 查找作者和独立复现包，用 `PyPortfolioOpt Black Litterman PyPI cookbook` 查找教程和发行包，并用 `QuantConnect LEAN Black Litterman`、`Quantopian Zipline Black Litterman notebook` 查找回测框架示例。找到了论文集链接的作者代码，未找到该论文的独立复现包。以下实现用于对照方法，策略源码独立编写。

- **论文配套代码。** 阅读 `config_spdr.yaml`、`dataio/yf_cache.py`、`models/black_litterman.py` 和 `strategies/execute.py`，了解 ETF 分期纳入、公开行情缓存、特征误差投影和月度滚动流程。公开仓库没有列出许可证。作者仓库以线性 SVR 拟合价格水平，使用特征窗口均值和回填，并以预测协方差更新均值；这里采用过去特征与完成后收益的配对、当期特征和论文所定义的后验均值协方差。优化和逐笔成交模拟由本实现完成。[PMLR 软件入口](https://proceedings.mlr.press/v267/lin25g.html) · [作者仓库](https://github.com/thermau5/Latent_Variable_Estimation_Black_Litterman_Model_2025)
- **PyPortfolioOpt（MIT）。** 阅读 `bl_returns`、`bl_cov` 和教程，比较均值不确定性与预测协方差的区别，以及用线性方程实现高斯更新的方式。教程使用市值先验与外部观点，本实现用滚动历史均值、ETF 特征和回归误差估计。[源码](https://github.com/PyPortfolio/PyPortfolioOpt/blob/main/pypfopt/black_litterman.py) · [教程笔记本](https://github.com/PyPortfolio/PyPortfolioOpt/blob/main/cookbook/4-Black-Litterman-Allocation.ipynb) · [PyPI](https://pypi.org/project/pyportfolioopt/) · [许可证](https://github.com/PyPortfolio/PyPortfolioOpt/blob/main/LICENSE)
- **QuantConnect LEAN（Apache-2.0）。** 对照该框架如何把外部 Alpha 模型生成的观点映射到资产，并在组合构建阶段应用经典 BL。这里直接估计资产特征似然，并用独立的次日开盘成交模拟。[源码与许可证声明](https://github.com/QuantConnect/Lean/blob/master/Algorithm.Framework/Portfolio/BlackLittermanOptimizationPortfolioConstructionModel.py)

## 数据、样本与成交

- yfinance 下载 Yahoo Finance 免费日线。预热始于 2003-01-02，样本内为 2004-05-03 至 2015-12-31，样本外为 2016-01-04 至 2024-02-22。样本从论文 ETF 实验起点之后的第一个月初开盘开始，样本外承接样本内末日的头寸和分派应收款。此处样本外是固定参数的历史时间切分，整个区间早于论文发布。缓存位于 `./data_cache/`，各行情文件保存下载时间。程序对照 SPY 日线检查上市后的 ETF 日期完整性。[yfinance 日线接口](https://ranaroussi.github.io/yfinance/reference/yfinance.price_history.html)
- 资产池为九只早期上市的 Sector SPDR，加上 2015-10-08 开始交易的 XLRE 和 2018-06-19 开始交易的 XLC。新基金获得完整的指标与回归窗口后才可进入目标组合。行业 ETF 代替个股成分回溯，避免把当今指数成分用于过去。样本集中在事后选定且存续至截点的产品系列，仍存在基金层面的选择和幸存者偏差。行业定义和成分也会随时间变化。[论文附录 F.3](https://arxiv.org/html/2505.02185v1) · [基金系列说明](https://www.sectorspdrs.com/api/documents/by-fullname/General%20Documents/2025%20Investing%20With%20Sector%20SPDRs)
- 每月首个交易日开盘成交，目标在前一交易日收盘后冻结。根据当日开盘价、开盘时已有头寸和可动用现金计算分数份额成交量。买卖各按成交金额计 5 bps 费用，另按开盘价施加 5 bps 方向性滑点。模型先用卖出所得，再在可支付范围内买入。开盘前的隔夜损益归原头寸，开盘后的损益归新头寸。
- 使用 `auto_adjust=False` 的拆股调整口径开盘及收盘价。特征及回归标签计入相应区间末日每份现金分派。成交模拟把除息日的分派归给开盘前已有份额，按 30 个自然日后首个交易日转为可用现金，并在等待期间计入组合估值。该期限是缺少历史实际支付日时的模拟假设。对 2016-09-19 XLF 派发 XLRE 的实物分派，采用 Yahoo 的拆股式连续价格近似。成交用开盘报价定量，收盘价用于估值。空闲现金不计息。[Yahoo 调整说明](https://help.yahoo.com/kb/SLN28256.html) · [XLF 实物分派公告](https://www.sec.gov/Archives/edgar/data/1064641/000119312516719418/R2.htm)
- 基准为 SPY，用同样的开盘和成本规则建仓，每月把已到账分派再投资。超额夏普使用上一日或更早的最近 `^IRX` 收盘折价率，按 91 日票据、360 日基准和相邻交易日间隔换算日度短票收益。此参考只参与绩效度量。年化按 252 个交易日，双边换手以每笔开盘名义金额之和除以成交前可动用组合价值，再取日均并年化。成交笔数按实际发生经济金额变动的单标的开盘成交计数。各段回撤以该段期初价值为起点。[Yahoo Finance 的短票序列](https://finance.yahoo.com/quote/%5EIRX/) · [美国财政部票据计价规则](https://treasurydirect.gov/marketable-securities/understanding-pricing/)

## 稳健性与前视偏差自查

`PARAM_COMBOS_TRIED: 6`。默认规格加五个仅运行样本内的变体，分别将回归窗口改为 80 日、120 日，将先验协方差系数改为 0.025、0.10，以及将费用和滑点同时翻倍。变体逐一与默认规格对照，结果见 `ROBUSTNESS`。样本外与 `RESULTS_JSON` 始终采用配置文件中的默认规格。

- **信号时滞与数据可用时间。** 逐次核对信号日与开盘成交日相隔设定的交易日数。训练切片最后一个收益标签结束于信号日开盘，信号特征使用截至该日收盘的行情及分派。用历史某次开盘成交日的收盘价和分派做扰动，核对目标权重和开盘成交后的数量。利率仅使用更早日期的报价，模型没有财报或宏观发布数据。
- **拆股与分派。** 检查报价在记录的拆股日是否仍有对应的机械跳变。把一个 ETF 的开盘、收盘和分派同时缩放，复算信号和组合日收益，核对对计价单位的敏感性。逐次核对成交预算及非负现金。
- **样本内外分离。** 截断至样本内结束日独立执行，核对默认规格的信号、权重及日度结果与完整回测中的样本内前缀一致。样本外按逐月时序更新模型，未使用样本外结果选参数。

## 风险

短窗口收益和误差方差估计易受市场状态影响，相关性和条件预测关系可能失效。最大夏普目标没有行业权重上限，权益风险和单一行业集中度可能较高。高斯分布近似无法描述尾部风险。模型以日收益估计月度调仓权重，预测优势可能在持有期内衰减。报价、公司行动及交易日来自同一供应商，历史订正、漏报与共同缺日仍可能影响结果。固定费用、滑点和分派转款期限不反映逐日流动性、市场冲击或实付日。

## 运行

在本目录运行以下命令。输出最后一行为 `RESULTS_JSON`。

```bash
/workspace/investment-system/strategies/.venv/bin/python strategy.py
```


## 审查说明

进入仓库前的审查为作者（Codex）自审，不是独立第三方审查。审查记录见 REVIEW_codex_self.md。
