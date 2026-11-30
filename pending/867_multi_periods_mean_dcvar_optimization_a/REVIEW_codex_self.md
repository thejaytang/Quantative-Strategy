# REVIEW（Codex 自审）— 867_multi_periods_mean_dcvar_optimization_a

- 审查人：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）自审
- 说明：此次入库前审查为作者（Codex）自审，不是独立第三方审查。本会话未编写此策略。
- 审查时间：2026-11-28 04:42:46 CET（Europe/Oslo）
- 结论：PASS
- 复跑：编排器已回测。本会话复用官方复跑日志，未再次运行策略。编排器提供的命令为 `cd /workspace/codex_runs/quant_burn/review_runs/867_multi_periods_mean_dcvar_optimization_a_self && /workspace/investment-system/strategies/.venv/bin/python strategy.py`，开始于 2026-11-28 04:38:59 CET（Europe/Oslo），耗时 9 秒，退出码 0。
- 日志：`/workspace/codex_runs/quant_burn/review_runs/867_multi_periods_mean_dcvar_optimization_a_self/codex_rerun_logs/rerun_20261128_043940.log`，实算 SHA-256 为 `cde64cc06dbbad170fb518875b86c4758bfeb4286b4711c0ef4495a1c5b55bf1`。与 `backtest_results.md:8–9,15–29` 的哈希、成交笔数和完整日志正文一致。运行时长及退出码也与 `backtest_results.md:6` 一致。运行目录和日志路径的记录差异见主要问题第 5 项。

## 数字核对

```text
DATA_FETCHED_AT: 2026-11-28T03:29:21+00:00
PRICE_ADJUSTMENT: Yahoo split-adjusted OHLC; cash distributions reinvested at the ex-date open
ROBUSTNESS (IS only)
  dcvar_limit=0.055 {"cagr": 0.11663791626975883, "ann_vol": 0.10628324410298023, "sharpe": 1.091430572366506, "sharpe_excess": 1.051534692020903, "max_drawdown": -0.1323497391178421, "total_return": 2.008591275284572, "turnover": 1.2431294025800408, "n_trades": 325}
  dcvar_limit=0.085 {"cagr": 0.11337929666266988, "ann_vol": 0.12732773527568414, "sharpe": 0.9074314942202113, "sharpe_excess": 0.8741046624211251, "max_drawdown": -0.1986650212943324, "total_return": 1.9220728956631805, "turnover": 1.400629174295269, "n_trades": 298}
  friction=2x {"cagr": 0.12382929846439428, "ann_vol": 0.11888611001765191, "sharpe": 1.0417067392047727, "sharpe_excess": 1.0058948616519356, "max_drawdown": -0.16961742109667044, "total_return": 2.207736848549882, "turnover": 1.0845470667042425, "n_trades": 325}
IS {"cagr": 0.12053565698722468, "ann_vol": 0.11855551806192509, "sharpe": 1.019513808696397, "sharpe_excess": 0.983648601138206, "max_drawdown": -0.16584286883624122, "total_return": 2.115102022476071, "turnover": 1.3811618452536218, "n_trades": 322}
BENCHMARK SPY IS {"cagr": 0.1334916373925572, "ann_vol": 0.14690879374421387, "sharpe": 0.9267415093469474, "sharpe_excess": 0.8977119273937801, "max_drawdown": -0.19351847234803576, "total_return": 2.493972003611099, "turnover": 0.10005892358833537, "n_trades": 1}
OOS {"cagr": 0.11870073104423384, "ann_vol": 0.13115631089563806, "sharpe": 0.9210064260739571, "sharpe_excess": 0.7219442245296298, "max_drawdown": -0.23136534705570078, "total_return": 0.9566371471571202, "turnover": 2.059232825813282, "n_trades": 158}
BENCHMARK SPY OOS {"cagr": 0.15035271956882323, "ann_vol": 0.20744531436948357, "sharpe": 0.7793599405271051, "sharpe_excess": 0.6531625108342771, "max_drawdown": -0.3372273754869104, "total_return": 1.3121742991252825, "turnover": 0.0, "n_trades": 0}
FULL {"cagr": 0.11984766341329478, "ann_vol": 0.12341235251770233, "sharpe": 0.979169102648313, "sharpe_excess": 0.878423790067788, "max_drawdown": -0.23136534705570055, "total_return": 5.095124334360968, "turnover": 1.635269956258584, "n_trades": 480}
BENCHMARK SPY FULL {"cagr": 0.13978120307257536, "ann_vol": 0.17208437485201167, "sharpe": 0.8467542006605849, "sharpe_excess": 0.7743123774078795, "max_drawdown": -0.3372273754869103, "total_return": 7.078672268612818, "turnover": 0.06256169278038066, "n_trades": 1}
PLANNED_DCVAR_MAX: 0.07000000
PARAM_COMBOS_TRIED: 4
RESULTS_JSON: {"strategy": "867_multi_periods_mean_dcvar_optimization_a", "data_range": {"start": "2010-01-04", "end": "2025-12-31", "oos_start": "2020-01-02"}, "is": {"cagr": 0.12053565698722468, "ann_vol": 0.11855551806192509, "sharpe": 1.019513808696397, "sharpe_excess": 0.983648601138206, "max_drawdown": -0.16584286883624122, "total_return": 2.115102022476071, "turnover": 1.3811618452536218, "n_trades": 322}, "oos": {"cagr": 0.11870073104423384, "ann_vol": 0.13115631089563806, "sharpe": 0.9210064260739571, "sharpe_excess": 0.7219442245296298, "max_drawdown": -0.23136534705570078, "total_return": 0.9566371471571202, "turnover": 2.059232825813282, "n_trades": 158}, "full": {"cagr": 0.11984766341329478, "ann_vol": 0.12341235251770233, "sharpe": 0.979169102648313, "sharpe_excess": 0.878423790067788, "max_drawdown": -0.23136534705570055, "total_return": 5.095124334360968, "turnover": 1.635269956258584, "n_trades": 480}, "benchmark": {"cagr": 0.13978120307257536, "ann_vol": 0.17208437485201167, "sharpe": 0.8467542006605849, "sharpe_excess": 0.7743123774078795, "max_drawdown": -0.3372273754869103, "total_return": 7.078672268612818, "turnover": 0.06256169278038066, "n_trades": 1}}
```

