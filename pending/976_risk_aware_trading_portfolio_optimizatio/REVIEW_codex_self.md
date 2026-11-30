# REVIEW（Codex 自审）— 976_risk_aware_trading_portfolio_optimizatio

- 审查人：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）自审
- 说明：此次入库前审查为作者（Codex）自审，不是独立第三方审查。
- 审查时间：2026-11-28 16:46:40 CET（Europe/Oslo）
- 结论：PASS
- 复跑：编排器在字节副本中执行 `cd /workspace/codex_runs/quant_burn/review_runs/976_risk_aware_trading_portfolio_optimizatio_self && /workspace/investment-system/strategies/.venv/bin/python strategy.py`。开始于 2026-11-28 16:23:28 CET（Europe/Oslo），退出码 0，耗时 12 秒。复用官方日志 `/workspace/codex_runs/quant_burn/review_runs/976_risk_aware_trading_portfolio_optimizatio_self/codex_rerun_logs/rerun_20261128_162412.log`，本会话未再次运行策略。重算 SHA-256 为 `ef57c47e6b82a27119ad50d1980c38967616783d78d4495921dd0f7628e08301`，与 `backtest_results.md:8` 一致。该文件标注的是原目录下的命令和日志路径，其代码块与本次引用的日志逐字节相同。

## 数字核对

`backtest_results.md:15–30` 与官方复跑日志的全部内容逐字节相同。日志第 9–12 行的四组指标逐项等于 `RESULTS_JSON` 中的对应值。全期 719 笔等于 IS 的 444 笔加 OOS 的 275 笔，也与 `backtest_results.md:9` 一致。每个开盘买卖名义金额超过阈值的标的计一笔，并按日汇总（`strategy.py:209–216`、`strategy.py:307–308`）。OOS 仅执行月度调仓，275 笔已超过六年内每月只成交一个标的的上限，表明 OOS 也有叠加资产的模拟成交（`strategy.py:247–252`、`strategy.py:269–282`、`strategy.py:383–388`）。

