# REVIEW（Codex 自审）— 614_path_portfolio_optimization_defect_lift

- 审查人：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）自审
- 说明：此次入库前审查为作者（Codex）自审，不是独立第三方审查。审查在单独会话进行，该会话未编写这份策略副本。
- 审查时间：2026-11-27 18:38:49 CET（Europe/Oslo）
- 结论：PASS
- 复跑：已回测。编排器提供的命令为 `cd /workspace/codex_runs/quant_burn/review_runs/614_path_portfolio_optimization_defect_lift_self && /workspace/investment-system/strategies/.venv/bin/python strategy.py`。开始于 2026-11-27 18:28:30 CET（Europe/Oslo），耗时 61 秒，退出码 0。
- 复跑日志：`/workspace/codex_runs/quant_burn/review_runs/614_path_portfolio_optimization_defect_lift_self/codex_rerun_logs/rerun_20261127_182939.log`。本会话复用官方日志，未再次运行策略。实算 SHA-256 为 `f716ac408a5f6b52cd0bc975a96f5e7137279c2ffb4e1bc23aefdd7392ad1a1a`，与提供值及 `backtest_results.md:8` 一致。指定日志的警告行和结果文件的命令、日志路径均记载原目录路径，指标内容与结果文件逐字节一致。

## 数字核对

指定日志与 `backtest_results.md:15–35` 内嵌日志及审查副本中的 `logs/run_20261127_182830.log` 逐字节一致，包含全部稳健性、策略、基准和 `RESULTS_JSON` 数字。IS、OOS、全期分别有 614、474、1088 笔模拟基金调仓，全期笔数与 `backtest_results.md:9` 一致。计数来自实际发生名义金额变化的基金，同日可计多只，初次建仓纳入统计（`strategy.py:234–242`、`strategy.py:249–256`）。以下为日志原文。

