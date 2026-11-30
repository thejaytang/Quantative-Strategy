# REVIEW（Codex 自审）— 844_optimal_portfolio_execution_in_a_regime

- 审查人：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）自审
- 说明：此次入库前审查为作者（Codex）自审，不是独立第三方审查。本会话未编写该策略副本。
- 审查时间：2026-11-28 04:27:26 CET（Europe/Oslo）
- 结论：PASS
- 复跑：编排器在审查副本执行 `cd /workspace/codex_runs/quant_burn/review_runs/844_optimal_portfolio_execution_in_a_regime_self && /workspace/investment-system/strategies/.venv/bin/python strategy.py`。开始时间为 2026-11-28 04:21:53 CET（Europe/Oslo），退出码 0，耗时 47 秒。
- 日志：`/workspace/codex_runs/quant_burn/review_runs/844_optimal_portfolio_execution_in_a_regime_self/codex_rerun_logs/rerun_20261128_042313.log`。实算 SHA-256 为 `1762a6d949b53f2f85db9095dea0a919eb36d57f0ca1f0d01bf9ec2643a1a7ca`，与 `backtest_results.md:8` 一致。结果文件所列命令和日志路径指向原策略目录（`backtest_results.md:5–7`），日志正文与副本所附官方日志逐字节一致。本会话复用该次已回测日志，未再次运行策略。

## 数字核对

`backtest_results.md:15–28` 与官方日志全部 14 行逐字节一致，包括三组样本内敏感性结果、策略与基准的三个分段、参数组合数及 `RESULTS_JSON`。另核对了 JSON 与对应指标行，以及 `backtest_results.md:9` 的全样本成交笔数。策略样本内成交 3473 笔，样本外成交 1604 笔，共 5077 笔，两段均有非零换手。程序按开盘实际模拟成交的非零份额计数，并在任一分段零成交时中止（`strategy.py:291–313`、`strategy.py:383–384`、`strategy.py:410–417`）。

以下为官方日志第 3–13 行原文。

```text
ROBUSTNESS (IS only)
lower_execution_risk: {"cagr": 0.11829024745967387, "ann_vol": 0.19273230136692984, "sharpe": 0.676862218589474, "sharpe_excess": 0.6045415884632007, "max_drawdown": -0.313247513761845, "total_return": 0.8470213936979953, "turnover": 6.1279635408024875, "n_trades": 3488}
higher_execution_risk: {"cagr": 0.11840161561499385, "ann_vol": 0.19273410875938637, "sharpe": 0.6773746773828577, "sharpe_excess": 0.6050548524667713, "max_drawdown": -0.3132429404948289, "total_return": 0.8480311047509155, "turnover": 6.149090166863952, "n_trades": 3480}
doubled_linear_cost: {"cagr": 0.11630362207384803, "ann_vol": 0.1927282062229631, "sharpe": 0.6676431053917057, "sharpe_excess": 0.5953206322288441, "max_drawdown": -0.31328690546840565, "total_return": 0.829085467312966, "turnover": 6.140138546085376, "n_trades": 3485}
IS: {"cagr": 0.11836022663504409, "ann_vol": 0.19273324791459748, "sharpe": 0.677184700973211, "sharpe_excess": 0.6048645017326735, "max_drawdown": -0.31324390620589304, "total_return": 0.8476558019660776, "turnover": 6.140450084535544, "n_trades": 3473}
BENCHMARK IS (rolling equal slices): {"cagr": 0.10021712030569252, "ann_vol": 0.19347914381730894, "sharpe": 0.5907343041909635, "sharpe_excess": 0.5186954314966102, "max_drawdown": -0.3159264634981148, "total_return": 0.6890301505217549, "turnover": 5.700474620185804, "n_trades": 3830}
OOS: {"cagr": 0.06984360737540607, "ann_vol": 0.1298592391248143, "sharpe": 0.5850069981281748, "sharpe_excess": 0.22240482768806769, "max_drawdown": -0.1735121159330446, "total_return": 0.1832269126986512, "turnover": 6.564221048657088, "n_trades": 1604}
BENCHMARK OOS (rolling equal slices): {"cagr": 0.07590708825932335, "ann_vol": 0.12910874515229503, "sharpe": 0.631315938489264, "sharpe_excess": 0.26655313094175265, "max_drawdown": -0.16057194694291077, "total_return": 0.20000965727956888, "turnover": 6.1554901610409365, "n_trades": 1810}
FULL: {"cagr": 0.10297764641235418, "ann_vol": 0.17550833331659213, "sharpe": 0.6465892285447769, "sharpe_excess": 0.5081216617908256, "max_drawdown": -0.31324390620589304, "total_return": 1.1861960702900753, "turnover": 6.272786317985732, "n_trades": 5077}
BENCHMARK FULL (rolling equal slices): {"cagr": 0.09256711687398145, "ann_vol": 0.175894845718558, "sharpe": 0.5915816500394011, "sharpe_excess": 0.45343975064307973, "max_drawdown": -0.3159264634981148, "total_return": 1.0268524920624702, "turnover": 5.84256798649959, "n_trades": 5640}
PARAM_COMBOS_TRIED: 5
```

