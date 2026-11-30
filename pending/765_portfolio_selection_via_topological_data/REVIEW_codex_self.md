# REVIEW（Codex 自审）— 765_portfolio_selection_via_topological_data

- 审查人：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）自审
- 说明：此次入库前审查为作者（Codex）自审，不是独立第三方审查。本会话在单独的 Codex 会话中审阅策略副本，未参与该副本的编写。
- 审查时间：2026-11-27 19:55:11 CET（Europe/Oslo）
- 结论：PASS
- 复跑：复用编排器的官方复跑。编排器提供的命令为 `cd /workspace/codex_runs/quant_burn/review_runs/765_portfolio_selection_via_topological_data_self && /workspace/investment-system/strategies/.venv/bin/python strategy.py`，2026-11-27 19:49:38 CET 开始，耗时 54 秒，退出码 0。日志为 `/workspace/codex_runs/quant_burn/review_runs/765_portfolio_selection_via_topological_data_self/codex_rerun_logs/rerun_20261127_195035.log`，实算 SHA-256 为 `9793c64c97a312be823dd5443172f6c355af0fa63484acd036dfa7625d74a410`，与 `backtest_results.md:8` 一致。本会话仅复用该日志，未再次运行策略。`backtest_results.md:5–8` 记载原策略目录和归档日志名，日志首行也保留原策略路径。副本中的两份日志逐字节一致，记录的开始时间、耗时和退出码相符。

## 数字核对

`backtest_results.md:15–31` 的日志摘录与官方日志逐行一致。`IS`、`OOS`、`FULL`、`BENCHMARK` 四组指标分别与 `RESULTS_JSON` 对应字段一致。样本内 600 笔和样本外 1042 笔合计 1642 笔，吻合 `backtest_results.md:9`。成交笔数由非零名义成交额按证券累计，代码还要求两个分段均有模拟成交（`strategy.py:244–246,285–286,368–370`）。

```text
LOOKAHEAD_CHECK: trailing close signals; open sized fills; published universe; forward split/dividend basis; exact isolated IS prefix match
ROBUSTNESS (IS only)
lookback=105: {"cagr": 0.023299391629586275, "ann_vol": 0.17137520904435277, "sharpe": 0.2199776749367181, "sharpe_excess": 0.1760862501799554, "max_drawdown": -0.2142387154851273, "total_return": 0.04122466229960575, "turnover": 10.145240545230664, "n_trades": 593}
lookback=147: {"cagr": 0.049864580342567466, "ann_vol": 0.1664980209376616, "sharpe": 0.3754763482509915, "sharpe_excess": 0.3302917102198349, "max_drawdown": -0.1934945772770339, "total_return": 0.0890983730511703, "turnover": 9.043905356850294, "n_trades": 580}
cost_and_slippage_multiplier=2: {"cagr": 0.042203343733501875, "ann_vol": 0.17076939038395272, "sharpe": 0.3274155166783009, "sharpe_excess": 0.28341895022975183, "max_drawdown": -0.2192678125904962, "total_return": 0.07519701193076367, "turnover": 9.8645660548254, "n_trades": 600}
PARAM_COMBOS_TRIED: 4
BENCHMARK: SPY buy and hold, full period
IS: {"cagr": 0.054004500958381385, "ann_vol": 0.17075452789321074, "sharpe": 0.39338267575497565, "sharpe_excess": 0.34938674132552355, "max_drawdown": -0.21269679117498186, "total_return": 0.09664221330846567, "turnover": 9.868700258041722, "n_trades": 600}
OOS: {"cagr": 0.15679602868707643, "ann_vol": 0.1379729103976926, "sharpe": 1.1249460103461097, "sharpe_excess": 0.7857799434876501, "max_drawdown": -0.17977395657494866, "total_return": 0.5444231079903141, "turnover": 17.255326560999485, "n_trades": 1042}
FULL: {"cagr": 0.11762483242823385, "ann_vol": 0.15089361351424022, "sharpe": 0.8126319973144265, "sharpe_excess": 0.5990124882728193, "max_drawdown": -0.21269679117498186, "total_return": 0.6936795754312381, "turnover": 27.12402681904121, "n_trades": 1642}
BENCHMARK: {"cagr": 0.13553313820604784, "ann_vol": 0.1718537164506473, "sharpe": 0.8254474380708035, "sharpe_excess": 0.6377703368665217, "max_drawdown": -0.2449234010504281, "total_return": 0.8261732204250356, "turnover": 0.4995004995004995, "n_trades": 1}
```

## 主要问题

