# REVIEW（Codex 自审）— 777_bayesian_optimization_for_cvar_based_por

- 审查人：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）自审
- 说明：此次入库前审查为作者（Codex）自审，不是独立第三方审查。本审查会话未编写该策略副本。
- 审查时间：2026-11-27 19:54:36 CET（Europe/Oslo）
- 结论：PASS
- 复跑：沿用编排器在审查副本中的官方复跑。命令 `cd /workspace/codex_runs/quant_burn/review_runs/777_bayesian_optimization_for_cvar_based_por_self && /workspace/investment-system/strategies/.venv/bin/python strategy.py`。开始于 2026-11-27 19:50:02 CET（Europe/Oslo），耗时 45 秒，退出码 0。日志 `/workspace/codex_runs/quant_burn/review_runs/777_bayesian_optimization_for_cvar_based_por_self/codex_rerun_logs/rerun_20261127_195050.log`，实算 SHA-256 `f4a2faaa7d7727bdf41983c7e8d69eda6380bb13ac13192441e06fd9e73c1162`。日志正文、指标及哈希与 `backtest_results.md:8–31` 一致。`backtest_results.md:5–7` 的运行目录和日志位置指向原目录，复跑命令和日志位置来自编排器提供的记录。本会话没有重跑。

## 数字核对

`backtest_results.md:15–31` 与复跑日志的 17 行正文逐字节一致。本地副本中的 `logs/official_backtest.log` 和 `logs/run_20261127_195002.log` 也有相同的 SHA-256。样本范围为 2009-01-02 至 2025-12-31。样本内 782 笔与样本外 491 笔合计 1273 笔，与 `backtest_results.md:9` 相符。这些是发生持仓增减的 ETF 级模拟成交，按 `strategy.py:272–278` 计算。SPY 买入持有基准记录 1 笔入场成交。