```text
ROBUSTNESS (IS only)
lookback_sessions=60: {"cagr": 0.06150802756492224, "ann_vol": 0.15953837292554737, "sharpe": 0.4550081367474886, "sharpe_excess": 0.4044156570602384, "max_drawdown": -0.35832088667320805, "total_return": 0.42999314848742, "turnover": 91.97758018013356, "n_trades": 598}
lookback_sessions=120: {"cagr": 0.0726236331440242, "ann_vol": 0.18291764898347973, "sharpe": 0.4759922916551334, "sharpe_excess": 0.4319418658736432, "max_drawdown": -0.4010734132119578, "total_return": 0.522097678584718, "turnover": 85.68253055368814, "n_trades": 585}
signature_order=1: {"cagr": 0.05770253863808894, "ann_vol": 0.16627971312976075, "sharpe": 0.4217949862967566, "sharpe_excess": 0.3734095734450453, "max_drawdown": -0.40507329162267824, "total_return": 0.3995483896007672, "turnover": 69.60697550631586, "n_trades": 541}
cost_bps=10, slippage_bps=10: {"cagr": 0.02094410521611878, "ann_vol": 0.17435866828749758, "sharpe": 0.20697273789739526, "sharpe_excess": 0.16080311263961306, "max_drawdown": -0.41474864157943925, "total_return": 0.13224484322820773, "turnover": 91.05404461591752, "n_trades": 614}
OFFICIAL 614_path_portfolio_optimization_defect_lift | 2015-01-05 to 2025-12-31 | OOS starts 2021-01-01
IS strategy: {"cagr": 0.03660032395968682, "ann_vol": 0.17433239665774142, "sharpe": 0.29428194332655094, "sharpe_excess": 0.24808856340024332, "max_drawdown": -0.41450706261075787, "total_return": 0.24034968831750025, "turnover": 91.12037818913166, "n_trades": 614}
IS SPY buy and hold: {"cagr": 0.12783156953603192, "ann_vol": 0.18334057794353664, "sharpe": 0.7484857713249317, "sharpe_excess": 0.7045138458455239, "max_drawdown": -0.3372273754869082, "total_return": 1.0561313014739233, "turnover": 0.999000999000989, "n_trades": 1}
IS equal weight: {"cagr": 0.07940566924732595, "ann_vol": 0.1230336499103719, "sharpe": 0.6830583947070678, "sharpe_excess": 0.6175839547251328, "max_drawdown": -0.2659816412705819, "total_return": 0.5806830555474616, "turnover": 2.905136606087673, "n_trades": 1440}
OOS strategy: {"cagr": 0.0951484504964728, "ann_vol": 0.14710284254309772, "sharpe": 0.6914485210513343, "sharpe_excess": 0.48315438312318454, "max_drawdown": -0.19302152108849113, "total_return": 0.5724678355010955, "turnover": 64.98915597710916, "n_trades": 474}
OOS SPY buy and hold: {"cagr": 0.1440071482391181, "ann_vol": 0.17115851724596481, "sharpe": 0.8715827010666332, "sharpe_excess": 0.692501224020116, "max_drawdown": -0.24492340105042676, "total_return": 0.9542692126189187, "turnover": 0.0, "n_trades": 0}
OOS equal weight: {"cagr": 0.0832068130463639, "ann_vol": 0.11094010944408966, "sharpe": 0.7759638078396583, "sharpe_excess": 0.49976999151869217, "max_drawdown": -0.16994031161287848, "total_return": 0.4889091427614518, "turnover": 1.5793750334367305, "n_trades": 1200}
FULL strategy: {"cagr": 0.06277628602160279, "ann_vol": 0.16251876134169488, "sharpe": 0.45646357098874646, "sharpe_excess": 0.3438495892211599, "max_drawdown": -0.41450706261075787, "total_return": 0.9504099896530891, "turnover": 156.10953416624082, "n_trades": 1088}
FULL SPY buy and hold: {"cagr": 0.13514492682192225, "ann_vol": 0.17788330957054801, "sharpe": 0.801942707816758, "sharpe_excess": 0.698984039101911, "max_drawdown": -0.3372273754869082, "total_return": 3.0182340995725214, "turnover": 0.999000999000989, "n_trades": 1}
FULL equal weight: {"cagr": 0.08112930637614557, "ann_vol": 0.11767777004158271, "sharpe": 0.7220393229633081, "sharpe_excess": 0.566459517926689, "max_drawdown": -0.2659816412705819, "total_return": 1.3534934532127036, "turnover": 4.484511639524403, "n_trades": 2640}
PARAM_COMBOS_TRIED: 5
```

## 主要问题

