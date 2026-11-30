# REVIEW（Codex 自审）— 733_optimal_mean_variance_portfolio_selectio

- 审查人：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）自审
- 说明：此次入库前审查为作者（Codex）自审，不是独立第三方审查。本会话与编写会话分开，未编写此策略副本。
- 审查时间：2026-11-27 19:36:11 CET（Europe/Oslo）
- 结论：PASS
- 复跑：本会话复用编排器的官方复跑日志。编排器报告的命令为 `cd /workspace/codex_runs/quant_burn/review_runs/733_optimal_mean_variance_portfolio_selectio_self && /workspace/investment-system/strategies/.venv/bin/python strategy.py`。2026-11-27 19:31:53 CET（Europe/Oslo）启动，耗时 44 秒，退出码 0。归档日志为 `/workspace/codex_runs/quant_burn/review_runs/733_optimal_mean_variance_portfolio_selectio_self/codex_rerun_logs/rerun_20261127_193242.log`。实算 SHA-256 为 `5c725e9bed78edb0d8c0e7b5a458e453b3dadae8e0987cbfb48c29fad7fd6456`，与 `backtest_results.md:8` 一致。启动时间、耗时、退出码及指标一致，命令的工作目录和日志路径记载有差异，详见主要问题第 5 项。

## 数字核对

`backtest_results.md:15–37` 与官方复跑日志逐字节一致，其中也包含全部样本内敏感性试验。日志末行 `RESULTS_JSON` 与分项策略指标及全样本基准指标一致。`backtest_results.md:9` 的全样本 513 笔等于样本内 306 笔加样本外 207 笔。代码按调仓日各 ETF 的实际模拟成交金额计数，金额须超过开盘组合价值的数值阈值，含初始建仓。正式路径要求两段均有成交（`strategy.py:255–261`、`strategy.py:302–311`、`strategy.py:382–389`）。样本外策略的年化收益和两个 Sharpe 指标均低于同口径股债基准，年化波动及最大回撤幅度也较低。

```text
PARAM_COMBOS_TRIED: 7
MODEL_FALLBACKS: 0/208 official rebalances
IS: {"cagr": 0.0540406705897416, "ann_vol": 0.08032634602441358, "sharpe": 0.6954465077506722, "sharpe_excess": 0.6867371084663151, "max_drawdown": -0.15349975730937715, "total_return": 0.6336312512956601, "turnover": 5.4680392696112206, "n_trades": 306}
BENCHMARK_IS: {"cagr": 0.08322271711851914, "ann_vol": 0.10985130458333066, "sharpe": 0.782695183558012, "sharpe_excess": 0.7661644099406382, "max_drawdown": -0.286038482703997, "total_return": 1.1074480753483429, "turnover": 0.3357046565507054, "n_trades": 224}
OOS: {"cagr": 0.06678078889145467, "ann_vol": 0.09110391151457027, "sharpe": 0.7552192761175028, "sharpe_excess": 0.48867680219910037, "max_drawdown": -0.12561234821748923, "total_return": 0.6751142821417477, "turnover": 4.995614604128822, "n_trades": 207}
BENCHMARK_OOS: {"cagr": 0.09254405669152943, "ann_vol": 0.11488126404864171, "sharpe": 0.8280601306884849, "sharpe_excess": 0.616512021560387, "max_drawdown": -0.21210128133612483, "total_return": 1.0265111291812077, "turnover": 0.23166483720595538, "n_trades": 192}
FULL: {"cagr": 0.059896542016428356, "ann_vol": 0.08545623485331623, "sharpe": 0.7235292112579189, "sharpe_excess": 0.5877709696409673, "max_drawdown": -0.15349975730937715, "total_return": 1.7365190407984659, "turnover": 5.2501887760810435, "n_trades": 513}
BENCHMARK_FULL: {"cagr": 0.08751117008295362, "ann_vol": 0.1121862145212825, "sharpe": 0.8040093337806378, "sharpe_excess": 0.6958264152206677, "max_drawdown": -0.286038482703997, "total_return": 3.270766978864967, "turnover": 0.2877284867038142, "n_trades": 416}
```

## 主要问题

