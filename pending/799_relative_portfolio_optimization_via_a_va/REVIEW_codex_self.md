# REVIEW（Codex 自审）— 799_relative_portfolio_optimization_via_a_va

- 审查人：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）自审
- 说明：此次入库前审查为作者（Codex）自审，不是独立第三方审查。
- 审查时间：2026-11-27 20:06:02 CET（Europe/Oslo）
- 结论：PASS
- 复跑：复用编排器在副本上的正式复跑（已回测），本审查会话未重新运行策略。编排器记录命令为 `cd /workspace/codex_runs/quant_burn/review_runs/799_relative_portfolio_optimization_via_a_va_self && /workspace/investment-system/strategies/.venv/bin/python strategy.py`，开始于 2026-11-27 20:02:10 CET（Europe/Oslo），耗时 5 秒，退出码 0。日志 `/workspace/codex_runs/quant_burn/review_runs/799_relative_portfolio_optimization_via_a_va_self/codex_rerun_logs/rerun_20261127_200249.log` 的实测 SHA-256 为 `3e15148f143095e7c11ee3e0293849a59bc7150412892db5bf660c94d82d3205`，与 `backtest_results.md:8` 一致。结果文件的路径字段指向原目录（`backtest_results.md:5–7`），其日志原文与副本复跑日志逐字节一致。

## 数字核对

`backtest_results.md:15–34` 的日志块与复跑日志全文逐字节一致，涵盖样本内、样本外、全样本、基准、敏感性和末行 JSON。独立列出的全样本成交数也一致（`backtest_results.md:9`）。模拟按有成交的标的腿计数，样本内 153、样本外 178、合计 331，正数来自开盘目标金额与原仓位市值的差额。代码还要求两段均有成交（`strategy.py:199–207,263–264,323–324`）。下列指标行逐字摘录。

```text
PARAM_COMBOS_TRIED: 6
REALIZED_MONTHLY_SHORTFALLS: {"is": {"completed_intervals": 95, "shortfalls": 6}, "oos": {"completed_intervals": 95, "shortfalls": 10}, "full": {"completed_intervals": 191, "shortfalls": 16}}
MAX_SCENARIO_BREACH_FRACTION: 0.04741379
IS: {"cagr": 0.12816663658810978, "ann_vol": 0.14746734436463094, "sharpe": 0.8918198574577889, "sharpe_excess": 0.8875235273615625, "max_drawdown": -0.16211019479258182, "total_return": 1.6203694408505318, "turnover": 3.1292285559448083, "n_trades": 153}
OOS: {"cagr": 0.11203134532843939, "ann_vol": 0.19187064754998492, "sharpe": 0.64979991384433, "sharpe_excess": 0.5231140833527503, "max_drawdown": -0.2576381910096154, "total_return": 1.3335720377191178, "turnover": 5.365632381687929, "n_trades": 178}
FULL: {"cagr": 0.12007394623165646, "ann_vol": 0.17108332542484428, "sharpe": 0.7487440217855047, "sharpe_excess": 0.6759414547998537, "max_drawdown": -0.2576381910096155, "total_return": 5.1148208556624235, "turnover": 4.246874702458082, "n_trades": 331}
BENCHMARK (60% SPY / 40% AGG): {"is": {"cagr": 0.09731214152754863, "ann_vol": 0.08421664541104615, "sharpe": 1.1450124881130361, "sharpe_excess": 1.1364805777760658, "max_drawdown": -0.09828164058414679, "total_return": 1.0997198580417202, "turnover": 0.2951419971726324, "n_trades": 192}, "oos": {"cagr": 0.09428002426664861, "ann_vol": 0.12083397955189555, "sharpe": 0.8062932912522375, "sharpe_excess": 0.6051572759691372, "max_drawdown": -0.21605940964304293, "total_return": 1.052349937828755, "turnover": 0.2115277006574073, "n_trades": 192}, "full": {"cagr": 0.09579578765420305, "ann_vol": 0.1041253352919859, "sharpe": 0.9308793145613012, "sharpe_excess": 0.8110708705248246, "max_drawdown": -0.2160594096430435, "total_return": 3.3093599201097605, "turnover": 0.25335562781574433, "n_trades": 384}}
```

## 主要问题

