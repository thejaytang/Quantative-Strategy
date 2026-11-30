# REVIEW（Codex 自审）— 903_portfolio_optimization_in_incomplete_mar

- 审查人：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）自审
- 说明：此次入库前审查为作者（Codex）自审，不是独立第三方审查。本会话未编写此策略副本。
- 审查时间：2026-11-28 05:45:32 CET（UTC+0100）（Europe/Oslo）
- 结论：FAIL
- 复跑：复用编排器官方运行。命令 `cd /workspace/codex_runs/quant_burn/review_runs/903_portfolio_optimization_in_incomplete_mar_self && /workspace/investment-system/strategies/.venv/bin/python strategy.py`。开始于 2026-11-28 05:42:15 CET（Europe/Oslo），耗时 5 秒，退出码 0。日志 `/workspace/codex_runs/quant_burn/review_runs/903_portfolio_optimization_in_incomplete_mar_self/codex_rerun_logs/rerun_20261128_054232.log`，SHA-256 `69db49f02b0d43239976ec9360ba501ca61fd07e162febe43eaf7dae35dcd3cb`。实算哈希与 `backtest_results.md:8` 一致，日志正文与 `backtest_results.md:15`–`28` 逐字节相同。报告列出原目录命令和日志路径。本会话仅复用已回测日志。

## 数字核对

日志的 IS、OOS、FULL 和 SPY 基准与末行 `RESULTS_JSON` 的相应统计一致。IS 220 笔、OOS 256 笔，合计 476 笔，与报告摘要一致。程序对非零买卖名义额计数，分别要求样本内和样本外具有模拟成交。证据见 `strategy.py:253`–`275`、`strategy.py:320`–`322`、`strategy.py:369`–`376`、`backtest_results.md:9`。

