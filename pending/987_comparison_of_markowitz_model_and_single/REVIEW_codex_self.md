# REVIEW（Codex 自审）— 987_comparison_of_markowitz_model_and_single

- 审查人：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）自审
- 说明：此次入库前审查为作者（Codex）自审，不是独立第三方审查。
- 审查时间：2026-11-28 19:11:16 CET（Europe/Oslo）
- 结论：PASS
- 复跑：已回测。本会话复用编排器的正式复跑日志，未再次运行策略。命令为 `cd /workspace/codex_runs/quant_burn/review_runs/987_comparison_of_markowitz_model_and_single_self && /workspace/investment-system/strategies/.venv/bin/python strategy.py`。开始于 2026-11-28 17:16:51 CET（Europe/Oslo），耗时 1 秒，退出码 0。日志为 `/workspace/codex_runs/quant_burn/review_runs/987_comparison_of_markowitz_model_and_single_self/codex_rerun_logs/rerun_20261128_171704.log`，实算 SHA-256 为 `20d887be4ea8f5cbc1b295f1d77799909c713cf6d20ae60e90154517f8b1a833`。哈希、运行时间、退出码和结果数字均与 `backtest_results.md:5-30` 一致。该文件登记的是原目录运行命令与归档日志路径。审查副本中的对应归档日志 `logs/run_20261128_171651.log` 与复跑日志逐字节一致。

## 数字核对

逐字节比对了 `backtest_results.md:15-30` 的整个日志摘录，并解析了日志第 16 行的 `RESULTS_JSON`。主策略各区间指标及 Markowitz 全样本基准与对应的独立指标行一致。主策略样本内 140 笔、样本外 144 笔，合计 284 笔，与 `backtest_results.md:9` 一致。Markowitz 在两个区间也均有模拟成交。笔数按个股成交额超过数值容差的子成交统计（`strategy.py:223-229`、`strategy.py:333-340`）。日志关键行原文如下。

```text
DATA_FETCHED_AT: 2026-11-28T16:07:50+00:00
PRICE_ADJUSTMENT: Yahoo Finance Adj Close ratios for signals; split-adjusted Open and Close for fills and marks, with reported cash dividends credited at ex-date close
IS: 2024-02-02 to 2025-06-30
OOS: 2025-07-01 to 2026-10-30
ROBUSTNESS (IS only)
  lookback=48m {"cagr": -0.007518841433222678, "ann_vol": 0.1083615793907268, "sharpe": -0.015397318848488295, "sharpe_excess": -0.4724136696718453, "max_drawdown": -0.14146858578182953, "total_return": -0.010249705851897661, "turnover": 1.8040083843988002, "n_trades": 136}
  lookback=72m {"cagr": 0.0071171312330085, "ann_vol": 0.10938381848978414, "sharpe": 0.11963605430965914, "sharpe_excess": -0.33289066767679837, "max_drawdown": -0.14452998462869715, "total_return": 0.009728051939600801, "turnover": 1.3314351013614067, "n_trades": 143}
  cost and slippage x2 {"cagr": 0.005846846228781288, "ann_vol": 0.11068168996025375, "sharpe": 0.10809115116963539, "sharpe_excess": -0.33918227853227334, "max_drawdown": -0.13912572008847468, "total_return": 0.007989917031850702, "turnover": 1.42305300010821, "n_trades": 140}
SINGLE_INDEX IS: {"cagr": 0.010153903047500412, "ann_vol": 0.11044040042935067, "sharpe": 0.14677551357036864, "sharpe_excess": -0.3014536499619813, "max_drawdown": -0.13760014038891422, "total_return": 0.013886519556063792, "turnover": 1.4253748566241367, "n_trades": 140}
MARKOWITZ IS: {"cagr": -0.017892775825823604, "ann_vol": 0.11315625112090022, "sharpe": -0.10285335950335198, "sharpe_excess": -0.5404067204068167, "max_drawdown": -0.1584363054736836, "total_return": -0.02434497903438504, "turnover": 1.3947393678720517, "n_trades": 102}
SINGLE_INDEX OOS: {"cagr": -0.003505359130478558, "ann_vol": 0.11937698512583148, "sharpe": 0.03008010687984227, "sharpe_excess": -0.298892985996499, "max_drawdown": -0.1641795894329675, "total_return": -0.004573988223617875, "turnover": 1.1995678324996304, "n_trades": 144}
MARKOWITZ OOS: {"cagr": 0.03158532349320131, "ann_vol": 0.12336383364694303, "sharpe": 0.31353643675514165, "sharpe_excess": -0.005135657879144739, "max_drawdown": -0.12958350041464317, "total_return": 0.04143394650689225, "turnover": 1.4489954109533731, "n_trades": 115}
SINGLE_INDEX FULL: {"cagr": 0.0034532580064527973, "ann_vol": 0.1148108498109859, "sharpe": 0.08745722298208401, "sharpe_excess": -0.3001357334611755, "max_drawdown": -0.16417958943296862, "total_return": 0.009249014555527735, "turnover": 1.3149877675647568, "n_trades": 284}
MARKOWITZ FULL: {"cagr": 0.005991114503961281, "ann_vol": 0.11817869876210131, "sharpe": 0.10966047876142805, "sharpe_excess": -0.2669210596502572, "max_drawdown": -0.1584363054736836, "total_return": 0.01608025891347964, "turnover": 1.4212627529742132, "n_trades": 217}
PARAM_COMBOS_TRIED: 5
```

