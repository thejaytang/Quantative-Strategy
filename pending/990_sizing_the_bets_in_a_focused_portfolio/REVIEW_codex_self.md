# REVIEW（Codex 自审）— 990_sizing_the_bets_in_a_focused_portfolio

- 审查人：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）自审
- 说明：此次入库前审查为作者（Codex）自审，不是独立第三方审查。策略由另一 Codex 会话编写。
- 审查时间：2026-11-28 19:11:16 CET（Europe/Oslo）
- 结论：PASS
- 复跑：`cd /workspace/codex_runs/quant_burn/review_runs/990_sizing_the_bets_in_a_focused_portfolio_self && /workspace/investment-system/strategies/.venv/bin/python strategy.py`。编排器报告开始于 2026-11-28 17:16:42 CET（Europe/Oslo），耗时 2 秒，退出码 0，状态为已回测。日志路径为 `/workspace/codex_runs/quant_burn/review_runs/990_sizing_the_bets_in_a_focused_portfolio_self/codex_rerun_logs/rerun_20261128_171720.log`，实算 SHA-256 为 `f9e983b1575410c9750edf282a8533a07509b1e78c2e0679f156f48f8ab845f6`。与 `backtest_results.md:8` 登记的哈希和正文日志一致。本会话复用正式日志，未再次运行策略。

## 数字核对

整个日志与 `backtest_results.md:15` 起的代码块以及审查副本中的 `logs/run_20261128_171642.log` 逐字节一致。`backtest_results.md:5` 和 `backtest_results.md:7` 登记的是原目录命令和日志路径，审查使用上列副本路径。以下逐字摘录正式日志第 12 至 17 行，六组指标也与第 18 行 `RESULTS_JSON` 相符。

```text
STRATEGY IS {"cagr": 0.18183211237055708, "ann_vol": 0.16835936645178723, "sharpe": 1.0768557861446937, "sharpe_excess": 1.0450467754506199, "max_drawdown": -0.25236964623191027, "total_return": 2.7957238733935386, "turnover": 1.2580739681156494, "n_trades": 140}
BENCHMARK SPY IS {"cagr": 0.14522483078868564, "ann_vol": 0.1279122401535209, "sharpe": 1.124433500759608, "sharpe_excess": 1.082725575696527, "max_drawdown": -0.19351847234803554, "total_return": 1.9525092898796328, "turnover": 0.12512338556076133, "n_trades": 1}
STRATEGY OOS {"cagr": 0.19212633317804273, "ann_vol": 0.22531864267831436, "sharpe": 0.8928011459247265, "sharpe_excess": 0.776544603751443, "max_drawdown": -0.2814819598653886, "total_return": 1.8623466135888287, "turnover": 1.4694871659335627, "n_trades": 115}
BENCHMARK SPY OOS {"cagr": 0.15035271956882257, "ann_vol": 0.20744531436948355, "sharpe": 0.7793599405271038, "sharpe_excess": 0.6531625108342868, "max_drawdown": -0.3372273754869104, "total_return": 1.312174299125274, "turnover": 0.0, "n_trades": 0}
STRATEGY FULL {"cagr": 0.18623132141064347, "ann_vol": 0.19478203996241036, "sharpe": 0.9744713952941737, "sharpe_excess": 0.9011763164574679, "max_drawdown": -0.28148195986538815, "total_return": 9.86467737512633, "turnover": 1.3486453039990058, "n_trades": 255}
BENCHMARK SPY FULL {"cagr": 0.1474188602783637, "ann_vol": 0.16667154402663628, "sharpe": 0.9088179667311433, "sharpe_excess": 0.8232848277037207, "max_drawdown": -0.3372273754869104, "total_return": 5.82671609798828, "turnover": 0.07151938970120789, "n_trades": 1}
```

IS 140 笔与 OOS 115 笔合计 255 笔，与 `backtest_results.md:9` 一致。策略确有模拟买卖，按调仓日各标的名义金额变动计数，带数值容差。SPY 的一笔首日建仓单独统计。 `strategy.py:236`、`strategy.py:392`、`strategy.py:396`。

## 主要问题

