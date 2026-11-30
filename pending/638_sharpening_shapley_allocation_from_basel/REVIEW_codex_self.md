# REVIEW（Codex 自审）— 638_sharpening_shapley_allocation_from_basel

- 审查人：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）自审
- 说明：此次入库前审查为作者（Codex）自审，不是独立第三方审查。本会话为单独的审查会话，未编写本策略副本。
- 审查时间：2026-11-27 19:00:24 CET（Europe/Oslo）
- 结论：PASS
- 复跑：复用编排器官方复跑。命令为 `cd /workspace/codex_runs/quant_burn/review_runs/638_sharpening_shapley_allocation_from_basel_self && /workspace/investment-system/strategies/.venv/bin/python strategy.py`。开始于 2026-11-27 18:56:19 CET（Europe/Oslo），耗时 1 秒，退出码 0，状态为已回测。日志为 `/workspace/codex_runs/quant_burn/review_runs/638_sharpening_shapley_allocation_from_basel_self/codex_rerun_logs/rerun_20261127_185631.log`，实算 SHA-256 为 `16b891b81847b4d3dd48766007ad13fd4b59e6a075111bbd277708a04c0d2f5e`，与 `backtest_results.md:8` 一致。本审查会话未另跑策略。

## 数字核对

`backtest_results.md:15–32` 的日志块与官方复跑日志逐字节一致。`RESULTS_JSON` 与策略及等权基准的逐期指标一致。样本内 864 笔、样本外 672 笔，合计 1536 笔，与 `backtest_results.md:9` 相符。代码按非零模拟买卖金额计数，样本内或样本外成交笔数为零时会抛错（`strategy.py:166–185`、`strategy.py:303–306`）。`backtest_results.md:5–7` 列出原归档命令和日志位置。审查副本的归档日志 `logs/run_20261127_185619.log` 与复跑日志内容相同。

```text
PARAM_COMBOS_TRIED: 6
IS: {"cagr": 0.04366279676417384, "ann_vol": 0.06860555728795227, "sharpe": 0.657289540155448, "sharpe_excess": 0.6223301915277571, "max_drawdown": -0.11767989170738469, "total_return": 0.4680715295538338, "turnover": 0.7711757161447746, "n_trades": 864}
BENCHMARK IS: {"cagr": 0.046267354510444614, "ann_vol": 0.09227781789418123, "sharpe": 0.5363243079936623, "sharpe_excess": 0.5100600655007282, "max_drawdown": -0.15032501177334068, "total_return": 0.5013165914185234, "turnover": 0.42737364603258976, "n_trades": 864}
OOS: {"cagr": 0.07157679590766586, "ann_vol": 0.0905283364649404, "sharpe": 0.80902911445078, "sharpe_excess": 0.5296727183231571, "max_drawdown": -0.21960639164771756, "total_return": 0.6206399670886971, "turnover": 0.5925122573193145, "n_trades": 672}
BENCHMARK OOS: {"cagr": 0.09084964376524085, "ann_vol": 0.11073141773843538, "sharpe": 0.8409805381500344, "sharpe_excess": 0.6125249929215641, "max_drawdown": -0.20674597808550954, "total_return": 0.8355018063160158, "turnover": 0.32206324664616676, "n_trades": 672}
FULL: {"cagr": 0.05578110103974421, "ann_vol": 0.07894106968929969, "sharpe": 0.7271784372388206, "sharpe_excess": 0.570069041136645, "max_drawdown": -0.21960639164771611, "total_return": 1.379215395340005, "turnover": 0.6930326526425853, "n_trades": 1536}
BENCHMARK FULL: {"cagr": 0.0655378810120042, "ann_vol": 0.10076176867111034, "sharpe": 0.6805604279889412, "sharpe_excess": 0.5572596015218952, "max_drawdown": -0.20674597808550965, "total_return": 1.7556693154009166, "turnover": 0.3813134315892239, "n_trades": 1536}
```

## 主要问题

