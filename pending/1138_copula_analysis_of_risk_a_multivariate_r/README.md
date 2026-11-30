# 1138 · Copula 行业尾部风险配置

研究回测，待审查。策略以 SPY 的下尾情景估计美国行业 ETF 的条件损失。行业间按条件损失的倒数分配风险资产。当跨行业压力指标超过自身历史阈值时，降低总股票敞口，其余资金留作现金。

## 论文来源

**Copula Analysis of Risk: A Multivariate Risk Analysis for VaR and CoVaR using Copulas and DCC-GARCH**。Aryan Singh, Paul O Reilly, Daim Sharif, Patrick Haughey, Eoghan McCarthy, Sathvika Thorali Suresh, Aakhil Anvar, Adarsh Sajeev Kumar，2025。作者署名 Paul O’Reilly 在 arXiv 元数据中写作 Paul O Reilly。论文按 arXiv 永久非独占许可发布。[论文](https://arxiv.org/abs/2505.06950) · [全文](https://arxiv.org/html/2505.06950v1)

原文对 CVX、XOM、KO、PEP、MA 和 V 约五年的 Google Finance 日线计算对数收益，对齐后有 1,256 个观测。论文第 2–4 节以 GARCH 过滤边际波动、DCC 更新相关，并用 Copula 估计 VaR、CVaR 和 CoVaR。作者比较 Gaussian、Student-t、Clayton、Gumbel 四个族并报告拟合与压力测试。第 5 节指出，固定估计窗可能无法及时应对突变，结果对 Copula 族和估计方法敏感。本项目将边际波动与依赖分开建模，沿用论文的 5% 尾部水平，并将其研究思路用于周度配置。

## 开源同类实现

- 论文作者的 `copulas-in-time-series-financial-modelling`（Apache-2.0）。阅读了入口、`CoVaRCopula.py` 和 `DCCCopula.py`。参考了残差秩变换、四个自由度的 Student-t 默认值和条件压力比较。作者代码从样本估计相关及波动，以模拟抽样近似下尾事件，并以无条件 VaR 作差。本策略以每周历史窗估计 Kendall 相关，解析计算 SPY 处于第 5 百分位或中位点的条件分位数。本地独立实现，未复制源码、行情或结果。[作者仓库](https://github.com/aryansingh920/copulas-in-time-series-financial-modelling)
- Alexios Galanos 的 `rmgarch`（GPL-3）。阅读了 `copula-main.R` 的经验概率积分变换、经验逆变换及正态与 Student-t 设定。借鉴将经验边际和 Copula 单独处理的做法。这里采用 EWMA 和滚动双变量估计，省去 R、GARCH 极大似然和完整 DCC 递推。未复制源码。[rmgarch](https://github.com/alexiosg/rmgarch)
- PyPI 的 `multiarch`（MIT）。其包文档展示了 EWMA、DCC 与滚动 VaR 的研究流程及参数化边际选项。用于比对模型复杂度。本策略用经验边际与条件分位数，不依赖该包或其示例数据、代码和结果。[multiarch](https://pypi.org/project/multiarch/)

检索范围含论文附录、GitHub、CRAN、PyPI 与 QuantConnect／Quantopian 风格教程。检索词包括 `2505.06950 copula GitHub`、`Student t copula CoVaR DCC GARCH replication`、`QuantConnect Quantopian copula CoVaR ETF allocation notebook`。未找到与本文周度行业配置规则一致的实现。

## 模型与执行

- 每个公历周首个已开市交易日收盘后计算信号。对数总收益以当日除息分配加当日收盘价除以上一收盘价计算。用衰减 0.94 的 EWMA 估计波动，每个收益用其前一日已知的波动标准化。用最近 252 个交易日的标准化收益，分别估计 SPY 与 9 个行业的 Kendall τ，并以 `sin(πτ/2)` 转为 Student-t Copula 相关参数。
- 自由度固定为 4。计算 SPY 在第 5 百分位和第 50 百分位时，各行业下一交易日标准化收益的条件 5% 分位。用同一历史窗的行业经验逆分布与当日收盘后更新的波动预测还原条件损失。压力下的损失下限为 0.25%，用其倒数做横截面归一化。
- 压力指标为九个行业从 SPY 中位情景到下尾情景的平均条件损失增量。它超过前 104 个周信号的第 80 百分位时，目标行业总权重为 35%，平时为 100%。策略只持有多头和零利息现金。
- 默认在信号后一交易日开盘成交。以开盘价和开盘时现金算数量，同次调仓先计卖出所得再计买入。每条成交腿各收 3 bps 成本和 4 bps 滑点，以开盘成交名义额计。允许碎股，现金不得为负。盘后以收盘价标记资产价值。
- 基准为同一组行业 ETF 的周度等权组合，采用相同交易日程、开盘成交和每腿摩擦。超额夏普以 BIL 当日总收益作代理，BIL 不进入策略权重。年化换手是每日买卖名义金额之和占当日开盘交易前资产价值的比例，按 252 交易日年化。成交数按每个 ETF 的单次买入或卖出计。

## 数据与样本

- Yahoo Finance 免费日线，由开源 `yfinance`（Apache-2.0）读取。行业：XLB、XLE、XLF、XLI、XLK、XLP、XLU、XLV、XLY。SPY 为压力变量，BIL 为超额指标代理。[Yahoo Finance](https://finance.yahoo.com/) · [yfinance](https://github.com/ranaroussi/yfinance)
- 请求范围为 2008-01-01（含）到 2026-01-01（不含）。2008–2011 年供波动、依赖与分位阈值预热，样本内为 2012–2019 年，样本外为 2020–2025 年。计值覆盖 2012-01-03 至 2025-12-31。样本外从样本内末日持仓连续计值，估计窗随时间更新。分割点在已存在的历史数据中事后指定。
- `auto_adjust=False`。使用 Yahoo 拆股调整后的 Open、Close 和公司行为字段，按除息日计股息与资本利得分配。开盘前持有头寸享有当天分配，在当天收盘计入现金。后续拆股的统一比例变换在价格比率及碎股市值计算中相消。模型采用收盘已发布的行情与生效日分配，无宏观发布日、财报或未来成分数据。[Yahoo 复权说明](https://help.yahoo.com/kb/SLN28256.html)
- `data_cache/` 的 CSV 直接序列化 yfinance 返回的全量原始表，首行记录 UTC 下载时刻。复现命令为 `/workspace/investment-system/strategies/.venv/bin/python strategy.py`，最后一行输出 `RESULTS_JSON`。

## 样本内敏感性与前视自检

`PARAM_COMBOS_TRIED: 4`。官方为配置默认值。另在样本内单独运行 189 日与 315 日估计窗，以及费用和滑点各提高一倍的情景。参数在样本外计算前固定，敏感性运行仅接收样本内截止日前的输入。

- 信号滞后：当周首个交易日收盘形成目标，至少隔一交易日开盘成交。数量由开盘价决定，收盘价仅用于计值和生成后续信号。
- 数据可用时间：行情和除息事件以生效日收盘为可用时点。BIL 同期收益仅在绩效统计中使用。
- 拆股／复权：信号只用相邻价格比率和当日分配，成交与计值均采用同一拆股调整尺度。未使用 Yahoo 含后续股息因子的 `Adj Close`。
- 样本内外：窗口内部只用信号日及之前的样本，压力阈值排除当周信号。回测保持连续持仓。敏感性结果未用于选择官方规格。
- 实测核对全部成交日与滞后日程一致。改变首个成交日收盘价后，当天只改变收盘计值，成交金额与笔数一致。对一只 ETF 的历史报价和分配额按同一拆股比例重标后，信号及收益逐日一致。截去样本外数据后，样本内信号与逐日结果一致。

## 已知缺陷与局限

- 无独立非作者审查
- 固定选取事后仍存续的九只行业 ETF，存在选择和幸存者偏差。未纳入后设行业基金或历史终止基金，行业指数的方法和底层成分也可能变更。
- 样本外切点、市场代理和配置规则均属于回顾性研究设计，样本外不等同于前瞻试验。信号和执行均依赖正常交易日；日频不足以捕捉开盘前或盘中的风险跃升。
- 均匀的费用与滑点忽略开盘流动性、成交冲击、税费、结算与容量。收盘计入除息分配早于实际派息，次日即能用于买入。现金零收益，BIL 为有价格与分配波动的代理。
- Yahoo 历史行情和公司行为可能更正或缺失，缓存是下载时截面的快照。未重建公告日版本或独立的交易日历。若所有标的同时缺失某交易日，数据本身无法识别。
- EWMA 及固定滚动窗替代了 GARCH 与完整 DCC。采用九个双变量模型，行业条件损失的平均值不构成联合组合的 CoVaR。固定自由度的 Student-t 模型限制上下尾不对称；有限经验样本对极端分位数的估计易受离群值影响。
- 未复现原文股票样本、Copula 族间拟合比较、个股对组合的条件影响分析及其 VaR/CVaR 压力模拟。加权与降仓是本研究自定的规则，可能错过市场反弹或集中到低风险行业。