`backtest_results.md:15–29` 的代码块与复跑日志逐字节一致，分期指标行与末行 JSON 一致。策略样本内 322 笔、样本外 158 笔，合计 480 笔。模拟执行按 ETF 统计，每个 ETF 的绝对成交金额须超过开盘成交前组合价值的十亿分之一。因此同一次调仓可计多笔，且两期均有模拟成交（`strategy.py:235–252,268–275,314–315,368–369`）。样本外 SPY 基准的零笔成交来自首日建仓后的连续持有（`strategy.py:287–295,351–366`）。

## 主要问题

1. **中｜资产池存在幸存者及事后选择偏差。** 四只配置 ETF 来自回看时已知持续存续的固定名单。代码还要求输入覆盖近乎整个研究期间并使用相同日历，遇到无法满足条件的基金就中止。结果适用于该篮子，推广到历史 ETF 候选集的证据不足（`config.yaml:2–5`、`strategy.py:71–79,102–121`、`README.md:50`）。
2. **中｜分派时点及现金模型可能影响开盘定量。** Yahoo 缓存只有下载时间与按日记录的分派金额。代码假定除息日开盘前金额已知，且原持仓应收分派在除息开盘即可再投资。即使金额已公告，也可能要到支付日才有现金。历史快照亦可能包含后续修订，缺少原始公告时点或历史版本供逐笔核对（`strategy.py:58–67,116–130,235–246`、`README.md:43,51–52`）。
3. **中｜样本外证据为回顾性切分。** 样本内压力测试的数据已截断，默认策略跨切点延续持仓和现金，样本外目标随当时可见的滚动窗口更新。参数和资产池在观察样本外之前冻结的时间缺少同期记录，且整个回测区间先于论文发表（`config.yaml:7–23`、`strategy.py:268–281,334–366`、`README.md:25,38,50`）。[论文](https://arxiv.org/abs/2604.14439)
4. **低｜同源日历校验存在盲区。** 代码检查首末覆盖、顺序和跨标的日历一致性。若所有序列同时漏掉某个真实交易日，相等性检查仍会通过，滚动窗口与成交间隔便按缺行后的索引计算。现有缓存之间的日期行一致，是否遗漏共同日期需对照独立交易所日历（`strategy.py:105–121,134–142,268–272`、`README.md:52`）。
5. **低｜复跑元数据的路径记法不一致。** `backtest_results.md:5,7` 写的是策略原目录和其日志路径。本次采用编排器提供的复跑副本路径，副本内 `logs/run_20261128_043859.log`、`logs/official_backtest.log` 与复跑日志逐字节一致。日志正文没有工作目录字段，路径差异不影响数字核对或本次结论。

## 数据与滞后

- 唯一行情入口是 yfinance 的 Yahoo Finance 免费公开 ETF 日线和分派。配置只请求 SPY、QQQ、TLT、GLD、BIL，所需 CSV 均在副本缓存。代码在缓存缺失时调用 `history`，无需付费数据或账户凭据。所查路径无 CRSP、WRDS、PERMNO、加密货币抓取、券商接口或订单外发。BIL 的当日收益只用于事后超额夏普计算，现金收益按零建模（`config.yaml:2–5`、`strategy.py:31–67,164–166,255–284,298–311,343–352`）。[yfinance 文档](https://ranaroussi.github.io/yfinance/index.html)
- 成本与滑点在配置和 README 均有披露，各为单边成交额的 5 bps，买卖两边均按绝对成交额扣减。信号用收盘市值估计第一阶段成本，成交现金按开盘成交金额重算。基准入场使用同一费率。滑点用金额扣减近似，模拟采用开盘全额成交及碎股，且未建模冲击、队列、成交量和结算约束（`config.yaml:19–20`、`strategy.py:162–175,204–208,235–252,255–280,287–294`、`README.md:26–28,51`）。
- 代码与 README 的核心方法一致。它将论文的期末期望目标和中心化尾部约束应用于两阶段 ETF 历史情景，以线性规划求解，每次仅执行第一阶段。第二阶段用 SPY 状态分支，省略未来划转成本，单标的权重上限只施加在第一阶段。官方日志的 `PLANNED_DCVAR_MAX` 反映历史情景中的计划风险。README 已披露与论文全期限预承诺、递归网络训练和模拟实验的差别，两个开源示例仅作建模参考（`strategy.py:134–148,164–232,277–280,370`、`README.md:9–20,53–54`）。[论文全文](https://arxiv.org/html/2604.14439v1) · [PyPortfolioOpt 示例](https://github.com/PyPortfolio/PyPortfolioOpt/blob/main/pypfopt/efficient_frontier/efficient_cvar.py) · [Cvxportfolio 示例](https://github.com/cvxgrp/cvxportfolio/blob/master/examples/multiperiod_tcost.py)

## 第二遍：滞后与幸存者偏差

- **信号、成交与标签。** 重新沿 `main → total_return_prices → run_strategy → scenario_paths / fill_at_open` 追踪。正式配置下，信号日收盘生成目标，下一交易日开盘成交。情景的两段开盘收益均来自截至信号日的完整历史路径。第二阶段标签只用该历史路径第二次开盘成交前的收盘与起始开盘比较，且各标签下的划转对同组情景一致。未发现同收盘成交或真实信号日之后的数据进入标签和目标（`config.yaml:12–14`、`strategy.py:134–148,181–192,268–281,334–352`）。
- **行情填充与发布日期。** 非有限或非正开收盘、异样日历会中止。代码没有向前或向后填充成交报价，`shift(1, fill_value=1.0)` 只给复权累积的首行设置初值。未读取宏观或财报变量。分派缺少可追溯的公告时刻，除息开盘可用性和快照修订仍是限制（`strategy.py:105–131,338–351`、`README.md:43,52`）。
- **上市、退市和指数成分。** 四只配置 ETF 均在预热起点前成立，缓存均从预热起点持续到样本末日。未见成立前回填或样本内退市头寸，代码也没有模拟退市结算。输入是 ETF 自身的历史行情，未用今天的指数成分股名单倒推历史配置。当时可以买到这些 ETF，但当时无法知道哪些基金会存续至样本末日。未找到根据当时信息重建该固定名单的选池规则（`config.yaml:2–10`、`strategy.py:35–46,71–79,105–121,255–257`、`README.md:50`）。[SPY](https://www.ssga.com/us/en/intermediary/etfs/state-street-spdr-sp-500-etf-trust-spy) · [QQQ](https://www.invesco.com/us/en/financial-products/etfs/invesco-qqq-trust-series-1.html) · [TLT](https://www.ishares.com/us/products/239454/ishares-20-year-treasury-bond-etf) · [GLD](https://www.spdrgoldshares.com/usa/gld/)

## 成交数量检查

**通过。** 成交日以开盘复权价乘隔夜持仓求现有市值，与现金相加得到成交前价值。然后只用已滞后的目标权重、开盘市值及费率求扣费后的价值，将目标金额与当前市值相减得出成交金额，并以目标金额除以当日开盘复权价得到目标数量（`strategy.py:235–252,268–281`）。开盘复权价使用此前累计因子、前一日收盘、当日开盘及除息分派（`strategy.py:123–130`）。当次成交数量、成交金额和剩余现金均不依赖成交日收盘或更晚的价格。该日收盘仅用于日终记账及其后的信号计算。基准也按首日开盘定量（`strategy.py:270–280,287–294`）。除息再投资假设仍影响开盘估值，见主要问题第 2 项。

## 参数敏感性

- 主要设定为 500 个交易日窗口、每阶段及调仓间隔 21 个交易日、信号滞后 1 个交易日、95% 置信水平、7% DCVaR 上限、65% 单标的权重上限、SPY 分支规则，以及成本和滑点各 5 bps（`config.yaml:2–3,12–23`、`strategy.py:134–148,177–202,258–280`）。
- 官方样本内压力测试中，DCVaR 上限为 5.5% 时，年化波动和最大回撤幅度约为 10.63% 和 13.23%，默认 7% 时为 11.86% 和 16.58%，上限放宽至 8.5% 时为 12.73% 和 19.87%。三组样本内 CAGR 约为 11.66%、12.05%、11.34%。切换风险预算对风险指标的影响已在日志中可见，收益未随上限单调变化（复跑日志第 4–5、7 行）。
- 摩擦加倍时，样本内 CAGR 约为 12.38%，年化换手约为 1.085，默认组分别约为 12.05% 和 1.381。加倍组按新费率重新求目标并扣费，结果包含配置路径与换手变化，单独的费率拖累无法从这组对照分离（复跑日志第 6–7 行，`strategy.py:319–330`）。
- 官方日志仅比较上述三组样本内变体。情景高度重叠，尾部有效信息少，均值、尾部约束及 SPY 分支都可能随窗口和持有期变化。窗口、期限、置信水平、权重上限和分支规则的稳健程度缺少直接证据（`strategy.py:134–148,181–202`、`README.md:53–54`）。本次未运行新探针、未调参，也未依据样本外结果筛选设定。

## 建议

- 保留官方日志与哈希，并在复跑元数据中准确记录实际运行目录及日志位置。
- 若要减少资产选择和数据时点偏差，预先记录可按当时信息执行的 ETF 纳入及退出规则，并保存包含公告时间、除息日、支付日与修订时间的分派记录。用交易所日历核对共同缺行。
- 保留成交日收盘扰动的回归检查，直接断言当次开盘成交数量、成交金额及剩余现金一致。若继续做敏感性分析，先在样本内对窗口、期限和权重上限做有限对照，并记录配置冻结日期。
