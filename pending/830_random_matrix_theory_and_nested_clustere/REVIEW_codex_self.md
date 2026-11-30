# REVIEW（Codex 自审）— 830_random_matrix_theory_and_nested_clustere

- 审查人：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）自审
- 说明：此次入库前审查为作者（Codex）自审，不是独立第三方审查。
- 审查时间：2026-11-28 04:01:22 CET（Europe/Oslo）
- 结论：PASS
- 复跑：`cd /workspace/codex_runs/quant_burn/review_runs/830_random_matrix_theory_and_nested_clustere_self && /workspace/investment-system/strategies/.venv/bin/python strategy.py`。编排器记录开始于 2026-11-28 03:57:52 CET（Europe/Oslo），退出码 0，耗时 5 秒。日志路径为 `/workspace/codex_runs/quant_burn/review_runs/830_random_matrix_theory_and_nested_clustere_self/codex_rerun_logs/rerun_20261128_035818.log`。实算 SHA-256 为 `55a4a094b4fec0d2e6bb7a282be4593f8bde3cd4efdd08e28194fbb89114d8dd`，与任务给定值和 `backtest_results.md:8` 一致。本会话复用该官方日志，未另启回测。开始时间、退出码和耗时与 `backtest_results.md:6` 一致。`backtest_results.md:5–7` 记录的运行目录和归档路径与编排器给出的副本路径有别，副本内的归档日志 `logs/run_20261128_035752.log` 与复跑日志逐字节相同。

## 数字核对

`backtest_results.md:15–32` 的完整日志区块与官方复跑日志逐字节相同。策略各段的指标及全样本基准与 `RESULTS_JSON` 对应字段一致。IS 676 笔加 OOS 688 笔等于全样本 1,364 笔，与 `backtest_results.md:9` 一致。计数来自模拟中超过阈值的标的成交 (`strategy.py:267–279`、`strategy.py:388–393`)。OOS 中，策略波动率与回撤幅度均低于同池等权基准，年化收益、夏普和超额夏普也均低于基准。

```text
ROBUSTNESS (IS ONLY)
IS default: {"cagr": 0.03642509571354724, "ann_vol": 0.04157974579211033, "sharpe": 0.8813009391161728, "sharpe_excess": 0.867293412698016, "max_drawdown": -0.08031246076873888, "total_return": 0.33081714534555107, "turnover": 2.944719276725206, "n_trades": 676}
IS lookback_sessions=210: {"cagr": 0.03948630145217913, "ann_vol": 0.04116051285304849, "sharpe": 0.9615179812678291, "sharpe_excess": 0.9474387280611457, "max_drawdown": -0.07649260636668698, "total_return": 0.3625421326910996, "turnover": 3.6807978277391236, "n_trades": 697}
IS lookback_sessions=294: {"cagr": 0.03896315241747672, "ann_vol": 0.041619725629646734, "sharpe": 0.939268552795999, "sharpe_excess": 0.9251188953493349, "max_drawdown": -0.08061463788413037, "total_return": 0.35707403539613036, "turnover": 2.8154005131677127, "n_trades": 679}
IS sample_covariance: {"cagr": 0.04022890604372731, "ann_vol": 0.042204772816760924, "sharpe": 0.9556830071205759, "sharpe_excess": 0.9416094870837621, "max_drawdown": -0.08750111515752179, "total_return": 0.3703371356347558, "turnover": 2.5932394358479263, "n_trades": 769}
IS friction_multiplier=2: {"cagr": 0.03337691050556324, "ann_vol": 0.04163155616820072, "sharpe": 0.8094974740942352, "sharpe_excess": 0.7957501462842582, "max_drawdown": -0.08037039945518332, "total_return": 0.29987107966602333, "turnover": 2.9439497532241883, "n_trades": 676}
STRATEGY_IS: {"cagr": 0.03642509571354724, "ann_vol": 0.04157974579211033, "sharpe": 0.8813009391161728, "sharpe_excess": 0.867293412698016, "max_drawdown": -0.08031246076873888, "total_return": 0.33081714534555107, "turnover": 2.944719276725206, "n_trades": 676}
BENCHMARK_IS (monthly equal weight): {"cagr": 0.0928608476637498, "ann_vol": 0.10198045937820896, "sharpe": 0.921915701839126, "sharpe_excess": 0.9157051068469075, "max_drawdown": -0.12698163837688914, "total_return": 1.032637032321384, "turnover": 0.40602318520798286, "n_trades": 1920}
STRATEGY_OOS: {"cagr": 0.012110622443484376, "ann_vol": 0.055743502887539736, "sharpe": 0.2438452063251336, "sharpe_excess": -0.19179198873021688, "max_drawdown": -0.18023093205673657, "total_return": 0.10082968888215338, "turnover": 2.5924292631093344, "n_trades": 688}
BENCHMARK_OOS (monthly equal weight): {"cagr": 0.08358324648727922, "ann_vol": 0.1276160174569468, "sharpe": 0.6932094117521828, "sharpe_excess": 0.5027895964959548, "max_drawdown": -0.2688443489268011, "total_return": 0.8976081704257157, "turnover": 0.31884627306125535, "n_trades": 1920}
STRATEGY_FULL: {"cagr": 0.024201750461254168, "ann_vol": 0.0491700137856713, "sharpe": 0.5109670316166165, "sharpe_excess": 0.2588397944295667, "max_drawdown": -0.18023093205673213, "total_return": 0.4650030240698011, "turnover": 2.768661817137354, "n_trades": 1364}
BENCHMARK_FULL (monthly equal weight): {"cagr": 0.08821446560759183, "ann_vol": 0.11549104680214312, "sharpe": 0.790038604931493, "sharpe_excess": 0.6823053680098927, "max_drawdown": -0.2688443489268013, "total_return": 2.8571486400429147, "turnover": 0.3624563933772003, "n_trades": 3840}
LOOK_AHEAD_CHECK: historical close windows, lagged open fills, effective-date distributions, split-normalized ratios, exact IS prefix, IS-only variants
PARAM_COMBOS_TRIED: 5
已回测
```

