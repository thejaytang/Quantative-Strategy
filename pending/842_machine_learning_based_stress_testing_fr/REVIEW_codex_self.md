# REVIEW（Codex 自审）— 842_machine_learning_based_stress_testing_fr

- 审查人：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）自审
- 说明：此次入库前审查为作者（Codex）自审，不是独立第三方审查。
- 审查时间：2026-11-28 04:20:09 CET（Europe/Oslo）
- 结论：待修
- 复跑：编排器命令为 `cd /workspace/codex_runs/quant_burn/review_runs/842_machine_learning_based_stress_testing_fr_self && /workspace/investment-system/strategies/.venv/bin/python strategy.py`。开始于 2026-11-28 04:14:10 CET（Europe/Oslo），退出码 0，耗时 2 秒，状态为已回测。复用日志 `/workspace/codex_runs/quant_burn/review_runs/842_machine_learning_based_stress_testing_fr_self/codex_rerun_logs/rerun_20261128_041502.log`，实算 SHA-256 为 `1801ad5cbdad54f0d5a69df6abd586a1fc3ca6f9163703af1975fd053e11c497`。该值、运行时间、退出码和日志正文均与 `backtest_results.md:5` 至 `backtest_results.md:35` 的对应记录一致。结果文件注明归档命令及路径，编排器提供的是审查副本上的复跑命令及日志路径。两份日志逐字节一致。本会话未再次运行策略。

## 数字核对

`backtest_results.md:15` 起的日志正文逐字节匹配。还核对了 `RESULTS_JSON` 与各区间指标行，以及页首全样本成交计数。策略在月初撮合分支更新份额并扣除费用。成交按发生仓位调整的资产计数，样本内 261 笔、样本外 135 笔、全样本 396 笔（`strategy.py:180`、`strategy.py:236`、`strategy.py:272`、`strategy.py:333`）。

```
IS: {"cagr": 0.19850643629228393, "ann_vol": 0.10759128697487141, "sharpe": 1.7372936383161508, "sharpe_excess": 1.0341210547170177, "max_drawdown": -0.16535194721976865, "total_return": 0.5804668148536889, "turnover": 0.9764683452678248, "n_trades": 261}
BENCHMARK_IS (equal_sector_monthly): {"cagr": 0.20144121995046382, "ann_vol": 0.11573192353851258, "sharpe": 1.64412032696209, "sharpe_excess": 0.9945521874597036, "max_drawdown": -0.1778021890405691, "total_return": 0.5902678500307377, "turnover": 0.735780614053516, "n_trades": 261}
OOS: {"cagr": 0.02588595129038529, "ann_vol": 0.11972639314692328, "sharpe": 0.27319371709437923, "sharpe_excess": -0.5782026056790817, "max_drawdown": -0.1303036007823376, "total_return": 0.03162415250582362, "turnover": 0.8015150316316003, "n_trades": 135}
BENCHMARK_OOS (equal_sector_monthly): {"cagr": 0.00966803555763951, "ann_vol": 0.12112837676088575, "sharpe": 0.13984693095037387, "sharpe_excess": -0.686536613660497, "max_drawdown": -0.13473394349677026, "total_return": 0.01179051794382091, "turnover": 0.43812541041829434, "n_trades": 135}
FULL: {"cagr": 0.13939718569537551, "ann_vol": 0.11171155265197646, "sharpe": 1.2242870742881047, "sharpe_excess": 0.4308853855008132, "max_drawdown": -0.16535194721976865, "total_return": 0.6304477384370155, "turnover": 0.9195714519560442, "n_trades": 396}
BENCHMARK_FULL (equal_sector_monthly): {"cagr": 0.1353800345326912, "ann_vol": 0.1175612193086496, "sharpe": 1.1390295828558556, "sharpe_excess": 0.3908614168243806, "max_drawdown": -0.1778021890405691, "total_return": 0.609017931652007, "turnover": 0.6389796103289259, "n_trades": 396}
LOOK_AHEAD_CHECK: prior-session-close fit, open-only sizing, prior-date BIL/FX, split-normalized prices, ex-date cash after open, IS prefix equality.
MIN_CASH_FRACTION: 0
SKIPPED_MONTHLY_REBALANCES: 2
PARAM_COMBOS_TRIED: 6
已回测
```

## 主要问题

