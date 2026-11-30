# 641_sharpening_shapley_allocation_from_basel

研究项目 JOB-20261125-quant-strategy-burn，候选 C223。已回测，待 Gatekeeper 审查。

## 论文与研究范围

Sharpening Shapley Allocation: from Basel 2.5 to FRTB — Marco Scaringi, Marco Bianchetti，2025。采用 2025 年 12 月 24 日修订的 v3。[arXiv](https://arxiv.org/abs/2511.12391)

论文第 2.3.4 节对资产加入每个子组合所产生的风险增量做组合加权。第 3.3 节说明如何逐情景加总损益来计算这些增量。第 4 节用独立及相关的高斯风险单元测试风险归因、负贡献和估计收敛。第 5 节的真实交易簿案例分别使用 Basel 2.5 的常态及压力 VaR（各 250 个日情景，实验省略 IRC）和 FRTB 标准法的股票 Delta 敏感度，分别比较三层和两层交易台。附录给出汇总风险及相关性，底层头寸级数据和可复跑的交易簿样本未公开。论文指出精确计算随单元数指数增长，置换蒙特卡洛的精度则取决于风险度量与抽样量。论文研究资本归因，本文将归因改造成公共 ETF 的配置规则。[全文](https://arxiv.org/pdf/2511.12391)

## 开源同类实现

- Double Quant（GPL-3.0）。阅读了 `ExpectedShortfallValueFunction`、`RiskAttributor` 和历史 ES 函数。参考其把 ES 直接作为联盟风险函数的思路。本策略将每只 ETF 的参考名义权重固定为全池等权，子集保留原名义权重，并按经验分布的精确尾部质量计算 ES。Double Quant 在子集内部重新等权且用分位数阈值选取尾部样本。研究代码独立编写。[风险归因源码](https://github.com/11D-Beyonder/double-quant/blob/main/src/double_quant/application/risk.py) · [ES 源码](https://github.com/11D-Beyonder/double-quant/blob/main/src/double_quant/common/metric.py)
- pyDVL（LGPL-3.0）。阅读了 `combinatorial_exact_shapley` 源码和 PyPI 项目说明，参考其对子集边际贡献按逆二项系数加权的公式。pyDVL 将模型评分分配给训练样本。本策略把 ETF 作为参与者，向量化计算一次每个子集的历史 ES 并复用，研究代码独立编写。[精确枚举源码](https://github.com/aai-institute/pyDVL/blob/v0.7.0/src/pydvl/value/shapley/naive.py) · [PyPI](https://pypi.org/project/pyDVL/)
- 论文专用复现包及直接对应的 QuantConnect／Quantopian 策略，none found。检索词包括 `"Sharpening Shapley Allocation" Scaringi Bianchetti code replication Matlab GitHub`、`"Shapley" "CVaR" portfolio risk allocation github python`、`QuantConnect Quantopian portfolio Shapley value expected shortfall risk parity notebook` 和 `PyPI combinatorial exact Shapley`。

## 信号与权重

每月末截至收盘取最近 252 个交易日的日总收益，同一天各 ETF 的损益构成同一个情景。以固定参考权重 `1/N` 计算子集的损失，子集外资产的权重置零。对每个子集取最坏 2.5% 概率质量的平均损失，边界观测按比例计入。按论文式 (18) 枚举全部 `2^N` 个子集，空集风险为零，原始 Shapley 贡献之和等于全池等权组合的 ES。

以论文第 2.4.2 节的绝对值处理为启发，将贡献绝对值作为风险规模。其公共比例因子在倒数归一时抵消。将风险规模下限设为截面平均绝对贡献的 25%，倒数归一后将单只 ETF 权重上限设为 30%，超额权重按其余资产原得分比例分配。配置规则追求较均衡的尾部风险暴露，目标权重下各资产的实际风险贡献仍可能不等。策略采用单层精确枚举，省略监管资本公式、压力校准、交易台层级及置换抽样。

## 数据、成交与评估

- 免费公开数据由 yfinance 抓取，分别为美国股票 SPY、发达市场股票 EFA、新兴市场股票 EEM、中期美国国债 IEF、投资级公司债 LQD、黄金 GLD、商品期货 DBC 和房地产股票 VNQ。BIL 的日总收益只用于事后超额夏普。NYSE 交易日期取自 SPY 日线。使用 `data_cache/` 下的行情快照及其实际抓取时间。[yfinance](https://ranaroussi.github.io/yfinance/)
- 行情从 2008-01-01 起用于预热，评估区间为 2010-01-04 至 2026-10-30。IS 截止 2017-12-31，OOS 自 2018-01-01 后首个开市日开始，沿用当时已产生的仓位及历史窗口。大部分 OOS 早于论文公开，是回顾性样本外评估。
- `auto_adjust=False` 读取 Yahoo 拆股调整后的开、收盘价以及股息和资本利得分配。信号用 `(当日收盘价 + 当日每份分配) / 前收盘价 - 1`。回测按拆股统一口径计算价格比率，当日收盘才确认隔夜持仓的除息应收款，除息后 20 个交易日才进入可支配现金。入账延迟为固定模拟假设，实际派付日可能不同。闲置现金不计息。
- 月末收盘锁定权重，默认在下一交易日开盘按开盘报价和当时可支配资金定量并成交。买卖双向各收 3 bps 手续成本及 5 bps 滑点，按成交名义额扣除。使用小数份额及净额结算模型，交易前预留全部摩擦成本，未到账分配不参与开盘定量。基准使用同一篮子月度等权、相同成交时点、成本及现金规则。
- 年化波动率和夏普按 252 个交易日折算，超额夏普使用逐日收益减去 BIL 同期收益。换手为买卖成交额之和除以交易前开盘组合价值后年化，包含建仓。`n_trades` 统计各资产非零成交次数。

## 稳健性与前视自查

- `PARAM_COMBOS_TRIED: 7`。含预先指定的正式配置及 6 组单项变动。IS 检查窗口 210／294 日、置信度 97%／98%、滑点提高到 15 bps，以及用单资产 ES 倒数替代 Shapley 贡献。稳健性仅计算 IS，正式配置固定，OOS 指标不参与选择。等权基准为固定对照。
- 信号滞后。权重只读月末收盘及更早的收益，成交日至少晚一个交易日，数量只用当日开盘价及之前的信息，成交日收盘只用于盘后估值。
- 数据发布时间。策略没有宏观或财务报表信号。日线及除息信息在当日收盘后进入信号，BIL 仅用于统计。以较新的行情快照复盘仍可能受供应商历史修订影响。
- 拆股与分配。模拟使用同口径拆股价格相邻日比率及同口径分配。以后来拆股产生的共同价格缩放不会改变比率或开盘成交名义额。分配在除息收盘确认，开盘定量不读取成交日收盘或使用当天应收款。
- IS／OOS 切分。稳健性输入截断在 IS 结束日。正式策略滚动使用当时已知情景，OOS 不重置组合，也没有全样本拟合。

## 风险与复跑

资产池事后选定自长期存续的 ETF，存在产品存续和资产池选择偏差。回测不使用当今指数成分去筛选历史个股，也未建模 ETF 清盘与替换。历史 ES 的极端样本少，压力下相关性和流动性可能同时恶化。对绝对值取倒数可能弱化套期保值贡献的符号，权重上下文变化时估计的贡献可显著改变。开盘冲击和分配到账延迟均采用简化模型。

在本目录运行 `/workspace/investment-system/strategies/.venv/bin/python strategy.py`。


## 审查说明

进入仓库前的审查为作者（Codex）自审，不是独立第三方审查。审查记录见 REVIEW_codex_self.md。
