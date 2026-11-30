# 751 · 跨资产 Rényi 信息投影

研究状态为已回测，待审阅。

## 论文与策略

Single-Period Portfolio Selection via Information Projection，Bo-Yu Yang、Michael Gastpar，2026 年。[论文](https://arxiv.org/abs/2605.03184)

论文将固定相对风险厌恶（CRRA）效用最大化写成 Rényi 信息投影，Rényi 阶数等于风险厌恶系数 `rho`。论文第 IV 节使用 100 个状态、50 项资产的模拟支付矩阵，状态概率取自 Dirichlet 分布，比较信息投影、直接效用优化和 Cover 型更新的数值收敛。附录 B 给出辅助概率的闭式更新、固定辅助概率下的 KL 型子问题及相关收敛条件。论文将市场分布估计留作独立问题。[论文全文 v2](https://arxiv.org/html/2605.03184v2)

固定候选池包括美国股票（SPY）、发达市场海外股票（EFA）、中期美国国债（IEF）和黄金（GLD）。每到月末，用截至该收盘的 252 个日收益向量作为等概率市场情景。对任一多头权重 `w`，情景终值为 `x_j · w`，其中 `x_j` 是各资产的总回报倍数。交替将情景概率按 `(x_j · w)^(1-rho)` 倾斜并归一化，再在权重非负且和为一的约束下求解加权对数终值子问题。对称覆盖可由零概率的坐标轮换补齐，让论文中的归一化常数与权重无关。数值更新只需评估有观测概率的情景。

主规格采用论文算例中的 `rho=0.5`，处于论文证明交替目标下降的区间。固定概率下的凸子问题使用带解析梯度的 SLSQP，权重收敛依据单纯形最优性间隙。论文算例的指数梯度和 Armijo 回溯由这个子问题求解器替代。历史情景、滚动窗口、月度执行、摩擦和样本划分是本回测的设计。日收益情景用于估计单期效用，权重在月度开盘之间随市场漂移。

## 开源同类实现

- **Universal Portfolios**（Feedback MIT License）。阅读了 BCRP 和在线 EG 源码及包说明。BCRP 用完整传入样本求事后最优权重，在线 EG 按单期观测更新权重。借鉴其区分事后基准和顺序更新的做法，本策略只在滚动历史上求解多情景 CRRA 问题，并采用同资产池的月度等权基准。代码独立编写。[GitHub](https://github.com/Marigold/universal-portfolios) · [BCRP](https://raw.githubusercontent.com/Marigold/universal-portfolios/master/universal/algos/bcrp.py) · [EG](https://raw.githubusercontent.com/Marigold/universal-portfolios/master/universal/algos/eg.py) · [PyPI](https://pypi.org/project/universal-portfolios/)
- **BA_class**（MIT）。阅读了概率归一化、辅助量更新和 KL 计算。借鉴交替更新时明确归一化辅助概率的思路。该库求解率失真与有界理性问题，本策略按论文的情景终值公式更新概率，并用单纯形优化确定资产权重。代码独立编写。[GitHub](https://github.com/sgttwld/BA_class) · [源码](https://raw.githubusercontent.com/sgttwld/BA_class/master/BA_class.py)
- 该论文专用的作者代码或现成复现包，none found。检查了 arXiv、作者发表列表和 alphaXiv 复现入口，并检索 GitHub、PyPI、QuantConnect 和 Quantopian。检索词包括 `2605.03184 Info-Proj EG`、`Single-Period Portfolio Selection via Information Projection GitHub`、`CRRA portfolio optimization expected log return QuantConnect Quantopian` 和 `Blahut Arimoto Cover portfolio Python`。[作者发表列表](https://yang-bo-yu.github.io/publications/pub.html) · [复现入口](https://www.alphaxiv.org/replicate/2605.03184)

## 数据和执行

- 数据来自 yfinance 的 Yahoo Finance 公共日线及公司行动。BIL 仅用于计算超额夏普率。下载从 2008-06-02 开始，回测覆盖 2010-01-04 至 2025-12-31。样本内为 2010–2017 年，样本外为 2018–2025 年，样本外承接样本内期末组合。两段历史均早于论文公开时间，样本外属于历史留出检验。下载快照及抓取时间保存于 `data_cache/`。[yfinance 下载接口](https://ranaroussi.github.io/yfinance/reference/api/yfinance.download.html)
- 信号以月末最后一个交易日的收盘为截止，默认在下一交易日开盘成交。已有头寸先计入隔夜涨跌，再按开盘估值计算买卖金额，先以卖出净收入增加可用资金，再支付买款和摩擦。按成交金额逐边计入费用 5 bps 和滑点 5 bps，允许分数份额并保留非负现金。日内涨跌按成交后的仓位计入。
- 使用 `auto_adjust=False` 的拆股口径统一的 Open、Close 和除权事件。模拟总回报采用除权日开盘再投资惯例，昨收至今开的倍数为 `(今开 + 当日除权分配) / 昨收`，日内倍数为 `今收 / 今开`。以除权日为入账时点简化了实际派息延迟。拆股已反映在报价口径中，事件字段仅供检查。费用按美元金额计算，统一报价比例在价格比值中抵消。[Yahoo 复权说明](https://help.yahoo.com/kb/SLN28256.html)
- 基准按相同资产、日期、开盘规则和费用每月等权再平衡。指标按每年 252 个交易日计算，换手为买卖金额绝对值之和除以成交前组合价值后年化，成交笔数按每次实际调仓的 ETF 买卖逐笔计。BIL 首日使用开盘至收盘收益，其余日期使用收盘至收盘收益。

## 前视自查与稳健性

- **信号滞后**。滚动矩阵最晚一行是信号日的收盘收益，开盘成交时使用已完成的历史窗口。成交日收盘只用于收盘估值和后续信号。
- **数据可得时点**。信号使用已结束交易日的市场价格和当时已生效的公司行动。开盘估值使用开盘价和当日除权时已生效的分配。BIL 当日收益仅用于事后统计。策略无需基本面或宏观数据的发布时间假设。
- **拆股与复权**。仅使用同一资产的相邻时点价格比值，同一后续拆股对较早窗口的统一价格缩放相消。除权分配逐日进入收益，成交数量计算无需当日收盘或回填的价格调整因子。供应商更正历史价格和事件仍会影响重新下载的结果。
- **样本分隔**。主规格预先固定，滚动窗口随时间更新。稳健性先在截断的样本内数据上独立运行，程序逐日比较完整运行和截断运行的样本内结果。样本外沿用相同规格。
- `PARAM_COMBOS_TRIED: 5`。主规格外，分别在样本内测试 `rho=0.25`、`rho=0.75`、189 个交易日窗口，以及费用和滑点各加倍。每次只改一项设定，正式输出采用 `config.yaml` 的主规格。

## 风险

固定资产池由现有且历史完整的 ETF 构成，有资产选择及幸存者偏差。等概率经验分布对少数极端收益和市场换挡敏感，低风险厌恶可能导致角点解、资产集中及调仓时大额换手。模型用过去日收益分布指导月度配置，存在期限错配。固定成本、分数份额和除权日开盘再投资简化了滑点、冲击成本和实际股息到账。历史留出期也可能受共同宏观环境影响。

## 运行

在本目录使用现有研究环境运行，首次运行下载公开数据，后续可重用本地快照。

```bash
/workspace/investment-system/strategies/.venv/bin/python strategy.py
```


## 审查说明

进入仓库前的审查为作者（Codex）自审，不是独立第三方审查。审查记录见 REVIEW_codex_self.md。
