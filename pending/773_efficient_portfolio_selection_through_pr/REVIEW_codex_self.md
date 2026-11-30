# REVIEW（Codex 自审）— 773_efficient_portfolio_selection_through_pr

- 审查人：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）自审
- 说明：此次入库前审查为作者（Codex）自审，不是独立第三方审查。本会话未编写本次审查的策略副本。
- 审查时间：2026-11-27 19:51:21 CET（Europe/Oslo）
- 结论：PASS
- 复跑：编排器运行 `cd /workspace/codex_runs/quant_burn/review_runs/773_efficient_portfolio_selection_through_pr_self && /workspace/investment-system/strategies/.venv/bin/python strategy.py`，于 2026-11-27 19:47:28 CET（Europe/Oslo）开始，耗时 14 秒，退出码 0。日志为 `/workspace/codex_runs/quant_burn/review_runs/773_efficient_portfolio_selection_through_pr_self/codex_rerun_logs/rerun_20261127_194828.log`，SHA-256 为 `4291762b85a464c602fd9ba451ff3a63b71e88f28626226860bbe4efe3ba9e75`。摘要、内嵌日志、运行开始时间、耗时和退出码与 `backtest_results.md:6-10,15-30` 一致。结果文件登记的是原目录的命令和日志路径。本会话复用上述官方日志，未再次执行策略。

## 数字核对

日志全文和 `backtest_results.md:15-30` 逐字节一致。样本内、样本外、全样本及 SPY 的各指标与 `RESULTS_JSON` 对应字段一致。样本内 347 笔、样本外 268 笔，合计 615 笔，与结果文件摘要一致。代码按每次重配中发生实质金额变化的 ETF 逐只计数，并要求两个区间均有成交，因此这两段均有模拟交易（`strategy.py:257-278,281-296,374-382`）。以下为官方日志原文。

```text
DATA_FETCHED_AT: 2026-11-27T18:43:02+00:00
PRICE_ADJUSTMENT: yfinance split-adjusted OHLC with forward ex-date reinvestment at open
ROBUSTNESS (IS only)
  momentum_105 {"cagr": 0.126335195629391, "ann_vol": 0.12027996929679197, "sharpe": 1.0495626423315523, "sharpe_excess": 1.005368071282832, "max_drawdown": -0.15369729368580642, "total_return": 1.5853605610267802, "turnover": 5.08557317075904, "n_trades": 346}
  momentum_147 {"cagr": 0.11207557104455712, "ann_vol": 0.12040457481013188, "sharpe": 0.9427560513613827, "sharpe_excess": 0.8986625658517143, "max_drawdown": -0.16890512989057904, "total_return": 1.3352969665590524, "turnover": 4.671217783427745, "n_trades": 341}
  select_2 {"cagr": 0.12532168548987332, "ann_vol": 0.12425802037126037, "sharpe": 1.0126464264075112, "sharpe_excess": 0.9697109495034238, "max_drawdown": -0.1793769567689707, "total_return": 1.5668446691502815, "turnover": 6.46705545278572, "n_trades": 242}
  select_4 {"cagr": 0.12801526518863038, "ann_vol": 0.11966144795085579, "sharpe": 1.0668210458962033, "sharpe_excess": 1.0223712735267962, "max_drawdown": -0.1459456967594368, "total_return": 1.6163113108058815, "turnover": 4.161962374315329, "n_trades": 446}
  all_pairs {"cagr": 0.10566256671469754, "ann_vol": 0.12016029768200825, "sharpe": 0.8962780010427636, "sharpe_excess": 0.8521460789870364, "max_drawdown": -0.15369729368580642, "total_return": 1.2299156150842467, "turnover": 4.329115396968339, "n_trades": 337}
PARAM_COMBOS_TRIED: 6
LOOKAHEAD_CHECK: month-end close then later open; open-only sizing; price and ex-date history available by signal close; split-normalized quotes and causal distribution factors; variants ended at the IS cut.
已回测 | 待审查
IS: {"cagr": 0.11661648750746023, "ann_vol": 0.1208797435343328, "sharpe": 0.9732485989440401, "sharpe_excess": 0.9292072253123743, "max_drawdown": -0.1558988991502146, "total_return": 1.4125254746638345, "turnover": 5.172856308418164, "n_trades": 347}
OOS: {"cagr": 0.11640328338362815, "ann_vol": 0.18779807945574298, "sharpe": 0.6805403441261949, "sharpe_excess": 0.5411251035614878, "max_drawdown": -0.30266456406816644, "total_return": 0.9327138791506346, "turnover": 5.947944197636241, "n_trades": 268}
FULL: {"cagr": 0.11652514393782676, "ann_vol": 0.1531463736415883, "sharpe": 0.796609627550391, "sharpe_excess": 0.7035239524430001, "max_drawdown": -0.30266456406816655, "total_return": 3.6627214686872414, "turnover": 5.504911006412727, "n_trades": 615}
BENCHMARK SPY: {"cagr": 0.14741886027829576, "ann_vol": 0.16667154402656997, "sharpe": 0.9088179667310716, "sharpe_excess": 0.8232848277036157, "max_drawdown": -0.3372273754868015, "total_return": 5.826716097982642, "turnover": 0.0715193897011363, "n_trades": 1}
RESULTS_JSON: {"strategy": "773_ efficient_portfolio_selection_through_pr", "data_range": {"start": "2012-01-03", "end": "2025-12-31", "warmup_start": "2010-01-04", "is_end": "2019-12-31", "oos_start": "2020-01-02"}, "is": {"cagr": 0.11661648750746023, "ann_vol": 0.1208797435343328, "sharpe": 0.9732485989440401, "sharpe_excess": 0.9292072253123743, "max_drawdown": -0.1558988991502146, "total_return": 1.4125254746638345, "turnover": 5.172856308418164, "n_trades": 347}, "oos": {"cagr": 0.11640328338362815, "ann_vol": 0.18779807945574298, "sharpe": 0.6805403441261949, "sharpe_excess": 0.5411251035614878, "max_drawdown": -0.30266456406816644, "total_return": 0.9327138791506346, "turnover": 5.947944197636241, "n_trades": 268}, "full": {"cagr": 0.11652514393782676, "ann_vol": 0.1531463736415883, "sharpe": 0.796609627550391, "sharpe_excess": 0.7035239524430001, "max_drawdown": -0.30266456406816655, "total_return": 3.6627214686872414, "turnover": 5.504911006412727, "n_trades": 615}, "benchmark": {"cagr": 0.14741886027829576, "ann_vol": 0.16667154402656997, "sharpe": 0.9088179667310716, "sharpe_excess": 0.8232848277036157, "max_drawdown": -0.3372273754868015, "total_return": 5.826716097982642, "turnover": 0.0715193897011363, "n_trades": 1}}
```

