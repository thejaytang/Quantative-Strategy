# REVIEW（Codex 自审）— 826_exploratory_mean_variance_portfolio_opti
- 审查人：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）自审
- 说明：此次入库前审查为作者（Codex）自审，不是独立第三方审查。本会话未编写此策略副本。
- 审查时间：2026-11-28 04:00:55 CET（Europe/Oslo）
- 结论：PASS
- 复跑：复用编排器提供的官方复跑。命令为 `cd /workspace/codex_runs/quant_burn/review_runs/826_exploratory_mean_variance_portfolio_opti_self && /workspace/investment-system/strategies/.venv/bin/python strategy.py`。编排记录载明开始于 2026-11-28 03:56:19 CET（Europe/Oslo），退出码 0，耗时 42 秒。本会话未再次运行策略。
- 日志：`/workspace/codex_runs/quant_burn/review_runs/826_exploratory_mean_variance_portfolio_opti_self/codex_rerun_logs/rerun_20261128_035725.log`。实算 SHA-256 为 `1939b8a0caadad0eceb1f56effb5b04a9371a03247d70ce595f97db7101091b0`，与编排记录及 `backtest_results.md:8` 一致。回测报告登记了原目录的命令和日志路径（`backtest_results.md:5–7`），其内嵌日志、审查副本的 `logs/run_20261128_035619.log` 与本次复用日志逐字节一致。

## 数字核对

报告内嵌日志逐行一致（`backtest_results.md:14–34`）。逐项核对了策略和等权基准的 IS、OOS、全样本记录与 `RESULTS_JSON`，也核对了报告摘要中的全样本成交数。策略确有模拟成交，IS 432 条、OOS 384 条、合计 816 条。`n_trades` 按实际发生非零买卖金额的 ETF 成交腿计数，包含初始建仓（`strategy.py:238–254, 261–273, 276–294, 422–427`）。

```text
ALLOCATION_ACTIONS: 246
ROBUSTNESS (IS ONLY)
LOOKBACK 210 (model fallbacks 0): {"cagr": 0.05674184780041003, "ann_vol": 0.07820286407697608, "sharpe": 0.744908068569155, "sharpe_excess": 0.7365430395913458, "max_drawdown": -0.12948961007084026, "total_return": 0.6422331380256925, "turnover": 2.442852028131733, "n_trades": 432}
LOOKBACK 294 (model fallbacks 0): {"cagr": 0.058012340863349054, "ann_vol": 0.07622651486013936, "sharpe": 0.7779820951995086, "sharpe_excess": 0.7693783069333509, "max_drawdown": -0.11935065069676998, "total_return": 0.6600648136862639, "turnover": 1.9049043036269182, "n_trades": 432}
TEMPERATURE 0.015: {"cagr": 0.06274434154367214, "ann_vol": 0.0796199923836627, "sharpe": 0.8042229089953212, "sharpe_excess": 0.7960069334612486, "max_drawdown": -0.12527633516062353, "total_return": 0.7280033618773933, "turnover": 2.3598439383722423, "n_trades": 432}
TEMPERATURE 0.025: {"cagr": 0.06267141163895107, "ann_vol": 0.07581550402687014, "sharpe": 0.8397615895804096, "sharpe_excess": 0.8309474564837709, "max_drawdown": -0.1165277471578795, "total_return": 0.7269378211322657, "turnover": 1.7878334667313531, "n_trades": 432}
NO REGIME: {"cagr": 0.06451681809950904, "ann_vol": 0.07498005952094525, "sharpe": 0.8714336679384558, "sharpe_excess": 0.8623639864769933, "max_drawdown": -0.12930555393662846, "total_return": 0.7540804174120512, "turnover": 1.4687243390276203, "n_trades": 432}
COST AND SLIPPAGE x3: {"cagr": 0.06043644349622368, "ann_vol": 0.07735432313276928, "sharpe": 0.7973619452376812, "sharpe_excess": 0.7888675600972133, "max_drawdown": -0.12235047480381078, "total_return": 0.6945657014107789, "turnover": 2.0342324536448078, "n_trades": 432}
PARAM_COMBOS_TRIED: 7
MODEL_FALLBACKS: IS=0/108 OOS=1/96
IS: {"cagr": 0.06260069585382744, "ann_vol": 0.07735994576854496, "sharpe": 0.8236696627330542, "sharpe_excess": 0.8151195062266385, "max_drawdown": -0.12069570352659431, "total_return": 0.7259051873936322, "turnover": 2.0366625455343783, "n_trades": 432}
BENCHMARK EQUAL WEIGHT IS: {"cagr": 0.07087143716046573, "ann_vol": 0.07184443219409893, "sharpe": 0.9891088858235577, "sharpe_excess": 0.9780944802606402, "max_drawdown": -0.10247614526189952, "total_return": 0.8504697885849477, "turnover": 0.4045321578895599, "n_trades": 432}
OOS: {"cagr": 0.09121832323459711, "ann_vol": 0.09370398089517816, "sharpe": 0.9786193022689555, "sharpe_excess": 0.7199574266868723, "max_drawdown": -0.22134988591918725, "total_return": 1.006970474840029, "turnover": 2.1214827556242595, "n_trades": 384}
BENCHMARK EQUAL WEIGHT OOS: {"cagr": 0.07582825274464255, "ann_vol": 0.08709116458866946, "sharpe": 0.8828965122165666, "sharpe_excess": 0.6042681761633948, "max_drawdown": -0.2184673211966871, "total_return": 0.7918998859869766, "turnover": 0.269748161996966, "n_trades": 384}
FULL: {"cagr": 0.0759648433771789, "ann_vol": 0.08543118385225161, "sharpe": 0.8998905383112239, "sharpe_excess": 0.7625107983645035, "max_drawdown": -0.22134988591918658, "total_return": 2.4638407534722946, "turnover": 2.076553434797884, "n_trades": 816}
BENCHMARK EQUAL WEIGHT FULL: {"cagr": 0.07319977313540371, "ann_vol": 0.07937128313350275, "sharpe": 0.929858416279596, "sharpe_excess": 0.781196383541869, "max_drawdown": -0.21846732119668677, "total_return": 2.31585660318775, "turnover": 0.3411433328802039, "n_trades": 816}
```

