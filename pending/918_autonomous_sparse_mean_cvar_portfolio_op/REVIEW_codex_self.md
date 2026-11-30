# REVIEW（Codex 自审）— 918_autonomous_sparse_mean_cvar_portfolio_op

- 审查人：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）自审
- 说明：此次入库前审查为作者（Codex）自审，不是独立第三方审查。本会话未编写所审策略。
- 审查时间：2026-11-28 06:15:12 CET（Europe/Oslo）
- 结论：PASS
- 复跑：编排器在审查副本执行 `cd /workspace/codex_runs/quant_burn/review_runs/918_autonomous_sparse_mean_cvar_portfolio_op_self && /workspace/investment-system/strategies/.venv/bin/python strategy.py`，于 2026-11-28 06:10:59 CET（Europe/Oslo）开始，耗时 21 秒，退出码 0，状态为已回测。本会话复用该正式日志。日志路径为 `/workspace/codex_runs/quant_burn/review_runs/918_autonomous_sparse_mean_cvar_portfolio_op_self/codex_rerun_logs/rerun_20261128_061144.log`，实算 SHA-256 为 `035ab97ccbd29135f973059828c37ca81379082b2ae51d3e505ad512032e6148`，与 `backtest_results.md:8` 一致。`backtest_results.md:5–7` 列有原目录命令和日志路径，起始时刻、耗时与退出码相符，审查副本中的两份日志字节相同。

## 数字核对

`backtest_results.md:15–30` 与正式日志第 1–16 行逐字一致，包括 `RESULTS_JSON`。结构化摘要与各期指标行一致。策略在 IS、OOS 分别模拟成交 540、328 笔，全样本 868 笔，与 `backtest_results.md:9` 相符。每笔是超过计数阈值的单只 ETF 买入或卖出，区间换手也为正（`strategy.py:250–274`、`strategy.py:327–328`、`strategy.py:420–421`）。以下为日志原文摘录。

```text
DATA_FETCHED_AT: 2026-11-28T05:08:04+00:00
PRICE_ADJUSTMENT: Yahoo split-adjusted Open/Close, delayed cash distributions; dividend- and split-adjusted Adj Close returns for signals and BIL
ROBUSTNESS (IS only)
  cardinality_3: {"cagr": 0.060295782662347364, "ann_vol": 0.09364058234176315, "sharpe": 0.6722098777781167, "sharpe_excess": 0.6275721958406182, "max_drawdown": -0.1267613860737956, "total_return": 0.7941829954259465, "turnover": 72.78522514028137, "n_trades": 454, "mean_support_overlap": 0.9611111111111111, "solver_time_limits": 0}
  cardinality_5: {"cagr": 0.0708305744018356, "ann_vol": 0.09143176075554747, "sharpe": 0.7943514007089592, "sharpe_excess": 0.748411682985101, "max_drawdown": -0.10137757330799091, "total_return": 0.9803222577500159, "turnover": 67.07372180515044, "n_trades": 566, "mean_support_overlap": 0.9979166666666667, "solver_time_limits": 0}
  confidence_0.975: {"cagr": 0.07962343676861283, "ann_vol": 0.08858128193743521, "sharpe": 0.909344067080404, "sharpe_excess": 0.8619141953180945, "max_drawdown": -0.08982635519002458, "total_return": 1.148794609892556, "turnover": 65.28687428028454, "n_trades": 548, "solver_time_limits": 0}
  high_friction: {"cagr": 0.05680327871532698, "ann_vol": 0.09102067902020876, "sharpe": 0.6526281235687468, "sharpe_excess": 0.6066824211784821, "max_drawdown": -0.10355681255503335, "total_return": 0.7360437293061, "turnover": 68.57005220159925, "n_trades": 540}
PARAM_COMBOS_TRIED: 5
OFFICIAL_SOLVER_TIME_LIMITS: IS=0 OOS=0
IS: {"cagr": 0.0713748273828787, "ann_vol": 0.0909359234890071, "sharpe": 0.8037772103810403, "sharpe_excess": 0.7576100037512824, "max_drawdown": -0.10029524492729014, "total_return": 0.9903943053072917, "turnover": 68.61914939305547, "n_trades": 540}
BENCHMARK_SPY_IS: {"cagr": 0.12396805976963021, "ann_vol": 0.1385185344633526, "sharpe": 0.9132659337247478, "sharpe_excess": 0.8827585167749747, "max_drawdown": -0.18130825857670063, "total_return": 2.211693408460864, "turnover": 0.9990007495003125, "n_trades": 1}
OOS: {"cagr": 0.11861436913700385, "ann_vol": 0.11538961255338302, "sharpe": 1.029373073519953, "sharpe_excess": 0.8025963826198546, "max_drawdown": -0.13803538852009334, "total_return": 0.9557334230911074, "turnover": 38.76719210205885, "n_trades": 328}
BENCHMARK_SPY_OOS: {"cagr": 0.13234213121316163, "ann_vol": 0.18249423601169107, "sharpe": 0.7726681814590854, "sharpe_excess": 0.6291834784715186, "max_drawdown": -0.30175332834232704, "total_return": 1.103823056942177, "turnover": 0.0, "n_trades": 0}
FULL: {"cagr": 0.0888395557697561, "ann_vol": 0.1007929691497301, "sharpe": 0.895036593934709, "sharpe_excess": 0.771783868456664, "max_drawdown": -0.13803538852009345, "total_return": 2.892680668019673, "turnover": 107.38634149511432, "n_trades": 868}
BENCHMARK_SPY_FULL: {"cagr": 0.1270989754271672, "ann_vol": 0.1564317554719928, "sharpe": 0.8434308345247405, "sharpe_excess": 0.7638698785816412, "max_drawdown": -0.3017533283423268, "total_return": 5.7568346445491345, "turnover": 0.9990007495003125, "n_trades": 1}
```

