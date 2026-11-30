# 646_ dynamic_factor_models_with_forward_looki

已回测 · 待评审（新策略）

## 来源与思路

Dynamic Factor Models with Forward-Looking Views，Anas Abdelhakmi、Andrew E.B. Lim，2025。[arXiv](https://arxiv.org/abs/2509.11528)

论文第 2–5 节将资产收益和因子写成共享冲击的连续时间模型，将关于未来因子值的带噪观点纳入条件分布。因子与收益的冲击存在相关性时，观点会改变资产的条件收益与风险。论文通过均值回复桥描述条件因子过程，并在跨期效用最优配置里求解对冲需求。[论文全文](https://arxiv.org/html/2509.11528v1)

第 7 节和附录 A 使用 Yahoo Finance 的月频 ETF 数据校准。论文报告的校准区间是 2005 年 1 月至 2019 年 12 月，因子是各 ETF 的过去 12 个月分红收益率。作者以滞后因子回归收益、以 AR(1) 参数校准均值回复过程，并估计资产与因子的联合协方差。论文数值比较以校准模型模拟一年期路径及带噪观点，依赖对观点误差和冲击相关性的设定。[论文第 7 节](https://arxiv.org/html/2509.11528v1#S7) · [附录 A](https://arxiv.org/html/2509.11528v1#A1)

## 实现与简化

1. 沿用论文的 SPY、DBC、LQD、VNQ、TLT 和分红收益率因子。C230 摘录建议以 FRED 宏观变量构造因子，本实现采用论文的市场数据口径，按除息日重建分红收益率，省去宏观数据修订版本的依赖。
2. 每月用最近 36 个完整月度转换重新估计每只 ETF 的对数总收益回归和各因子的月频 AR(1)。回归用上月末当时可用的因子值解释本月收益。AR 系数限于正向均值回复区间，允许同月收益残差和因子残差相关。
3. 用最近 252 个交易日的相邻因子值对估计日频 AR(1)，递推 63 个交易日，近似三个月。观点矩阵沿用论文的三项组合，依次为 SPY 与 DBC 的分红收益率差、LQD 分红收益率、DBC 与 TLT 的分红收益率差。将日频预测投影至这三项，用月频预测当先验，按联合高斯条件公式更新下一月的资产均值和协方差。观点噪声协方差取月频终点预测协方差在观点空间的投影，缩放系数固定为 1。
4. 将更新后的对数收益矩转换为简单收益矩，按 25% 比例将协方差向自身对角线收缩，求解单期均值–方差配置。权重总和为 1，单只 ETF 的目标权重介于 0% 与 45% 之间，风险厌恶系数为 5。月度走步回测以日频历史推导观点代理，以单期配置近似连续时间决策，省略跨期对冲和未知漂移的在线学习。

## 开源同类实现

以论文完整标题、`2509.11528 replication code`、`Abdelhakmi Lim Dynamic Black-Litterman code`、`Black-Litterman QuantConnect Quantopian`、`PyPortfolioOpt posterior` 和 `statsmodels autoregressions` 检索原论文、GitHub、作者页、出版社补充材料、教程、量化平台示例和 PyPI。C230 原论文的代码包为 **none found**。作者此前的 *Dynamic Black-Litterman* 有公开的补充材料页面，其中的代码压缩包在本次环境中返回 HTTP 403。[第一作者研究页](https://anasabdelhakmi.github.io/) · [第二作者研究页](https://www.andreaslimoncello.net/research) · [相关论文补充材料](https://pubsonline.informs.org/doi/suppl/10.1287/opre.2024.1010)

- **PyPortfolioOpt（MIT）**。阅读 `bl_returns` 和 `bl_cov` 中的观点创新项和协方差更新。该实现以观点更新资产收益先验。本策略在因子预测期限上表达观点，以因子和下一月收益的残差交叉协方差把更新传递到资产。[模块源码](https://pyportfolioopt.readthedocs.io/en/latest/_modules/pypfopt/black_litterman.html) · [PyPI](https://pypi.org/project/pyportfolioopt/)
- **QuantConnect LEAN（Apache-2.0）**。阅读观点矩阵、均衡收益和组合构建逻辑。参考其将观点构造与配置求解分开的做法。本策略使用离散动态因子替代市场均衡先验，并在独立的次日开盘模拟中计费与控制购买量。[Python 模型](https://github.com/QuantConnect/Lean/blob/master/Algorithm.Framework/Portfolio/BlackLittermanOptimizationPortfolioConstructionModel.py) · [模型文档](https://www.quantconnect.com/docs/v2/writing-algorithms/algorithm-framework/portfolio-construction/supported-models)
- **statsmodels 自回归教程（BSD-3-Clause）**。参考带截距的 AR 回归和多步递推，以及区分回归样本内预测与真实历史截点预测的方法。本策略用 NumPy 实现按日期截断的固定阶数回归与递推。[自回归教程](https://www.statsmodels.org/stable/examples/notebooks/generated/autoregressions.html)

以上项目仅用于研究对照，所有策略与回测代码均为本策略独立实现。

## 数据、成交和样本

- 免费数据来自 yfinance 提供的 Yahoo Finance 日线。数据自 2007-06-01 起用于预热，下载快照及 UTC 获取时间保存在 `data_cache/`。[Yahoo Finance 历史数据](https://finance.yahoo.com/quote/SPY/history/)
- 正式回测为 2012-01-03 至 2025-12-31。样本内截至 2019-12-31，样本外为 2020-01-02 至 2025-12-31。跨切分日延续组合和现金。样本外按同一规则滚动更新，仅吸收当时已经走过的历史。
- 每月最后一个交易日收盘生成目标权重，下一个交易日开盘执行。以该日开盘估值计算目标金额与交易数量，先卖后买，按现金及净卖出款同比缩减买入。各笔成交使用 5 bp 手续费及 5 bp 不利滑点，手续费按滑点调整后的金额计提。模拟支持分数份额，闲置现金以面值计量。
- 使用 Yahoo 拆股调整的开盘、收盘和同股本口径的现金事件。历史总收益用开盘价加除息日现金除以上一收盘价，再乘以当日收盘／开盘。模型假设期初份额的除息现金于除息日开盘即时再投入。分红收益率因子取过去 12 个日历月每股分红之和除以同口径收盘价，并将整条因子序列至少延迟一个交易日。
- SPY 买入持有基准在首日开盘建仓，使用相同费用、滑点与分红口径。BIL 日总收益用于 `sharpe_excess`。波动率与夏普用每年 252 个交易日年化。`turnover` 按买卖双边开盘名义金额相对交易前组合价值年化，`n_trades` 按有成交的标的逐笔计数。

## 前视自查与稳健性

- **信号与成交**。复查了所有月末信号和次日开盘的对应关系。扰动成交日收盘价只改变收盘估值，目标权重、开盘成交金额和现金保持一致。全部回测路径的现金余额非负。
- **数据可用时间**。以当日收盘可知的行情估计模型。分红以除息日入库，分红收益率再延迟一个交易日。扰动除息日分红后，当日及此前的因子值保持一致，额外等待一个交易日后才反映扰动。除息日开盘的估值现金采用模型的即时再投资假设。
- **拆股与复权**。开盘和收盘的跨时变化通过同标的价格比计算。逐标的对拆股前的价格和现金分配作等比例扰动，早期的分红收益率与开盘、盘中收益比保持一致。
- **样本隔离**。将原始数据截断到样本内结束日独立重跑，样本内每期权重和每日收益路径均与正式运行一致。默认设定固定。仅在样本内对照 30 个月、42 个月估计窗和完全去掉观点更新的模型。`PARAM_COMBOS_TRIED: 4`，含默认与三个对照。

## 风险

固定 ETF 池采用论文事后选定且在样本中存续的标的，存在选择与幸存者偏差。部分样本外日期早于论文发表，属于回溯式走步研究。分红收益率同时受价格、分配制度和商品基金分配频率影响。AR(1) 代理与先验共享历史，观点偏差和依赖性可能导致更新过度。短窗口的回归及交叉协方差对异常行情敏感。Yahoo 历史数据可能有事后更正。除息日即时再投资、开盘一次成交和固定滑点是假设，真实支付日、开盘流动性和市场冲击会影响实现收益。

## 运行

```bash
/workspace/investment-system/strategies/.venv/bin/python strategy.py
```

从本策略目录运行。标准输出包含数据获取时间、价格调整口径、样本内、样本外、全期、基准及样本内稳健性指标，末行输出默认配置的 `RESULTS_JSON`。


## 审查说明

进入仓库前的审查为作者（Codex）自审，不是独立第三方审查。审查记录见 REVIEW_codex_self.md。
