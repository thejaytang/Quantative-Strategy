# REVIEW（Codex 自审）— 571_robust_and_sparse_portfolio_selection_qu

- 审查人：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）自审
- 说明：此次入库前审查为作者（Codex）自审，不是独立第三方审查。本审查会话未编写这份策略。
- 审查时间：2026-11-27 12:08:59 CET（Europe/Oslo）
- 结论：FAIL
- 复跑：`cd /workspace/codex_runs/quant_burn/review_runs/571_robust_and_sparse_portfolio_selection_qu_self && /workspace/investment-system/strategies/.venv/bin/python strategy.py`。编排器在副本上于 2026-11-27 11:58:49 CET（Europe/Oslo）启动，耗时 55 秒，退出码 0。本会话复用该日志，未再次运行策略。日志 `/workspace/codex_runs/quant_burn/review_runs/571_robust_and_sparse_portfolio_selection_qu_self/codex_rerun_logs/rerun_20261127_115953.log` 的 SHA-256 为 `4acd28980edd26b87503fe52bf5ef9bb5dbc35583a2382a70f4cb0ab31bdc5fc`，与给定值及 `backtest_results.md:8` 一致。结果文件内嵌的日志与复跑日志逐字节一致。结果文件头部的命令和日志路径指向原目录（`backtest_results.md:5–7`）。

## 数字核对

样本内、样本外和全样本的策略及 SPY 指标均与 `RESULTS_JSON` 一致。`backtest_results.md:9` 的全样本成交笔数为 1150，由样本内 626 笔及样本外 524 笔构成。策略确实在回测中建仓和换仓。程序把名义调整额大于成交前组合净值乘以 `1e-8` 的标的计为一笔（`strategy.py:195–215`、`strategy.py:237–238`）。以下为复跑日志原文。

```text
DATA_FETCHED_AT: 2026-11-27T10:55:12+00:00
PRICE_ADJUSTMENT: yfinance auto_adjust=True adjusted close (total return)
RISK_FREE_PROXY: BIL adjusted close-to-close return
DEFAULT_IS_MEAN_TARGET_POSITIONS: 5.762
IS: {"cagr": 0.23203594259214944, "ann_vol": 0.18242392886088826, "sharpe": 1.2366077343018624, "sharpe_excess": 1.2026447072289113, "max_drawdown": -0.2084743094174617, "total_return": 3.3071558072776464, "turnover": 7.613420183437269, "n_trades": 626}
BENCHMARK SPY IS: {"cagr": 0.14162983293562736, "ann_vol": 0.12780281827845197, "sharpe": 1.1015901029192736, "sharpe_excess": 1.0539007841788701, "max_drawdown": -0.1934889264269566, "total_return": 1.5267792907093165, "turnover": 0.14287641983442212, "n_trades": 1}
OOS: {"cagr": 0.18527550811177385, "ann_vol": 0.2615844129248442, "sharpe": 0.7830311257761295, "sharpe_excess": 0.6829545745819009, "max_drawdown": -0.308099377799656, "total_return": 1.7734862234944435, "turnover": 7.413398884576525, "n_trades": 524}
BENCHMARK SPY OOS: {"cagr": 0.14987692461676105, "ann_vol": 0.20744359907414264, "sharpe": 0.7793238850719968, "sharpe_excess": 0.653093309304195, "max_drawdown": -0.3371726217076919, "total_return": 1.3120576250641713, "turnover": 0.0, "n_trades": 0}
FULL: {"cagr": 0.210223206579911, "ann_vol": 0.22242263149086483, "sharpe": 0.9711871021839267, "sharpe_excess": 0.9019702329661328, "max_drawdown": -0.3080993777996558, "total_return": 10.945837293928655, "turnover": 7.521177945308217, "n_trades": 1150}
BENCHMARK SPY FULL: {"cagr": 0.1454298758238588, "ann_vol": 0.16922556370954378, "sharpe": 0.8888439703910276, "sharpe_excess": 0.7980634153102901, "max_drawdown": -0.3371726217076918, "total_return": 4.842059325938728, "turnover": 0.07698723295053571, "n_trades": 1}
PARAM_COMBOS_TRIED: 6
```

## 主要问题

