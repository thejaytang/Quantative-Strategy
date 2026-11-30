# REVIEW（Codex 自审）— 997_application_of_black_litterman_bayesian

- 审查人：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）自审
- 说明：此次入库前审查为作者（Codex）自审，不是独立第三方审查。本审查会话未参与这份策略的编写。
- 审查时间：2026-11-28 22:13:55 CET（Europe/Oslo）
- 结论：PASS
- 复跑：复用编排器提供的官方日志。本会话未重新运行策略。命令为 `cd /workspace/codex_runs/quant_burn/review_runs/997_application_of_black_litterman_bayesian_self && /workspace/investment-system/strategies/.venv/bin/python strategy.py`。2026-11-28 20:44:09 CET（Europe/Oslo）开始，耗时 10 秒，退出码 0。日志为 `/workspace/codex_runs/quant_burn/review_runs/997_application_of_black_litterman_bayesian_self/codex_rerun_logs/rerun_20261128_204438.log`，实算 SHA-256 为 `5c0048d2a77176929726dbed8525da61f59cca27e3866f1e78d08523c912914b`，与 `backtest_results.md:8` 一致。`backtest_results.md:5–7` 的命令和日志路径指向原目录，开始时间、耗时和退出码一致。审查副本中的 `logs/run_20261128_204409.log` 与复用日志逐字节相同。

## 数字核对

`backtest_results.md:15–32` 的日志正文与复用日志逐字节相同。结果页单列的全期 `n_trades` 为 964，与 `full` 及 `RESULTS_JSON` 一致。样本内、样本外和全期分别有 236、156 和 392 笔配对股票腿模拟成交。`strategy.py:362–378` 按非零成交额计数，`strategy.py:462–467` 要求两个分段均有股票腿成交。计数单位是单资产成交，含调仓及平仓。

```
LOOK_AHEAD_PREFIX_CHECK: identical IS weights and fills with OOS removed
PARAM_COMBOS_TRIED: 5
PAIR_LEG_FILLS: {"is": 236, "oos": 156, "full": 392}
is: {"cagr": 0.07141791388569474, "ann_vol": 0.19227721866724728, "sharpe": 0.4548269188318315, "sharpe_excess": 0.4337578106542743, "max_drawdown": -0.5050574015714668, "total_return": 1.1339846143466707, "turnover": 17.892160338853397, "n_trades": 592}
SPY is: {"cagr": 0.07277575390898816, "ann_vol": 0.20058678711215766, "sharpe": 0.45045996390657705, "sharpe_excess": 0.4303022919119531, "max_drawdown": -0.5191632505697792, "total_return": 1.1638903047071625, "turnover": 1.2262775623742583, "n_trades": 45}
oos: {"cagr": 0.1680365267097741, "ann_vol": 0.18826902401596907, "sharpe": 0.9195211820091339, "sharpe_excess": 0.7850887498209385, "max_drawdown": -0.321818836491942, "total_return": 1.9588587444721872, "turnover": 8.687401970925318, "n_trades": 372}
SPY oos: {"cagr": 0.17233297442023066, "ann_vol": 0.19774146893350433, "sharpe": 0.9034230140400658, "sharpe_excess": 0.7754392555752606, "max_drawdown": -0.33699015195380044, "total_return": 2.0357137459041117, "turnover": 0.1064634464809057, "n_trades": 28}
full: {"cagr": 0.10797686779321025, "ann_vol": 0.19072689123849312, "sharpe": 0.6330657300311034, "sharpe_excess": 0.5680985756656171, "max_drawdown": -0.5050574015714668, "total_return": 5.314159036728732, "turnover": 26.579562309778716, "n_trades": 964}
SPY full: {"cagr": 0.11041838348676891, "ann_vol": 0.19948243425328874, "sharpe": 0.6249451630058536, "sharpe_excess": 0.5628693655902435, "max_drawdown": -0.5191632505697792, "total_return": 5.568951542628132, "turnover": 1.3327410088551643, "n_trades": 73}
```

样本内、样本外及全期的策略 CAGR 均低于同期 SPY，年化波动率较低、最大回撤较小。样本外及全期的超额 Sharpe 略高于 SPY。基准将全部组合价值作为 SPY 的目标敞口，策略的初始目标预算为 97%。现有比较难以区分配对配置与较低市场敞口分别贡献了多少（`config.yaml:35–36`、`strategy.py:238–243`、`strategy.py:456–476`）。

## 主要问题

