# REVIEW（Codex 自审）— 908_periodic_portfolio_selection_with_quasi
- 审查人：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）自审
- 说明：此次入库前审查为作者（Codex）自审，不是独立第三方审查。本次为单独的 Codex 会话，未编写此策略副本。
- 审查时间：2026-11-28 05:43:28 CET（Europe/Oslo）
- 结论：PASS
- 复跑：已回测。按编排器提供的记录，命令为 `cd /workspace/codex_runs/quant_burn/review_runs/908_periodic_portfolio_selection_with_quasi_self && /workspace/investment-system/strategies/.venv/bin/python strategy.py`，2026-11-28 05:39:46 CET（Europe/Oslo）开始，耗时 1 秒，退出码 0。日志为 `/workspace/codex_runs/quant_burn/review_runs/908_periodic_portfolio_selection_with_quasi_self/codex_rerun_logs/rerun_20261128_054016.log`，实算 SHA-256 为 `537e2673c324992ea6304031e9058a23d14c8f4ca4882127ac02b99f19d2f453`。本会话复用该正式日志。结果文档登记原目录的命令与日志路径，其摘要和日志正文与复用日志一致（`backtest_results.md:5–8`、`backtest_results.md:15–31`）。

## 数字核对

`backtest_results.md:15–31` 与正式日志逐字节相同，涵盖样本内稳健性、正式策略、基准和 `RESULTS_JSON`。分段输出与 JSON 对应字段相同。策略样本内 132 笔、样本外 88 笔，合计 220 笔，与文档所列全样本笔数一致（`backtest_results.md:9`）。每个标的仅在净成交额超过舍入阈值时计笔数，程序要求两段均有模拟成交（`strategy.py:169–177`、`strategy.py:240–242`、`strategy.py:310–311`）。以下为日志原文。

```text
IS {"cagr":0.06845084718559469,"ann_vol":0.09465486181697387,"sharpe":0.7469691597923901,"sharpe_excess":0.7214765036847256,"max_drawdown":-0.19351847234802988,"total_return":0.8127357859615421,"turnover":3.4922771606003504,"n_trades":132}
BENCHMARK IS {"cagr":0.0733579820498449,"ann_vol":0.08775211122508712,"sharpe":0.8507559806632895,"sharpe_excess":0.8225542349544332,"max_drawdown":-0.11291554992114472,"total_return":0.8889188612329133,"turnover":0.27994317260744894,"n_trades":216}
OOS {"cagr":0.14063884299195206,"ann_vol":0.181585085374472,"sharpe":0.8158495788721021,"sharpe_excess":0.6765420471456354,"max_drawdown":-0.33722737548690185,"total_return":1.5068594435371105,"turnover":6.365753142775018,"n_trades":88}
BENCHMARK OOS {"cagr":0.11333354393195427,"ann_vol":0.11677725544261383,"sharpe":0.9780005964428438,"sharpe_excess":0.7613680616926113,"max_drawdown":-0.20320192113878743,"total_return":1.116591148865072,"turnover":0.23857528021616706,"n_trades":168}
FULL {"cagr":0.09944427886919249,"ann_vol":0.13950907341782187,"sharpe":0.7495960524748383,"sharpe_excess":0.6606933416342932,"max_drawdown":-0.33722737548690174,"total_return":3.5442738236753826,"turnover":4.749065860557462,"n_trades":220}
BENCHMARK FULL {"cagr":0.09066261017484423,"ann_vol":0.10146770602270956,"sharpe":0.9062487117631223,"sharpe_excess":0.7836380911304034,"max_drawdown":-0.20320192113878743,"total_return":2.9980689426098412,"turnover":0.2618498598319379,"n_trades":384}
PARAM_COMBOS_TRIED: 7
```

## 主要问题

