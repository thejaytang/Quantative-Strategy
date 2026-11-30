# REVIEW（Codex 自审）— 907_universal_portfolios_in_continuous_time

- 审查人：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）自审
- 说明：此次入库前审查为作者（Codex）自审，不是独立第三方审查。审查在单独会话中进行，本会话未编写策略。
- 审查时间：2026-11-28 05:55:48 CET（Europe/Oslo）
- 结论：PASS
- 复跑：编排器执行 `cd /workspace/codex_runs/quant_burn/review_runs/907_universal_portfolios_in_continuous_time_self && /workspace/investment-system/strategies/.venv/bin/python strategy.py`，开始于 2026-11-28 05:44:27 CET（Europe/Oslo），耗时 3 秒，退出码 0，已回测。本会话复用该官方日志，未另起回测。日志路径 `/workspace/codex_runs/quant_burn/review_runs/907_universal_portfolios_in_continuous_time_self/codex_rerun_logs/rerun_20261128_054453.log`，实算 SHA-256 为 `e3ba193f20d28e567c0c48d2af148a7d3328dfa14861bc24acd40af2496e6096`，与 `backtest_results.md:8` 一致。

## 数字核对

`backtest_results.md:15–34` 的完整日志摘录与官方日志逐字节一致。六组策略与基准指标均与 `RESULTS_JSON` 一致。策略样本内 7548 笔、样本外 5151 笔，合计 12699 笔，与 `backtest_results.md:9` 一致。模拟器按 ETF 的非零买卖金额计笔并汇总，官方运行也对没有模拟成交或现金为负的结果报错。策略确有模拟买卖（`strategy.py:254–267`、`strategy.py:275–284`、`strategy.py:307–308`、`strategy.py:368–371`）。

```text
PARAM_COMBOS_TRIED: 6
MIN_CASH: 0
IS strategy: {"cagr": 0.08348535039036764, "ann_vol": 0.07655072432841391, "sharpe": 1.0859177668245694, "sharpe_excess": 1.0311563595250868, "max_drawdown": -0.11256577970287684, "total_return": 1.2267819384257201, "turnover": 1.413899788919688, "n_trades": 7548}
IS benchmark: {"cagr": 0.08378468839372077, "ann_vol": 0.07678024424124545, "sharpe": 1.0864991902175583, "sharpe_excess": 1.0318770848461325, "max_drawdown": -0.11675052589390544, "total_return": 1.232931804201701, "turnover": 1.4730911601332328, "n_trades": 7548}
OOS strategy: {"cagr": 0.09024806836149968, "ann_vol": 0.11501343428283504, "sharpe": 0.8089082305047981, "sharpe_excess": 0.5712058360365171, "max_drawdown": -0.2286853766752126, "total_return": 0.8016835367915509, "turnover": 1.4811054238215258, "n_trades": 5151}
OOS benchmark: {"cagr": 0.08904637993888453, "ann_vol": 0.11475519935500772, "sharpe": 0.800847231580548, "sharpe_excess": 0.5626018545197264, "max_drawdown": -0.22795891963173742, "total_return": 0.788196279920111, "turnover": 1.532654044541857, "n_trades": 5151}
FULL strategy: {"cagr": 0.08622338938945706, "ann_vol": 0.09405501266522112, "sharpe": 0.9265482283657126, "sharpe_excess": 0.7822822181053927, "max_drawdown": -0.22868537667521316, "total_return": 3.0119563584863585, "turnover": 1.4411599058879034, "n_trades": 12699}
FULL benchmark: {"cagr": 0.08591587736810302, "ann_vol": 0.09403816012874089, "sharpe": 0.923680709716254, "sharpe_excess": 0.7793718185339245, "max_drawdown": -0.2279589196317363, "total_return": 2.9929203455888143, "turnover": 1.4972512056162488, "n_trades": 12699}
```

## 主要问题

