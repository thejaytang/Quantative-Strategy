# REVIEW（Codex 自审）— 665_dynamic_mean_variance_asset_allocation_i

- 审查人：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）自审
- 说明：此次入库前审查为作者（Codex）自审，不是独立第三方审查。本会话未编写被审策略。
- 审查时间：2026-11-27 19:06:29 CET（Europe/Oslo）
- 结论：PASS
- 复跑：`cd /workspace/codex_runs/quant_burn/review_runs/665_dynamic_mean_variance_asset_allocation_i_self && /workspace/investment-system/strategies/.venv/bin/python strategy.py`。编排器于 2026-11-27 19:03:26 CET（Europe/Oslo）启动，耗时 2 秒，退出码 0，已回测。日志为 `/workspace/codex_runs/quant_burn/review_runs/665_dynamic_mean_variance_asset_allocation_i_self/codex_rerun_logs/rerun_20261127_190337.log`，实算 SHA-256 为 `1149539dc6d26d337712bc8502ca27bbbfad8010811b0aa42edd4c313acaa34a`。本会话复用该官方日志，未再次运行策略。退出码、耗时、哈希及结果与 `backtest_results.md:6-30` 一致，运行路径差异见下文。

## 数字核对

`backtest_results.md:15-30` 的日志块与复跑日志逐字节相同，审查副本中的 `logs/run_20261127_190326.log` 也与其逐字节相同。四段指标与 `RESULTS_JSON` 一致。策略样本内 301 笔、样本外 299 笔、全样本 600 笔，与 `backtest_results.md:9` 一致。代码按非零 ETF 买卖腿计数，执行路径会更新持仓和现金，且主入口要求样本内外均有成交。全样本策略的 CAGR 更低、回撤更深、换手更高，比较对象为同区间的 60% SPY／40% IEF 基准。见 `strategy.py:243-264`、`strategy.py:293-300`、`strategy.py:320-321`、`strategy.py:358-369`。

