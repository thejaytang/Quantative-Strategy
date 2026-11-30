# 911_ pairs_trading_an_optimal_selling_rule_wi

C334，统计套利研究，已回测，待审查。

## 研究依据

Ruyi Liu, Jingzhi Tie, Zhen Wu, Qing Zhang，*Pairs Trading: An Optimal Selling Rule with Constraints*，2023。[arXiv 预印本，CC0 1.0](https://arxiv.org/abs/2307.15300)

论文从已有的 WMT 多头、TGT 空头出发，以相关的二维几何布朗运动描述两只股票，并假定独立的两态马尔可夫链决定何时可以平仓。目标是在无限期内最大化折现后的净平仓收入。第 3 节将 HJB 拟变分不等式约化为一个价格比问题，经光滑拼接得到公式 (21) 的平仓阈值。第 6 节以 1985–1999 年的日收盘价作最小二乘校准，展示价值函数和阈值对模型参数的变化。该节没有披露行情供应商、复权细节或历史成交回测。

本研究从 Yahoo 日线重新估计参数。TGT/WMT 的对数价格比高于前 126 个交易日均值 2 个标准差时，产生 WMT 多头、TGT 空头的开仓信号。两腿各以开盘时权益的 25% 建立等金额敞口，成交后冻结份额。公式 (21) 应用于两腿的市值比，即空头市值除以多头市值。开仓信号日以截至当日的 504 个日对数收益估计年化波动与协方差，并以平均对数收益加上方差的一半估计漂移。漂移不满足论文的折现率约束时跳过开仓。每笔交易在开仓后使用固定的平仓阈值。折现率与两个年度状态转换强度取论文算例的 0.5、10、10。

交易许可由固定随机种子的独立马尔可夫链模拟，每个交易日根据连续时间链的一日转移概率抽样，同一交易日内状态恒定。收盘产生信号，按配置从下一交易日开盘执行。若到达执行日时处于禁止状态，该指令失效，随后重新根据收盘信号决策。日线扩展增加了两个风控条件：市值比升至 1.20，或从入场起已过 126 个交易日。任一触发后，平仓请求保留至许可状态下成交。所有退出遵守相同的信号滞后和交易许可限制。

## 开源同类实现

- ArbitrageLab 的 OU 模块通过光滑拼接与求根计算入场、退出阈值。本研究参考其将估计与阈值计算分开的设计，使用 C334 的 GBM 价格比闭式解，独立编写代码。（BSD-3-Clause）[GitHub 源码](https://github.com/hudson-and-thames/arbitragelab/blob/master/arbitragelab/optimal_mean_reversion/ou_model.py) · [许可证](https://github.com/hudson-and-thames/arbitragelab/blob/master/LICENSE.txt) · [PyPI](https://pypi.org/project/arbitragelab/)
- `sbaijal/pairs-trading-optimal-threshold` 用 OU、Kolmogorov 后向方程和滚动校准，持仓期间保留原有信号生成器。其引擎用当日信号价格记入场；本研究冻结每笔交易的 GBM 平仓阈值，使用不同交易日的开盘成交。只读参考，仓库未列出许可证，未复制代码。[GitHub 仓库](https://github.com/sbaijal/pairs-trading-optimal-threshold)
- QuantConnect 的 *Optimal Pairs Trading* 是基于 OU 的双重最优停止教程。只读比较研究问题和模型假设，页面未列出许可证，未采用其代码、行情或回测数字。[教程](https://www.quantconnect.com/research/15294/optimal-pairs-trading/)
- `PAIRS_TRADING_SSM` 是 Zhang (2021) 的状态空间配对研究复现包。该项目的隐状态用于刻画市场压力，本研究的状态表示独立抽样的交易许可。只读参考，仓库未列出许可证，未引入代码或数据。[GitHub 仓库](https://github.com/HUGO-ROCHA-MONDRAGON/PAIRS_TRADING_SSM)

未找到 C334 作者发布的实现或复现包。检索包括 `"2307.15300" pairs trading GitHub Python replication`、`"Pairs Trading: An Optimal Selling Rule with Constraints" code Ruyi Liu replication`、`pairs trading GBM threshold regime switching trading restrictions optimal liquidation Python GitHub Tie Zhang HJB`、`arbitragelab optimal mean reversion PyPI` 及 `QuantConnect optimal pairs trading`。

## 数据与回测

- 免费 Yahoo Finance 日线（yfinance）。WMT/TGT 为配对，SPY 为买入持有基准，BIL 的当日含分派收益仅用于事后计算超额夏普。行情从 2005 年开始预热，BIL 从可用日期起下载。回测覆盖 2008-01-02 至 2025-12-31，样本内截至 2016-12-30，样本外为 2017-01-03 至 2025-12-31。跨分界日保留仓位和指令。[Yahoo Finance](https://finance.yahoo.com)
- 使用 `auto_adjust=False` 的拆股复权开盘与收盘，各自以首个可用收盘价归一化。未来拆股对历史价格施加的共同尺度因子在归一化和收益中抵消。按已有份额在除息日开盘计入多头分红和空头补偿，不使用 `Adj Close`。BIL 用收盘变化与当天分派构造收益。
- 每腿每次成交按 3 bps 佣金和 7 bps 不利滑点计费。空头以隔夜前收盘市值按日历天数计提年化 30 bps 借券费。空头卖出所得保留在现金中，只允许一组仓位；现金或权益触及模型边界时停止报告。闲置资金无利息。SPY 于首日开盘一次买入，扣除相同佣金和滑点，分派留作现金。
- 每个交易日以收盘市值计算收益，年化使用 252 个交易日。换手率以每次开盘成交的中间价名义金额除以成交前权益后年化。`n_trades` 计成交腿数，每次配对开仓或平仓各为两个。样本结束仍有仓位时，按最后收盘价计值。

在本目录运行 `/workspace/investment-system/strategies/.venv/bin/python strategy.py`。下载表原样序列化为 CSV，缓存于 `./data_cache/`。各 CSV 首行记录抓取时间。末行输出 `RESULTS_JSON`。

## 稳健性与前视自查

参数组合共 5 组。默认参数运行完整样本并分段报告。稳健性仅运行样本内，分别将开仓阈值设为 1.75 和 2.25，将佣金和滑点同时加倍，以及更换许可链随机种子。正式输出始终采用默认配置。

- 信号滞后。滚动入场均值和标准差截至信号日前一日，GBM 估计截至信号日收盘。执行日开盘以当时的价格和现金决定数量，并检查当时的许可状态。当天收盘价用于收盘估值和后续信号。
- 数据可得时点。模型只用当时已收盘的历史行情，模拟许可在每个交易日开盘观测。股息在除息日计入，BIL 只影响事后指标。无宏观或财报发布时间输入。
- 拆股和分红。拆股单位统一用于开盘、收盘与分派；分派只在相应除息日计入。历史行情可能受供应商事后校正。
- 样本隔离。参数在正式运行前固定，逐日估计只使用过去和当日信息。敏感性运行以样本内末日为终点。

用同一套参数复算，截断样本外行情或改写其价格均未改变样本内路径。修改成交日收盘价未改变该日开盘成交、换手或现金。人为切换待成交日的许可状态后，两腿均被拦截。缩放 WMT 全部历史报价和分派未改变回测路径，并检查了 WMT 实际拆股日的价格连续性。

## 已知缺陷与局限

- 无独立非作者审查
- 固定使用论文所选且仍存续的 WMT/TGT，存在选择与存续偏差。样本和分界为事后设定，样本外是历史切分。结论只涉及该配对、样本和所模拟的许可过程。
- 原论文研究连续时间、已有头寸、无限期限下的最优退出。历史研究新增归一化、开仓规则、等金额份额、持有期和风险阈值。滚动估计的漂移可能失真，入场用的价比未经协整检验且可能长期偏离，连续时间的最优性无法推广到这些日线限制。
- 原文第 6 节段落列出的两个漂移与表 1 的中心取值次序相反。公式 (21) 使用表 1 的漂移次序可重现报告的阈值。本回测直接将两只股票各自用 Yahoo 历史数据估计的漂移代入公式。[arXiv 预印本](https://arxiv.org/abs/2307.15300)
- 马尔可夫链与真实暂停、流动性、券源或资金限制没有校准关系。固定种子的状态路径对开平仓有影响。开盘拒绝执行、跨夜跳空和延迟退出可能放大亏损。
- 假设以开盘价附近同步成交、允许小数份额、借券费固定。忽略成交量限制、冲击、部分成交、召回、保证金变化及财务税费。分红在除息日计入现金，实际现金支付存在时差。空头风险无上界，风控信号的成交受许可限制。
- Yahoo 历史数据可能修订，缺乏逐时点快照和完整的公司行动审计。未重做论文的 1985–1999 年校准或价值函数图。SPY 和 BIL 用于收益背景比较，其敞口与配对不同。


## 审查说明

进入仓库前的审查为作者（Codex）自审，不是独立第三方审查。审查记录见 REVIEW_codex_self.md。
