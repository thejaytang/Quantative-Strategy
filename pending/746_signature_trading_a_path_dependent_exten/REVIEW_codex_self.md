# REVIEW（Codex 自审）— 746_signature_trading_a_path_dependent_exten

- 审查人：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）自审
- 说明：此次入库前审查为作者（Codex）自审，不是独立第三方审查。本会话未编写策略副本。
- 审查时间：2026-11-27 19:41:37 CET（Europe/Oslo）
- 结论：PASS
- 复跑：`cd /workspace/codex_runs/quant_burn/review_runs/746_signature_trading_a_path_dependent_exten_self && /workspace/investment-system/strategies/.venv/bin/python strategy.py`，由编排器于 2026-11-27 19:37:46 CET（Europe/Oslo）启动，耗时 1 秒，退出码 0，已回测。日志路径为 `/workspace/codex_runs/quant_burn/review_runs/746_signature_trading_a_path_dependent_exten_self/codex_rerun_logs/rerun_20261127_193810.log`，SHA-256 为 `1bc4ef0e0979adcb119495ffb75bbc259b5707a0bbbc38c107ab99c7f5f668c3`。本会话复用该官方复跑日志，未再次运行策略。结果页记录了原目录的命令及日志路径（`backtest_results.md:5–8`），两处记录的启动时间、耗时、退出码、哈希及指标一致。

## 数字核对

`backtest_results.md:15–30` 的代码块与复跑日志逐字节一致。样本内、样本外、全样本及全样本基准的单列指标与 `RESULTS_JSON` 一致。结果页单列的全样本成交数为 357，与日志相符，等于样本内 168 笔和样本外 189 笔之和。代码按名义成交额超过阈值的单标的变动计数，默认组合确实产生模拟成交（`strategy.py:191–209`、`strategy.py:263–264`、`strategy.py:323–324`）。

```text
ROBUSTNESS: IS only (fixed alternatives)
lookback_45: {"cagr": 0.03902754528321051, "ann_vol": 0.0602143285605892, "sharpe": 0.6659778623116771, "sharpe_excess": 0.5196597425352373, "max_drawdown": -0.10961348709702567, "total_return": 0.21060745741635367, "turnover": 4.154521630446093, "n_trades": 171}
lookback_75: {"cagr": 0.03364288247448188, "ann_vol": 0.06391665718672192, "sharpe": 0.5496915382535668, "sharpe_excess": 0.41207254557967016, "max_drawdown": -0.10112793026792644, "total_return": 0.17961025838536804, "turnover": 4.945181140572776, "n_trades": 165}
signature_order_1: {"cagr": 0.05137760189973695, "ann_vol": 0.0648889227283863, "sharpe": 0.804653708349486, "sharpe_excess": 0.6690025544298064, "max_drawdown": -0.1116354101035385, "total_return": 0.284165255785384, "turnover": 3.31074094626451, "n_trades": 168}
cost_multiplier_2: {"cagr": 0.04241413553090778, "ann_vol": 0.05807859751281576, "sharpe": 0.744335250871748, "sharpe_excess": 0.5924561457638684, "max_drawdown": -0.10262530710661955, "total_return": 0.2304338852970429, "turnover": 4.33956451463492, "n_trades": 168}
PARAM_COMBOS_TRIED: 5
IS: {"cagr": 0.04467225374909645, "ann_vol": 0.05804962582145437, "sharpe": 0.7819603809486352, "sharpe_excess": 0.6299822740079213, "max_drawdown": -0.10147471125363694, "total_return": 0.24379745858344481, "turnover": 4.339283854383324, "n_trades": 168}
OOS: {"cagr": 0.04517216924811973, "ann_vol": 0.09539608392599805, "sharpe": 0.5109444253017489, "sharpe_excess": 0.23665141318581806, "max_drawdown": -0.18778459587440544, "total_return": 0.30263412836688763, "turnover": 3.755584321531163, "n_trades": 189}
FULL: {"cagr": 0.04494477383368101, "ann_vol": 0.08057240923523573, "sharpe": 0.5860402612967811, "sharpe_excess": 0.3591261414323748, "max_drawdown": -0.18778459587440477, "total_return": 0.6202130183268129, "turnover": 4.021055764889089, "n_trades": 357}
BENCHMARK: monthly equal weight (SPY, TLT, GLD)
BENCHMARK_IS: {"cagr": 0.07328841604002867, "ann_vol": 0.06932646705409069, "sharpe": 1.054995236928078, "sharpe_excess": 0.9285496313805053, "max_drawdown": -0.09820203076164447, "total_return": 0.42343758533695675, "turnover": 0.4828147565143175, "n_trades": 180}
BENCHMARK_OOS: {"cagr": 0.09943707922757583, "ann_vol": 0.11102141304977518, "sharpe": 0.9095167622458055, "sharpe_excess": 0.6740382289173792, "max_drawdown": -0.23031377432136824, "total_return": 0.7634728604871486, "turnover": 0.2982936073911135, "n_trades": 216}
BENCHMARK_FULL: {"cagr": 0.0874663849344246, "ann_vol": 0.09435871374660784, "sharpe": 0.9359543825657819, "sharpe_excess": 0.7425950407924706, "max_drawdown": -0.23031377432136757, "total_return": 1.5101935503390695, "turnover": 0.3822153736951593, "n_trades": 396}
```