```text
DATA_FETCHED_AT: 2026-11-28T04:31:06.288823+00:00
PRICE_ADJUSTMENT: Yahoo Finance Adj Close / Close applied to OHLC, total-return
ROBUSTNESS (IS only)
  MEM_48m {"cagr": 0.05554244913565354, "ann_vol": 0.039361026680581036, "sharpe": 1.3931292186122959, "sharpe_excess": 1.2074998887427053, "max_drawdown": -0.04749355145321976, "total_return": 0.3825088020035132, "turnover": 0.7205044233923097, "n_trades": 221}
  MEM_72m {"cagr": 0.056592517901579154, "ann_vol": 0.03960749280852307, "sharpe": 1.4098158362108573, "sharpe_excess": 1.2257055502901135, "max_drawdown": -0.045971700430820106, "total_return": 0.39077041464893725, "turnover": 0.6760284963506837, "n_trades": 221}
  market_close_60m {"cagr": 0.06131127737821296, "ann_vol": 0.04165982238874007, "sharpe": 1.4493527024298252, "sharpe_excess": 1.274099416972936, "max_drawdown": -0.04457945736070845, "total_return": 0.42840569388203487, "turnover": 0.5204857965529208, "n_trades": 194}
PARAM_COMBOS_TRIED: 4
MEM_BAND_SLACK: 144/144 signals; median largest gap 2.89%; max 10.69% of signal close
IS: {"cagr": 0.055686720591684, "ann_vol": 0.03958136523648256, "sharpe": 1.3890471521991696, "sharpe_excess": 1.204493330308722, "max_drawdown": -0.04637253101684724, "total_return": 0.3836414558063861, "turnover": 0.7369119164834945, "n_trades": 220}
OOS: {"cagr": 0.01842973445360152, "ann_vol": 0.07162552042744141, "sharpe": 0.29076763495754665, "sharpe_excess": -0.07441675817354976, "max_drawdown": -0.2192657807945514, "total_return": 0.1154767788840736, "turnover": 0.8454777010421342, "n_trades": 256}
FULL: {"cagr": 0.036903248200507166, "ann_vol": 0.057855997398475606, "sharpe": 0.6553287712656285, "sharpe_excess": 0.36692804599918516, "max_drawdown": -0.2192657807945516, "total_return": 0.5434199142533822, "turnover": 0.7911588360045112, "n_trades": 476}
BENCHMARK SPY: {"is": {"cagr": 0.11945268531514008, "ann_vol": 0.13077542125947528, "sharpe": 0.9285404429643423, "sharpe_excess": 0.8729791699656743, "max_drawdown": -0.19348885427497353, "total_return": 0.9662807173091241, "turnover": 0.16672069652202104, "n_trades": 1}, "oos": {"cagr": 0.15034305918309565, "ann_vol": 0.20744344357038966, "sharpe": 0.7793244820420354, "sharpe_excess": 0.6530930354233274, "max_drawdown": -0.3371724729089588, "total_return": 1.312058107259511, "turnover": 0.0, "n_trades": 0}, "full": {"cagr": 0.13478253312899113, "ann_vol": 0.1733509223397919, "sharpe": 0.8164633747032463, "sharpe_excess": 0.7200297615974335, "max_drawdown": -0.3371724729089588, "total_return": 3.5461552736026016, "turnover": 0.08341559037384089, "n_trades": 1}}
已回测
RESULTS_JSON: {"strategy": "903_portfolio_optimization_in_incomplete_mar", "data_range": {"start": "2007-11-01", "end": "2025-12-31", "backtest_start": "2014-01-02", "oos_start": "2020-01-02"}, "is": {"cagr": 0.055686720591684, "ann_vol": 0.03958136523648256, "sharpe": 1.3890471521991696, "sharpe_excess": 1.204493330308722, "max_drawdown": -0.04637253101684724, "total_return": 0.3836414558063861, "turnover": 0.7369119164834945, "n_trades": 220}, "oos": {"cagr": 0.01842973445360152, "ann_vol": 0.07162552042744141, "sharpe": 0.29076763495754665, "sharpe_excess": -0.07441675817354976, "max_drawdown": -0.2192657807945514, "total_return": 0.1154767788840736, "turnover": 0.8454777010421342, "n_trades": 256}, "full": {"cagr": 0.036903248200507166, "ann_vol": 0.057855997398475606, "sharpe": 0.6553287712656285, "sharpe_excess": 0.36692804599918516, "max_drawdown": -0.2192657807945516, "total_return": 0.5434199142533822, "turnover": 0.7911588360045112, "n_trades": 476}, "benchmark": {"ticker": "SPY", "is": {"cagr": 0.11945268531514008, "ann_vol": 0.13077542125947528, "sharpe": 0.9285404429643423, "sharpe_excess": 0.8729791699656743, "max_drawdown": -0.19348885427497353, "total_return": 0.9662807173091241, "turnover": 0.16672069652202104, "n_trades": 1}, "oos": {"cagr": 0.15034305918309565, "ann_vol": 0.20744344357038966, "sharpe": 0.7793244820420354, "sharpe_excess": 0.6530930354233274, "max_drawdown": -0.3371724729089588, "total_return": 1.312058107259511, "turnover": 0.0, "n_trades": 0}, "full": {"cagr": 0.13478253312899113, "ann_vol": 0.1733509223397919, "sharpe": 0.8164633747032463, "sharpe_excess": 0.7200297615974335, "max_drawdown": -0.3371724729089588, "total_return": 3.5461552736026016, "turnover": 0.08341559037384089, "n_trades": 1}}}
```

## 主要问题

