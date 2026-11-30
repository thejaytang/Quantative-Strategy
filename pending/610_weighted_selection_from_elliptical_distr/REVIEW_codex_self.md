# REVIEW（Codex 自审）— 610_weighted_selection_from_elliptical_distr

- 审查人：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）自审
- 说明：此次入库前审查为作者（Codex）自审，不是独立第三方审查。
- 审查时间：2026-11-27 18:39:51 CET (Europe/Oslo)
- 结论：PASS
- 复跑：复用编排器的官方复跑，本会话未运行策略。编排器记录命令为 `cd /workspace/codex_runs/quant_burn/review_runs/610_weighted_selection_from_elliptical_distr_self && /workspace/investment-system/strategies/.venv/bin/python strategy.py`，开始于 2026-11-27 18:27:29 CET（Europe/Oslo），退出码 0，耗时 176 秒。日志 `/workspace/codex_runs/quant_burn/review_runs/610_weighted_selection_from_elliptical_distr_self/codex_rerun_logs/rerun_20261127_183029.log` 的实测 SHA-256 为 `044a2744b976f6d3adeacbac514ac1e74bc41513bbbcd7b9db0b141ad55196b1`，与 `backtest_results.md:8` 一致。`backtest_results.md:5–7` 与日志首行警告记载的是原目录路径。两个副本中的完整日志正文及记录内引用逐字相同，采用该官方复跑结果。

## 数字核对

以下逐字摘自 `codex_rerun_logs/rerun_20261127_183029.log:19–22`。四段各项指标与末行 `RESULTS_JSON` 及 `backtest_results.md:33–38` 完全一致。全样本 1,068 笔等于样本内 535 笔加样本外 533 笔。回测在调仓时逐标的更新名义持仓并扣减摩擦，成交笔数按超过相对阈值的持仓变动计数（`strategy.py:251–269`、`strategy.py:284–293`、`strategy.py:314–315`）。主入口要求样本内外均有模拟成交（`strategy.py:387–388`）。

```text
IS: {"cagr": 0.05988295121936349, "ann_vol": 0.08972764867236148, "sharpe": 0.6931590793150865, "sharpe_excess": 0.687451550791438, "max_drawdown": -0.1322242356128771, "total_return": 0.5913384687360714, "turnover": 7.497623167371359, "n_trades": 535}
OOS: {"cagr": 0.06464522794200578, "ann_vol": 0.11253718885779436, "sharpe": 0.613092882292149, "sharpe_excess": 0.39722756197326814, "max_drawdown": -0.23969942578744696, "total_return": 0.6485400952888993, "turnover": 6.92844787787685, "n_trades": 533}
FULL: {"cagr": 0.06226023736752295, "ann_vol": 0.10175538973977286, "sharpe": 0.6446238589013418, "sharpe_excess": 0.5228267378946997, "max_drawdown": -0.23969942578744652, "total_return": 1.6233852708870469, "turnover": 7.21317696777557, "n_trades": 1068}
BENCHMARK: {"cagr": 0.09721175216853717, "ann_vol": 0.0981808023445462, "sharpe": 0.9942160087144445, "sharpe_excess": 0.8674295916815009, "max_drawdown": -0.21210159308196752, "total_return": 3.3991436998996436, "turnover": 0.27705757197700864, "n_trades": 384}
```

## 主要问题

1. **中｜固定名单存在事后选择。** 资产池以研究时仍存续且历史够长的 ETF 构成。代码缺少样本起点锁定名单的证据，也无逐期纳入、退出与清盘规则。历史留出结果受选池影响，偏差方向和大小无法从本次结果量化（`config.yaml:3–9`、`strategy.py:327–340`、`README.md:26`、`README.md:44`）。
2. **中｜全期落后于同口径基准。** 策略年化复合收益 6.23%、Sharpe 0.645、最大回撤 −23.97%，基准分别为 9.72%、0.994、−21.21%。60% SPY／40% IEF 基准使用同一月度开盘执行和摩擦模型。日志仅提供基准全期指标，无法单独比较留出期表现（`strategy.py:376–385`、复跑日志第 19–24 行）。
3. **中｜开盘成交与现金假设偏理想化。** 每个买卖方向按名义成交额扣 5 bps 费用和 5 bps 滑点，适用于 BIL 和基准。滑点以比例扣款建模，未模拟各标的开盘价差、可成交量、部分成交或冲击。按同一批开盘价定量并成交，允许分数份额以及调整价隐含的分配再投资，未模拟分红现金实际到账。费用和滑点已披露，适用范围是该回测假设（`config.yaml:17–20`、`strategy.py:251–290`、`strategy.py:376–377`、`README.md:27`、`README.md:44`）。
4. **低｜行情完整性校验遗漏整日缺口。** 已返回行的列、日期顺序、边界及正值均有检查。若全体标的同时漏掉中间一个交易日，校验不会发现，滚动窗口与月初成交日均可能受影响（`strategy.py:55–66`、`strategy.py:117–124`）。官方日志另有 `float_precision` 弃用警告（`strategy.py:79`、复跑日志第 1–2 行）。
5. **低｜README 的两项单次扰动检查缺少随附证据。** README 记录了扰动成交日收盘、逐标的缩放及扰动信号日之后价格的检查。官方入口运行的相关断言是截断样本内与全程样本内逐日精确相等，日志其余前视行是说明。本次对前述扰动相关性质按代码判断（`README.md:36–39`、`strategy.py:371–374`、`strategy.py:389–393`、复跑日志第 14–17 行）。