1. **中｜固定 ETF 池有事后选择和存续偏差。** 配置直接采用持续存续的 SPY、QQQ、AGG，并固定 BIL 作为对照代理。材料未给出回测起点可核查的选池规则或停牌、清盘、退市替换流程。结论适用于这组固定资产。README 已披露该局限。 `config.yaml:2–5`、`strategy.py:284–295`、`README.md:33`。
2. **中｜除息日开盘提前使用分配款。** 隔夜持仓的分配在除息日开盘即按当日开盘价再投资，并计入调仓资金基数。实际付款若在随后日期，这部分资金仍为应收款。这项总回报近似已披露，可能影响调仓规模及收益。 `strategy.py:138–150,220–232`、`README.md:27,33`。[AGG 发行人公布的除息与付款日期](https://www.ishares.com/us/products/239458/ishares-us-treasury-bond-etf)。
3. **低｜分段月度越线统计漏计切分边界区间。** 代码先按样本内外筛选调仓日，再计算相邻开盘价值的相对增长。跨样本内外切分点的区间只计入全样本，分段区间数合计因此比全样本少一个。日收益指标沿用连续模拟的记录。 `strategy.py:268–274,314–330`、`codex_rerun_logs/rerun_20261127_200249.log:13`。
4. **低｜输出策略标识多了一个空格。** 配置和 `RESULTS_JSON` 的标识为 `799_ relative_portfolio_optimization_via_a_va`，目录名和结果文件标题中的标识为 `799_relative_portfolio_optimization_via_a_va`。按完整字符串关联记录时会出现两个键。 `config.yaml:1`、`strategy.py:338–347`、`backtest_results.md:1,34`。

## 数据与滞后

- 行情和公司行动仅来自免费公开的 Yahoo Finance 日线，经 yfinance 取得或从同一缓存读取。副本缓存的 UTC 时间与日志一致，字段为 SPY、QQQ、AGG、BIL 的开盘、收盘和公司行动。BIL 只参与超额收益指标。执行路径无 CRSP、WRDS、PERMNO、加密货币数据请求、付费数据 API 或券商与订单接口。 `config.yaml:2–4`、`strategy.py:85–127,218–238,247–264`、`codex_rerun_logs/rerun_20261127_200249.log:1–3`。[yfinance 官方文档](https://ranaroussi.github.io/yfinance/index.html)、[Yahoo Finance 历史行情](https://finance.yahoo.com/quote/SPY/history/)。
- 回测预热从 2008 年起，样本内为 2010–2017 年，样本外为 2018–2025 年。替代规格仅使用截至样本内截止日的行情，正式模拟带仓进入样本外并按同一规则滚动更新。代码逐日比较独立样本内运行和全样本运行的样本内前缀。该断言检查计算对后续行情的依赖，配置首次冻结时间缺少独立留痕。 `config.yaml:5–8,19–24`、`strategy.py:301–324`、`README.md:25,28–29`。
- 策略和 60% SPY／40% AGG 基准每月首个交易日开盘按同一成交模型调仓。每个买卖腿按绝对成交额扣单边 2 bp 费用及 3 bp 滑点，合计 5 bp。滑点折为现金成本。模拟采用碎股和开盘价，市场冲击与税费未计入，README 已披露。 `config.yaml:3,17–18`、`strategy.py:62–64,183–207,220–234,317`、`README.md:26–27,33,37`。
- 论文的核心是连续时间完备市场中的相对终值概率约束及多方均衡。实现将对手固定为 60/40 基准，在离散 ETF 权重网格上用已完成的历史情景最大化平均对数终值。此改编与 README 的范围和模型说明一致。 `README.md:7–11`、`strategy.py:153–180,224–232`。[论文第 2–5 节](https://arxiv.org/html/2503.20340v2)。

## 第二遍：滞后与幸存者偏差

- **信号与标签。** 设成交日为 `t`。默认取 `t-1` 收盘信号，情景终点切片最多到 `t-1`，起点还需再向前一个持有期。总回报指数逐期累积，预先构造整列也不会把以后收益放入较早的索引值。调仓在 `t` 开盘，`t` 收盘值随后才用于估值。未见同日收盘成交或未来情景标签进入求解。 `config.yaml:12,16`、`strategy.py:138–150,161–179,220–241`。
- **行情填补与可用时间。** 未见价格前向填充、后向填充或插值。缺失或非有限报价会被拒绝，下载分支检查四个标的会话索引一致。检查未对照独立交易所日历，无法检出全体同时漏掉的一行。信号无需宏观或财报发布时间。公司行动只有除息日及最终快照值，逐笔公告时点和历史修订不可追溯，付款时点近似见问题 2。 `strategy.py:67–82,85–127,138–150,161–179,284–295`、`README.md:27–28`。
- **成立、退市与指数成分。** 四只 ETF 均在预热前成立，缓存从预热首个行情日到样本末四只均有开盘与收盘记录。固定名单可以在当时按这些代码执行。当前样本采用这组存续标的，选池依据缺少当时记录，实现也没有处理 ETF 退市或替换的规则。回测直接读取 ETF 自身价格，未使用事后指数成分表，也未回填基金成立前的价格。 `config.yaml:2–8`、`strategy.py:67–82,85–120,284–295`、`README.md:33`。[SPY](https://www.ssga.com/us/en/intermediary/etfs/state-street-spdr-sp-500-etf-trust-spy)、[QQQ](https://www.invesco.com/us/en/financial-products/etfs/invesco-qqq-trust-series-1.html)、[AGG](https://www.ishares.com/us/products/239458/ishares-core-us-aggregate-bond-etf)、[BIL](https://www.ssga.com/us/en/individual/etfs/state-street-spdr-bloomberg-1-3-month-t-bill-etf-bil)。

## 成交数量检查

**PASS。** 旧仓位以昨收金额乘以 `（当日开盘价 + 当日每份除息分配）/ 昨日收盘价` 得到开盘金额。成交函数使用开盘旧仓位、现金、滞后权重和摩擦二分求解可支付的目标规模。每腿目标金额与旧仓位开盘金额之差即为带方向的成交额，若换算成股数则除以当日开盘价。目标金额、成交金额及剩余现金在使用当日收盘价之前已确定。只改变一笔有效的成交日收盘价，当日收盘估值及其后的计算可能改变，当次开盘求解的输入保持一致。此结论来自对定量路径的静态检查，分配款可用时点假设见问题 2。 `strategy.py:138–150,183–207,220–241`。

## 参数敏感性

- 主规格为 252 日回看、21 日持有情景、95% 历史情景达标、相对基准终值门槛 0.97、权重步长 1 个百分点、滞后 1 个交易日及单边费用／滑点 2／3 bp。调仓频率、固定资产池和 60/40 基准也会影响结果。 `config.yaml:2–18`、`strategy.py:153–180,224–232`。
- 正式日志共 6 套规格，替代规格均为样本内。回看窗口 210／252／294 日对应的样本内 CAGR 约 11.33%／12.82%／14.54%，Sharpe 约 0.832／0.892／0.988，说明表现对回看窗口较敏感。门槛 0.965 和 0.975 的样本内 CAGR 约 12.97% 和 12.72%，成交腿数为 119 和 166，显示相近收益可以对应明显不同的调仓。摩擦翻倍的样本内 CAGR 约 12.64%，成交腿数仍为 153。持有期、达标比例、网格步长和执行滞后未经日志中的敏感性试验。 `config.yaml:19–24`、`strategy.py:301–316`、`codex_rerun_logs/rerun_20261127_200249.log:4–11`。
- 情景重叠，达标比例受窗口和整数越线计数影响。历史情景的最大越线比例记录为 0.04741379，样本外实际月度越线为 10／95。实际统计使用开盘间区间和已扣摩擦的组合路径。样本外 CAGR 高于 60/40 基准，Sharpe 低于基准且回撤更深。本审查仅用正式日志判断脆弱性，未增跑、未调参。 `strategy.py:161–180,268–274,328–336`、`codex_rerun_logs/rerun_20261127_200249.log:13–18`。

## 建议

- 保留正式主规格和样本外记录。归档参数首次冻结及选池依据，明确固定池结果的适用范围。后续研究先规定停牌、清盘和退市处理规则，再评估选池偏差。
- 将分配款在除息日记为应收款，于实际付款日转入可用现金，单独量化该现金时点假设的影响。保留对有效成交日收盘价作扰动的回归检查，覆盖目标仓位、各腿成交额及剩余现金。
- 统一目录、配置和 JSON 的策略标识，并按区间结束日归属月度越线统计，明确跨切分边界区间的归属。