1. **中｜资产池有幸存者和事后选择偏差。** 以事后选定且存续的 SPY、TLT、GLD 跑完整历史。等权基准共用这三只 ETF，比较结果只适用于这组标的。README 已披露（`config.yaml:2–3`、`strategy.py:320–325`、`strategy.py:362–363`、`README.md:42`）。
2. **中｜公司行动的可用时点与再投资时点有限制。** 日线缓存仅保留下载时刻，程序默认除息金额在除息日收盘已知，并允许当日收盘按全额、免税且无额外费用折成份额。若派付晚于除息日，模拟会提前获得再投资敞口。README 已披露该假设，快照无法逐笔排除迟报或事后修订（`strategy.py:110–129`、`strategy.py:275–280`、`strategy.py:287–290`、`README.md:31`、`README.md:44–45`）。
3. **中｜开盘执行假设理想化。** 策略和等权以同一批开盘价同步定量并全额成交，允许分数份额与卖款即时抵买；固定成本扣款未刻画成交延迟、开盘深度、部分成交或非线性冲击（`strategy.py:245–267`、`strategy.py:278`、`README.md:25–26`、`README.md:44`）。
4. **中｜样本外是历史留出。** 代码先在截至 2019-12-31 的输入上做敏感性检查，再用固定默认配置贯穿样本内外，且逐日精确核对默认配置的样本内路径。论文及策略选题晚于部分样本外行情，结果支持历史上的时间切分比较，缺少事先锁定的未来数据检验（`config.yaml:5–8`、`strategy.py:312–316`、`strategy.py:342–366`、`README.md:23`、`README.md:43`）。
5. **低｜精确非零会计入数值微单。** 二分法只试中点，即使满额持仓已精确符合目标，也可能返回略低的目标价值。随后 `count_nonzero` 会把极小的名义差额计作成交。成交笔数不代表有最低规模的成交，官方日志的正换手仍反映有实际模拟调仓（`strategy.py:249–267`、官方日志第 18 行）。
6. **低｜运行与审查文件的文档路径有差异。** `backtest_results.md:4–7` 记的是原目录命令及日志路径，审查文件名也与本次交付不同。审查副本中的 `logs/run_20261128_054427.log` 与官方复跑日志逐字节一致，报告所列数字、哈希、退出码和耗时与官方记录一致。

