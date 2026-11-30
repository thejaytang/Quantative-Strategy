# REVIEW（Codex 自审）— 680_optimal_portfolio_allocation_with_uncert

- 审查人：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）自审
- 说明：此次入库前审查为作者（Codex）自审，不是独立第三方审查。本会话与编写会话分开。
- 审查时间：2026-11-27 19:12:02 CET（Europe/Oslo）
- 结论：PASS
- 复跑：复用编排器提供的官方复跑。本会话未执行策略或新探针。
  - 命令：`cd /workspace/codex_runs/quant_burn/review_runs/680_optimal_portfolio_allocation_with_uncert_self && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
  - 运行开始：2026-11-27 19:08:55 CET（Europe/Oslo）。耗时 2 秒，退出码 0。
  - 日志路径：`/workspace/codex_runs/quant_burn/review_runs/680_optimal_portfolio_allocation_with_uncert_self/codex_rerun_logs/rerun_20261127_190909.log`
  - 实算 SHA-256：`9842f6f5728a98e4f9e01aa7aabf979f0e560787911336c4ac717f02597df100`
  - 与 `backtest_results.md` 一致。运行时间、退出码、哈希及指标一致。报告第 5–7 行列的是原留档命令和路径。副本 `logs/run_20261127_190855.log`、`logs/official.log` 和所供复跑日志字节相同。

## 数字核对

逐字比较 `backtest_results.md:15–29` 与复跑日志全文。样本内、样本外、全样本与等权基准的指标均与 `RESULTS_JSON` 对应字段一致，敏感性行也逐字相同。样本内 334 笔加样本外 227 笔等于全样本 561 笔。笔数按超过数值容差的标的名义成交计数，组合实际发生模拟仓位变化（`strategy.py:201–217, 236–255, 300–304`）。

```
DATA_FETCHED_AT: 2026-11-27T18:06:03+00:00
PRICE_ADJUSTMENT: Yahoo split-adjusted Open/Close, causal total return with distributions reinvested at the ex-date open
IS: {"cagr": 0.05236240381063029, "ann_vol": 0.11860987284139583, "sharpe": 0.4900723849491267, "sharpe_excess": 0.48328643795326287, "max_drawdown": -0.20298477177451613, "total_return": 0.5825428211114896, "turnover": 4.991458111383132, "n_trades": 334}
OOS: {"cagr": 0.10085707686344048, "ann_vol": 0.13851739169178381, "sharpe": 0.7653451777080336, "sharpe_excess": 0.5902671478480025, "max_drawdown": -0.21555462990921315, "total_return": 1.1581562048009464, "turnover": 4.4040144189227535, "n_trades": 227}
FULL: {"cagr": 0.07492792484543065, "ann_vol": 0.1283510673206002, "sharpe": 0.6283412429768594, "sharpe_excess": 0.5361761576488713, "max_drawdown": -0.21555462990921337, "total_return": 2.415374608744954, "turnover": 4.715183727487477, "n_trades": 561}
BENCHMARK (monthly equal weight): {"is": {"cagr": 0.10092488239781416, "ann_vol": 0.11039695857993223, "sharpe": 0.9268784348077979, "sharpe_excess": 0.918128125690107, "max_drawdown": -0.19461174885102928, "total_return": 1.3744862825764663, "turnover": 0.45351877765310356, "n_trades": 540}, "oos": {"cagr": 0.09173698631968974, "ann_vol": 0.125362759027724, "sharpe": 0.7652727629189257, "sharpe_excess": 0.5714802868271848, "max_drawdown": -0.25010996721934875, "total_return": 1.019106277999327, "turnover": 0.3169866213274885, "n_trades": 480}, "full": {"cagr": 0.09658843968515884, "ann_vol": 0.11765888576504564, "sharpe": 0.8441381660972342, "sharpe_excess": 0.7428938568083727, "max_drawdown": -0.25010996721934864, "total_return": 3.7943401601734026, "turnover": 0.38930779393682385, "n_trades": 1020}}
ROBUSTNESS (IS only):
  risk_aversion=3: {"cagr": 0.050581423853973906, "ann_vol": 0.12926011787111996, "sharpe": 0.4468021296089592, "sharpe_excess": 0.4406584442599137, "max_drawdown": -0.2238426701051658, "total_return": 0.5586169828321756, "turnover": 5.804659055949858, "n_trades": 311}
  risk_aversion=5: {"cagr": 0.053085494076729356, "ann_vol": 0.1105924749496461, "sharpe": 0.5234927813005393, "sharpe_excess": 0.5161327304225142, "max_drawdown": -0.18851516647974298, "total_return": 0.5923496758866689, "turnover": 4.383261716597223, "n_trades": 350}
  wishart_df=5: {"cagr": 0.05231839415685968, "ann_vol": 0.11818946494212973, "sharpe": 0.4910395340240234, "sharpe_excess": 0.4842272938769278, "max_drawdown": -0.20251684493030198, "total_return": 0.5819476805208419, "turnover": 4.972319734232523, "n_trades": 336}
  wishart_df=12: {"cagr": 0.052380814303657264, "ann_vol": 0.11884117413768625, "sharpe": 0.48949740774311584, "sharpe_excess": 0.48272610351016904, "max_drawdown": -0.20324438070877926, "total_return": 0.5827918444208764, "turnover": 5.002564990244353, "n_trades": 333}
  quadratic_limit: {"cagr": 0.052392371791652126, "ann_vol": 0.11930020752402322, "sharpe": 0.48816514878867895, "sharpe_excess": 0.48142326035684097, "max_drawdown": -0.2037662781173759, "total_return": 0.582948190669019, "turnover": 5.0254249067802075, "n_trades": 330}
