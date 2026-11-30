# REVIEW（Codex 自审）— 611_weighted_selection_from_elliptical_distr

- 审查人：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）自审
- 说明：此次入库前审查为作者（Codex）自审，不是独立第三方审查。策略副本由另一会话编写。
- 审查时间：2026-11-27 18:31 CET（Europe/Oslo）
- 结论：PASS
- 复跑：编排器在副本执行 `cd /workspace/codex_runs/quant_burn/review_runs/611_weighted_selection_from_elliptical_distr_self && /workspace/investment-system/strategies/.venv/bin/python strategy.py`。开始于 2026-11-27 18:29:34 CET（Europe/Oslo），退出码 0，耗时 9 秒，状态为已回测。本会话沿用官方复跑日志 `/workspace/codex_runs/quant_burn/review_runs/611_weighted_selection_from_elliptical_distr_self/codex_rerun_logs/rerun_20261127_183008.log`。实算 SHA-256 为 `18f87939faa8a620cb06b1b299cb9941c6d7ddf17702e62b4bd7ebfae18a634b`，与 `backtest_results.md:8` 一致。`backtest_results.md:5–7` 将命令和日志路径记在原目录下，副本内的 `logs/run_20261127_182934.log` 与复跑日志字节相同。本会话未再次运行策略。

## 数字核对

`backtest_results.md:15–30` 的 16 行与复跑日志逐字相同，包含五组样本内扰动、策略及 SPY 基准的三个区间指标，以及完整的 `RESULTS_JSON`。JSON 与分行指标相符。样本内 934 笔、样本外 800 笔，全样本 1734 笔，与 `backtest_results.md:9` 一致。笔数来自模拟器实际计入现金和份额的 ETF 买卖，按超过开盘组合净值阈值的非零成交金额计数。代码还要求正式结果的样本内和样本外均有成交（`strategy.py:233–251`、`strategy.py:334–335`）。

```text
DATA_FETCHED_AT: 2026-11-27T17:22:54+00:00
PRICE_ADJUSTMENT: yfinance split-normalized OHLC with forward ex-date total-return scaling
ROBUSTNESS IS lookback_sessions=189 {"cagr": 0.020528416671558913, "ann_vol": 0.071261000795282, "sharpe": 0.3208412497061904, "sharpe_excess": 0.28292706816481555, "max_drawdown": -0.1326191537687399, "total_return": 0.17614464728467905, "turnover": 8.062423928962799, "n_trades": 916}
ROBUSTNESS IS lookback_sessions=315 {"cagr": 0.03292124831206178, "ann_vol": 0.07613218873970329, "sharpe": 0.4635864549170821, "sharpe_excess": 0.4278723032281464, "max_drawdown": -0.11211639090385694, "total_return": 0.2951330983794491, "turnover": 5.701020714119479, "n_trades": 920}
ROBUSTNESS IS kernel_bandwidth=1.1 {"cagr": 0.024734769801215695, "ann_vol": 0.07397963047709158, "sharpe": 0.3673101105307047, "sharpe_excess": 0.33046171243494576, "max_drawdown": -0.1275341604515715, "total_return": 0.21541150307642742, "turnover": 7.593512381866219, "n_trades": 934}
ROBUSTNESS IS kernel_bandwidth=1.9 {"cagr": 0.034088822254065176, "ann_vol": 0.07470605123398624, "sharpe": 0.4861135244734336, "sharpe_excess": 0.449369176823778, "max_drawdown": -0.10902253735805523, "total_return": 0.3068678469457431, "turnover": 6.760923341471982, "n_trades": 939}
ROBUSTNESS IS friction_x3 {"cagr": 0.01831855419735784, "ann_vol": 0.07396949132535813, "sharpe": 0.28243485710017424, "sharpe_excess": 0.24567995921303223, "max_drawdown": -0.13196009681549103, "total_return": 0.15596349006139265, "turnover": 6.93941913784694, "n_trades": 934}
STRATEGY IS: {"cagr": 0.032539739207044116, "ann_vol": 0.07348303057499204, "sharpe": 0.4725662502534742, "sharpe_excess": 0.4353633256472011, "max_drawdown": -0.11616440656374882, "total_return": 0.2913187580881025, "turnover": 6.954632709458728, "n_trades": 934}
STRATEGY OOS: {"cagr": 0.026540639757184792, "ann_vol": 0.0880064426814373, "sharpe": 0.34177788282046967, "sharpe_excess": 0.05443217185013323, "max_drawdown": -0.26937191970558805, "total_return": 0.20074961944292902, "turnover": 9.479376111428904, "n_trades": 800}
STRATEGY FULL: {"cagr": 0.029736233218249364, "ann_vol": 0.08057516646711187, "sharpe": 0.40406189694397454, "sharpe_excess": 0.23962316252303692, "max_drawdown": -0.2693719197055908, "total_return": 0.5505505073537886, "turnover": 8.132667806878535, "n_trades": 1734}
BENCHMARK SPY IS: {"cagr": 0.11094561515138501, "ann_vol": 0.14501645811396874, "sharpe": 0.7983322830379019, "sharpe_excess": 0.7791074660575652, "max_drawdown": -0.19348907078015165, "total_return": 1.3164189586553636, "turnover": 0.1251233855607613, "n_trades": 1}
BENCHMARK SPY OOS: {"cagr": 0.1722366022053501, "ann_vol": 0.19775763939912472, "sharpe": 0.9029496676711228, "sharpe_excess": 0.7749497860863026, "max_drawdown": -0.33717263923504426, "total_return": 2.0339712691843164, "turnover": 0.0, "n_trades": 0}
BENCHMARK SPY FULL: {"cagr": 0.13913441746064548, "ann_vol": 0.17164149143636234, "sharpe": 0.8451959241372825, "sharpe_excess": 0.7677875586383766, "max_drawdown": -0.33717263923504404, "total_return": 6.027948567954199, "turnover": 0.06674131806687482, "n_trades": 1}
PARAM_COMBOS_TRIED: 6
RUN_STATUS: 已回测，确有交易
```