## 主要问题

1. **中｜标的池事后固定。** 配置在全期使用同一份 ETF 名单，数据路径要求标的有连续完整的日线，策略缺少按当时可见产品动态入选、退出和处理清算的规则。README 已明确披露幸存者偏差，结果只支持对这组历史标的的评价。见 `config.yaml:2–8`、`strategy.py:39–65`、`strategy.py:131–143`、`README.md:46`。
2. **中｜样本外执行比较落后。** 滚动等分基准使用同一月度目标计算、执行期数与成交成本。优化策略在样本内的年化收益和夏普高于基准，样本外则年化收益及两种夏普均较低，最大回撤更深且换手更高。两条路径各自滚动持仓与现金，收益差异包含持仓暴露时机和成本，无法单独归因于状态预测或冲击节省。见 `strategy.py:251–271`、`strategy.py:291–360`、`strategy.py:410–421`、官方日志第 7–12 行。
3. **中｜开盘流动性及现金时点简化。** 成交按日线开盘价模拟，允许小数份额，并用同次卖出的净收入支付买入。现金分派按旧持仓于除息日开盘后记入现金，下一次开盘即可使用，可能早于实际派付日。佣金和滑点都从买卖两侧的开盘成交额按配置扣除，分别为 1 和 2 个基点。另扣决策时估计的冲击系数乘成交额平方。历史日均美元成交额与振幅只是冲击代理，缺少开盘容量、实际交收和逐笔校准。见 `config.yaml:9–12`、`config.yaml:27–29`、`strategy.py:189–225`、`strategy.py:291–340`、`README.md:27–28`、`README.md:50–51`。 [发行商分派记录](https://www.ssga.com/us/en/intermediary/resources/documents/etf-dividend-distributions)
4. **低｜执行期数并非完成保证。** 优化约束针对决策时估算的权重变化，开盘跳空或费用可使最后一笔买入缩量，切片耗尽后没有补单。README 第 26 行的“完成调整”应理解为计划期数，第 50 行已说明实际只能部分完成的可能性。另一个边界情况是，配置允许更长滞后或更多切片，尚未到期的计划在换月时会被直接清空。这次默认的一日滞后、十个切片在缓存中每月都有足够的交易日。见 `strategy.py:112–116`、`strategy.py:251–255`、`strategy.py:299–309`、`strategy.py:333–361`、`README.md:26`、`README.md:50`。

论文与实现的主要差异已在 README 披露。论文以状态切换下的组合清仓为案例，使用暂时及永久跨资产冲击、近似正交分解、动态规划及神经网络。本实现以行业 ETF 动量和条件协方差生成月度再平衡目标，滚动求解执行切片，冲击仅直接作用于该标的的成交成本。见 `README.md:7–13`、`README.md:48`、`strategy.py:229–288`。 [原论文](https://arxiv.org/pdf/2306.08809)

## 数据与滞后

- 行情仅取自免费的公开 Yahoo Finance 日线，经 `yfinance` 下载或从本地 CSV 加载。配置包含十只行业 ETF、状态参考 SPY 和绩效参考 BIL。代码无 CRSP、WRDS、PERMNO、加密资产抓取、付费数据接口、券商接口或真实订单提交路径。缓存下载时间戳与日志一致。见 `config.yaml:2–8`、`strategy.py:38–80`、`strategy.py:291–313`、`strategy.py:394–434`。 [Yahoo Finance 历史行情](https://finance.yahoo.com/quote/SPY/history/) · [yfinance 数据接口](https://github.com/ranaroussi/yfinance#legal-stuff)
- 样本内为 2018-01-02 至 2023-06-30，样本外为 2023-07-03 至 2025-12-31。主策略及基准各自连续运行，切分时延续持仓与决策状态。敏感性变体在构造指标前截断至样本内末日，默认配置独立用于全期运行。未发现代码按样本外结果选参。样本切分及初始规格属于回顾性研究设定。见 `config.yaml:5–8`、`strategy.py:388–417`、`README.md:24`、`README.md:37–47`。
- 决策输入为收盘后使用的日线和生效日分派数据。没有宏观、财报或指数成分发布字段。分派记录无公告时间，日线也无逐日历史版本，因此无法逐笔确定当时可见的公告或后续修订。代码不读 `Adj Close`，OHLC 使用 Yahoo 的拆分归一口径。拆分本身是每股单位变化，成交额和冲击估计仍要求价格、分派及成交量口径一致。见 `strategy.py:52–55`、`strategy.py:73–79`、`strategy.py:145–175`、`README.md:39–40`、`README.md:49`。 [yfinance 下载参数](https://ranaroussi.github.io/yfinance/reference/api/yfinance.download.html) · [发行商拆分公告](https://www.ssga.com/library-content/products/fund-docs/etfs/us/information-schedules/select-sector-spdr-fund-share-splits-faq.pdf)

## 第二遍：滞后与幸存者偏差

- 单独沿成交执行路径复读。交易循环先按已排定的计划在当日开盘成交，再读取当日收盘价记账和生成后续计划。正整数一日滞后由本次配置设定，成交时再次检查实际行索引间隔。未发现当日收盘信号在当日收盘成交，或当日收盘参与当日开盘量价计算。见 `config.yaml:10`、`strategy.py:112–116`、`strategy.py:329–361`。
- 在缓存已列出的日期内，行情字段要求有限数值，代码没有前填或后填报价。波动率阈值只用前一日及更早的波动率，状态转移只用决策日已经观测到的相邻状态，协方差与冲击估计的窗口也止于决策日。未来状态由已估转移矩阵推算，BIL 只在输出表和绩效统计中使用。未发现未来标签参与决策。日线经供应商事后归档，分派仅以生效日对齐，缺少公告可得时点与修订历史。见 `strategy.py:131–175`、`strategy.py:179–225`、`strategy.py:363–372`、`README.md:39`、`README.md:49`。
- 官方缓存中十只标的自预热首日已有开收盘报价，未见上市前补价。XLRE 成立于 2015-10-07，早于预热，XLC 成立于 2018-06-18，配置始终未纳入。策略使用 ETF 自身历史行情，未按事后指数成分重建标的池。全期固定名单及完整历史要求仍受幸存者偏差影响，代码未提供当时可用的选池凭据或退市处理。见 `config.yaml:2–8`、`strategy.py:39–65`、`strategy.py:131–146`、`README.md:46`。 [XLRE 发行商资料](https://www.ssga.com/library-content/products/factsheets/etfs/us/factsheet-us-en-xlre.pdf) · [XLC 发行商资料](https://www.ssga.com/us/en/intermediary/etfs/state-street-communication-services-select-sector-spdr-etf-xlc)

## 成交数量检查

**PASS。** 决策日 `t` 收盘后，用当时收盘价及组合净值计算现有权重、目标剩余差额和本期交易权重，再按 `trade_weights * value / close` 换算成计划份额，保存至 `t+1` 的计划。该计划开盘执行时，卖出份额按已有持仓上限截取，买入最多执行原定份额，现金不足时仅凭当日开盘价、可用现金及既定费率同比例缩减。成交金额也是实际份额乘开盘价。成交日收盘仅在开盘成交完成后用于估值和下一份计划。策略与等分基准共用这条路径。见 `strategy.py:251–255`、`strategy.py:291–313`、`strategy.py:329–361`、`strategy.py:410–412`。

## 参数敏感性

- **状态与目标。** 状态由 SPY 的 21 日波动率和过去 252 个波动率值的 0.70 分位定义，状态和冲击估计窗口为 252 日。状态收缩先验为 35 日，转移伪计数为 1，协方差收缩为 0.25。月度目标用 126 日动量，动量缩放为 0.35，目标风险系数为 4.0，总投资权重为 98%，单只上限为 25%。状态阈值和窗口改变时，状态标签及条件统计会一起改变，动量与权重上限则影响待执行的目标。见 `config.yaml:14–25`、`strategy.py:159–163`、`strategy.py:179–248`。
- **执行与成本。** 默认十个切片、滞后一日、执行风险系数 12.0、冲击系数 0.20、初始资金 500 万美元。风险系数越高，模型越重视尽早缩小目标差额。冲击系数与组合市值共同决定二次成本的相对权重。佣金、滑点与可用现金会影响实际成交。见 `config.yaml:9–12`、`config.yaml:27–34`、`strategy.py:251–281`、`strategy.py:291–309`。
- **官方样本内证据。** `PARAM_COMBOS_TRIED: 5` 含默认、等分基准和三组样本内变体。执行风险系数从 12 改为 9 或 15 时，样本内年化收益、波动率和最大回撤均只小幅变化。佣金和滑点同时加倍时，样本内年化收益及夏普下降。冲击系数、资金规模、切片数、滞后、状态阈值和动量窗口均无扰动记录。默认策略相对基准的表现由样本内领先转为样本外落后，现有证据只支持执行风险系数的局部样本内稳定，无法支持执行优势在不同时段持续。判断仅依据官方日志与代码，本会话未新增试跑或选参。见 `strategy.py:401–422`、官方日志第 3–13 行。

## 建议

1. 保留默认配置和官方基准结果，报告中同时列出两个样本段的相对表现。后续若需归因，将状态依赖与执行调度分别做对照，候选规格仅用样本内信息确定。
2. 若要评价可推广的行业 ETF 选池规则，保存当时可见的上市、退出和清算信息，按预先固定的入选规则重建历史资产池。用公告时点核对分派信号，按实际派付日管理现金，并核对拆分前后的美元成交量口径。
3. 将 README 的十日表述明确为计划期数，并记录实际成交比例、未完成的目标差额以及佣金、滑点与冲击的分项金额。归档时保留官方日志摘要，并统一记载编排器工作目录、日志副本和审查文件名（`backtest_results.md:4–8`）。

