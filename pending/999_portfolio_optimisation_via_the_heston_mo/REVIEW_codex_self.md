# REVIEW（Codex 自审）— 999_portfolio_optimisation_via_the_heston_mo

- 审查人：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）自审
- 说明：此次入库前审查为作者（Codex）自审，不是独立第三方审查。本会话未编写此策略副本。
- 审查时间：2026-11-29 00:07:38 CET（Europe/Oslo）
- 结论：PASS
- 复跑：编排器在字节副本中执行 `cd /workspace/codex_runs/quant_burn/review_runs/999_portfolio_optimisation_via_the_heston_mo_self && /workspace/investment-system/strategies/.venv/bin/python strategy.py`，于 2026-11-28 22:12:47 CET（Europe/Oslo）开始，耗时 7 秒，退出码 0。本会话复用该官方日志，未再次运行策略。日志路径为 `/workspace/codex_runs/quant_burn/review_runs/999_portfolio_optimisation_via_the_heston_mo_self/codex_rerun_logs/rerun_20261128_221337.log`。重新计算的 SHA-256 为 `4c1627547aec877c805b9c281346fe838df4a8850752195ab2ad1ab0fd50c4bf`，与 `backtest_results.md:8` 一致，内嵌日志逐字节相同。

## 数字核对

`backtest_results.md:15–36` 的完整日志块（含 `RESULTS_JSON`）与官方日志一致。第 9 行的全期 `n_trades=145` 与文本及 JSON 一致。该计数按买卖腿累加，含首次建仓及分配款再投入，实际 ETF 切换次数为全期 39 次、OOS 5 次（`strategy.py:249–270,290–291,390–395`；官方日志第 13–21 行）。

```text
DATA_FETCHED_AT: 2026-11-28T19:09:40+00:00
PRICE_ADJUSTMENT: yfinance split-normalized OHLC, auto_adjust=False; explicit ex-date distributions; opening prices without an Adj Close factor
ROBUSTNESS (IS only)
Default cagr=0.065987 ann_vol=0.122390 sharpe=0.583618 sharpe_excess=0.544839 max_drawdown=-0.218299 total_return=1.468212 turnover=69.131847 n_trades=124
Lookback 210 sessions cagr=0.082489 ann_vol=0.121070 sharpe=0.715551 sharpe_excess=0.676313 max_drawdown=-0.218299 total_return=2.066966 turnover=53.163596 n_trades=111
Lookback 294 sessions cagr=0.075446 ann_vol=0.120635 sharpe=0.663574 sharpe_excess=0.624219 max_drawdown=-0.218299 total_return=1.796597 turnover=61.133028 n_trades=116
Volatility limit 18% cagr=0.069688 ann_vol=0.113143 sharpe=0.652280 sharpe_excess=0.610314 max_drawdown=-0.187710 total_return=1.592181 turnover=65.136438 n_trades=120
Volatility limit 22% cagr=0.070123 ann_vol=0.124706 sharpe=0.606131 sharpe_excess=0.568096 max_drawdown=-0.218299 total_return=1.607113 turnover=67.138205 n_trades=122
Commission and slippage x3 cagr=0.060786 ann_vol=0.122420 sharpe=0.543544 sharpe_excess=0.504771 max_drawdown=-0.221420 total_return=1.303291 turnover=69.062821 n_trades=124
Trailing realized volatility 21 sessions cagr=0.087144 ann_vol=0.123285 sharpe=0.739672 sharpe_excess=0.700958 max_drawdown=-0.218299 total_return=2.258816 turnover=59.135342 n_trades=109
PARAM_COMBOS_TRIED: 7
Official dates 2009-01-02 to 2025-12-31; OOS from 2023-03-01
IS cagr=0.065987 ann_vol=0.122390 sharpe=0.583618 sharpe_excess=0.544839 max_drawdown=-0.218299 total_return=1.468212 turnover=69.131847 n_trades=124
IS ETF_SWITCHES: 34
SPY benchmark IS cagr=0.131529 ann_vol=0.183607 sharpe=0.765256 sharpe_excess=0.738828 max_drawdown=-0.336892 total_return=4.738133 turnover=1.269080 n_trades=57
OOS cagr=0.202800 ann_vol=0.149076 sharpe=1.313094 sharpe_excess=0.996561 max_drawdown=-0.187526 total_return=0.686153 turnover=10.024737 n_trades=21
OOS ETF_SWITCHES: 5
SPY benchmark OOS cagr=0.228436 ann_vol=0.152984 sharpe=1.421345 sharpe_excess=1.112810 max_drawdown=-0.187526 total_return=0.789828 turnover=0.036299 n_trades=11
FULL cagr=0.087668 ann_vol=0.127244 sharpe=0.724274 sharpe_excess=0.631490 max_drawdown=-0.218299 total_return=3.161782 turnover=79.156584 n_trades=145
FULL ETF_SWITCHES: 39
SPY benchmark FULL cagr=0.147139 ann_vol=0.178858 sharpe=0.857301 sharpe_excess=0.790719 max_drawdown=-0.336892 total_return=9.270273 turnover=1.305379 n_trades=68
```

