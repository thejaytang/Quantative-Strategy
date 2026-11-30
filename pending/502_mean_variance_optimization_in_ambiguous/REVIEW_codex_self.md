# REVIEW（Codex 自审）— 502_mean_variance_optimization_in_ambiguous

- 审查人：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）自审
- 说明：此次入库前审查为作者（Codex）自审，不是独立第三方审查。本会话未编写该策略副本。
- 审查时间：2026-11-27 09:10:25 CET（Europe/Oslo）
- 结论：待修
- 复跑：已回测。编排器执行 `cd /workspace/codex_runs/quant_burn/review_runs/502_mean_variance_optimization_in_ambiguous_self && /workspace/investment-system/strategies/.venv/bin/python strategy.py`，2026-11-27 08:59:59 CET 开始，耗时 2 秒，退出码 0。日志路径为 `/workspace/codex_runs/quant_burn/review_runs/502_mean_variance_optimization_in_ambiguous_self/codex_rerun_logs/rerun_20261127_085959.log`，SHA-256 为 `ee57bde183c034bd62721a96f9857fb79f60b5a7f87e345365c6befd34bba2c3`，与 `backtest_results.md` 一致。

## 数字核对

对复跑日志重算 SHA-256，并与副本内的原始运行日志 `logs/run_20261127_085730.log` 逐字节比较，两者相同。`backtest_results.md:15–33` 的日志块与复跑日志逐字一致，涵盖样本内（IS）、样本外（OOS）、全样本、SPY 基准及参数结果。`backtest_results.md:9` 的 266 笔与日志一致，样本内 154 笔、样本外 112 笔。代码按单只 ETF 的模拟净成交计数，净成交额占净值的比例超过数值容差才计入，见 `strategy.py:194–217`、`strategy.py:239–240`。下列为复跑日志原文。

```text
IS: {"cagr": 0.048057514640000853, "ann_vol": 0.13389900057314766, "sharpe": 0.41824776689013327, "sharpe_excess": 0.40071643764615134, "max_drawdown": -0.23101824303934182, "total_return": 0.525640093355336, "turnover": 7.5604976483596715, "n_trades": 154}
BENCHMARK_IS (SPY): {"cagr": 0.11400372535804593, "ann_vol": 0.1491130817770952, "sharpe": 0.8000977169512804, "sharpe_excess": 0.7836274382484624, "max_drawdown": -0.19348889035096983, "total_return": 1.6420905418816965, "turnover": 0.11125179459740095, "n_trades": 1}
OOS: {"cagr": 0.07323996311371195, "ann_vol": 0.15326763422502243, "sharpe": 0.5390448048659143, "sharpe_excess": 0.3740632836356421, "max_drawdown": -0.26022463986579103, "total_return": 0.6402077534723187, "turnover": 8.585277678573176, "n_trades": 112}
BENCHMARK_OOS (SPY): {"cagr": 0.17179610488780406, "ann_vol": 0.19775764179874988, "sharpe": 0.9029496820132282, "sharpe_excess": 0.7749494733445031, "max_drawdown": -0.3371727370591736, "total_return": 2.0339713615618122, "turnover": 0.0, "n_trades": 0}
FULL: {"cagr": 0.05900237627919558, "ann_vol": 0.14267829113041425, "sharpe": 0.47410005153144497, "sharpe_excess": 0.3873351800228213, "max_drawdown": -0.2602246398657917, "total_return": 1.5023667101296554, "turnover": 8.008711578075319, "n_trades": 266}
BENCHMARK_FULL (SPY): {"cagr": 0.13893109016354477, "ann_vol": 0.17207631736210435, "sharpe": 0.8439510834842338, "sharpe_excess": 0.771651305715056, "max_drawdown": -0.3371727370591735, "total_return": 7.0160270387223775, "turnover": 0.06259295799416395, "n_trades": 1}
PARAM_COMBOS_TRIED: 8
```

## 主要问题

