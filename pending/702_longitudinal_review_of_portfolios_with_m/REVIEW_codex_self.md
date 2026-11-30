# REVIEW（Codex 自审）— 702_longitudinal_review_of_portfolios_with_m

- 审查人：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）自审
- 说明：此次入库前审查为作者（Codex）自审，不是独立第三方审查。本审查会话未编写策略副本。
- 审查时间：2026-11-27 19:20:44 CET（Europe/Oslo）
- 结论：PASS
- 复跑：沿用编排器提供的官方复跑。命令为 `cd /workspace/codex_runs/quant_burn/review_runs/702_longitudinal_review_of_portfolios_with_m_self && /workspace/investment-system/strategies/.venv/bin/python strategy.py`。开始于 2026-11-27 19:15:54 CET（Europe/Oslo），耗时 2 秒，退出码 0，状态为已回测。本会话未再次执行策略。
- 日志路径：`/workspace/codex_runs/quant_burn/review_runs/702_longitudinal_review_of_portfolios_with_m_self/codex_rerun_logs/rerun_20261127_191633.log`。实算 SHA-256 为 `3cfe4d9f3420f5a5267ab12ffcf1aa5e3a380a92b7352526017cdaf3d1c9109d`，与 `backtest_results.md:8` 一致。结果文件所附日志与复跑日志逐字节一致。

## 数字核对

逐项核对样本内、样本外、全期、等权基准、样本内敏感性和末行 JSON。样本内 138 笔与样本外 98 笔相加为 236 笔，与 `backtest_results.md:9` 一致。日志记载 108 个有成交的调仓日，首次成交为 2015-01-05。成交笔数按发生买卖的标的计，包含初次建仓。程序要求两个样本段均有模拟成交（`strategy.py:182–184`、`strategy.py:307–311`）。

