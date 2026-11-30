# REVIEW（Codex 自审）— 569_portfolio_optimization_of_indonesian_ban

- 审查人：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）自审
- 说明：此次入库前审查为作者（Codex）自审，不是独立第三方审查。
- 审查时间：2026-11-27 11:21:20 CET（Europe/Oslo）
- 结论：FAIL
- 复跑：`cd /workspace/codex_runs/quant_burn/review_runs/569_portfolio_optimization_of_indonesian_ban_self && /workspace/investment-system/strategies/.venv/bin/python strategy.py`。编排器于 2026-11-27 11:17:19 CET（Europe/Oslo）启动，耗时 1 s，退出码 0。日志 `/workspace/codex_runs/quant_burn/review_runs/569_portfolio_optimization_of_indonesian_ban_self/codex_rerun_logs/rerun_20261127_111726.log`，实算 SHA-256 为 `f313386b385cdef6f96439bc3424dfa90cfb8a27a910ff97bd77244b72ad3083`。数值与 `backtest_results.md` 一致。本会话复用编排器日志，未再次运行策略。

## 数字核对

`backtest_results.md:15` 至 `backtest_results.md:36` 与复跑日志逐字节一致，覆盖参数、五个样本内变体、三个区间的策略及等权基准指标、汇总 JSON。`backtest_results.md:9` 单列的全样本成交计数 157 与日志一致，由样本内 95 和样本外 62 加总。`backtest_results.md:5` 和 `backtest_results.md:7` 记载原目录的命令与日志位置，上方复跑记录使用审查副本路径。

策略确有模拟调仓。`strategy.py:195` 至 `strategy.py:201` 按逐标的非零调仓金额计数并扣减净值，`strategy.py:226` 至 `strategy.py:227` 汇总换手与成交次数。下列为复跑日志原文。

```text
DATA_RANGE: 2009-01-05 to 2025-12-31
IS_END: 2019-12-31
OOS_START: 2020-01-02
COVARIANCE_BOUNDS_LOADED: 2
IS: {"cagr": 0.09917139264006525, "ann_vol": 0.3462854820975241, "sharpe": 0.44345585051579584, "sharpe_excess": 0.43195534819639775, "max_drawdown": -0.6294938642770515, "total_return": 1.8242607769264803, "turnover": 1.7999320953583637, "n_trades": 95}
BENCHMARK IS (monthly equal weight): {"cagr": 0.11623985294882355, "ann_vol": 0.3865518799755936, "sharpe": 0.4754090304553351, "sharpe_excess": 0.4650495232966142, "max_drawdown": -0.7064330403356581, "total_return": 2.344915832656545, "turnover": 0.47901426038074, "n_trades": 528}
OOS: {"cagr": 0.1400984338895881, "ann_vol": 0.32016738411917967, "sharpe": 0.569251603183845, "sharpe_excess": 0.4876307681425337, "max_drawdown": -0.43671133852610156, "total_return": 1.1915442689790825, "turnover": 2.9200262075864365, "n_trades": 62}
BENCHMARK OOS (monthly equal weight): {"cagr": 0.1362577732218344, "ann_vol": 0.332410279058505, "sharpe": 0.550544051080625, "sharpe_excess": 0.47183858574487614, "max_drawdown": -0.5031779719755343, "total_return": 1.1477346237842108, "turnover": 0.31691107195507034, "n_trades": 288}
FULL: {"cagr": 0.11343785230613679, "ann_vol": 0.3372667340539483, "sharpe": 0.4853247811303558, "sharpe_excess": 0.45034909170356474, "max_drawdown": -0.6294938642770515, "total_return": 5.189492519775645, "turnover": 2.195043655882325, "n_trades": 157}
BENCHMARK FULL (monthly equal weight): {"cagr": 0.12326056229773119, "ann_vol": 0.36832361425283994, "sharpe": 0.4982054766140592, "sharpe_excess": 0.46611060075759453, "max_drawdown": -0.7064330403356581, "total_return": 6.183991547440424, "turnover": 0.42183259765655046, "n_trades": 816}
PARAM_COMBOS_TRIED: 6
RESULTS_JSON: {"strategy": "569_ portfolio_optimization_of_indonesian_ban", "data_range": {"start": "2009-01-05", "end": "2025-12-31"}, "is": {"cagr": 0.09917139264006525, "ann_vol": 0.3462854820975241, "sharpe": 0.44345585051579584, "sharpe_excess": 0.43195534819639775, "max_drawdown": -0.6294938642770515, "total_return": 1.8242607769264803, "turnover": 1.7999320953583637, "n_trades": 95}, "oos": {"cagr": 0.1400984338895881, "ann_vol": 0.32016738411917967, "sharpe": 0.569251603183845, "sharpe_excess": 0.4876307681425337, "max_drawdown": -0.43671133852610156, "total_return": 1.1915442689790825, "turnover": 2.9200262075864365, "n_trades": 62}, "full": {"cagr": 0.11343785230613679, "ann_vol": 0.3372667340539483, "sharpe": 0.4853247811303558, "sharpe_excess": 0.45034909170356474, "max_drawdown": -0.6294938642770515, "total_return": 5.189492519775645, "turnover": 2.195043655882325, "n_trades": 157}, "benchmark": {"cagr": 0.12326056229773119, "ann_vol": 0.36832361425283994, "sharpe": 0.4982054766140592, "sharpe_excess": 0.46611060075759453, "max_drawdown": -0.7064330403356581, "total_return": 6.183991547440424, "turnover": 0.42183259765655046, "n_trades": 816}}
```