论文与实现的核对覆盖定理 3.1 的按组合价值混合，以及定理 4.1(a) 证明里的对数价值公式。`strategy.py:211–242` 的等面积网格、滚动路径增量和日收益外积符合 `README.md:7–11` 所描述的日频近似。有限网格、滚动重置、开盘滞后和摩擦是已披露的实现设定，回测收益不继承连续路径下的理论恒等式或界（`README.md:46`）。[论文 v4](https://arxiv.org/html/2504.11881v4)

## 数据与滞后

- 数据只来自 Yahoo Finance 免费公开日线。程序优先读取已有的四份 CSV，仅缺缓存时才允许访问匿名 Yahoo 图表端点。配置限于三只 ETF 和计量用的 BIL，未见 CRSP、WRDS、PERMNO、加密货币抓取、付费数据接口、券商接口或实际下单代码（`strategy.py:66–109`、`strategy.py:122–130`、`strategy.py:167–171`、`strategy.py:391–396`、`config.yaml:2–3`）。
- 收盘信号用截至当日的收盘价及除息分配，下一交易日才在开盘定量并成交。模型读取 `Open`、`Close`、股息及适用的资本利得分配，`Adj Close` 不进入计算。BIL 的同日总收益只用于事后超额夏普；代码没有需要另行施加财报或宏观发布时间滞后的输入（`strategy.py:192–208`、`strategy.py:223–234`、`strategy.py:275–290`、`strategy.py:293–304`、`strategy.py:357–367`、`README.md:31`）。
- 买卖两侧按各自名义金额扣交易成本 2 bp、滑点 3 bp，合计每侧 5 bp。滑点作为现金成本扣除。基准沿用相同成交及摩擦模型。换手以买卖额绝对值之和除以开盘成交前净值、再按 252 个交易日年化（`config.yaml:12–13`、`strategy.py:54`、`strategy.py:245–267`、`strategy.py:307`、`strategy.py:333–340`、`strategy.py:362–363`、`README.md:26`）。

## 第二遍：滞后与幸存者偏差

- **滞后。** 重新从入口追到执行循环。成交行 `r` 对应信号行 `r - lag`，累计数组的排他终点是 `r - lag + 1`，故收益和外积最多取到信号日。再平衡在 `opens[r]`，随后才用 `closes[r]` 结算收盘净值。日期必须逐行匹配且开、收盘价有效，未见前填、后填或重复日替代。目标计算不读取未来标签、当日成交后的收益或 BIL。除息金额的原始发布时间、历史修订及派付滞后仍受上述快照限制（`strategy.py:173–175`、`strategy.py:192–208`、`strategy.py:223–242`、`strategy.py:275–290`、`strategy.py:357–367`）。
- **幸存者偏差。** 三只组合 ETF 与 BIL 均在预热前已经成立，副本缓存均覆盖配置的首末日，未见上市前回填或样本内退市记录。执行逻辑直接使用基金报价，不用历史或当前指数成分名单。全期缺行会报错，代码无退市处置或替换规则；标的可在起始日持有，但事后按存续结果选出的同一资产池无法由当时可知的规则复现（`config.yaml:2–8`、`strategy.py:192–208`、`strategy.py:320–325`、`strategy.py:394–396`、`README.md:42`）。[SPY](https://www.ssga.com/us/en/individual/etfs/state-street-spdr-sp-500-etf-trust-spy) · [TLT](https://www.ishares.com/us/products/239454/TLT) · [GLD](https://www.ssga.com/us/en/individual/etfs/spdr-gold-shares-gld) · [BIL](https://www.ssga.com/us/en/individual/etfs/state-street-spdr-bloomberg-1-3-month-t-bill-etf-bil)

## 成交数量检查

**通过。** `strategy.py:278` 只向成交函数传入成交日开盘价。`strategy.py:245–267` 以开盘价和隔夜股数算旧仓市值，加成交前现金，再用二分法求扣费后的目标金额与买卖差额，最后用同一开盘价换算股数。目标名义金额、成交额及成交后股数均不使用成交日收盘价或更晚报价。`strategy.py:277–280` 另将归属隔夜仓的固定分配额于除息日收盘折为新增份额。该收盘价影响再投资份额和此后的持仓，新增份额不回流至当日开盘求解，也未计入开盘成交额或笔数。

## 参数敏感性

- 默认窗口 252 个交易日，单纯形每边 20 段，信号滞后 1 个交易日，每侧成本与滑点合计 5 bp。主要结构设定还包括三只固定 ETF、开盘执行及样本分割。官方日志记录一组默认值与五组单变量变更，变更只跑样本内，正式样本外沿用默认配置（`config.yaml:2–22`、`strategy.py:333–360`、官方日志第 3–10 行）。
- 样本内默认 CAGR 为 8.3485%。窗口改为 189、315 日时分别为 8.3004%、8.3554%；网格改为 16、24 段时分别为 8.3486%、8.3485%。摩擦加倍时 CAGR 为 8.2720%，超额夏普由 1.0312 降至 1.0219。以上按日志四舍五入。局部窗口和网格扰动未显示明显脆弱性，受测范围内摩擦影响更大。
- 样本内默认 CAGR 低于等权，样本外和全样本 CAGR 仅小幅高于等权，且样本外最大回撤更深。收益优势对未测试的资产池、不同执行滞后、摩擦与窗口的交互及历史区间仍缺少证据。未做额外探测，未用样本外结果挑参（官方日志第 4–10、14–19 行）。

## 建议

按本次门槛记录为已回测。保留默认配置、官方日志和哈希，并使结果文档中的运行路径与审查文件名对应实际交付。若后续要检验相对等权的收益优势，事先约定资产池选择和退市处置规则，跟踪公司行动的公告与派付日期，并在新的留出数据上纳入开盘执行延迟和冲击。交易笔数可采用明确的名义金额口径，避免舍入差额被计入。