```text
DATA_FETCHED_AT: 2026-11-27T18:14:18.126421+00:00
DATA_SHA256: 93bdb19781b5b6258057597b4d24b0c464c47531ee67e243fde4802fe05c2b89
PRICE_ADJUSTMENT: yfinance auto_adjust=False; split-normalized open and close; cash distributions reinvested at the ex-date open in total-return units
ROBUSTNESS (IS only)
  lookback=210, commission_bps=5, slippage_bps=5: {"cagr": -0.005605021498751084, "ann_vol": 0.21584741808692134, "sharpe": 0.08194934469412683, "sharpe_excess": 0.04110651392109289, "max_drawdown": -0.44173868228349433, "total_return": -0.027669326640117786, "turnover": 1.2065524679381723, "n_trades": 139}
  lookback=294, commission_bps=5, slippage_bps=5: {"cagr": 0.003247009716549787, "ann_vol": 0.2174678693768952, "sharpe": 0.12370270601553941, "sharpe_excess": 0.08315832136393186, "max_drawdown": -0.4447274501994152, "total_return": 0.016314673940223567, "turnover": 1.0426469016010904, "n_trades": 134}
  lookback=252, commission_bps=10, slippage_bps=10: {"cagr": 0.00181363279454394, "ann_vol": 0.21662709731124002, "sharpe": 0.11674349697031078, "sharpe_excess": 0.0760424454160431, "max_drawdown": -0.43861481107277145, "total_return": 0.009086604669282128, "turnover": 1.1096335164663087, "n_trades": 138}
PARAM_COMBOS_TRIED: 4
已回测 | 确有交易 | 108 rebalance dates | first fill 2015-01-05 | 待审查
IS: {"cagr": 0.0029260931354930797, "ann_vol": 0.2166071624040638, "sharpe": 0.1218557599763222, "sharpe_excess": 0.08115038971516157, "max_drawdown": -0.4377118637934687, "total_return": 0.014692806750986831, "turnover": 1.1099430665197052, "n_trades": 138}
BENCHMARK (same universe, equal weight) IS: {"cagr": 0.05743633896266931, "ann_vol": 0.2508159584247639, "sharpe": 0.3479227851852669, "sharpe_excess": 0.31276944696562486, "max_drawdown": -0.5145700433419251, "total_return": 0.32153497287742505, "turnover": 0.6212409638627492, "n_trades": 240}
OOS: {"cagr": -0.029258904995176582, "ann_vol": 0.3016763911405427, "sharpe": 0.055624795130503404, "sharpe_excess": 0.0014805946909992324, "max_drawdown": -0.5848276684386801, "total_return": -0.11178927078282541, "turnover": 0.6545320506532071, "n_trades": 98}
BENCHMARK (same universe, equal weight) OOS: {"cagr": -0.022238895110895274, "ann_vol": 0.3516080875457917, "sharpe": 0.11605831068321056, "sharpe_excess": 0.06958548902862088, "max_drawdown": -0.6224622133717627, "total_return": -0.08586876979523039, "turnover": 0.40965117080599106, "n_trades": 192}
FULL: {"cagr": -0.01150486466048295, "ann_vol": 0.25783408358776594, "sharpe": 0.08580254921886023, "sharpe_excess": 0.03864832157978704, "max_drawdown": -0.6100559210680077, "total_return": -0.09873896218428513, "turnover": 0.9075828713069415, "n_trades": 236}
BENCHMARK (same universe, equal weight) FULL: {"cagr": 0.02126139487878409, "ann_vol": 0.2997475317019013, "sharpe": 0.22225820569120153, "sharpe_excess": 0.18167303215454966, "max_drawdown": -0.6224622133717628, "total_return": 0.20805639051507407, "turnover": 0.5272218243684477, "n_trades": 432}
RESULTS_JSON: {"strategy": "702_longitudinal_review_of_portfolios_with_m", "data_range": {"start": "2015-01-02", "end": "2023-12-29"}, "is": {"cagr": 0.0029260931354930797, "ann_vol": 0.2166071624040638, "sharpe": 0.1218557599763222, "sharpe_excess": 0.08115038971516157, "max_drawdown": -0.4377118637934687, "total_return": 0.014692806750986831, "turnover": 1.1099430665197052, "n_trades": 138}, "oos": {"cagr": -0.029258904995176582, "ann_vol": 0.3016763911405427, "sharpe": 0.055624795130503404, "sharpe_excess": 0.0014805946909992324, "max_drawdown": -0.5848276684386801, "total_return": -0.11178927078282541, "turnover": 0.6545320506532071, "n_trades": 98}, "full": {"cagr": -0.01150486466048295, "ann_vol": 0.25783408358776594, "sharpe": 0.08580254921886023, "sharpe_excess": 0.03864832157978704, "max_drawdown": -0.6100559210680077, "total_return": -0.09873896218428513, "turnover": 0.9075828713069415, "n_trades": 236}, "benchmark": {"cagr": 0.02126139487878409, "ann_vol": 0.2997475317019013, "sharpe": 0.22225820569120153, "sharpe_excess": 0.18167303215454966, "max_drawdown": -0.6224622133717628, "total_return": 0.20805639051507407, "turnover": 0.5272218243684477, "n_trades": 432}}
```

## 主要问题

