# REVIEW（Codex 自审）— 730_optimal_mean_variance_portfolio_selectio

- 审查人：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）自审
- 说明：此次入库前审查为作者（Codex）自审，不是独立第三方审查。
- 审查时间：2026-11-27 19:35:07 CET（Europe/Oslo）
- 结论：PASS
- 复跑：复用编排器的官方复跑。本审查会话未运行策略。命令为 `cd /workspace/codex_runs/quant_burn/review_runs/730_optimal_mean_variance_portfolio_selectio_self && /workspace/investment-system/strategies/.venv/bin/python strategy.py`，于 2026-11-27 19:30:25 CET 开始，退出码 0，耗时 29 秒，状态为已回测。日志路径为 `/workspace/codex_runs/quant_burn/review_runs/730_optimal_mean_variance_portfolio_selectio_self/codex_rerun_logs/rerun_20261127_193104.log`，实算 SHA-256 为 `5de98b812178b270b04af26d741f70adaee406722dfbe07b2a4bf2fe12721445`，与 `backtest_results.md:6–9` 的运行结果和哈希一致。

## 数字核对

官方复跑日志与副本内 `logs/run_20261127_193025.log` 及 `backtest_results.md:15–31` 内嵌正文逐字节一致。`backtest_results.md:5–7` 使用原目录的归档命令和日志路径。逐项核对策略与 SPY 基准的 IS、OOS、全样本各项指标，均与日志末行 `RESULTS_JSON` 对应数值相同。全样本 297 个模拟成交腿等于 IS 207 个加 OOS 90 个。换仓代码按名义金额变化更新持仓，并按超过微量阈值的 ETF 买卖腿计数，正式运行也对两个期间均有成交设有断言。见 `strategy.py:226–261,352–363`。

```text
REGIME_FIT_FALLBACKS: IS=0 FULL=0
IS: {"cagr": 0.04824874319714767, "ann_vol": 0.10189383106173203, "sharpe": 0.5135395718572174, "sharpe_excess": 0.47281244179862825, "max_drawdown": -0.19479542374112002, "total_return": 0.6007321690367624, "turnover": 6.069606631200431, "n_trades": 207}
BENCHMARK IS (SPY): {"cagr": 0.1335483609559438, "ann_vol": 0.14691128252138097, "sharpe": 0.927069089391078, "sharpe_excess": 0.8980397467826925, "max_drawdown": -0.1935184723480351, "total_return": 2.495718116556524, "turnover": 0.10010892804789974, "n_trades": 1}
OOS: {"cagr": 0.11663642026085697, "ann_vol": 0.12168226005072492, "sharpe": 0.9676007005721875, "sharpe_excess": 0.7527355811062238, "max_drawdown": -0.15727706368471306, "total_return": 0.9351303649807174, "turnover": 4.4884267540207015, "n_trades": 90}
BENCHMARK OOS (SPY): {"cagr": 0.15035271956882124, "ann_vol": 0.20744531436948346, "sharpe": 0.7793599405271001, "sharpe_excess": 0.6531625108342832, "max_drawdown": -0.3372273754869104, "total_return": 1.312174299125258, "turnover": 0.0, "n_trades": 0}
FULL: {"cagr": 0.07337214021715543, "ann_vol": 0.10973170423619288, "sharpe": 0.7002557396860217, "sharpe_excess": 0.587394133850835, "max_drawdown": -0.19479542374112002, "total_return": 2.0976254265044987, "turnover": 5.477057114603256, "n_trades": 297}
BENCHMARK FULL (SPY): {"cagr": 0.13981686585861852, "ann_vol": 0.17208569615860664, "sharpe": 0.8469309352610589, "sharpe_excess": 0.7744895517011902, "max_drawdown": -0.3372273754869104, "total_return": 7.082709586088605, "turnover": 0.06259295799416395, "n_trades": 1}
PARAM_COMBOS_TRIED: 5
STATUS: 已回测
```

## 主要问题

