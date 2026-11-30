# REVIEW（Codex 自审）— 992_uniform_pessimistic_risk_and_its_optimal

- 审查人：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）自审
- 说明：此次入库前审查为作者（Codex）自审，不是独立第三方审查。本审查会话与编写会话分开。
- 审查时间：2026-11-28 20:45:02 CET (Europe/Oslo)
- 结论：PASS
- 复跑：编排器于 2026-11-28 20:05:22 CET（Europe/Oslo）在审查副本执行 `cd /workspace/codex_runs/quant_burn/review_runs/992_uniform_pessimistic_risk_and_its_optimal_self && /workspace/investment-system/strategies/.venv/bin/python strategy.py`，退出码 0，耗时 12 秒。官方复跑日志为 `/workspace/codex_runs/quant_burn/review_runs/992_uniform_pessimistic_risk_and_its_optimal_self/codex_rerun_logs/rerun_20261128_200538.log`，实算 SHA-256 为 `60b02e554b3655b68633d3516951c4b1ecc72dec7e7a062b3074be3324a86346`，与 `backtest_results.md:8` 一致。本会话复用该官方日志。`backtest_results.md:5` 和 `backtest_results.md:7` 列的是原归档目录与日志路径。审查副本中同名归档日志 `logs/run_20261128_200522.log`、官方复跑日志与报告内嵌日志逐字节一致。

## 数字核对

`backtest_results.md:15` 起的完整代码块与官方日志逐字节一致。日志中的策略 IS、OOS、全样本指标与 `RESULTS_JSON` 对应字段一致，等权基准全样本字段也一致。报告摘要（`backtest_results.md:9`）的 353 笔等于 IS 290 笔加 OOS 63 笔。成交计数来自模拟账本的非零买卖金额，按每个调仓日实际发生买卖的 ETF 计数（`strategy.py:149`、`strategy.py:159`、`strategy.py:161`、`strategy.py:219`、`strategy.py:285`）。

```text
ROBUSTNESS (IS only)
  lookback_sessions=220 {"cagr": 0.11193350176163053, "ann_vol": 0.1510151736571504, "sharpe": 0.7785124312018536, "sharpe_excess": 0.7041104009431538, "max_drawdown": -0.36633584065965297, "total_return": 2.3395611041447903, "turnover": 2.594570103068523, "n_trades": 283}
  lookback_sessions=260 {"cagr": 0.11479261702048515, "ann_vol": 0.14843936196779778, "sharpe": 0.8066992695292238, "sharpe_excess": 0.7310658044388688, "max_drawdown": -0.35608782754837165, "total_return": 2.4384642104885326, "turnover": 2.6807316633841873, "n_trades": 281}
  friction_multiplier=2 {"cagr": 0.11458715168017553, "ann_vol": 0.14930405989398418, "sharpe": 0.8016388407913835, "sharpe_excess": 0.7264020796017927, "max_drawdown": -0.3597253895059057, "total_return": 2.431268616033015, "turnover": 2.804932759333445, "n_trades": 290}
PARAM_COMBOS_TRIED: 4
IS {"cagr": 0.1161565617498912, "ann_vol": 0.14928254091982418, "sharpe": 0.8111621724628657, "sharpe_excess": 0.7359124223727957, "max_drawdown": -0.3595396342823962, "total_return": 2.4865808441967494, "turnover": 2.8062842514041906, "n_trades": 290}
BENCHMARK IS {"cagr": 0.12773334209842435, "ann_vol": 0.16327324617128863, "sharpe": 0.8184307402694012, "sharpe_excess": 0.7496433193436122, "max_drawdown": -0.3654067294331925, "total_return": 2.9203976094099833, "turnover": 0.25601535270986236, "n_trades": 432}
OOS {"cagr": 0.1095607706360735, "ann_vol": 0.1070180961926288, "sharpe": 1.0251235642036758, "sharpe_excess": 0.6374288473843945, "max_drawdown": -0.1103242355219789, "total_return": 0.28881377349780846, "turnover": 1.6287322507018467, "n_trades": 63}
BENCHMARK OOS {"cagr": 0.1470000361952133, "ann_vol": 0.1268119367521762, "sharpe": 1.1450539801620758, "sharpe_excess": 0.8170593699607253, "max_drawdown": -0.15738119084885394, "total_return": 0.39753642699919567, "turnover": 0.1956850669636017, "n_trades": 90}
FULL {"cagr": 0.11498774489769925, "ann_vol": 0.14271163528760852, "sharpe": 0.8344075460190247, "sharpe_excess": 0.7181998565163054, "max_drawdown": -0.3595396342823962, "total_return": 3.4935534144143707, "turnover": 2.598122572636745, "n_trades": 353}
BENCHMARK FULL {"cagr": 0.13111550577164444, "ann_vol": 0.1574272555488943, "sharpe": 0.8618244772962671, "sharpe_excess": 0.7564187284303759, "max_drawdown": -0.3654067294331925, "total_return": 4.47889846747099, "turnover": 0.24535047034885332, "n_trades": 522}
```

## 主要问题

