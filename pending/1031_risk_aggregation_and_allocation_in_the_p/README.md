# 1031 行业 ETF 的系统性冲击与尾部风险配置

研究状态为**已回测，待审查**。

## 原文与策略思路

Andrew Fleck、Edward Furman、Yang Shen（2024），*Risk Aggregation and Allocation in the Presence of Systematic Risk via Stable Laws*。PDF 署名为 Andrew W.L. Fleck，arXiv 元数据署名为 Andrew Fleck。预印本许可为 CC BY-NC-SA 4.0。[原文](https://arxiv.org/abs/2410.14984) · [全文](https://arxiv.org/html/2410.14984v1) · [许可](https://creativecommons.org/licenses/by-nc-sa/4.0/)

原文第 2–4 节以离散谱测度描述具有共同尾指数的多元稳定损失，用共同冲击与业务线特有冲击刻画保险组合。在其单侧谱条件下，业务线的风险分配由组合风险与对应的协变系数决定。第 5 节用 Fox H 函数计算组合尾部条件期望（TCE），第 6 节比较数值反演与级数近似，并指出高分位附近的截断级数可能失准。文中以两条假想保险业务线说明建模，参考既有保险厚尾研究，没有用于市场回测的实证数据、样本日期或调仓规则。[原文第 3–6 节](https://arxiv.org/html/2410.14984v1#S3)

本策略保留共同冲击、组合尾部事件和可加总的条件损失分解。以日总收益的相反数定义损失，每季度末用最近 500 个交易日拟合各行业对 SPY 市场损失的线性暴露。将每个历史市场冲击分别与各历史日的整组行业残差交叉配对，保持残差向量内部的跨行业联动。等权参考组合损失最大的 5% 情景用于计算 TCE，分位边界按比例分配概率质量。对这些情景求各行业损失的条件均值，平均后等于等权组合的 TCE。将各行业的单位敞口尾部损失下限设为等权组合 TCE 的四分之一，再取倒数并归一化为纯多头权重。参考 TCE 非正时采用等权。这个规则平衡参考组合尾部下的风险贡献，调仓后权重对应的尾部可能变化。

市场重配情景和逆风险权重是 ETF 研究设计。原文的稳定分布拟合、离散谱参数、共同尾指数与 Fox H 数值计算均未复现。

## 开源同类实现

- **Riskfolio-Lib（BSD-3-Clause）**。阅读 `Portfolio.rp_optimization` 的历史 CVaR 分支、凸优化文档和 PyPI 说明。借鉴用组合损失定义共同尾部事件的思路。该实现用 CVXPY 联合求解风险度量与对数风险预算约束，本策略自行构造市场与残差情景，以等权组合定义尾部，再据单位敞口尾部损失设权重。未移植代码。[源码](https://github.com/dcajasn/Riskfolio-Lib/blob/master/riskfolio/src/Portfolio.py) · [许可](https://github.com/dcajasn/Riskfolio-Lib/blob/master/LICENSE.txt) · [教程文档](https://portfoliooptimization.org/riskfoliolib/portfolio.html) · [PyPI](https://pypi.org/project/riskfolio-lib/)
- **Quantopian Empyrical（Apache-2.0）**。阅读 `conditional_value_at_risk`，参考其用分区选取尾部阈值的计算思路。该函数处理单条收益序列并取离散尾部均值，本策略按等权组合损失筛选联合情景，在阈值处按比例分摊，并沿同一个尾部事件归因。未移植代码。[源码](https://github.com/quantopian/empyrical/blob/master/empyrical/stats.py) · [许可](https://github.com/quantopian/empyrical/blob/master/LICENSE)
- 原文专用复现包未找到。检索范围包括 arXiv 附件、作者项目页、GitHub、PyPI 及 QuantConnect／Quantopian 研究材料。使用过 `"2410.14984" Fleck source code github replication stable laws TCE`、`"Risk Aggregation and Allocation in the Presence of Systematic Risk via Stable Laws" Fleck Furman Shen paper simulation data GitHub code` 和 `QuantConnect Quantopian conditional value at risk portfolio risk parity notebook empirical CVaR GitHub`。[作者项目页](https://awlfleck.github.io/projects/)

## 数据、回测与复现

- **资产池**为 XLB、XLE、XLF、XLI、XLK、XLP、XLU、XLV、XLY。SPY 只作市场因子，BIL 只用于超额 Sharpe。全部日线及公司行动来自 Yahoo Finance，通过 yfinance 获取。保留未作研究转换的 yfinance 下载表，序列化为 `data_cache/` 中带原始下载时间的 CSV。后续运行可直接读取该快照。[Yahoo Finance](https://finance.yahoo.com/)
- **日期**为 2007-06-01 起预热。正式回测为 2010-01-04 至 2025-12-31。IS 到 2018-12-31，OOS 从下一个交易日 2019-01-02 开始。两段使用同一条连续路径，跨界时继续持有原仓位。OOS 继续按当时可见的过去数据滚动估计。
- **时序**为季度最后一个交易日收盘后计算信号，默认滞后一个交易日，在下一交易日开盘模拟成交。以该日开盘价和开盘时的组合价值计算数量。先卖后买，买入按可用现金同比例缩减。每边使用 5 bps 手续费与 5 bps 方向性滑点，手续费以含滑点的成交额计。现金不计利息。
- **复权**使用 `auto_adjust=False` 的 Yahoo 拆分调整开收盘报价。信号日总收益用当日收盘价加当日除息分派，再除以前收盘价计算。回测以同一拆分单位持有可分割份额，分派按前一收盘持有份额计入除息日收盘现金。BIL 按同一口径计算日收益。
- **基准及统计**采用相同资产池的季度等权组合，与策略同步使用开盘成交和相同摩擦成本。年化换手率为开盘未加滑点的双边成交额之和相对于开盘组合价值的日均比例，乘以 252。每个有实际模拟成交的标的计一笔。超额 Sharpe 用策略或基准日收益减 BIL 日收益计算。

在策略目录使用以下命令复现。

```bash
/workspace/investment-system/strategies/.venv/bin/python strategy.py
```

## 稳健性与前视检查

- `PARAM_COMBOS_TRIED: 6` 包含一组正式参数和五组 IS 检查。分别将窗口改为 400、600 个交易日，将尾部概率改为 4%、6%，并以同日市场冲击和行业残差配对作为替代情景。每次只变一项，基准不计入参数试验。正式结果始终由配置中的 500 日、5% 尾部和交叉配对生成。
- **信号滞后与成交**。逐次检查信号与成交间隔。更改首次成交日的收盘价后，同次模拟开盘成交总额与笔数保持一致。
- **数据可得时点**。模型只读取截至季末收盘的 ETF 收益，不读取宏观或财报发布时间序列。除息分派在当日收盘才进入现金，BIL 只在事后衡量超额收益。
- **拆分与复权**。核对快照的拆分记录及分派与 Yahoo 调整收盘价的比例变化。将单个标的全部开收盘价和分派同时乘以固定因子后，信号权重和成本后收益在浮点精度内一致。
- **IS/OOS 隔离**。修改 IS 分界日之后的收盘价，检查 IS 权重及每日回测结果保持一致。敏感性检查只用截断到 IS 分界日的数据。

## 已知缺陷与局限

- 无独立非作者审查
- ETF 池是事后固定的存续基金样本，存在选择与生存者偏差。未纳入清盘基金或后来新设的行业产品。基金行业分类和成分在样本内会变化。
- IS/OOS 分界和策略定义都是回顾性研究设计。一个历史切分和少量样本内变体无法涵盖市场状态，也不能衡量整个候选项目的多重检验影响。
- 原文针对保险损失分配，模型限制了共享尾指数和谱结构。本研究只采用经验情景替代，未估计稳定律，不能推断超出观测窗口的损失。重配假设市场冲击与行业残差向量独立，可能打破危机中的联动和波动聚集。交叉配对增加情景组合数，独立历史信息量仍受窗口限制。
- SPY 与行业基金有成分重叠，单因子暴露随窗口变化且易受异常日影响。逆尾部损失分配使用固定等权参考与风险下限，不能保证目标组合实际尾部的精确风险平价。
- 开盘成交允许分割份额、当时开盘价定量和同时使用卖出所得，使用固定费用和滑点。未模拟买卖报价、成交量、市场冲击、税、资金交收或拒绝成交。除息日计入现金早于可能的实际支付日。
- Yahoo 历史价格和公司行动可能被修订，快照没有逐日原始发布版本。XLF 在 2016 年的实物分派由 Yahoo 的拆分因子体现，策略沿用该表示，未模拟单独接收和处置 XLRE。BIL 含基金费用和价格波动，超额 Sharpe 会受其影响。[XLF 公司行动说明](https://www.sec.gov/Archives/edgar/data/947263/000114036119009069/form424b2.htm)
