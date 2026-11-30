# REVIEW（Codex 自审）— 833_continuous_time_path_dependent_explorato

- 审查人：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）自审
- 说明：此次入库前审查为作者（Codex）自审，不是独立第三方审查。此会话与编写会话分开，此副本的策略代码由先前会话编写。
- 审查时间：2026-11-28 04:18:03 CET（Europe/Oslo）
- 结论：PASS
- 复跑：编排器在 `cd /workspace/codex_runs/quant_burn/review_runs/833_continuous_time_path_dependent_explorato_self && /workspace/investment-system/strategies/.venv/bin/python strategy.py` 下于 2026-11-28 04:14:01 CET 开始运行，退出码 0，耗时 4 秒。日志 `/workspace/codex_runs/quant_burn/review_runs/833_continuous_time_path_dependent_explorato_self/codex_rerun_logs/rerun_20261128_041445.log`，实算 SHA-256 为 `23ea1fa56a7f6a5f7447511bd4eec52c2f265f5169c856a08603fcd3ff09731e`，与 `backtest_results.md:8` 一致。复用此官方日志，本会话未另行运行策略或做参数探测。

## 数字核对

`backtest_results.md:15–32` 的完整日志块与官方复跑日志逐字节一致，包括样本内变体、策略和 SPY 的分段指标及 `RESULTS_JSON`。报告所列命令与日志路径指向原目录，复跑命令与日志路径以上述编排器记录为准（`backtest_results.md:5–8`）。

```text
PARAM_COMBOS_TRIED: 7
IS: {"cagr": 0.053678587070957295, "ann_vol": 0.10822093540467033, "sharpe": 0.5374500849544974, "sharpe_excess": 0.49087755144781, "max_drawdown": -0.15111449266874566, "total_return": 1.104459834534842, "turnover": 8.425175345459786, "n_trades": 529}
BENCHMARK SPY IS: {"cagr": 0.1315894813049283, "ann_vol": 0.18358821749410958, "sharpe": 0.7656086562785004, "sharpe_excess": 0.7378093723153616, "max_drawdown": -0.3372273754869104, "total_return": 4.807665503335246, "turnover": 0.07020308191529609, "n_trades": 1}
OOS: {"cagr": -0.010824785208779386, "ann_vol": 0.09582860290295446, "sharpe": -0.06565237072895769, "sharpe_excess": -0.5588078349304194, "max_drawdown": -0.13175388428247004, "total_return": -0.02936121158720162, "turnover": 10.281090609432377, "n_trades": 115}
BENCHMARK SPY OOS: {"cagr": 0.22067161123788237, "ann_vol": 0.15212431059260156, "sharpe": 1.3867759771054513, "sharpe_excess": 1.0758721446479322, "max_drawdown": -0.18753270723339732, "total_return": 0.7262984619505417, "turnover": 0.0, "n_trades": 0}
FULL: {"cagr": 0.04299228564507329, "ann_vol": 0.10631896026190193, "sharpe": 0.4492384502824418, "sharpe_excess": 0.3379263923464696, "max_drawdown": -0.15111449266874566, "total_return": 1.0426703440562943, "turnover": 8.724656526970799, "n_trades": 644}
BENCHMARK SPY FULL: {"cagr": 0.14551146383972458, "ann_vol": 0.17887706789200503, "sharpe": 0.8492859670825345, "sharpe_excess": 0.7827105807598335, "max_drawdown": -0.3372273754869104, "total_return": 9.025764025930895, "turnover": 0.05887470807957245, "n_trades": 1}
```

模拟成交按标的和成交时点计数，名义金额须超过当时组合价值的 `1e-9`。样本内 529 笔、样本外 115 笔，合计 644 笔，与报告摘要一致。主程序也要求两段均有成交（`strategy.py:234–249`、`strategy.py:321–337`、`strategy.py:405–412`、`backtest_results.md:9`）。

## 主要问题

