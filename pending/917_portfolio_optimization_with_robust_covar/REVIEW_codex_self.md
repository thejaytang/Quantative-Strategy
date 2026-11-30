# REVIEW（Codex 自审）— 917_portfolio_optimization_with_robust_covar

- 审查人：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）自审
- 说明：此次入库前审查为作者（Codex）自审，不是独立第三方审查。本会话为单独的审查会话，未编写这份策略副本。
- 审查时间：2026-11-28 06:13:32 CET（Europe/Oslo）
- 结论：PASS
- 复跑：沿用编排器提供的正式复跑，已回测。本会话未执行策略。命令为 `cd /workspace/codex_runs/quant_burn/review_runs/917_portfolio_optimization_with_robust_covar_self && /workspace/investment-system/strategies/.venv/bin/python strategy.py`。开始于 2026-11-28 06:09:16 CET（Europe/Oslo），耗时 21 秒，退出码 0。日志为 `/workspace/codex_runs/quant_burn/review_runs/917_portfolio_optimization_with_robust_covar_self/codex_rerun_logs/rerun_20261128_061003.log`。实算 SHA-256 为 `bab5140adfc5782686063fab2b7112f5a7e55cd5b14c53bb80cf37355edc2cd1`，与给定值和 `backtest_results.md:8` 一致。报告第 5、7 行登记的是原目录命令和日志路径，以上是编排器提供的副本命令与日志路径。结果数字一致。

## 数字核对

`backtest_results.md:15–30` 的日志块与复跑日志逐字节相同。`RESULTS_JSON` 的分段结果和 SPY 基准与各自的单独输出吻合。样本内 3,606 笔、样本外 531 笔，合计 4,137 笔，与 `backtest_results.md:9` 一致。计数来自扣费后目标与开盘旧仓之间超过阈值的资产级模拟成交，代码也要求两个分段均有成交。`strategy.py:280–296`、`strategy.py:320–330`、`strategy.py:448–450`。