```text
DATA_FETCHED_AT: 2026-11-27T18:01:06+00:00
PRICE_ADJUSTMENT: yfinance split-adjusted OHLC, ex-date distributions reinvested at open
ROBUSTNESS (IS only; fixed official specification)
  ckls_power=0.35 {"cagr": 0.06453237068251338, "ann_vol": 0.10032299590759779, "sharpe": 0.6736087292156915, "sharpe_excess": 0.6687998924742407, "max_drawdown": -0.19649865564826496, "total_return": 0.6479637613687035, "turnover": 5.085183149106675, "n_trades": 301}
  ckls_power=0.65 {"cagr": 0.06482237977871952, "ann_vol": 0.10045689415299351, "sharpe": 0.6755571502724848, "sharpe_excess": 0.6707685687151429, "max_drawdown": -0.19660706851198606, "total_return": 0.6515534523409001, "turnover": 5.089633167880058, "n_trades": 301}
  hedge_horizon_sessions=42 {"cagr": 0.06481673992317982, "ann_vol": 0.10033457867559102, "sharpe": 0.6762063686090317, "sharpe_excess": 0.6713954094327009, "max_drawdown": -0.19665623109106123, "total_return": 0.6514835778525503, "turnover": 5.100627349079421, "n_trades": 303}
  hedge_horizon_sessions=84 {"cagr": 0.06454104307692576, "ann_vol": 0.10048193223696247, "sharpe": 0.6727824109663343, "sharpe_excess": 0.6679971391362096, "max_drawdown": -0.19653758274711586, "total_return": 0.6480710079365049, "turnover": 5.080231215389886, "n_trades": 300}
  myopic_only {"cagr": 0.06529324987188301, "ann_vol": 0.10067395160797163, "sharpe": 0.6787135536777562, "sharpe_excess": 0.673908310180447, "max_drawdown": -0.19981115095730262, "total_return": 0.657396385279849, "turnover": 5.219746856878147, "n_trades": 305}
  commission_and_slippage_x2 {"cagr": 0.06200495041347298, "ann_vol": 0.10041017752891432, "sharpe": 0.6494332634441964, "sharpe_excess": 0.6446373586721503, "max_drawdown": -0.200988853799154, "total_return": 0.6169675301651882, "turnover": 5.084825662073607, "n_trades": 301}
PARAM_COMBOS_TRIED: 7
LOOK_AHEAD_CHECK: open sizing after 1 session(s); ^IRX delayed 1 session(s); split-adjusted prices with ex-date distributions; trailing windows and IS-only sensitivity
IS: {"cagr": 0.06470972748355375, "ann_vol": 0.10039738323913242, "sharpe": 0.6748438557638027, "sharpe_excess": 0.6700462655067525, "max_drawdown": -0.19654722303985384, "total_return": 0.6501582467455589, "turnover": 5.085544007169776, "n_trades": 301}
OOS: {"cagr": 0.06490236422844431, "ann_vol": 0.11596293567520785, "sharpe": 0.600445265517821, "sharpe_excess": 0.39123856908778276, "max_drawdown": -0.2270288028363452, "total_return": 0.651720157408618, "turnover": 6.519233357090896, "n_trades": 299}
FULL: {"cagr": 0.06480599362774564, "ann_vol": 0.10844243084025607, "sharpe": 0.6334283500868816, "sharpe_excess": 0.519436179866135, "max_drawdown": -0.22702880283634497, "total_return": 1.7255996390637018, "turnover": 5.802032397500634, "n_trades": 600}
BENCHMARK: {"cagr": 0.09735756316805144, "ann_vol": 0.09818109233557007, "sharpe": 0.9955672639858891, "sharpe_excess": 0.8688053594632975, "max_drawdown": -0.21198850014435067, "total_return": 3.4084882287788574, "turnover": 0.27706789677704535, "n_trades": 384}
RESULTS_JSON: {"strategy": "665_dynamic_mean_variance_asset_allocation_i", "data_range": {"start": "2010-01-04", "end": "2025-12-31"}, "is": {"cagr": 0.06470972748355375, "ann_vol": 0.10039738323913242, "sharpe": 0.6748438557638027, "sharpe_excess": 0.6700462655067525, "max_drawdown": -0.19654722303985384, "total_return": 0.6501582467455589, "turnover": 5.085544007169776, "n_trades": 301}, "oos": {"cagr": 0.06490236422844431, "ann_vol": 0.11596293567520785, "sharpe": 0.600445265517821, "sharpe_excess": 0.39123856908778276, "max_drawdown": -0.2270288028363452, "total_return": 0.651720157408618, "turnover": 6.519233357090896, "n_trades": 299}, "full": {"cagr": 0.06480599362774564, "ann_vol": 0.10844243084025607, "sharpe": 0.6334283500868816, "sharpe_excess": 0.519436179866135, "max_drawdown": -0.22702880283634497, "total_return": 1.7255996390637018, "turnover": 5.802032397500634, "n_trades": 600}, "benchmark": {"cagr": 0.09735756316805144, "ann_vol": 0.09818109233557007, "sharpe": 0.9955672639858891, "sharpe_excess": 0.8688053594632975, "max_drawdown": -0.21198850014435067, "total_return": 3.4084882287788574, "turnover": 0.27706789677704535, "n_trades": 384}}
```

## 主要问题