## 主要问题

1. **高｜成交数量依赖成交日收盘。** `strategy.py:172` 至 `strategy.py:176` 先用成交日收盘收益标记旧仓，`strategy.py:191` 至 `strategy.py:201` 再按该估值确定扣费后买卖金额并把权重精确重置为目标。等权基准使用同一路径（`strategy.py:282` 至 `strategy.py:285`）。该问题触发审查失败，详见成交数量检查。
2. **高｜股票池存在幸存者偏差。** `config.yaml:2` 固定 JPM、BAC、WFC、C，`README.md:36` 明确说明按现存大型银行回溯选取。`strategy.py:248` 至 `strategy.py:264` 始终使用同一名单，历史退市与被并购标的及其退出回报均未纳入。策略和基准共用这个有偏股票池，比较范围限于这四只事后确定的股票。
3. **中｜样本外属于历史切分。** `strategy.py:273` 至 `strategy.py:285` 只在样本内运行变体，默认策略连续运行并跨界延续持仓，`strategy.py:231` 至 `strategy.py:236` 按日期汇报。`README.md:32` 记载默认值在运行前固定。现有材料缺少查阅样本外结果前冻结参数和股票池的时点记录，论文也在样本外区间开始后才公开。代码未把样本外收益传给变体选择流程。 [论文提交记录](https://arxiv.org/abs/2510.15288)
4. **中｜缺少交易日历完整性校验。** `strategy.py:49` 至 `strategy.py:62` 校验现有行的日期、端点和报价，整行行情若从快照内部缺失，仍可通过校验。`strategy.py:147` 至 `strategy.py:153` 把相邻数据行当作相邻交易日，缺行可移动信号和成交日并使一条收益跨多个交易日。代码能确认这项校验缺口，现有证据未显示本次快照存在此类缺行。
5. **低｜方法移植及披露精度。** `README.md:7` 至 `README.md:15` 对论文与实现的主要差异已有披露。论文研究印尼银行股，比较滑窗和 Bootstrap，并列示按收盘价折算股数的示例。此实现改用美国四只银行股、月度滚动、滑窗与连续权重。`strategy.py:110` 至 `strategy.py:126` 对均值取下界、对协方差逐项取上界，与论文滑窗方法和数值示例口径相符。若触发对角线加载，风险目标成为原箱型风险的保守上界，可能改变权重。复跑日志第 14 行记录全样本触发 2 次，`README.md:13` 已披露该处理，`README.md:5` 的最坏情形概述宜补充这一限定。`README.md:21` 已说明次日收盘调仓，仍应写明当前版本用该收盘反推金额和剩余资本。 [论文第 2.1、3 节](https://arxiv.org/pdf/2510.15288)
6. **低｜结果标识与目录名精确匹配时存在差异。** `config.yaml:1` 的 `569_` 后含空格，`strategy.py:295` 和 `strategy.py:298` 原样输出到 `RESULTS_JSON`。依赖目录名精确匹配的下游会得到不同的字符串。

## 数据与滞后

- 当前配置仅使用 JPM、BAC、WFC、C 和 BIL 的 Yahoo Finance 免费公开日度行情。`strategy.py:65` 至 `strategy.py:90` 优先读本地快照，缺失时走 `yfinance` 的 `auto_adjust=True` 下载路径。快照表头、抓取时刻与配置及日志相符。审查范围内无收费接口、CRSP、WRDS、PERMNO、加密货币行情抓取、券商接口或下单代码。 [yfinance 数据来源说明](https://ranaroussi.github.io/yfinance/)
- 调仓信号只用历史复权收盘收益。报价用 `pct_change(fill_method=None)`，现有行的无效报价直接报错。BIL 同日实际收益只用于事后计算超额夏普。无宏观或财报字段需要施加发布滞后。快照在样本结束后抓取，可能含供应商事后修订，缺少逐日到达时间记录。若后续公司行动只对某一对历史收盘施加同一乘数，该乘数会在收益比值中抵消。此性质不能核实供应商的历史修订。见 `strategy.py:59` 至 `strategy.py:62`、`strategy.py:182` 至 `strategy.py:186`、`strategy.py:208` 至 `strategy.py:210`、`strategy.py:264` 至 `strategy.py:267` 及 `README.md:36`。
- 费用已披露。`config.yaml:16` 至 `config.yaml:17` 为单边成本 5 bps 与单边滑点 5 bps，`strategy.py:44` 至 `strategy.py:46` 将两者相加，`strategy.py:191` 至 `strategy.py:201` 对买卖两侧模拟金额计费，初始建仓同样扣费，期末按市值计价。滑点用固定基点扣减净值，实际价差、收盘竞价成交概率、市场冲击和税费未单独建模。见 `README.md:22`、`README.md:36`。

## 第二遍：滞后与幸存者偏差

- 从行情到执行重新追踪，月份切换只比较当前行与上一行。每月首个交易日收盘信号映射到至少下一交易日，优化窗口截至信号日收益，首个信号日和执行日分别为 2009-01-02 和 2009-01-05。未发现同日收盘信号同收盘成交、代码前向填充、未来收益标签或漏施财报与宏观发布滞后。成交时仍读取了成交日收盘收益来确定调仓金额。见 `strategy.py:36`、`strategy.py:59` 至 `strategy.py:62`、`strategy.py:147` 至 `strategy.py:153`、`strategy.py:172` 至 `strategy.py:199`、`strategy.py:265` 至 `strategy.py:267`。
- 股票池由配置直接固定。执行路径无指数成分输入，亦无按历史日期决定股票纳入与剔除的规则。用今日仍存续的股票定义整个历史股票池，依赖当时无法获知的存续结果。BIL 于 2007-05-25 成立并上市，早于快照起点 2007-06-01，样本覆盖至 2025-12-31，未见成立前回填或样本内退市。BIL 仅用于绩效比较，股票组合不持有 ETF。见 `config.yaml:2` 至 `config.yaml:6`、`README.md:36`、`strategy.py:248` 至 `strategy.py:250`、`strategy.py:264` 至 `strategy.py:267` 及快照第 3、4679 行。 [BIL 发行人资料](https://www.ssga.com/us/en/individual/etfs/state-street-spdr-bloomberg-1-3-month-t-bill-etf-bil)

## 成交数量检查

**不通过。** 令 `d` 为成交日，`V` 为当天收盘的调仓前组合市值。`returns[i]` 含 `d` 的收盘价，`strategy.py:172` 至 `strategy.py:174` 用它得到 `V` 所对应的旧仓占比 `drifted`。`strategy.py:192` 至 `strategy.py:199` 从该占比求出扣费后资本比例 `remaining`，标的的隐含有符号调仓金额为 `V × (remaining × target - drifted)`，再按当天收盘价格折算即得隐含交易单位。成交日收盘变化会影响隐含金额或交易单位。代码只记连续权重也存在这条依赖。`strategy.py:182` 至 `strategy.py:186` 的滞后权重未切断上述路径，`strategy.py:179` 至 `strategy.py:180` 的等权基准同样受影响。

## 参数敏感性

默认参数为 252 个交易日回看、90 个交易日子窗口、风险厌恶系数 5、月度重估、滞后 1 个交易日，单边成本和滑点各 5 bps。样本内五个变体与默认值均取自复跑日志第 4、6 至 10、15、21 行。下表指标按日志数值四舍五入，夏普为未扣 BIL 的口径，年化换手为买卖金额合计相对于调仓前市值的倍数。本会话未另跑探针或选择参数。

| 样本内配置 | CAGR | 夏普 | 最大回撤 | 年化换手 |
| --- | ---: | ---: | ---: | ---: |
| 默认 | 9.92% | 0.4435 | −62.95% | 1.7999 |
| 风险厌恶 3 | 10.07% | 0.4475 | −62.54% | 2.0707 |
| 风险厌恶 8 | 9.87% | 0.4425 | −62.80% | 1.7351 |
| 子窗口 75 日 | 8.77% | 0.4138 | −63.08% | 2.7548 |
| 子窗口 105 日 | 8.60% | 0.4110 | −58.30% | 2.5085 |
| 成本和滑点各 10 bps | 9.72% | 0.4383 | −63.03% | 1.7988 |

在已测范围内，风险厌恶变体对样本内 CAGR 和夏普影响较小。两个子窗口变体均降低 CAGR 和夏普并提高换手，较长子窗口的回撤较浅，说明结果对窗口选择较敏感。费用加倍在既有成交模型下对样本内指标影响较小。`strategy.py:105` 至 `strategy.py:116` 的逐项极值易受极端窗口影响，敞口又集中在一个行业。回看总长度、调仓频率、执行滞后及参数交互缺少扰动证据。按样本外默认结果，策略 CAGR 和夏普略高于等权而换手明显更高，全样本 CAGR 和夏普均低于等权（复跑日志第 17 至 20 行）。现有变体均沿用有缺陷的成交数量规则，修正后的敏感性仍待评估。

## 建议

1. 优先修正策略与等权基准的成交数量。若保留收盘成交，可用前收盘或成交日开盘估值预先确定每只标的的数量和资金缓冲，收盘价只用于结算。按实际模拟成交更新持仓和现金，允许成交后权重偏离目标。加入针对性测试，固定下单前的全部输入，仅改变成交日收盘价，检查预定数量保持不变。
2. 若目标是评估历史银行股策略，应使用当时可获得的公开名单和纳入规则，处理上市、退市及并购退出，按交易日历校验报价。以固定四只股票继续研究时，在结果中保留回溯选样的限制。
3. 修复后用样本内数据评估并冻结参数和选样规则，再按固定规则复跑策略及基准，更新结果与执行说明。当前日志仅对应现有模拟，审查结论为 FAIL。
