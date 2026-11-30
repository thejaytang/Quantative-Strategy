# REVIEW（Codex 自审）— 879_low_turnover_rebalancing_for_sparse_inde

- 审查人：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）自审
- 说明：此次入库前审查为作者（Codex）自审，不是独立第三方审查。本会话未编写这份策略。
- 审查时间：2026-11-28 05:29:16 CET（Europe/Oslo）
- 结论：待修
- 复跑：`cd /workspace/codex_runs/quant_burn/review_runs/879_low_turnover_rebalancing_for_sparse_inde_self && /workspace/investment-system/strategies/.venv/bin/python strategy.py`。编排器记录于 2026-11-28 05:16:38 CET 开始，耗时 52 秒，退出码 0，已回测。本会话复用此官方日志。日志路径为 `/workspace/codex_runs/quant_burn/review_runs/879_low_turnover_rebalancing_for_sparse_inde_self/codex_rerun_logs/rerun_20261128_051804.log`，实算 SHA-256 为 `73c72452f5fc3ecd81e81e9bf29fb4cfe69f73072b0b35fcc7dd65a96312f86c`，与 `backtest_results.md:8` 及编排器提供的值一致。结果文件列的是原目录命令和日志路径，退出码、开始时间、耗时与日志正文一致（`backtest_results.md:5–10,15–34`）。

## 数字核对

`backtest_results.md:15–34` 与官方日志逐字节一致，最终 JSON 的 IS、OOS、全样本及 SPY 各字段与分行指标一致，日期区间和全样本 44 笔成交也一致。成交计数以开盘实际模拟买卖的标的为单位。全样本有 10 个修复成交日，OOS 有 1 个修复成交日、3 笔成交，确认建仓后确有调仓（`strategy.py:230–232,268–272,314–318,330–337`）。以下指标逐字摘自官方日志第 4–18 行。

```text
lower_turnover_budget | daily tracking RMSE 40.20 bp | one-way turnover 56.7216% | repair turnover 6.7466% | fills 39 | repair days 9
higher_turnover_budget | daily tracking RMSE 39.88 bp | one-way turnover 61.2194% | repair turnover 11.2444% | fills 47 | repair days 9
double_friction | daily tracking RMSE 40.08 bp | one-way turnover 58.9411% | repair turnover 8.9910% | fills 41 | repair days 9
initial_tracker_only | daily tracking RMSE 41.21 bp | one-way turnover 49.9750% | repair turnover 0.0000% | fills 15 | repair days 0
default (IS) | daily tracking RMSE 40.07 bp | one-way turnover 58.9705% | repair turnover 8.9955% | fills 41 | repair days 9
default (OOS) | daily tracking RMSE 51.56 bp | one-way turnover 0.9995% | repair turnover 0.9995% | fills 3 | repair days 1
default (full) | daily tracking RMSE 41.91 bp | one-way turnover 59.9700% | repair turnover 9.9950% | fills 44 | repair days 10
Date Range: 2024-02-27 to 2026-11-25
IS strategy: {"cagr": 0.18063999432290068, "ann_vol": 0.15292710269435236, "sharpe": 1.1622193450499774, "sharpe_excess": 0.8794347683345755, "max_drawdown": -0.1813627051516743, "total_return": 0.47713050657567524, "turnover": 0.589705147426287, "n_trades": 41}
IS SPY: {"cagr": 0.19331782843645673, "ann_vol": 0.1612741143233463, "sharpe": 1.176259708885274, "sharpe_excess": 0.9078570197272603, "max_drawdown": -0.18755317719784848, "total_return": 0.514662892716022, "turnover": 0.49975012493753124, "n_trades": 1}
OOS strategy: {"cagr": 0.044058806675520756, "ann_vol": 0.1473995965166178, "sharpe": 0.3654381835904726, "sharpe_excess": 0.1175685229875835, "max_drawdown": -0.07715398566017484, "total_return": 0.017082623684999243, "turnover": 0.009995002498750625, "n_trades": 3}
OOS SPY: {"cagr": -0.08938849305469143, "ann_vol": 0.17164719788357707, "sharpe": -0.46035788228673147, "sharpe_excess": -0.6735429199202764, "max_drawdown": -0.11459526655375529, "total_return": -0.036118308318273784, "turnover": 0.0, "n_trades": 0}
FULL strategy: {"cagr": 0.16002649848549488, "ann_vol": 0.15206746222652195, "sharpe": 1.0520856289582732, "sharpe_excess": 0.774158449001304, "max_drawdown": -0.1813627051516743, "total_return": 0.5023637711531375, "turnover": 0.5997001499250376, "n_trades": 44}
FULL SPY: {"cagr": 0.1479761451244892, "ann_vol": 0.16278007909012623, "sharpe": 0.9288645781871493, "sharpe_excess": 0.6692340818945112, "max_drawdown": -0.18755317719784848, "total_return": 0.4599558313586547, "turnover": 0.49975012493753124, "n_trades": 1}
PARAM_COMBOS_TRIED: 5
```

