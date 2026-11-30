# REVIEW（Codex 自审）— 567_unified_approach_to_portfolio_optimizati

- 审查人：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）自审
- 说明：此次入库前审查为作者（Codex）自审，不是独立第三方审查。
- 审查时间：2026-11-27 11:11:50 CET (+0100)（Europe/Oslo）
- 结论：FAIL
- 复跑：编排器在副本中执行 `cd /workspace/codex_runs/quant_burn/review_runs/567_unified_approach_to_portfolio_optimizati_self && /workspace/investment-system/strategies/.venv/bin/python strategy.py`，2026-11-27 11:08:51 CET（Europe/Oslo）开始，耗时 5 秒，退出码 0。日志路径为 `/workspace/codex_runs/quant_burn/review_runs/567_unified_approach_to_portfolio_optimizati_self/codex_rerun_logs/rerun_20261127_110901.log`，SHA-256 为 `f5a5b17d3a2cb825becd75e5800c00b363bcac7189c98602586deed310cf2175`。本会话复用该日志，未再次运行策略。日志与 `backtest_results.md` 的日志块逐字一致，摘要交易计数一致。

## 数字核对

逐字节比较了复跑日志全体、`backtest_results.md:15–31` 的日志块和副本中的 `logs/run_20261127_110851.log`。复跑日志的 SHA-256 与给定值及 `backtest_results.md:8` 一致，末行 `RESULTS_JSON` 中策略和基准的各期数值与对应分期行一致。策略样本内 216 笔、样本外 265 笔，合计 481 笔，与 `backtest_results.md:9` 一致。`strategy.py:263–265` 按超过数值阈值的标的级成交额变化计数，确认回测实际生成了模拟调仓。以下为复跑日志原文（第 3–16 行）。

```text
ROBUSTNESS (IS ONLY)
IS lookback_sessions=441: {"cagr": 0.08886566344909075, "ann_vol": 0.18567254256383572, "sharpe": 0.5514729525703335, "sharpe_excess": 0.5485266845626872, "max_drawdown": -0.37889234042782904, "total_return": 0.9740322919424356, "turnover": 25.425768315716915, "n_trades": 242}; baseline_fallbacks=0
IS lookback_sessions=567: {"cagr": 0.04315833935501301, "ann_vol": 0.18699785077982956, "sharpe": 0.3195024533569757, "sharpe_excess": 0.31673143365620116, "max_drawdown": -0.3708748570784346, "total_return": 0.4014687531033341, "turnover": 19.814548102319996, "n_trades": 206}; baseline_fallbacks=0
IS tail_uplift=0.15: {"cagr": 0.05990332998208636, "ann_vol": 0.1840362542552449, "sharpe": 0.40820287812487527, "sharpe_excess": 0.40532921208269385, "max_drawdown": -0.380201418386808, "total_return": 0.5915828989447527, "turnover": 14.611915142987847, "n_trades": 254}; baseline_fallbacks=0
IS tail_uplift=0.35: {"cagr": 0.07210061679185387, "ann_vol": 0.19141804424977565, "sharpe": 0.4594847634876983, "sharpe_excess": 0.456689638278179, "max_drawdown": -0.3930676152990241, "total_return": 0.7439114131701763, "turnover": 21.087460395562854, "n_trades": 199}; baseline_fallbacks=0
IS cost_bps=20.0, slippage_bps=10.0: {"cagr": 0.039474782902099825, "ann_vol": 0.1866202674518992, "sharpe": 0.3008187143550808, "sharpe_excess": 0.298027479413212, "max_drawdown": -0.38668861506786656, "total_return": 0.36242153044279357, "turnover": 26.119716791601128, "n_trades": 216}; baseline_fallbacks=0
OFFICIAL_BASELINE_FALLBACKS: 0
PARAM_COMBOS_TRIED: 6
STRATEGY IS: {"cagr": 0.04630557903537946, "ann_vol": 0.18656233265138775, "sharpe": 0.3359614223802758, "sharpe_excess": 0.3331440907183899, "max_drawdown": -0.3829504565419356, "total_return": 0.43560280447618394, "turnover": 26.147942459794564, "n_trades": 216}
BENCHMARK XLE IS: {"cagr": 0.04899940748883869, "ann_vol": 0.21836532829950162, "sharpe": 0.3284305331215155, "sharpe_excess": 0.3260396031621172, "max_drawdown": -0.46745749765490885, "total_return": 0.46539470786606385, "turnover": 0.9990009990009991, "n_trades": 1}
STRATEGY OOS: {"cagr": 0.0548610776659777, "ann_vol": 0.3023837382990516, "sharpe": 0.32820075276416627, "sharpe_excess": 0.24784460412784545, "max_drawdown": -0.591837094037091, "total_return": 0.5314468200979909, "turnover": 18.71177358679978, "n_trades": 265}
BENCHMARK XLE OOS: {"cagr": 0.07292210746755612, "ann_vol": 0.3178334792286292, "sharpe": 0.38179137452164746, "sharpe_excess": 0.3053175470997722, "max_drawdown": -0.668130259813161, "total_return": 0.7536343349929007, "turnover": 0.0, "n_trades": 0}
STRATEGY FULL: {"cagr": 0.05057249316715828, "ann_vol": 0.2511817562142619, "sharpe": 0.3222808579770268, "sharpe_excess": 0.2729181040560406, "max_drawdown": -0.6525964279503857, "total_return": 1.1985493498388151, "turnover": 44.85971604659434, "n_trades": 481}
BENCHMARK XLE FULL: {"cagr": 0.06088738390125448, "ann_vol": 0.27261965026930757, "sharpe": 0.3540450143240649, "sharpe_excess": 0.30854527048717745, "max_drawdown": -0.7126275983399828, "total_return": 1.5697664740308164, "turnover": 0.9990009990009991, "n_trades": 1}
```

