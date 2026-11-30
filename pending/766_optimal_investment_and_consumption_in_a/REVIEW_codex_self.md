# REVIEW（Codex 自审）— 766_optimal_investment_and_consumption_in_a

- 审查人：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）自审
- 说明：此次入库前审查为作者（Codex）自审，不是独立第三方审查。
- 审查时间：2026-11-27 19:48:55 CET（Europe/Oslo）
- 结论：PASS
- 复跑：复用编排器提供的官方复跑，本审查会话未另跑。命令为 `cd /workspace/codex_runs/quant_burn/review_runs/766_optimal_investment_and_consumption_in_a_self && /workspace/investment-system/strategies/.venv/bin/python strategy.py`。开始于 2026-11-27 19:44:22 CET（Europe/Oslo），耗时 5 秒，退出码 0。日志为 `/workspace/codex_runs/quant_burn/review_runs/766_optimal_investment_and_consumption_in_a_self/codex_rerun_logs/rerun_20261127_194534.log`，实算 SHA-256 为 `ae4ac333c25b7904d1805f3de0560ffa491dc3a2c0ad09376a6ffa6c665f95d9`。哈希、日志正文和成交笔数与 `backtest_results.md:6–9、15–33` 一致。`backtest_results.md:5、7` 记载原策略目录，编排器提供的复跑工作目录为审查副本。审查副本内的 `logs/run_20261127_194422.log` 与所供日志逐字节相同。

## 数字核对

`backtest_results.md:15–33` 与官方复跑日志逐字节一致。分段和基准指标也与末行 `RESULTS_JSON` 逐字段一致。样本内 43 个、样本外 61 个交易日有模拟成交，全期合计 104 个。脚本在成交名义额非零时计数，样本内外各有成交才会正常退出（`strategy.py:182–197、318–319`）。

