# REVIEW（Codex 自审）— 727_black_litterman_asset_allocation_under_h

- 审查人：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）自审
- 说明：此次入库前审查为作者（Codex）自审，不是独立第三方审查。
- 审查时间：2026-11-27 19:32:20 CET（Europe/Oslo）
- 结论：PASS
- 复跑：复用编排器提供的官方复跑日志，本会话未重跑。编排器提供的命令为 `cd /workspace/codex_runs/quant_burn/review_runs/727_black_litterman_asset_allocation_under_h_self && /workspace/investment-system/strategies/.venv/bin/python strategy.py`。开始于 2026-11-27 19:28:31 CET（Europe/Oslo），耗时 32 秒，退出码 0。日志为 `/workspace/codex_runs/quant_burn/review_runs/727_black_litterman_asset_allocation_under_h_self/codex_rerun_logs/rerun_20261127_193011.log`，实算 SHA-256 为 `f0b49aa8c3b19e62647589a0fbf93a312d507e46fc22ba1ec8a0b0913a53cac1`。摘要及日志正文与 `backtest_results.md:6–10`、`backtest_results.md:15–32` 一致。报告另载原目录中的命令和日志路径（`backtest_results.md:5–7`），审查副本内的 `logs/run_20261127_192831.log` 与所给日志逐字节一致。

## 数字核对

报告内嵌日志逐字节吻合。策略及 SPY 的样本内、样本外、全期指标与 `RESULTS_JSON` 对应字段逐项一致。策略在样本内模拟成交 686 笔、样本外 92 笔，合计 778 笔。成交笔数按超过金额阈值的单标的头寸变化计数，并扣除摩擦成本（`strategy.py:201–216`、`strategy.py:225–234`、`strategy.py:250–251`）。

```text
LOOK_AHEAD_CHECK: lag and fill-day close perturbation passed; close data enters after the session; ex-date distributions credit pre-open exposure; split scaling and IS prefix checks passed
IS: {"cagr": 0.021952902580035794, "ann_vol": 0.11553842099732697, "sharpe": 0.24581850294749455, "sharpe_excess": 0.1796107775082611, "max_drawdown": -0.24684332008086418, "total_return": 0.35458978450737044, "turnover": 5.082938238413643, "n_trades": 686}
BENCHMARK SPY IS: {"cagr": 0.12969165285187945, "ann_vol": 0.17326646368544885, "sharpe": 0.7909207791164468, "sharpe_excess": 0.7464615481551242, "max_drawdown": -0.3372273754868189, "total_return": 4.49766062535803, "turnover": 0.07151449828741167, "n_trades": 1}
OOS: {"cagr": 0.2205664256624702, "ann_vol": 0.12409147839252663, "sharpe": 1.6686271199391567, "sharpe_excess": 1.2996143524048176, "max_drawdown": -0.09451617105337595, "total_return": 0.4874276272523226, "turnover": 3.774878529352674, "n_trades": 92}
BENCHMARK SPY OOS: {"cagr": 0.2134529680454511, "ann_vol": 0.16367587635470326, "sharpe": 1.2635703913663894, "sharpe_excess": 0.9829929345689703, "max_drawdown": -0.1875327072333699, "total_return": 0.4702089010004866, "turnover": 0.0, "n_trades": 0}
FULL: {"cagr": 0.04484779641061154, "ann_vol": 0.11668283158641957, "sharpe": 0.43442293711749946, "sharpe_excess": 0.3281181161703793, "max_drawdown": -0.24684332008086418, "total_return": 1.014854269070026, "turnover": 4.919755839321047, "n_trades": 778}
BENCHMARK SPY FULL: {"cagr": 0.1398168658585539, "ann_vol": 0.17208569615853037, "sharpe": 0.8469309352610386, "sharpe_excess": 0.7744895517011303, "max_drawdown": -0.3372273754868189, "total_return": 7.082709586081272, "turnover": 0.06259295799410136, "n_trades": 1}
PARAM_COMBOS_TRIED: 7
```

## 主要问题