1. **中｜固定基金池与回顾性 OOS。** 正式结果以事后提供的名单为条件。样本有基金留存和选择偏差，OOS 也早于论文发表，适合解释为历史滚动预测，缺少当时冻结的选池依据与规格记录。程序内的时间切分本身成立（`config.yaml:2–8`、`strategy.py:282–288`、`README.md:25–26`）。[论文提交记录](https://arxiv.org/abs/2608.02355)
2. **中｜开盘成交与分配到账假设。** 总回报指数将现金分红和资本利得分配于除息开盘即刻再投，开盘资金预算可计入尚在应收状态的分配权益。模拟以同一开盘价和净资金约束近似 README 所述的先卖后买。盘口深度、开盘竞价成交量、冲击和份额取整均未建模（`strategy.py:124–129`、`strategy.py:221–242`、`README.md:26–28`）。
3. **低｜交易日完整性检查有缺口。** 检查首尾日期、重复日期、已有行字段和超过五个自然日的间隔。若全市场某交易日整行缺失但间隔未超限，仍会通过，可能改变月末识别和按行计数的滞后。正式快照中的各标的现有行情行均有正开收盘价（`strategy.py:58–75`、`strategy.py:193–200`、`README.md:28`）。
4. **低｜日志日期与读取兼容性。** 日志打印配置的 OOS 分界日 2021-01-01，首个实际 OOS 交易日为 2021-01-04，和 README 一致。结果口径按交易日索引切分。官方日志另有 `float_precision` 弃用警告，本次读取和退出成功（`strategy.py:88–89`、`strategy.py:282–288`、`strategy.py:362–363`、`README.md:25`、复跑日志第 1–2、10 行）。

## 数据与滞后

- 唯一外部行情入口为 `yf.download` 的 Yahoo Finance 免费公开日线及公司行动。默认读取本地快照，其抓取时间与日志相符。配置为 20 只基金、SPY 基准及 BIL 现金代理。执行路径无 CRSP、WRDS、PERMNO、付费接口、加密资产行情采集、经纪商接口或提交订单代码（`strategy.py:78–102`、`strategy.py:295–305`、`strategy.py:332–355`、`config.yaml:2–4`）。[yfinance 数据来源说明](https://ranaroussi.github.io/yfinance/)
- 佣金和滑点各为单边 5 bps，合计以成交名义额计费。买入和卖出的名义额取绝对值后相加，开盘调仓先预留费用，现金余额不得为负。滑点通过固定扣费入账。SPY 与同池等权共用费用模型，BIL 日总回报只用于超额夏普。上述口径与 README 披露相符（`config.yaml:16–19`、`strategy.py:48–55`、`strategy.py:221–242`、`strategy.py:259–278`、`strategy.py:337–355`、`README.md:24–28`）。
- 正式仓位跨越 IS/OOS 分界连续持有，训练随后可纳入已成熟的 OOS 历史。训练窗先取最多 1,260 个起点，再剔除标签入场与退出跨界的行，分界附近可少于该数。稳健性分支只模拟 IS，正式模型与执行参数由配置直接传入（`strategy.py:203–214`、`strategy.py:282–288`、`strategy.py:325–349`、`README.md:13`、`README.md:25–26`）。
- 论文第 6–8 节用合成路径研究签名收益泛函、风险形式及提升。代码保留末端增量和二阶对称项，以滚动 Ledoit–Wolf 估计预测 ETF 收益，再做约束配置。原论文的收益泛函、生成元重构、反对称面积和两种提升之差均未在代码里复现，README 已明确范围（`strategy.py:132–183`、`README.md:7–13`）。[论文原文](https://arxiv.org/pdf/2608.02355)

## 第二遍：滞后与幸存者偏差

- **信号、拟合和日历。** 单独沿 `total_return_prices → build_targets → simulate → rebalance` 重读。收盘特征的两端均不晚于各自信号日。月末 `t` 的权重仅在 `t+2` 开盘执行，间隔一个完整交易日。训练起点上限为 `t − lag − horizon`，标签退出价最多取至 `t` 开盘。标准化和协方差只拟合保留的训练行，跨 IS/OOS 的标签已排除。月末索引借下一条记录识别换月，实时时点可由事先公布的交易日历给出，整日缺行风险见上（`strategy.py:132–155`、`strategy.py:186–215`、`strategy.py:245–255`、`strategy.py:315–316`、`config.yaml:17`）。
- **行情与发布时间。** 策略未对报价做前填、后填或以收盘价复权开盘。总回报因子仅用当日及此前分配和开盘向前累乘。供应商若因未来拆分对同一标的此前的价格与每份分配等比换算，该比例在收益比值中抵消，也只改变模拟份额的单位。代码不读取财报或宏观发布序列。分配字段只有生效日，开盘资金计算假定相关金额开盘前已公开。快照确有标的分配日和调仓日重合，无法从现有数据核定公告时刻和历史版本。信号的一整日缓冲不覆盖成交日开盘入账的分配（`strategy.py:58–75`、`strategy.py:85–102`、`strategy.py:124–139`、`strategy.py:208–211`、`strategy.py:221–242`、`README.md:26–27`）。
- **成立、退市和指数成员。** 快照中各配置标的在 2008-01-02 至 2025-12-31 的现有记录上都有有效开收盘价。抽查 HYG 与 BIL 的发行人资料，两只基金均在预热起点之前成立。执行路径未见上市前填值、退市后延续报价或用当前指数成分回填股票池的逻辑。固定名单无历史选入规则、退市清算或替换流程，完整面板要求会拒绝缺少首尾行情的基金。本次可判定为对给定基金池的回顾性检验，无法证明当时会事先选出同一组基金（`config.yaml:2–8`、`strategy.py:58–75`、`strategy.py:299–303`、`strategy.py:337–338`、`README.md:25`）。[HYG 发行人资料](https://www.ishares.com/us/products/239565/HYG) · [BIL 发行人资料](https://www.ssga.com/us/en/individual/etfs/state-street-spdr-bloomberg-1-3-month-t-bill-etf-bil)

## 成交数量检查

**通过（PASS）。** `strategy.py:249–255` 将成交日总回报开盘价 `price_open` 传入 `rebalance`。函数用原份额乘该开盘价加现金求开盘组合值，按目标权重和开盘名义成交额求解扣费后的投资额，再除以该开盘价得到新份额（`strategy.py:221–242`）。收盘价仅在调仓返回后用于估值，前一日收盘净值只用于收益率分母。开盘价的总回报换算遵循上节的除息分配假设（`strategy.py:124–129`）。改变成交日收盘价不会改变该日开盘的份额、名义金额或资金余量，此判断来自执行数据流。

## 参数敏感性

主参数为月度调仓、90 个交易日回看、二阶对称签名、1,260 个交易日起点的训练窗、21 个交易日的标签、风险厌恶 3、单基金上限 20%、信号滞后 2 个交易日以及佣金和滑点各 5 bps（`config.yaml:9–22`、`strategy.py:162–177`、`strategy.py:186–215`）。只有回看期、签名阶数和费用做过官方 IS 扰动（`strategy.py:325–346`）。

- 60 日、120 日回看及一阶规格的 IS CAGR 和夏普均高于 90 日二阶正式规格。成本加倍后，IS CAGR 从日志的 `0.03660032395968682` 降至 `0.02094410521611878`，夏普从 `0.29428194332655094` 降至 `0.20697273789739526`。附近回看期与简化特征均改变结果，高换手使净收益对费用敏感（复跑日志第 5–11 行）。
- 正式 OOS 夏普和超额夏普均低于 SPY 与同池等权。相较等权，正式 OOS CAGR 较高，同时波动更大、最大回撤更深。日志没有一阶、其他回看期或加倍成本的 OOS 对照，无法把差异归因于二阶项或确认其稳定增益（复跑日志第 14–16 行）。
- 特征和标签窗口均大量重叠。高维协方差收缩及单基金上限能约束估计与配置，稳定性仍取决于训练窗、标签期限、权重上限及风险惩罚；这些取值和成交滞后缺少局部检验（`strategy.py:132–177`、`strategy.py:203–214`）。本审查仅用官方 IS 扰动结果判断敏感性，未新增探针、搜索 OOS 参数或更改正式规格。

## 建议

1. 保留正式规格与日志，用历史可得的基金存续记录和预先冻结的选池规则补充检验。把计划调仓日期与交易所日历对齐，检测整日缺失（`config.yaml:2–8`、`strategy.py:58–75`、`strategy.py:193–200`）。
2. 对分配建立公告时点、除息应收和付款可用现金记录，评估同一开盘价成交及固定滑点对高换手结果的影响。继续以同池等权和一阶模型作参照，新增参数比较时限定在 IS（`strategy.py:124–129`、`strategy.py:221–242`、`strategy.py:325–355`）。
3. 分别标出 OOS 配置分界与实际首个交易日。更新快照读取选项时，用原快照检查精度和指标可复现性（`strategy.py:85–92`、`strategy.py:282–288`、`strategy.py:362–363`）。