```text
DATA_FETCHED_AT: 2026-11-27T18:40:57.057668+00:00
DATA_SOURCES: SPY=2026-11-27T18:40:56.813722+00:00 ^IRX=2026-11-27T18:40:57.057668+00:00
PRICE_ADJUSTMENT: Yahoo split-adjusted OHLC, ex-date distributions reinvested at the open
CALIBRATION_LAST_OPEN: 2009-12-01
MODEL_ANNUAL_VOL_CUTOFFS: [0.13271040463009692, 0.20793763397878132]
MODEL_STATES_OBSERVATIONS: [43, 42, 43]
MODEL_SPY_WEIGHTS: [1.0, 0.8845822519131696, 0.385041029728696]
ROBUSTNESS: IS only, official specification fixed in config.yaml
  default {"cagr": 0.11942116208872483, "ann_vol": 0.12396844042158764, "sharpe": 0.9723121934334581, "sharpe_excess": 0.9563087714093158, "max_drawdown": -0.1622260827924792, "total_return": 1.4624354003449491, "turnover": 0.6887072617432585, "n_trades": 43}
  risk_aversion=1.5 {"cagr": 0.12606795588821243, "ann_vol": 0.13322145649539152, "sharpe": 0.9582012937689979, "sharpe_excess": 0.943304962439767, "max_drawdown": -0.17312112294307636, "total_return": 1.5816831272185323, "turnover": 0.5046687102699581, "n_trades": 14}
  risk_aversion=2.5 {"cagr": 0.11179704742028665, "ann_vol": 0.11295894102051032, "sharpe": 0.9949648071463766, "sharpe_excess": 0.9774084846352076, "max_drawdown": -0.1477132821572832, "total_return": 1.3316116038786867, "turnover": 0.8832980730792402, "n_trades": 43}
  myopic {"cagr": 0.11987148670779174, "ann_vol": 0.12482328336768743, "sharpe": 0.9697327303145354, "sharpe_excess": 0.9538384977596206, "max_drawdown": -0.16385942832883293, "total_return": 1.4703595152057332, "turnover": 0.6777068108525646, "n_trades": 43}
  cost_and_slippage_x3 {"cagr": 0.11865048492516257, "ann_vol": 0.12395387342937303, "sharpe": 0.9668536744980597, "sharpe_excess": 0.9508483188548348, "max_drawdown": -0.16318142841464645, "total_return": 1.448925798933777, "turnover": 0.688497686601192, "n_trades": 43}
PARAM_COMBOS_TRIED: 5
IS: {"cagr": 0.11942116208872483, "ann_vol": 0.12396844042158764, "sharpe": 0.9723121934334581, "sharpe_excess": 0.9563087714093158, "max_drawdown": -0.1622260827924792, "total_return": 1.4624354003449491, "turnover": 0.6887072617432585, "n_trades": 43}
OOS: {"cagr": 0.10284593293491075, "ann_vol": 0.15581127174089401, "sharpe": 0.706578420463565, "sharpe_excess": 0.5395913698154219, "max_drawdown": -0.3120151322590835, "total_return": 1.184113579220377, "turnover": 0.8625926360991766, "n_trades": 61}
FULL: {"cagr": 0.11110675871830435, "ann_vol": 0.1407679995128332, "sharpe": 0.8191993199005064, "sharpe_excess": 0.7197568566767052, "max_drawdown": -0.3120151322590835, "total_return": 4.378238595846368, "turnover": 0.7756067368500557, "n_trades": 104}
BENCHMARK (SPY buy and hold, full): {"cagr": 0.1398168658586174, "ann_vol": 0.17208569615860667, "sharpe": 0.8469309352610578, "sharpe_excess": 0.7655712646408234, "max_drawdown": -0.3372273754869103, "total_return": 7.082709586088469, "turnover": 0.06259295799416395, "n_trades": 1}
RESULTS_JSON: {"strategy": "766_optimal_investment_and_consumption_in_a", "data_range": "2010-01-04..2025-12-31", "is": {"cagr": 0.11942116208872483, "ann_vol": 0.12396844042158764, "sharpe": 0.9723121934334581, "sharpe_excess": 0.9563087714093158, "max_drawdown": -0.1622260827924792, "total_return": 1.4624354003449491, "turnover": 0.6887072617432585, "n_trades": 43}, "oos": {"cagr": 0.10284593293491075, "ann_vol": 0.15581127174089401, "sharpe": 0.706578420463565, "sharpe_excess": 0.5395913698154219, "max_drawdown": -0.3120151322590835, "total_return": 1.184113579220377, "turnover": 0.8625926360991766, "n_trades": 61}, "full": {"cagr": 0.11110675871830435, "ann_vol": 0.1407679995128332, "sharpe": 0.8191993199005064, "sharpe_excess": 0.7197568566767052, "max_drawdown": -0.3120151322590835, "total_return": 4.378238595846368, "turnover": 0.7756067368500557, "n_trades": 104}, "benchmark": {"cagr": 0.1398168658586174, "ann_vol": 0.17208569615860667, "sharpe": 0.8469309352610578, "sharpe_excess": 0.7655712646408234, "max_drawdown": -0.3372273754869103, "total_return": 7.082709586088469, "turnover": 0.06259295799416395, "n_trades": 1}}
```

## 主要问题

