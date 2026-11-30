# 939 分块对角特质协方差

## 研究思路

共同因子解释跨资产的联动。扣除这些因子后，部分资产仍可能因共同的行业、地区或久期风险而相关。本策略每月从日收益估计共同因子，将残差按相关性分组，保留每组内的协方差并做收缩，再用合成的协方差配置多资产最小方差组合。目标权重只做多、合计为 100%，单只 ETF 上限为 15%。

## 论文

Lucija Žignić、Stjepan Begušić、Zvonko Kostanjčar（2024），*Block-diagonal idiosyncratic covariance estimation in high-dimensional factor models for financial time series*。预印本采用 arXiv.org 永久非独占许可。 [论文](https://arxiv.org/abs/2407.03781) · [全文](https://arxiv.org/html/2407.03781)

论文实证使用 1995 年 1 月至 2017 年 1 月的美国个股日收益，每期按市值选取 300 或 1,000 只股票，要求股票具备训练期及检验期的市值和收益数据，并用 SIC 分类作为对照。用最近 252 个日收益估计协方差，评估其后 22 日的组合波动。论文逐窗口使用 Bai–Ng IC1 定阶，收缩共同因子的特征值，比较层次聚类（CSH）、相关距离 k-means（CSK）和行业分组（CSI），并用窗口内交叉验证选择聚类截断。 [论文第 3–5 节](https://arxiv.org/html/2407.03781#S3)

本实现沿用 252 个日收益的窗口、PCA 共同成分、CSH 的残差乘积方差所标准化的距离、平均连接层次聚类及分块收缩，再求最小方差权重。固定四个主成分（论文历史实证中估计阶数的中位数），使用未收缩的 PCA 特征值。默认在距离 1.0 截断聚类树，即以论文的单对残差阈值为距离单位固定剪树位置。组内用 scikit-learn 的 Ledoit–Wolf 等方差单位阵目标，论文使用保留各资产方差的常相关目标。按自然月调仓，加入多头、分散度和交易摩擦约束。 [论文第 3 节](https://arxiv.org/html/2407.03781#S3)

## 开源同类实现

未找到原论文的公开复现代码（none found）。检索了 arXiv、出版社、作者实验室页面、GitHub、PyPI 以及 QuantConnect / Quantopian 风格教程和笔记本。检索词包括 `2407.03781 Žignić Begušić code`、`10.1016/j.jocs.2024.102348 software data`、`Zignic clustering shrinkage CSH CSK replication`、`POET PCA residual covariance` 和 `PCA residual covariance shrinkage hierarchical portfolio`。

- Fan、Liao、Mincheva 的 POET R 包（GPL-2）。阅读了去均值、PCA 及残差乘积估算阈值的实现。POET 对残差矩阵元素逐对阈值化。本实现用平均连接形成完整分块，组间残差协方差归零，组内分开收缩。仅参考思路，独立编写。 [源码](https://raw.githubusercontent.com/cran/POET/master/R/zPOET.R) · [许可](https://raw.githubusercontent.com/cran/POET/master/DESCRIPTION)
- PyPortfolioOpt（MIT）。阅读了 `CovarianceShrinkage` 的等方差和常相关目标，以及其调用 scikit-learn 的方式。本实现直接调用 scikit-learn，对每个残差块独立估计收缩量，保留单元素块的样本方差。仅参考思路，独立编写。 [源码](https://github.com/PyPortfolio/PyPortfolioOpt/blob/main/pypfopt/risk_models.py) · [许可](https://github.com/PyPortfolio/PyPortfolioOpt/blob/main/LICENSE) · [PyPI](https://pypi.org/project/pyportfolioopt/)
- scikit-learn（BSD-3-Clause）提供直接调用的 Ledoit–Wolf 函数。 [API](https://scikit-learn.org/stable/modules/generated/sklearn.covariance.ledoit_wolf.html) · [许可](https://github.com/scikit-learn/scikit-learn/blob/main/COPYING)

## 数据和回测

- 通过 yfinance（Apache-2.0）抓取 Yahoo Finance 免费日线，资产池为 30 只美国上市 ETF，覆盖行业股票、国际股票、国债、信用债、市政债、贵金属、商品及 REIT。BIL 用于计算超额夏普。网络文件、未变换的 yfinance 表格 CSV 及抓取时间均在本地 `data_cache/` 处理。 [Yahoo Finance](https://finance.yahoo.com/) · [yfinance](https://pypi.org/project/yfinance/) · [许可](https://github.com/ranaroussi/yfinance/blob/main/LICENSE.txt)
- 行情从 2010-01-01 开始下载作为预热。计分从 2012-01-03 到 2025-12-31，样本内截至 2018-12-31，样本外从 2019-01-02 起。样本外承接样本内末尾已形成的头寸和现金。
- Yahoo 的 `auto_adjust=False` 开盘价和收盘价使用拆股调整口径。以分红和资本利得分配显式构造收盘至收盘总收益，除息日收盘入账到前一日仓位的现金。成交数量依据执行日开盘价、此前现金和开盘组合市值计算。 [Yahoo Finance 历史行情字段](https://finance.yahoo.com/quote/XLF/history/)
- 每月首个交易日开盘换仓，信号使用前一交易日收盘及更早的 252 个日收益，默认滞后一个交易日。模拟先卖后买，同一开盘使用卖出所得，费用和滑点按成交额每侧分别扣 5 和 5 个基点，购买金额受可用现金约束。
- 基准为同一资产池的月度等权组合，使用同一执行方式和摩擦。换手率为买卖双边成交额占调仓前开盘市值的日均值乘以 252。每只发生有量成交的 ETF 计一笔。超额夏普为日收益减同期 BIL 日总收益后计算的年化夏普。期末按收盘价值计分。

在本目录运行：

```bash
/workspace/investment-system/strategies/.venv/bin/python strategy.py
```

## 稳健性和前视自查

- `PARAM_COMBOS_TRIED: 6`。默认组合和五个样本内对照。单独将四个主成分改为三个或五个，单独将聚类距离阈值改为 0.8 或 1.2，另以残差全对角协方差作消融。每种对照只运行样本内，官方参数预先写入配置。
- 信号滞后。每个估计窗口截止于信号日收盘，成交日在其后，开盘价决定成交数量，收盘价用于随后计价。
- 数据可用时点。信号只使用日行情和当期公司行动，无财报或宏观发布序列。除息日分配按当日已公开处理，收盘后才计入模拟现金。
- 拆股与复权。Yahoo 的拆股调整价格和每份分配金额使用一致的单位，拆股动作保留供查阅。单只资产的价格与每份分配统一缩放时，收益率和以开盘市值计量的成交金额保持不变。
- IS/OOS 隔离。五个对照在样本内截止日停止。样本外的协方差按月用当时已经形成的窗口重估，目标权重规则和配置参数固定。

## 已知缺陷与局限

- 无独立非作者审查
- 固定使用今天仍有历史记录的 ETF，资产池为事后选取，存在存续偏差、品类选择偏差和重叠敞口。样本切分是回顾性设定。
- 论文的动态大市值股池、SIC 对照、Bai–Ng 定阶、共同因子特征值收缩、CSH 窗口内交叉验证、CSK、常相关收缩和模拟试验未复现。原文还使用了检验期数据完整性来筛选个股。本研究的 30 只 ETF 与高维个股样本有很大差别。 [论文第 3–5 节](https://arxiv.org/html/2407.03781#S3)
- 开盘单价成交、碎份额、卖出资金立即可用、除息日即计现金及固定线性交易摩擦均为简化。未模拟实际派息和结算日、逐笔成交、数量限制、价差扩张、冲击、税费或闲置现金利息。
- Yahoo 可能修订早期报价或公司行动。下载快照没有历史版本；除息现金分配的时点和拆股调整来自供应方，特殊分配的处理亦可能与供应方的复权收盘序列有差异。
- 市场压力下，组间残差可能大幅联动，历史协方差也可能快速失效。组合可能集中于相似的利率风险，单资产权重上限只能约束单只 ETF。


## 审查说明

进入仓库前的审查为作者（Codex）自审，不是独立第三方审查。审查记录见 REVIEW_codex_self.md。