```text
DATA_FETCHED_AT: 2026-11-27T18:44:42+00:00
PRICE_ADJUSTMENT: yfinance split-adjusted OHLC; distributions reinvested at ex-date open; auto_adjust=False
ROBUSTNESS (IS only)
default: {"cagr": 0.011950453569355979, "ann_vol": 0.036036160438100324, "sharpe": 0.34769404285037425, "sharpe_excess": 0.3279461784670675, "max_drawdown": -0.10295978179259047, "total_return": 0.1126839533902475, "turnover": 42.05109313223758, "n_trades": 782}
alpha=0.925: {"cagr": 0.008418522134815642, "ann_vol": 0.03659239709722624, "sharpe": 0.2474039031148031, "sharpe_excess": 0.22751097536663026, "max_drawdown": -0.12106750652064402, "total_return": 0.07826121226768801, "turnover": 39.97001683611387, "n_trades": 742}
alpha=0.975: {"cagr": 0.012271134204770329, "ann_vol": 0.03621031298468594, "sharpe": 0.3549510130000189, "sharpe_excess": 0.3350988790432002, "max_drawdown": -0.10874054827775947, "total_return": 0.11585719189736787, "turnover": 42.34980267404251, "n_trades": 771}
return_band_fraction=0.05: {"cagr": 0.012899066139312687, "ann_vol": 0.03593546919933775, "sharpe": 0.37464227132402317, "sharpe_excess": 0.3548973238006783, "max_drawdown": -0.10220745076995308, "total_return": 0.12209408390398324, "turnover": 41.440218793866556, "n_trades": 782}
return_band_fraction=0.15: {"cagr": 0.011248911614004875, "ann_vol": 0.03601852775373148, "sharpe": 0.3285912270021462, "sharpe_excess": 0.30879159577406917, "max_drawdown": -0.1027641279411926, "total_return": 0.10576991720215312, "turnover": 39.915578444989556, "n_trades": 748}
exact_cvar_no_upper_band: {"cagr": 0.014647852232344327, "ann_vol": 0.0286010191382452, "sharpe": 0.5227481939431565, "sharpe_excess": 0.4977761345341876, "max_drawdown": -0.05762051015877123, "total_return": 0.13962739642983268, "turnover": 28.412367150249196, "n_trades": 526}
OPTIMIZER_COUNTS: {"rebalances": 204, "reserve_only": 4, "return_screens": 8756, "cvar_evaluations": 4346}
LOOK_AHEAD_CHECK: close-only trailing windows; lagged open sizing; ex-date actions at open; split-adjusted ratios; truncated default IS re-run matches; variants end at IS cutoff
PARAM_COMBOS_TRIED: 6
IS: {"cagr": 0.011950453569355979, "ann_vol": 0.036036160438100324, "sharpe": 0.34769404285037425, "sharpe_excess": 0.3279461784670675, "max_drawdown": -0.10295978179259047, "total_return": 0.1126839533902475, "turnover": 42.05109313223758, "n_trades": 782}
OOS: {"cagr": 0.031239890479566323, "ann_vol": 0.035631189299658916, "sharpe": 0.8812089403396416, "sharpe_excess": 0.20018190139432843, "max_drawdown": -0.07925137577958818, "total_return": 0.2782404570381656, "turnover": 28.12733345793805, "n_trades": 491}
FULL: {"cagr": 0.020976904098330307, "ann_vol": 0.03584699625328603, "sharpe": 0.5970826591256542, "sharpe_excess": 0.26826434623287004, "max_drawdown": -0.10295978179259047, "total_return": 0.422277645120553, "turnover": 70.17842659017563, "n_trades": 1273}
BENCHMARK (SPY buy and hold): {"cagr": 0.1471616273694496, "ann_vol": 0.17899525218648338, "sharpe": 0.8568882489056618, "sharpe_excess": 0.7903588282505031, "max_drawdown": -0.33722737548691084, "total_return": 9.27366851276752, "turnover": 0.9995002498750623, "n_trades": 1}
RESULTS_JSON: {"strategy": "777_ bayesian_optimization_for_cvar_based_por", "data_range": {"start": "2009-01-02", "end": "2025-12-31"}, "is": {"cagr": 0.011950453569355979, "ann_vol": 0.036036160438100324, "sharpe": 0.34769404285037425, "sharpe_excess": 0.3279461784670675, "max_drawdown": -0.10295978179259047, "total_return": 0.1126839533902475, "turnover": 42.05109313223758, "n_trades": 782}, "oos": {"cagr": 0.031239890479566323, "ann_vol": 0.035631189299658916, "sharpe": 0.8812089403396416, "sharpe_excess": 0.20018190139432843, "max_drawdown": -0.07925137577958818, "total_return": 0.2782404570381656, "turnover": 28.12733345793805, "n_trades": 491}, "full": {"cagr": 0.020976904098330307, "ann_vol": 0.03584699625328603, "sharpe": 0.5970826591256542, "sharpe_excess": 0.26826434623287004, "max_drawdown": -0.10295978179259047, "total_return": 0.422277645120553, "turnover": 70.17842659017563, "n_trades": 1273}, "benchmark": {"cagr": 0.1471616273694496, "ann_vol": 0.17899525218648338, "sharpe": 0.8568882489056618, "sharpe_excess": 0.7903588282505031, "max_drawdown": -0.33722737548691084, "total_return": 9.27366851276752, "turnover": 0.9995002498750623, "n_trades": 1}}
```

## 主要问题

1. **中｜固定基金池有事后选择和幸存者偏差风险。** `config.yaml:2–4` 写死名单，`strategy.py:76–83` 要求标的在整段期间提供完整字段。代码没有退市清算或替换规则，材料也没有样本起点时锁定该名单的记录。`README.md:42` 已披露此风险。结论限于指定基金池的历史回放。
2. **中｜除息日开盘即将尚未到账的分配计入头寸。** `strategy.py:96–105, 260–274, 286–291` 将旧持仓分红及资本利得分配视为开盘再投资，换仓时可动用这部分头寸价值，手续费和滑点只对随后与目标头寸的差额计提。`README.md:25–26, 42` 披露了再投资时点和固定成本假设。现金到账时差、开盘撮合和市场冲击可能改变实际结果。
3. **低｜行情完整性检查可漏掉所有标的共同缺失的交易日。** `strategy.py:76–83` 检查日期顺序、重复值、起止覆盖及已有行的有限值，`strategy.py:224–241` 再把行情索引当作交易日历。若供应商共同漏掉一个交易日，信号窗口和换仓日可能偏移。本次未独立核对完整交易日历。
4. **低｜报告路径和输出标识有元数据差异。** `backtest_results.md:5–8` 使用部署目录和日志路径，官方复跑使用审查副本。原样复制的日志正文与哈希一致。另有 `config.yaml:1` 的策略标识在 `777_` 后多一个空格，经 `strategy.py:389–395` 进入 `RESULTS_JSON`，与目录名不同。