1. **高｜固定存续股票池削弱回测代表性。** `config.yaml:3–14` 硬编码九组股票和两只 ETF。`strategy.py:410–424` 从首日起对同一名单构造候选，`strategy.py:143–149` 要求每个标的在快照的每一行均有有效开盘价和收盘价。名单为事后选定（`README.md:54`），缺少按历史时点构造的入池规则及退市、暂停交易的处理。影响大小无法从本次日志量化。
2. **中｜样本外为回顾性时间切分。** 正式样本从 2008-01-02 至 2025-12-31，样本内截至 2018-12-31，样本外自 2019-01-02 开始。参数变体只接收截断的样本内行情，默认参数固定，正式运行连续保留仓位和信号状态。论文在样本外区间内公开，缺少样本外起点前锁定这份股票池与规格的记录，时间切分本身无法排除研究设计受事后信息影响（`config.yaml:16–20`、`strategy.py:425–452`、`strategy.py:462–463`、`README.md:49`、`README.md:55`）。[论文提交日期](https://arxiv.org/abs/2406.06706)
3. **中｜除息日记入的现金早于实际到账。** `strategy.py:368–372` 按隔夜持仓确认分配，随后把应收或应付直接并入现金，影响后续开盘的购买力或资金占用。SPY 基准也在除息后下一交易日尝试再投资（`strategy.py:456–461`）。分拆、换股得到的新证券没有单独记账。`README.md:56` 已披露这些局限。[State Street 分配日期说明](https://www.ssga.com/us/en/individual/resources/documents/etf-dividend-distributions)
4. **中｜普通 ADF 的 p 值仅宜作筛选。** 带截距的收益回归使窗口内残差累计值在窗口末端回到约零，末端 OU 分数依赖估计的均衡水平和稳态方差。代码直接对累积残差使用 `adfuller` 的普通 p 值，未按拟合残差和行业内筛选多个配对的程序校准，阈值不足以证明稳定协整（`strategy.py:167–177`、`strategy.py:180–222`、`README.md:58`）。[论文第 3 节](https://arxiv.org/html/2406.06706v1#S3)
5. **中｜开盘成交模型会产生配对腿偏离。** 小额过滤逐资产进行，现金不足时仅按比例缩减买入。因此实际成交后可能偏离目标对冲比例，单腿也可能因门槛未成交。源码按可分割股数和开盘价一次撮合。固定费用已扣除，借券可得性、保证金、市场冲击和成交量限制为已披露的简化（`strategy.py:314–336`、`README.md:29`、`README.md:57`）。
6. **低｜论文与实现口径有可定位的差异。** 论文从 SPY 行业持仓中选 45 只股票、校准选对频率，并在优化中约束交易成本。本实现使用固定的 36 只股票、保留持续入选配对的信号状态、用方向和名义敞口约束优化，在模拟成交时扣费。README 已列出这些主要差异。另有离散化差异，论文观点公式采用 `κΔt`，实现以 `1−φ` 给出一步条件变化量，其中 `φ` 是 AR(1) 持续系数（`README.md:9–13`、`README.md:59`、`strategy.py:175–177`、`strategy.py:246–283`、`strategy.py:293–310`）。[论文全文第 3–5 节](https://arxiv.org/html/2406.06706v1)

## 数据与滞后

- 唯一行情来源为免费公开的 Yahoo Finance 日线与公司行动，缺少缓存时通过 `yfinance` 请求。自定义会话仅许可对两个 Yahoo Finance chart 路径发起 GET，并禁用重定向。标的仅为配置中的美国股票、SPY 和 BIL；源码无 CRSP、WRDS、PERMNO、加密资产取数、付费接口、券商接口或委托下单路径（`strategy.py:49–116`、`strategy.py:410–424`、`config.yaml:3–14`）。本会话只读取缓存，缓存抓取时间与官方日志第 1 行一致。[yfinance 下载文档](https://ranaroussi.github.io/yfinance/reference/api/yfinance.download.html)
- 信号用当日收盘、上一交易日收盘与当日分配构造总收益。选对、OU 和协方差窗口截至信号日收盘。目标权重在下一交易日开盘使用，代码拒绝小于一交易日的滞后值。没有宏观、财报或成分变更信号需要额外发布时间。公司行动来自事后快照，数据没有原始公告时间或逐日版本，无法核对个别分配记录或修订当时何时可见（`strategy.py:96–116`、`strategy.py:143–156`、`strategy.py:287–310`、`strategy.py:339–365`、`config.yaml:38–39`）。
- `config.yaml:38–43` 和 `README.md:29` 披露每次买卖的 5 bps 成本、2 bps 滑点、100 bps 年化借券费及开盘净值 0.10% 的小额过滤。代码按买卖名义金额扣除合计摩擦成本，借券费按前收空头市值、实际跨越的日历天数和 365 天分摊（`strategy.py:314–335`、`strategy.py:345–355`）。BIL 仅进入超额 Sharpe，现金余额无利息收入（`strategy.py:381–391`、`strategy.py:430–431`）。

## 第二遍：滞后与幸存者偏差

- 从成交调用回溯至信号窗口。填单只取 `targets[day - lag]` 和 `market.opens[day]`；收盘估值在成交后。选对、OU 的内部 AR(1) 拟合和风险样本的最后观测均在信号日收盘，观点中的下一日变化是模型预测，执行路径中未见未来收益标签或同日收盘撮合（`strategy.py:175–204`、`strategy.py:287–310`、`strategy.py:351–376`）。
- 开收盘报价缺失时报错，未前填或后填报价。缺失分配字段按零处理，未使用 `Adj Close`。样本内前段一致性断言重用同一份事后快照和同一股票池，可检测移除样本外行后路径是否变化。快照修订、分配公告时间及到账滞后仍需时点资料（`strategy.py:109–116`、`strategy.py:143–156`、`strategy.py:368–370`、`strategy.py:449–453`）。
- 股票来自事后固定的存续名单。没有读取后来公布的历史指数成分文件，也没有可按当时信息执行的逐期入池、退市退出或名单替换规则。SPY、BIL 均早于 2007-06-01 暖机起点成立，本地快照均覆盖到 2025-12-31，样本中未见成立前报价或退市后延续使用。SPY 按 ETF 本身的报价使用，BIL 仅用于评估；全区间缺失即中止的逻辑对退市样本没有处理能力（`config.yaml:3–20`、`strategy.py:134–149`、`strategy.py:410–431`、`README.md:54`）。[SPY 基金资料](https://www.ssga.com/us/en/individual/capabilities/spdr-core-equity-etfs/spy-sp-500) · [BIL 基金资料](https://www.ssga.com/us/en/intermediary/etfs/state-street-spdr-bloomberg-1-3-month-t-bill-etf-bil)

## 成交数量检查

**通过。** `strategy.py:351–365` 先按前收计借券费，再把前一信号日的目标、隔夜持仓、可用现金和成交日开盘价传给 `opening_fill`。`strategy.py:314–335` 用开盘价标记持仓，按开盘净值求目标名义额与当前名义额的差，过滤小额成交、按现金约束缩减买入，再除以同一开盘价得到成交后股数。当天分配和当天收盘价在成交后才进入现金与估值（`strategy.py:368–376`）。同日收盘价及更晚价格均未进入该笔成交量或目标剩余量的求解。

## 参数敏感性

主要参数为配对窗口 60 日、每 27 日选对、OU 回归时间尺度区间 `[5, 27)` 日、一阶 ADF 与 0.05 阈值、开仓分数 1.3、多头／空头退出分数 0.5／0.7、协方差窗口 60 日与对角收缩 5%、观点强度及先验协方差尺度均为 1、风险厌恶 2、名义总敞口预算 0.97。执行端另有一日延迟、最小成交权重及上述费用。选对间隔还兼作 OU 筛选上限，改变它会同时改变候选资格和更新频率（`config.yaml:22–53`、`strategy.py:207–222`、`strategy.py:246–310`）。

官方日志第 4–8 行提供默认组和四个只在样本内运行的变体。CAGR 和累计换手按显示精度四舍五入，换手为成交额相对各开盘组合价值的累加倍数。

| 样本内设定 | CAGR | 累计换手 | 成交笔数 |
| --- | ---: | ---: | ---: |
| 默认 | 7.14% | 17.89 | 592 |
| 开仓分数 1.1 | 7.05% | 21.60 | 669 |
| 开仓分数 1.5 | 7.25% | 12.40 | 472 |
| 配对窗口 75 日 | 7.22% | 31.70 | 955 |
| 交易成本与滑点同时加倍 | 7.02% | 17.90 | 601 |

这些变体的样本内 CAGR 变化较小，成交强度对开仓阈值和配对窗口明显敏感。75 日仅改变配对窗口，协方差仍用 60 日。成本加倍后成交笔数也变化，符合费用改变现金、净值及后续成交门槛的路径。由于策略以 SPY 为底仓，组合总收益的局部稳定不足以判断配对收益稳定。关键的选对间隔、退出阈值、ADF、观点权重、风险厌恶、借券费和敞口预算均无独立变体。判断仅依据官方日志与代码，本会话未做附加探针、未用样本外结果选参数（`strategy.py:314–335`、`strategy.py:435–454`）。

## 建议

按已回测状态记录本次自审。后续研究优先按当时可得资料重建股票池并保留退市和停牌处理，按到账日释放分配现金，核对分拆与换股。增加同敞口的 SPY 对照组与配对腿净损益归因，并在样本内预先约定小规模敏感性检查，优先覆盖选对间隔及借券和开盘成交假设。
