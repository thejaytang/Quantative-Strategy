# REVIEW（Codex 自审）— 669_strictly_monotone_mean_variance_preferen

- 审查人：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）自审
- 说明：此次入库前审查为作者（Codex）自审，不是独立第三方审查。
- 审查时间：2026-11-27 19:07:13 CET (Europe/Oslo)
- 结论：PASS
- 复跑：编排器于 2026-11-27 19:03:39 CET（Europe/Oslo）在审查副本执行 `cd /workspace/codex_runs/quant_burn/review_runs/669_strictly_monotone_mean_variance_preferen_self && /workspace/investment-system/strategies/.venv/bin/python strategy.py`，退出码 0，耗时 2 秒。沿用该次官方复跑日志 `/workspace/codex_runs/quant_burn/review_runs/669_strictly_monotone_mean_variance_preferen_self/codex_rerun_logs/rerun_20261127_190341.log`。本会话复核 SHA-256 为 `cc094e42ad6a8d844e0e48ad5fd18e4242a35b17e493e35863e50195d7691a27`，与 `backtest_results.md:8` 一致，未另行复跑。

## 数字核对

官方日志的全部 19 行与 `backtest_results.md:15–33` 的内嵌日志逐字节一致，也与副本中的 `logs/run_20261127_190339.log` 一致。`backtest_results.md:5–7` 记录原目录的命令与日志路径。本审查使用编排器在副本的复跑记录。逐项解析确认策略和 SPY 基准的样本内、样本外及全样本指标均与 `RESULTS_JSON` 相同。策略模拟成交样本内 348 笔、样本外 236 笔，合计 584 笔，与 `backtest_results.md:9` 一致。计数按单标的成交名义额超过组合开盘价值的 `1e-8` 计算（`strategy.py:223–225,278–279,365–368`）。

```text
LOOK_AHEAD_CHECK: IS prefix match, close-to-open lag 1 session(s), no macro releases, total-return ratios, IS-only robustness
SMMV_FLOOR_BINDING_SIGNALS: IS 12/120, FULL 42/204
IS: {"cagr": 0.04013962670104254, "ann_vol": 0.10440596927245326, "sharpe": 0.42933090836469295, "sharpe_excess": 0.40740438389880335, "max_drawdown": -0.16478428445180515, "total_return": 0.48130717444225124, "turnover": 2.973127693189161, "n_trades": 348}
BENCHMARK SPY IS: {"cagr": 0.12995774820623618, "ann_vol": 0.16463345769550677, "sharpe": 0.8247123611474009, "sharpe_excess": 0.8098761625978513, "max_drawdown": -0.27131723985519696, "total_return": 2.3867238618017197, "turnover": 0.10008892026773629, "n_trades": 1}
OOS: {"cagr": 0.14247607035309984, "ann_vol": 0.11970559748779788, "sharpe": 1.172970148121812, "sharpe_excess": 0.9617761050644794, "max_drawdown": -0.166879166016347, "total_return": 1.5351962182721004, "turnover": 3.3213658659802787, "n_trades": 236}
BENCHMARK SPY OOS: {"cagr": 0.17223659583212858, "ann_vol": 0.19775771489926608, "sharpe": 0.9029493677105841, "sharpe_excess": 0.7749500219141714, "max_drawdown": -0.33717276936381824, "total_return": 2.0339711539803775, "turnover": 0.0, "n_trades": 0}
FULL: {"cagr": 0.08110177023035425, "ann_vol": 0.11098499956703156, "sharpe": 0.7583730174747193, "sharpe_excess": 0.6524823414001502, "max_drawdown": -0.17526745529581778, "total_return": 2.755404346745307, "turnover": 3.1164623948057115, "n_trades": 584}
BENCHMARK SPY FULL: {"cagr": 0.1471718527467194, "ann_vol": 0.17899374201657434, "sharpe": 0.8569438002335843, "sharpe_excess": 0.7907791806160578, "max_drawdown": -0.33717276936381857, "total_return": 9.275222503203388, "turnover": 0.05889235813695615, "n_trades": 1}
PARAM_COMBOS_TRIED: 7
```

## 主要问题