论文与实现的核心结构一致。`strategy.py:150–201` 保留双高斯过程、按上下沿加权的期望改进，以及收益过筛后再计算 CVaR。`README.md:9–13` 说明了从股票及期权数值实验改为固定 ETF 池滚动历史情景、从连续优化改为有限候选搜索的差异。论文算法 2 的迭代计数在 CVaR 评估后递增，这里的 `proposals` 对所有提案计数（`strategy.py:178–197`），因此搜索预算的口径有别。见 [论文第 4–5 节](https://arxiv.org/html/2503.17737v1#S4)。

`README.md:17–20` 所举对照与代码分工相符。公开笔记本按损失第 5 百分位取其上方均值，本策略对最坏损失做尾部加权（`strategy.py:116–121`）。精确 CVaR 对照的阈值和松弛变量与 PyPortfolioOpt 的形式一致（`strategy.py:204–221`）。QuantConnect 示例使用 PredictNow，本策略的入口没有该依赖（`strategy.py:13–31, 319–356`）。见 [公开实验笔记本](https://github.com/m-rachman/Bayesian-Optimization-for-CVaR-based-Portfolio-Optimization/blob/main/experimentation.ipynb)、[PyPortfolioOpt 源码](https://github.com/PyPortfolio/PyPortfolioOpt/blob/main/pypfopt/efficient_frontier/efficient_cvar.py)和 [QuantConnect 示例源码](https://raw.githubusercontent.com/QuantConnect/HandsOnAITradingBook/master/08%20AI%20for%20Risk%20Management%20and%20Optimization/01%20Conditional%20Portfolio%20Optimization%20Applied/main.py)。

## 数据与滞后

- 唯一行情来源是免费公开的 Yahoo Finance 日线和公司行动。`strategy.py:37–40, 55–81, 328–350` 通过 `yfinance` 请求配置中的基金，缓存含开盘、收盘、分红、资本利得分配和拆股。本次复跑日志中的取数时间与副本缓存首行一致。入口没有 CRSP、WRDS、PERMNO、加密资产数据、付费接口、券商接口或真实下单路径。成交只更新模拟头寸和现金（`strategy.py:260–295`）。见 [yfinance 项目文档](https://ranaroussi.github.io/yfinance/index.html)。
- 日线信号窗截止于信号日收盘，默认下一交易日开盘换仓（`config.yaml:11`，`strategy.py:224–255`）。旧仓承受隔夜价格变动，换仓后的头寸承受当日日内变动。单边佣金 2 bps、滑点 3 bps，按买卖金额的绝对值合计扣除成本。SPY 基准用相同开盘机制及入场成本（`config.yaml:12–13`，`strategy.py:260–295, 322–325, 375–376`，`README.md:25–27`）。
- 2007-06-01 起的行情用于预热，2009–2017 年为样本内，2018–2025 年为样本外（`config.yaml:5–9`）。变体只计算至样本内截止日，默认规格独立算出的样本内收益、换手和成交数与全期结果的对应部分逐日严格比对。样本外沿用原有头寸和固定参数，估计窗滚动前移（`strategy.py:334–340, 349–380`）。该断言覆盖程序内部的样本分离，材料不足以追溯研究者最初选定名单及默认值的时间。

## 第二遍：滞后与幸存者偏差

- **收盘、成交和标签。** 单独从行情构造重查至仿真。隔夜因子只使用当日开盘、当日除息分配和前收盘（`strategy.py:96–113`）。目标窗口切至 `signal_pos + 1`，成交日严格晚于信号日（`strategy.py:233–255`）。两个高斯过程的标签都由该窗内的收益情景计算（`strategy.py:159–180, 194–197`）。`strategy.py:286–293` 先完成开盘换仓，再用当日收盘计算收益。未发现同收盘成交或未来收益标签。
- **补值和发布滞后。** `strategy.py:65–81` 保留缺值供校验，未对报价做前向填充或用后日数据回填。信号没有宏观、财报或其他需另加发布滞后的输入。公司行动取自事后 Yahoo 快照，缓存没有逐事件公告时间或历史版本，无法逐笔确认开盘时点的可见性。代码假定按除息日开盘归属旧持仓并立即再投资（`strategy.py:96–113`，`README.md:26, 36–37`）。未来拆股若对比率两端作同倍数调整会抵消，供应商历史修订仍无法用单份快照排除。
- **上市、退市与成分。** 固定名单内所有标的在所附缓存的 2007-06-01 首日均有正的开盘和收盘价，直到 2025-12-31 的已记录日期都有报价。BIL 发行方列示成立于 2007-05-25。策略直接用基金行情，不读取今天的指数成分或倒填上市前行情。名单在当时已具备报价这一事实支持可实施性，不能证明当时已采用这些选择规则。名单只覆盖这批存续基金，遇到数据中断会报错，缺少退市处置（`config.yaml:2–6`，`strategy.py:76–83, 328–355`，`README.md:42`）。见 [BIL 发行方产品资料](https://www.ssga.com/us/en/intermediary/etfs/state-street-spdr-bloomberg-1-3-month-t-bill-etf-bil)。

## 成交数量检查

**PASS。** `strategy.py:104, 286–290` 先将前收盘头寸折算为本日开盘头寸。`strategy.py:260–274` 以该开盘价值、现金、滞后权重和费用求解换仓后的投入金额，再计算各 ETF 的开盘目标名义金额、绝对成交额和剩余现金。程序跟踪名义金额，隐含的目标份额等于该目标名义金额除以同一开盘价。只改变成交日收盘价时，这些开盘输入和成交数量保持一致。成交日收盘价首次作用于该日头寸是在 `strategy.py:291` 的日内估值，因子见 `strategy.py:105`。此处结论来自本会话对执行顺序和数据依赖的静态复查。

## 参数敏感性

- 主参数为每月换仓、252 个交易日窗口、CVaR 置信水平 95%、相对 BIL 的年化预期超额收益下限 4.0%、上沿幅度 10%（即上限 4.4%），以及 10 个初始带内点、128 个随机方向、20 次提案、种子 777。交易日滞后、费用和滑点也是收益假设（`config.yaml:10–26`，`strategy.py:142–158, 178–197, 224–248`）。
- 官方样本内日志的 `alpha=0.925` 和 `alpha=0.975` 对照显示，年化收益约为 0.84% 和 1.23%，默认约为 1.20%。把上沿幅度设为 5% 或 15% 时，年化收益分别约为 1.29% 和 1.12%。置信水平变化对这几组结果的影响更大。CVaR 只由窗口中最坏尾部及分位边界决定，滚动均值稍过收益门槛也可令配置从全 BIL 切换至带内组合。全期 204 次计划换仓中有 4 次全配 BIL（复跑日志第 4–10 行，`strategy.py:116–121, 142–168`）。
- 去上沿的精确 CVaR 对照在样本内的超额 Sharpe 约为 0.498，默认约为 0.328，累计换手也较低。该对照同时放宽可行域并改用线性规划，结果无法单独归因于带宽或搜索（复跑日志第 4、9 行，`strategy.py:204–221, 360–370`）。滚动窗口、下限、候选预算、种子和成本没有对应的扰动结果。现有证据支持对参数脆弱性保留判断，尤其是对 OOS 的影响。本审查只用官方日志和代码判断敏感性，未进行额外试跑或参数选择。

## 建议

- 与结果一并保留固定基金池的选择局限。若后续要评价基金池选择本身，使用当时可取得的名单和预先写定的纳入规则，并明确退市与无报价时的处理。
- 若后续研究要区分搜索方法和上沿的影响，可先在样本内用同一活跃区间的精确解做对照。预先固定窗口、收益门槛及成本的少量扰动，并记录公司行动公告和付款时点。
