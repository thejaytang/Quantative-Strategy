# REVIEW（Codex 自审）— 848_model_free_portfolio_allocation_in_conti
- 审查人：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）自审
- 说明：此次入库前审查为作者（Codex）自审，不是独立第三方审查。本审查会话独立于编写会话。
- 审查时间：2026-11-28 04:25:45 CET（Europe/Oslo）
- 结论：PASS
- 复跑：编排器在副本执行 `cd /workspace/codex_runs/quant_burn/review_runs/848_model_free_portfolio_allocation_in_conti_self && /workspace/investment-system/strategies/.venv/bin/python strategy.py`，于 2026-11-28 04:19:58 CET（Europe/Oslo）启动，耗时 3 秒，退出码 0。复用编排器官方日志 `/workspace/codex_runs/quant_burn/review_runs/848_model_free_portfolio_allocation_in_conti_self/codex_rerun_logs/rerun_20261128_042213.log`（SHA-256 `2067d94b74e74ab3f39c7941b4db25602b603716d6b4f69531bf7674deaf9d0a`），本会话未另行运行策略。退出码、耗时、哈希及指标与 `backtest_results.md` 一致。

## 数字核对

`backtest_results.md:15–23` 的日志摘录与官方复跑日志逐字节一致，审查副本内 `logs/run_20261128_041958.log` 也同字节。样本内 1512 笔、样本外 1056 笔，合计 2568 笔，与 `backtest_results.md:9` 及 `RESULTS_JSON` 一致。计数按名义变动超过开盘组合价值阈值的单个 ETF 成交统计，两个分段均有模拟成交（`strategy.py:193–200,209–216,321–322`）。以下为日志原文。

```text
DATA_FETCHED_AT: 2026-11-28T03:16:19+00:00
PRICE_ADJUSTMENT: Yahoo split-adjusted Open/Close (yfinance auto_adjust=False), forward total-return units with ex-date open reinvestment
PARAM_COMBOS_TRIED: 5
ROBUSTNESS (IS only): {"lookback_90": {"cagr": 0.044587956735284706, "ann_vol": 0.05653777020684629, "sharpe": 0.7999027204793253, "sharpe_excess": 0.756685152812869, "max_drawdown": -0.08975162321329755, "total_return": 0.545786215239384, "turnover": 0.32653807401955187, "n_trades": 1512}, "lookback_150": {"cagr": 0.04472684395586213, "ann_vol": 0.05659403793362177, "sharpe": 0.8015135140680236, "sharpe_excess": 0.7583353190396687, "max_drawdown": -0.08971427116700703, "total_return": 0.5478394386120791, "turnover": 0.3277293570802731, "n_trades": 1512}, "expanding_window": {"cagr": 0.04549057847529969, "ann_vol": 0.057894099250037016, "sharpe": 0.79742672536659, "sharpe_excess": 0.7552991811949126, "max_drawdown": -0.09281085874771255, "total_return": 0.5591739360471097, "turnover": 0.33158812509856933, "n_trades": 1512}, "friction_16_bps": {"cagr": 0.04441774065088899, "ann_vol": 0.05655840228888188, "sharpe": 0.7967499055230048, "sharpe_excess": 0.7535714036554044, "max_drawdown": -0.08992062378570886, "total_return": 0.5432731877889418, "turnover": 0.3277892815447784, "n_trades": 1512}}
IS: {"cagr": 0.0446916800803796, "ann_vol": 0.05655618139130094, "sharpe": 0.8014167997805742, "sharpe_excess": 0.758202645598099, "max_drawdown": -0.08978354279184675, "total_return": 0.5473193655958359, "turnover": 0.3278156716428946, "n_trades": 1512}
OOS: {"cagr": 0.0826729986370085, "ann_vol": 0.07164501815707096, "sharpe": 1.1446743227735183, "sharpe_excess": 0.7917839682555957, "max_drawdown": -0.15874241667194255, "total_return": 0.741540443242561, "turnover": 0.27443757507557553, "n_trades": 1056}
FULL: {"cagr": 0.060160708627760906, "ann_vol": 0.06320666158891243, "sharpe": 0.9559856786956701, "sharpe_excess": 0.7688595681237086, "max_drawdown": -0.15874241667193967, "total_return": 1.6947192537976004, "turnover": 0.3058452670688811, "n_trades": 2568}
BENCHMARK (fixed uniform-prior blend): {"is": {"cagr": 0.04452262640707061, "ann_vol": 0.05639822964785321, "sharpe": 0.800632936421241, "sharpe_excess": 0.7572998351708897, "max_drawdown": -0.08984140180243605, "total_return": 0.5448212596111115, "turnover": 0.3329896554473951, "n_trades": 1512}, "oos": {"cagr": 0.0821643081743264, "ann_vol": 0.07152298299429467, "sharpe": 1.1399313077224091, "sharpe_excess": 0.7864326935224119, "max_drawdown": -0.15955278827618613, "total_return": 0.7358336584911449, "turnover": 0.28385779850933535, "n_trades": 1056}, "full": {"cagr": 0.05985472912155543, "ann_vol": 0.06306643656201584, "sharpe": 0.9533921066897701, "sharpe_excess": 0.7658514830957117, "max_drawdown": -0.15955278827618602, "total_return": 1.6815527387856672, "turnover": 0.31276700151592063, "n_trades": 2568}}
RESULTS_JSON: {"strategy": "848_model_free_portfolio_allocation_in_conti", "data_range": "2009-01-02 to 2025-12-31", "is": {"cagr": 0.0446916800803796, "ann_vol": 0.05655618139130094, "sharpe": 0.8014167997805742, "sharpe_excess": 0.758202645598099, "max_drawdown": -0.08978354279184675, "total_return": 0.5473193655958359, "turnover": 0.3278156716428946, "n_trades": 1512}, "oos": {"cagr": 0.0826729986370085, "ann_vol": 0.07164501815707096, "sharpe": 1.1446743227735183, "sharpe_excess": 0.7917839682555957, "max_drawdown": -0.15874241667194255, "total_return": 0.741540443242561, "turnover": 0.27443757507557553, "n_trades": 1056}, "full": {"cagr": 0.060160708627760906, "ann_vol": 0.06320666158891243, "sharpe": 0.9559856786956701, "sharpe_excess": 0.7688595681237086, "max_drawdown": -0.15874241667193967, "total_return": 1.6947192537976004, "turnover": 0.3058452670688811, "n_trades": 2568}, "benchmark": {"cagr": 0.05985472912155543, "ann_vol": 0.06306643656201584, "sharpe": 0.9533921066897701, "sharpe_excess": 0.7658514830957117, "max_drawdown": -0.15955278827618602, "total_return": 1.6815527387856672, "turnover": 0.31276700151592063, "n_trades": 2568}}
```