## 主要问题

1. **中｜资产池有回溯选品及幸存者偏差。** 策略全程固定使用 SPY、TLT 和 GLD。README 明确说明选用了仍存续、历史较长的基金，交付材料未给出样本起点前已确定该名单的证据。结论限于这组事后选定的资产（`config.yaml:3–6`、`strategy.py:31–35`、`README.md:47`）。
2. **中｜相对基准的优势有限。** 样本外策略年化收益约 4.52%、夏普约 0.51，等权基准约为 9.94% 和 0.91。策略样本外年化波动和最大回撤幅度较小，但超额夏普也低于基准。基准用相同 ETF、开盘撮合和费率，策略的额外复杂度尚缺相对绩效证据（`strategy.py:307–330`、`codex_rerun_logs/rerun_20261127_193810.log:10–15`）。
3. **低｜单资产上限针对目标权重。** README 将 70% 描述为单只 ETF 权重上限。撮合用扣费前净值计算目标名义额，扣费后若某项持仓仍保留该名义额，其实际开盘权重可能略超 70%（`config.yaml:20`、`README.md:26`、`strategy.py:182–184`、`strategy.py:191–208`）。
4. **低｜输入校验会漏过整日行情缺口。** 代码检查列、行序、重复日期与价格有效性，但不对照交易日历。若整天在快照中缺失，每月第一条记录可能顺延，行数滞后也会跨过缺失日。本次检查确认交付快照的字段、首尾日期与价格有效性（`strategy.py:48–76`、`strategy.py:106–108`、`strategy.py:149–156`）。
5. **低｜README 的因果自检缺少随附测试记录。** README 报告了修改成交日收盘、截断未来数据、重缩放及现金约束自检。交付的官方日志是指标输出，本会话用静态追踪与缓存日期核对判断因果顺序（`README.md:35`、`strategy.py:273–332`、`codex_rerun_logs/rerun_20261127_193810.log:1–16`）。

## 数据与滞后