## 主要问题

1. **严重度 中｜事后固定资产池。** SPY、TLT、IEF、GLD 由研究者事后选定，代码要求所有输入都有完整报价，也没有按历史时点纳入新基金或处理基金退市清算。比较基准使用同一资产池，二者都受池子选择的限制。README 已披露此项。见 `config.yaml:2–4`、`strategy.py:108–128, 348–355, 417–425`、`README.md:42`。
2. **严重度 中｜分配资金可用时间提前。** 除息日按开盘前持仓确认分配，当天开盘调仓不使用这笔款项，但当日收盘已将其加入下一次调仓可用的现金。以 SPY 为例，2024-12-20 的分配进入模拟现金后可供 2025-01-02 调仓使用，美国派付日为 2025-01-31。应收款可计入组合价值，提前作为可用现金则可能改变买入规模。README 已披露简化假设，本次未估算其绩效影响。见 `strategy.py:238–249, 257–272`、`README.md:28, 46`、`data_cache/SPY_2007-06-01_2026-01-01.csv:4423`。[发行方公告（经 SGX 发布）](https://links.sgx.com/1.0.0/corporate-announcements/8V5ZZNJYHO6124B0/)
3. **严重度 中｜回顾性留出和基准对照限制结论。** 六个变体只用 IS 前缀，OOS 沿用预设参数和 IS 期末持仓，逐月滚动拟合。代码层面隔离了参数敏感性试验，研究设计和资产池仍是回顾性选择。默认策略 OOS 年化收益和 Sharpe 高于同池等权，全样本 Sharpe 低于等权，年化换手更高。现有证据无法把 OOS 表现归因于状态切换。见 `strategy.py:366–379, 387–425`、`README.md:31, 42`、复跑日志第 13–18 行。
4. **严重度 低｜交易日完整性检查依赖同源报价。** 代码拒绝不同资产之间的缺行或无效值，但交易日历来自报价日期并集。若所有序列在同一交易日均缺行，代码可能漏检，并改变月首调仓或窗口取样。当前缓存的五个日期序列彼此一致。见 `strategy.py:108–128, 185–208, 362–371`。
5. **严重度 低｜策略标识多一个空格。** 配置和 `RESULTS_JSON` 使用 `826_ exploratory_mean_variance_portfolio_opti`，目录名和回测报告标题使用 `826_exploratory_mean_variance_portfolio_opti`。按字符串精确匹配的下游流程可能无法关联。见 `config.yaml:1`、`strategy.py:433–439`、`README.md:1`、`backtest_results.md:1, 33`。

## 数据与滞后

- 执行路径唯一的行情入口是 yfinance 的 `Ticker.history` 或其对应本地缓存。配置获取 SPY、TLT、IEF、GLD、BIL 的 Yahoo Finance 免费公开日行情和分配记录。BIL 只参与超额 Sharpe 计算。代码未接入 CRSP、WRDS、PERMNO、加密货币数据、付费接口或经纪商接口，也无实盘下单代码。见 `config.yaml:2–4`、`strategy.py:50–104, 276–289, 348–355, 371–379, 417–439`。[yfinance 数据接口说明](https://ranaroussi.github.io/yfinance/index.html)
- 行情读取关闭自动分红复权及行情修补，使用按拆股统一单位的开盘价和收盘价，现金分配独立计入。信号使用上月末收盘及以前的数据，默认下月首个交易日开盘撮合。代码和 README 对这一时序一致。见 `strategy.py:80–89, 108–128, 185–208, 257–272, 371`、`config.yaml:10–13`、`README.md:27–29`。[yfinance 价格调整说明](https://ranaroussi.github.io/yfinance/advanced/price_adjustment.html)
- 费用与滑点均已披露。每条成交腿按开盘名义金额计手续费 2 bps 和滑点 3 bps；卖出扣减所得，买入增加现金支出，买入额按可用现金缩放。组合与等权基准采用同一规则。固定费率没有估计随成交规模变化的冲击或开盘流动性。见 `config.yaml:12–13`、`strategy.py:238–254, 381–385, 417–425`、`README.md:30, 46`。
- 实现与论文的关系和 README 的描述相符。论文在真实数据研究中使用标普 500 指数和国库券利率、重叠的长期窗口及 Viterbi 状态标签，并比较 OC 与 TD。本实现为滚动日频 ETF 模型，用离散熵正则动作分布的期望权重确定性调仓。IS 截至 2017-12-29，OOS 自 2018-01-02 起，持续至 2025-12-31。见 `README.md:7–13, 27, 31, 43`、`config.yaml:5–9`、`strategy.py:131–182, 185–208, 215–235, 362–379, 417–425`。[原论文第 4.4、5.2 节](https://arxiv.org/html/2501.16659v1)

## 第二遍：滞后与幸存者偏差

- **收盘、开盘和标签。** 从日收益到撮合再追查一次：收益分母是前一交易日收盘，训练窗口右端排除本月首日，最后一个可用输入是上月末收盘。窗口内的平滑状态只用于估计该窗口的历史矩，预测从窗口末端的过滤概率出发，按转移矩阵向前推，没有把成交日收益或未来标签带回训练。默认在下月首日开盘撮合，成交日收盘只在成交后计值，并可能在后续月份进入历史窗口。见 `strategy.py:131–175, 185–208, 228–235, 257–272, 371–379, 417–425`。
- **报价缺口和公布时间。** 缓存读取和日期对齐没有前填或后填；缺失或无效单元格会报错。输入无宏观数据、财报或成分名单，因此没有这类公布滞后。代码假定过去的日线和已生效分配在下次开盘前可取得。回溯快照只有抓取时间，不能逐条重建当时的报价或分配记录版本。分配款派付滞后没有进入现金模型，见主要问题第 2 项。见 `strategy.py:64–104, 108–128, 196–208, 261–272, 371–379`、`README.md:45–46`。
- **成立、退市和成分。** 四只持仓 ETF 和 BIL 在暖机起点前均已成立，缓存都有自暖机起点至样本末的记录，未使用成立前报价；样本内没有这些基金的退市事件。代码直接买卖 ETF，没有用现今指数成分反推过去持仓。这几个名称在起点已可观察，但代码没有一条当时可执行的历史选池规则，也没有处理被排除的已退市基金，因而事后选池与幸存者偏差仍存在。见 `config.yaml:2–9`、`strategy.py:68–90, 108–128, 348–355, 376–379`、`README.md:42`。[SPY](https://www.ssga.com/library-content/products/factsheets/etfs/us/factsheet-us-en-spy.pdf) · [TLT](https://www.ishares.com/us/products/239454/ishares-20-year-treasury-bond-etf) · [IEF](https://www.ishares.com/us/literature/fact-sheet/ief-ishares-7-10-year-treasury-bond-etf-fund-fact-sheet-en-us.pdf) · [GLD](https://www.ssga.com/us/en/intermediary/etfs/spdr-gold-shares-gld) · [BIL](https://www.ssga.com/nl/en_gb/institutional/etfs/state-street-spdr-bloomberg-1-3-month-t-bill-etf-bil)

## 成交数量检查

**PASS。** `simulate` 只把成交日的 `opens[session]`、已有份额、可用现金、历史窗口生成的权重与费率交给 `rebalance_at_open`（`strategy.py:265–268`）。旧仓价值等于旧份额乘以开盘价，目标名义金额等于开盘组合价值乘以目标权重，二者之差决定买卖金额。按扣费后的现金缩放买入额，再用同一开盘价换算成交后份额（`strategy.py:238–254`）。当日分配和收盘价在开盘成交之后进入账本，收盘价或更晚价格未参与定量（`strategy.py:261–272`）。同一开盘价定量并足额成交、即时使用卖出款，均为模拟假设。

## 参数敏感性

- 主参数为 SPY 两状态拟合、252 日回看、21 日状态预测、40 日总体矩先验、均值收缩 0.50、协方差收缩 0.15、风险厌恶 6.0、熵温度 0.02、10 个百分点的动作权重步长、70% 单资产动作上限，以及月度调仓、1 个交易日滞后和 2 bps 手续费加 3 bps 滑点。默认配置生成 246 个可行权重动作。见 `config.yaml:2–27`、`strategy.py:131–182, 185–208, 215–235, 381–388`、复跑日志第 3 行。
- 官方共计七个规格，含默认值及六个逐项变体，变体只评价 IS。以下绩效数字由上述日志四舍五入。默认 IS CAGR 为 6.26%，Sharpe 为 0.824。回看改为 210 或 294 日，CAGR 分别为 5.67% 和 5.80%，Sharpe 分别为 0.745 和 0.778，说明估计窗口影响较明显。熵温度改为 0.015 或 0.025，CAGR 均约 6.27%，Sharpe 分别为 0.804 和 0.840，年化换手分别为 2.360 和 1.788，说明温度在所测范围内主要影响换手和风险调整表现。
- 取消状态切换后，IS CAGR 为 6.45%、Sharpe 为 0.871，年化换手为 1.469，三项均优于默认。IS 同池等权的 CAGR 为 7.09%、Sharpe 为 0.989。费用和滑点升至默认的三倍时，IS CAGR 为 6.04%、Sharpe 为 0.797，所测成本压力下仍为正收益。默认状态模型在 IS 无回退，OOS 有一次回退。现有对照未显示状态切换在 IS 有增益，也无法判断参数联动、资产池变化或其余参数的敏感性。见 `strategy.py:387–428`、复跑日志第 5–14 行。
- 本次判断只使用官方日志和静态代码，没有新增探针、网格或参数选择。

## 建议

1. 研究结论限定在该事后固定资产池的历史留出。若要检验状态切换的增益，先锁定可按历史时点执行的 ETF 筛选、成立与退市处理规则，预先指定等权及无状态切换对照，再用后续留出期评价。
2. 在账本中区分除息日确认的应收分配与派付日到账的可用现金，并用独立交易日历校验共同缺行。研究开盘成交假设时，可另用前收盘锁定数量，或用观测开盘后可执行的价格及成交量模拟。
3. 统一配置中的策略标识和归档目录名，并在归档元数据中区分运行命令、日志副本路径和审查文件名。本次结论适用于上列官方日志与默认配置。