## 主要问题

1. **中｜样本外证据限于回溯时间切分**（`README.md:25,34`，`strategy.py:351-352,358-379`）。替代设定只模拟样本内。正式组合跨分割日连续运行，样本外继承仓位和此前历史。论文与策略研究形成于样本期间或之后，README 声称事先冻结正式设定，但所给材料仅能确认代码中的分段，无法确认冻结先于查阅样本外结果。官方全样本的年化收益和夏普均低于 SPY，最大回撤较小。SPY 只报告全样本，样本外相对表现无法由这份日志判断。 [论文版本与发布日期](https://arxiv.org/html/2504.16093v1)
2. **中｜开盘成交与分配再投资是模拟近似**（`config.yaml:9-11`，`strategy.py:121-129,257-278,331-337`，`README.md:26-27,41`）。配置及实现均按每方向成交额扣 5 bps 成本和 5 bps 滑点，买卖都计费。模型假设可分割总收益单位能按当日开盘价完成重配，滑点以固定比例计入，未模拟开盘流动性、冲击和分配到账的时差。缓存中，XLF 的 XLRE 实物分配事件记在拆分字段，策略依赖供应商的价格调整口径。该近似不追踪实际收到的 XLRE 份额与变现价格。 [基金事前公告](https://www.sec.gov/Archives/edgar/data/1064641/000119312516719418/R2.htm) · [基金分配记录](https://www.ssga.com/library-content/products/fund-docs/etfs/us/tax-documents/US-Form-8937-XLF-Signed-New.pdf)
3. **低｜完整性检查会漏掉全市场整日缺行**（`strategy.py:69-89,222-239`）。检查覆盖首尾、日期顺序、重复及现有行的缺失或非法数值。若快照对所有标的同时漏掉连接月末的一个交易日，代码会按相邻行情行确定信号及成交日期。未据此认定本次发生漏行。
4. **低｜执行自检与元数据可追溯性**（`README.md:37`，`strategy.py:384-389`，`config.yaml:1`，`backtest_results.md:4-8`）。日志中的 `LOOKAHEAD_CHECK` 为固定文本，本次材料没有 README 所述扰动自检的独立输出。结果文件登记的工作目录与日志路径和本次复跑副本不同，内嵌日志与摘要一致。`RESULTS_JSON` 的策略标识继承了配置中 `773_` 后的多余空格。

论文 §5.3 方法 (f) 的快速排序、环形比较图与 Bradley–Terry 重估步骤和代码一致，且拟合只使用环边。README 对价格因子、分块标准误以及用 SciPy 代替 Newman 迭代的市场改编有明确披露（`README.md:10-14`，`strategy.py:132-175,180-219,244-253`）。 [论文第 5.3 节](https://arxiv.org/html/2504.16093v1#S5.SS3)

## 数据与滞后

唯一本地行情输入为 Yahoo Finance 公共免费日线的缓存，缺缓存时才经 `yfinance.download` 请求。复跑缓存的时间戳与日志相符，字段为开盘价、收盘价、股息、资本利得分配和拆分。标的是九只行业 ETF、SPY 基准及 BIL 无风险代理。代码无 CRSP、WRDS、PERMNO、加密货币数据、付费接口、券商接口或真实下单路径（`strategy.py:23-28,31-32,61-118,322-327,367-382`，`config.yaml:2-4`）。 [yfinance 数据接口说明](https://ranaroussi.github.io/yfinance/)

行业因子和 BIL 都使用截至信号日收盘的历史。无财报或宏观发布序列。常规分配按除息日开盘计入，隐含开盘前已知事件与金额的假设。缓存没有逐条公告时间或修订版本，故不能逐项核实该假设，亦无法排除历史快照追溯修订。分配因子向前累计，行情转换没有使用后续日的分配（`strategy.py:121-129,143-147,234-242,347-350`，`README.md:26,32-33`）。

## 第二遍：滞后与幸存者偏差

- **滞后与标签。** `strategy.py:222-242,331-337` 按日期识别月末，目标最早挂在下一交易日，且明确要求信号日期早于成交日期。`strategy.py:143-175,196-205` 的软标签只由历史指标计算。`strategy.py:69-89,347-349` 拒绝现有行情行中的缺失值，计算收益时禁用填充。`strategy.py:281-294` 先按开盘重配，后按当日收盘估值。重读未发现同收盘成交、用未来收益作标签或前向填充报价。除息公告时间的限制见 `strategy.py:121-129` 和 `README.md:32`。
- **幸存者偏差。** `config.yaml:2` 与 `strategy.py:322-327` 固定样本前已公开的九只基金，2011 年基金年报列出的代码与配置一致，预热缓存从 2010 年已含这九只基金的报价。未发现回填 ETF 成立前行情，亦无使用当前股票指数成员回建历史组合。后续成立基金按固定名单规则排除。`strategy.py:69-82` 对缺失报价中止，无退市处置及动态纳入逻辑。本样本保留的选择偏差是固定单一发行系列，且行业暴露可随基金成分变动（`README.md:24,41`）。 [SEC 存档的 2011 年基金年报](https://www.sec.gov/Archives/edgar/data/1064641/000095012311101705/b89324a1nvcsr.htm)

## 成交数量检查

**PASS。** `strategy.py:288-291` 仅将成交日开盘价传给重配函数。`strategy.py:257-278` 以该价为旧仓估值、扣费求解可投资金额，并计算目标名义额、买卖差额和目标总收益单位（目标名义额除以同一开盘价）。`strategy.py:121-129` 的开盘复权只取截至该开盘的分配与开盘价，归一化用预热首日收盘，早于任何模拟成交。成交日收盘价在 `strategy.py:292-294` 才进入绩效记账，不参与该日的成交数量、名义额或剩余仓位计算。

## 参数敏感性

- **正式参数。** 月度重配，信号滞后 1 个交易日。动量 126 日并跳过最近 21 日，夏普 252 日，波动率 126 日。分块 21 日、概率下限 0.01、三个偏好等权、快速排序后用环图拟合、等权持有前三只。成本和滑点各 5 bps（`config.yaml:9-28`，`strategy.py:143-175,222-253`）。
- **样本内证据。** 官方日志共 6 种设定。正式设定 CAGR 为 11.66%，夏普 0.973。动量改为 105 日和 147 日，分别为 12.63% / 1.050 和 11.21% / 0.943。持有 2 只与 4 只时，分别为 12.53% / 1.013 和 12.80% / 1.067，年化双边换手率分别约为 6.47 倍和 4.16 倍。全配对为 10.57% / 0.896。各替代值的样本内收益保持为正，但排序图、持有数量及动量窗口均能改变结果。环图对初始比较顺序敏感，等权持有规则在入选边界有离散跳变（`strategy.py:180-193,244-253`）。
- **结论边界。** 块长、其他回看窗、概率下限、等权因子、滞后和交易费率缺少替代结果。正式样本外 CAGR 约 11.64%，夏普降至 0.681，最大回撤约为 −30.27%，样本内局部扰动不足以建立跨时期稳健性。以上绩效数字仅取自官方日志并四舍五入。本次未追加回测或探查，未调参，也未用样本外结果选择设定（`strategy.py:358-379`）。

## 建议

按当前证据保留「已回测」标记。补齐策略标识、运行路径记录和扰动测试输出。后续方法核查可优先核对交易日历、分配公告及到账记录，并用事先固定的样本内规则检验费用、块长和环图变化对回测的影响。