```text
DATA_FETCHED_AT: 2026-11-28T05:06:08+00:00
PRICE_ADJUSTMENT: Yahoo split-adjusted OHLC; ex-date distributions reinvested at open
ROBUSTNESS (IS ONLY)
gerber_threshold=0.3 {"cagr": 0.09687610744371211, "ann_vol": 0.1520321096141135, "sharpe": 0.6846059763800948, "sharpe_excess": 0.5788450235181714, "max_drawdown": -0.32402586362312824, "total_return": 1.1896931941737003, "turnover": 1.220528948470626, "n_trades": 3615}
gerber_threshold=0.5 {"cagr": 0.09544947415398664, "ann_vol": 0.15261449843221891, "sharpe": 0.6740571237720527, "sharpe_excess": 0.568697897857077, "max_drawdown": -0.32669712270011175, "total_return": 1.1656701489726635, "turnover": 1.3105922906121386, "n_trades": 3621}
cvar_limit=0.045 {"cagr": 0.08531641543276391, "ann_vol": 0.14599934872849707, "sharpe": 0.6341982066472599, "sharpe_excess": 0.5240302180061858, "max_drawdown": -0.328111922194802, "total_return": 1.0016243691760605, "turnover": 1.1688199307046037, "n_trades": 2865}
cvar_limit=0.055 {"cagr": 0.10282245614539298, "ann_vol": 0.15396999205295236, "sharpe": 0.713055770486943, "sharpe_excess": 0.6086320439813419, "max_drawdown": -0.32851356303479484, "total_return": 1.2923745001071865, "turnover": 1.0871694843707764, "n_trades": 3987}
cost_and_slippage_multiplier=2 {"cagr": 0.08968947022774265, "ann_vol": 0.1528847154375096, "sharpe": 0.638653947563873, "sharpe_excess": 0.5334824895220064, "max_drawdown": -0.32944631590108886, "total_return": 1.0710245670324667, "turnover": 1.1015904617661445, "n_trades": 3606}
IS {"cagr": 0.09631218856325607, "ann_vol": 0.15287231949148902, "sharpe": 0.6783342385086134, "sharpe_excess": 0.5731477389081954, "max_drawdown": -0.32851356296935796, "total_return": 1.1801694322625802, "turnover": 1.1028804633038976, "n_trades": 3606}
OOS {"cagr": 0.061760705554323225, "ann_vol": 0.11679509096780243, "sharpe": 0.5715757661213432, "sharpe_excess": 0.1971443923808598, "max_drawdown": -0.10196402723266706, "total_return": 0.09405705975882439, "turnover": 0.9190475272191774, "n_trades": 531}
FULL {"cagr": 0.09104615867230925, "ann_vol": 0.14799262495416862, "sharpe": 0.6631689311087883, "sharpe_excess": 0.5264155505213762, "max_drawdown": -0.32851356296935796, "total_return": 1.3852297588372742, "turnover": 1.0752397115775556, "n_trades": 4137}
BENCHMARK SPY {"is": {"cagr": 0.1440071114651067, "ann_vol": 0.18035731979963773, "sharpe": 0.836717328239478, "sharpe_excess": 0.7476366450054287, "max_drawdown": -0.3372273754869103, "total_return": 2.1279009736836776, "turnover": 0.11733220098447303, "n_trades": 1}, "oos": {"cagr": 0.17638638875566115, "ann_vol": 0.17847739401830912, "sharpe": 0.998763710387987, "sharpe_excess": 0.7528258315464714, "max_drawdown": -0.18753270723339677, "total_return": 0.27592452829396463, "turnover": 0.0, "n_trades": 0}, "full": {"cagr": 0.1488180580101781, "ann_vol": 0.1800416538314366, "sharpe": 0.8610239884274018, "sharpe_excess": 0.7485535927196683, "max_drawdown": -0.3372273754869103, "total_return": 2.9909655743975736, "turnover": 0.09969036646890787, "n_trades": 1}}
CVaR_TARGETS {"filled": 522, "near_cap": 185, "reduced_exposure": 84}
PARAM_COMBOS_TRIED: 6
LOOK_AHEAD_CHECK: prior-close signals; next-session-or-later open fills; no delayed-release inputs; ex-date distributions and split-adjusted price ratios; fixed defaults and IS-only robustness
RESULTS_JSON: {"strategy": "917_ portfolio_optimization_with_robust_covar", "data_range": {"start": "2016-01-04", "end": "2025-12-31"}, "is": {"cagr": 0.09631218856325607, "ann_vol": 0.15287231949148902, "sharpe": 0.6783342385086134, "sharpe_excess": 0.5731477389081954, "max_drawdown": -0.32851356296935796, "total_return": 1.1801694322625802, "turnover": 1.1028804633038976, "n_trades": 3606}, "oos": {"cagr": 0.061760705554323225, "ann_vol": 0.11679509096780243, "sharpe": 0.5715757661213432, "sharpe_excess": 0.1971443923808598, "max_drawdown": -0.10196402723266706, "total_return": 0.09405705975882439, "turnover": 0.9190475272191774, "n_trades": 531}, "full": {"cagr": 0.09104615867230925, "ann_vol": 0.14799262495416862, "sharpe": 0.6631689311087883, "sharpe_excess": 0.5264155505213762, "max_drawdown": -0.32851356296935796, "total_return": 1.3852297588372742, "turnover": 1.0752397115775556, "n_trades": 4137}, "benchmark": {"name": "SPY", "cagr": 0.1488180580101781, "ann_vol": 0.1800416538314366, "sharpe": 0.8610239884274018, "sharpe_excess": 0.7485535927196683, "max_drawdown": -0.3372273754869103, "total_return": 2.9909655743975736, "turnover": 0.09969036646890787, "n_trades": 1, "is": {"cagr": 0.1440071114651067, "ann_vol": 0.18035731979963773, "sharpe": 0.836717328239478, "sharpe_excess": 0.7476366450054287, "max_drawdown": -0.3372273754869103, "total_return": 2.1279009736836776, "turnover": 0.11733220098447303, "n_trades": 1}, "oos": {"cagr": 0.17638638875566115, "ann_vol": 0.17847739401830912, "sharpe": 0.998763710387987, "sharpe_excess": 0.7528258315464714, "max_drawdown": -0.18753270723339677, "total_return": 0.27592452829396463, "turnover": 0.0, "n_trades": 0}, "full": {"cagr": 0.1488180580101781, "ann_vol": 0.1800416538314366, "sharpe": 0.8610239884274018, "sharpe_excess": 0.7485535927196683, "max_drawdown": -0.3372273754869103, "total_return": 2.9909655743975736, "turnover": 0.09969036646890787, "n_trades": 1}}}
```

## 主要问题