1. **严重度 高｜用成交日收盘价决定换仓量。** 默认在下一交易日收盘成交。模拟器先用该日收盘收益更新组合净值和旧仓权重，再求出恰好达到目标权重所需的净买卖额和交易费用。月末信号虽已滞后，成交数量仍依赖成交时才知道的价格，违反本次入库条件。`config.yaml:65`，`strategy.py:178–187`，`strategy.py:198–215`，`README.md:17–18`。
2. **严重度 高｜固定幸存股票池。** 配置将同一批 50 只在整个样本中均有报价的股票用于每次估计和调仓。材料没有提供预热起点或首个调仓日前存档的名单，也没有给出当时可执行的流动性筛选、成分变动和退市处理规则。README 已披露幸存者偏差及事后选股。按日期划出的样本外结果也受此限制，偏差方向和幅度无法用该日志确定。`config.yaml:3–53`，`strategy.py:59–72`，`strategy.py:270–272`，`strategy.py:283–294`，`README.md:15`。
3. **严重度 低｜交易日历缺口未校验。** 价格校验能拒绝已有日期内的空值或异常值，但可能漏过所有标的同时缺失的整日。月末识别和执行延迟都按报价行计数。若整行缺失，信号日、成交日或回看窗口可能偏移。缓存中现有行的报价均为有限正数，该检查无法确认交易日是否齐全。`strategy.py:59–72`，`strategy.py:173–187`。

## 数据与滞后