1. **高｜确认有一笔撮合价落在交易所当日价格区间之外。** 报价入口只要求价格有限且大于零，执行分支就用该字段更新仓位。2024-11-01 是 NSE 公告的特别交易日。Yahoo 快照中 BANKBEES 的开、高、低、收全等于上一交易日收盘价 529.64 卢比，成交量字段为零。NSE 当日 EQ 成交汇总的开盘价是 534.98 卢比，最低价是 530.00 卢比。用快照中的月初日期和缺失开盘日核对，样本内 29 次完成调仓，每次最多 9 笔，日志共 261 笔，因此该次 BANKBEES 仓位确有调整。旧价进入了开盘权益、份额和费用的计算，且当日收盘仍以旧价估值。策略和等行业基准共用该报价路径。2025-02-01 也有两个 ETF 的 Yahoo 成交量为零，但 NSE 记录有成交且开盘价吻合至报价精度，说明仅用日成交量字段过滤也会误判（`strategy.py:111`、`strategy.py:166`、`strategy.py:226`、`strategy.py:242`、`strategy.py:322`、`README.md:25`、`data_cache/yahoo_b4f46d9eefe2f9cdb27b.csv:897`、`data_cache/yahoo_b4f46d9eefe2f9cdb27b.csv:898`、`data_cache/yahoo_b4f46d9eefe2f9cdb27b.csv:964`）。[NSE 特别交易时段公告](https://nsearchives.nseindia.com/content/circulars/CMTR64628.pdf) · [NSE 2024-11-01 日成交汇总](https://nsearchives.nseindia.com/content/cm/BhavCopy_NSE_CM_0_0_0_20241101_F_0000.csv.zip) · [NSE 2025-02-01 日成交汇总](https://nsearchives.nseindia.com/content/cm/BhavCopy_NSE_CM_0_0_0_20250201_F_0000.csv.zip)
2. **中｜固定标的及回溯切分削弱样本外证据。** 能源篮子沿用 2025 年论文列名并回溯至 2023 年；四只 ETF 同样事后固定。样本内截至 2025-07-31，样本外从 2025-08-01 起承接仓位。代码比较完整路径与截断路径的样本内逐日结果，参数变体仅使用截断输入。该检查支持滚动计算的时间隔离，仍缺少当时冻结的选池依据和逐时点退市样本（`config.yaml:2`、`config.yaml:12`、`strategy.py:293`、`strategy.py:317`、`strategy.py:328`、`README.md:38`、`README.md:43`）。[论文数据部分与表 3](https://arxiv.org/html/2507.02011v1#S3)
3. **中｜调仓日由当日指数收盘字段事后判定。** 若真实交易日缺少 `^NSEI` 收盘行，代码会删除整日，可能改动月初调仓或信号窗口。此次快照的 `^NSEI` 有效开盘日与有效收盘日集合一致。只读检查发现 2026-01-15 有若干资产开盘字段而指数无价，NSE 确认该日休市。此次证据指向日历实现风险，未发现其造成同日收盘信号成交（`strategy.py:108`、`strategy.py:209`、`strategy.py:220`、`data_cache/yahoo_b4f46d9eefe2f9cdb27b.csv:1213`）。[NSE 休市公告](https://nsearchives.nseindia.com/content/circulars/CMTR72260.pdf)
4. **中｜公司行动与资金可用时间采用近似。** 模拟在除息日收盘把应收派息当成现金，后续调仓可能早于实际到账而使用这部分资金。样本内发生了 Reliance 分拆 Jio Financial，公司确认原股股东获得子公司股份。代码以供应商处理过的母公司行情估值，组合账簿没有分拆股权、待上市期间估值或后续处置记录，分拆前后的持仓路径只能按近似解释。README 已披露这些约定（`strategy.py:119`、`strategy.py:240`、`README.md:45`、`README.md:46`）。[Reliance 年报的董事会报告](https://nsearchives.nseindia.com/annual_reports/AR_24850_RELIANCE_2023_2024_07082024143222.pdf)

## 数据与滞后

- 策略唯一外部数据入口是无付费凭证的 Yahoo Finance 日线和公司行动，通过 yfinance 获取，命中缓存时读取 CSV。标的是四只 NSE 行业 ETF、五只能源股、日历指数 `^NSEI` 以及报告参考数据 `BIL` 和 `INR=X`。代码无 CRSP、WRDS、PERMNO、加密货币数据请求、付费接口、券商接口或订单发送。审查引用的 NSE 日报仅用于交叉核对，未进入回测（`strategy.py:51`、`strategy.py:65`、`strategy.py:81`、`strategy.py:286`、`config.yaml:2`）。[yfinance 数据入口说明](https://ranaroussi.github.io/yfinance/index.html)
- 收盘因子以相邻复权收盘价的对数差生成。月初执行默认滞后一个 NSE 会话，模型没有宏观、财报等需要另行做发布滞后的输入。BIL 和汇率只计算超额夏普，采用严格早于印度日期的源日期并限期向前取值。日期滞后属于日线约定，缓存只有整表抓取时间，缺少逐条发布时间及当时版本（`strategy.py:127`、`strategy.py:220`、`strategy.py:255`、`config.yaml:19`）。
- 单边交易成本 10 基点，滑点 10 基点，两项合计按买卖名义额扣现。README 如实披露固定费率、小数份额、同批卖出后可复用资金及缺少开盘深度和市场冲击建模（`config.yaml:20`、`strategy.py:174`、`strategy.py:199`、`README.md:25`、`README.md:45`）。
- 论文研究五个行业的个股组合压力测试。本实现保留滚动 PCA 思路，改用 ETF 与能源股篮子、复权对数收益、联合历史得分重抽样以及按尾部损失贡献倒数配置。月度调仓、等行业基准以及省略 AE 和 VAE 均与 README 的改编说明一致。已确认的执行差异是主要问题第 1 项的供应商开盘字段失真（`strategy.py:128`、`strategy.py:144`、`strategy.py:209`、`README.md:9`、`README.md:11`、`README.md:48`）。[论文方法与实验](https://arxiv.org/html/2507.02011v1)

## 第二遍：滞后与幸存者偏差

- 单独沿执行路径复读。拟合窗口在 `today - lag` 截断，PCA 与情景重抽样均只用该窗口，无未来收益标签。模拟成交读取当日开盘，随后才按当日收盘估值。缺失收盘价只按过去价格填补估值，缺失开盘价跳过整批，因子收益缺行直接剔除。供应商将后续公司行动作为共同乘数作用于更早的相邻报价时，乘数在比率中相消。单次快照仍有事后修订风险，日历的当日收盘字段依赖见主要问题第 3 项（`strategy.py:111`、`strategy.py:127`、`strategy.py:139`、`strategy.py:145`、`strategy.py:220`、`strategy.py:241`）。
- 从配置到数据表均为固定名单。`^NSEI` 只定日历，策略读取 ETF 自身历史报价，未把今天的指数成分套回历史。四只持仓 ETF 在评估开始前已经成立且快照已有报价。最后开始有收盘报价的是 PHARMABEES，其首个有效日期为 2021-07-07，预热期内该日前的空值未回填。2025 年上市的 MOENERGY 不在配置中。策略没有逐时点纳入、退出和退市终值规则，固定在册的 ETF 和从后发论文选出的五股仍存在幸存者与选样偏差。永久缺价时，旧持仓会沿用旧估值并因缺开盘报价跳过后续整批调仓（`config.yaml:2`、`strategy.py:93`、`strategy.py:139`、`strategy.py:228`、`data_cache/yahoo_b4f46d9eefe2f9cdb27b.csv:31`）。[基金管理人产品资料](https://mf.nipponindiaim.com/FundsAndPerformance/Presentation/NipponIndia-ETF-Nifty-IT-Mar-2026.pdf) · [NSE 能源 ETF 上市公告](https://nsearchives.nseindia.com/content/circulars/CML70840.pdf)

## 成交数量检查

**PASS。** `rebalance` 用既有份额乘成交日开盘字段计算开盘持仓市值，加期初可用现金求开盘权益。然后按滞后信号的权重求解扣除双边名义额费用后的目标金额，并除以同一开盘字段得到目标份额。实际份额变动由新旧仓位之差决定。当日分红入账与收盘估值仅在份额确定后执行。数量、成交名义额和目标剩余仓位均不使用成交日收盘价或之后的价格。此项通过仅针对数量的时间依赖，整体待修源于已证实的开盘字段失真（`strategy.py:166`、`strategy.py:171`、`strategy.py:180`、`strategy.py:187`、`strategy.py:221`、`strategy.py:226`、`strategy.py:236`、`strategy.py:241`）。

## 参数敏感性

- 主规格为 252 个会话、5 个 PCA 成分、85% 完整行门槛、1,000 次重抽样、第一成分 2 倍标准差冲击、5% 尾部、平均损失贡献的 25% 为分母下限、种子 468，月初开盘执行且滞后 1 个会话。固定行业代理、调仓频率及摩擦假设也影响结果（`config.yaml:17`、`config.yaml:23`、`strategy.py:144`、`strategy.py:220`）。
- 官方样本内共六组。主规格 CAGR 为 19.85%，样本内年化换手率 97.65%。单改为 210 或 294 会话、4 或 6 个成分，CAGR 在 19.69%–20.20%，而换手率升到 101.44%–109.53%。各提高成本和滑点至 20 基点后，CAGR 为 19.62%。所测邻域的样本内收益变化有限，换手率对参数更敏感（复跑日志第 4–9 行）。
- 样本外主规格 CAGR 为 2.59%，等行业基准为 0.97%，主规格对 BIL 卢比代理的超额夏普降至 −0.578，样本内为 1.034。样本内小范围变体的稳定性不足以外推。冲击强度、尾部概率、贡献下限、随机种子、覆盖门槛和选池未做变体。情景重复使用有限窗口的观测行，且尾部排序、贡献下限及整批跳过门槛可能使权重或成交离散变化。只采用官方日志和静态代码判断，未追加试跑或据样本外结果选参（复跑日志第 4–15 行，`strategy.py:147`、`strategy.py:156`、`strategy.py:228`、`strategy.py:293`）。

## 建议

1. 优先用 NSE 公告日历和公开历史开盘记录核对月初执行报价，补齐两条路径共用的坏价处理。执行时只使用当时可知的日历和开盘信息。交易所日终最低价及成交量适合事后核验，不能作为当时开盘成交的筛选条件。针对已发现的特别交易日检查开盘价、份额、成本及收盘估值，修复后用同一冻结参数重新出具策略与基准日志。
2. 保存带生效日期的选池依据、ETF 上市与退出记录以及行情版本。单列应收派息和分拆权益，再用预先冻结的规格观察后续样本外表现。