1. **中｜事后固定的存续篮子。** 结果适用于所列的九只行业 ETF。快照中所选标的必需字段有缺失就会报错，缺少按当时信息增补新基金或处理退市、清盘的规则。README 已披露这种选择，无法仅凭本回测估计偏差的方向或大小。`config.yaml:2–4`、`strategy.py:84–87`、`strategy.py:108–121`、`README.md:42`。
2. **中｜分配款提前参与调仓。** 除息日开盘把前收盘持仓的分配视为已按开盘价再投资。恰逢调仓时，这笔金额会进入开盘可分配净值，隐含实付前即可使用分配款的假设。隐含再投资也未另扣摩擦。README 已披露提前再投资。`strategy.py:112–125`、`strategy.py:320–328`、`strategy.py:280–296`、`README.md:28`、`README.md:46`。[State Street 分配日期定义](https://www.ssga.com/us/en/institutional/resources/documents/etf-dividend-distributions)
3. **中｜样本外较短，风险收益证据有限。** 2016-01-04 至 2024-06-28 为样本内，2024-07-01 至 2025-12-31 为回顾性样本外。策略顺序滚动，跨边界保留仓位、现金和已排程目标。变体仅使用样本内数据，样本内本身覆盖论文参数公开之前的时期。样本外策略年化收益约 6.18%、超额 Sharpe 约 0.20，SPY 分别约 17.64%、0.75。策略同期波动和最大回撤幅度均较低。`config.yaml:5–9`、`strategy.py:366–370`、`strategy.py:419–451`、`README.md:21`、`README.md:43`、`codex_rerun_logs/rerun_20261128_061003.log:10–12`。[论文提交记录](https://arxiv.org/abs/2406.00610)
4. **低｜周末信号日期依赖快照行。** 代码用事后快照中每周最后一行判定发信号的交易日，未逐日对照当时已知的交易所日历。若供应商漏报整日行情，或周五临时休市在前一日收盘后才公告，事后最后一行可能早于当时可判定的周末信号时点。复查快照时，正式区间内能触发成交的非周五信号日期均对应周五节假日。样本末为截断周，其最后一行没有后续成交。`strategy.py:129–136`、`strategy.py:312–316`、`strategy.py:333–336`、`strategy.py:407–412`。
5. **低｜审查提示为固定输出。** `LOOK_AHEAD_CHECK` 是静态文本。正式入口没有执行 README 所述的截断样本外输入、扰动调仓日收盘价或比对拆股收益检查。本次依据代码调用顺序判断信号滞后与成交数量的依赖关系。`strategy.py:448–474`、`README.md:31`。

## 数据与滞后

- 唯一行情入口为 Yahoo Finance 的公开日线与公司行动。正式配置只请求九只行业 ETF、SPY 和 BIL。已有 CSV 直接读取，快照的抓取时间与正式日志一致。缺缓存时才通过 `yfinance.download` 获取，代码未配置付费数据、CRSP、WRDS、PERMNO、加密资产下载、券商接口或真实下单。`config.yaml:2–4`、`strategy.py:55–104`、`strategy.py:393–414`、`codex_rerun_logs/rerun_20261128_061003.log:1`。[yfinance 数据来源文档](https://ranaroussi.github.io/yfinance/)
- 成本与滑点均已披露并计入净值。普通调仓按买卖各自的成交名义额计单边 50 bp 成本和 5 bp 滑点，SPY 入场用同一费率。允许碎股，现金零息。容量、市场冲击随订单大小的变化以及实际开盘成交能力均未建模。BIL 只用于超额 Sharpe 计算。`config.yaml:10–13`、`strategy.py:44–52`、`strategy.py:280–309`、`strategy.py:344–358`、`strategy.py:413–414`、`strategy.py:444–451`、`README.md:19–23`、`README.md:46–47`。
- 论文与 README 的核心范围一致。原文以行业市值筛选个股，使用 200 周协方差、400 周历史 CVaR，并在训练期交叉验证。这里实现固定 ETF 篮子、SPY 基准、Gerber-MAD、特征值下限、固定簇数和单一历史 CVaR 上限，属于 README 已披露的简化改编。Gerber 计数和 MAD 阈值与论文相应公式一致。`strategy.py:139–157`、`strategy.py:180–193`、`strategy.py:225–277`、`README.md:9–14`、`README.md:44`。[论文第 2.3、4、5 节](https://arxiv.org/html/2406.00610v1)

## 第二遍：滞后与幸存者偏差

- **信号和标签。** 单独复读快照到成交的调用顺序。周收益按周聚合，取截至信号日的末端窗口。CVaR 损失情景也由同一截止日前的历史周收益构造，没有未来标签。收盘估值后才排入 `row + lag_sessions`，校验要求滞后至少一交易日。开盘先调仓，收盘再估值，未发现同日收盘信号按同日收盘成交。周末日期判定的边界问题见主要问题第 4 项。`strategy.py:129–136`、`strategy.py:270–277`、`strategy.py:312–336`、`strategy.py:374–380`、`config.yaml:11`。
- **填补与发布滞后。** 行情没有前向或后向填补。开盘相对值以昨收为分母，缺失行情会报错。填零只用于可选资本利得分配字段。收益比值使用拆股调整的 Open/Close，不取回溯分红调整的 Adj Close。无财报、宏观或成分股发布序列。分配按除息日计入，快照没有当时公告时间、实付时间及修订版本，故无法逐笔确认分配值在开盘时的可知性。`strategy.py:67–87`、`strategy.py:94–125`、`README.md:28–29`、`README.md:46–47`。
- **成立、退市与成分。** 九只行业基金于 1998 年成立，SPY 与 BIL 也在 2007-06-01 预热起点前成立。快照覆盖预热起点至回测末日，使用的开收盘价为有限正值，未见用成立前价格填补。固定原始系列可凭当时已知的基金名单定义，但本次没有事前固定名单的记录，也没有退市、清盘或新基金纳入路径。策略只用 ETF 自身历史行情，未把今天的指数成分回填到过去。`config.yaml:2–9`、`strategy.py:108–125`、`strategy.py:395–414`、`strategy.py:438–446`、`README.md:42`。[State Street 行业基金成立资料](https://www.ssga.com/library-content/products/fund-docs/etfs/apac/jp/spdr-product-list-japan.pdf) · [SPY 产品页](https://www.ssga.com/us/en/intermediary/etfs/state-street-spdr-sp-500-etf-trust-spy) · [BIL 产品页](https://www.ssga.com/us/en/intermediary/etfs/state-street-spdr-bloomberg-1-3-month-t-bill-etf-bil)

## 成交数量检查

**PASS。** 成交日先用「当日开盘价加当日分配额，除以前收盘价」的相对值更新旧仓，再把旧仓开盘名义额、现金和此前排定的目标交给 `rebalance_at_open`。函数用开盘净值求扣费比例，按该比例乘以目标权重和开盘净值得出新仓名义额。新旧名义额之差决定成交金额，可按同一开盘价换算成等价碎股数。成交数量、费用和剩余现金在乘上当日收盘相对值之前均已确定，均未使用成交日收盘价或其后的价格。除息日分配的资金可用性另见主要问题第 2 项。`strategy.py:112–125`、`strategy.py:280–296`、`strategy.py:320–336`。

## 参数敏感性

默认使用 200 周协方差和 400 周情景窗口、0.40 Gerber 阈值、3 簇、随机种子 917、最大特征值的百万分之一作为特征值下限、95% CVaR 置信度、5% 周度损失上限、0.005 换手惩罚。执行参数为 1 个交易日滞后与单边 50 bp 成本、5 bp 滑点。正式日志记录 1 个默认规格和 5 个样本内单因素变体。复用这些输出，未另做参数试验或按样本外结果选值。`config.yaml:10–27`、`strategy.py:419–446`、`codex_rerun_logs/rerun_20261128_061003.log:3–14`。

| 样本内设定 | 年化收益 | Sharpe（零无风险利率口径） | 年化换手 |
|---|---:|---:|---:|
| 默认 | 9.63% | 0.678 | 1.103 |
| Gerber 阈值 0.30 | 9.69% | 0.685 | 1.221 |
| Gerber 阈值 0.50 | 9.54% | 0.674 | 1.311 |
| CVaR 上限 4.5% | 8.53% | 0.634 | 1.169 |
| CVaR 上限 5.5% | 10.28% | 0.713 | 1.087 |
| 成本和滑点翻倍 | 8.97% | 0.639 | 1.102 |

在已试范围内，Gerber 阈值对换手的影响比对年化收益更明显。CVaR 上限的扰动带来更大的收益和 Sharpe 变化，两端最大回撤仍均约 33%。正式 522 次成交目标中，185 次接近或达到风险上限，84 次下调权益敞口。95% 置信度和 400 周窗口意味着尾部主要由约 20 周决定。缩短窗口、改变置信度或改变簇划分都可能让权重和换手跳变。窗口、簇数、种子、特征值下限、置信度、换手惩罚和执行延迟没有对应的敏感性结果，无法由这些局部试验推断联合稳健性。`strategy.py:139–157`、`strategy.py:180–202`、`strategy.py:225–267`、`codex_rerun_logs/rerun_20261128_061003.log:4–9`、`codex_rerun_logs/rerun_20261128_061003.log:13`。

## 建议

- 入库时注明固定存续 ETF 篮子和回顾性分段。若研究目标扩大到行业 ETF 总体，再按历史可知信息定义每期入选资格和清盘处理。
- 后续将周末判断与当时可知的交易日历对齐，并将除息应收、实际到账和再投资分别入账。保留逐笔开盘预算与费用，便于复核收盘价扰动不会改变当天成交。
