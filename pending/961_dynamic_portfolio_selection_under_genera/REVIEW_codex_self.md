# REVIEW（Codex 自审）— 961_dynamic_portfolio_selection_under_genera

- 审查人：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）自审
- 说明：此次入库前审查为作者（Codex）自审，不是独立第三方审查。本次由另一 Codex 会话审读，当前会话未编写该策略副本。
- 审查时间：2026-11-28 15:18:37 CET（Europe/Oslo）
- 结论：PASS
- 复跑：复用编排器在字节副本上的官方复跑，本会话未另跑策略。命令为 `cd /workspace/codex_runs/quant_burn/review_runs/961_dynamic_portfolio_selection_under_genera_self && /workspace/investment-system/strategies/.venv/bin/python strategy.py`。2026-11-28 14:46:33 CET（Europe/Oslo）开始，耗时 5 秒，退出码 0。日志为 `/workspace/codex_runs/quant_burn/review_runs/961_dynamic_portfolio_selection_under_genera_self/codex_rerun_logs/rerun_20261128_151512.log`，实算 SHA-256 为 `bff742871cf609b656dc525395d73124fc6fbc442723c70cc55f173a7db02af3`。`backtest_results.md:5` 和 `backtest_results.md:7` 所列为原目录命令及日志路径。其运行时间、退出码、哈希和内嵌日志均与提供的复跑记录一致，副本内的归档日志也与复跑日志逐字节相同。

## 数字核对

`backtest_results.md:15` 起的整个日志代码块与官方日志逐字节相同，包括仅限 IS 的变体、正式结果、SPY 基准和 `RESULTS_JSON`。全样本逐腿成交 85 笔，等于 IS 的 43 笔加 OOS 的 42 笔。全期有 42 次 SPY 非零模拟成交，代码直接计数非零 `risky_fill`，零次会中止运行（`strategy.py:244`、`strategy.py:271`、`strategy.py:319`）。关键行原文如下。

```
PARAM_COMBOS_TRIED: 6
已回测 · 确有交易 · SPY fills: 42
IS: {"cagr": 0.08591020753238743, "ann_vol": 0.13364918541286613, "sharpe": 0.6837499924488889, "sharpe_excess": 0.6664422760091828, "max_drawdown": -0.19351847234803587, "total_return": 1.2770417715292846, "turnover": 1.7744273997143476, "n_trades": 43}
BENCHMARK SPY IS: {"cagr": 0.12993854381144487, "ann_vol": 0.16463500697813976, "sharpe": 0.8246027686281617, "sharpe_excess": 0.80976659772311, "max_drawdown": -0.2713170030935491, "total_return": 2.386149222734779, "turnover": 0.10010892804789974, "n_trades": 1}
OOS: {"cagr": 0.09269952009710214, "ann_vol": 0.16869641259611656, "sharpe": 0.6103254575281023, "sharpe_excess": 0.4604127151516242, "max_drawdown": -0.3372273754869106, "total_return": 0.8573516815558011, "turnover": 2.6712861332562863, "n_trades": 42}
BENCHMARK SPY OOS: {"cagr": 0.17223969091307634, "ann_vol": 0.19775918282342786, "sharpe": 0.9029575953567746, "sharpe_excess": 0.7749890788098683, "max_drawdown": -0.33722737548691084, "total_return": 2.0340271018741722, "turnover": 0.0, "n_trades": 0}
FULL: {"cagr": 0.0886995628428191, "ann_vol": 0.14905724001090476, "sharpe": 0.6450391382901641, "sharpe_excess": 0.5661191149101903, "max_drawdown": -0.3632395549389017, "total_return": 3.2292673633227436, "turnover": 2.143574118852283, "n_trades": 85}
BENCHMARK SPY FULL: {"cagr": 0.1471616273694496, "ann_vol": 0.17899525218648343, "sharpe": 0.8568882489056611, "sharpe_excess": 0.7907376988560966, "max_drawdown": -0.33722737548691095, "total_return": 9.27366851276752, "turnover": 0.05890413072229087, "n_trades": 1}
```

## 主要问题