1. **中｜事后固定基金名单。** README 明示优先选择当前仍存续且历史较长的基金。配置没有在历史各时点应用的筛选规则，也没有基金退市、清算或替换逻辑。回测结论适用于这组固定基金，无法估计此选取方式对收益的影响（`config.yaml:7–17`、`strategy.py:57–58`、`strategy.py:88–94`、`README.md:44`）。
2. **中｜开盘成交和分配到账的近似。** 模拟按各标的日线开盘价估值并即时再平衡，允许分数份额，开盘深度和部分成交未建模。除息日应收分配直接纳入旧头寸开盘价值，因而可能在实际付款前改变当次买卖金额。分配隐含再投资没有单列成交或收费。README 已披露到账时差、分数份额和开盘深度限制（`strategy.py:108–111`、`strategy.py:201–216`、`strategy.py:225–234`、`README.md:29–30`、`README.md:44`）。
3. **低｜交易日历校验缺口。** 输入检查覆盖返回行的唯一性、顺序、数值和指定日期，缺少独立交易所日历对照。如果供应商漏掉所有标的在同一天的数据，该日可能被当作休市，月首成交日和滞后索引也可能顺延。本次核对确认缓存现有行的开收盘报价齐全，整日缺行仍需独立日历才能判定（`strategy.py:88–94`、`strategy.py:183–197`）。