## 主要问题

1. **严重度 中｜资产池存在幸存者和选择偏差。** `config.yaml:2–23`、`strategy.py:130–145`、`strategy.py:308–315`、`README.md:43`。回顾性指定存续 ETF，并要求全部标的与 BIL 交易日完全相同。历史上退出的基金及当期候选名单未纳入，策略和同池基准都受此限制，样本外绩效的解释限于这份资产池。
2. **严重度 中｜除息日开盘即再投资。** `strategy.py:137–150`、`strategy.py:267–277`、`README.md:26`、`README.md:44–45`。模型把除息分配即时折成原持仓开盘市值，因而在分配支付前就可影响当日调仓预算。自动再投资的单独换手和摩擦未入账。缓存中存在除息与月初开盘调仓同日的记录（`data_cache/HYG_20080101_20260101_daily.csv:527`），实际影响取决于当时持仓。快照仅记录抓取时间，缺少逐事件公告、修订和支付时间。
3. **严重度 低｜README 所述检查缺少随跑证据。** `README.md:34`、`strategy.py:241–258`、`strategy.py:382–400`。程序求解扣摩擦后的预算并限制现金下界，正式入口显式断言的是完整运行的 IS 前缀与截断运行逐项相等。逐笔资金守恒断言及修改成交日收盘价的测试未见于交付脚本或官方日志。
4. **严重度 低｜结果元数据有两处命名差异。** `config.yaml:1` 的策略 ID 在 `830_` 后多一个空格并传入 `RESULTS_JSON`（`strategy.py:403–410`）。`backtest_results.md:4` 所列审查文件名与本次要求的 `REVIEW_OUT.md` 不同。