1. **高 | 成交量间接读取成交日收盘。** 复权开盘价由当日 `Open × (Adj Close / Close)` 生成，进入开盘持仓市值、买卖差额和份额换算。`README.md:26` 和 `README.md:31` 关于收盘只用于估值、成交量不读当日收盘的描述遗漏了这条依赖。触发本次 FAIL。见 `strategy.py:124`–`131`、`strategy.py:253`–`269`、`strategy.py:278`–`295`。
2. **中 | ETF 池存在事后选择及存续偏差。** 固定名单在回测起点已可持有，但 README 明示按事后已存续、长历史基金固定。程序要求名单在整个 SPY 日历上行情齐全，缺报价时中止，缺少基金终止交易及退市处理。样本外分段沿用同一名单。见 `config.yaml:2`–`8`、`strategy.py:126`–`134`、`strategy.py:344`–`347`、`README.md:49`。
3. **中 | MEM 价格区间在正式结果中全面松弛。** 实现采用带固定惩罚的软区间，官方日志显示每次信号均有区间越界。`README.md:50` 另称已用线性规划检查各次硬约束可行性。正式执行路径和日志只给出软区间的越界统计，单凭该统计无法判断硬约束可行性。见 `strategy.py:165`–`180`、`strategy.py:389`–`391`、`codex_rerun_logs/rerun_20261128_054232.log:8`。
4. **低 | 报告的审查文件名与本次交付名不一致。** `backtest_results.md:4` 指向 `REVIEW_codex_self.md`，本次审查按指定文件名交付为 `REVIEW_OUT.md`。