1. **中｜事后选择基金和样本外切点。** SPY、SHY 和 BIL 为固定存续基金。文档披露了基金事后选定和历史结束后设定切点。样本外结果仅说明这组基金在该历史切分中的表现，无法消除选样偏差（`config.yaml:2–8`、`README.md:43`）。
2. **中｜分配款提前再投入。** 模拟在除息日开盘把分配折成额外份额，遇调仓可立即出售这些份额，增加可用预算。发行方分列除息日和支付日，后者可能更晚。代码也缺少分配金额的公告时间及历史版本，无法逐笔确认快照里的金额在当时开盘已知（`strategy.py:95–113`、`strategy.py:157–158`、`strategy.py:214–219`、`README.md:46–47`）。[iShares SHY 分配记录](https://www.ishares.com/us/products/239452/shy-ishares-1-3-year-treasury-bond-etf) · [SEC 除息与派付说明](https://www.investor.gov/introduction-investing/investing-basics/glossary/ex-dividend-dates-when-are-you-entitled-stock-and)
3. **中｜开盘成交和摩擦模型简化。** 手续费为单边 2 bps，滑点为单边 3 bps，均按买卖名义额扣减。滑点体现为现金扣费。模拟允许分数份额和调仓内净额结算，并假设能按开盘价定量且成交。盘口、成交冲击、部分成交、交收时差和税费均未建模，README 已披露。信号中的成本用前收盘权重近似，实际模拟成本按开盘成交额扣减（`config.yaml:18–21`、`strategy.py:143–149`、`strategy.py:156–177`、`strategy.py:180–182`、`README.md:27`、`README.md:46`）。
4. **低｜日期完整性检查有缺口。** 检查了日期排序、唯一性和区间端点，并拒绝已有行中缺失的必需价格。若数据源把某个交易日整行漏掉，现有检查可放行，月首调仓或交易日滞后可能偏移（`strategy.py:85–106`、`strategy.py:185–197`、`strategy.py:212–219`）。
5. **低｜配置类型校验有缺口。** `lag_sessions: 1.0` 可通过数值范围检查，却不能作为情景切片下标。正式配置使用整数 `1`（`config.yaml:19`、`strategy.py:139–142`、`strategy.py:246–255`）。
6. **低｜论文图号可写得更精确。** 默认偏好参数对应图 1(a)，图 1(b) 使用另一参考倍数。代码沿用论文推论 5.2 中天真决策者的延续价值思路，用历史 ETF 情景、离散多头网格和月度再优化构建季度评估近似。README 已披露与论文连续时间定价核模型及均衡求解的差异。代码对情景取普通均值，和 README 对两项开源参考仅作方法借鉴的表述相符（`config.yaml:13–17`、`strategy.py:118–153`、`strategy.py:183–209`、`README.md:9–20`、`README.md:48`）。[论文推论 5.2 与图 1](https://arxiv.org/html/2410.18240v1) · [cptopt 效用源码](https://raw.githubusercontent.com/cvxgrp/cptopt/master/cptopt/utility.py) · [VFI Toolkit 准双曲折现入口](https://raw.githubusercontent.com/vfitoolkit/VFIToolkit-matlab/master/ValueFnIter/FHorz/ValueFnIter_Case1_FHorz.m)

## 数据与滞后

- 运行入口唯一的外部数据路径是通过 `yfinance.download` 读取 Yahoo Finance 免费公开的 ETF 日线及分配，已有缓存时直接读取。缓存文件名与配置派生的键一致，文件头的抓取时间与正式日志一致。正式配置只使用 SPY、SHY 和 BIL，未接入 CRSP、WRDS、PERMNO、付费数据或加密货币数据，也无券商接口或实际下单代码（`strategy.py:28–31`、`strategy.py:43–68`、`strategy.py:95–115`、`strategy.py:262–279`、`config.yaml:2–3`）。[Yahoo Finance 公开历史行情](https://finance.yahoo.com/quote/SPY/history/) · [yfinance 项目文档](https://ranaroussi.github.io/yfinance/)
- 默认以月首交易日的前一交易日收盘为信号截点，下一交易日开盘模拟成交。BIL 仅进入超额 Sharpe 计算。模型输入不含宏观数据、财报或指数成分。分配时点和历史修订仍影响数据可用性（`strategy.py:95–115`、`strategy.py:194–222`、`strategy.py:226–238`、`README.md:36–37`、`README.md:47`）。
- 样本内为 2010-01-04 至 2018-12-31，样本外为 2019-01-02 至 2025-12-31。正式路径连续运行，样本外承接持仓和滚动历史。六个敏感性变体的输入均截在样本内，代码按预设配置单独计算正式结果，没有按样本外表现选择参数。README 所述扰动与截断实验属于作者自查记录，本会话依据代码和正式日志核查（`config.yaml:4–8`、`strategy.py:90–93`、`strategy.py:281–308`、`README.md:25`、`README.md:34–38`）。

## 第二遍：滞后与幸存者偏差

- **前视。** 单独沿数据、情景窗口、信号、成交、收盘估值重读。收益用当日与前一日数据递推。必需行情缺失会报错，无报价前填充或回填。`fillna(1.0)` 初始化首行总收益因子，资本利得字段的缺值按零处理。默认 `lag_sessions=1`，若以 `t` 表示成交日，权重输入切片右端排除 `t`，情景终点及历史收益标签最晚到 `t−1` 收盘。`t` 日开盘执行，收盘只在成交后估值，供后续信号使用。未发现同收盘成交、报价填充前视或标签泄漏。分配额缺公告时戳，且模型提前使用未到账款项，仍有时点限制（`strategy.py:95–115`、`strategy.py:124–153`、`strategy.py:194–222`、`config.yaml:19`）。
- **幸存者偏差。** SPY 和 SHY 在热身前已经成立。BIL 在正式回测前已成立，代码从首个回测交易日的前一交易日起要求 BIL 数据完整。未用上市前报价。组合使用 ETF 自身历史行情，无按现今指数名单回建持仓的路径。代码假定固定基金贯穿所需区间，缺失必需行情会报错，无退市清算、替补或逐日可用的选池规则。基金在当时已存在，事后挑选这一组存续基金仍构成偏差（`config.yaml:2–8`、`strategy.py:95–115`、`strategy.py:262–279`、`README.md:43`）。[State Street SPY 基金资料](https://www.ssga.com/us/en/intermediary/etfs/state-street-spdr-sp-500-etf-trust-spy) · [iShares SHY 基金资料](https://www.ishares.com/us/products/239452/shy-ishares-1-3-year-treasury-bond-etf) · [State Street BIL 基金资料](https://www.ssga.com/us/en/individual/etfs/state-street-spdr-bloomberg-1-3-month-t-bill-etf-bil)

## 成交数量检查

**PASS。** 成交日先用开盘价和该日分配额折算原持仓，再把开盘价传给 `fill_at_open`。函数用开盘估值和现金确定预算，二分求扣费后的可投资金额，按「可投资金额 × 目标权重 ÷ 开盘价」计算目标份额，再减原份额得净成交量，乘同一开盘价得成交额。成交数量、成交额及成交后份额均未读取成交日收盘或之后的价格。当日收盘在成交之后才用于净值计算。分配额的时点限制见上文（`strategy.py:156–177`、`strategy.py:204–212`、`strategy.py:214–222`）。

## 参数敏感性

主要参数为回看 1,260 个交易日、每月按 21 个交易日估计、SPY 权重从 0 至 100% 取 5 个百分点的步长、季度评估与月度调仓、`α=0.5`、损失厌恶 `k=1.25`、参考倍数 `γ=1`、`β=0.4`、年折现率 `δ=0.3`、滞后 1 个交易日，以及单边手续费 2 bps、滑点 3 bps（`config.yaml:9–21`、`strategy.py:124–153`、`strategy.py:180–209`）。

- 正式参数的样本内 CAGR 为 6.85%，Sharpe 为 0.747。回看改为 1,008 日时为 7.22% 和 0.741，改为 1,512 日时降至 4.89% 和 0.561。样本表现对历史窗口明显敏感，且重叠情景共享大量收益观测（`backtest_results.md:18–19`、`backtest_results.md:24`、`strategy.py:132–142`）。
- `β=0.25` 和 `β=0.55` 的样本内 CAGR 为 6.64% 和 6.75%。`β=1` 时为 7.03%，年化换手由正式参数的 3.49 倍降至 1.56 倍。三倍摩擦时为 6.90%，换手降至 1.49 倍。摩擦同时改变信号评分和成交扣费，因此这组结果不能估计固定路径的纯费用效应。现有样本内比较不足以说明准双曲折现带来独有优势（`backtest_results.md:20–24`、`strategy.py:145–153`、`strategy.py:180–182`）。
- 日志没有覆盖网格、月长、参考倍数、曲率、损失厌恶、年折现率或成交滞后的扰动。离散网格在候选得分接近时可能跳仓。延续价值分母接近零时会放大估计误差，任一候选不满足收敛条件会终止计算。样本外策略 CAGR 高于 60/40 基准，同时 Sharpe 较低、最大回撤更深。评估仅采用正式日志及静态代码，未追加参数试算（`backtest_results.md:17–27`、`strategy.py:130–137`、`strategy.py:151–153`）。

## 建议

1. 后续研究预先登记标的规则与样本切点，纳入当时可用的 ETF、退市和清算处理，并用交易所日历检查整日缺行。
2. 将应收分配与可用现金分开，以公告时点核查金额，在派付后才允许现金再投资。保留同一市场数据快照用于对照。
3. 保留正式规格和 60/40 基准。在样本内预先设定后续稳健性比较，分别检查固定持仓路径的扣费影响和重新优化的影响，并持续对照换手、Sharpe 与最大回撤。