1. **中｜资产池的存续与覆盖限制。** 全样本沿用事后固定的原始九只行业 ETF，并要求提供完整行情。结果仅覆盖该组持续有报价的基金，推论受事后固定资产池限制。等权基准使用同一资产池，因此组合之间可在同一覆盖范围内比较。README 已披露该局限。见 `config.yaml:2`、`strategy.py:53`、`strategy.py:234`、`strategy.py:260`、`strategy.py:282`、`README.md:47`。
2. **中｜分配款可用时点及开盘撮合偏理想化。** 除息日收盘即把应收分配记作可用现金，后续调仓可能在实际支付日前动用。同一开盘批次还假设卖出所得可立刻买入，并允许小数份额。README 已披露固定费率、支付与结算时滞、开盘流动性和市场冲击的简化。见 `strategy.py:149`、`strategy.py:154`、`strategy.py:187`、`strategy.py:195`、`README.md:25`、`README.md:50`。[发行人分配记录及支付日期](https://www.ssga.com/us/en/individual/resources/documents/etf-dividend-distributions)
3. **中｜XLF 实物分配未单独入账。** 缓存将 2016-09-19 的 XLF 事件列入 `Stock Splits`，同日 XLF 的 `Dividends` 和 `Capital Gains` 均为零。发行人披露该事件涉及向 XLF 持有人分配 XLRE 份额。回测沿用 Yahoo 的连续价格口径，账本没有记录 XLRE 应收、到账或处置。若组合跨该日持有 XLF，仓位构成及后续估值可能与实际持有路径有差异。官方日志未列逐日仓位，无法从该日志量化影响。见 `strategy.py:83`、`strategy.py:85`、`strategy.py:187`、`strategy.py:196`、`README.md:26`。[基金招募说明书补充文件](https://www.sec.gov/Archives/edgar/data/1064641/000119312516719418/R2.htm)、[发行人 Form 8937](https://www.ssga.com/library-content/products/fund-docs/etfs/us/tax-documents/US-Form-8937-XLF-Signed-New.pdf)
4. **中｜OOS 是事后划定的历史留出。** 正式规格连续运行，分界处承接原有持仓和现金，仅按日期划分统计。滚动估计可以使用 OOS 内已发生的历史。变体的输入则在分界前截断。代码支持这种历史留出方式，配置和日志无法证明规格在 OOS 开始前已预先锁定。见 `config.yaml:7`、`config.yaml:8`、`strategy.py:192`、`strategy.py:223`、`strategy.py:274`、`strategy.py:281`、`README.md:41`、`README.md:48`。
5. **低｜行情日期检查缺少交易所日历。** 代码检查排序、唯一性、端点和现有行的报价完整性。若所有标的同时缺少某个交易日，窗口和调仓计数仍会按现有行推进。此项是输入校验缺口，本次未确认官方样本受此影响。见 `strategy.py:73`、`strategy.py:88`、`strategy.py:166`、`strategy.py:190`。

## 数据与滞后

- 数据路径为本地 Yahoo 日线缓存，缺缓存时用 `yfinance` 下载。缓存代码与表头对应九只行业 ETF 和 BIL。行情与分配是免费公开数据。BIL 日收益用在事后超额 Sharpe。数据入口和执行路径均无 CRSP、WRDS、PERMNO、加密资产数据抓取、付费接口、经纪商接口或实际下单代码。见 `strategy.py:32`、`strategy.py:40`、`strategy.py:62`、`strategy.py:206`、`strategy.py:257`、`config.yaml:2`。[Yahoo Finance 历史日线](https://finance.yahoo.com/quote/XLF/history/)、[yfinance 数据来源说明](https://github.com/ranaroussi/yfinance/blob/main/README.md)
- 正式样本为 2013-01-02 至 2026-10-30，IS 至 2024-05-17，OOS 自 2024-05-20 起。调仓使用至少滞后一交易日的收盘情景，以调仓日开盘价格模拟成交。代码对买卖两侧名义金额分别计 2 bp 费用和 3 bp 滑点，卖出净额入现金，买入含摩擦支出受现金限制。执行与 README 的描述一致。见 `config.yaml:7`、`config.yaml:11`、`config.yaml:15`、`strategy.py:150`、`strategy.py:153`、`strategy.py:180`、`strategy.py:194`、`README.md:24`、`README.md:25`。
- 代码对经验分位区间积分并据排序构造线性规划割平面，使用窗口等权平均对数收益作为可行目标，并施加仅做多约束。README 对此与论文实证的差异披露准确。论文第 3 版使用三个市场的股票、单调样条和投影梯度，本策略实证使用行业 ETF 和经验分位数。论文初版列出的代码地址审查时返回 404。见 `strategy.py:97`、`strategy.py:106`、`strategy.py:121`、`README.md:9`、`README.md:11`、`README.md:15`、`README.md:51`。[论文第 3 版](https://arxiv.org/html/2303.07158v3)、[论文初版](https://arxiv.org/html/2303.07158v1)、[初版所列代码地址](https://github.com/chulhongsung/UPR)

## 第二遍：滞后与幸存者偏差

- **成交与特征时序。** 对成交日 `d`，窗口止于 `d-1`。最后一个日收益由 `d-1` 的收盘价和分配额及 `d-2` 的收盘价计算。等权收益目标也完全来自该窗口。无未来收益标签、全样本拟合或报价前填、后填。开盘或收盘缺值会报错，只有缺少的资本利得分配列按零处理。成交日收盘在开盘成交后用于估值。见 `config.yaml:13`、`strategy.py:83`、`strategy.py:87`、`strategy.py:93`、`strategy.py:109`、`strategy.py:191`、`strategy.py:194`、`strategy.py:196`、`strategy.py:248`。
- **发布日期与数据版本。** 执行输入无宏观或基本面数据。现金分配在信号端按除息日收盘可得处理，缓存仅保留整批下载时间，无法逐条确认最初发布时间或之后修订。同一标的价格和每份分配若共享一致的普通拆股缩放，尺度在收益比值及持仓名义金额内抵消。XLF 的实物分配是不同类型的公司行为。见 `strategy.py:55`、`strategy.py:62`、`strategy.py:85`、`strategy.py:93`、`strategy.py:145`、`strategy.py:159`、`README.md:39`、`README.md:49`。
- **资产资格。** 九只基金于 1998 年推出，费城证券交易所的历史申报在样本前已列出全部代码，缓存自 2011 年预热期首条报价起已覆盖这九只。以当时公开的原始九只基金作为固定池在时间上可行。实现没有上市后纳入、退市退出或基金清算规则，要求整段数据齐全，也没有逐期资格档案。组合买卖的是基金本身，未使用事后选出的指数成分股重建收益。见 `config.yaml:2`、`strategy.py:53`、`strategy.py:83`、`strategy.py:234`、`strategy.py:260`、`README.md:47`。[基金发行人年度报告](https://www.sec.gov/Archives/edgar/data/1064641/000095012312013525/b30061a1nvcsr.htm)、[样本前交易所申报](https://www.sec.gov/Archives/edgar/vprr/0704/07041990.pdf)

## 成交数量检查

**PASS。** `strategy.py:194` 将成交日开盘价传入 `rebalance`。旧份额乘开盘价得到各持仓市值，加入已有现金得到调仓前的开盘组合价值，再乘滞后目标权重计算目标金额（`strategy.py:145`、`strategy.py:147`）。卖出后按可用现金缩减买入名义金额，最后用同一开盘价换算新份额（`strategy.py:149`、`strategy.py:154`、`strategy.py:159`）。当日分配款在成交后才进入现金，收盘价也在成交后才用于净值（`strategy.py:195`、`strategy.py:196`）。成交金额、份额和成本由已有现金、原持仓、滞后权重、当日开盘价及固定摩擦计算。当日收盘价参与成交后估值，并可进入后续调仓的信号窗口。

## 参数敏感性

- 主参数为 240 个交易日回看、60 个交易日调仓、1 个交易日信号滞后、尾部截断 `η = 10⁻⁵`、每边 2 bp 费用及 3 bp 滑点。资产池、等权历史均值目标、仅做多且无额外集中度上限也是影响结果的规格选择。见 `config.yaml:2`、`config.yaml:11`、`config.yaml:18`、`strategy.py:109`、`strategy.py:113`。
- 官方日志的 IS 正式规格 CAGR 为 11.62%，Sharpe 为 0.8112。窗口改为 220 日时分别为 11.19% 和 0.7785，260 日时为 11.48% 和 0.8067。费用和滑点同时加倍时为 11.46% 和 0.8016。三个变体的 IS CAGR 和 Sharpe 均小幅低于正式规格，220 日窗口的降幅最大。三组变体仅使用 IS，分别改变一个参数或一组摩擦参数（`strategy.py:264`、`strategy.py:274`、`strategy.py:278`）。
- 窗口决定哪些极端情景进入排序，尾部积分使最差情景权重最高。目前截断处于最小经验分位区间内，区间之上的积分权重仅随归一化共同缩放，截断的小幅变化主要改变最差情景的相对权重。调仓周期、滞后、较大尾部变化、资产池和目标约束均未做敏感性试验。OOS 相对等权组的波动和回撤较小，CAGR、Sharpe 和超额 Sharpe 均较低。本次据此仅确认所测 IS 扰动下表现变化有限，未补跑或用 OOS 选择参数。见 `strategy.py:97`、`strategy.py:109`、`strategy.py:190`、`codex_rerun_logs/rerun_20261128_200538.log:10`、`codex_rerun_logs/rerun_20261128_200538.log:11`。

## 建议

1. 将本结果归档为已回测，保留正式日志与等权基准作为比较依据。对外引用时说明固定资产池、历史留出及开盘成交假设。
2. 后续完善执行模型时，按实际支付日释放现金分配，显式记账并处理实物分配，核对交易所交易日与基金上市、退市记录。
3. 如继续研究，先在 IS 检查调仓周期、集中度、分配会计和摩擦假设。冻结规格后采用新的前向观察区间评估。