## 主要问题

1. **中｜事后固定资产池和回顾性样本外。** SPY、TLT、GLD 为事后选定且覆盖全期的三个标的。没有当时可用的候选池快照或时间戳证据证明研究规格在样本外开始前冻结。代码只把稳健性变体送入样本内，并以同一配置和持仓连续运行至样本外。样本外是对固定规格的历史分段检验（`config.yaml:2–7`、`strategy.py:238–243,248–253,291–320`、`README.md:34,52`）。
2. **中｜分配时点与开盘执行假设。** 总回报单位在除息开盘将分配计入旧持仓，可用于当日再平衡。数据只有除息日数值，缺少逐笔公告和支付时间，无法确定所有金额在开盘前已知或资金当时已到账。开盘价同时用于定量和成交，允许零碎份额，未建模开盘成交量、深度或冲击随订单量变化。说明已披露这些假设（`strategy.py:116–132,180–200`、`README.md:29,37,54–55`）。
3. **低｜数据校验未对照交易所日历。** 日期端点及表内各标的字段通过检查时，整行缺失的交易日仍可能漏检，并使滞后和五日调仓按剩余数据行计数（`strategy.py:95–113,207–211`、`README.md:55`）。
4. **低｜配置边界未校验会话参数类型。** 滞后、频率及窗口只检查下限。非整数滞后或窗口会触发索引错误，非整数频率会按浮点取模执行。当前配置均为整数，官方运行不受影响（`strategy.py:169–173,207–211,258–274`、`config.yaml:9–21`）。
5. **低｜复现说明的路径和取数表述。** `backtest_results.md:4–8` 保留项目原目录的命令、日志路径及计划中的审查文件名，编排器提供的实际复跑路径为本副本。日志及哈希一致。`README.md:22` 的“重新从 Yahoo Finance 取数”应区分准备数据和运行脚本。副本的缓存抓取时点早于复跑启动，缓存命中时脚本直接从磁盘读表（`strategy.py:44–75,85–91`）。