1. **中｜ETF 存续与选择偏差。** 固定池使用事后指定的四只存续基金，全段价格覆盖是运行前置条件。代码没有历史候选集合、按当时可知信息筛选的规则或清盘替代规则。README 已披露这一局限（`config.yaml:2–4`、`strategy.py:59–69`、`strategy.py:343–346`、`README.md:41`）。
2. **中｜历史留出的证据范围。** 代码将稳健性试验截断在 2018 年切分日前，正式路径沿用固定配置，跨边界延续仓位。论文在 2025 年公开，留出段包含发表前历史，现有材料也无法证明研究者在首次查看留出段前已冻结资产池和参数（`config.yaml:5–17`、`strategy.py:307–336`、`strategy.py:344–347`、`strategy.py:376–382`、`README.md:31`）。[论文提交记录](https://arxiv.org/abs/2507.19824)
3. **低｜整日缺失可绕过行情检查。** 校验会拒绝重复日期和已有行中的缺价，却没有与交易所日历核对。如果四只 ETF 同时缺少某一交易日，月首成交日和信号的行距可能随数据缺口移动。这是代码可触发的边界情形，本次未逐日对照独立交易日历（`strategy.py:59–69`、`strategy.py:220–223`、`strategy.py:379–381`、`README.md:27–28`）。
4. **低｜开盘成交和分配再投资的简化。** 回测假设四只基金可在各自开盘价确定后，以该价按金额完成整篮子换仓。滑点用固定费率计提，代码没有逐笔开盘流动性、部分成交、市场冲击或税费模型。复权比值近似分配再投资，未跟踪实际分配到账及现金可用时间（`strategy.py:83–89`、`strategy.py:243–281`、`README.md:28–30`、`README.md:41`）。
5. **低｜归档元数据。** `backtest_results.md:5–7` 把命令和日志写为原策略目录下的路径，编排器提供的命令在审查副本下运行并另行归档日志。副本内的两份 `logs/` 日志与指定归档日志的 SHA-256 相同。`backtest_results.md:4` 预写了另一个审查文件名，本次产物为 `REVIEW_OUT.md`。

## 数据与滞后

- 唯一行情输入为 Yahoo Finance 经 yfinance 提供的免费公开 ETF 开盘和收盘日线。运行有缓存时直接读取，缺缓存时仅下载配置中的 SPY、IEF、TLT、BIL。副本 CSV 覆盖 2007-06-01 至 2025-12-31，抓取时间与日志一致。代码无 CRSP、WRDS、PERMNO、付费行情接口、加密货币抓取、券商接口或订单提交路径（`config.yaml:2–9`、`strategy.py:73–91`、`strategy.py:343–368`、`strategy.py:382–407`）。[yfinance 数据来源说明](https://ranaroussi.github.io/yfinance/index.html)
- 指标覆盖 2008-09-02 至 2025-12-31。样本内取 2018-01-01 之前的交易日，样本外从切分日往后取实际交易日，持仓连续。信号窗口截至前一交易日收盘，回测在每月首个行情交易日开盘换仓。手续费与滑点各 5 bp，按买入和卖出的各笔单边名义金额扣除，60% SPY / 40% IEF 基准使用同一成交、滞后和成本口径（`config.yaml:5–22`、`strategy.py:220–239`、`strategy.py:243–261`、`strategy.py:307–312`、`strategy.py:348–352`、`strategy.py:379–387`）。
- 论文用连续时间状态切换跳跃模型，在期末期望财富约束下求最小方差的预承诺反馈解。实现用不可直接观测的双状态、历史转移对的经验收益矩与单期约束优化，做离散月度配置。README 已交代这些差异，信号、成交和成本描述与执行路径相符（`README.md:7–13`、`README.md:25–37`、`strategy.py:111–131`、`strategy.py:149–217`）。[Shi 与 Xu 论文第 2–4 节](https://arxiv.org/pdf/2507.19824)

## 第二遍：滞后与幸存者偏差

- **滞后与标签。** 单独沿收盘收益、调仓计划、目标权重到成交的路径复读。收益计算禁用填价，校验拒绝已有行中的缺失或无效报价。平滑联合状态概率及对应历史收益均来自同一截止信号日的窗口，预测从窗口末端的过滤概率开始。未发现未来收益标签、前填报价或同日收盘信号在同日收盘成交。模型仅用已结束的 ETF 日线，没有宏观、财报或公布利率输入，因此无这些数据的发布时间滞后问题。行情快照仍可能含供应方事后修订（`strategy.py:59–69`、`strategy.py:111–131`、`strategy.py:165–192`、`strategy.py:220–239`、`strategy.py:264–280`、`strategy.py:364–381`）。
- **复权。** yfinance 以同日调整收盘与收盘之比对开盘复权。按 Yahoo 公布的乘数规则，当日收盘价水平在该因子的比值定义中抵消。开盘估值所用的跨日比值进一步抵消两端共有的未来乘数，跨除息日的剩余调整基于已生效的分配与前收。未发现当日或未来收盘价经此口径进入成交数量的路径。此判断依赖供应方遵循公布的复权规则（`strategy.py:86–89`、`strategy.py:264–278`、`README.md:30`）。[yfinance 复权源码](https://github.com/ranaroussi/yfinance/blob/main/yfinance/utils.py#L462-L478) · [Yahoo 复权规则](https://au.help.yahoo.com/kb/finance-app-for-ios/adjusted-close-sln28256.html)
- **幸存者偏差。** 发行人资料显示，四只 ETF 在暖机起始日之前均已成立，最晚的是 BIL（2007-05-25）。缓存从暖机首行即有四只基金的开收盘价，未见成立前回填。执行路径只用 ETF 自身报价，无回填现代指数成分股的步骤。按当时已上市的这四只基金运行有行情基础，事后指定存续名单并要求全段数据的规则仍无法用当时信息重建，也没有退市或清盘处置路径（`config.yaml:2–9`、`strategy.py:59–81`、`strategy.py:343–368`、`README.md:41`）。[SPY](https://www.ssga.com/us/en/intermediary/etfs/state-street-spdr-sp-500-etf-trust-spy) · [IEF](https://www.ishares.com/us/products/239456/ishares-7-10-year-treasury-bond-etf-ief) · [TLT](https://www.ishares.com/us/products/239454/TLT) · [BIL](https://www.ssga.com/us/en/individual/etfs/state-street-spdr-bloomberg-1-3-month-t-bill-etf-bil)

## 成交数量检查

**PASS。** 模拟以名义金额记账。成交日先用 `Open[d] / Close[d-1]` 的复权比值把前收仓位估到开盘，再用开盘组合价值、既有现金、滞后权重及费用求解调仓后总额。买卖金额为目标金额减开盘旧仓金额，剩余现金由同一笔成交及费用确定。成交日 `Close[d] / Open[d]` 在该求解完成后才用于新仓计价。因此，单独改变成交日收盘或其后价格，不会在上述复权口径下改变该日成交名义金额或目标剩余规模（`strategy.py:226–239`、`strategy.py:243–261`、`strategy.py:264–281`）。

## 参数敏感性

- 正式规格为双状态，回看 252 个交易日，预测 21 个交易日，风险厌恶 5，矩估计先验 15 日，均值向零收缩 50%，协方差向对角收缩 15%，单只风险 ETF 上限 70%，启用转移冲击。每月调仓，滞后 1 个交易日，手续费与滑点分别为 5 bp（`config.yaml:10–26`、`strategy.py:39–48`、`strategy.py:111–112`、`strategy.py:165–223`）。
- 正式规格的样本内 CAGR 为 5.40%，超额 Sharpe 为 0.687，最大回撤为 −15.35%。回看缩至 210 日时分别为 3.73%、0.459、−20.53%，拉长至 294 日时为 5.70%、0.716、−14.24%。回看长度是已测改动中最明显的脆弱点（复跑日志第 4–5、17 行）。
- 风险厌恶改为 4 或 6 时，超额 Sharpe 分别为 0.616、0.735。取消转移冲击后约为 0.667，样本内差异有限。费用和滑点同时翻倍后，CAGR 降至 4.83%，超额 Sharpe 降至 0.618。预测期、先验权重、收缩、权重上限和执行滞后没有单独试验，正式规格的 0 次模型回退也无法反映分状态矩的估计误差（复跑日志第 6–11、17 行，`strategy.py:315–340`）。本会话只使用既有试验评估脆弱性，未新增探针、重跑全样本或选择新参数。

## 建议

- 在结果文件中补记官方复跑的工作目录、日志归档路径及本次审查文件名。若继续使用该执行框架，按交易所日历校验整日缺失，并明确分配到账及开盘成交假设。
- 后续评估可事先记录标的纳入、退出与替代规则，冻结参数后再收集前瞻数据。将回看长度的敏感性、基准比较及固定 ETF 池的适用范围一并保留。