1. **中｜固定资产池有幸存者偏差，样本外为回顾性历史切分。** 七只基金在预热起点均已上市。说明文件明确披露事后选池，交付材料也未提供当时的选池规则或定版记录。当前数据须为整段期间提供所有入池基金的有效行情，缺失时整次中止，未建模清盘、退市或替换。论文所用 v3 在计分期结束后发布。样本外指标仅反映这一固定资产池的历史切分（`config.yaml:2,6–9`，`strategy.py:34–49,321–342`，`README.md:5,36,40`）。[arXiv 版本记录](https://arxiv.org/abs/2412.13523v3)
2. **中｜开盘成交与资金可用性采用简化模型。** 使用各标的日线开盘价估值，并按这个开盘口径撮合。卖出所得当场支持买入。分配收益随复权比率入账，未独立记录现金支付日。固定滑点无法反映看到开盘报价后到成交之间的价格变化或开盘容量。两项摩擦均有声明，且已按每笔买卖名义额实际扣除（`strategy.py:200–226,229–246`，`README.md:25–26,40`）。
3. **低｜月末识别依赖行情行，缺少交易日历核对。** 代码按相邻行情行跨月确定月末，仅检查数据首尾及现有单元格。若供应商遗漏整个交易日，月末或下一交易日可能错位。当前缓存现有行无空价。本次未将所有日期逐日与交易所日历对账（`strategy.py:34–49,163–187`）。
4. **低｜说明里的两项扰动检查缺少随附记录。** `README.md:33,35` 陈述了改动成交日收盘价与按资产同比例缩放的结果。交付脚本和正式日志记录的是同一价格快照上的样本内截断对照，未包含上述两项测试的实现或输出。本审查以代码依赖、复权代数与官方日志为依据（`strategy.py:342–360`，官方日志第 10–11 行）。

## 数据与滞后

- 唯一外部行情路径是 `yfinance.download` 拉取配置中的七只美国上市基金日线，或读本地同口径缓存。缓存时间戳与日志一致，现有记录的开盘价和收盘价均为有限正数。使用 Yahoo Finance 的免费公开行情，未接入付费接口、CRSP、WRDS、PERMNO、加密资产行情、券商或真实下单代码（`config.yaml:2–4`，`strategy.py:21–25,34–90,200–250`，`README.md:23`）。[yfinance 下载文档](https://ranaroussi.github.io/yfinance/reference/api/yfinance.download.html)
- 月末收盘后，基于截至该日的历史收益情景求权重，默认下一交易日开盘模拟调仓。样本内到 2018-12-31，样本外自 2019-01-02 起沿用同一参数和连续仓位。稳健性分支只接收截断后的样本内行情，参数替代值不写回正式配置，正式路径与截断路径使用同一批复权数据逐日精确比对（`config.yaml:6–19`，`strategy.py:179–191,283–318,340–365`）。
- 成交成本每边 2 bp，滑点每边 5 bp。卖出净回款以名义额乘以 `1−摩擦率`，买入按 `1+摩擦率` 占用资金。SPY 用同一撮合函数在计分首日建立基准仓位。BIL 自身的历史行情用于配置，其同期日收益另用于计算超额 Sharpe（`config.yaml:3–4,18–19`，`strategy.py:171–175,200–245,253–275,362–366`，`README.md:24–27`）。
- 来源核对表明，截断效用、密度下界和均值约束与论文 §2 的有限等概率情景推导一致，`θ=10` 和 `ζ=0.20` 可在 §3.3 和表 7 找到。README 已说明 ETF 滚动窗口、BIL 代理及多头目标权重约束是本实现的设定。风险资产权重上限在优化时施加，之后实际权重随市价漂移（`strategy.py:106–159,163–191,237–249`，`README.md:7–11`）。[论文 v3](https://arxiv.org/html/2412.13523v3)

## 第二遍：滞后与幸存者偏差

- **价格时序与标签。** 重读取数、目标生成和模拟路径。信号日为 `t` 时，`stop=signal_row+1` 的切片包含 `Close[t]`，其分母来自更早日期。优化情景均为当时已实现的历史收益，策略没有预测模型或未来收益标签。调仓键为 `signal_row+lag`，且代码拒绝小于 1 的滞后。调仓先用成交日开盘，之后才读取其收盘计损益。缺失报价报错，未前填或后填，BIL 的 `pct_change` 也禁用填充（`strategy.py:34–49,163–191,229–256,329–330`）。
- **发布时间。** 交易信号只用日线收盘。该路径未接入宏观数据或财报，因此不涉及这类数据的发布时间滞后。Yahoo 的标准回溯乘数对同一资产、同时位于未来事件之前的价格同比例缩放，在信号和开盘估值所用比率中抵消。除息跨日乘数按分配额和除息前收盘计算。缓存为事后快照，缺少逐时点企业行动与行情修订档案，无法核对每笔分配额首次公布或报价更正的时点（`strategy.py:53–70,80–93,183–187,237–246`，`README.md:26,34–35`）。[Yahoo 复权口径](https://au.help.yahoo.com/kb/finance-app-for-ios/adjusted-close-sln28256.html)
- **上市、退市及选池。** 发行方资料显示，七只标的中最晚上市的 BIL 于 2007-05-25 上市，早于 2007-06-01 预热起点。缓存从该日起包含七只标的的开收盘价，未用上市前行情或事后公布的指数成份股名单。固定名单只包含存续且有完整历史的基金，代码没有按当时记录纳入后来退市产品的规则，也没有退市结算流程。现有行情支持模拟这七只标的。重建当时可选基金池还需要同期的上市、退市和资格记录（`config.yaml:2,6–9`，`strategy.py:34–49,80–90,321–342`，`README.md:40`）。[SPY](https://www.ssga.com/us/en/institutional/etfs/state-street-spdr-sp-500-etf-trust-spy)、[EFA](https://www.ishares.com/us/literature/fact-sheet/efa-ishares-msci-eafe-etf-fund-fact-sheet-en-us.pdf)、[IEF](https://www.ishares.com/us/literature/fact-sheet/ief-ishares-7-10-year-treasury-bond-etf-fund-fact-sheet-en-us.pdf)、[TLT](https://www.ishares.com/us/literature/fact-sheet/tlt-ishares-20-year-treasury-bond-etf-fund-fact-sheet-en-us.pdf)、[GLD](https://www.ssga.com/us/en/institutional/etfs/spdr-gold-shares-gld)、[DBC](https://www.invesco.com/us/en/financial-products/etfs/invesco-db-commodity-index-tracking-fund.html)、[BIL](https://www.ssga.com/us/en/intermediary/etfs/state-street-spdr-bloomberg-1-3-month-t-bill-etf-bil)

## 成交数量检查

**PASS。** 设 `r` 为成交行。旧持仓先乘以 `Open[r] / Close[r-1]` 得到各标的开盘名义价值，首个计分日则从现金开始（`strategy.py:229–245`）。`rebalance` 以开盘组合价值、已有现金、此前确定的权重及摩擦率求扣费后的剩余资金，随后计算各标的买卖名义额，并以卖出净回款限制买入。模型直接交易开盘名义金额，若折算复权份额，分母为该标的成交日复权开盘价。`Close[r]` 在成交函数返回后才用于盯市，不参与当日定量、成交或残余资金求解（`strategy.py:200–226,237–249`）。

上游 `auto_adjust` 将原开盘乘以 `Adj Close/Close`（本机 `yfinance/utils.py:506–520`）。按 Yahoo 公布的乘数口径，这个商是复权倍数，当日原收盘价在商内抵消。跨日估值比率也消去两端共有的未来复权乘数。因此该口径下的名义成交额未引入成交日收盘价变动。供应商快照的修订风险见第二遍复核（`strategy.py:57–67,237–246`）。[yfinance 复权源码](https://raw.githubusercontent.com/ranaroussi/yfinance/main/yfinance/utils.py)、[Yahoo 复权口径](https://au.help.yahoo.com/kb/finance-app-for-ios/adjusted-close-sln28256.html)

## 参数敏感性

主参数为 `θ=10`、`ζ=0.20`、252 个交易日的情景终点窗口、21 个交易日的重叠收益期限、月度调仓、1 个交易日成交滞后、风险资产目标权重上限 50%（BIL 可到 100%）、每边成本 2 bp 和滑点 5 bp。官方日志记录 7 组，包括正式配置和 6 个样本内对照（`config.yaml:11–24`，`strategy.py:163–175,292–318,349–351`，官方日志第 3–9、18 行）。

- **对 θ 较敏感。** 样本内正式 CAGR 为 4.01%，Sharpe 为 0.429。`θ=8` 和 `12` 的 CAGR 分别为 3.62% 和 4.31%，Sharpe 分别为 0.385 和 0.466，截断生效信号由 8 次变为 31 次。`ζ=0.10` 和 `0.30` 的 CAGR 分别为 4.03% 和 3.99%，截断生效信号分别为 8 次和 29 次，说明样本内汇总收益接近时，目标函数发生截断的频率仍可明显不同（官方日志第 4–7、11–12 行）。
- **固定摩擦有实质影响，样本内未见 SMMV 优势。** 成本与滑点翻倍时，样本内 CAGR 降至 3.80%，Sharpe 降至 0.409。普通 MV 在同一执行口径下的样本内 CAGR 为 4.25%，Sharpe 为 0.453，两项均高于正式 SMMV（官方日志第 8–9、12 行）。
- **证据限于局部扰动。** 日志没有比较窗口、收益期限、权重上限、滞后或资产池变体，也没有联合扰动。重叠收益情景相关，且均值估计驱动受约束权重，现有试验无法判断这些设定变化时的稳健性（`strategy.py:106–114,132–159,183–190,292–318`，`README.md:40`）。本会话未运行新探针，未调整配置，也未用样本外结果选参数。

## 建议

保留正式配置及日志哈希。优先补充带日期的选池规则与清盘处理，留存交易日历和逐时点复权资料，并记录成交量对成交日收盘扰动的回归检查。若后续研究窗口、收益期限或权重上限，先用样本内确定方案，再固定参数考察新增样本。