1. **严重度 中｜固定资产池及缺少退出规则。** 回顾性选定并保留九只全期存续基金，后来单列的房地产和通信服务板块未进入资产池。起始名单当时可知，但代码没有按历史时点更新资格、处理停牌或退市。缺价会使正式配置报错，结果应按该固定篮子解读（`config.yaml:2`、`strategy.py:126–142`、`strategy.py:389–399`、`README.md:49`）。
2. **严重度 中｜分配与开盘执行近似。** 旧仓在除息日开盘即按开盘价再投资，早于实际到账时会改变当日估值和可用于调仓的金额。XLF 向持有人分派 XLRE 的事件依赖 Yahoo 的拆分归一化，代码没有接收、持有或处置 XLRE 的账务。模型还假设按所见开盘价成交、零碎单位可用、卖出资金立即可用。README 已披露这些近似（`strategy.py:144–155`、`strategy.py:234–249`、`README.md:51–53`）。[XLF 基金申报](https://www.sec.gov/Archives/edgar/data/1064641/000119312516698468/filename1.htm)
3. **严重度 中｜样本外表现弱。** 样本外 CAGR 为 -1.08%，夏普为 -0.066，同期 SPY 为 22.07% 和 1.387。策略的样本外波动和最大回撤均小于 SPY，年化双边换手仍约为 10.28 倍。后段分界是事后设置的，SPY 满仓与策略可持现金的风险敞口不同（`codex_rerun_logs/rerun_20261128_041445.log:13–14`、`config.yaml:6–10`、`README.md:50`、`README.md:55`）。
4. **严重度 低｜结果标识含多余空格。** `config.yaml:1` 在 `833_` 后包含一个空格，原样进入 `RESULTS_JSON.strategy`，与目录名及报告标题不一致，按精确字符串索引时可能发生错配（`strategy.py:427–435`、`codex_rerun_logs/rerun_20261128_041445.log:18`、`backtest_results.md:1`）。

## 数据与滞后

- 行情仅来自免费公开的 Yahoo Finance 日线和公司行动，经 `yfinance.download` 获取或读取本地快照，使用 `auto_adjust=False`、`repair=False`。仅请求配置中的美国 ETF。未见 CRSP、WRDS、PERMNO、付费接口或加密货币数据请求。买卖逻辑仅更新模拟账簿，未见券商接口或实际下单代码（`config.yaml:2–4`、`strategy.py:84–122`、`strategy.py:234–249`、`strategy.py:382–435`）。[yfinance 项目说明](https://github.com/ranaroussi/yfinance)
- 收盘信号使用到当日为止的行情与回撤，默认下一交易日开盘执行。手续费和滑点各为每边 5 个基点，合计每边 10 个基点，均进入现金账。日换手为买卖名义金额之和除以调仓前开盘净值，按日均换手乘 252 年化。税费、市场冲击、结算与流动性干扰省略（`config.yaml:12–15`、`strategy.py:59–67`、`strategy.py:234–282`、`strategy.py:328`、`README.md:26`、`README.md:51`）。
- 全样本为 2009-01-02 至 2025-12-31，样本内截至 2023-03-31（含），样本外始于 2023-04-03。正式路径先连续模拟再按日期切指标，后段继承仓位、现金、历史峰值与平滑回撤。BIL 的同期收益用于事后计算超额夏普，持有的现金为零息。两段的收益和回撤指标各自以段首重新起算（`README.md:24–25`、`strategy.py:252–284`、`strategy.py:310–337`、`strategy.py:405–421`）。
- 相似度公式与论文第 2.1 节一致。代码用 ETF、固定平衡簇、簇内代表与月度长仓均值–方差优化，回撤反馈以当前及平滑回撤驱动风险厌恶。README 对这些调整和未实现的连续时间 HJB、熵探索、高斯策略及 LSTM 求解已有说明。论文第 3 节明确每簇随机选一只，第 6 节的抽样措辞与同节给出的资产维数有歧义（`strategy.py:160–231`、`strategy.py:287–307`、`README.md:9–13`、`README.md:54`）。[Fang 原论文](https://arxiv.org/html/2303.02298v1)

## 第二遍：滞后与幸存者偏差

- **执行时序。** 每月首个交易日当期窗口截至 `row + 1` 的排他边界，含信号日收盘，无未来收益标签、全样本拟合或全期标准化。收盘后将权重写入 `row + signal_lag_sessions` 的队列，校验要求滞后至少一日。成交先于当日日内因子入账，没有同收盘信号的同收盘成交（`strategy.py:262–282`、`strategy.py:290–304`、`strategy.py:359–361`）。
- **缺价与发布。** 以 SPY 的开盘记录确定会话，逐行检查各资产开收盘价，未做前填、后填或插值。缓存中 SPY 有开盘价的各行均有所有标的的开收盘记录。策略未用宏观、财报或其他需另设发布滞后的输入。公司行动只按历史快照的日期和金额入账，缓存没有公告时点或付款日，故无法逐笔确认除息日开盘前可得性及实际到账。若 Yahoo 对同一收益计算所用的开盘、前收盘及分配金额作一致的等比例重述，该比例会相消。事后修订或比例不一致的影响仍无法排除（`strategy.py:126–157`、`strategy.py:296–304`、`strategy.py:405–410`、`README.md:42–43`、`README.md:51–53`）。
- **历史资格。** 配置中的九只板块基金与发行人记录的首批名单一致，均早于暖身期成立，SPY 与 BIL 也早于暖身期。缓存首末交易日均有这些基金的报价，未见成立前成交或样本内退市。代码不读取今日或历史标普个股成分名单，而直接使用 ETF 历史行情。起始时固定首批基金的规则可以当时实施，但本回测的名单系回顾性设定，无逐时点资格或退市规则，仍有池选择与幸存者偏差风险（`config.yaml:2–10`、`strategy.py:126–142`、`strategy.py:287–300`、`strategy.py:389–399`、`README.md:49`）。[板块基金年报](https://www.sec.gov/Archives/edgar/data/1064641/000095012312013525/b30061a1nvcsr.htm) · [SPY 发行人资料](https://www.ssga.com/us/en/intermediary/etfs/state-street-spdr-sp-500-etf-trust-spy) · [BIL 发行人资料](https://www.ssga.com/us/en/intermediary/etfs/state-street-spdr-bloomberg-1-3-month-t-bill-etf-bil)

## 成交数量检查

**PASS。** 设成交日为 `d`。旧仓先用 `(open_d + distribution_d) / prev_close` 标记至开盘的总收益价值，再与现金合成开盘净值。程序以排队目标权重乘该净值、减开盘旧仓美元价值，得到买卖名义金额。买单仅按手续费、滑点和卖出后的可用现金同比缩减。回测使用美元头寸及可分割份额，名义金额与成交后剩余头寸均在开盘计算完成。`close_d / open_d` 在成交函数返回后才用于估值。固定前收、当日开盘、分配及已排队权重，改变 `close_d` 不会改变当日成交金额或费用（`strategy.py:144–155`、`strategy.py:234–249`、`strategy.py:262–282`）。

## 参数敏感性

- 默认参数包括月频调仓、聚类窗口 120 日、矩估计窗口 75 日、4 簇、累计收益差与余弦混合权重 0.50、退火温度 0.20 降至 0.002、240 步、2 次重启、种子 833。均值和协方差收缩分别为 0.65 和 0.15，单只目标权重上限 45%，基础风险厌恶 4，回撤半衰期 21 日、敏感度 10，执行滞后 1 日，每边费用与滑点各 5 个基点（`config.yaml:12–37`、`strategy.py:170–231`、`strategy.py:274–307`）。
- 官方日志只有默认配置和六个样本内单项变体。默认样本内 CAGR 5.37%，最大回撤 -15.11%。矩窗口改为 60 日后，CAGR 降至 2.52%，夏普由 0.537 降至 0.284。改为 90 日后，CAGR 为 4.35%，最大回撤为 -18.95%。短期矩估计是已观察到的敏感项（`codex_rerun_logs/rerun_20261128_041445.log:3–11`）。
- 敏感度改为 7 和 13 时，样本内 CAGR 分别为 5.61% 和 5.10%，最大回撤分别为 -15.69% 和 -14.76%。改成固定风险厌恶时，CAGR 为 6.64%，最大回撤扩大至 -17.54%。这组对照显示回撤反馈下的收益与回撤取舍。费用与滑点同时翻倍后，样本内 CAGR 降至 4.41%，对应高换手下对摩擦的敏感性（`codex_rerun_logs/rerun_20261128_041445.log:6–11`）。
- 变体数据在样本内末日截断，正式路径直接读取预设参数。日志未覆盖聚类窗口、簇数、随机种子、收缩、仓位上限、回撤半衰期或执行滞后的变化。聚类代表的离散切换可能改变仓位与换手，现有结果只能判断已测的局部扰动（`strategy.py:171–209`、`strategy.py:296–305`、`strategy.py:364–375`、`strategy.py:405–422`）。

## 建议

1. 在登记结果时保留固定资产池和样本外结果的说明，并对齐结果标识、复跑路径与日志引用。
2. 后续研究可预先登记按时点可执行的基金纳入和退出规则，记录分配公告与付款日期，分别记账应收分配与可用现金，并显式模拟 XLRE 分派。
3. 如扩展稳健性研究，将参数比较限定在样本内，预先固定候选、风险相近的基准及其评价规则，再用新增的后续区间评估。
