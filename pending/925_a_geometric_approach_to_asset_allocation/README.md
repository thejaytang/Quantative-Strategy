# 925 · 用投资者观点做几何资产配置

## 思路与论文

A Geometric Approach To Asset Allocation With Investor Views — Alexandre V. Antonov, Koushik Balasubramanian, Alexander Lipton, Marcos Lopez de Prado，2024。arXiv 版本采用 CC BY 4.0。[论文](https://arxiv.org/abs/2406.01199) · [许可](https://creativecommons.org/licenses/by/4.0/)

论文第 5–6 节从两个高斯分布出发，用广义 Wasserstein 重心（GWB-II）把投资者对部分资产或价差的观点映射到全资产空间，同时更新收益漂移和协方差，再做权重非负且合计为一的均值–方差优化。第 7 节的模拟试验有意用未来三年收益构造正确、模糊和错误的观点。独立的历史试验用 Yahoo Finance 日价，从约有十五年连续数据的当时标普 500 成份股中反复抽取 50 只，按季度再平衡，先验基于等权配置，观点来自滚动最小方差配置。论文的历史实证以零无风险利率计算目标，也省略了交易费用和滑点。[论文全文](https://arxiv.org/pdf/2406.01199)

本策略保留等权反推漂移、式 (5.13)–(5.16) 的闭式更新和纯多头优化。风险厌恶系数取论文的 2.5，默认观点置信度取论文低置信度场景的 0.05，按第 7.2 节的定义换算为 λ。先验使用过去 252 个交易日的日收益协方差。观点选择矩阵包含四条固定相对观点，每行按其欧氏范数归一化。四条价差分别是 QQQ 对 SPY、SPY 对 EFA、三只股票 ETF 的等权组合对两只国债 ETF 的等权组合，以及 GLD 对这个国债组合。将过去 252 个交易日累计总收益投影得到观点均值，再将 63 日协方差投影得到观点协方差。两个协方差窗口均将 10% 的权重分配给各自的对角矩阵。组合按月再平衡，基准为同池等权组合，使用相同执行日和费用。[论文全文](https://arxiv.org/pdf/2406.01199)

## 开源同类实现

- POT（MIT）。查阅了高斯重心教程和 `ot.gaussian` 源码，参考了均值与协方差分开求解以及矩阵平方根处理的思路。教程以同维高斯为输入，本策略按论文闭式解处理矩形观点矩阵。未复制代码，也无需安装 POT。[教程](https://pythonot.github.io/auto_examples/barycenters/plot_gaussian_barycenter.html) · [源码](https://pythonot.github.io/_modules/ot/gaussian.html) · [PyPI](https://pypi.org/project/POT/) · [MIT 许可](https://github.com/PythonOT/POT/blob/master/LICENSE)
- PyPortfolioOpt（MIT）。查阅了 Black–Litterman 的观点输入文档和均值、协方差更新源码，参考了相对观点矩阵和将估计步骤与权重求解分开的设计。本策略采用 Wasserstein 更新、自行求解长仓优化并显式模拟延迟成交。未复制代码，也无需安装 PyPortfolioOpt。[文档](https://github.com/PyPortfolio/PyPortfolioOpt/blob/main/docs/BlackLitterman.rst) · [源码](https://github.com/PyPortfolio/PyPortfolioOpt/blob/main/pypfopt/black_litterman.py) · [PyPI](https://pypi.org/project/pyportfolioopt/) · [MIT 许可](https://github.com/PyPortfolio/PyPortfolioOpt/blob/main/LICENSE)
- 论文专用复现包或官方代码：none found。检索覆盖作者发布页、GitHub、PyPI、教程及 QuantConnect / Quantopian 笔记本，使用 `"2406.01199" github replication code`、`"A Geometric Approach To Asset Allocation With Investor Views" code`、`"Wasserstein barycenter" "investor views" portfolio implementation` 和 `QuantConnect Quantopian Wasserstein barycenter asset allocation`。作者发布页未列代码许可。[作者发布页](https://adialab.squarespace.com/research-series/geometric-approach-to-asset-allocation-with-investor-views)

## 数据、时点与运行

- 免费 Yahoo Finance 日线经 yfinance 获取。配置固定 SPY、QQQ、EFA、IEF、TLT、GLD；BIL 仅用于计算超额夏普。各标的的原始 yfinance 日表完整序列化为 CSV，首行记录抓取时间。yfinance 返回的是数据表，Yahoo 的历史接口本身使用 JSON。时间范围以纽约交易日为准。[价格数据](https://finance.yahoo.com/)
- 下载期为 2008–2025 年，2008–2009 年用于预热。回测为 2010–2025 年，IS 截至 2019-12-31，OOS 自 2020 年首个交易日起。时间切点为事后设定；完整路径的仓位连续跨过切点。
- 日线使用 `auto_adjust=False` 的拆股可比开收盘价和独立分配事件。隔夜总收益按 `(开盘价 + 当日除息分配) / 上日收盘价`，日内收益按 `收盘价 / 开盘价`。这相当于旧仓在除息日开盘用分配再投资；新买的部分不领取当天的分配。收益使用相邻价格比值，拆股用 Yahoo 已统一的单位，不另乘拆分系数。[Yahoo 复权说明](https://help.yahoo.com/kb/SLN28256.html)
- 月末交易日收盘后确定目标，默认下一交易日开盘，以该日开盘和隔夜后头寸估值确定调仓量。卖出和买入各计 2 bps 成本、3 bps 滑点；缩减目标金额覆盖摩擦，现金下限为零，余量不计息。期末按收盘估值。换手为双边名义成交额除以成交前组合价值，再按 252 日年化；成交数按标的及方向统计实际调仓。
- 前视自检逐一比对了月末信号和成交时点。改动首个 OOS 成交日收盘价后，该日开盘目标和成交金额一致。截断于 IS 终点后仍可复现正式路径的 IS 部分。分配按除息日生效；抽查了分配在隔夜段的归属、拆股单位缩放和 BIL 样本内的反向拆股。信号的数据是行情及已生效的分配。BIL 的同日收益只用于计算超额夏普，即日超额收益的均值除以其标准差后按 252 日年化。

从本目录运行：

```bash
/workspace/investment-system/strategies/.venv/bin/python strategy.py
```

## 稳健性检查

共六组策略参数，含一组正式配置。其余五组仅运行 IS，分别将观点置信度改为 0.025 或 0.075、将观点协方差窗口改为 42 或 84 个交易日、将成本和滑点均加倍。每次只改相应设置，不按结果重选正式配置。等权基准不计为策略参数组。

## 已知缺陷与局限

- 无独立非作者审查
- ETF 资产池是事后固定选出的存续基金，具有存续和选择偏差；基金重叠持有美国大盘股，六只 ETF 也不代表全部资产类别。IS/OOS 为回溯切分，只有一条历史路径。
- 论文采用当时标普 500 成份股的随机子样本、最小方差观点、季度调仓，以及 GWB-I 和两种 Black–Litterman 的直接比较。这里采用跨资产 ETF、相对动量、短窗观点协方差和月度调仓，也未重复论文的模拟、统计检验或多观点置信度扩展。[论文全文](https://arxiv.org/pdf/2406.01199)
- Yahoo 历史数据及公司行动可能被补录或更正，缓存只记录本次下载版本。除息日即时再投资以开盘价近似，忽略实际支付日期、税和再投资费用。
- 开盘执行按日线开盘报价、可成交的分数份额和固定比例摩擦建模，忽略开盘排队、流动性、容量、冲击、结算和整数股限制。BIL 本身带有费用和价格波动，作为无风险代理有误差。
- 过去动量会反转，短窗风险估计对市场阶段敏感。高斯矩忽略尾部依赖，长期持有的资产可同步下跌；只约束非负和合计权重允许集中于少数资产。


## 审查说明

进入仓库前的审查为作者（Codex）自审，不是独立第三方审查。审查记录见 REVIEW_codex_self.md。