```text
DATA_FETCHED_AT: 2026-11-28T15:19:13+00:00
PRICE_ADJUSTMENT: Yahoo Finance split-normalized OHLC, yfinance auto_adjust=False, explicit cash distributions
ELIGIBLE_WEIGHT_VECTORS: 2499
ROBUSTNESS (IS only)
lookback_210: {"cagr": 0.10276765410681055, "ann_vol": 0.0919500812121373, "sharpe": 1.1101001751206827, "sharpe_excess": 1.0636424360295655, "max_drawdown": -0.15890131056512435, "total_return": 1.6556194534251403, "turnover": 26.36053306576658, "n_trades": 451}
lookback_290: {"cagr": 0.09303266971044, "ann_vol": 0.09131235707058849, "sharpe": 1.020049246723913, "sharpe_excess": 0.9732009410178042, "max_drawdown": -0.20828079498822716, "total_return": 1.430626359783652, "turnover": 20.22736360455999, "n_trades": 440}
alternative_var_tail: {"cagr": 0.10497912694121125, "ann_vol": 0.09215732271601344, "sharpe": 1.1295340906421967, "sharpe_excess": 1.0831477800482123, "max_drawdown": -0.19963560162548477, "total_return": 1.7092718390383013, "turnover": 21.2516212003498, "n_trades": 448}
higher_friction: {"cagr": 0.09958451179215744, "ann_vol": 0.09235957545787553, "sharpe": 1.0742521466937287, "sharpe_excess": 1.0279228106491487, "max_drawdown": -0.20904055852507042, "total_return": 1.5800713552514516, "turnover": 14.586697624106428, "n_trades": 428}
IS: {"cagr": 0.09913087753966154, "ann_vol": 0.09363390278562718, "sharpe": 1.0564992481960853, "sharpe_excess": 1.010783337684187, "max_drawdown": -0.19563586156093749, "total_return": 1.5694638234998646, "turnover": 21.90028820845407, "n_trades": 444}
OOS: {"cagr": 0.14806241843409684, "ann_vol": 0.14019870794967534, "sharpe": 1.0552704159890949, "sharpe_excess": 0.8686567049361763, "max_drawdown": -0.19813030802056064, "total_return": 1.2847630706977116, "turnover": 11.416359704629334, "n_trades": 275}
FULL: {"cagr": 0.11721881820870528, "ann_vol": 0.11334065575679655, "sharpe": 1.03489555201483, "sharpe_excess": 0.9249591071523892, "max_drawdown": -0.19813030802056075, "total_return": 4.870616055426209, "turnover": 33.316647913083415, "n_trades": 719}
BENCHMARK SPY: {"cagr": 0.13938069305356415, "ann_vol": 0.17173639768983673, "sharpe": 0.8460769337094013, "sharpe_excess": 0.7734879285908849, "max_drawdown": -0.33689188574624074, "total_return": 7.033460911029829, "turnover": 1.2769452293439238, "n_trades": 64}
BENCHMARK SPY IS: {"cagr": 0.1331666002435492, "ann_vol": 0.14659209860527966, "sharpe": 0.9264691473759421, "sharpe_excess": 0.8973793635329694, "max_drawdown": -0.19303166434555896, "total_return": 2.4839815585893805, "turnover": 1.190513938071589, "n_trades": 40}
BENCHMARK SPY OOS: {"cagr": 0.14982445306302372, "ann_vol": 0.20704907289217234, "sharpe": 0.7782417450307824, "sharpe_excess": 0.6517992916312074, "max_drawdown": -0.33689188574624074, "total_return": 1.3058276216256597, "turnover": 0.08643129127233484, "n_trades": 24}
PARAM_COMBOS_TRIED: 5
RESULTS_JSON: {"strategy": "976_ risk_aware_trading_portfolio_optimizatio", "data_range": {"start": "2010-01-04", "end": "2025-12-31", "is_end": "2019-12-31", "oos_start": "2020-01-02"}, "is": {"cagr": 0.09913087753966154, "ann_vol": 0.09363390278562718, "sharpe": 1.0564992481960853, "sharpe_excess": 1.010783337684187, "max_drawdown": -0.19563586156093749, "total_return": 1.5694638234998646, "turnover": 21.90028820845407, "n_trades": 444}, "oos": {"cagr": 0.14806241843409684, "ann_vol": 0.14019870794967534, "sharpe": 1.0552704159890949, "sharpe_excess": 0.8686567049361763, "max_drawdown": -0.19813030802056064, "total_return": 1.2847630706977116, "turnover": 11.416359704629334, "n_trades": 275}, "full": {"cagr": 0.11721881820870528, "ann_vol": 0.11334065575679655, "sharpe": 1.03489555201483, "sharpe_excess": 0.9249591071523892, "max_drawdown": -0.19813030802056075, "total_return": 4.870616055426209, "turnover": 33.316647913083415, "n_trades": 719}, "benchmark": {"cagr": 0.13938069305356415, "ann_vol": 0.17173639768983673, "sharpe": 0.8460769337094013, "sharpe_excess": 0.7734879285908849, "max_drawdown": -0.33689188574624074, "total_return": 7.033460911029829, "turnover": 1.2769452293439238, "n_trades": 64}}
```

## 主要问题

