# REVIEW（Codex 自审）— 962_mean_variance_dynamic_portfolio_allocati

- 审查人：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）自审
- 说明：此次入库前审查为作者（Codex）自审，不是独立第三方审查。本次为单独的 Codex 会话，未编写所审查的策略副本。
- 审查时间：2026-11-28 15:20:05 CET (Europe/Oslo)
- 结论：PASS
- 复跑：沿用编排器在审查副本中的正式运行。命令为 `cd /workspace/codex_runs/quant_burn/review_runs/962_mean_variance_dynamic_portfolio_allocati_self && /workspace/investment-system/strategies/.venv/bin/python strategy.py`。开始于 2026-11-28 15:15:54 CET（Europe/Oslo），耗时 14 秒，退出码 0，状态为已回测。日志路径为 `/workspace/codex_runs/quant_burn/review_runs/962_mean_variance_dynamic_portfolio_allocati_self/codex_rerun_logs/rerun_20261128_151625.log`。本会话计算的 SHA-256 为 `cc21b9716f2b7f218bae323122962d4f46767fc5eb1a0d9203595c764ef8f380`，与 `backtest_results.md:8` 一致。该文件记录的命令工作目录和日志路径为原策略路径。审查副本内的两份日志及结果文件嵌入的日志逐字节相同。此次复用该正式日志，未启动第二次回测。

## 数字核对

`backtest_results.md:15–31` 与正式日志全文逐字节一致，含全部样本内变体及 `RESULTS_JSON`。各期策略和基准逐行输出的指标均与 JSON 对应字段相同。`backtest_results.md:9` 的 646 笔与全样本日志一致，由样本内 366 笔和样本外 280 笔组成。代码按非零 ETF 买卖金额计笔，更新份额和现金，并要求策略的每个报告区间有成交。`strategy.py:208–225`、`strategy.py:247–260`、`strategy.py:292–293`、`strategy.py:360–375`。

```text
PARAM_COMBOS_TRIED: 7
IS: {"cagr": 0.04197860604120174, "ann_vol": 0.11055294449662906, "sharpe": 0.42733777858478156, "sharpe_excess": 0.420580030225498, "max_drawdown": -0.19487311525655182, "total_return": 0.44716021368852577, "turnover": 7.261808208146877, "n_trades": 366}
BENCHMARK IS: {"cagr": 0.04099234668823426, "ann_vol": 0.11239360032852858, "sharpe": 0.4137345812739453, "sharpe_excess": 0.4071028867833198, "max_drawdown": -0.17283852787422105, "total_return": 0.43489499508297347, "turnover": 7.661350767295323, "n_trades": 352}
OOS: {"cagr": 0.08069841151778423, "ann_vol": 0.1235172559373212, "sharpe": 0.6902581916157006, "sharpe_excess": 0.49395224157671797, "max_drawdown": -0.15429284866109028, "total_return": 0.8576648540262277, "turnover": 7.626509007443464, "n_trades": 280}
BENCHMARK OOS: {"cagr": 0.07131127440677232, "ann_vol": 0.12554111420057573, "sharpe": 0.6116427758134798, "sharpe_excess": 0.41844754827846337, "max_drawdown": -0.15976409925088364, "total_return": 0.7327337650368544, "turnover": 8.088861852638969, "n_trades": 275}
FULL: {"cagr": 0.06001260490639804, "ann_vol": 0.11682165326254583, "sharpe": 0.5574483939364839, "sharpe_excess": 0.45646227178865684, "max_drawdown": -0.19487311525655182, "total_return": 1.6883386671142748, "turnover": 7.433326755243566, "n_trades": 646}
BENCHMARK FULL: {"cagr": 0.055142932049389026, "ann_vol": 0.11874805125992165, "sharpe": 0.5115387289329032, "sharpe_excess": 0.4121762095002231, "max_drawdown": -0.17283852787422105, "total_return": 1.486291007262674, "turnover": 7.862408950790662, "n_trades": 627}
```

## 主要问题