1. **中｜固定资产池存在幸存者和事后选择风险。** 配置直接指定贯穿全期的标的，要求全部标的具备完整报价，没有当时的候选清单、入选记录或清盘退出规则。结果只适用于这组资产，偏差方向和幅度无法从本次记录判断。等权基准沿用同一资产池（`config.yaml:2–3`、`strategy.py:58–70`、`strategy.py:249–256`、`strategy.py:302–303`、`README.md:36`）。
2. **中｜样本外证据限于历史时间切分。** 代码将稳健性对照限制在 IS，默认持仓和收益窗口连续进入 OOS。现有材料无法确认资产池和候选策略在查阅 OOS 前已冻结。样本外相对等权基准波动较低，但年化复合收益和普通、超额 Sharpe 均较低，最大回撤更深（`README.md:25`、`README.md:32`、`strategy.py:239–243`、`strategy.py:281–307`、`codex_rerun_logs/rerun_20261127_185631.log:14–15`）。
3. **低｜共同缺失的交易日可能悄悄改变调仓日。** 校验检查工作日、边界和日期间隔，但没有与交易所日历逐日比对。如果所有标的共同漏掉月末或月初交易日，且间隔未超阈值，调仓仍会按相邻可见行推算。本次未确认该情形发生（`strategy.py:58–69`、`strategy.py:146–150`）。
4. **低｜README 中部分自查缺少可重现记录。** `README.md:34` 描述了成交日收盘扰动和历史复权比例缩放。交付脚本执行的逐日比较是单独 IS 与正式路径的 IS 一致性断言，复跑日志未列出上述两项的独立运行记录。本次通过静态读代码检查成交顺序（`strategy.py:281–301`、`strategy.py:309–310`、`codex_rerun_logs/rerun_20261127_185631.log:10`）。