1. **高｜样本外用到了事后补入的利率。** `strategy.py:109–123` 读取最新版本历史值，`strategy.py:130–134` 按观测日滞后。缓存中的 2020-08-19 DGS3MO 经两交易日滞后后被视为 2020-08-21 收盘已知，并用于截至 2020-08-24 的现金收益和相应的 ETF 超额收益（`data_cache/fred_a8bcb9f949888668.csv:3163–3165`、`data_cache/yfinance_1761aa653cd240b2.csv:3183–3186`、`strategy.py:253–258`）。ALFRED 的 2020-08-24 版本该观测仍为空，2020-08-25 版本已有该值。美联储在 2020-08-26 公告中说明该日国债数据曾漏发并已补入。按策略声明的数据来源，固定滞后在这一实际案例中提前使用了数据。对汇总指标的影响未单独量化。 [ALFRED 8 月 24 日版本](https://alfred.stlouisfed.org/graph/alfredgraph.csv?id=DGS3MO&cosd=2020-08-18&coed=2020-08-25&vintage_date=2020-08-24) · [ALFRED 8 月 25 日版本](https://alfred.stlouisfed.org/graph/alfredgraph.csv?id=DGS3MO&cosd=2020-08-18&coed=2020-08-25&vintage_date=2020-08-25) · [美联储 H.15 更正公告](https://www.federalreserve.gov/feeds/H15.html)
2. **中｜成交数量依赖成交日收盘价。** 目标权重在前一交易日确定（`strategy.py:175–190`），但模拟先用成交日收盘总收益重估旧仓位和净值，再反算扣费后的精确成交额，并按该收盘完成调仓（`strategy.py:194–217`）。成交额和对应份额因此依赖最终收盘估值，无法按同一口径在收盘竞价前锁定。`README.md:24–25`、`README.md:37` 交代了名义执行时点和摩擦，仍需披露这一精确调权假设。
3. **中｜固定标的池有幸存者偏差。** `config.yaml:2–4` 固定名单，`strategy.py:103–107`、`strategy.py:282–290` 要求预热期及全样本的现有日期行都有各标的有效报价，个别标的缺价时报错。`README.md:34` 已披露按现今存续且有历史的产品挑选。历史上的逐期候选范围无法由现有规则重建。
4. **低｜交易日历依赖报价行。** `strategy.py:80–89`、`strategy.py:103–107` 可发现重复日期和已存在行中的坏值。若供应商漏掉整个交易日，检查仍可能通过，月末信号及滞后会按剩余行计算（`strategy.py:130–134`、`strategy.py:175–190`）。未据此认定本次行情缓存漏行。
5. **低｜策略标识多了一个空格。** `config.yaml:1` 和 `README.md:1` 使用 `502_ mean_variance_optimization_in_ambiguous`。该标识随 `strategy.py:323–330` 原样写入 `RESULTS_JSON`，目录和结果文件标题使用无空格的标识。

## 数据与滞后

- 数据调用仅有 yfinance 从 Yahoo Finance 获取 ETF 日线，以及从 FRED 公开 CSV 获取 DGS3MO（`strategy.py:18–21`、`strategy.py:92–127`）。两处均为免费公开取数。代码无 CRSP、WRDS、PERMNO、加密货币数据抓取、券商接口或真实下单逻辑。复跑沿用已有缓存，抓取时间见复跑日志第 1–2 行。 [yfinance 文档](https://ranaroussi.github.io/yfinance/index.html) · [FRED DGS3MO](https://fred.stlouisfed.org/series/DGS3MO)
- 按 `config.yaml:12–16`，月末信号滞后一交易日。DGS3MO 正向沿用既有观测，移位为两个交易日的假定发布时间再加一日，使现金收益区间使用区间起点收盘时假定可用的值（`strategy.py:130–134`、`strategy.py:275–288`）。H.15 通常按工作日发布，历史上周报另有日更，例外日期须按当时版本处理。 [H.15 发布说明](https://www.federalreserve.gov/releases/h15/about.htm) · [2016 年历史发布说明](https://www.federalreserve.gov/releases/h15/20160307/) · [H.15 公告](https://www.federalreserve.gov/feeds/H15.html)
- 成本 2 bps、滑点 3 bps，合计 5 bps，按各 ETF 买卖名义金额的绝对值扣减，SPY 基准首次建仓同样承担摩擦，与 README 一致。固定扣率概括了成本和滑点，成交价和成交数量仍受收盘模拟假设限制（`README.md:24–26`、`README.md:37`、`strategy.py:205–217`、`strategy.py:261–265`、`strategy.py:312–316`）。
- 样本内为 2010-01-04 至 2018-12-31，样本外从 2019 年首个交易日至 2025-12-31，沿用此前持仓和当时已经积累的滚动数据。正式变体止于样本内，默认值从配置读取，运行路径没有用样本外指标选择参数（`config.yaml:6–10`、`strategy.py:244–258`、`strategy.py:297–320`）。论文发表晚于整个回测，分割是事后历史样本的时间切分（`README.md:23`、`README.md:34`）。 [arXiv 论文记录](https://arxiv.org/abs/2606.11318)
- README 对原论文的关系描述与实现相符。论文式（10）分别加权两项方差，第 4.1 节图 5 含 `α=-1, β=-3` 的算例。代码实现 README 描述的月度多头二次规划，利用不重叠窗口做贝叶斯漂移更新，并按 `γ=-2α`、`η=-2β` 写入两项惩罚（`README.md:10–16`、`strategy.py:137–172`、`strategy.py:185–190`）。 [论文全文](https://arxiv.org/pdf/2606.11318)

## 第二遍：滞后与幸存者偏差

- **信号与成交。** 单独沿 `strategy.py:253–258` → `strategy.py:175–190` → `strategy.py:194–217` 重读。月末 t 的价格信号只使用截至 t 收盘的收益窗口，按延迟在 t+1 收盘调仓。t+1 的价格收益先归入旧持仓，新权重从此后生效。未见同日收盘信号在同一收盘成交或使用未来收益标签。t+1 的最终收盘价仍用于计算同一收盘的成交大小。
- **报价与利率。** ETF 缺价检查和 `pct_change(fill_method=None)` 未填补个别日的报价。调整收盘用于相邻价格之比，共同比例的后复权因子会抵消，供应商对历史涨跌的修订仍可能留在快照中。利率的 `ffill` 只把较早观测沿用到后续日期，可用性缺口来自对最终版历史按日期移位，2020-08-24 的实际错位见主要问题第 1 项（`strategy.py:95–118`、`strategy.py:130–134`、`strategy.py:285–290`）。
- **同期标的池。** 五只配置产品及 BIL 均在 2008 年预热前已成立，缓存从预热期即有全部报价，未见使用成立前价格或读取事后指数成分名单。模型直接持有 ETF，SPY 自身的成分变化通过基金价格反映。固定存续名单及全期报价要求依赖事后信息，样本路径没有处理清盘或退市的机制（`config.yaml:2–10`、`strategy.py:103–107`、`strategy.py:282–290`、`README.md:34`）。 [SPY](https://www.ssga.com/se/en_gb/institutional/etfs/state-street-spdr-sp-500-etf-trust-spy) · [EFA](https://www.ishares.com/us/literature/fact-sheet/efa-ishares-msci-eafe-etf-fund-fact-sheet-en-us.pdf) · [IEF、TLT](https://www.ishares.com/us/literature/brochure/ishares-product-list-en-us.pdf) · [GLD](https://www.ssga.com/us/en/institutional/etfs/spdr-gold-shares-gld) · [BIL](https://www.ssga.com/us/en/individual/etfs/state-street-spdr-bloomberg-1-3-month-t-bill-etf-bil)

## 参数敏感性

主要参数是先验窗口 252 日、学习窗口 60 日、先验强度 60 日、决策期限 21 日、协方差收缩 0.10、市场风险厌恶 2、模糊厌恶 6，以及信号和利率的滞后、成本和滑点。模糊性惩罚直接含有厌恶参数与决策期限的乘积（`config.yaml:12–32`、`strategy.py:137–159`）。

正式日志的样本内测试覆盖学习窗口 45/75 日、市场风险厌恶 1.5/2.5、模糊厌恶 4/8 和将摩擦从 5 bps 提高至 10 bps（日志第 5–11 行）。本次在 `sensitivity/` 的临时副本上沿用相同缓存和计算函数，预先从配置里的样本内变体选定学习窗口两端、两类厌恶系数的上侧和成本压力情景。固定这五组后一次性查看三个区间，未据样本外结果选值。默认组全部策略指标与正式日志数值完全相同。下表四舍五入，每格为 CAGR / 相对 BIL 的超额夏普。

| 设定 | IS | OOS | 全样本 |
| --- | ---: | ---: | ---: |
| 默认 | 4.81% / 0.401 | 7.32% / 0.374 | 5.90% / 0.387 |
| 学习窗口 45 日 | 1.99% / 0.198 | 7.50% / 0.380 | 4.37% / 0.284 |
| 学习窗口 75 日 | 3.99% / 0.343 | 6.44% / 0.318 | 5.06% / 0.330 |
| 市场风险厌恶 2.5 | 4.83% / 0.408 | 7.39% / 0.380 | 5.95% / 0.394 |
| 模糊厌恶 8 | 4.79% / 0.402 | 7.44% / 0.382 | 5.94% / 0.392 |
| 成本 4 bps，滑点 6 bps | 4.41% / 0.372 | 6.87% / 0.346 | 5.48% / 0.359 |

- **IS。** 方向稳定，所有变体的 CAGR 和超额夏普为正，且均低于正式 SPY 基准。学习窗口缩至 45 日时两项指标明显下降。
- **OOS。** 相对正式 SPY 基准较低的 CAGR、波动率和超额夏普在测试范围内持续。学习窗口缩至 45 日时，最大回撤由默认的 −26.02% 扩大到 −31.17%，而 CAGR 略升。样本内学习窗口的结果排序未延续到样本外。
- **全样本。** 相对正式 SPY 基准较低的 CAGR、波动率和超额夏普持续。学习窗口对绝对收益和回撤有实质影响。提高所测风险厌恶参数的影响较小，摩擦加倍使三个区间的 CAGR 和超额夏普都下降。先验窗口、先验强度、期限、收缩比例、执行滞后及参数交互未测。所有变体共享同一利率快照，修正发布时点后的稳定性尚无测试结果。

## 建议

1. 按历史首发及修订可用时点对齐 DGS3MO。缺报期间只能沿用当时已发布的值。用 2020-08-19 漏报案例检查现金收益和滚动超额收益，再以固定配置重跑三段结果。
2. 用独立交易日历确定月末和滞后。补充一项成交假设对照，在竞价前按可见报价锁定份额，再用实际收盘价和摩擦模拟成交，披露与当前精确调权假设的差异。
3. 用可按当时信息执行的 ETF 纳入规则并纳入清盘处理，或明确把结论限定在现有固定标的池。用同一标识对齐目录、配置和输出，重跑后同步结果文件与日志。