论文方法对照见 `README.md:7–11`、`README.md:46`、`strategy.py:154–221`。实现保留最小生成树、倒数边权、归一化拉普拉斯谱聚类和两层配置。论文使用墨西哥标的、周频窗口，比较 Tracy–Widom 过滤与 Ledoit–Wolf 收缩。此处使用美国 ETF、日频窗口、MP 上缘及显式纯多头约束，并限制候选簇数、归一化谱嵌入。README 已披露核心差异。[论文第 2、3.2、4、5 节](https://arxiv.org/pdf/2306.05667)

## 数据与滞后

- 唯一行情源为免费的公开 Yahoo Finance 日线及公司行动，经 yfinance 解析。命中缓存读取 CSV，缺缓存时匿名请求仅指向其图表端点。当前配置仅获取美国 ETF 和 BIL。代码没有 CRSP、WRDS、PERMNO、加密货币数据抓取、付费 API 或券商下单路径。BIL 同时提供日历，其同期收益只用于汇总超额夏普（`config.yaml:2–23`、`strategy.py:48–111`、`strategy.py:130–150`、`strategy.py:285–299`、`strategy.py:379–391`）。
- 每边费用 5 bps、滑点 5 bps，合计每边按成交金额扣 10 bps。买入预算来自现金和扣费后卖出所得。滑点折为线性金额扣减，成交使用开盘报价，开盘容量、部分成交、动态冲击和结算时差未建模（`config.yaml:33–36`、`strategy.py:241–258`、`strategy.py:325–336`、`README.md:25`、`README.md:44`）。
- 缓存日历与说明一致，IS 为 2010-01-04 至 2017-12-29，OOS 为 2018-01-02 至 2025-12-31。变体只在 IS 截断数据和预热期运行，完整运行使用原配置，OOS 承接 IS 的收盘仓位。程序核对 IS 前缀逐日一致。该划分是在同一资产池上回顾性设定的，现有材料无法确定配置形成前看过哪些历史结果（`config.yaml:24–28`、`strategy.py:343–391`、`README.md:24`、`README.md:37–43`）。

## 第二遍：滞后与幸存者偏差

- **信号与成交。** 单独复读行情处理、信号切片和开盘撮合。窗口以新月首个交易日索引为排除上界，最后输入是上月末收盘收益。默认 `lag_sessions=1` 时，成交索引为 `month_start - 1 + lag`，即下一交易日开盘。聚类标签仅取自这个历史窗口，无前瞻监督标签。报价按日期排序、校验同历和有效性，`shift(1)` 只取前一交易日收盘，无前填、后填或插值。未使用财报或宏观数据。历史行情和除息金额采用当前快照，逐事件公告及修订在当时是否可知无法由该快照逐笔核验（`config.yaml:33–36`、`strategy.py:105–110`、`strategy.py:120–151`、`strategy.py:212–237`、`strategy.py:267–279`、`strategy.py:325–336`）。
- **资产资格。** 逐文件核对后，所选 ETF 和 BIL 的缓存从 2008-01-02 起已有同日历的有效开收盘报价，覆盖预热和两段评估期。当前样本未见为晚成立 ETF 回填行情。代码没有按事后指数成分选入成分股，也没有逐期的 ETF 准入、清盘、退市及退出结算规则。全期同历的约束依赖后来能否持续取到报价，缓存覆盖无法证明这份固定名单当时就已确定（`config.yaml:2–28`、`strategy.py:84–93`、`strategy.py:125–145`、`strategy.py:308–315`、`README.md:43–45`）。

## 成交数量检查

**PASS。** 模型直接求成交金额。对成交日 `t`，将前收盘持仓市值乘以 `(Open_t + Distribution_t) / Close_{t-1}` 得到开盘持仓市值，再用滞后目标、现有现金和摩擦解出投资总额。目标残余金额为该总额乘目标权重后减去已有开盘持仓市值，对应份额按 `Open_t` 折算。开盘成交完成后才用 `Close_t / Open_t` 更新收盘持仓市值，成交名义金额和对应份额均无对成交日收盘或更晚价格的依赖。除息再投仍沿用上述开盘简化（`strategy.py:137–150`、`strategy.py:224–237`、`strategy.py:241–258`、`strategy.py:267–279`）。

## 参数敏感性

- 主参数为月度调仓、252 个交易日窗口、单位噪声方差的 MP 上缘、2 至 6 簇、K-means 种子 830、两层纯多头最小方差、一个交易日滞后，以及每边 5 bps 费用和 5 bps 滑点。窗口长度同时改变历史样本和 MP 截断点。相关矩阵的小变化也可能改变最小生成树边和谱间隙选出的簇数，两层优化共享同一窗口的估计误差（`config.yaml:29–39`、`strategy.py:154–237`）。
- 官方日志的五组比较限于 IS。默认年化收益约 3.64%、夏普 0.881。210 日和 294 日窗口分别约为 3.95%／0.962 和 3.90%／0.939，年化双边换手也从默认的约 2.94 倍变为 3.68 倍和 2.82 倍。关闭去噪后约为 4.02%／0.956，最大回撤从约 −8.03% 加深至 −8.75%。该消融同时改变聚类输入和优化协方差。摩擦加倍后约为 3.34%／0.809。现有对照显示窗口长度会同时改变风险调整收益和换手，样本内表现未体现去噪带来的年化收益或夏普提升（`codex_rerun_logs/rerun_20261128_035818.log:3–8`、`strategy.py:352–369`）。
- 官方日志未覆盖簇上限、随机种子、执行滞后或资产池的敏感性。默认 OOS 超额夏普约为 −0.192，样本内的窗口和摩擦结果仅支持该段、该资产池下的局部判断。本次依据官方日志和代码评估，未加跑敏感性探针或重新选参（`codex_rerun_logs/rerun_20261128_035818.log:4–12`、`strategy.py:371–391`）。

## 建议

- 保留固定池结果的适用范围和 OOS 表现说明。若要评估整个 ETF 候选集，预先写明逐期入池规则，并保留当时的候选名单、终止报价和清算记录。
- 在回归检查中扰动成交日收盘价，逐笔比较开盘成交金额或份额，并断言扣费后资金守恒。若要衡量可用现金约束，分别记除息应收和支付到账，再计提实际再投资的换手与摩擦。同步统一结果中的策略 ID 和审查文件名。
