# REVIEW（Codex 自审）— 772_latent_variable_estimation_in_bayesian_b

- 审查人：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）自审
- 说明：此次入库前审查为作者（Codex）自审，不是独立第三方审查。审查在单独会话中进行，本会话没有编写这份策略副本。
- 审查时间：2026-11-27 19:52:33 CET（Europe/Oslo）
- 结论：PASS
- 复跑：编排器执行 `cd /workspace/codex_runs/quant_burn/review_runs/772_latent_variable_estimation_in_bayesian_b_self && /workspace/investment-system/strategies/.venv/bin/python strategy.py`。开始于 2026-11-27 19:48:21 CET（Europe/Oslo），退出码 0，耗时 18 秒。日志为 `/workspace/codex_runs/quant_burn/review_runs/772_latent_variable_estimation_in_bayesian_b_self/codex_rerun_logs/rerun_20261127_194917.log`，实测 SHA-256 为 `138a1adae65bfbdf6f3fc6cb6d9828a9684ff214deb7f721c47879f5f2e144bb`。本会话复用该次官方日志。其哈希和正文与 `backtest_results.md:8`、`backtest_results.md:15–33` 一致。命令目录和日志路径按编排器提供的副本记录填写，`backtest_results.md:5–7` 记的是原路径。

## 数字核对

逐字比对了官方日志、审查副本中的 `logs/run_20261127_194821.log` 和结果文件中的完整日志代码块。分段指标与末行 JSON 一致，样本内 541 笔加样本外 456 笔等于全样本 997 笔。计数来自开盘调仓的单标的名义金额变动（`strategy.py:280–292`、`strategy.py:354–368`）。全样本策略的复合年化收益率和夏普均低于同期 SPY 基准。

```text
SAMPLE: 2004-05-03 to 2024-02-22 | IS through 2015-12-31
MIN_CASH: strategy=0 | benchmark=1.61329283266e-16
IS: {"cagr": 0.020504714011180925, "ann_vol": 0.19619106201182607, "sharpe": 0.20184890048392853, "sharpe_excess": 0.134392871962178, "max_drawdown": -0.4573350307244247, "total_return": 0.2669861967136511, "turnover": 14.940536253965385, "n_trades": 541}
OOS: {"cagr": 0.17679727794679012, "ann_vol": 0.19788487220389753, "sharpe": 0.9222506752500297, "sharpe_excess": 0.8374514464897161, "max_drawdown": -0.3112248783658782, "total_return": 2.7548382142603014, "turnover": 14.034849241027528, "n_trades": 456}
FULL: {"cagr": 0.08201917892107113, "ann_vol": 0.19691856304388652, "sharpe": 0.49917348905625025, "sharpe_excess": 0.4245938442804951, "max_drawdown": -0.4573350307244247, "total_return": 3.7573281883607876, "turnover": 14.568525222578156, "n_trades": 997}
BENCHMARK: {"name": "SPY with monthly dividend reinvestment", "cagr": 0.10020495317054179, "ann_vol": 0.18993617218697711, "sharpe": 0.597964300326665, "sharpe_excess": 0.5206264724612035, "max_drawdown": -0.5508391212417054, "total_return": 5.615835795260408, "turnover": 0.06933893792154744, "n_trades": 81}
RESULTS_JSON: {"strategy": "772_latent_variable_estimation_in_bayesian_b", "data_range": ["2004-05-03", "2024-02-22"], "is": {"cagr": 0.020504714011180925, "ann_vol": 0.19619106201182607, "sharpe": 0.20184890048392853, "sharpe_excess": 0.134392871962178, "max_drawdown": -0.4573350307244247, "total_return": 0.2669861967136511, "turnover": 14.940536253965385, "n_trades": 541}, "oos": {"cagr": 0.17679727794679012, "ann_vol": 0.19788487220389753, "sharpe": 0.9222506752500297, "sharpe_excess": 0.8374514464897161, "max_drawdown": -0.3112248783658782, "total_return": 2.7548382142603014, "turnover": 14.034849241027528, "n_trades": 456}, "full": {"cagr": 0.08201917892107113, "ann_vol": 0.19691856304388652, "sharpe": 0.49917348905625025, "sharpe_excess": 0.4245938442804951, "max_drawdown": -0.4573350307244247, "total_return": 3.7573281883607876, "turnover": 14.568525222578156, "n_trades": 997}, "benchmark": {"name": "SPY with monthly dividend reinvestment", "cagr": 0.10020495317054179, "ann_vol": 0.18993617218697711, "sharpe": 0.597964300326665, "sharpe_excess": 0.5206264724612035, "max_drawdown": -0.5508391212417054, "total_return": 5.615835795260408, "turnover": 0.06933893792154744, "n_trades": 81}}
```