论文使用个股月度数据、最大似然和给定收益及因子敞口约束下的有效前沿。此实现以基金日线滚动矩、固定资产锚权重、相对 BIL 的动量观点及带负向三阶矩惩罚的仅做多效用函数实现。README 已交代这些改编。实现保留零阈值隐截断因子及高斯观点更新，期刊所列需向作者索取的资料未进入运行路径（`README.md:7–13`、`strategy.py:114–172`、`strategy.py:175–197`）。[论文第 3–4 节](https://arxiv.org/html/2310.12333)、[期刊数据及代码说明](https://link.springer.com/article/10.1007/s11579-025-00387-1)

## 数据与滞后

- 运行数据只来自 Yahoo Finance 免费公开日线与分配、拆分事件，优先读取本地快照。缓存的抓取时间与官方日志首行一致。策略只请求 SPY、EFA、IEF、TLT、GLD、DBC、VNQ、BIL，SPY 同时是买入持有基准，BIL 用于估算超额收益及相对动量。代码无 CRSP、WRDS、PERMNO、付费数据接口、加密资产行情、券商接口或下单路径（`strategy.py:18–30`、`strategy.py:57–86`、`strategy.py:175–182`、`strategy.py:333–335`、`config.yaml:8–17`）。[yfinance 下载接口](https://ranaroussi.github.io/yfinance/reference/api/yfinance.download.html)
- 月首交易日开盘执行，信号用上一交易日及更早的收盘总回报。默认成本为每边成交额的 2 基点交易成本加 3 基点滑点，开盘求解时预留合计 5 基点，对买入与卖出金额的绝对值之和扣费。SPY 起始建仓使用相同费率（`config.yaml:19–22`、`strategy.py:183–197`、`strategy.py:201–216`、`strategy.py:291–293`、`strategy.py:333–335`、`README.md:29`）。
- 2008-01-02 起预热。样本内为 2010-01-04 至 2023-12-29，样本外为 2024-01-02 至 2025-12-31，承接此前头寸，按同一规则滚动估计。参数变体仅使用截断输入，正式全期采用配置默认值。官方日志的样本内前缀断言通过。代码层面有时间切分，本次缺少样本外开始前已锁定研究规格的同期记录（`config.yaml:2–5`、`strategy.py:263–264`、`strategy.py:298–343`、`README.md:28`、`README.md:40`）。

## 第二遍：滞后与幸存者偏差

- 顺着 `load_prices → price_factors → make_targets → simulate` 重读。行情缺值触发报错，无报价向前填充或用后值回填。风险窗口及右对齐的动量窗口均止于 `fill_at - lag`，未构造未来收益标签。成交日上午的再平衡先于当日收盘记账，未见当日收盘信号在当日收盘成交。拆分前报价和每份分配若按同一比例缩放，因子中的价格比值会抵消该缩放（`strategy.py:75–94`、`strategy.py:108–111`、`strategy.py:175–197`、`strategy.py:225–234`、`strategy.py:274–285`）。
- 价格按相应开收盘时点使用。分配事件只有除息日和金额，代码没有公告时间戳过滤。以 2025-12-01 为例，缓存记录 IEF、TLT 当日除息，发行人日程列明前一交易日收盘后宣布，支付日在除息日之后。这一例支持开盘前可知，其他历史分配未经逐条核对。较晚的 Yahoo 数据修订也无法用单份快照排除（`strategy.py:65–86`、`strategy.py:108–111`、`data_cache/yahoo_daily_actions_v1_06ea4914252932e1.csv:4512`、`README.md:38–44`）。[BlackRock 分配日程](https://www.blackrock.com/us/individual/literature/shareholder-letters/isharesandblackrocketfsdistributionschedule.pdf)
- 基金成立资料及缓存首行报价支持所用基金在预热开始前已存在，未见成立前行情拼接。执行只持有基金份额，未用今天的指数成分倒推历史权重。完整报价是固定名单的输入条件，缺失会中止。要将「今天仍存续」本身作为历史筛选条件，须预知基金后续存续情况，故仍有基金层面的幸存者与覆盖偏差（`config.yaml:2–17`、`strategy.py:57–58`、`strategy.py:88–94`、`strategy.py:175–177`、`data_cache/yahoo_daily_actions_v1_06ea4914252932e1.csv:5`、`README.md:44`）。[SPY](https://www.ssga.com/us/en/intermediary/etfs/state-street-spdr-sp-500-etf-trust-spy)、[EFA、IEF、TLT](https://www.ishares.com/us/literature/brochure/ishares-product-list-en-us.pdf)、[GLD](https://www.ssga.com/us/en/individual/etfs/spdr-gold-shares-gld)、[DBC](https://www.invesco.com/us/en/financial-products/etfs/invesco-db-commodity-index-tracking-fund.html)、[VNQ](https://advisors.vanguard.com/investments/products/vnq/vanguard-real-estate-etf)、[BIL](https://www.ssga.com/us/en/individual/etfs/state-street-spdr-bloomberg-1-3-month-t-bill-etf-bil)

## 成交数量检查

**通过。** 上一收盘持仓金额先乘以 `(成交日开盘价 + 当日每份除息分配) / 上一交易日收盘价`。在该开盘估值上加剩余现金，结合滞后的目标权重求解可用投资金额，扣除按买卖金额计提的摩擦成本。各标的目标金额减去旧头寸的开盘金额就是净成交名义额，隐含份额为该金额除以当日开盘价。成交数量、目标金额与剩余现金都不使用成交日收盘或更晚价格。当日收盘价只在本次再平衡完成后传入日内估值（`strategy.py:108–111`、`strategy.py:193–197`、`strategy.py:201–216`、`strategy.py:225–234`）。

官方复跑的单日扰动测试确认抬高成交日收盘价后，开盘因子、目标权重、换手、成交笔数及剩余现金保持一致。逐标的数量未在测试结果中直接输出，本节的数量结论依据上述计算顺序及输入依赖（`strategy.py:263–273`、`codex_rerun_logs/rerun_20261127_193011.log:10`）。

## 参数敏感性

- 默认参数包括月首开盘执行、信号滞后 1 个交易日、风险与动量窗口各 252 个交易日、均衡及组合风险厌恶系数均为 2.5、先验尺度 `tau=0.025`、观点方差倍数 1.0、协方差对角收缩 0.10、三阶矩收缩 0.50、偏态因子方差份额上限 0.75、负向三阶矩惩罚 0.10、单标的目标权重上限 40%、固定参考权重及合计 5 基点摩擦（`config.yaml:7–35`）。在当前观点方差构造下，`tau` 在后验均值的更新增益中约掉，仍影响后验预测协方差（`strategy.py:136–144`）。
- 官方日志为 1 组固定默认加 6 组样本内变体。默认样本内 CAGR 为 2.20%，超额夏普为 0.180。仅把观点方差倍数改为 0.75、1.25，CAGR 分别为 2.44%、2.04%。仅把负向三阶矩惩罚改为 0.075、0.125，CAGR 分别为 2.55%、2.02%。总摩擦翻倍时 CAGR 降至 1.94%（`codex_rerun_logs/rerun_20261127_193011.log:3–9`、`codex_rerun_logs/rerun_20261127_193011.log:17`）。
- 模型对采用隐截断因子较敏感。去掉因子后，样本内 CAGR 为 5.18%，超额夏普为 0.420，最大回撤为 −19.47%，年化双边换手为 4.01 倍。默认最大回撤为 −24.68%，换手为 5.08 倍。去掉因子同时改变均衡先验、观点融合和三阶矩惩罚，组间差异无法单独归因于惩罚项。这些记录未覆盖窗口、权重上限、参考组合或参数的联合变动，无法据此确认这些设定的稳健性。本审查仅使用官方样本内日志与代码判断敏感性，未新增试验或择参，未据样本外收益选值（`strategy.py:123–145`、`strategy.py:148–168`、`strategy.py:302–329`、`codex_rerun_logs/rerun_20261127_193011.log:3–9`）。

## 建议

- 以回测时点已知的基金成立、流动性及资产类别资料定义候选名单，预先规定停牌、退市和清算处理。用交易所日历检查整日缺口。
- 用发行人公告及支付日核对分配时点，分别记录除息日应收款和付款日可用资金。检验开盘成交假设时保留每标的份额、成交价、费用和可用现金记录。
- 保留高斯模型作为比较基准。后续敏感性检验先固定少量样本内对照，再评估锁定规格在后续数据上的表现。