## 主要问题

1. **中｜固定 ETF 池有幸存者偏差。** `config.yaml:2–4` 固定了现存基金名单。`strategy.py:98–109` 对这些基金要求全期有效开收盘价，缺失即中止。`README.md:31` 已披露按现有 ETF 回溯。结果只说明这组存续基金的历史表现，历史候选、清盘基金及其退出收益均缺少记录。
2. **中｜样本外属于事后时间切分。** IS 为 2011-01-03 至 2018-12-31，OOS 为 2019-01-02 至 2025-12-31。同一次模拟跨分界继承持仓，五组扰动在 IS 截断，正式运行直接传入默认参数，代码没有根据 OOS 指标选择参数（`config.yaml:6–10`、`strategy.py:290–301`、`strategy.py:318–332`）。论文在计分结束后才公开，现有材料也无样本外数据揭盲前的参数冻结记录（`README.md:28`、`README.md:38`）。[arXiv 提交记录](https://arxiv.org/abs/2610.11822)
3. **低｜目标权重上限的适用时点应写清。** 优化器将单只风险 ETF 的目标权重限制在 35%。撮合按扣费前开盘净值算目标金额，再扣费并按资金缩减买入，因此扣费后权重可能偏离目标。例如，已卖至按扣费前净值计算的上限金额时，费用降低了分母（`README.md:16`、`strategy.py:184–201`、`strategy.py:233–251`）。
4. **低｜缺少独立交易日历校验。** `strategy.py:98–109` 从 SPY 非空收盘记录推导交易日。如果快照漏掉某个真实交易日的 SPY 收盘，代码会移除当天，随后用剩余日期排定月初和执行滞后。本次日志无由此导致错期的证据。

论文在给定分布结构下推导一阶随机占优和基金分离。代码采用滚动经验情景、核重加权、收缩协方差和有限阈值的平滑下偏矩约束，是 README 所述的研究近似。优化至多使用等权基向量、两个状态方向和 BIL，方向秩不足时维数会下降。情景按收盘到收盘估计，因此包含新目标在次日开盘成交前的隔夜区段。模拟中该段盈亏由旧持仓承担（`README.md:12–16`、`strategy.py:135–201`、`strategy.py:204–208`、`strategy.py:260–265`）。[论文第 2–4 节](https://arxiv.org/html/2610.11822v1)

## 数据与滞后

- 数据仅来自 yfinance 调用的 Yahoo Finance 免费公开日线及分派记录。实际请求的是配置内 ETF 和 `^TNX`、`^IRX`。复跑所用快照的抓取时间与日志相符。执行路径无 CRSP、WRDS、PERMNO、付费接口或加密资产数据抓取，也无券商接口和下单代码（`config.yaml:2–4`、`config.yaml:17–23`、`strategy.py:55–93`、`strategy.py:304–314`）。[yfinance 数据来源说明](https://github.com/ranaroussi/yfinance#readme)
- 成本和滑点各每边 5 bps，合计按开盘成交额扣 10 bps。卖出到账后用扣费后的可用资金限制买入，SPY 基准首日开盘建仓使用同样费率。固定费率、分数份额、零息闲置现金和除息再投入是研究假设，README 另披露开盘深度、结算、税费和股息实际支付时差（`config.yaml:12–15`、`strategy.py:233–251`、`strategy.py:314`、`strategy.py:327–331`、`README.md:29–30`、`README.md:44`）。
- 两项利率是市场日终报价，DBC 动量取收盘总收益。代码没有宏观统计发布日期的输入。快照存的是交易日期和一次事后抓取时间，无法逐笔重建报价首次可见时间或分派公告及修订历史。利率额外滞后，开盘除息调整则依赖除息金额在当时已知的假设（`strategy.py:61–65`、`strategy.py:84–92`、`strategy.py:110–131`、`README.md:36–37`）。[Yahoo Finance 利率报价](https://finance.yahoo.com/markets/bonds/)

## 第二遍：滞后与幸存者偏差

- **信号、标签与成交。** 月首交易日 `t` 的信号只用截至该日收盘的窗口。标为 `s` 的训练收益为 `s−1` 收盘至 `s` 收盘，与 `s−1` 的状态配对，最新训练标签在 `t` 收盘已完成。配置强制正滞后，目标在 `t+1` 开盘才进入撮合，当天收盘在撮合后用于估值。未发现同收盘成交或未来标签进入窗口（`strategy.py:44–48`、`strategy.py:204–227`、`strategy.py:260–265`、`config.yaml:13`）。
- **缺报与可得时间。** 利率缺报日使用此前最后一笔已知报价，最多延续五个 SPY 交易日，再滞后一个交易日。DBC 收益不填补缺失，保留交易日的 ETF 开收盘缺失会报错。拆股归一化改变历史份额单位，期后拆股产生的共同尺度可在收益和持仓金额计算中抵消。除息因子按过去至当日累积，逐笔除息公告的可得时间仍受快照限制。未发现用未来报价反填或绕过已知发布滞后的路径（`strategy.py:105–132`、`strategy.py:219–225`、`README.md:30`、`README.md:36–37`）。
- **历史范围。** 本地快照显示名单中所有基金自 2009-01-02 起即有开收盘报价，至 2025-12-31 都覆盖 SPY 日历。名单内未见计分期内才上市或中途退市的情形。SPY 等通过 ETF 自身的历史价格提供指数敞口，代码未用今日指数成分回填历史。实时使用同一固定名单在技术上可行，但资料未说明计分开始时存在怎样的同类基金筛选和退出规则，且完整报价要求会排除清盘后缺价的路径（`config.yaml:2–10`、`strategy.py:98–109`、`strategy.py:307–311`、`README.md:31`）。

## 成交数量检查

**通过。** `strategy.py:233–244` 以成交日开盘价给旧份额估值，从开盘净值计算目标金额及买卖差额，并据扣费后现金缩减买入。`strategy.py:247–250` 仍用该开盘价换算新份额，同时计算成交额和笔数。开盘价格的除息尺度只依赖前收盘及截至当日的分派数据（`strategy.py:110–122`）。`strategy.py:260–265` 在份额和现金确定后才使用成交日收盘价。成交额、剩余买入量和新份额均无成交日收盘价或更晚价格的输入。

## 参数敏感性

- 主参数为每月首交易日信号、执行滞后 1 个交易日、63 日 DBC 动量、利率滞后 1 日和最多延续 5 日、252 日滚动窗、核带宽 1.5、50% 均匀概率混合、20% 对角收缩、7% 年化下行半偏差上限、日超额收益阈值 −1%、−0.5%、0%、尾部平滑 5 bps、单只风险 ETF 目标权重上限 35%，以及每边成本和滑点各 5 bps（`config.yaml:12–36`、`strategy.py:204–213`）。
- 沿用官方日志的五个 IS 单因素扰动及默认配置。按日志四舍五入，默认 IS 年化复合收益为 3.25%，相对 BIL 的 Sharpe 为 0.435。窗口改为 189、315 日，年化复合收益分别为 2.05%、3.29%，超额 Sharpe 为 0.283、0.428。带宽改为 1.1、1.9，年化复合收益分别为 2.47%、3.41%，超额 Sharpe 为 0.330、0.449。摩擦提高至三倍时，年化复合收益降至 1.83%，超额 Sharpe 降至 0.246。已测变体的 IS 指标仍为正，但短窗口、窄带宽和较高成本下收益明显走弱（`codex_rerun_logs/rerun_20261127_183008.log:3–8`）。
- 默认 OOS 超额 Sharpe 约 0.054，年化双边换手约 9.48 倍，高于 IS 的约 6.95 倍。默认 OOS 最大回撤约 −26.94%。这些表现与 IS 的摩擦压力结果结合，显示策略对执行成本的容错余量有限。官方扰动没有覆盖状态定义、权重或风险约束及参数交互，日志不足以判断这些维度的稳定性。本会话未加做探针或依据 OOS 选择参数（`strategy.py:318–327`、`codex_rerun_logs/rerun_20261127_183008.log:3–10`）。

## 建议

- 按已回测的研究结果入库，保留固定基金池、事后时间切分和成本敏感性的披露。若要检验从历史候选池构建组合的表现，应使用当时可见的纳入规则和清盘记录，并以交易所日历核对缺报。
- 将 README 中的 35% 明确写为目标权重上限，并使结果文件的复跑命令和日志路径与编排器记录一致。后续评估可事先冻结配置、保存报价和分派的首次可得时间，并在新的观察期检验成本和表现。