1. **中｜固定标的池存在事后选择与幸存者偏差。** 四只风险标的由配置直接给定，程序要求所有标的在整个预热及回测期间都有完整报价，未按各日已知的上市资格纳入当时的候选，也未处理退市退出。样本外时段只是回溯式切分，无法证明该名单在样本开始前已确定。README 已披露这一限制（`config.yaml:2–9`、`strategy.py:69–83`、`strategy.py:264–272`、`strategy.py:288–298`、`README.md:23`、`README.md:42`）。
2. **中｜开盘成交和分派再投资依赖简化假设。** 模型允许根据当日开盘价定量并以同一开盘价足额成交，使用分数股等价数量，且把除息日应计分派当作当日开盘即可再投资的经济价值。每侧按成交金额收 5 bp 佣金和 5 bp 滑点，两项合计 10 bp，并在资金预算、卖出所得和买入成本中扣除。费用已披露，日线无法检验开盘可成交量、价格冲击以及实际支付和再投资时点（`strategy.py:164–184`、`strategy.py:210–217`、`strategy.py:283–286`、`config.yaml:14–15`、`README.md:27–28`、`README.md:42`）。
3. **低｜使用手写交易日历，延长区间会遇到已知缺口。** 临时休市例外只列了 2018-12-05。若将区间延长至覆盖 2025-01-09，程序会把该日误列为应有报价的交易日，正常缺报也会触发覆盖校验报错。该日位于本次样本之外（`strategy.py:53–75`、`config.yaml:9`）。[纽交所休市公告](https://ir.theice.com/press/news-details/2024/The-New-York-Stock-Exchange-Will-Close-Markets-on-January-9-to-Honor-the-Passing-of-Former-President-Jimmy-Carter-on-National-Day-of-Mourning/default.aspx)
4. **低｜运行路径的记录口径不同。** `backtest_results.md:5–7` 列原目录的命令和日志路径，本审查按编排器提供的信息记录副本命令与日志路径。日志正文无工作目录字段，两处所列日志摘要一致。现有证据支持沿用同一份官方复跑结果。

## 数据与滞后

- 本配置的唯一外部行情入口是 `yf.download`，通过免费公开的 Yahoo Finance 获取 CIB、EC、COLO、ILF 和 BIL 的美元日线、拆分、股息及有提供时的资本利得分派。本地快照 `data_cache/yahoo_12b8237879dc12b6.csv.gz` 的时间戳和 SHA-256 与官方日志一致。未发现 CRSP、WRDS、PERMNO、加密货币抓取、付费接口、券商接口或实盘下单代码。BIL 仅在统计超额收益时使用（`config.yaml:2–3`、`strategy.py:92–125`、`strategy.py:235–246`、`strategy.py:264–291`）。[yfinance 下载文档](https://ranaroussi.github.io/yfinance/reference/api/yfinance.download.html)
- 论文按 2024-01-17 成交情况选定 Bancolombia 普通股、优先股、Ecopetrol 和 ISA，使用 Grupo Aval 日线及 ICOLCAP、TES 2024 参照，在完整区间和重叠子区间做 CAPM 与有效前沿分析。实现保留最小方差目标，改用美国上市的 ADR 和 ETF 代理、美元总收益、滚动样本协方差和仅做多全额投资约束。基准为同标的等权。主要改动与 README 一致（`README.md:5–9`、`README.md:21`、`strategy.py:139–161`、`strategy.py:187–191`、`strategy.py:303–306`）。[论文原文](https://arxiv.org/pdf/2507.15111)
- 样本内为 2015-01-02 至 2019-12-31，样本外为 2020-01-02 至 2023-12-29。默认配置一次连续模拟后按日期拆分，跨期保留仓位，样本外仍只用截至信号日的滚动历史。敏感性变体的行情截到样本内截止日，BIL 指标按各期日期对齐。论文提交于样本期结束后，切分不构成事前登记的检验（`config.yaml:5–9`、`strategy.py:225–229`、`strategy.py:235–237`、`strategy.py:254–260`、`strategy.py:294–306`、`README.md:23`）。[论文提交记录](https://arxiv.org/abs/2507.15111)

## 第二遍：滞后与幸存者偏差

- **滞后。** 单独重读数据校验、收益计算、信号排程和成交调用。信号日收盘后用截至第 `row` 行的协方差窗口，排到 `row + lag`。默认滞后一个交易日且入口强制至少一个交易日，下一交易日开盘读入待执行权重，随后才用同日收盘做估值。首个信号日为 2015-01-02，日志首笔成交在 2015-01-05。全列预先计算的日收益只引用当日价格、分派和上一交易日收盘，切片未纳入未来收益或标签。缺报价时程序报错，未用远期或前值填充价格（`strategy.py:69–89`、`strategy.py:118–125`、`strategy.py:187–191`、`strategy.py:210–229`、`strategy.py:277–279`、`config.yaml:13`）。
- **发布时点。** 无财报、宏观数据或成分披露输入。除息事件按当日开盘生效，历史快照缺逐条公告时点和修订版本，无法判定逐笔分派在开盘前的实际可得性。报价和分派若因拆分按同一比例换算，收益率和美元成交金额保持一致，模拟股数随股份单位换算（`strategy.py:85–89`、`strategy.py:118–123`、`strategy.py:164–184`、`strategy.py:187–191`、`strategy.py:210–217`、`README.md:34–35`）。
- **幸存者偏差。** COLO（当时代码 GXG）、ILF 和计量参照 BIL 全部成立于预热之前，官方快照覆盖本区间，未见用基金成立前的指数历史填充报价。GXG 在样本中更换过跟踪指数，样本结束后于 2025 年换码为 COLO，代码所读为基金本身的历史行情，未用现在的指数成分回建组合。CIB 在样本期对应 Bancolombia 存托股，样本后由 Grupo Cibest 沿用代码。后来的代码映射和完整行情无法证明四个代理在历史上会被同样选中。程序没有逐时点资格规则，也未模拟若有标的在样本中退出时如何处置（`config.yaml:2–3`、`strategy.py:69–83`、`strategy.py:194–199`、`strategy.py:264–267`、`README.md:21`、`README.md:42`）。[GXG 基金及指数沿革](https://www.sec.gov/Archives/edgar/data/1432353/000162828017002012/globalxmscicolombiaetf2017.htm) · [GXG 换码公告](https://www.sec.gov/Archives/edgar/data/1432353/000143235325000338/ck0001432353-20250523.htm) · [ILF 基金资料](https://www.ishares.com/us/products/239761/ishares-latin-america-40-etf) · [BIL 基金资料](https://www.ssga.com/us/en/individual/etfs/state-street-spdr-bloomberg-1-3-month-t-bill-etf-bil) · [CIB 发行人更替公告](https://www.sec.gov/Archives/edgar/data/2058897/000119312525121701/d915929d8k12b.htm)

## 成交数量检查

**PASS。** 成交日先按开盘价换算旧仓应计分派，随后把旧仓、现金、当日开盘价、上一交易日排定的权重和费率传入成交函数（`strategy.py:210–217`、`strategy.py:225–229`）。函数用开盘价乘旧仓数量计算旧仓名义额，求解含双边买卖费用的可投资预算，再以目标名义额减开盘旧仓名义额计算买卖金额。费用后的剩余现金和新股数也由这些金额及开盘价求得（`strategy.py:164–184`）。成交日收盘价只在成交返回之后用于当日日末估值及该日可能形成的后续信号，未进入当天成交股数、名义额或目标差额的计算（`strategy.py:221–229`）。

## 参数敏感性

- 主参数为四个风险标的、252 个交易日的样本协方差窗口、月首收盘出信号、滞后一日开盘成交、仅做多且权重和为 1、每侧 5 bp 佣金及 5 bp 滑点。没有低于 100% 的单一标的上限或协方差收缩。官方日志的 4 个组合包含默认参数和 3 个仅样本内变体。调仓频率、滞后、标的池及其集中风险没有变体结果（`config.yaml:2–19`、`strategy.py:139–155`、`strategy.py:274–301`）。
- 按日志，样本内窗口 210、252、294 日的年化复合收益分别约为 −0.56%、+0.29%、+0.32%，年化波动位于 21.58% 至 21.75%。窗口变化使收益跨过零，波动对这三个窗口的反应较小。252 日窗口下佣金和滑点各加倍，样本内年化复合收益由约 +0.29% 降至 +0.18%，费用余量较小。
- 默认配置的样本外年化波动约为 30.17%，等权约为 35.16%。样本外年化复合收益分别约为 −2.93% 和 −2.22%，策略相对 BIL 的超额夏普约为 0.00148。官方结果支持该代理组合在样本外的波动较低，收益和风险调整表现仍弱。敏感性判断沿用日志中的样本内变体，样本外只报告既定默认配置和等权基准。本会话未做补跑或参数重选。

## 建议

- 将结果作为固定美元代理组合的历史研究归档。若要评估历史上能否按同一规则选出组合，应预先规定资格并保存逐时点标的清单、历史代码、公司行动公告及上市和退出记录。
- 若延长样本，使用包含临时休市的交易所日历。若扩展成交成本研究，在预先锁定的样本内区段检验开盘流动性和费用假设，保留官方配置与日志作为对照。