## 主要问题

1. **中｜基金层面的事后筛选。** 标的名单来自事后选定的行业 ETF 系列。每只基金均须从纳入日期起提供连续报价至统一样本末日。发生停牌、缺日或退市时，程序会中止，缺少退出、清算和替补规则。这限制了对其他基金池和退市情形的推断。README 已披露该偏差。见 `config.yaml:7–18`、`strategy.py:52–65`、`strategy.py:116–124`、`README.md:26`。
2. **中｜分派和开盘成交为近似。** 现金分派假定在除息满 30 个自然日后的首个交易日开盘前可用。XLF 在 2016 年 9 月的 XLRE 实物分派按 Yahoo 的拆股式连续报价处理，账簿没有单独记入所获 XLRE 份额。分数份额、各标的按开盘报价同步调仓和固定方向性滑点也会影响实际成本与再平衡路径。见 `strategy.py:260–292`、`strategy.py:295–335`、`README.md:27–28`。[SEC 实物分派公告](https://www.sec.gov/Archives/edgar/data/1064641/000119312516719418/R2.htm)
3. **中｜样本外是历史切分，分段缺少同期基准。** 样本内为 2004-05-03 至 2015-12-31，样本外为 2016-01-04 至 2024-02-22，并承接期初持仓和应收款。变体在截断的样本内执行，全样本直接沿用配置中的默认参数。整段行情早于论文发表。日志中的前缀一致性检查可以核对程序是否受后段数据影响，配置的原始选择过程仍缺少带时间戳的记录。日志只给出全样本 SPY 指标，无法从中判断样本外相对 SPY 的表现。见 `config.yaml:2–5`、`strategy.py:377–386`、`strategy.py:447–483`、`README.md:25`。[ICML 论文集](https://proceedings.mlr.press/v267/lin25g.html)
4. **低｜论文方法与本实现的口径差异。** 本实现保留定理 3.2 的精度加权后验和加上均值不确定性的预测协方差。论文实证采用九项指标，并用价格水平拟合回归。作者代码使用线性 SVR、窗口特征均值和回填，且用预测协方差乘均值更新右端。本实现用五项特征、完成后的开盘至开盘收益、岭回归和广义最小二乘，再用后验均值协方差更新均值。策略只实现 ETF 实验，基准、成交和成本口径亦有差异。README 已说明主要改动，结果应按此实现的口径解读。见 `strategy.py:136–197`、`strategy.py:467–482`、`README.md:9–19`。[论文定理 3.2 与第 4 节](https://arxiv.org/html/2505.02185v1) · [作者模型源码](https://raw.githubusercontent.com/thermau5/Latent_Variable_Estimation_Black_Litterman_Model_2025/main/models/black_litterman.py) · [作者回测源码](https://raw.githubusercontent.com/thermau5/Latent_Variable_Estimation_Black_Litterman_Model_2025/main/strategies/execute.py)

## 数据与滞后

- 运行路径的唯一外部行情来源是 yfinance 提供的免费公开 Yahoo Finance 日线，标的为行业 ETF、SPY 和 `^IRX`。本地 gzip 缓存保存下载时间。代码没有 CRSP、WRDS、PERMNO、加密货币行情、付费接口、券商接口或真实发单路径。缓存的最晚下载时间与日志 `DATA_FETCHED_AT` 一致。见 `strategy.py:70–89`、`strategy.py:97–107`、`strategy.py:110–133`、`config.yaml:7–20`。[yfinance 日线接口](https://ranaroussi.github.io/yfinance/reference/yfinance.price_history.html)
- 收盘特征和除息分派用于下一交易日或之后的目标。开盘成交先于当天分派入账和收盘估值。无财报或宏观发布数据参与模型。`^IRX` 仅计算超额夏普，查询以评估日前一个自然日为上限，最多向更早方向寻找 10 个自然日。历史快照按行情日和除息日对齐，缓存不含逐条首次发布时间或修订记录。见 `strategy.py:136–152`、`strategy.py:234–256`、`strategy.py:313–351`、`strategy.py:354–363`、`strategy.py:441–442`。
- 交易费用和方向性滑点均为每边 5 bps。买入和卖出分别用乘积因子计入现金约束及净成本。SPY 使用同一成交规则和调仓日，月度再投资已到账分派。固定滑点未估计市场冲击或逐日流动性。见 `config.yaml:32–36`、`strategy.py:268–291`、`strategy.py:300–304`、`strategy.py:470–472`、`README.md:27–29`。

## 第二遍：滞后与幸存者偏差

- **信号与标签。** 按执行路径复查，默认月初成交行减一才是信号行，主入口要求至少滞后一交易日。以信号日为 t，最新训练标签是 t−1 开盘至 t 开盘，计入 t 的除息分派，所配特征来自 t−2 收盘。用于当次预测的 t 日收盘特征生成 t+1 开盘目标。未发现同收盘成交或跨过信号日的训练标签。见 `config.yaml:33`、`strategy.py:151`、`strategy.py:228–248`、`strategy.py:324–334`、`strategy.py:436`。
- **缺值与可用时点。** ETF 开收盘价按 SPY 日历对齐，上市后要求日期相同，上市前保留缺值供资格筛选；模拟器里的零值是占位，正目标遇到无开盘价会报错。唯一的报价前填用于截止前一自然日的 `^IRX`，且与成交数量和权重无关。未发现用未来报价填补过去的路径。供应商的历史修订和分派字段的首次可见时间仍无法由缓存确定。见 `strategy.py:52–65`、`strategy.py:73–89`、`strategy.py:116–132`、`strategy.py:246–248`、`strategy.py:263`、`strategy.py:297–298`、`strategy.py:343–351`。
- **资产池。** XLRE 和 XLC 分别从 2015-10-08 和 2018-06-19 开始有报价，还须等指标和训练窗口完整才获资格，规则所用历史在信号日已发生。策略直接持有 ETF，没有把今日股票成分回填到历史。固定名单及要求存续到样本末日是事后约束，单靠当时可见的上市信息无法重建这一存续筛选。见 `config.yaml:7–18`、`strategy.py:120–124`、`strategy.py:226`、`strategy.py:244–256`、`README.md:26`。[XLRE 上市日期](https://www.ssga.com/us/en/individual/etfs/state-street-real-estate-select-sector-spdr-etf-xlre) · [XLC 上市日期](https://www.ssga.com/se/en_gb/institutional/etfs/state-street-communication-services-select-sector-spdr-etf-xlc)

## 成交数量检查

**PASS。** `strategy.py:315–326` 先释放到期现金，再把前一交易日确定的权重、已有份额、可动用现金和成交日开盘价传给 `fill_open`。`strategy.py:261–262` 以开盘价计算旧仓市值和预算，`strategy.py:268–283` 用该预算与费用、滑点求解成交后的目标名义金额，再除以同一开盘价得出目标份额。成交数量为目标份额与旧份额之差。成交日收盘价在 `strategy.py:334` 才用于估值，成交日分派在 `strategy.py:329–333` 成交后归入原持仓的应收款，二者均不参与当次定量。官方运行内置的单日扰动检查同时改变成交日收盘价和分派，权重与成交后份额保持相同（`strategy.py:388–400`）。

## 参数敏感性

主参数是默认 100 个交易日的估计窗、先验协方差系数 `tau=0.05`、向对角线收缩 0.10、岭惩罚 0.05、20/60 日动量、20 日趋势和波动率、14 日 RSI。执行参数是月度再平衡、滞后一交易日、每边 5 bps 费用和 5 bps 滑点，以及 30 日分派转款假设。见 `config.yaml:22–41`、`strategy.py:234–237`。

官方日志记录默认规格和五个仅在样本内运行的单项变体（`strategy.py:447–465`）。下列数值按官方日志四舍五入。

- **估计窗。** 默认样本内复合年化收益率为 2.05%，最大回撤为 −45.73%。80 日为 1.97% 和 −57.20%，120 日为 4.21% 和 −51.49%。窗口变化同时影响收益、回撤和新基金何时有资格纳入。
- **先验权重。** `tau=0.025` 和 `tau=0.10` 的样本内超额夏普分别为 0.113 和 0.183，默认值为 0.134。年化双边换手由低 `tau` 的 12.74 倍升至高 `tau` 的 16.70 倍。
- **交易摩擦。** 费用和滑点都翻倍时，样本内复合年化收益率降至 0.54%，超额夏普从 0.134 降至 0.059。相对微薄的样本内收益对开盘摩擦敏感。

结果显示对估计窗、先验权重和成本的实质敏感性。收缩、岭惩罚、特征窗口、交易滞后及分派假设在日志中没有变体，参数间交互也缺少证据。本会话没有新增回测、敏感性探针或参数选择。

## 建议

1. 保留本次固定规格和官方日志。若扩展基金池，先用当时公开的上市与退市记录定义可重复的纳入、清算和退出规则。
2. 如需精确衡量开盘摩擦和分派影响，单独记录历史付款日、实物分派份额和开盘成交假设，优先核对 XLF 向 XLRE 的实物分派。
3. 增补 SPY 的同区间分段指标，并保存参数确定时间与输入快照。新参数仅用样本内资料决定。