1. **中｜样本外的证据边界。** `README.md:7,31,35`，`strategy.py:335–360,368–380`。按时间切分，样本内的稳健性输入已截断，样本外延续主规格持仓。记录能说明运行时的参数隔离，但没有带时间戳的研究记录可确认窗口、特征和股票池规则在查看样本外结果前就已锁定。所引用的论文也在日志所列样本外起始日之后公开。将这段结果视为回顾式样本外评估。日志只给出全期 SPY 指标，无法据此比较同期样本外相对表现。[论文首次公开版本](https://arxiv.org/html/2308.07944)
2. **中｜行情完整性与退市处理。** `strategy.py:45–65,293–296`，`config.yaml:2`。单只股票有缺失行情时，程序中止全期回测。没有处理退市收益、合并对价或停牌后的退出。若数据源漏掉全市场同一天，程序也没有独立交易日历来检查，月份映射和滞后会按剩余数据行计算。本次股票池与历史披露相符，未发现按后续存续情况剔除原名单成分。
3. **中｜开盘成交模型偏理想化。** `strategy.py:116–120,228–251`，`README.md:26–27,39`。组合在各证券开盘价上估值、求量并成交，允许分数份额和立即动用卖出款。滑点按成交金额扣费，模型未区分开盘时点、可成交量或市场冲击。现金股息也按除息日开盘理论再投，可能早于实际到账；代码仅另外读取现金股息字段，非现金公司行动依赖供应商的价格处理。README 披露了这些简化的主要部分。
4. **低｜股票池排序口径的表述。** `README.md:24`，`config.yaml:2`。申报的 `Value` 是 OEF 持有该份额类别的美元价值，“普通股美元市值”容易被读成发行人总市值。按申报持仓价值排序并按发行人去重，前 50 家与配置逐一相符，Alphabet 选 A 类。[OEF 持仓原表](https://www.sec.gov/Archives/edgar/data/1100663/000175272421040681/NPORT_954089801871585.htm)
5. **低｜缓存读取兼容性。** `strategy.py:73–80`，`codex_rerun_logs/rerun_20261127_195035.log:1–2`。读取缓存时 `float_precision` 触发弃用告警，本次已回测且正常退出。升级依赖时需留意该读取选项的行为。

## 数据与滞后

- 唯一运行行情源是 yfinance 读取的 Yahoo Finance 免费公开日线开盘、收盘和现金股息，命中缓存时直接读相同字段。股票池来自 SEC 公开披露。策略的网络路径和配置中未见付费接口、CRSP、WRDS、PERMNO、加密货币行情请求、券商接口或真实下单代码（`strategy.py:33,38,68–113,290–298`，`config.yaml:2–4`，`README.md:24–25`）。[yfinance 数据源说明](https://ranaroussi.github.io/yfinance/)
- SEC 档案显示 OEF 持仓截至 2020-12-31，于 2021-02-25 接收。首笔模拟调仓在 2021-04-01 开盘，使用前一交易日收盘信号。后续月度信号同样只用当时的历史窗口。信号须晚于配置的披露日期，且成交滞后至少一个交易日（`config.yaml:5–10,24`，`strategy.py:206–222,299–310`）。[SEC 历史申报索引](https://data.sec.gov/submissions/CIK0001100663-submissions-006.json)
- 成本与滑点各为单边 5 bp，合计单边 10 bp，买卖各自按实际模拟成交名义额扣除。SPY 初次买入使用同一费率，现金余额收益为零，BIL 用于排序和超额夏普（`config.yaml:23–27`，`strategy.py:184–188,228–251,269–282,363–367`，`README.md:25–27`）。
- `RESULTS_JSON` 给出的实际样本内末日为 2022-12-30，样本外首日为 2023-01-03。样本外是连续回测的后段，沿用持仓及现金。官方运行逐日比较了从截断行情重建的样本内结果与全程回测的样本内前缀。原论文用标普 500 股票、训练期聚类及测试期 Markowitz 最小方差。本实现按月滚动聚类并等权，采用固定 OEF 子集和简化的持久性图像参数，差异已披露（`strategy.py:163–203,335–344,368–380`，`README.md:9–11,24,35`）。[论文方法与评估](https://arxiv.org/html/2308.07944#S4.SS1)

## 第二遍：滞后与幸存者偏差

- 沿执行链复查 `data_panel`、`total_return_prices`、`monthly_targets`、`simulate` 和 SPY 基准。行情缺口没有用旧报价填补或用未来报价回填，收益计算显式关闭填充。股息因子从除息日开盘向前累计，成交日收盘仅在当日成交后估值。特征和簇内评分只读截到信号日的窗口。聚类标签由该窗口得到，无未来训练标签或全样本标准化。主策略未发现按信号日收盘成交，SPY 首日开盘买入使用预定权重（`strategy.py:45–65,116–120,163–203,206–222,249–265,324–342,363–367`）。
- 股票池信号门槛按 SEC 申报日期检查，收益来自已收市数据。没有财报或宏观发布时间需要另作处理。除息以当日生效日期处理，历史供应商更正和分派公告的逐日版本未保留。截断前缀比较可检查策略计算中的跨分界依赖，无法检查数据供应商事后修订（`strategy.py:68–91,116–120,219–222,304–306,324–344`，`README.md:27,33–35`）。
- 固定池可由当时已公开的 OEF 快照生成，未使用事后指数成员名单或运行时按存续状态筛选。`META` 是同一只 Facebook A 类证券在数据商的连续代码，发行人更码时证券识别码不变。SPY、BIL 早于预热期成立，缓存开收盘价覆盖本次全部行情行，未发现基金成立前回填或期内退市。OEF 仅用于确定初始池。完整历史要求仍会限制策略对退市或缺失行情的适用范围（`config.yaml:2–10`，`strategy.py:45–65,219–222,293–306,363–367`，`README.md:24`）。[OEF 披露](https://www.sec.gov/Archives/edgar/data/1100663/000175272421040681/NPORT_954089801871585.htm) · [Meta 更码公告](https://investor.atmeta.com/investor-news/press-release-details/2022/Meta-Platforms-Inc.-to-Change-Ticker-Symbol-to-META-on-June-9/default.aspx) · [SPY 基金资料](https://www.ssga.com/us/en/intermediary/etfs/state-street-spdr-sp-500-etf-trust-spy) · [BIL 基金资料](https://www.ssga.com/us/en/intermediary/etfs/state-street-spdr-bloomberg-1-3-month-t-bill-etf-bil)

## 成交数量检查

**PASS。** `strategy.py:258–260` 只向成交函数传递当日开盘行、原持仓、现金、已滞后的目标权重和费率。`strategy.py:228–244` 用当日开盘价计算原敞口和可用资金，求解满足「目标资产总值加买卖费用等于可用资金」的剩余资产规模，再算卖出额、买入额和买后持仓份额。份额换算除以开盘价，所用总回报调整因子截至当日开盘（`strategy.py:116–120`）。成交日收盘只用于成交后的估值和日收益，`previous_value` 也仅为收益计算基数（`strategy.py:263–265`）。成交金额、份额和剩余目标规模均未使用成交日收盘或此后的价格。SPY 基准走同一开盘求量路径（`strategy.py:363–367`）。

## 参数敏感性

- 主要参数为 126 日滚动窗口、11 个 Ward 簇、每簇最多 2 只、等权、3 维嵌入、2 日延迟、5 日采样步长、12×6 图像网格（出生值上限 6、持续长度上限 3）、高斯带宽 0.30，以及月度调仓、1 个交易日的执行滞后和单边 10 bp 总摩擦（`config.yaml:11–30`，`strategy.py:163–225,249–251`）。
- 按官方样本内日志四舍五入，126 日主规格 CAGR 为 5.40%，超额夏普 0.349。窗口改为 105 日后二者为 2.33% 和 0.176，改为 147 日为 4.99% 和 0.330。成本和滑点双倍时为 4.22% 和 0.283。缩短窗口后，收益和风险调整后表现明显下降，且累计换手高于主规格；双倍摩擦也压缩收益。三个对照的样本内超额夏普仍为正（`codex_rerun_logs/rerun_20261127_195035.log:6–12`）。
- 日志共四组规格，只有窗口和执行成本做了单因素对照（`strategy.py:346–361`）。同一窗口同时决定嵌入点云和簇内排名，调整窗长会联动改变两者。网格、带宽和降采样也可改变 Ward 簇及其入选股票，边界处的归属可能不稳定。本次据官方日志和代码判断，未追加探针、调参或搜索样本外结果。

## 建议

1. 在研究记录中留存按时点生成的股票池、代码映射、参数冻结日期与数据快照，明确按 OEF 申报持仓价值排序。扩展样本前，加入交易日历完整性检查并明确停牌、退市及非现金公司行动处理。
2. 以同一股票池、成本和执行口径，在样本内对照等权及无聚类的滚动夏普选股，检查改善是否来自拓扑分组。先锁定规则，再以新的留出区间比较主策略和同区间 SPY。