- 唯一行情路径为 `yfinance` 的免费公开 Yahoo Finance 日线及其本地 CSV 缓存。标的是 SPY、TLT、GLD、VIX 和 BIL。代码无 CRSP、WRDS、PERMNO、付费 API、加密资产抓取、券商接口或下单路径，成交均在内存中模拟。BIL 收盘回报仅供事后计算超额夏普，持仓之外的现金按零收益记账（`config.yaml:3–6`、`strategy.py:31–69`、`strategy.py:191–218`、`strategy.py:240–260`、`README.md:24`）。[yfinance 数据说明](https://ranaroussi.github.io/yfinance/)
- 样本内为 2015–2019 年，之前的资料用于预热和初始训练。样本外为 2020–2025 年，系数和特征标准化参数冻结，信号及回撤随已到达的行情更新，持仓和净值峰值跨边界衔接。该切分约束模型训练，交付材料未提供默认超参数选定时间的独立记录（`config.yaml:8–12`、`strategy.py:163–184`、`strategy.py:212–238`、`strategy.py:307–320`、`README.md:25`）。
- 手续费每边 2 bps、滑点每边 3 bps，一并按买卖实际名义额扣减，先计卖出净收入，再按现金限制缩减买入。基准采用相同费率。固定滑点与可分割的开盘撮合假设已披露（`config.yaml:25–29`、`strategy.py:191–209`、`strategy.py:284`、`strategy.py:311–313`、`README.md:26`、`README.md:47`）。
- 来源与实现的关系和 README 相符。论文用 Hoff lead–lag 变换、期望签名与 shuffle 乘积推导损益矩。本策略是离散改编，以分段线性路径的一阶增量及二阶反对称坐标为特征，以经验月度损益矩和协方差收缩拟合，再对权重裁剪和缩放（`README.md:7–18`、`strategy.py:111–142`、`strategy.py:182–184`、`strategy.py:224–232`）。[论文第 2–4 节](https://arxiv.org/html/2308.15135v2)

## 第二遍：滞后与幸存者偏差

- **报价与发布时间。** 月初第一条交易日记录用于开盘撮合，形成本次目标的 ETF 收盘窗口至少早一交易日结束，回撤取同一信号日。VIX 收盘在进特征前另滞后一交易日，覆盖其日终公布可能晚于股票常规收盘的时差。策略拒绝缺失或非法报价，未见前向或后向填充报价的路径（`strategy.py:72–76`、`strategy.py:99–108`、`strategy.py:145–160`、`strategy.py:222–236`）。[Cboe VIX 发布时间](https://cdn.cboe.com/resources/indices/governance/Volatility_Index_Methodology_Cboe_Volatility_Index.pdf)
- **标签可用性。** 开盘至开盘标签虽预先构造，拟合切片只取退出开盘已在信号日及样本内截止日之前或当天出现的标签。中心和尺度也取同一训练切片。按缓存日期核对，首次样本外成交为 2020-01-02，信号止于 2019-12-31，最近的 VIX 来自 2019-12-30，最新纳入拟合的标签结束于 2019-12-02 开盘。未见同收盘成交或标签泄漏（`strategy.py:125–130`、`strategy.py:145–184`、`strategy.py:222–236`）。
- **标的当时是否存在。** SPY、TLT、GLD 及仅供参考的 BIL 均在 2008 年预热前成立，所审快照中未出现基金成立前报价或样本期内退市。策略直接使用基金份额价格，无历史指数成分股重建。固定存续基金名单可在当时按名称持有，但没有当时可复用的选池规则，也没有退市基金或替换机制（`config.yaml:3–12`、`strategy.py:31–46`、`strategy.py:72–76`、`README.md:47`）。[SPY](https://www.ssga.com/us/en/intermediary/etfs/state-street-spdr-sp-500-etf-trust-spy) · [TLT](https://www.ishares.com/us/products/239454/ishares-1020-year-treasury-bond-etf) · [GLD](https://www.spdrgoldshares.com/usa/gld/) · [BIL](https://www.ssga.com/us/en/intermediary/etfs/state-street-spdr-bloomberg-1-3-month-t-bill-etf-bil)

## 成交数量检查

**通过（PASS）。** 目标权重和回撤乘数已滞后。撮合另以成交日开盘价乘旧持仓估值，把开盘净值乘目标权重得到目标名义额，再按卖出净收入与可用现金调整买入。最终用同一开盘价把剩余名义额换成持仓数量。成交日收盘价在完成上述计算后才进入净值及回撤更新，因此收盘价无法回写当天的数量、成交额或剩余持仓（`strategy.py:191–209`、`strategy.py:222–238`、`strategy.py:268–270`）。

开盘字段为总回报复权单位。供应商的通常定义使 `Adj Close / Close` 表示公司行动倍率，开盘价用该倍率换算。未来公司行动若对截至成交时点的同一标的价格统一重缩放，特征中的对数差、标签的价格比和持仓名义额均不变，变化的是复权单位。缓存只有复权字段，无法逐日追溯原始报价及公司行动倍率，也无法排除供应商改订历史值（`strategy.py:44–60`、`strategy.py:111–122`、`strategy.py:165`、`strategy.py:191–209`、`README.md:32`）。[yfinance 复权代码](https://github.com/ranaroussi/yfinance/blob/main/yfinance/utils.py#L2924-L2951) · [Yahoo 复权定义](https://stage.help.yahoo.com/kb/adjusted-close-sln28256.html)

## 参数敏感性

- 默认每月调仓，签名窗口 60 个交易日、阶数 2、最少 60 个已成熟月度训练样本、协方差收缩 0.50、模型年化风险目标 10%、单资产目标权重上限 70%。回撤由 10% 增至 25% 时，风险敞口乘数由 100% 线性降至 25%。两个滞后均为一交易日，单边总费率为 5 bps（`config.yaml:14–34`、`strategy.py:125–142`、`strategy.py:224–232`）。
- 官方日志记录默认及四个样本内变体。默认样本内年化收益约 4.47%、夏普 0.782。改用 45 日、75 日窗口后，年化收益分别约 3.90%、3.36%，夏普分别为 0.666、0.550。两边邻近窗口都较弱，表明窗口选择会明显影响风险调整后绩效（`strategy.py:286–305`、`codex_rerun_logs/rerun_20261127_193810.log:4–9`）。
- 仅一阶时年化收益约 5.14%、夏普 0.805，均高于二阶默认，最大回撤幅度则较大。费用翻倍时年化收益约 4.24%、夏普 0.744，仅在这组样本内变体中表现出较小的费用敏感度。现有结果不足以支持二阶面积的稳定增益，也未覆盖收缩、风险目标、权重上限、回撤门槛和滞后的敏感性。本会话仅使用官方样本内比较，未增跑探针、改变参数或按样本外结果选值（`strategy.py:286–309`、`codex_rerun_logs/rerun_20261127_193810.log:3–9`）。

## 建议

- 归档时把绩效解释限定为这组固定 ETF 的研究结果，同时保留等权对照。若后续要检验一般化选池，先记录样本起点已知的纳入规则，并保留基金成立、终止与替换记录。
- 将 README 的 70% 写成成交前目标权重上限。若需要对扣费后权重施加硬上限，应把费用计入约束，并用交易日历检查整日行情缺口。
- 保存成交日收盘扰动和样本截断的自检记录。后续若要检验二阶特征的增益，先锁定样本内对照方案与参数，再保留后续未参与选值的评估期。