默认策略在 IS、OOS 和全期的 CAGR、普通夏普及 BIL 超额夏普均低于同段 SPY 基准。策略缩小了 IS 和全期最大回撤，OOS 最大回撤与基准相同（官方日志第 13–21 行）。

## 主要问题

1. **中｜分配款提前进入买入预算。** 仿真把除息日应收款在当天收盘计入现金，后续开盘便可使用。同一开盘也允许立即动用卖出净所得。这些资金假设已披露。可直接从执行路径确认，SPY 基准把 2025 年 9 月分配款用于 10 月首个交易日开盘再投入，早于发行人公告中的 10 月 31 日支付日。尚未量化对策略或基准的影响（`strategy.py:243–266,381–384`，`README.md:55`，`data_cache/SPY_2007-07-01_2026-01-01.csv:4587,4595`）。[SPY 发行人分配公告](https://links.sgx.com/FileOpen/SPY%20-%20September%202025%20-%20Attachment.ashx?App=Announcement&FileID=858263)
2. **中｜固定基金组合存在事后选择偏差。** SPY、BIL 由配置指定并由代码锁定，且要求两只基金覆盖全段。策略未定义样本起点的基金筛选规则、退市处理或替换机制。结果适用于这组基金，无法据此估计当时所有候选 ETF 的表现（`config.yaml:2–9`，`strategy.py:110–125,311–313`，`README.md:52`）。
3. **中｜OOS 是回溯留出。** IS 为 2009-01-02 至 2023-02-28，OOS 为 2023-03-01 至 2025-12-31。稳健性试验输入截断于分割日前，正式路径沿用 IS 仓位和现金，追加 OOS 后逐日比对正式 IS 结果。分割对应预印本发布后的首个完整月份，但实现晚于该分割日，且 OOS 仅有 5 次 ETF 切换（`config.yaml:5–9`，`strategy.py:344–377,385–395`，`README.md:28,47,53`；官方日志第 12–17 行）。[预印本首次提交记录](https://arxiv.org/abs/2302.01816)
4. **低｜两只 ETF 同日缺行会通过日历校验。** 程序只比较两份索引是否一致并检查首尾覆盖，共同缺失的交易日可能改变月末信号或月初成交对应的日期。两份现有缓存的日期索引一致，无法仅据此排除共同缺行（`strategy.py:109–126,193–201`，`README.md:54`）。
5. **低｜运行路径记录与编排器提供的复跑路径不同。** `backtest_results.md:5–7` 记录策略目录及原名日志路径，本次引用的命令和日志来自审查副本。审查副本内同名日志、官方复跑日志和结果内嵌日志的字节一致。该差异不影响数字核对。

## 数据与滞后

- 数据仅为 SPY、BIL 的 Yahoo Finance 免费公开日行情及公司行动。缺缓存时，网络请求限定到对应代码的公开 chart 端点并禁止重定向。官方日志的 `DATA_FETCHED_AT` 与两份缓存首行一致。执行路径无 CRSP、WRDS、PERMNO、加密资产数据下载、付费 API、券商接口或下单代码（`strategy.py:43–99,103–126,232–270,311–337`，`README.md:27`）。[Yahoo Finance 历史数据说明](https://help.yahoo.com/kb/finance/historical-prices-adjusted-close-sln2311.html) · [yfinance 数据来源说明](https://github.com/ranaroussi/yfinance)
- 月末收盘后使用当日 OHLC 和按除息日记录的分配事件。输入没有财报、宏观数据或其他需另加发布滞后的变量。两份缓存均为事后下载的单次快照，无法据此重建行情修订或分配金额的逐日公开版本。BIL 日总收益仅用于事后计算超额夏普（`strategy.py:82–98,129–138,204–225,273–287,385–395`，`README.md:45,54`）。
- 佣金每买卖腿 2 bp，滑点每腿 3 bp，两项均按开盘成交额计入现金账。买入时预留费用，卖出时从所得扣减。分数份额、同开盘先卖后买及税费、结算、盘口深度、市场冲击与部分成交的简化均有披露（`config.yaml:10–13`，`strategy.py:239–265,295–299`，`README.md:29–30,55`）。
- 实现与 README 所述的月度无跳跃 Heston 波动率择时一致。原论文使用带 Merton 跳跃的 Heston 模型，结合贝叶斯回归和粒子滤波，并比较三个指数上的 MACD、RSI 和被动策略。本实现用历史 SPY 拟合方差、预测波动率并依阈值切换 SPY／BIL，README 已披露这项方法差异（`README.md:7–13,57`，`strategy.py:141–190,204–225,295–299`）。[原论文第 2–3 节](https://arxiv.org/pdf/2302.01816)

## 第二遍：滞后与幸存者偏差

- **信号及成交。** 从配置入口沿月份配对、模型窗口、目标映射重读到成交。默认滞后一交易日，且代码拒绝小于一日的滞后。对月末信号日 t，`stop` 为 t 的位置加一，右端排他的切片只读到 t，成交发生在后续交易日的开盘。整段日收益和方差代理虽先构造，运算只依赖当日及上一日，平滑与正向滤波使用已截取的窗口。未来 21 日方差由模型条件期望给出，未读实际未来收益或标签（`config.yaml:10–11,14–20`，`strategy.py:129–145,168–190,193–225,243–267,295–299,321–334`）。
- **缺值和发布时间。** 无前填或后填报价。行情缺值由校验拒绝，`fillna(-1)` 标记当天没有调仓目标。未使用 `Adj Close`。BIL 缓存在反向拆股前后使用统一份额基准，两日价格连续。按同一基准缩放报价及分配额会反向缩放模拟份额，保持成交金额和收益比率。分配金额的历史版本仍不可追溯，支付日也未进入资金模型，见主要问题第 1 项（`strategy.py:65–67,105–126,129–138,232–267`，`data_cache/BIL_2007-07-01_2026-01-01.csv:2626–2628`）。
- **基金成立、退市及指数成员。** 两只基金均先于缓存首日成立并上市，未拼接成立前行情，官方样本也未触及退市。代码直接使用 ETF 自身历史价格，不重建指数成分股。实时可以对这两只已上市基金运行既定信号，但代码只接纳这对事后仍存续的基金，也没有可在样本起点执行的筛选或替换规则，固定名单偏差仍在（`config.yaml:2–9`，`strategy.py:71–79,103–126,311–313`，`README.md:52`）。[SPY 发行人基金资料](https://www.ssga.com/us/en/intermediary/etfs/state-street-spdr-sp-500-etf-trust-spy) · [BIL 发行人基金资料](https://www.ssga.com/us/en/intermediary/etfs/state-street-spdr-bloomberg-1-3-month-t-bill-etf-bil)

## 成交数量检查

**判定：通过。** 卖出全部原持有份额，按成交日开盘价确定卖出金额。买入份额等于开盘已有现金加卖出净所得，再除以买入费用系数和目标 ETF 的开盘价。换手分母也用开盘组合价值。当天分配款在成交后入账，`closing` 和 `previous_value` 只进入日终估值和收益记录。策略与基准共用该路径，卖出份额、买入份额、成交金额及剩余现金均不依赖成交日收盘价或更晚的价格（`strategy.py:234–269,295–299,381–384`）。

## 参数敏感性

- 正式设置为月度调仓、252 交易日拟合窗口、10 日方差代理平滑、21 日预测期限、20% 年化波动率阈值、512 粒子、随机种子 415、滞后一交易日，单边佣金及滑点分别为 2 和 3 bp。漂移、均值回复速度、长期方差、方差波动率和冲击相关性按月估计，校准和滤波设置参数边界与方差下限（`config.yaml:10–24`，`strategy.py:29–40,141–190,193–225,295–299`）。
- 日志记录 7 组 IS 配置（含默认）。默认 CAGR 为 `0.065987`。将窗口改为 210 日或 294 日，CAGR 分别为 `0.082489` 和 `0.075446`，成交腿也从 124 降到 111 或 116，表明窗口影响换仓路径。阈值改为 18% 或 22%，CAGR 为 `0.069688` 和 `0.070123`。阈值附近的预测差异可以触发整仓切换（官方日志第 4–11 行，`strategy.py:295–299,344–369`）。
- 三倍成本下 IS CAGR 降至 `0.060786`，成交腿仍为 124。用 21 日历史实现波动率替代 Heston 后，IS CAGR 为 `0.087144`、普通夏普为 `0.739672`，高于默认的 `0.065987` 和 `0.583618`。现有 IS 对照缺乏支持 Heston 增量价值的证据（官方日志第 4、9–10 行）。
- 正式 OOS 仅报告默认配置。日志没有检验预测期限、平滑、粒子数、随机种子、成交滞后、参数边界或参数交互，无法判断这些设定的稳健性。本次仅复用官方日志与代码证据，未新增试跑、调参或使用 OOS 选择参数（`strategy.py:344–377`）。

## 建议

- 保留默认设置和已回测记录。若继续评估，优先将除息应收款与开盘可用现金分账，按发行人实际支付日释放资金，并用交易所日历核对缺行。
- 后续先冻结基金准入、退出规则和参数，再积累新的样本外记录。在 IS 保留同成本、同成交时点的历史实现波动率对照，用于评估增加 Heston 校准是否带来增量价值。