论文 v3 第 2.3.4 节式（18）与代码的 Shapley 子集边际权重一致。子集使用固定等权敞口，按各自损失尾部计算历史 ES，并按概率质量计入边界日。第 2.4.1 节的负贡献处理提供了截零及比例分摊思路。README 如实说明了其后的风险份额下限与倒数配置，以及将监管风险归因改用于 ETF 月度配置的范围（`strategy.py:109–143`、`README.md:7–19`）。[论文 v3](https://arxiv.org/pdf/2511.12391v3)

## 数据与滞后

唯一行情来源是免付费订阅的公开 Yahoo Finance 日线，由 `yfinance` 下载或读取本地 gzip 快照。快照时间与日志一致，八只配置资产及 BIL 在快照各记录日的开、收盘价均为有限正数。BIL 只用于超额 Sharpe。代码未调用 CRSP、WRDS、PERMNO 数据、加密货币数据源、券商 API 或真实下单接口（`config.yaml:2–9`、`strategy.py:73–106`、`strategy.py:217–235`、`strategy.py:274–279`）。[yfinance 下载接口](https://ranaroussi.github.io/yfinance/reference/api/yfinance.download.html)

IS 从 2010-01-04 至 2018 年末，2019 年首个交易日开始 OOS，全期截至 2025-12-31。README 披露每边 3 个基点成本和 5 个基点不利滑点，代码按滑点后的价格计费，先卖后买，现金不足时同比缩减买入。模型允许碎股、现金不计息，使用复权价格隐含分配再投资，未单独模拟随交易规模变化的冲击或分配到账（`config.yaml:5–19`、`README.md:24–28`、`README.md:36`、`strategy.py:166–197`、`strategy.py:239–243`）。

## 第二遍：滞后与幸存者偏差

- **滞后。** 单独沿下载、信号表、调仓和估值路径重读。月末信号窗口截至该日收盘，正整数滞后由配置校验，默认次一交易日开盘执行。样本外首笔调仓由 2018-12-31 收盘信号触发，在 2019-01-02 开盘执行。未见使用同一收盘既生成信号又成交、前填或后填报价、使用未来标签，或引入需处理发布滞后的财报及宏观数据。代码拒绝已存在日期上的缺失报价，整日漏报风险见上（`strategy.py:52–69`、`strategy.py:146–162`、`strategy.py:202–211`、`strategy.py:274–278`）。
- **幸存者偏差。** 发行人资料显示，八只配置资产和 BIL 均在预热起点前成立，缓存均覆盖至样本末。未见所选产品在样本内退市后继续估值，也未用事后指数成分名单选股。固定名单本可在当时买入，但代码没有按当时公开信息重建名单的规则，无法证明名单在样本前确定。全期有效报价要求及对清盘产品的排除仍使结果暴露于幸存者偏差（`config.yaml:2–9`、`strategy.py:58–70`、`strategy.py:249–256`、`strategy.py:274–279`、`README.md:36`）。[SPY](https://www.ssga.com/us/en/intermediary/etfs/state-street-spdr-sp-500-etf-trust-spy) · [EFA、EEM、IEF、TLT](https://www.ishares.com/us/literature/brochure/ishares-product-list-en-us.pdf) · [GLD](https://www.ssga.com/us/en/individual/etfs/spdr-gold-shares-gld) · [DBC](https://www.invesco.com/us/en/financial-products/etfs/invesco-db-commodity-index-tracking-fund.html) · [VNQ](https://fund-docs.vanguard.com/F0986.pdf) · [BIL](https://www.ssga.com/us/en/individual/etfs/state-street-spdr-bloomberg-1-3-month-t-bill-etf-bil)

## 成交数量检查

**PASS。** 先按成交日开盘价与上一交易日收盘价的比值把已有头寸更新至开盘市值。再以“开盘组合价值 × 滞后目标权重 − 当前开盘头寸”确定买卖名义金额，并以卖出净款、现有现金和买入成本约束最终买入量。模拟以名义金额跟踪头寸，等价的份额变动也由开盘报价确定。成交日收盘价只在成交后进入估值和日收益。单独改变成交日收盘输入、保持开盘输入不变，当次成交名义额不变（`strategy.py:166–185`、`strategy.py:194–211`）。

开盘输入是复权值。yfinance 用同日复权收盘与原收盘之比取得调整因子。对相邻价格共同作用的后续公司行动因子在同一标的比值中抵消。上述判定针对快照中的总回报计价，快照未保留未复权报价或公司行动版本，无法逐笔核对复权修订。知道开盘价后仍能按该价附近足额成交也是模拟假设（`strategy.py:87–91`、`strategy.py:202–209`、`README.md:26–27`）。[yfinance 复权实现](https://github.com/ranaroussi/yfinance/blob/main/yfinance/utils.py#L461-L477)

## 参数敏感性

主要参数为 252 个交易日的窗口、97.5% ES 置信度和风险份额下限系数 0.50。执行设定为月度调仓、滞后 1 个交易日、每边成本 3 个基点和滑点 5 个基点。官方日志记录 6 组配置。下表取自复跑日志的 IS 行，数值四舍五入（`config.yaml:11–24`、`strategy.py:120–143`、`strategy.py:258–272`、`strategy.py:281–296`、`codex_rerun_logs/rerun_20261127_185631.log:4–11`）。

| IS 配置 | 年化复合收益 | Sharpe | 年化换手 |
| --- | ---: | ---: | ---: |
| 默认 | 4.37% | 0.657 | 77.12% |
| 窗口 210 日 | 4.22% | 0.636 | 83.90% |
| 窗口 294 日 | 4.60% | 0.693 | 68.85% |
| 置信度 97% | 4.38% | 0.659 | 76.38% |
| 置信度 98% | 4.35% | 0.655 | 79.24% |
| 成本与滑点均翻倍 | 4.30% | 0.648 | 77.06% |

窗口变化在已测扰动中对收益、Sharpe 和换手的影响最大，默认置信度附近的收益变化较小。经验 ES 由少数尾部日主导，极端行情变动可能改变子集风险排序。风险份额下限直接约束倒数权重，在官方对照中没有独立扰动。对资产池、调仓频率、执行滞后和参数交互也缺少敏感性证据。因此只能判断固定资产池中的局部 IS 稳定性。本会话未另加参数试验或使用 OOS 选参（`strategy.py:120–143`、`strategy.py:260–272`、`strategy.py:281–300`）。

## 建议

- 保存按历史时点可获得的候选资产、入选依据和生效日期，纳入成立、退市与清盘处理。用交易所日历核对月度调仓日及共同缺失行。
- 保留成交日收盘扰动和复权比例缩放的可重复检查，记录快照摘要。若要评估执行敏感性，预先固定检验方案，在 IS 检查风险份额下限及额外执行滞后。