论文初稿定理 5.18、例 5.19 及修订版定理 5.20、例 5.21 的财富加权凸组合与代码对应。代码对等权、初始等额买入持有及零息现金做离散求积，采用有限窗口和滞后扣费成交。README 明示连续时间的自融资方程和渐近误差界未在该实证中复现（`strategy.py:135–177,203–216`、`README.md:7–13,53`）。[论文初稿](https://arxiv.org/html/2411.05470v1#S5.SS2) · [论文修订版](https://arxiv.org/html/2411.05470v4#S5.SS2)

## 数据与滞后

- 唯一行情源是通过 yfinance 获取的 Yahoo Finance 免费公开 ETF 日线及分配、拆分字段。缓存含 SPY、TLT、GLD、BIL，首尾为 2008-01-02 和 2025-12-31，快照 UTC 抓取时点与日志一致。BIL 只用于超额夏普。策略无 CRSP、WRDS、PERMNO、加密货币或付费数据接口，无券商接入及下单代码（`strategy.py:44–69,246–253,276–289,319–337`、`config.yaml:2–7`）。[yfinance 文档](https://ranaroussi.github.io/yfinance/)
- 样本内为 2009-01-02 至 2018-12-31，样本外为 2019-01-02 至 2025-12-31。预热信息、持仓和调仓日历按时间顺序延续。样本内变体使用截至切分日的输入，正式配置直接取自 YAML，执行路径未读取样本外指标选参（`config.yaml:4–7,14–21`、`strategy.py:279–322`）。
- 成本 5 bps、滑点 3 bps，合计按每笔买卖名义额收取单边 8 bps。在开盘资金平衡中扣除总摩擦。成交后的收盘值用于当日业绩估值，信号日收盘数据生成下一交易日或更晚执行的目标（`config.yaml:9–12`、`strategy.py:180–215,258–272`、`README.md:29–30`）。

## 第二遍：滞后与幸存者偏差

- **前视复读。** 沿 `total_return_prices → model_inputs → close_targets → simulate → rebalance` 重读。信号日行的开盘前缀截至当日开盘，窗口差分只回看过去，部分收益截至当日收盘。候选权重按日独立归一化，成交只读取至少滞后一日的目标。无未来收益标签、跨未来样本归一化、同收盘成交或报价前填、后填。开盘总回报单位只累积截至当日的分配，`Adj Close` 不参与。无宏观或财报发布序列。除息日开盘前的公告可用性仍属假设，Yahoo 拆分归一与历史回修也缺少逐日快照（`strategy.py:95–113,116–132,147–177,203–215,258–272`、`README.md:37,55`）。
- **交易池复读。** 发行人资料显示 SPY、TLT、GLD 和仅用于报告的 BIL 均在 2008-01-02 预热起点前成立，缓存所列日期均有这些标的的开收盘价。没有成立前回填，也没有使用事后指数成分重建头寸。固定清单本身在当时可以指定，但这次名单是事后选取，且数据校验要求入选标的覆盖全期。后来退市或停牌缺价的候选无法满足当前全期覆盖要求，代码也没有逐日准入和退出规则，幸存者与资产选择偏差仍在（`config.yaml:2–7`、`strategy.py:95–113,248–253,276–289`、`README.md:52`）。[SPY](https://www.ssga.com/us/en/intermediary/etfs/state-street-spdr-sp-500-etf-trust-spy) · [TLT](https://www.ishares.com/us/products/239454/TLT) · [GLD](https://www.spdrgoldshares.com/usa/gld/) · [BIL](https://www.ssga.com/us/en/individual/etfs/state-street-spdr-bloomberg-1-3-month-t-bill-etf-bil)

## 成交数量检查

**通过（PASS）。** 在成交日，`simulate` 把当日开盘总回报单位价、此前持仓和现金、前一交易日目标传给 `rebalance`（`strategy.py:203–212`、`config.yaml:9`）。算法以当日开盘价重估旧仓，按买卖名义额迭代求扣费后价值，再计算目标名义额、买卖量和剩余现金。目标份额为目标名义额除以同一开盘价（`strategy.py:180–200`）。当日收盘只在成交后用于估值，前一日账面价值只用于算收益，成交数量、买卖名义额和剩余现金均不依赖成交日收盘或以后价格（`strategy.py:213–216`）。当日单位价含当日除息再投入，受上文分配时点假设约束（`strategy.py:119–132`）。

## 参数敏感性

主要参数为 120 个交易日财富窗口、每轴 12 点 Gauss–Legendre 求积、每 5 个交易日调仓、滞后 1 个交易日、单边成本与滑点 5 加 3 bps，以及固定资产池、买入持有专家的预热起点和均匀先验（`config.yaml:2–21`、`strategy.py:135–177,203–212`）。官方日志记录 5 种设置，变体仅在样本内执行。本审查沿用正式参数和日志，未另做探针或调参（`strategy.py:291–314`）。

按官方日志四舍五入，120 日默认设置的样本内 CAGR 为 4.4692%，90 日和 150 日为 4.4588% 和 4.4727%。扩展窗口为 4.5491%，最大回撤从默认的 −8.9784% 变为 −9.2811%。单边摩擦翻倍至 16 bps 时，CAGR 为 4.4418%，超额夏普由 0.7582 降至 0.7536。已测窗口与成本扰动对样本内绝对业绩影响较小。调仓频率、滞后、求积阶数、资产池、先验及预热起点未做变体，无法从现有日志判断对这些设定的敏感性（`codex_rerun_logs/rerun_20261128_042213.log:3–5`）。

固定混合基准共用资产池、时点及摩擦。按官方日志相减，样本外动态配置的 CAGR 仅领先固定混合约 5.09 个基点，超额夏普高约 0.00535。这点增量对执行假设或资产池变化的稳健性缺少证据（`strategy.py:314–320`、`codex_rerun_logs/rerun_20261128_042213.log:6–8`）。

## 建议

- 以已回测的研究结果归档，保留固定混合基准、事后资产池、分配到账和开盘成交的假设。把复跑目录、缓存抓取时点及审查文件名在运行记录中对齐。
- 后续如需判断动态配置增量，先在样本内冻结按当时信息定义的资产池、退出规则及执行参数，再对独立留出期评价。以交易所日历检查全市场缺行，按公告和支付时点记录分配，并对开盘撮合和调仓频率做预设的样本内稳健性检查。
