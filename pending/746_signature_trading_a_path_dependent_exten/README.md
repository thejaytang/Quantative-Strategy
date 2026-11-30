# 746 路径签名多资产配置

研究用途。已回测，待审。

## 论文与策略

原文为 *Signature Trading: A Path-Dependent Extension of the Mean-Variance Framework with Exogenous Signals*，Owen Futter, Blanka Horvath, Magnus Wiese，2023。[arXiv](https://arxiv.org/abs/2308.15135)

论文将资产和外生信号放进带时间坐标的联合路径，把仓位表示为路径签名的线性泛函。第 3–4 节用 Hoff lead–lag 变换的期望签名和 shuffle 乘积推导有限期损益的均值、协方差及闭式解。第 5 节先用合成数据研究配对和外生信号，再展示 TLT 的 MACD 示例（图 14 展示 2006 年路径，图 16 的组合比较采用 20 个交易日的投资期）。论文提醒，期望签名在市场状态切换时可能估计不稳，拟合稳健性与仓位缩放仍有待研究。

本策略用 60 个交易日的联合路径，包含时间、SPY／TLT／GLD 的对数总回报价格和带发布滞后的对数 VIX。对日观测点作分段线性插值，以 NumPy 计算一阶增量及二阶反对称坐标，即成对的 Lévy 面积。例如，VIX 先升后跌且股价在中间下跌，与股价先跌再出现 VIX 波动可以有相近的净变化，却产生不同的面积。模型保留联合路径的顺序信息，滚动观察窗口平移到当月信号日。

拟合在月度频率直接估计线性政策的损益矩。每个历史样本将当时可用且按训练样本标准化的签名特征（含常数项）与各资产随后实际可持有的开盘至开盘回报相乘，形成损益基底。对基底协方差作对角收缩，再求解均值–方差线性系统，按目标波动率缩放。实际执行先裁剪单资产权重，再按总敞口上限缩放。组合回撤从 10% 升至 25% 时，目标风险敞口乘数从 100% 线性降至 25%。这个实现省略了高阶张量、Hoff lead–lag 的期望签名矩公式、连续仓位更新及论文的签名有效前沿。回撤缩放为独立的离散规则，实际组合波动率随市场和约束变化。

## 开源同类实现

- 作者的 `owenfutter/signature_trading`。阅读了 `SigTrader`、NumPy 分支的历史损益协方差估计及拟合接口。参考直接估计损益矩、区分拟合与使用的思路。其 NumPy 分支依赖 `esig` 和 CVXPY，本实现从滞后后的月度损益基底估计矩。仓库的 License 标题下没有条款，代码独立编写。[作者仓库](https://github.com/owenfutter/signature_trading)
- Gaëtan Ecrepont 的 `gaetanX21/sig-trading`（MIT，2023）。阅读了训练、时间增广、lead–lag、shuffle 协方差和截断路径生成仓位的代码。参考时间归一化和截断路径的使用方式，本实现使用 NumPy 的二阶面积和带费用的次日开盘撮合。代码独立编写。[复现仓库](https://github.com/gaetanX21/sig-trading) · [MIT 许可](https://raw.githubusercontent.com/gaetanX21/sig-trading/main/LICENSE)
- `Signatory`（Apache-2.0）与 `iisignature`（MIT）是签名计算库。查阅了包说明与 Signatory 的在线计算教程，作为分段路径累积的背景。签名计算只用 NumPy。[Signatory](https://pypi.org/project/signatory/) · [在线计算教程](https://signatory.readthedocs.io/en/stable/pages/examples/online.html) · [iisignature](https://pypi.org/project/iisignature/)
- 平台笔记本检索词为 `2308.15135 QuantConnect Quantopian replication notebook` 和 `path signature portfolio trading rough path`。找到 QuantConnect 的传统均值–方差笔记本，未找到该论文的平台复现，未采用笔记本的代码。[QuantConnect 笔记本](https://github.com/QuantConnect/Research/blob/master/Analysis/03%20Mean-Variance%20Portfolio%20Optimization%20.ipynb)

## 数据、样本与撮合

- 免费数据来自 Yahoo Finance 的 `yfinance` 日线，ETF 为 SPY（美国大盘股）、TLT（美国长期国债）和 GLD（黄金），`^VIX` 是外生市场信号，BIL 的收盘总回报用于超额夏普。未投入资金按零收益处理。开盘与收盘使用 `auto_adjust=True`，统一按拆分和分红调整。复权价格用于模拟总回报单位和可分割成交。数据缓存位于 `data_cache/`，保留原始抓取时间。全程以美元计。[yfinance 接口说明](https://ranaroussi.github.io/yfinance/reference/api/yfinance.download.html)
- 日线请求窗口为 2008-01-01 至 2025-12-31。2015 年前用于预热和初始训练。报告区间为样本内 2015-01-01 至 2019-12-31、样本外 2020-01-01 至 2025-12-31，均按交易日取值。样本内逐月扩展拟合，样本外冻结截至样本内最后交易日可用的模型系数与标准化参数。仓位和历史峰值跨分界续接。比较基准为相同 ETF 的月度等权组合，采用相同的开盘撮合、费用和滑点。
- 每月首个交易日开盘再平衡。默认使用上一交易日收盘信号和截至该收盘的回撤。VIX 的日终值可能晚于股票常规收盘，因此信号日最多使用前一交易日的 VIX。每边手续费 2 bps、滑点 3 bps，均乘以实际变动名义金额。开盘按当时的组合市值和开盘价确定目标数量，先卖再按可用现金同比例缩减买入。收盘价仅用于当日估值及后续信号。单只 ETF 权重上限为 70%，总风险资产权重上限为 100%。[Cboe 指数方法](https://cdn.cboe.com/resources/indices/governance/Volatility_Index_Methodology_Cboe_Volatility_Index.pdf)

## 前视偏差自检

- **信号滞后**。签名只使用截至信号日收盘的窗口，回撤也取该收盘快照。成交至少晚一个交易日，数量只使用成交开盘价与已有数量、现金。
- **数据发布时间**。对齐到 ETF 交易日后，VIX 整体滞后至少一个交易日。BIL 回报只在事后计算超额夏普时使用。无宏观发布值或财报修订进入信号。
- **拆分及复权**。开盘和收盘使用同一日期复权系数。模型使用同标的的收益比或对数差，现金与成交约束使用美元价值。因此后来公司行动对更早价格的统一重缩放在比值和相对调整单位中抵消。供应商的历史数据纠错仍可能改变结果。
- **样本边界**。训练只纳入结束开盘已在信号日收盘可见的月度损益，纳入训练的末次结束开盘也必须在样本内。稳健性场景均只使用截至样本内结束日的数据。样本外只更新可观测路径与组合回撤。

以默认参数进行因果自检。改动成交日收盘、信号日尚不可用的 VIX 或样本外的开盘价后，适用的目标权重保持一致。改动成交日收盘也保持该日开盘成交数量一致。截断未来数据和按标的统一重缩放复权价格的检查同样通过。开盘撮合测试覆盖现金非负与交易成本扣减。

## 运行、稳健性与风险

在本目录运行以下命令。

```bash
/workspace/investment-system/strategies/.venv/bin/python strategy.py
```

实际运行了 5 个参数组合。默认组合使用二阶 60 日窗口并生成最终 `RESULTS_JSON`。另外四个组合仅在样本内运行，分别使用 45 日窗口、75 日窗口、仅一阶（去除面积）、手续费和滑点同时翻倍。换手率按买卖名义金额之和除以成交前组合价值并年化，成交笔数按实际发生的单标的调仓计数。超额夏普使用扣除 BIL 日回报后的均值与标准差。[正式运行日志](logs/official_backtest.log)

固定资产池由当前仍存续且历史较长的 ETF 组成，存在回溯选品与存续偏差，且无法代表同期已清盘基金。可用月度训练样本有限，二阶特征及外生信号的关系可能在市场状态切换时失效。开盘价、可分割成交和固定滑点简化了实际流动性；开盘跳空可使实际回撤超过缩放阈值。总回报口径也简化了分红到账和再投资时点。


## 审查说明

进入仓库前的审查为作者（Codex）自审，不是独立第三方审查。审查记录见 REVIEW_codex_self.md。