1. **中｜固定名单有幸存者和品种选择偏差。** 研究从今天仍存续的基金中固定选择标的，README 已披露。历史期间缺失必要报价时整次运行报错，代码没有基金退市清算或替代规则。结论限于这篮子基金。见 `config.yaml:2-4`、`strategy.py:116-132`、`README.md:47`。
2. **中｜开盘成交及派息再投资假设偏乐观。** 模拟以各基金开盘价完成所有交易腿，以固定比例扣费，未按成交规模或开盘深度调整滑点。旧份额的分配款在除权日开盘即换成份额并可参加当日调仓，提前使用了尚未支付的款项，README 已披露这一近似。日线也无法确认各基金开盘价同时可知且能以该价成交。见 `strategy.py:243-264`、`strategy.py:270-281`、`strategy.py:293-296`、`README.md:31-32`、`README.md:47`。
3. **中｜样本外是回顾性时间切分。** 样本内结果截至 2017-12-31，样本外自 2018-01-01 起按交易日统计，沿用边界前的持仓和历史窗口。变体只在截断的样本内数据上运行，正式结果用固定配置连续滚动。论文于 2024 年公开，且官方日志未给出规则在样本外起点前已锁定的证据。基准只报告全样本，无法从日志直接比较两者的样本外表现。见 `config.yaml:9-13`、`strategy.py:349-367`、`README.md:30`。[arXiv 提交记录](https://arxiv.org/abs/2412.18498)
4. **低｜记录的运行目录与本次复用日志的目录不同。** `backtest_results.md:5-7` 列出原目录命令和日志，编排器提供的本次复跑命令及日志在审查副本。两份本地日志的哈希及正文一致，支持同一组正式记录。`backtest_results.md:4` 所列审查文件名也与本次指定的 `REVIEW_OUT.md` 不同。

代码与 README 描述的滚动估计、执行时序和费用一致。论文 Remark 2 的终值、修正漂移和条件期望结构可与代码对应。论文原设定是连续时间、单只风险资产、恒定无风险利率和金额控制。本实现以 BIL 的已实现收益作资金基准，将 CKLS 用于短端利率状态，再以多基金日频网格近似递推、月频求解受限权重，限制仅在最终优化施加。README 披露了模型改写的范围。第一遍未发现影响本次成交或指标核算的其他确定性代码错误。见 `strategy.py:157-228`、`strategy.py:267-295`、`README.md:21-32`。[论文第 3 节及 Remark 2](https://arxiv.org/html/2412.18498v1)

## 数据与滞后

- 输入仅为 Yahoo Finance 经 yfinance 提供的免费公开日线与分配事件，命中时读取本地快照。配置含 SPY、EFA、IEF、TLT、LQD、GLD、BIL 及 13 周美国国库券报价 `^IRX`，对 `^IRX` 仅取收盘。入口无付费数据接口、身份密钥、CRSP／WRDS／PERMNO、加密货币抓取、券商接口或真实下单路径。见 `config.yaml:2-7`、`strategy.py:69-112`、`strategy.py:340-387`。[yfinance 数据来源](https://ranaroussi.github.io/yfinance/) [Yahoo Finance 的 ^IRX 日线](https://finance.yahoo.com/quote/%5EIRX/history/)
- 单边手续费 2 bps、滑点 3 bps，合计 5 bps，均按每条买卖腿的名义额扣除，基准共用该规则。价格使用 Yahoo 拆分调整口径，分配事件单列。利率报价除以 100 转为小数并加 25 bps 作状态变量。见 `config.yaml:15-19`、`config.yaml:24`、`strategy.py:89-91`、`strategy.py:124-136`、`strategy.py:243-264`、`strategy.py:270`、`strategy.py:358-361`、`README.md:29-32`。

## 第二遍：滞后与幸存者偏差

- **信号、标签及成交。** 单独重读从日历切分到成交和记账的路径。月末交易日为信号日 t，配置在 t+1 开盘成交。拟合终点再退至 t−1，利率与 ETF 超额收益使用相同的已结束区间。全量预先生成的总回报逐日只取本日和前日行情，拟合只收到截止日内切片，未见后续价格或收益标签进入信号。成交日收盘用于成交后估值和当日收益统计。见 `config.yaml:15-16`、`strategy.py:231-240`、`strategy.py:278-298`、`strategy.py:340-349`。
- **缺值及发布时间。** ETF 对齐 SPY 日历，报价缺失直接报错，利率缺值保持为空，拟合剔除任一端点缺值的区间。未见前填、后填、用未来报价补成交或直接使用当日利率。代码按交易日保留一日信号缓冲。缓存只有观察日期及整份快照的抓取时间，无法逐笔确认原始到达时刻或排除历史修订。除权日开盘按缓存中的分配额再投资，依赖开盘前金额已知的假设，也不反映实际到账日。见 `strategy.py:79-100`、`strategy.py:116-137`、`strategy.py:157-165`、`strategy.py:279-290`。
- **上市、退市及成分。** 发行人资料显示七只标的均在预热前成立，缓存中七只标的自 2007-07-02 至 2025-12-31 共用完整的 SPY 报价日历，未见成立前报价填充。代码持有基金本身，不用当前指数成分表重建历史权重。现有固定名单没有历史入选证据或可按当时资料执行的筛选规则，也未模拟退市。全期报价完整性检查会中止缺失标的的回测。故历史存在性通过，事后选取存续基金的偏差仍在。见 `config.yaml:2-13`、`strategy.py:69-82`、`strategy.py:116-132`、`README.md:47`。[State Street 的 SPY](https://www.ssga.com/us/en/intermediary/etfs/state-street-spdr-sp-500-etf-trust-spy) [GLD](https://www.ssga.com/us/en/individual/etfs/spdr-gold-shares-gld) [BIL](https://www.ssga.com/us/en/individual/etfs/state-street-spdr-bloomberg-1-3-month-t-bill-etf-bil) [iShares 基金目录](https://www.ishares.com/us/literature/brochure/ishares-product-list-en-us.pdf)

## 成交数量检查

**通过。** `strategy.py:279-295` 将成交日的 `opens[day]` 传给 `execute_rebalance`。旧份额先按当日分配额和开盘价调整，再按相同开盘价折算旧仓市值。函数以旧仓市值、现金、目标权重和费率求扣费后可配置净值，据此计算买卖名义额，按卖后可用现金限制买额，并除以开盘价求新份额。当天收盘价在返回新份额后才用于估值，所得净值只作收益计算，不回流至数量、名义额或目标剩余仓位。本项结论依据代码路径。`README.md:41` 所述扰动试验未在本会话执行。见 `strategy.py:243-264`、`strategy.py:279-298`。

## 参数敏感性

- 主参数包括估计窗口 504 个交易日、CKLS 指数 0.50、利率平移 25 bps、年化均值回复上限 10、对冲期限 63 个交易日及利率网格 201 点。配置还设风险厌恶系数 4、均值收缩 0.50、岭惩罚 1.0、协方差收缩 0.25、单只风险 ETF 权重上限 65%，以及月频调仓、两项一交易日滞后和单边交易费率。见 `config.yaml:15-37`、`strategy.py:140-228`、`strategy.py:231-240`。
- 官方只做样本内单参数变体，默认加六个变体共七组。更改 CKLS 指数至 0.35／0.65 或对冲期限至 42／84 日，CAGR 约 6.45%–6.48%，接近默认的 6.47%。关闭对冲后，样本内 CAGR 约 6.53%、BIL 超额夏普约 0.674，均略高于默认，但最大回撤更深。手续费及滑点同时翻倍，CAGR 约降至 6.20%，BIL 超额夏普从约 0.670 降至约 0.645。见官方日志第 3–12 行及 `strategy.py:325-356`。
- 已测范围内指数和期限的局部扰动影响小，对冲的净增益缺乏一致支持。成本影响更明显。条件均值和收益与利率创新的协方差由同一有限窗口估计，网格梯度将估计误差带入权重。窗口、风险厌恶、收缩、利率平移、权重上限及名单均未在日志中做敏感性比较，组合效应仍未知。只使用官方日志与代码判断，未新增试跑或依据样本外结果选参。见 `strategy.py:157-228`、`strategy.py:325-356`。

## 建议

1. 保留当前参数和官方日志。后续评价对冲项时，预先冻结规格及评价区间，并同时报告同区间的静态基准和短视组合。
2. 如需评估名单偏差，记录历史时点的可用基金、事先定义的入选规则和退市处置。保留报价及分配公告的可用时间，并按派息到账和实际开盘成交条件做执行压力测试。
3. 后续整理复跑记录时同时标明原日志与审查副本路径，并把审查文件名和 README 的滞后描述与实际执行对齐。