论文使用过去日高低均值作报价代理，以硬区间校准模型价格，并在相隔约一年的时点进行独立单月实验。本实现保留无界 MEM 和仅做多均值–方差框架，改用跨资产 ETF、软区间和连续月度调仓。`README.md:7`–`10` 和 `README.md:50`–`51` 披露这些改动与覆盖范围。实现见 `strategy.py:138`–`211`、`strategy.py:214`–`249`。[论文第 4.2 节](https://arxiv.org/html/2507.07053#S4.SS2)

## 数据与滞后

- **数据来源。** 默认路径只使用免费公开的 Yahoo Finance ETF 日线。缓存保存公开行情接口的响应；缺缓存时经 yfinance 的会话组件访问 Yahoo 的 chart 端点。标的、基准和 BIL 的缓存元数据均为 ETF。审查的执行路径没有 CRSP、WRDS、PERMNO、加密货币数据请求、付费接口或券商下单代码。见 `strategy.py:38`–`110`、`strategy.py:337`–`347`、`config.yaml:2`–`4`。
- **时间与分段。** 月末收盘后用截至信号日的历史行情计算权重，下一交易日开盘模拟成交。BIL 月回报用于折现，BIL 当日回报用于统计超额收益。IS 为 2014-01-02 至 2019-12-31，OOS 为 2020-01-02 至 2025-12-31。正式模拟连续结转现金及持仓，按日期切分统计。敏感性变体只接收 IS 截断数据，正式参数直接来自配置。样本外为回溯留出期，缺少事前冻结参数和资产池的记录。见 `config.yaml:5`–`16`、`strategy.py:214`–`249`、`strategy.py:325`–`334`、`strategy.py:348`–`377`、`README.md:24`、`README.md:49`。
- **费用与滑点。** 每笔买卖按名义额各计 5 bps 手续费及 5 bps 滑点，合计单边 10 bps，以现金扣减模拟。先卖后买，扣费后现金不足时同比缩减买额。SPY 基准首日开盘买入承担同样费用。固定费率、开盘成交、零碎份额和卖款即时可用的局限已有披露。见 `config.yaml:14`–`15`、`strategy.py:253`–`282`、`strategy.py:375`–`377`、`README.md:24`–`27`、`README.md:54`。

## 第二遍：滞后与幸存者偏差

- **滞后与标签。** 单独沿 `main → prepare_prices → make_signals / simulate → fill_targets` 核查。`fill_row = signal_row + lag`，默认及允许的最小滞后均为一个交易日。月收益情景、OHLC 区间和 BIL 折现的最后一个观测落在信号日，未发现未来收益标签或当日收盘信号以同一收盘价成交。`reindex` 后缺值直接报错，未发现前向或后向填充。没有宏观、财报等需另加发布滞后的输入。原始日线的信号字段按收盘后可得处理。复权快照缺少历史版本，且开盘输入使用当日收盘后才能取得的字段，见下节。见 `config.yaml:13`、`strategy.py:119`–`134`、`strategy.py:214`–`249`、`strategy.py:278`–`295`、`strategy.py:337`–`350`、`README.md:32`–`33`、`README.md:53`。
- **存续与资产池。** 现有缓存中，各 ETF 的 `firstTradeDate` 早于预热起点，日期覆盖与 SPY 一致。未发现上市前价格填补、现今指数成分回填或逐期成分筛选。事后固定存续名单与要求整段行情完整仍属于事后条件；在历史时点不能预知后续存续或行情完整性。见 `config.yaml:2`–`8`、`strategy.py:126`–`134`、`strategy.py:217`、`strategy.py:344`–`347`、`README.md:49`。

## 成交数量检查

**FAIL。** 在 `strategy.py:124`–`125`，成交日复权开盘价使用当天 `Adj Close / Close`。`strategy.py:280` 和 `strategy.py:289`–`292` 将其传入 `fill_targets`。`strategy.py:254`–`264` 用该价格给已有持仓估值，并计算开盘净值、目标名义额差和资金约束后的买量；`strategy.py:269` 用该价格折算份额。即使首笔从现金建仓、目标名义额由初始资金和权重确定，份额仍由该价格换算。此后已有持仓的开盘市值也进入名义额计算。`strategy.py:293` 才进行日末估值的顺序无法消除上游依赖。

共同复权乘数可在同一资产的价格比值中抵消，跨日持仓市值还取决于两日复权因子的比值。只读检查了 SPY 缓存，首个回测交易日与前一交易日的 `Adj Close / Close` 并不完全相等。现有证据确定了收盘字段参与数量计算，无法量化它对官方收益的影响。见 `data_cache/SPY_2007-11-01_2026-01-01.csv:3`、`README.md:25`–`26`、`README.md:33`。

## 参数敏感性

- **主参数。** 正式配置为 60 个月历史窗口、风险厌恶 150、区间越界 L1 惩罚 250、一个交易日信号滞后、单边手续费及滑点各 5 bps。固定 ETF 池、BIL 月回报折现和过去一个月日高低均值也是影响配置的模型设定。见 `config.yaml:2`–`16`、`strategy.py:165`–`192`、`strategy.py:234`–`249`。
- **IS 窗口。** 48、60、72 个月 MEM 的 IS CAGR 分别约为 5.55%、5.57%、5.66%，Sharpe 约为 1.39、1.39、1.41。所测窗口内这两项汇总指标接近，无法由此推知其他参数或样本外窗口的稳健性。`market_close_60m` 在 IS 的 CAGR 约 6.13%、Sharpe 约 1.45，年化双边换手约 52.05%，正式 MEM 的 IS 换手约 73.69%。该对照未显示 MEM 定价优势。见 `codex_rerun_logs/rerun_20261128_054232.log:3`–`9`、`strategy.py:354`–`371`。
- **脆弱性。** 正式配置有 144/144 次信号越界，每次最大越界的中位数为信号收盘价的 2.89%，全样本最大为 10.69%。区间惩罚直接影响模型定价，官方日志未扫描惩罚系数、风险厌恶、成本和成交滞后。正式 OOS 的 CAGR 约 1.84%，Sharpe 约 0.29，BIL 超额 Sharpe 约 −0.07，最大回撤约 −21.93%。这些数据说明正式规格的样本外表现弱于 IS，无法从该差距归因到单一参数。见 `codex_rerun_logs/rerun_20261128_054232.log:7`–`10`。本节采用官方日志和静态代码检查，未做参数探测或样本外选参。

## 建议

1. 用成交时点可得的开盘报价和份额账本计算持仓市值、买卖名义额及份额。拆股和现金分派按当时已知的事件及生效时点记账。增加回归检查，在冻结开盘输入、已有持仓和目标权重后修改成交日及以后收盘字段，要求成交数量、名义额及费用保持一致。修正 README 的执行描述后，用修复后的官方日志更新回测报告。
2. 若要评价资产池选择的影响，事前写明固定名单及选取依据，或用可按历史时点取得的上市、停牌、退市资料定义资产池和退出处理。若需判断硬区间是否可行，单独保存线性规划的可行性输出。额外参数比较限于 IS，保留 OOS 供固定规格检验。