1. **高｜事后固定股票池。** 八只股票均存续至数据截面。代码直接读取名单，只接受各标的覆盖样本的完整面板。未纳入同期可选但后来退市的公司，也没有留存样本开始前锁定名单的记录。绩效只适用于这个事后选定的组合。SPY 与策略的行业、集中度和现金暴露均不同，基准差额无法单独归因于 Kelly 定仓。 `config.yaml:2`、`strategy.py:56`、`strategy.py:304`、`README.md:50`。
2. **中｜除息即再投，早于现金到账。** 模型假定原持仓的应收分派已在除息日开盘全额、无成本再投，再用放大后的开盘持仓市值求解调仓。缓存中 JPM 的除息日与计划调仓日有重合，例如 2017-07-03。该笔分派于 2017-05-16 宣布、2017-07-31 支付。若当时持有 JPM，模型会在付款前把这笔分派计入开盘可调仓资产。未估算该假设对业绩的影响。 `strategy.py:118`、`strategy.py:129`、`strategy.py:218`、`README.md:55`。[JPMorgan Chase 分派公告](https://www.jpmorganchase.com/ir/news/2017/common-stock-dividend-051617)
3. **中｜历史行情缺少逐时版本和独立日历对账。** 面板检查覆盖两端日期并拒绝单列缺失值。若某个交易日整行缺失，检查未必发现，滚动窗口和季度执行日可能随之偏移。Yahoo 的历史价格和公司行动也可能事后修订。 `strategy.py:50`、`strategy.py:52`、`strategy.py:56`、`strategy.py:190`、`README.md:54`。
4. **低｜输出标识多了一个空格。** `RESULTS_JSON` 的策略名直接取自配置，`990_` 后带空格，与目录和结果标题不同。按完整标识匹配的工具可能漏关联。 `config.yaml:1`、`strategy.py:408`、`backtest_results.md:1`、`backtest_results.md:32`。

论文用基本面估值情景及其概率决定仓位，式 (14) 约束各公司最不利的概率加权损失。本实现用同期滚动历史总回报和单股归零压力情景求解 Kelly，并合并历史负收益来近似损失系数。代码与 README 所披露的改编相符，模型损失预算无法保证实际回撤或亏损概率。 `strategy.py:133`、`strategy.py:145`、`strategy.py:155`、`README.md:9`、`README.md:13`、`README.md:53`。[论文第 3 节与第 5 节](https://arxiv.org/html/2402.15588v1)

## 数据与滞后

- 唯一行情入口是 yfinance 的免费公开 Yahoo Finance 日线。已有缓存时直接读取，缓存首行抓取时间与日志相符。配置包含八只美国股票、基准 SPY 和超额收益代理 BIL。策略路径未发现 CRSP、WRDS、PERMNO、付费接口、加密货币抓取、券商接口或下单代码。 `config.yaml:2`、`strategy.py:62`、`strategy.py:69`、`strategy.py:81`、`strategy.py:109`、`strategy.py:240`。[Yahoo Finance 公开历史行情](https://finance.yahoo.com/quote/AAPL/history/)
- 只使用尾随价格及公司行动。季度信号截止前一交易日收盘，默认下一交易日开盘执行。没有财报、宏观或成分公告因子需要附加公布滞后。分派采用除息日、未核对逐笔公告和支付时间，执行假设见主要问题第 2 项。BIL 当日回报只进入事后超额夏普，闲置现金按零息处理。 `strategy.py:115`、`strategy.py:195`、`strategy.py:206`、`strategy.py:267`、`strategy.py:294`、`strategy.py:383`、`README.md:34`。
- 单边手续费 5 bps、滑点 5 bps，按买卖变动名义额的绝对值合计扣除，滑点以现金摩擦计入。SPY 首日开盘使用相同费率建仓。README 披露了零碎份额、开盘足额成交和资金净额结算等假设，以及容量、冲击和税费限制。 `config.yaml:16`、`strategy.py:222`、`strategy.py:233`、`strategy.py:241`、`strategy.py:396`、`README.md:27`、`README.md:55`。
- IS 为 2012-01-03 至 2019-12-31，OOS 为 2020-01-02 至 2025-12-31。替代参数只运行于截断的 IS，完整路径直接使用配置默认值，并核对 IS 的调仓日期、权重与日度记录。OOS 延续此前的持仓与现金，以当时可用的滚动历史更新权重。代码中没有用 OOS 指标选择参数的路径。名单及分段为回顾性设定。 `config.yaml:5`、`strategy.py:285`、`strategy.py:369`、`strategy.py:374`、`strategy.py:383`、`strategy.py:387`、`README.md:26`、`README.md:51`。

## 第二遍：滞后与幸存者偏差

- **滞后。** 按数据读取、总回报、情景窗口、撮合、估值的顺序复查。所有 63 日历史收益的终点均不晚于信号日。现金分派因子正向累乘，开盘因子使用当日开盘及截至当日的分派，未读当日收盘或未来分派；统一拆分尺度在收益比率和成交名义额中抵消。未见报价前填、后填或插值，亦未见未来标签或同日收盘信号按同日收盘成交。快照仍无法证明每条公司行动在历史时点的发布版本，分派到账再投资滞后未模拟。 `strategy.py:56`、`strategy.py:115`、`strategy.py:129`、`strategy.py:200`、`strategy.py:206`、`strategy.py:251`、`README.md:35`。
- **幸存者偏差。** 固定名单没有可按历史时点重建的选股规则，完整面板要求也没有退市或换码处理。未发现从今日指数成分反推历史持仓的代码。SPY 直接用基金历史价格作基准，BIL 只作评价代理，两只 ETF 在预热前已成立，缓存覆盖样本期，未见上市前回填或样本内退市。结论仍受个股存续和事后选池影响。 `config.yaml:2`、`config.yaml:5`、`strategy.py:56`、`strategy.py:304`、`strategy.py:383`、`strategy.py:395`。[SPY 基金资料](https://www.ssga.com/us/en/intermediary/etfs/state-street-spdr-sp-500-etf-trust-spy) · [BIL 基金资料](https://www.ssga.com/us/en/intermediary/etfs/state-street-spdr-bloomberg-1-3-month-t-bill-etf-bil)

## 成交数量检查

**PASS。** 执行函数只接收原有份额、现金、成交日开盘价、已滞后的目标权重及费率。它用开盘价计算原持仓市值和开盘净值，解出扣除摩擦后的净值，用目标名义金额减原市值求成交名义额，再以目标名义金额除以同一开盘价得到目标份额。交易后的剩余现金也在这一步求出。成交日收盘价只在调仓返回后用于估值和计算收益。数量、成交名义额及剩余资金均不依赖成交日收盘价或更晚的价格。 `strategy.py:217`、`strategy.py:224`、`strategy.py:229`、`strategy.py:232`、`strategy.py:237`、`strategy.py:252`、`strategy.py:255`。

## 参数敏感性

- 主要设定为 756 个交易日滚动窗口、63 个交易日情景期限、单股归零情景概率 1%、单股目标上限 30%、默认损失预算概率 5% 与严重度 50% 的乘积、季度调仓、一个交易日信号滞后，以及手续费和滑点各 5 bps。股票池本身也会影响结果。 `config.yaml:2`、`config.yaml:9`、`config.yaml:15`、`strategy.py:135`、`strategy.py:152`、`strategy.py:191`。
- 正式日志共 5 组 IS 设定。默认 CAGR 为 18.1832%。损失预算概率改为 4% 或 6% 时分别为 18.1667% 和 18.1345%，关闭该约束时为 18.1345%。6% 与关闭约束的汇总指标几乎相同，各组最大回撤约为 −25.24%。手续费和滑点各升至 15 bps 时，CAGR 降至 17.8861%，夏普由 1.0769 降至 1.0621。以上百分比和夏普由日志四舍五入。 `codex_rerun_logs/rerun_20261128_171720.log:4`、`codex_rerun_logs/rerun_20261128_171720.log:9`。
- 已测预算附近和固定摩擦上调的 IS 变化有限，近似持平的汇总指标不足以判断逐季约束是否生效。窗口、期限、单股压力概率、权重上限、调仓频率和股票池都未做变动测试。重叠区间共享大部分日收益，压力概率又由研究者预设，权重对情景及名单变化的脆弱性仍有待量化。本次未加跑试验，也未用 OOS 结果选参。 `strategy.py:133`、`strategy.py:206`、`strategy.py:343`、`strategy.py:374`、`README.md:52`。

## 建议

- 将现有结果用于固定样本的定仓研究。若要衡量定仓方法的贡献，保存样本起点可取得的名单与时间戳，按当时可得资料处理退市和换码，并增加同一股票池、同一执行口径的等权对照。
- 将除息应收与支付日可用现金分别记账，按公开公告时间和独立交易日历核对行情及公司行动。保留开盘定仓规则，并统一配置、日志和文档的策略标识。
- 若开展后续敏感性研究，预先选定少量窗口、情景期限和压力概率的变体，只在 IS 比较并锁定设定后再评估后续时段。