1. **严重度 中 · 事后固定选择 ETF 池。** 五只现存 ETF 从预热到样本末固定纳入，样本外结果与单期基准均受同一品种选择影响。缺少样本开始前冻结名单的证据和按历史时点处理清盘、摘牌或替换的规则，无法量化幸存者偏差或确定其影响方向。README 已披露。`config.yaml:2–9`、`strategy.py:306–329`、`README.md:47–48`。
2. **严重度 中 · 历史快照和分配到账。** 公司行动按除息日进入当期总收益，缺少公告或数据首次可用的时间戳。收盘时又把分配直接记入可动用现金，之后的调仓可能在支付日前用到这笔钱。快照回补或更正是否进入早期信号无法从现有记录判定，日志也无法定位提前入账影响了哪些成交。`strategy.py:89–106`、`strategy.py:124–140`、`strategy.py:251–268`、`README.md:34`、`README.md:50–51`。[基金发行人的除息日与支付日口径](https://www.ssga.com/us/en/institutional/resources/documents/etf-dividend-distributions)
3. **严重度 中 · 开盘成交与成本假设。** 模型以各 ETF 当日开盘价估值、定量并模拟成交，允许分数份额和同批卖出资金立即用于买入。费用按固定费率扣减，流动性不足、冲击、数量限制、税费和结算均未建模。全年双边换手见日志，单一固定费率对成本估计的限制值得保留在结果解读中。`strategy.py:208–225`、`README.md:26`、`README.md:50`。
4. **严重度 低 · 缺失交易日检查不完整。** 代码检查各基金日期索引相同及每行价格有效，未与交易所日历比对。所有基金共同缺失的一天可能通过检查，导致滞后按下一条记录解释，或将月内后续交易日当作月初信号日。尾部检查也允许日期短缺。此次缓存日期对齐，日志终点与配置一致，未据此认定正式结果漏掉了交易日。`strategy.py:115–131`、`strategy.py:247–268`、`strategy.py:327–331`、`README.md:24`。
5. **严重度 低 · 成交滞后配置的整数约束缺失。** 下限检查允许大于一的非整数，而待成交字典用整数行号查找，这会使相应目标无法执行。默认值为整数 1，且正式运行有成交。`config.yaml:11–14`、`strategy.py:247–254`、`strategy.py:268`、`strategy.py:318–320`、`strategy.py:362–363`。

## 数据与滞后

- 数据路径只有本地缓存和缓存缺失时通过 `yfinance.Ticker(...).history()` 访问的 Yahoo Finance 免费公开 ETF 日线及公司行动。审查副本有全部五份对应缓存，缓存中最晚的抓取时间与日志首行相同。源码中未发现 CRSP、WRDS、PERMNO、加密资产数据请求、付费数据接口、券商接口或真实下单路径。`config.yaml:2–9`、`strategy.py:19–28`、`strategy.py:69–106`、`strategy.py:208–225`、`strategy.py:327–333`。[yfinance 数据来源说明](https://ranaroussi.github.io/yfinance/)
- 月初首个交易日收盘含当日收益计算目标，默认下一交易日开盘成交。佣金 2 基点与滑点 3 基点合计按各笔开盘名义额从现金扣减，卖出少收、买入多付，初次建仓同样计费。滑点用现金扣减近似，成交价采用开盘价。换手按买卖双边名义额合计年化。`config.yaml:11–14`、`strategy.py:49–57`、`strategy.py:208–225`、`strategy.py:247–268`、`strategy.py:283–293`、`README.md:26–28`。
- 正式日志实际覆盖 2009-01-02 至 2025-12-31，配置以 2017-12-31 切分。主策略和单期基准各自连续运行，样本外承接原持仓及待成交目标，样本内变体各自截至切分日。代码没有按样本外指标挑参的分支。该切分反映历史滚动表现，默认模型及研究范围缺少事前冻结证据。`config.yaml:5–9`、`strategy.py:297–299`、`strategy.py:335–375`、`README.md:25`、`README.md:36`、`README.md:48`、`backtest_results.md:31`。
- 论文以终值期望和方差为目标，用维纳混沌展开与随机梯度校准。本实现由各 ETF 相对 BIL 的历史超额收益估计预期收益及协方差，以逐期均值、方差和比例换手惩罚求解多期纯多头权重，只执行首期。单期基准仅缩短规划期。README 披露了目标、估计方法和首次建仓费的区别，代码也与 Cvxportfolio 示例仅作结构参考的描述一致。`strategy.py:144–157`、`strategy.py:160–205`、`strategy.py:234–235`、`strategy.py:263–268`、`strategy.py:355–359`、`README.md:7–19`、`README.md:52`。[论文原文](https://arxiv.org/pdf/2305.16152) · [ETF 示例](https://github.com/cvxgrp/cvxportfolio/blob/master/examples/etfs.py) · [多期成本示例](https://github.com/cvxgrp/cvxportfolio/blob/master/examples/multiperiod_tcost.py)

## 第二遍：滞后与幸存者偏差

- 重新从成交入口反查。`simulate` 先取到期目标与本行开盘价进行成交，之后才用本行收盘估值、记分配并生成未来目标。收益分母是前一行收盘，BIL 超额收益按日期逐行计算，预测窗口止于信号行。未发现同日收盘信号按同日收盘成交、成交时读取本日收盘价、训练标签泄漏或使用样本外结果来选择模型的路径。`strategy.py:133–157`、`strategy.py:229–268`、`strategy.py:348–361`。
- 未见前填、回填或插值。代码对齐全体 ETF 日期并拒绝缺失或非正的开收盘价，缓存扫描也未发现这类价格。执行直接读拆股归一化的 `Open`，未从 `Adj Close` 反算日内价格。分配金额只按除息日对齐，程序未核对当时的发布时点或实际支付日。`strategy.py:110–141`、`strategy.py:251–258`、`data_cache/yahoo_BIL_2007-06-01_2026-01-01.csv:2647–2649`、`README.md:51`。
- 五只 ETF 在预热开始时均已成立并有缓存行情，未发现成立前填入价格或成交。代码只读取 ETF 自身历史行情，不加载指数历史成分，也没有用当前成分回填。基金选择本身仍是事后固定名单，要求每只基金全段有对齐行情且无清盘或摘牌过渡规则。当时可以持有这组基金，但缺少按当时信息能选出这组名单的规则或预先记录。`config.yaml:2–9`、`strategy.py:70–84`、`strategy.py:113–129`、`strategy.py:306–329`、`README.md:47–48`。[SPY](https://www.ssga.com/us/en/intermediary/etfs/state-street-spdr-sp-500-etf-trust-spy) · [IWM](https://www.ishares.com/uk/professionals/en/products/239710/) · [TLT](https://www.ishares.com/us/products/239454/TLT) · [GLD](https://www.ssga.com/us/en/institutional/etfs/spdr-gold-shares-gld) · [BIL](https://www.ssga.com/us/en/intermediary/etfs/state-street-spdr-bloomberg-1-3-month-t-bill-etf-bil)

## 成交数量检查

**PASS。** `strategy.py:251–254` 把到期目标、既有份额、现金和成交日的 `opens[row]` 传给 `execute_at_open`。`strategy.py:208–222` 用开盘价求存量市值、组合价值和目标名义额，扣除现有市值确定买卖差额，再按卖出净额及现金缩减买入，并除以同一开盘价换算成交后的份额。现金余额也在该函数结算。成交日收盘价和当日分配在函数返回后才用于记账及后续信号，见 `strategy.py:256–268`。数量、名义额和成交后的剩余仓位均不依赖成交日收盘或更晚的价格。

## 参数敏感性

- 默认参数为 252／63 个交易日长短窗、4 个月规划期、风险厌恶 5、长均值权重 0.33、快慢均值差权重 0.25、快项每期衰减系数 0.50、协方差对角收缩 0.20，以及月度调仓、滞后 1 个交易日、佣金 2 基点和滑点 3 基点。资产池及 BIL 基准也是重要设定。`config.yaml:2–3`、`config.yaml:11–29`、`strategy.py:144–157`、`strategy.py:263–268`。
- 正式日志计 7 组组合，含默认策略、单期基准与 5 组样本内变体。下列数字均据该日志四舍五入。规划期从 4 个月改为 3 或 5 个月，样本内 CAGR 分别为 4.17% 和 4.19%，默认值为 4.20%。Sharpe 分别为 0.425、0.426 和默认的 0.427，局部变化小。单期基准的样本内 CAGR 为 4.10%、Sharpe 为 0.414，而最大回撤约为 −17.28%，小于默认策略的回撤幅度（约 −19.49%）。现有结果对多期规划的增益支持有限。`codex_rerun_logs/rerun_20261128_151625.log:3–11`。
- 风险厌恶从 4 增到 6，样本内年化波动从 11.83% 降到 10.40%，最大回撤从约 −21.36% 变到 −17.77%。成本加倍时样本内 CAGR 从默认的 4.20% 升到 4.60%，双边年化换手从 7.26 降到 6.09。加倍同时改变优化惩罚和成交扣款，因此这组数字体现了不同配置路径的结果，不能单独估计固定交易路径的成本影响。`strategy.py:179–193`、`strategy.py:208–223`、`strategy.py:343–353`、`codex_rerun_logs/rerun_20261128_151625.log:6–10`。
- 缩短或拉长估计窗口、改变均值权重和衰减、调整协方差收缩、改变资产池或执行滞后的敏感性仍未知。滚动均值对行情阶段变化敏感，局部扰动结果不足以说明样本外稳健性。审查仅用代码及正式日志判断，未追加探测或网格，也未根据样本外数字更改参数。`strategy.py:144–157`、`strategy.py:335–359`、`README.md:49`。

## 建议

1. 入库状态使用已回测，附带固定 ETF 池、历史快照和开盘成交假设。归档时保留正式日志及哈希，并核对结果文件中登记的工作目录和审查文件名。`backtest_results.md:3–8`、`README.md:47–51`。
2. 若开展后续研究，先冻结可按历史当时信息应用的 ETF 纳入、替换和退出规则，并保留分配公告与支付日，将应收分配和可动用现金分别记账。对交易日历做完整性核对，并限制滞后配置为正整数。`config.yaml:2–14`、`strategy.py:115–131`、`strategy.py:251–268`、`strategy.py:318–331`。
3. 若扩大稳健性评估，在样本内预定小范围的窗口、均值权重和收缩变体。将优化惩罚与成交成本独立扰动，并保留同一单期基准，以便判断多期规划的增益及净成本的影响。`strategy.py:144–157`、`strategy.py:335–359`。