PARAM_COMBOS_TRIED: 6
回测状态：已回测，待审查
RESULTS_JSON: {"strategy": "680_optimal_portfolio_allocation_with_uncert", "data_range": {"start": "2009-01-02", "end": "2025-12-31"}, "is": {"cagr": 0.05236240381063029, "ann_vol": 0.11860987284139583, "sharpe": 0.4900723849491267, "sharpe_excess": 0.48328643795326287, "max_drawdown": -0.20298477177451613, "total_return": 0.5825428211114896, "turnover": 4.991458111383132, "n_trades": 334}, "oos": {"cagr": 0.10085707686344048, "ann_vol": 0.13851739169178381, "sharpe": 0.7653451777080336, "sharpe_excess": 0.5902671478480025, "max_drawdown": -0.21555462990921315, "total_return": 1.1581562048009464, "turnover": 4.4040144189227535, "n_trades": 227}, "full": {"cagr": 0.07492792484543065, "ann_vol": 0.1283510673206002, "sharpe": 0.6283412429768594, "sharpe_excess": 0.5361761576488713, "max_drawdown": -0.21555462990921337, "total_return": 2.415374608744954, "turnover": 4.715183727487477, "n_trades": 561}, "benchmark": {"name": "monthly_equal_weight", "is": {"cagr": 0.10092488239781416, "ann_vol": 0.11039695857993223, "sharpe": 0.9268784348077979, "sharpe_excess": 0.918128125690107, "max_drawdown": -0.19461174885102928, "total_return": 1.3744862825764663, "turnover": 0.45351877765310356, "n_trades": 540}, "oos": {"cagr": 0.09173698631968974, "ann_vol": 0.125362759027724, "sharpe": 0.7652727629189257, "sharpe_excess": 0.5714802868271848, "max_drawdown": -0.25010996721934875, "total_return": 1.019106277999327, "turnover": 0.3169866213274885, "n_trades": 480}, "full": {"cagr": 0.09658843968515884, "ann_vol": 0.11765888576504564, "sharpe": 0.8441381660972342, "sharpe_excess": 0.7428938568083727, "max_drawdown": -0.25010996721934864, "total_return": 3.7943401601734026, "turnover": 0.38930779393682385, "n_trades": 1020}}}
```

## 主要问题

1. **中｜资产池包含事后选择。** 五只风险 ETF 是如今仍有完整历史的固定名单，等权基准也沿用该名单。完整历史只能事后确认，回测未覆盖被清盘的候选基金。比较结果适用于这组固定标的，幸存者偏差的影响未量化。`config.yaml:2–4`、`strategy.py:75–89, 290–304`、`README.md:38`。
2. **中｜样本外属于回溯分段。** 代码在全期按历史顺序维护仓位，再按截止日分段。备选参数仅在样本内评估，未见代码使用样本外结果调参。部分样本外早于论文公开，材料也未提供当时已有策略及参数的记录。等权基准全期复合年化和夏普均高于策略，样本外夏普几乎相同。`config.yaml:5–7`、`strategy.py:280–285, 299–323`、`README.md:23, 32`、`codex_rerun_logs/rerun_20261127_190909.log:3–6`。[论文提交记录](https://arxiv.org/abs/2311.07478)
3. **中｜开盘与分配的模拟假设会影响换手和资金。** 按总买卖金额扣减单边费用 2 基点及滑点 3 基点，等权基准使用相同费率。固定滑点以现金扣减表示，开盘成交价和分数份额均为模拟假设。分配按除息日开盘进入旧仓价值并隐含立即再投资，调仓时可即时计入这部分价值，未按派息到账日区分应收款和现金。`config.yaml:8–10`、`strategy.py:130–136, 201–217, 228, 236–251, 304`、`README.md:24–25, 38`。
4. **低｜交易日历校验有缺口。** 数据校验会拒绝现有日期内缺失的开收盘价，但未逐日比对交易所日历。若所有标的在月初首个交易日都缺整行，循环可在下一条记录调仓。当前结论未将此潜在缺口视为已发生。`strategy.py:75–89, 223–243`、`README.md:25`。

源码比对表明，代码实现了论文式 (36) 目标的最小化形式及式 (37) 的二次极限，并加上 README 所述的滚动估计、只做多和可持零利率现金约束。论文附录 A 把一年窗口作为协方差估计的行业惯例。ETF 选择、估计规则与成交设定属于本策略的研究实现。`strategy.py:146–198`、`README.md:5–11, 24–25`。[论文 §4.2、附录 A](https://arxiv.org/pdf/2311.07478)

## 数据与滞后

- 唯一行情入口为免费公开的 Yahoo Finance ETF 日线和公司行动，经 `yfinance` 读取或使用同名本地缓存。缓存的标的、字段和抓取时间与本次材料相符。BIL 只用于事后计算超额夏普。执行路径无 CRSP、WRDS、PERMNO、加密资产行情、付费接口、券商接口或下单逻辑。`config.yaml:2–4`、`strategy.py:28–40, 92–127, 258–272, 288–304`。[Yahoo Finance 历史行情](https://finance.yahoo.com/quote/SPY/history/) · [yfinance 项目说明](https://github.com/ranaroussi/yfinance#download-market-data-from-yahoo-finances-api)
- 信号按上一交易日收盘截断，月初开盘调仓。样本内截至 2017-12-31，样本外为其后至 2025-12-31。跨分界保留已有仓位，滚动窗口可使用分界前的已知历史。输入无财报或宏观数据的发布日期依赖。`config.yaml:5–8, 12`、`strategy.py:220–255, 280–285, 295–301`、`README.md:23–32`。

## 第二遍：滞后与幸存者偏差

- **信号和标签。** 重读执行循环后确认，成交日 `d` 的历史窗口上界为 `d - lag + 1` 且不包含该上界，故 `lag=1` 时最后一项为 `d-1` 的收盘总收益。前置构造的全期收益数组按日计算，策略仅用历史窗口的均值和协方差，无未来标签或全期拟合。开盘调仓调用先于 `d` 日收盘计价。`strategy.py:66–68, 130–136, 146–156, 220–251`。
- **报价和公布时间。** 代码未向前或向后填充开收盘报价，唯一显式补值是将缺失的资本利得分配置零。读取拆分调整后的开收盘价和除息日分配，跳过 `Adj Close`。后续拆分造成的等比例改写在计算价格及分配比值时抵消，前提是字段处于一致的拆分基准。历史快照没有逐条首次公告或修订时间。缓存中存在与月初调仓同日的 ETF 分配，代码假定金额在除息日开盘已知并入旧仓价值，无法从留档逐笔核对开盘时可得性。`strategy.py:37–40, 97–116, 130–143, 236–251`、`README.md:29–31, 38`。
- **上市、退市与成分。** 发行方资料显示五只风险 ETF 与 BIL 均在预热开始前成立，缓存也从预热起始日提供其报价。代码直接使用基金历史日线，无按今天的指数成分重建历史股票组合的步骤。固定标的当时已经存在，但规则中仍缺少当时可执行的候选筛选依据及清盘、替换处理。要求每只标的拥有截至样本末的完整行情，是回顾性的数据条件。`config.yaml:2–7`、`strategy.py:75–89, 290–297`、`README.md:38`。[SPY](https://www.ssga.com/us/en/intermediary/etfs/state-street-spdr-sp-500-etf-trust-spy) · [GLD](https://www.ssga.com/us/en/individual/etfs/spdr-gold-shares-gld) · [TLT、IWM、EFA](https://www.ishares.com/us/literature/brochure/ishares-product-list-en-us.pdf) · [BIL](https://www.ssga.com/us/en/intermediary/etfs/state-street-spdr-bloomberg-1-3-month-t-bill-etf-bil)

## 成交数量检查

**PASS。** 成交前旧仓名义价值由上日收盘仓位乘以 `(当日开盘价 + 当日除息分配) / 上日收盘价`。函数随后用这组旧仓价值、既有现金、滞后目标权重及费率求出扣费后的目标总值，逐标的以新旧开盘名义价值之差确定成交额。以成交额除以当日开盘价即可得到隐含的模拟份额变化。成交日收盘价仅在该求解结束后乘入持仓，故改变当天收盘价不会改变当天成交金额、余仓或隐含份额。`strategy.py:130–136, 201–217, 236–253`。

## 参数敏感性

- 主参数为 252 个交易日的估计窗口、风险厌恶系数 `a=4`、Wishart 自由度 `α=8`、月初再平衡、一个交易日的信号滞后，以及单边 2 基点费用和 3 基点滑点。窗口决定均值、协方差与均值估计误差，`a` 同时作用于均值误差惩罚和协方差风险项，`α` 调整对数风险曲率。`config.yaml:8–17`、`strategy.py:146–184, 228–243`。
- 官方日志的 6 组含基线和 5 个样本内变体。`a=3`、`a=5` 时，样本内夏普分别约 0.447、0.523，基线约 0.490。年化总换手分别约 5.80、4.38，基线约 4.99。这一邻域内复合年化变化较小，风险和换手对 `a` 的变化更明显。`α=5`、`α=12` 和二次极限的样本内夏普约为 0.488–0.491，复合年化均约 5.23%–5.24%。该比较对 Wishart 对数风险项有独立经济增益的支持有限。`codex_rerun_logs/rerun_20261127_190909.log:3, 7–13`。
- 对窗口、滞后、调仓频率、费率和资产池的敏感性仍未知。高于等权基准的换手增加了对摩擦假设的依赖。现有逐参数比较也无法判断参数交互。保留官方预设，未按样本外回报选值。`strategy.py:309–323`、`codex_rerun_logs/rerun_20261127_190909.log:3–13`。

## 建议

- 入库时保留固定 ETF 池、回溯切分、分配处理和固定费率的限制。后续可留存带公告时间的公司行动、ETF 当时可用名单和退市规则，并按交易所日历检查整日缺失。
- 若扩展研究，先固定新的评价规则，仅用样本内比较窗口和摩擦假设。继续保留同池等权与二次极限，分别衡量配置方法和 Wishart 对数项提供的增量。