## 主要问题

1. **严重度 中｜存续基金筛选偏差。** 组合在 IS 与 OOS 均使用事后选定的固定基金池，缺少评估开始前留存的名单或可按当时信息执行的纳入与退出规则。全期报价完整性要求会直接拒绝上市较晚、停牌缺价或退市后缺价的标的。这一限制已披露，绩效受其影响的方向和幅度未知。`config.yaml:2`、`strategy.py:104–120`、`strategy.py:343–358`、`README.md:34`。
2. **严重度 中｜分派与开盘成交简化。** 普通分派按除息日前持仓入应收，以统一延迟代替实际支付日。缓存把 XLF 的 2016 年实物分派记作拆股，回测沿用供应商价格单位，未单列收到的 XLRE 份额及其后续价值。开盘模型允许碎股和同次卖出所得全额用于买入，流动性、市场冲击、部分成交及实际结算均未建模。`strategy.py:115–133`、`strategy.py:250–307`、`README.md:36–37`。[基金招募说明书补充公告](https://www.sec.gov/Archives/edgar/data/1064641/000119312516719418/R2.htm)
3. **严重度 低｜缺失整日的校验缺口。** 程序检查首尾覆盖、日期排序及在表报价，未与交易所日历核对预期交易日。若供应商漏掉整行，程序仍可能继续，下一行涨跌会跨越多个交易日，月初成交也可能移至下一条记录。当前审查未确认快照存在整日漏报。`strategy.py:104–144`、`README.md:24`。
4. **严重度 低｜论文对照指标的分母不同。** 原论文以较低基数设定当期实际入选数为分母。代码用两组当期实际入选数的最小值，基数约束为上限时，两种口径可能不同。README 已说明核心实现差异，即改用 ETF 日收益、整数基数限制与分段线性惩罚，并重新定标收益项。作者 MATLAB 热身分支确实在均值中包含被评估月，本实现的滚动切片截止在成交前。`strategy.py:147–212`、`strategy.py:237–245`、`strategy.py:332–338`、`README.md:9–15`、`README.md:39`。[论文第 4.1 节](https://arxiv.org/html/2405.08047v1#S4.SS1) [作者的滚动回测代码](https://raw.githubusercontent.com/linyizun2024/ASMCVaR/main/Codes_for_Experiments_in_Paper/PALMstrategy.m)

## 数据与滞后

- 数据路径仅使用 Yahoo Finance 免费公开 ETF 日线及其本地快照。`yfinance` 会话只允许对 Yahoo 图表端点发出匿名 GET 请求并禁止重定向。配置只有 ETF 代码，其中 SPY 是买入持有基准，BIL 只用于计算超额 Sharpe。未发现 CRSP、WRDS、PERMNO、付费接口、加密货币取数、经纪商接口或下单代码。`config.yaml:2–4`、`strategy.py:39–100`、`strategy.py:313–325`、`strategy.py:343–359`、`strategy.py:407–410`。
- IS 为 2010-01-04 至 2019-12-31，OOS 从 2020 年首个交易日延续至 2025-12-31，并承接 IS 持仓和现金。变体只在 IS 上计算。正式 OOS 权重仍逐月使用截至信号日的历史，模型参数直接来自配置，代码没有按变体结果择优的分支。README 声明正式设定在查看结果前固定，本次材料能确认实现的数据切分与参数使用顺序，缺少能证明设定时间的同期记录。`config.yaml:5–9`、`strategy.py:237–245`、`strategy.py:359–375`、`strategy.py:383–419`、`README.md:28–35`。
- 每边费用和滑点各 5 bps，分别乘入买入支出和卖出收入，扣除摩擦后求解非负现金余额。SPY 初次买入使用相同摩擦。信号使用复权收盘价计算的日收益，未使用有独立发布时点的财报或宏观序列。分派以除息日入应收，至少 90 个日历日后才进入可动用现金。`config.yaml:10–14`、`strategy.py:123–133`、`strategy.py:250–307`、`strategy.py:407–410`、`README.md:21–23`。

## 第二遍：滞后与幸存者偏差

- **执行时点与标签。** 月末收盘作为信号时点，`fill = signal + lag` 且 `lag_sessions: 1`，下一交易日开盘调仓。`iloc` 的右端点为 `signal + 1`（不含），优化只读取信号日及更早的同期历史收益情景，没有前瞻标签。当日收盘价只用于成交后的估值，估值结果不进入后续成交预算。`config.yaml:11`、`strategy.py:136–144`、`strategy.py:237–245`、`strategy.py:290–310`。
- **补值与发布时间。** `Open`、`Close`、`Adj Close` 的缺失值会触发报错，`pct_change(fill_method=None)` 禁用价格填充。资本利得分派的零值补齐只用于事件字段。晚于两端的共同乘法复权因子在相邻价格比值中抵消，当前快照仍无法追溯供应商逐日发布时间和事后修订。分派在成交后才按期初持仓记录，当天分派不会资助开盘买入。`strategy.py:94–99`、`strategy.py:115–133`、`strategy.py:290–307`、`README.md:23`、`README.md:36`。[Yahoo 复权收盘口径](https://help.yahoo.com/kb/SLN28256.html)
- **上市、退市与成分。** 当前入选基金在预热起点前均已成立，缓存首行日线已有这些基金的正报价。代码无上市纳入、退市清算或退市后现金回收规则。XLRE、XLC 在评估期内成立后也未加入。策略直接用各 ETF 历史行情，不把今天的指数成分股回填到过去。事后依赖全期存续与覆盖的筛选不能在评估期初按同样信息执行。`config.yaml:2–9`、`data_cache/yahoo_f1adf140d62832ee4659.csv:5`、`strategy.py:104–120`、`strategy.py:343–375`、`README.md:34`。[State Street 行业基金成立日期](https://www.ssga.com/library-content/pdfs/etf/us/target-a-lower-cost-of-ownership-with-sector-etfs.pdf) [iShares 基金成立日期](https://www.ishares.com/us/products/etf-investments) [GLD 基金资料](https://www.ssga.com/us/en/individual/etfs/spdr-gold-shares-gld)

## 成交数量检查

**通过。** `simulate` 把成交日 `open_row`、已有份额、可动用现金和滞后目标权重传给 `opening_fill`。旧仓市值按 `positions * opens` 计算，二分求解扣费后目标总市值 `low`，交易名义额为 `low * target - existing`，新份额为 `low * target / opens`。`close_row` 只在成交后用于净值计算。目标份额、买卖名义额及剩余现金都不依赖成交日收盘价或更晚价格。`strategy.py:250–274`、`strategy.py:293–309`。

## 参数敏感性

- 主要参数是 252 日滚动窗口、99% CVaR、最多 4 只、单只上限 40%、月收益目标 2%（按 21 个交易日换算）、收益偏差与 CVaR 定标下限 2.5 bps、平方惩罚 16 段。执行参数包括月度调仓、滞后 1 个交易日、费用和滑点各 5 bps 每边、分派现金延迟 90 日。混合整数求解还受相对间隙和单次时限约束。`config.yaml:10–31`、`strategy.py:147–168`、`strategy.py:195–234`。
- 正式 IS 的 CAGR 为 7.14%，Sharpe 为 0.804。基数上限设为 3 时，分别为 6.03% 和 0.672。设为 5 时，分别为 7.08% 和 0.794。两项入选重叠约为 96.11% 和 99.79%，可说明较小集合大体被覆盖，但无法说明权重接近或换手相近。`strategy.py:332–338`、正式日志第 4–5、10 行。
- 置信水平改为 97.5%，IS CAGR 为 7.96%，Sharpe 为 0.909，收益惩罚的定标也随等权 CVaR 变化。99% 设定在当前窗口里只给最差两日及第三差日的一部分权重，容易受少数极端情景影响。费用和滑点同时升为每边各 15 bps 时，IS CAGR 降至 5.68%，Sharpe 降至 0.653。现有证据表明结果对尾部设定与摩擦较敏感。`strategy.py:155–179`、`strategy.py:401–405`、正式日志第 6–10 行。
- 日志共报告五项配置，正式设定 IS、OOS 的求解超时计数均为零。现有变体未覆盖窗口、权重上限、收益目标、滞后或分派日期假设。本次仅复用正式日志进行敏感性判断，未增加探测或用 OOS 选参。`config.yaml:15–31`、`strategy.py:383–412`、正式日志第 8–9 行。

## 建议

- 按历史时点记录基金资格、上市与退出，保留退市及清算资料。用交易所日历核对缺失整日，以当时可取得的行情及分派公告交叉检查关键企业行动，尤其是 XLF 的实物分派。
- 补充资料快照与参数固定的时间记录。后续若做敏感性检查，可在 IS 检查窗口、权重上限、收益目标以及从开盘确认到成交的延迟，同时报告入选集合、权重变化和换手。