## 主要问题

1. **高｜成交日收盘价进入成交数量。** `strategy.py:251–267` 先用成交日收盘收益重估旧仓，再按该时点的权重和净值求解成交额、费用和剩余资金，最终将权重精确设为目标值。目标权重已经滞后，实际执行的调仓量仍依赖同一笔模拟成交的收盘价，因此不满足入库条件。
2. **中｜固定存续名单带来幸存者偏差。** `config.yaml:2–4` 与 `strategy.py:305–314` 把 XLE、XOM、CVX、COP 用于整个历史。代码没有按历史时点选入、退出或处置退市标的的规则。`README.md:28` 已披露固定存续名单及 XLE 与个股的敞口重叠。历史结果只适用于这一事后指定的组合范围。
3. **中｜样本外是历史留出，研究设计仍可能受事后选择影响。** `config.yaml:7–9` 将 2018-01-02 起标记为 OOS。`strategy.py:319–325` 仅以样本内数据运行扰动情景，`strategy.py:295–301,328–334` 将同一条正式回测路径按日期分段，持仓跨界延续。正式参数从配置读取，程序没有按 OOS 结果选参。`README.md:18` 披露留出段大部分早于论文发表，材料也未提供参数在这段历史之前锁定的记录。正式 OOS 的 CAGR 与夏普均低于 XLE，最大回撤较浅，见复跑日志第 13–14 行。基准只有 XLE 买入持有，日志未给出仅运行第一阶段均值—方差模型的对照，无法据此归因第二阶段的增益（`strategy.py:193–220,328–340`）。[论文发布日期](https://arxiv.org/abs/2512.11649)
4. **低｜调仓日历依赖行情行。** `strategy.py:98–109,223–242` 检查日期唯一性、价格有效性和超过一周的日期间隙，未用交易所日历检查整日漏行。若所有标的同时缺少月底或月初报价，程序可能移动信号日或成交日。此项是代码容错缺口。

`README.md:9–13` 与 `strategy.py:157–220` 对方法的技术描述基本一致。原文在合成发电资产情景中以 ROI 和 CVaR 偏差构建基准，用高斯核估计收益密度，再用上尾加权的密度距离与投影梯度匹配。这里采用上市能源资产的滚动日收益，第一阶段为均值—方差，第二阶段为四矩距离加上尾短缺惩罚，并使用 SLSQP。README 已说明这些改动。`README.md:19–20` 也正确描述了调仓日收益归属和费率，但未明示成交数量在当日收盘估值之后才求解。 [论文全文](https://arxiv.org/html/2512.11649v1)

## 数据与滞后

- 行情来源仅为通过 yfinance 免费访问的 Yahoo Finance 公开日线。复跑使用随副本保存的复权收盘价缓存，缓存内为 XLE、XOM、CVX、COP 和 BIL，抓取时间与日志首行一致。`strategy.py:112–125,132–143,304–314` 和 `config.yaml:2–4` 的路径无 CRSP、WRDS、PERMNO、付费 API 或加密资产抓取，也没有券商接口或真实下单代码。 [yfinance 官方文档](https://ranaroussi.github.io/yfinance/)
- 信号仅使用截至月末收盘的日收益。`strategy.py:72–74,223–242` 要求至少延迟一个行情交易日，`config.yaml:10` 设为一个交易日。没有需按发布日期另行滞后的财报或宏观因子。BIL 同期收益只用于事后计算超额夏普（`strategy.py:273–279,312–314`）。复权历史来自事后快照，缺少逐时点的供应商修订记录。
- `README.md:20` 与 `config.yaml:11–12` 披露每侧 5 bps 成本、5 bps 滑点。`strategy.py:46–52,257–267` 将两者合并为按模拟买卖成交额扣除的 10 bps 费率。滑点用固定比例表示，代码没有随流动性或订单大小变化的冲击模型。

## 第二遍：滞后与幸存者偏差

- **滞后。** 单独沿执行路径复核。以 T 表示成交日，信号窗止于此前一条行情交易日，目标在 T 收盘执行（`strategy.py:223–242`）。训练窗口内构造历史分位数与目标矩，没有使用未来收益标签（`strategy.py:179–213`）。缺价报错，`pct_change(fill_method=None)` 不前填报价（`strategy.py:98–109,308–314`）。日线收盘在信号之后留有一个执行日，且无另需公告滞后的输入。若之后的公司行为仅对更早的价格施加相同的复权倍数，该倍数在相邻收盘收益比中抵消。供应商历史修订仍无法按时点追溯。此次重读确认 T 收盘价还流入成交量计算（`strategy.py:251–267`）。
- **幸存者偏差。** 代码直接沿用固定标的名单，全区间要求价格齐备。用当时已上市的这几只标的建组合在操作上可行，材料没有给出当时可实施的选名规则，也没有上市纳入、退市退出或清算路径（`config.yaml:2–9`，`strategy.py:98–109,305–314`，`README.md:28`）。XLE 和 BIL 均在预热开始前上市，副本缓存从首个行情日起已有两者报价。XLE 使用基金自己的历史行情，程序未读取或回填指数成分股名单（`strategy.py:308–314,330–332`）。 [XLE 发行人资料](https://www.ssga.com/us/en/individual/etfs/state-street-energy-select-sector-spdr-etf-xle) [BIL 发行人资料](https://www.ssga.com/us/en/individual/etfs/state-street-spdr-bloomberg-1-3-month-t-bill-etf-bil)

## 成交数量检查

**FAIL。** `strategy.py:312` 以相邻复权收盘价计算日收益。若成交日为 T，`strategy.py:251–253` 先用 T 日收益更新组合价值和旧仓权重。随后 `strategy.py:257–267` 用收盘后的旧仓权重求费用后的剩余比例 `remaining`，把各标的的成交额绝对值表示为当日成交前净值乘以 `abs(remaining * target - weights)`，并将实际权重重置为目标权重。因此即使固定前一日信息和目标权重，改变 T 日收盘价依然可能改变调仓名义金额及隐含股数。程序没有用前收或 T 日开盘价预先确定数量。

## 参数敏感性

- **主参数。** 每月调仓、滞后一交易日、纯多头满仓。默认回看 504 日，风险厌恶系数 1.0，上尾分位 0.90，增权系数 0.25，Sigmoid 宽度为基准情景标准差的 0.25 倍，成本与滑点各 5 bps（`config.yaml:10–25`，`strategy.py:167–176,179–213,223–242`）。
- **回看期最敏感。** 复跑日志第 4–5、11 行显示，441、504、567 日的样本内 CAGR 分别约为 8.89%、4.63%、4.32%，夏普约为 0.551、0.336、0.320。两个扰动方向的结果差异大，说明结论对历史窗口选择敏感。
- **上尾增权和摩擦也会改变表现。** 0.15、0.25、0.35 的样本内 CAGR 分别约为 5.99%、4.63%、7.21%，并非单调。将费用和滑点提高到 20 与 10 bps 时，样本内 CAGR 约降至 3.95%，夏普约降至 0.301（复跑日志第 6–8、11 行）。
- **证据范围。** 官方日志为六组组合，五组扰动只在样本内逐项检查。风险厌恶、尾部分位、Sigmoid 宽度、调仓频率和延迟均无对应扰动。四阶矩对极端样本敏感，第二阶段的非凸目标从均值—方差解单点起步，未触发回退只能说明求解结果通过代码内的回退判据（`strategy.py:157–176,193–220`，复跑日志第 4–10 行）。这些数字均来自当前成交模型。本会话未加跑探针或全样本回测，也未选参。

## 建议

1. 先修订成交时序。以成交日前一收盘或成交日开盘的可用价格及当时持仓、现金确定各标的数量，在随后约定的成交时点只对该数量计价和扣费。按实际持仓和余额推导成交后权重，并明确资金不足、拆股和分配的处理方式。
2. 加入定量回归检查。固定定量时可见的行情，只改动成交日收盘价，要求已确定的成交股数不变，允许成交金额、费用和成交后权重随成交价变化。修正后用原定参数复跑，更新结果与日志。
3. 若要扩大结论范围，按当时公开信息定义资产纳入和退出规则，并使用交易所日历核对行情缺口。评估上尾步骤时，以同样的时序与成本运行均值—方差基线，参数评估仍限于样本内。