1. **严重度 中 · 分派可用时间与开盘模拟。** 既有持仓在除息日开盘按分派金额立即再投资，随后可用这部分仓位调仓，隐含资金早于实际支付日可用。缓存没有首次公告时间，无法逐笔确认除息金额在开盘前已知。成交还假设两腿能按各自记录的开盘价同时完成，固定滑点只近似成交摩擦。见 `strategy.py:90`、`strategy.py:105`、`strategy.py:229`、`README.md:31`、`README.md:43`、`README.md:44`。[State Street 历史分派及支付日](https://www.ssga.com/us/en/individual/resources/documents/etf-dividend-distributions)
2. **严重度 中 · 回顾性样本外与标的选择。** OOS 为 2019-01-02 至 2025-12-31，是同一组合路径的时间留出段。论文第 2 版于 2024 年公开，晚于 OOS 起点。仅用 IS 跑变体这一点有代码支持，材料未提供研究规则和标的名单在 OOS 起点前冻结的证据。事后固定 SPY/BIL 也保留基金层面的存续选择偏差。见 `config.yaml:2`、`config.yaml:8`、`strategy.py:275`、`strategy.py:308`、`strategy.py:317`、`README.md:39`、`README.md:40`。[arXiv 版本历史](https://arxiv.org/abs/2401.08323v2)
3. **严重度 低 · 交易日历完整性。** 发现已有行缺少有效开收盘价时会报错，但只检查日期有序、唯一及关键端点。两只 ETF 同时缺失整行可通过检查，使月初成交或信号滞后相对交易所日历偏移。此次确认缓存中的行有序且双方开收盘价为正，未逐日对照交易所日历。见 `strategy.py:86`、`strategy.py:96`、`strategy.py:177`、`strategy.py:303`、`README.md:44`。
4. **严重度 低 · 文档口径。** `README.md:42` 写「月底集中调仓」，可按 `README.md:23` 和 `strategy.py:177` 改为当月首个有报价的交易日开盘调仓。`README.md:15` 将信号归于论文，滚动估计与 ETF 调仓规则属于 `README.md:9` 和 `README.md:10` 所述的实证适配。`backtest_results.md:4` 引用的审查文件名也与本次交付的 `REVIEW_OUT.md` 不同。

## 数据与滞后

- 正式配置仅用 SPY、BIL。已有缓存优先，缺失时唯一行情下载路径为 `yfinance.download` 的免费公开 Yahoo Finance 日线与公司行动。代码没有付费数据或凭证依赖，没有 CRSP、WRDS、PERMNO、加密资产抓取、券商接口或下单代码。缓存抓取时间与日志一致。正式路径取开盘、收盘和分派，检查拆股字段，计算不使用 `Adj Close`。缓存中 BIL 反向拆股前收盘与当日开盘已经处于同一拆股调整口径。见 `config.yaml:2`、`strategy.py:42`、`strategy.py:55`、`strategy.py:71`、`strategy.py:88`、`strategy.py:102`。[yfinance 数据源说明](https://github.com/ranaroussi/yfinance/blob/main/README.md?plain=1)
- 正式区间 2009-01-02 至 2025-12-31，IS 截至 2018-12-31，之后沿用持仓及此前可见历史计算 OOS。SPY 基准按首日开盘建仓并收一次费用，BIL 为超额夏普参考。每条显式买卖腿按开盘成交名义金额计 2 bp 成本与 3 bp 滑点，初始资金先预留摩擦，后续以净卖出所得支付买入及费用。分派的隐含再投资未单列成交或另扣摩擦。见 `config.yaml:5`、`config.yaml:17`、`strategy.py:201`、`strategy.py:224`、`strategy.py:235`、`strategy.py:249`、`strategy.py:275`、`strategy.py:295`、`strategy.py:322`、`README.md:22`、`README.md:43`。
- 论文第 2 版式 (4.1) 的对数效用阈值方程及式 (4.2) 的常系数解与实现相符。论文第 4.1 节以单风险资产 Black–Scholes 模型做数值实验。代码在此基础上用 SPY 相对 BIL 的滚动收益估计漂移和方差，采用滚动三年期限、月初调仓及多头权重约束。见 `strategy.py:119`、`strategy.py:138`、`strategy.py:182`、`README.md:8`、`README.md:10`。[论文第 2 版](https://arxiv.org/pdf/2401.08323v2)

## 第二遍：滞后与幸存者偏差

- **价格与标签时序。** 沿执行路径从 `fill_rows` 向前追到 `signal_rows = fill_rows - lag`。滞后至少一行，正式值为一行。尾随窗口在信号日收盘结束，下一交易日开盘才使用目标。旧仓先以当日开盘及前收盘更新，成交之后才乘当日开收盘收益。没有同收盘信号及成交、前填或后填报价、居中窗口或未来收益标签。见 `config.yaml:12`、`strategy.py:96`、`strategy.py:105`、`strategy.py:168`、`strategy.py:180`、`strategy.py:182`、`strategy.py:229`、`strategy.py:241`。
- **公告滞后。** 路径没有宏观或财报发布序列。前收盘数据与开盘价的使用顺序符合模拟时间。公司行动只有除息日期口径，未按首次公告时间或支付日期延迟处理。历史快照可能含事后补录，无法确认每笔分派金额的当时可得性。见 `strategy.py:71`、`strategy.py:90`、`strategy.py:105`、`README.md:31`、`README.md:44`。
- **标的存续。** 发行方记载的成立日为 SPY 1993-01-22、BIL 2007-05-25，均早于 2007-06-01 预热起点。缓存中两只 ETF 都有覆盖正式区间的报价，无需上市前回填。模拟对象为 ETF 本身，无成分股重构、当前指数名单反套或动态选股。两只基金在起点已可被事前指定。材料未记录同期的选择依据，代码也无退市或替换规则，完整历史来自事后固定的存续组合。见 `config.yaml:2`、`config.yaml:6`、`strategy.py:286`、`strategy.py:301`、`README.md:39`。[SPY 发行方资料](https://www.ssga.com/us/en/intermediary/etfs/state-street-spdr-sp-500-etf-trust-spy) · [BIL 发行方资料](https://www.ssga.com/us/en/intermediary/etfs/state-street-spdr-bloomberg-1-3-month-t-bill-etf-bil)

## 成交数量检查

**PASS。** 首日各腿成交名义金额由单位资金、滞后目标与费率决定。以后调仓先按 `(当日开盘价 + 当日每份分派) / 前收盘价` 更新旧仓价值，再从该开盘价值和目标权重计算差额、卖腿金额及扣费后的买腿金额。代码以名义金额记账，若换算为份额，分母为当日开盘价。`intraday[day]` 中的当日收盘价在成交和资金约束检查之后才用于估值。因而只变动当日收盘价会改变当天收盘财富和后续路径，当天成交金额及隐含份额保持相同。除息金额的时点假设见第二遍检查。见 `strategy.py:105`、`strategy.py:180`、`strategy.py:195`、`strategy.py:204`、`strategy.py:224`、`strategy.py:229`、`strategy.py:235`、`strategy.py:241`。

## 参数敏感性

- 主参数为 252 个交易日的回看窗口及年化因子、1 个交易日信号滞后、三年期限、`β=0.5`、`δ=0.9`。月初频率、股票权重限于 `[0, 1]` 和每腿 5 bp 摩擦也直接影响结果。正式日志的 6 组含正式参数、4 组单变量邻近值（`β=0.35/0.65`、`δ=0.85/0.95`）及 `β=0` 的期望效用对照。变体输入止于 IS 末日。见 `config.yaml:10`、`config.yaml:20`、`strategy.py:138`、`strategy.py:177`、`strategy.py:299`、`strategy.py:308`。
- 由官方日志四舍五入，正式 IS 的 CAGR、夏普和年化换手分别为 8.59%、0.684、177.44%。4 组邻近值的 CAGR 为 8.35% 至 8.75%，夏普为 0.671 至 0.692，年化换手为 168.19% 至 190.24%，成交为 37 至 49 笔。邻近扰动下收益指标变动较小，换手及成交对参数更敏感。`β=0` 的 IS CAGR 为 9.33%，夏普为 0.715，年化换手为 128.87%，年化波动较高，为 13.82% 对正式参数的 13.36%，最大回撤按两位小数均为 −19.35%。这些结果未显示正式 GDA 参数在 IS 路径上有明确增益。见复跑日志第 4 至 8 行及第 11 行。
- 正式 OOS 的 CAGR 和夏普为 9.27% 与 0.610，SPY 买入持有为 17.22% 与 0.903，正式 OOS 的年化波动较低，为 16.87% 对 19.78%。官方日志没有变体的 OOS 对照，也未扰动窗口、模型期限、频率或摩擦。估计漂移非正时股票权重归零，较强的估计信号可触及满配上限。窗口改变可能影响两种情形出现的频率，现有局部结果不足以判断这些设计的稳健性。本会话仅用官方日志和代码判断，未加跑参数探针、选参或搜索更好的 OOS 数字。见 `strategy.py:138`、`strategy.py:182`，以及复跑日志第 13、14 行。

## 建议

- 按本次门槛入库为研究回测。对外转述时保留回顾性 OOS、固定 ETF 选择、除息日资金可用性及开盘成交假设，并同时列示 SPY 基准。
- 优先补齐同期交易所日历、分派首次公告及支付时点。将除息应收与现金分开记账，补充只扰动成交日收盘、核对该日成交名义金额保持相同的回归检查，同时修正文档中的调仓时点和审查文件名。
- 若继续研究参数鲁棒性，预先规定少量样本内窗口、期限、频率和摩擦检验，再冻结规则并使用后续留出期评估。