1. **中｜样本外解释与单一市场。** `config.yaml:2–10`、`strategy.py:246–248、290–312`、`README.md:25、40`。脚本用早期数据校准并冻结权重表，但规则在回顾历史后提出，且只研究已持续存续的美国大盘 ETF。样本外是时间切分的历史留出。默认超额 Sharpe 从 IS 的 0.9563 降至 OOS 的 0.5396。全期默认策略的 CAGR 和超额 Sharpe 均低于同费率 SPY 买入持有，波动与最大回撤幅度也较低。日志只列全期基准（官方日志第 15–19 行）。
2. **中｜开盘执行与现金流近似。** `strategy.py:76–105、175–195、239–242`、`config.yaml:19–20`、`README.md:26–27、40`。每次调仓按绝对成交名义额扣手续费 2 bps 和滑点 3 bps，买卖两侧都扣，基准走同一成交函数（`strategy.py:311`）。以开盘价定量并按同一开盘价记成交，使用固定摩擦和可分割份额。除息日开盘即把原持有份额的分派再投资，提前于实际付款。国库券报价折算的现金收益为代理值。这些假设限制了对实际执行和现金收益的推断。
3. **低｜缺失交易日可能静默改变调仓时点。** `strategy.py:50–55、109–117`、`README.md:26`。程序按相邻行情行识别换月，并以行数计算滞后。校验覆盖日期顺序、重复、数值和区间两端，未与交易所日历核对内部缺行。若月末或月初行情缺行，可能提早取信号或延后模拟成交。这里记录的是代码缺口，官方日志未报告该情形。
4. **低｜运行记录中的路径口径。** `backtest_results.md:5–8`。文档列出原策略目录的命令和日志路径。本审查依据编排器所给的副本运行命令及同哈希日志，路径差异不构成数值差异。
5. **低｜论文改编的适用边界。** `README.md:7–18`、`strategy.py:121–165`。README 对取用范围的描述与代码相符。论文及作者代码求解连续时间无限期投资与消费，本脚本只求解有限期终值 CRRA 配置，不计算消费率。相关 R 复现的滞后波动和逆方差方法供参考，本脚本也不使用其因子数据或缩放公式。未发现会改变本次门槛结论的来源描述偏差。 [论文修订稿](https://arxiv.org/pdf/2509.09452) · [作者数值实现](https://raw.githubusercontent.com/flogut/optimal-consumption/main/README.md) · [相关 R 复现](https://raw.githubusercontent.com/kkg98/volatility-managed-portfolios/master/volatility_managed_portfolios.R)

## 数据与滞后

- 策略只读取或通过 yfinance 获取 Yahoo Finance 免费公开日线。SPY 使用开盘、收盘及公司行动，`^IRX` 使用收盘折价收益率。入口硬性限定这两个代码，数据缺缓存时唯一取数分支为 `yf.Ticker(...).history(...)`。两份缓存的抓取时间与日志相符。未发现 CRSP、WRDS、PERMNO、付费接口、加密货币取数、券商接入或下单代码（`config.yaml:2–4`、`strategy.py:26–48、246–257、306–322`）。 [yfinance 历史行情文档](https://ranaroussi.github.io/yfinance/reference/yfinance.price_history.html) · [Yahoo Finance 的 ^IRX 历史报价](https://finance.yahoo.com/quote/%5EIRX/history/)
- SPY 月末收盘及已生效的公司行动进入截至当日的滚动波动率，目标权重最早用于下一交易日开盘。`^IRX` 按成交日之前至少一个日历日的报价向后查找，超过离截止日十个日历日的容许距离就报错。它是市场报价，没有额外的宏观数据发布序列。缓存只保留交易日期和整批抓取时间，逐条首次发布时间与后续修订无法由该快照复原（`strategy.py:30–48、74–117、239–245、267–271`）。
- 校准上限是 2009-12-31，最后一个完整校准标签的终点是 2009-12-01 开盘，早于首个 IS 信号。IS 为 2010–2017 年，OOS 为 2018–2025 年。分位点、联合情景和默认权重表冻结，OOS 承接 IS 的现金和仓位。程序逐日比对只到 IS 末日的默认模拟与全期轨迹的 IS 前缀（`config.yaml:5–10`、`strategy.py:121–141、259–271、290–312`；官方日志第 4、19 行）。

## 第二遍：滞后与幸存者偏差

- **前视。** 单独沿行情 → 信号 → 目标 → 成交重读。滚动窗口止于信号收盘，月份比较只用日期，配置要求至少滞后一行，且目标生成强制信号日早于成交日。期初价格指数的累计收盘项先做 `shift`，成交后的当日收盘仅进入估值和后续信号。月末识别仍受行情缺行限制（`strategy.py:100–117、179–198、239–245、267–271`）。
- **填充、标签和发布。** 逐行检查缓存日期，每个 SPY 行均有符合滞后及容许距离的历史 `^IRX` 实际报价，没有向未来取值的回填，SPY 成交价也没有沿用前日报价。下一期开盘回报和下一状态只在校准切片配对，评估期目标只读历史波动状态和冻结权重。分派取除息日字段；这是日线口径审查，缺少原始发布时点档案（`strategy.py:70–105、121–141、253–271`）。
- **幸存者。** 固定标的只有当时已上市的 SPY。发行人列示其成立和上市均为 1993-01-22，早于行情起点，样本内连续使用同一 ETF，未使用成立前合成行情或退市后报价。脚本不按当前成分股或存续名单回填历史，也无依赖未来成分资格的筛选条件。事后指定持续存续的 SPY 仍有市场与标的选择偏差，程序无通用的退市替换规则（`config.yaml:2–10`、`strategy.py:246–256`、`README.md:40`）。 [State Street 的 SPY 基金与上市资料](https://www.ssga.com/us/en/intermediary/etfs/state-street-spdr-sp-500-etf-trust-spy)

## 成交数量检查

**PASS。** 成交日先用历史报价折算现金利息并按当日开盘价处理除息，再以 `shares * row.open` 计算已有股票市值。目标金额缺口按开盘组合价值确定，扣费后的买卖名义额受开盘股票市值与现金约束，份额增量为 `notional / row.open`（`strategy.py:74–97、175–193`）。`row.close` 第一次用于本轮组合计算是在份额与现金更新后的收盘估值，`previous_value` 仅作收益分母。当天或更晚的收盘价不参与成交名义额、份额或目标后剩余仓位的计算。基准也使用同一函数（`strategy.py:195–198、311`）。

## 参数敏感性

- 主要参数为 60 个交易日波动窗口、以校准期三分位划分的三个状态、12 个月递推期、风险厌恶系数 2.0、4% 年度相对现金溢价、月频调仓、信号滞后 1 个交易日、收益率滞后 1 个日历日以及 2 bps 手续费、3 bps 滑点（`config.yaml:11–24`、`strategy.py:109–140、235–244`）。
- 官方日志五组均在 IS 比较，只有默认配置进入 OOS。风险厌恶系数从 2.0 改为 1.5 或 2.5 时，IS CAGR 分别从 11.94% 变为 12.61% 或 11.18%，超额 Sharpe 分别从 0.9563 变为 0.9433 或 0.9774。系数 1.5 的成交日数从 43 降至 14，说明成交行为对该参数较敏感。单月递推的 IS 超额 Sharpe 为 0.9538，接近默认。摩擦乘三后为 0.9508，CAGR 为 11.87%，在这组固定摩擦压力下变动较小（官方日志第 8–16 行；`strategy.py:273–304`）。
- 更大的不确定性在 4% 溢价、波动窗口、分位点和校准期选择。溢价直接设定各状态的情景均值，低波动状态权重触及 100% 上限，每个状态只有 42–43 个校准转移样本，波动跨过阈值会离散改变目标权重。官方五组未扰动这些设定，也未比较不同滞后。现有日志足以描述已做的比较及覆盖缺口，本会话未追加探测、改参或按 OOS 选值（`strategy.py:125–140、153–165、267–279`；官方日志第 5–14 行）。

## 建议

- 按默认配置归档为已回测的历史研究，保留官方日志哈希与副本执行路径，并统一运行记录的路径口径。
- 后续复核优先用交易所日历检测内部缺行，再用付款日记账、开盘后可观察价格和流动性假设检验执行影响。若扩展敏感性分析，事先冻结候选的窗口、阈值和溢价，只在校准与 IS 范围选择，并保留固定的 OOS 区间。