## 主要问题

1. **严重度 中。固定股票池限制了外推。** 论文公布前的估计历史已限定于后来入选论文的股票，未纳入曾经符合资格但后来退出或退市的证券。研究期间也无逐时点成分调整。个股开盘缺价会阻塞整篮成交，收盘估值回填无期限，长停牌或退市时可能保留过时净值（`config.yaml:2-13`、`strategy.py:146-169`、`strategy.py:247-255`、`README.md:50`）。
2. **严重度 中。成交保障与现金到账有简化。** 按正且有限的开盘价判定可成交，未检查成交量或模拟竞价深度、整手、税费与结算。缓存确有正价零量、沿用前收的日线，例如 `data_cache/6888.KL_2013-01-01_2026-11-01_daily.csv:3215-3216`。本快照的零量股票日线未落在月初信号日或默认次日开盘成交候选日。股息在除息日收盘即转为后续可动用现金，早于实际付款时可能高估资金可用性（`strategy.py:150-169`、`strategy.py:212-255`、`README.md:25`、`README.md:52`）。
3. **严重度 中。样本外为回顾性切分。** 两个模型分别连续运行再按日期汇总，样本外继承头寸和现金，滚动窗口可纳入届时已实现的历史观测。代码中的窗口和摩擦变体只跑样本内，未按样本外成绩选参。README 记载了默认窗口预先固定，现有代码与日志只能核对执行范围和配置，无法追溯规格冻结时点（`strategy.py:297-303`、`strategy.py:311-337`、`README.md:23`、`README.md:38`、`README.md:51`）。
4. **严重度 低。超额夏普的利率代理币种不同。** 马币组合使用美元短券收益率计算超额夏普，缺少币种与期限匹配。普通夏普使用零基准。短券序列仅参与指标计算（`strategy.py:133-141`、`strategy.py:272-285`、`README.md:26`、`README.md:54`）。
5. **严重度 低。结果文件的审查文件名待同步。** `backtest_results.md:4` 仍指向 `REVIEW_codex_self.md`，本次审查交付为 `REVIEW_OUT.md`。

## 数据与滞后