- **数据路径。** 策略只从对应的本地缓存或免费公开的 Yahoo Finance 日线接口读取行情。缓存的标的列及下载时间与配置和日志相符，下载分支使用 `yf.download(..., interval="1d", auto_adjust=True)`，取复权收盘价。源码无 CRSP、WRDS 或 PERMNO 依赖，无付费数据接口、加密货币行情请求、券商接口或下单代码。`strategy.py:12–16`，`strategy.py:75–108`，`strategy.py:251–277`，`config.yaml:3–55`。[yfinance 文档](https://ranaroussi.github.io/yfinance/)
- **费用与基准。** 成本和滑点各为 5 bp，按买卖两侧名义金额分别计提，费用从组合净值中扣除。满仓约束下的换仓算法使用收盘漂移权重，README 有明示。SPY 在同一时点以同一费率建仓并持有，BIL 的同日复权收益仅用于事后计算超额夏普。年化换手为双边口径，期末按收盘价计值。固定费率简化了价差、冲击、容量和税收。`config.yaml:71–72`，`strategy.py:54–56`，`strategy.py:195–238`，`strategy.py:277`，`strategy.py:291–296`，`README.md:14–18`，`README.md:23`。
- **样本内与样本外。** 样本内截至 2019-12-31，随后为样本外，期末是 2025-12-31。默认配置的组合在切分点连续运行，样本外延续旧仓并用当时可用的历史滚动估计。五个敏感性情景只计算样本内表现，代码直接使用配置中的默认值，没有按样本外指标挑选情景。该切分是回顾性的，材料无观察样本外结果前冻结资产池和参数的记录。`config.yaml:57–79`，`strategy.py:242–248`，`strategy.py:257–258`，`strategy.py:279–301`，`README.md:16`，`README.md:22`。
- **与来源和 README 对照。** 年化均值、协方差、椭球不确定性和截断 L1 项与 README 的目标函数相符。论文第 4 节的样本与求解器描述与其表 2 及实验相符。策略采用自定固定股票池、滚动估计、长仓及单股上限，并以无稀疏惩罚解初始化后用 SLSQP 解子问题。README 已说明这些研究设定及其与论文半光滑牛顿近端差分凸法的差异。`strategy.py:124–170`，`README.md:5–10`，`README.md:15`。[论文第 2–4 节](https://arxiv.org/html/2412.19462v1)

## 第二遍：滞后与幸存者偏差

- **收盘时序。** 沿 `pct_change` → `monthly_targets` → `simulate` 重读。信号窗口止于月末当日收盘，配置及校验要求成交至少滞后一行。成交日收盘前的收益归旧权重，换入权重从下一段收益起生效。缓存时间轴上，首次是 2012-12-31 信号、2013-01-02 成交，样本外首日使用 2019-12-31 的信号在 2020-01-02 成交。未见同日收盘信号同日成交。月末判定查看下一条报价的日期标签，未读取下一条报价来拟合信号，交易日历缺口仍可改变判定。成交数量的时点问题见下节。`strategy.py:38–42`，`strategy.py:173–187`，`strategy.py:195–215`，`strategy.py:270–273`，`config.yaml:64–65`。
- **报价、标签及发布时间。** 收益以 `pct_change(fill_method=None)` 生成，下载批次仅按日期和标的合并，缺失报价会触发价格校验。未见向前或向后填充，也未见未来收益标签参与估计。输入没有财报、宏观或其他需要另设发布时间的序列。复权报价来自同一份事后快照，不能据此排除供应商日后修订了历史数据。`strategy.py:59–72`，`strategy.py:98–111`，`strategy.py:124–134`，`strategy.py:182–187`，`strategy.py:270–277`，`README.md:17`，`README.md:23`。
- **名单、指数及 ETF。** 股票池直接读取固定名单，运行时无按历史成分、当时成交额、上市日期或退市事件更新的逻辑。未使用事后指数成分表，固定名单本身缺少起点依据，全部标的必须提供完整样本历史的校验也无法容纳中途退市后的缺价。SPY、BIL 均早于预热起点成立，缓存覆盖两个 ETF 的样本期间，未见成立前回填或样本期间退市的缺口。SPY 用于基准，BIL 用于事后计算超额收益指标，均不进入股票池。`config.yaml:3–58`，`strategy.py:59–72`，`strategy.py:254–256`，`strategy.py:270–277`，`strategy.py:283–296`。[SPY 基金资料](https://www.ssga.com/us/en/intermediary/etfs/state-street-spdr-sp-500-etf-trust-spy) [BIL 基金资料](https://www.ssga.com/us/en/intermediary/etfs/state-street-spdr-bloomberg-1-3-month-t-bill-etf-bil)

## 成交数量检查

**FAIL。** 成交日 `d` 的收盘收益先决定净值增长因子 `growth` 和成交前漂移权重 `weights`（`strategy.py:198–201`）。随后 `brentq` 以该权重求出扣费后与扣费前的净值之比 `scale`，用 `abs(scale * target - weights)` 计算相对成交前净值的名义调整额，并直接将成交后持仓设为目标权重（`strategy.py:203–215`）。对已有持仓的换仓，这等价于用 `d` 日收盘价确定旧仓市值，再倒算达到目标所需的买卖金额和费用。代码虽未记录股数，名义调整额已依赖 `d` 日收盘价。前一收盘或成交日开盘均未用来冻结该数量。`README.md:17–18`。

## 参数敏感性

以下只使用复跑日志第 5–11 行和源码。未新增探测、重跑、调参或按样本外成绩选择参数。默认月末换仓，估计窗口 252 个交易日、执行延迟 1 日、风险厌恶系数 1、椭球半径 1、单标的封顶惩罚 50 bp、封顶权重 2%、单股目标权重上限 25%、成本 5 bp 和滑点 5 bp。`config.yaml:63–79`。

- **椭球半径。** 从默认 1 改为 0.75 或 1.25，样本内年化复合收益分别为 23.77% 和 23.28%，默认 23.20%。平均目标持仓由默认 5.762 只变为约 5.38 或 6.06 只，成交笔数分别为 581 或 656，默认 626。该区间内收益变化有限，持仓数量、周转和回撤已有反应。`codex_rerun_logs/rerun_20261127_115953.log:5–6`，`codex_rerun_logs/rerun_20261127_115953.log:10–11`。
- **截断 L1 惩罚。** 25、50、75 bp 的已记录样本内汇总在浮点舍入精度下相同，默认平均持仓约 5.76 只。算法从同一无惩罚解初始化，达到封顶权重的仓位边际惩罚为零。局部解可能对该区间的惩罚变化不敏感，汇总日志不足以确认逐期权重是否相同，也未测试零惩罚、封顶阈值、初值或情景交互。配置的 2% 封顶阈值等于 `1/50`，超出论文定理 1 的严格阈值条件 `τ < 1/n` 的适用范围。`strategy.py:148–170`，`config.yaml:68–69`，`codex_rerun_logs/rerun_20261127_115953.log:7–8`，`codex_rerun_logs/rerun_20261127_115953.log:10–11`。[论文第 3.2 节](https://arxiv.org/html/2412.19462v1)
- **费用。** 成本和滑点各调至 10 bp 后，样本内年化复合收益从 23.20% 降至 22.27%，下降约 0.93 个百分点，夏普从 1.237 降至 1.195。默认年化双边换手约为净值的 7.61 倍，费用变化已产生可见影响。该情景沿用同一成交数量算法，无法评估修正时点后的执行摩擦。`codex_rerun_logs/rerun_20261127_115953.log:9–11`，`strategy.py:195–215`。
- **覆盖范围。** 回看长度、风险厌恶、权重上限、封顶阈值和执行延迟均未单独扰动。样本内结果只支持上述局部比较，核心参数的整体稳健性仍未确定。`config.yaml:63–79`，`strategy.py:124–170`，`strategy.py:283–289`。

## 建议

1. 以成交前一收盘或成交日开盘的已知价格与资金余额冻结股数。若保留收盘成交，按冻结股数和收盘成交价记账，并预留费用及价格跳动所需的现金缓冲。按模拟成交后的现金和持仓继续计算净值，报告实际权重及其与目标的偏差。
2. 使用有时点记录的股票池，按当时可知的上市、退市、成分生效和流动性规则滚动更新。若沿用固定名单，提供首个调仓前可查的存档并保留退市处理。用交易所日历识别月末和校验缺口。
3. 修正后按原日期切分重新对账，记录每次调仓的信号日、确定成交数量的时点、成交日及费用。参数选择留在样本内，并与样本外报告一同保留预先冻结的配置。