## 主要问题

1. **高｜除息日再投资以当日收盘价确定新增份额。** `strategy.py:274–282` 将隔夜持仓对应的分配直接按当日收盘价折成份额，后续估值和调仓沿用该持仓，且该份额增加未进入成交、换手或摩擦统计（`strategy.py:268–279,290–297`）。该做法已披露（`README.md:27–28,48`），仍触及本次审查的持仓数量规则，也是结论待修的原因。
2. **中｜回溯切分的 OOS 证据有限。** IS 截至 2026-07-08，OOS 为 2026-07-09 至 2026-11-25，继续持有 IS 末的仓位和现金。源码把变体模拟截断到 IS，默认路径按日期顺序更新拟合与持仓（`config.yaml:5–8,31–40`、`strategy.py:236–249,285–297,322–326,350–368`）。文档说明切分是回溯设定（`README.md:46–47`）。官方日志只有一条默认 OOS 路径和一次修复，无法据此确认冻结日期、规格和阈值是在研究者看到 OOS 之前确定的，也不足以估计修复效果的稳定性。
3. **中｜分拆、并购和退市的处理依赖数据商口径。** 代码只将 Dividends 和 Capital Gains 计作现金分配，持仓缺少有效开盘价或收盘价时会中止，未建账分拆证券、并购对价或退市回收。比如 3M 于 2024-04-01 完成 Solventum 分拆，程序依赖 Yahoo 对 3M 行情的处理，未单独跟踪分拆份额。日志未提供持仓明细，无法据此量化影响（`strategy.py:83–101,261–280`、`README.md:46,49`）。[3M 分拆公告](https://investors.3m.com/news-events/press-releases/detail/1835/3m-completes-spin-off-of-solventum)
4. **低｜交易日历依赖 SPY 当日收盘记录。** 若开盘报价存在而 Yahoo 缺失同日收盘，预处理会先删除该会话，改变滞后和成交日期。现有快照未见 SPY 开盘存在而收盘缺失的记录，未发现该问题实际改动本次路径。README 对缺失报价的描述也应区分未持有的拟买入标的与既有持仓。前者缺开盘价会跳过订单，后者即使当天无单也会中止（`strategy.py:85–93,213–218,261–277`、`README.md:27`）。
5. **低｜论文与实现的差异大体披露，方向门槛可说得更具体。** 论文的固定样本会剔除全期覆盖不足者，使用 S&P 500 指数、MAP/MALA 与逐标的方向筛选。本实现使用历史时点冻结的道指股票池、SPY、区块自助抽样和贪心配对，置信门槛按买入方是否已有持仓设定。500 日窗口、季度检查和 17/7 基点触发规则与论文示例相符（`strategy.py:104–119,150–165,183–206,285–293`、`README.md:7–15,50`）。[论文修订稿第 4–5 节](https://arxiv.org/html/2512.22109v2)

## 数据与滞后

- 行情和公司行动的唯一外部数据入口是公开免费的 Yahoo Finance 日表，经 `yfinance.download` 读取，使用现有带 UTC 抓取时间的本地快照。配置只有 30 只美股、SPY 和 BIL。源码没有 CRSP、WRDS、PERMNO、加密货币数据、付费接口、券商接口或实盘报单代码；买卖、现金和份额都是数组内模拟（`config.yaml:2–8`、`strategy.py:31–79,213–233`）。[yfinance 下载文档](https://ranaroussi.github.io/yfinance/reference/api/yfinance.download.html)
- `Open`、`Close` 使用供应商的拆股口径，信号未读取 `Adj Close`。分配按除息日进入收盘总收益，时序模型无财报或宏观字段，BIL 只用于评估。纯拆股造成的同一标的同比例重标会在收益率和价量换算中抵消。快照缺少逐日版本及公告、支付时点字段，因此供应商的历史修订与分拆等非等比例调整不能逐时点复原（`strategy.py:61–64,83–101,244–257,304–318`、`README.md:28,40,49`）。[Yahoo Finance 字段定义](https://finance.yahoo.com/quote/AAPL/history/)
- 手续费每侧 2 基点、滑点每侧 3 基点，模拟以两者合计从卖款扣除并加到买方成本，买入受卖出后现金约束。SPY 绩效同样扣首笔建仓摩擦，日跟踪 RMSE 则按 SPY 市场总收益计算。开盘整笔成交、分数份额、卖款即时可用、零息现金及未模拟冲击等简化已披露（`config.yaml:10–11`、`strategy.py:213–232,247,283,330–337,371–381`、`README.md:24,27–29,48`）。

## 第二遍：滞后与幸存者偏差

- **滞后与标签。** 再沿初始建仓和季度修复两条路径检查。收盘信号只使用截至当日的滚动收益，已结束季度的主动收益先用于触发，当日主动收益随后才计入新季度。SPY 同期收益是拟合目标，窗口没有未来收益标签。初始单进入 `pending[start]`，修复单进入 `pending[day + lag]`，正常入口强制至少滞后一个交易日。开盘成交先于读取当日收盘价，价格字段没有向前或向后填充。缺失分配填零与 SPY 收盘决定日历是独立的数据假设（`strategy.py:83–109,236–255,261–297,341–345`、`config.yaml:9`）。
- **发布与支付滞后。** 成分变更在建仓前已公布，收益信号按收盘形成。分配权利可以在除息日进入总收益估值，现金到账在支付日。代码将这两个时点合并到除息日，并直接用该日收盘价扩充份额（`strategy.py:94–98,274–282`、`README.md:28,48`）。[微软分配公告所列除息日与支付日](https://news.microsoft.com/source/2024/03/12/microsoft-announces-quarterly-dividend-22/)
- **幸存者偏差。** `config.yaml:2,6` 的名单与历史道指持仓和 S&P DJI 公告相符。AMZN 替换 WBA 的消息在 2024-02-20 公告，于 02-26 开盘前生效，先于首个收盘信号。配置保留后来被道指移出的 INTC、DOW，未提前纳入替换者 NVDA、SHW。运行时资格只查信号当日回看窗，未按样本终点是否仍是成分筛选。冻结名单当时可构造，但冻结日和研究对象是回溯选择，数据商对无历史或退市标的的覆盖仍可能限制结果，缺失时实现会拒绝下载或停止模拟（`strategy.py:60–73,104–109,168–172,261–277`、`README.md:25,46`）。[S&P DJI 2024 年 2 月公告](https://press.spglobal.com/2024-02-20-Amazon-com-Set-to-Join-Dow-Jones-Industrial-Average-Uber-to-Join-Dow-Jones-Transportation-Average) · [DIA 历史持仓披露](https://www.sec.gov/Archives/edgar/data/1041130/000119312524166432/d693374dn30d.htm) · [S&P DJI 2024 年 11 月公告](https://press.spglobal.com/2024-11-01-NVIDIA-and-Sherwin-Williams-Set-to-Join-Dow-Jones-Industrial-Average-Vistra-to-Join-Dow-Jones-Utility-Average)
- **ETF 时点。** SPY 和 BIL 的成立日均早于预热起始日，快照覆盖整个样本，未见成立前回填或样本内退市替换。SPY 以基金市场收益作为基准，代码未以当前 S&P 500 成分回建历史。BIL 无持仓（`config.yaml:2–8`、`strategy.py:89–101,239–257,380–381`）。[SPY 基金资料](https://www.ssga.com/us/en/intermediary/etfs/state-street-spdr-sp-500-etf-trust-spy) · [BIL 基金资料](https://www.ssga.com/us/en/intermediary/etfs/state-street-spdr-bloomberg-1-3-month-t-bill-etf-bil)

## 成交数量检查

- **开盘建仓及修复通过。** 成交前净值是现金加隔夜份额按本日开盘价估值。将滞后的权重指令乘这个净值得到名义额，用同一开盘价换算卖出和买入份额，并按持股与现金封顶。成交函数的价格输入只有开盘报价，残余持股也由这些开盘份额运算得到（`strategy.py:213–233,261–274`）。
- **持仓数量整体不通过。** 除息日新增份额等于隔夜股数乘每股分配，再除以同日收盘价 `marking_prices`。名义分配额可以先确定，但份额仍由收盘价决定，并明确写回模拟持仓。按现有快照及首次允许修复前的时间窗核对，无正分配的候选不足以构成日志所示的初始篮子，因此官方路径实际经过此份额增加（`strategy.py:274–293`、`config.yaml:19–20`、`data_cache/yahoo_daily_c8958d499c38e33e.csv:566–651`、`codex_rerun_logs/rerun_20261128_051804.log:7`）。

## 参数敏感性

- 建仓的主要参数为 500 日窗口、最多 15 只初始成分、0.5% 权重门槛、0.03 岭收缩、10 日区块、64 次抽样及固定种子。修复参数为季度检查、最少 30 个监测交易日、17/7 基点触发、1% 单向预算及 2% 上限、单对最多 0.5% 且最多 4 对、最小转移 0.01%、损失惩罚 0.02、方向比例门槛 0.525/0.575，另有 1 日执行滞后和每侧 2/3 基点的手续费与滑点（`config.yaml:9–30`）。
- 官方 IS 日志中，0.75%、1%、1.25% 三档预算的跟踪 RMSE 分别为 40.20、40.07、39.88 bp，修复换手为 6.7466%、8.9955%、11.2444%，均为 9 个修复日。翻倍摩擦时 RMSE 为 40.08 bp；只建仓时为 41.21 bp，修复换手为 0.0000%。这组样本内结果显示，增加修复预算伴随更高换手，跟踪误差的改进幅度较小（`codex_rerun_logs/rerun_20261128_051804.log:4–8`）。
- 官方变体未覆盖初始持仓门槛、观察窗、区块与种子、触发阈值及方向门槛。频率排序、硬阈值和贪心配对均可使邻近设定选中不同标的，汇总日志不足以断定这些参数稳健。OOS 的 51.56 bp 和单次修复只描述默认路径。本审查未选择新参数，未运行探针或重新回测（`strategy.py:150–164,183–205,285–293`、`codex_rerun_logs/rerun_20261128_051804.log:9,18`）。

## 建议

1. 除息日把分配记为应收并计入估值，支付后转入可用现金。若保留再投资，等现金可用后在后续开盘换算份额，并将实际模拟买入计入摩擦、换手和成交笔数。修正后用同一快照、原日期和原参数更新官方结果，逐笔核对开盘数量与分配时点。
2. 将会话索引建立在事先可知的交易日历上，明确停牌、缺价、分拆和退市对持仓的处理。保存快照哈希，并报告每个检查日的触发原因与持仓变更，便于复核默认路径。