- 行情仅来自 Yahoo Finance 免费公开日线。配置包含论文十只马股、市场指数 `^KLSE` 和短券代理 `^IRX`。副本包含全部配置标的的 CSV，缓存首行的最晚抓取时间与日志一致。缺档时才经 `yfinance.Ticker.history` 取日线。已读执行路径无 CRSP、WRDS、PERMNO、加密货币数据抓取、付费接口或经纪商订单代码（`config.yaml:2-18`、`strategy.py:42-82`、`strategy.py:212-269`）。
- 手续费与滑点分别为 15 bps，对买入和卖出各按成交名义额扣费。开盘权益用于建立目标仓位并支付总摩擦，年化换手使用双边成交金额与开盘权益之比。与 README 披露一致（`config.yaml:22-23`、`strategy.py:212-229`、`strategy.py:288`、`strategy.py:313`、`README.md:25-26`）。
- 论文第 1 表与配置的股票名单相符。代码保留月初收盘观测和最小方差比较，用滚动含截距 OLS 的单指数协方差对照股票样本协方差；两者均为仅持股的多头全额投资规格。最大夏普、其余约束情景、有效前沿和马来西亚定存口径属于原论文，README 已说明本实现的范围（`strategy.py:166-209`、`strategy.py:325-326`、`README.md:9-11`、`README.md:54`）。[论文全文](https://arxiv.org/pdf/2401.05264)
- 历史预热行情用于滚动估计。报告区间与 README 一致。README 所述扰动和截断试验的明细未出现在正式日志中，本次时序判断依据执行路径与缓存日期核读（`strategy.py:232-264`、`strategy.py:297-309`、`README.md:23`、`README.md:42-45`）。

## 第二遍：滞后与幸存者偏差

- 单独复读逐日循环。月初收盘后才生成权重，窗口止于信号日，只包含已结束的月初到月初收益。代码无未来收益标签或全样本拟合。权重最早在下一马股交易日开盘执行，缺任一有效开盘价便等待。无同日收盘成交。复权信号仅使用过去报价补后续缺值，最多沿用两个交易日。开盘价不回填。回填后的收盘估值在成交之后使用，且不参与成交数量计算（`strategy.py:108-109`、`strategy.py:150-169`、`strategy.py:232-264`、`config.yaml:20-21`）。
- 马股行情按收盘后可用处理，`^IRX` 最晚取收益区间起始马股日期之前的美国收盘，缓存日期符合该规则。无财报或宏观发布值进入权重。股息在当日开盘成交之后记账，但付款日未建模。信号日前的复权比率可抵消后续统一比例调整，抓取时的单一快照仍无法排除事后修订或确认当时的发布时间（`strategy.py:61-82`、`strategy.py:133-141`、`strategy.py:152-169`、`strategy.py:243-255`、`README.md:44`、`README.md:53`）。
- 固定名单来自回测起点之前已公开的论文，按该论文名单启动组合在当时可行。预热历史仍有事后选股和幸存者偏差。执行路径只用 `^KLSE` 的指数价格及日期，无当期或现行指数成分表进入选股，无 ETF 持仓及其成立或退市时点问题。个股退出或退市处置仍缺失（`config.yaml:2-18`、`strategy.py:146-169`、`strategy.py:247-264`、`README.md:50`）。[arXiv 提交记录](https://arxiv.org/abs/2401.05264)

## 成交数量检查

**判定：PASS。** `strategy.py:247-250` 把已有股数、开盘前现金、成交日开盘价、此前确定的权重及摩擦率传入求解。函数用开盘价估值旧头寸，以开盘权益扣除双边摩擦求目标名义额，再除以同一开盘价求股数；成交额为新旧开盘名义额之差的绝对值（`strategy.py:212-229`）。当日股息入账和收盘估值均发生在求解之后（`strategy.py:253-256`）。目标股数和成交名义额不使用成交日收盘价或更晚价格。

## 参数敏感性

- 主要参数为月初调仓频率、默认 60 个月估计窗、1 个交易日的信号滞后、2 个交易日的信号报价沿用上限、手续费与滑点、固定十股与 KLCI 单因子，以及多头全额投资约束。单指数模型将个股残差协方差限制为对角阵，股票池存在行业集中或残差共振时，风险估计可能偏低（`config.yaml:2-26`、`strategy.py:163-209`）。
- 以正式日志的样本内结果比较。48 个月窗口使 CAGR 和普通夏普由正转负，换手提高。72 个月窗口仍为正，但两项收益指标都低于默认窗口。默认窗口的摩擦翻倍后，CAGR 与普通夏普下降。三个窗口及双倍摩擦情景的超额夏普均为负。窗口足以改变收益方向，固定摩擦增大也会侵蚀原本有限的收益。
- `PARAM_COMBOS_TRIED: 5` 含两个默认模型及三个样本内扰动。日志未覆盖滞后、陈旧报价上限、股票池或行业约束的变化。默认规格的样本外年化波动略低于 Markowitz，但 CAGR、夏普与最大回撤表现更弱。仅据这些记录判断稳健性，本次未新增探测或调参（`strategy.py:311-337`、`codex_rerun_logs/rerun_20261128_171704.log:5-15`）。

## 建议

- 按论文固定股票池的模型对照研究归档。扩大外推前，固定规格和切分时点，保存逐时点可得的股票池及企业行动，并补齐停牌、退市、零成交量报价和股息付款日的处理。
- 保留开盘成交数量规则、正式日志及其 SHA-256。同步结果文件中的审查链接。后续比较不同窗口或摩擦假设时继续限定于样本内选择规格。