实现与 README 描述的主要步骤相符。论文第 2 节提供选择变量与椭球残差的随机表示，第 3 节给出一阶随机占优意义下的分离结论。代码引入带上限的纯多头投影、BIL 代理、离散 CDF 罚项和单日下行约束。这些是 README 已说明的实证近似。单日约束也不直接限制月度持有风险（`strategy.py:134–155`、`strategy.py:158–216`、`README.md:7–13`、`README.md:44`）。[Framstad 论文](https://arxiv.org/pdf/2610.11822)

## 数据与滞后

- 行情入口仅为 `yfinance.download` 的免费公开 Yahoo Finance ETF 日线及其本地缓存，包含拆股和分配调整后的开盘、收盘。读取路径、导入和配置均未发现 CRSP、WRDS、PERMNO、加密资产行情、付费 API、券商接口或下单代码（`strategy.py:16–30`、`strategy.py:69–110`、`strategy.py:319–345`、`config.yaml:3–9`）。[yfinance 下载接口](https://ranaroussi.github.io/yfinance/reference/api/yfinance.download.html)
- 预热从 2008-01-02 开始。样本内为 2010-01-04 至 2017-12-29，样本外为 2018 年首个交易日至 2025-12-31。正式结果按连续净值序列切分，样本外承接样本内期末持仓并按月滚动估计。备选参数路径只接收截断的样本内价格，主路径始终取配置默认值。整个历史区间早于论文发布，留出期仅指历史切分。代码无法独立证明研究人员在设计规则及选池时未看过留出期（`config.yaml:11–15`、`strategy.py:347–385`、`README.md:26`、`README.md:39`）。[arXiv 发布记录](https://arxiv.org/abs/2610.11822)
- 状态只读截至信号收盘的 TLT、SHY 和 DBC 日线。训练标签最晚在信号日开盘完成，BIL 的收盘收益另用于绩效统计。无财报、宏观发布或指数成分公告输入，未发现被忽略的这些数据发布滞后（`strategy.py:219–246`、`strategy.py:301–315`、`strategy.py:344`）。

## 第二遍：滞后与幸存者偏差

- **滞后与标签。** 月末索引为 `first - 1`，成交索引为 `first + lag - 1`，默认 `lag=1`，且入口拒绝小于 1 的滞后。标签 `s` 为开盘 `s-1` 至开盘 `s` 的回报，配对状态来自收盘 `s-lag-1`，训练截片最后一条标签也仅到信号日开盘。目标以滞后的成交日期为键，开盘换仓后才应用当日开盘至收盘变化。缺值无前填或后填，返回行内的无效报价会触发异常。第二遍未发现同日收盘信号按该收盘价成交、训练标签泄漏或额外发布滞后（`strategy.py:55–66`、`strategy.py:117–124`、`strategy.py:219–248`、`strategy.py:272–293`、`strategy.py:323–326`、`config.yaml:17–20`）。
- **幸存者与上市。** 发行商资料显示，配置中的各标的在预热开始前均已成立，BIL 与 DBC 也有当时可用的历史，缓存自预热首日即有各标的报价。策略直接持有固定 ETF，未使用事后指数成分回填。研究时存续这一入池依据在样本起点尚不可知，程序也未纳入后来清盘的基金或建模退市处置，幸存者偏差仍在（`config.yaml:3–15`、`strategy.py:55–66`、`strategy.py:327–340`、`README.md:44`）。[State Street BIL](https://www.ssga.com/us/en/individual/etfs/state-street-spdr-bloomberg-1-3-month-t-bill-etf-bil) · [State Street SPY](https://www.ssga.com/us/en/intermediary/etfs/state-street-spdr-sp-500-etf-trust-spy) · [State Street GLD](https://www.ssga.com/uk/en_gb/institutional/etfs/spdr-gold-shares-gld) · [BlackRock iShares](https://www.ishares.com/us/products/etf-investments) · [Invesco DBC](https://www.invesco.com/us/en/financial-products/etfs/invesco-db-commodity-index-tracking-fund.html) · [Vanguard VNQ](https://advisors.vanguard.com/investments/products/vnq/vanguard-real-estate-etf)

## 成交数量检查

**PASS。** 在成交日 `t`，先用 `Open[t] / Close[t-1]` 将上一收盘持仓换算为当日开盘市值。`execute_at_open` 只读取这些开盘市值、现金、已生成的目标权重与费率，二分求出扣除双边名义摩擦后可持有的金额。目标持仓名义额及其与旧开盘持仓的差额在此时确定，隐含份额以开盘价折算。`Close[t] / Open[t]` 在定量完成后才更新日末净值（`strategy.py:251–269`、`strategy.py:272–293`）。

`auto_adjust=True` 以调整收盘／原收盘的比率缩放原始开盘。按数据商的拆股与分配乘数口径，同日原收盘在该商中约去，未来生效事件对两项此前价格的共同缩放在相对价格中抵消。跨除息日仍采用数据商的总回报再投资口径，历史订正风险依旧存在（`strategy.py:85–90`、`strategy.py:220–226`、`strategy.py:273–276`、`README.md:38`）。[yfinance 调整实现](https://raw.githubusercontent.com/ranaroussi/yfinance/main/yfinance/utils.py) · [Yahoo Finance 复权说明](https://stage.help.yahoo.com/kb/adjusted-close-sln28256.html)

## 参数敏感性

- **主要参数。** 估计窗口 252 日，状态回看 63 日，高斯核带宽 1.0，混入 25% 等权，岭惩罚 0.10，散度收缩 0.15。每个历史观测抽 2 对反向情景，种子 610。每只风险基金的单标的上限为 40%，基金配置网格步长 5 个百分点，年化下行半偏差上限 10%，CDF 罚项为 5 个分位阈值上正差的平均值乘以 0.25。另有次交易日开盘执行、费用和滑点各 5 bps，以及固定 ETF 池和 BIL 代理（`config.yaml:3–9`、`config.yaml:17–41`、`strategy.py:127–131`、`strategy.py:158–215`、`strategy.py:230–234`）。
- **带宽有可见敏感性。** 官方样本内默认 CAGR 5.99%、Sharpe 0.693。带宽 0.8 时为 5.29%、0.622，带宽 1.2 时为 6.28%、0.725。带宽改变近邻权重，也可能改变因子方向符号和离散网格解。下行上限 8% 时为 6.00%、0.695，12% 时全部汇总指标与默认一致。该区间内总业绩差异很小，无法据此推断约束逐月是否生效（`strategy.py:179–215`、复跑日志第 7–11 行）。
- **摩擦更敏感。** 费用和滑点各提高到 15 bps 后，样本内 CAGR 从 5.99% 降至 4.41%，Sharpe 从 0.693 降至 0.524，最大回撤从 −13.22% 扩至 −14.54%。默认样本内年化双边换手约 7.50 倍。该结果反映费用与滑点合并上调的影响（`strategy.py:364–369`、复跑日志第 7、12 行）。
- 官方 `PARAM_COMBOS_TRIED: 6` 包括默认及五个样本内变体。窗口、权重混合、收缩、随机种子、网格、CDF 罚项和选池未覆盖，也无参数交互检验。离散择优和因子取向可在小扰动下跳变，整体稳健性仍不确定。本节仅复用官方日志与代码，未另做探测或据留出期选参（`strategy.py:187–215`、`strategy.py:347–375`、复跑日志第 6–13 行）。

## 建议

- 保留固定 ETF 池、历史留出和同口径基准的解释范围。后续若评估选池影响，先以当时可获得的信息定义纳入规则，记录上市、清盘及停牌处置，再预先冻结设定并保留新的评估区间。
- 为回测留存交易日历检查和成交日收盘扰动断言。后续评估开盘执行假设时，按标的区分点差与冲击，并记录分配现金的可用时点。保留基准的同窗样本内外指标，便于比较。