1. **中｜固定资产池有幸存者及事后选品偏差。** `config.yaml:2` 固定四只存续 ETF，代码始终使用该清单，并要求价格面板无缺值。未构建历史候选池、入选准则或清盘替换流程。`README.md:36` 已披露，结果只支持对这组 ETF 的历史比较。见 `strategy.py:39–46,56–83`。
2. **中｜历史 OOS 无法证实设计在样本外开始前冻结。** 代码用同一配置走步重算，并逐一比较加入 OOS 行情前后的 IS 权重。此检查覆盖运行内的数据隔离。论文在 OOS 开始后发表，文件未提供当时已冻结参数和资产清单的时间戳，因此限制了样本外证据的解释。见 `strategy.py:329–357`、`config.yaml:8–19`、`README.md:7,30`。[论文提交记录](https://arxiv.org/abs/2507.19824)
3. **中｜开盘同价定量和成交、除息日即刻再投资均为模拟假设。** 观察到开盘价后以同价完成买卖，忽略开盘报价与成交之间的时差。分配当日即计入组合权益，省略实际到账和再投资间隔。两项假设均已披露。见 `strategy.py:96–105,226–258`、`README.md:28–29,36`。
4. **低｜数据完整性只覆盖已出现的日期。** 价格对齐检查能识别单只 ETF 缺值，但没有用交易所日历核对四只 ETF 同时缺失的交易日。若出现共同缺行，按行定义的滞后和月初换仓日期可受影响。官方缓存的已记录行均有四只 ETF 的有效开盘、收盘与分配字段。见 `strategy.py:64–83,161–177`。
5. **低｜审查文件引用需要随归档更新。** `backtest_results.md:4` 指向 `REVIEW_codex_self.md`，本次按交付要求写入 `REVIEW_OUT.md`。

论文与实现的简化在 README 中已有说明。原文用可观测的连续时间状态、跳扩散和耦合 Riccati 方程推导期末均值—方差反馈解。实现采用潜在两状态估计、离散复合矩和月度长仓权重优化，沿用了区分切换方向的思路。见 `README.md:7–13`、`strategy.py:108–158,205–223`。[论文第 2–4 节](https://arxiv.org/html/2507.19824v1)

## 数据与滞后

- **来源与费用。** 正式路径只读取本地快照或通过 `yfinance.Ticker.history` 获取四只 ETF 的免费公开 Yahoo Finance 日线与分配。官方日志的抓取时间与快照首行一致。代码无付费接口、CRSP、WRDS、PERMNO、加密货币数据、券商接口或下单逻辑。每个买卖腿按开盘名义金额扣 2 bps 手续费和 3 bps 固定滑点，基准首日入场也用同一摩擦。年化换手按买卖双边名义金额求和，README 已披露分数份额、滑点、费用及计值口径。见 `config.yaml:2–5,12–14`、`strategy.py:39–70,226–246,264–278,302–307,361–363`、`README.md:26–29,36`。[yfinance 数据来源](https://github.com/ranaroussi/yfinance#download-market-data-from-yahoo-finances-api)
- **发布口径。** 开盘和收盘取各自时点。BIL 使用市场总回报作超额 Sharpe 参照，无宏观或财务报表序列需要额外加发布滞后。`auto_adjust=False`，使用供应商按拆股统一单位的开收盘，除息因子由当日分配和当日开盘构造并逐日累乘。后续拆股若对此前开收盘及分配使用同一比例，会在历史收益和对应的名义金额计算中抵消。快照只有除息日和事后抓取时间，无法逐条证明分配金额在历史开盘前的公告及修订状态。见 `strategy.py:47–71,96–105,164–184,320–324`、`README.md:27–28`。
- **样本划分。** IS 为 2010-01-04 至 2019-12-31，OOS 为 2020-01-02 至 2025-12-31。四组变体只用截至 IS 的数据，正式参数直接读取配置，无按 OOS 成绩择参的路径。OOS 允许用已发生的交易日更新滚动窗口，并延续 IS 期末持仓。见 `config.yaml:7–10,16–23`、`strategy.py:320–358,365–369`、`README.md:26,30,34`。

## 第二遍：滞后与幸存者偏差

- **信号、标签与成交。** 单独从 `simulate` 回溯到 `rolling_forecasts`。默认 `cutoff = fill - 1`，最小滞后为一个交易日。SPY 拟合窗口止于截点收盘，截点使用过滤概率，历史联合概率的平滑只用该窗口。`gross[first + 1:cutoff]` 的最后一条标签由 `cutoff - 1` 开盘到 `cutoff` 开盘，剔除了需要成交日开盘的标签。随后在月初首个观测交易日开盘执行。未发现同日收盘信号同收盘成交或标签越过截点。见 `config.yaml:12`、`strategy.py:120–126,161–201,250–260,288–289`。
- **补值和时点。** 行情面板不前填或回填开收盘，对合并后缺值直接报错。开盘合成因子只累乘到本日。未发现用后来报价填补早期行情或漏加宏观数据发布滞后。除息分配公告时点和供应商历史修订仍受上述快照限制。见 `strategy.py:57–83,96–105,164–184`。
- **幸存者偏差。** SPY、IEF、TLT、BIL 在 2007-06-01 预热起点前均已成立，官方快照覆盖样本内四只基金，程序无成立前价格回填。用已有基金代码从当时开始配置在时间上可行；当前档案没有证明清单源自当时可执行的筛选规则，也无退市或清盘处理。策略直接使用 ETF 报价，未回套今天的指数成分股。见 `config.yaml:2–10`、`strategy.py:39–83`、`README.md:36`。[SPY](https://www.ssga.com/us/en/intermediary/etfs/state-street-spdr-sp-500-etf-trust-spy) · [IEF](https://www.ishares.com/us/products/239456/ishares-710-year-treasury-bond-etf) · [TLT](https://www.ishares.com/us/products/239454/TLT) · [BIL](https://www.ssga.com/us/en/intermediary/etfs/state-street-spdr-bloomberg-1-3-month-t-bill-etf-bil)

## 成交数量检查

**结论：PASS。** `rebalance` 先用旧份额乘成交日合成开盘价并加现金，求出换仓前价值。随后用相同开盘价、滞后目标权重和每腿摩擦求解扣费后可用金额、各 ETF 的成交名义金额和现金余量。目标份额为目标金额除以开盘价。开盘合成因子只含截至当日的开盘和分配，成交日收盘与之后的价格均未用于定量。`simulate` 更新份额后才用当日收盘标记净值，`previous_value` 仅用于收益计算。见 `strategy.py:96–105,226–246,250–260`。

## 参数敏感性

主要参数为两状态、252 个交易日的滚动窗口、21 个交易日的预测期、20 个等效观测的收缩先验、风险厌恶系数 8、月度换仓、一个交易日滞后，以及每腿 2 bps 手续费和 3 bps 滑点。每期权重须非负且合计为 1。见 `config.yaml:12–23`、`strategy.py:108–115,129–158,161–176,205–223`。

下表只使用官方日志中的 IS 对照，数值经舍入。见 `codex_rerun_logs/rerun_20261127_193104.log:3–9,15`。

| IS 规格 | CAGR | Sharpe | 模拟成交腿 |
| --- | ---: | ---: | ---: |
| 默认，风险厌恶 8 | 4.82% | 0.514 | 207 |
| 风险厌恶 6 | 4.53% | 0.460 | 181 |
| 风险厌恶 10 | 5.23% | 0.582 | 219 |
| 仅按到达状态估计 | 4.94% | 0.528 | 204 |
| 手续费与滑点均乘 3 | 4.19% | 0.454 | 207 |

风险厌恶变化会改变成交频度及收益风险表现。费用上调后 CAGR 和 Sharpe 均下降，约 6.07 倍的默认 IS 年化双边换手使结果依赖费用假设。仅按到达状态的对照在 IS 的 CAGR 和 Sharpe 略高，现有证据不足以支持显式区分切换方向有增益。日志中 IS 和全样本的状态拟合回退次数均为 0。窗口、预测期、收缩先验、状态数和成交滞后都未做对照，少数切换事件与固定的月长近似仍可能影响权重稳定性。见 `strategy.py:129–158,329–350`、`README.md:34–36`。本审查只使用官方日志及代码判断敏感性，未追加探测或调整参数。

## 建议

- 用历史时点可得的基金名单和规则记录成立、清盘与替换，按交易所日历检查共同缺日，并保存快照哈希及分配公告时间。
- 在后续研究中用前收定量、次日开盘成交，或用可观察的开盘后报价区分定量与成交时点，并对照按实际到账再投资的处理。
- 后续仅用 IS 对窗口、预测期和收缩强度做小范围对照，同报相对 SPY 与仅按到达状态对照的结果。归档时将结果文件中的审查文件名与本报告对齐。