1. **中｜固定存续基金池。** `config.yaml:2–8` 和 `strategy.py:314–325` 在全期使用同一组事后选定的基金。没有保存 2010 年当时的入池规则，也没有纳入已清算或退市的候选标的。`README.md:43–44` 已披露幸存者偏差和资产池选择偏差，历史 OOS 结论仅适用于这组资产。
2. **中｜开盘与现金到账假设。** `strategy.py:194–216` 假定各标的可同时按各自日线开盘报价成交，允许小数份额，并用同次卖出款融资。`strategy.py:234–258` 在除息 30 个自然日后把应收款转为可用现金。以 SPY 为例，发行人资料载明通常在除息次月最后一个美国营业日支付，模拟到账可能早于实际付款。若两日期之间发生调仓，成交名义金额可能受影响，本次未逐笔比对支付日。`README.md:26–28`、`README.md:47` 披露了现金和成交简化。 [State Street 的 SPY 披露文件第 8 节](https://www.ssga.com/library-content/products/fund-docs/etfs/apac/au/pds/product-disclosure-statement-au-en-spy.pdf)
3. **低｜日志字段和归档元数据。** `strategy.py:358–366` 的 `ELIGIBLE_WEIGHT_VECTORS` 计数在滚动 β 和 VaR 筛选前打印，2499 是满足权重网格与上限的候选数（`strategy.py:146–160`、`strategy.py:170–182`）。`config.yaml:1` 的策略 ID 在 `976_` 后有一处空格。`backtest_results.md:4–7` 中的审查文件名与本次交付文件名不同，运行目录也与编排器提供的复跑目录不同。日志哈希和指标均一致。

对照原论文第 3–5 节，`README.md:9–13`、`README.md:45` 所述改编与 `strategy.py:146–191` 相符。论文以银行组合截面和 RATS 粒子群评估叠加交易，其 VaR 分位秩使用衰减因子。代码实现的是滚动 ETF 等权历史情景、离散穷举、β 约束和成本调整目标。运行结果对应 README 所定义的 ETF 版本。 [论文原文第 3–5 节及式（11）、（18）](https://arxiv.org/html/2503.04662v1)

## 数据与滞后

- 历史输入仅为免费的公开 Yahoo Finance 行情和公司行动。缓存缺失时，`strategy.py:35–79` 通过 yfinance 获取公开日线，仅允许 Yahoo Finance 主站和两个查询主机。复跑使用随附 CSV，缓存首行 UTC 时间与日志第 1 行一致。`config.yaml:2–5` 仅配置六个叠加基金、SPY 底仓和 BIL 现金收益代理。源码未发现 CRSP、WRDS、PERMNO、付费 API、加密货币数据请求、券商接口或下单代码。 [yfinance 项目文档](https://ranaroussi.github.io/yfinance/)
- 月初首个行情交易日收盘生成信号，默认下一交易日开盘成交。首日 SPY 建仓为预设动作。日收益以当日收盘价加当日分配额、除以上日收盘价后减一构造。输入无财报、宏观发布或其他需设发布滞后的外部特征。日线按收盘后可用处理，现金分配按除息日及独立的模拟到账延迟处理（`config.yaml:14–18`、`strategy.py:126–143`、`strategy.py:237–282`）。
- 手续成本 2 bps、滑点 3 bps，买卖两侧分别按成交名义金额扣除。选权重时预估的摩擦按 21 个交易日摊销，开盘模拟按本次实际名义金额一次扣除。SPY 基准执行相同的开盘成本与现金规则。开盘拍卖流动性、市场冲击、部分成交、实际结算和税费未建模（`config.yaml:14–25`、`strategy.py:112–114`、`strategy.py:180–184`、`strategy.py:194–216`、`strategy.py:269–282`、`README.md:47`）。
- 正式组合从 2010-01-04 连续运行至 2025-12-31，IS 至 2019-12-31，OOS 从 2020-01-02 开始并继承期初持仓和现金。敏感性变体只接收 IS 截断数组，固定正式规格独立执行；未见根据 OOS 结果替换参数的代码。历史切分能核对样本边界，无法证明研究过程中此前从未看过 OOS 或用其选池（`config.yaml:9–13`、`strategy.py:340–349`、`strategy.py:368–402`、官方日志第 16 行）。

## 第二遍：滞后与幸存者偏差

- 第二遍沿实际执行顺序，先取 `pending.pop(i, None)`，用第 `i` 日开盘价成交，再读取该日收盘价估值。窗口右端为 `i + 1`（不含），所见最后一行是信号日 `i`。估计器只消费该窗口内已实现的收益，无未来收益标签。目标写入 `pending[i + lag]`，且校验 `lag >= 1`，因此收盘信号不会在同一收盘或同日开盘成交（`strategy.py:163–184`、`strategy.py:246–282`、`strategy.py:328–336`）。
- 开盘和收盘报价直接读取，价格或必要公司行动字段缺失即报错。策略代码未前填、回填或跨期插值。`Capital Gains` 的补零仅用于缺少该字段的标的列。`Adj Close` 未进入信号或开盘估值。除息日应收款在开盘成交后才记入，并按延迟释放。历史快照缺少逐条首发时间，无法排除供应商事后更正，或个别分配记录晚于回测所假定的可见时间（`strategy.py:63–79`、`strategy.py:89–101`、`strategy.py:126–143`、`strategy.py:240–259`、`README.md:48`）。
- 缓存中的八个标的均有 2008-01-02 至 2025-12-31 首尾行情，发行人公布的成立或上市日期均早于首条缓存行情。样本中未见基金成立前用价格回填，也未见固定池成员退出。代码直接使用基金自身日线收益，没有以今天的指数成分回算历史收益。若有基金后来退市或缺报价，完整性检查会报错；没有随时间更新的入池、退出或清算规则。资产当时已存在，名单的事前可得性仍缺证据（`config.yaml:2–13`、`strategy.py:38–40`、`strategy.py:79–100`、`strategy.py:129–143`、`strategy.py:314–325`、`README.md:44`）。 [SPY](https://www.ssga.com/us/en/intermediary/etfs/state-street-spdr-sp-500-etf-trust-spy) · [BIL](https://www.ssga.com/us/en/intermediary/etfs/state-street-spdr-bloomberg-1-3-month-t-bill-etf-bil) · [GLD](https://www.ssga.com/us/en/institutional/etfs/spdr-gold-shares-gld) · [EFA、IEF、TLT](https://www.ishares.com/us/literature/brochure/ishares-product-list-en-us.pdf) · [DBC](https://www.invesco.com/us/en/financial-products/etfs/invesco-db-commodity-index-tracking-fund.html) · [VNQ](https://institutional.vanguard.com/assets/corp/fund_communications/pdf_publish/us-products/fact-sheet/F0986.pdf)

## 成交数量检查

**PASS。** `strategy.py:241–252` 把到期可用现金、旧仓、先前目标和当日 `opens` 交给 `fill_at_open`。`strategy.py:194–216` 以开盘价给旧仓计值，在扣除买卖两侧摩擦的现金约束下求出目标名义金额和剩余现金，再除以同一开盘价得到新份额，成交数量为新旧份额之差。首日建仓走同一路径。回测循环在该次成交完成后才用当日 `closes` 估值，这些收盘价只会影响后续调仓目标（`strategy.py:246–282`）。因此份额、成交名义金额及余款均无成交日收盘价或更晚价格依赖。

## 参数敏感性

- 正式规格为 250 个交易日回看、1% VaR 尾概率、5 个百分点网格、叠加总上限 40% 和单标的上限 20%。相对 SPY 参考底仓的 β 变化限额为 SPY 因子 0.50、IEF 因子 0.65。其他主要设定为每月一次信号、延迟 1 个交易日、2 bps 手续成本和 3 bps 滑点、21 个交易日的成本摊销及 30 个自然日的派息到账假设（`config.yaml:6–8`、`config.yaml:14–30`、`strategy.py:163–191`、`strategy.py:269–282`）。
- 官方日志第 5–9 行显示，正式 IS 的 CAGR 为 9.91%，最大回撤为 −19.56%。窗口缩到 210 日时为 10.28% 和 −15.89%，扩到 290 日时为 9.30% 和 −20.83%。尾概率改为 2% 时为 10.50% 和 −19.96%。摩擦升至 10 bps 手续成本和 15 bps 滑点时为 9.96% 和 −20.90%，累计双边换手从组合价值的 21.90 倍降至 14.59 倍。摩擦也进入选权重目标，因此压力规格同时改变了组合路径。
- `ceil(250 × 1%)` 对应第 3 差情景，2% 对应第 5 差情景。少数观测跨过分位点或挪出窗口，就可能改变候选是否满足 VaR 上限，回撤差异显示规格有实际敏感性。日志仅含这些 IS 对照，未覆盖权重上限、β 限额、调仓日、执行滞后或资产池变化。审查沿用正式参数，未追加探测或用 OOS 选参（`strategy.py:175–191`、`strategy.py:340–349`、`strategy.py:368–384`、官方日志第 5–9、15 行）。

## 建议

1. 保留已回测的正式规格。下一次评估前冻结事前可执行的基金入池条件，记录历史上市、退出、清算和成分来源，用当时版本的公开数据重建资产池，并保留独立前瞻样本。
2. 用发行人付款日核对模拟入账日及其附近的调仓，记录日线和分配数据的首次可得时间。对成本压力另行区分目标随费率变化的效果和固定目标上的成交成本变化。
3. 归档时统一策略 ID、审查文件名和运行目录的记载，并把向量计数字段注明为 β 与 VaR 筛选前的候选数。
