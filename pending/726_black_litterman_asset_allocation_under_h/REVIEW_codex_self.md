# REVIEW（Codex 自审）— 726_black_litterman_asset_allocation_under_h

- 审查人：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）自审
- 说明：此次入库前审查为作者（Codex）自审，不是独立第三方审查。
- 审查时间：2026-11-27 19:31:01 CET（Europe/Oslo）
- 结论：PASS
- 复跑：编排器运行 `cd /workspace/codex_runs/quant_burn/review_runs/726_black_litterman_asset_allocation_under_h_self && /workspace/investment-system/strategies/.venv/bin/python strategy.py`。开始时间 2026-11-27 19:26:59 CET（Europe/Oslo），耗时 6 秒，退出码 0。复用该正式日志，审查会话未再次运行策略。日志路径 `/workspace/codex_runs/quant_burn/review_runs/726_black_litterman_asset_allocation_under_h_self/codex_rerun_logs/rerun_20261127_192708.log`，实算 SHA-256 为 `f1b18064627db1487bc3a417980571f44d36f64427981a7f0f8119c871395186`，与 `backtest_results.md:8` 一致。该文件第 5–7 行记录原策略目录命令及日志路径，所列开始时间、耗时、退出码与编排器记录一致。副本内的两个日志文件字节一致。

## 数字核对

`backtest_results.md:15–29` 的日志区块与复跑日志逐字节一致。逐项核对 IS、OOS、FULL、BENCHMARK 的八项指标与 `RESULTS_JSON` 一致，样本区间和稳健性行也一致。样本内 431 笔和样本外 351 笔单标的模拟成交合计 782 笔，与 `backtest_results.md:9` 一致。程序扣除费用并更新头寸，以金额变化超过开盘组合市值的 `1e-10` 计一笔，两个分段均确有模拟交易（`strategy.py:179–186`、`strategy.py:201–210`、`strategy.py:304–305`）。

```text
DATA_FETCHED_AT: 2026-11-27T18:23:10+00:00
PRICE_ADJUSTMENT: Yahoo split-normalized OHLC via yfinance with forward total-return adjustment from ex-date distributions reinvested at the open
ROBUSTNESS (IS only)
  skew_preference=0.25: {"cagr": 0.0553752260498972, "ann_vol": 0.1271080360139037, "sharpe": 0.48765804980795324, "sharpe_excess": 0.46856617488678093, "max_drawdown": -0.16829630576772092, "total_return": 0.622895364229286, "turnover": 4.685046965814378, "n_trades": 430}
  skew_preference=0.75: {"cagr": 0.05559191099530669, "ann_vol": 0.12702375932724155, "sharpe": 0.48951321559725675, "sharpe_excess": 0.47040842747863676, "max_drawdown": -0.16830516179389654, "total_return": 0.6258913809395203, "turnover": 4.677277071195863, "n_trades": 432}
  gaussian_bl: {"cagr": 0.04949290038938914, "ann_vol": 0.12774145181273963, "sharpe": 0.4421126819402733, "sharpe_excess": 0.42315690131929495, "max_drawdown": -0.16764524553330085, "total_return": 0.5434143616645908, "turnover": 4.483583396063843, "n_trades": 433}
  cost_and_slippage_x2: {"cagr": 0.05298828863426297, "ann_vol": 0.12707834616484048, "sharpe": 0.4699213057468016, "sharpe_excess": 0.4508346620503845, "max_drawdown": -0.1689032957405503, "total_return": 0.5902153436931195, "turnover": 4.681794550994363, "n_trades": 431}
PARAM_COMBOS_TRIED: 5
LOOK_AHEAD_CHECK: Signals use completed closes at least one session before the opening fill. Prices are split-normalized with ex-date distributions. The IS prefix matches exactly.
已回测 | 确有交易 | 待审查
IS: {"cagr": 0.05545699913977087, "ann_vol": 0.12707510530317967, "sharpe": 0.48836108902941067, "sharpe_excess": 0.46926423200871104, "max_drawdown": -0.16830073410067015, "total_return": 0.6240254313821414, "turnover": 4.682444403094294, "n_trades": 431}
OOS: {"cagr": 0.07305138880344408, "ann_vol": 0.12133251449138957, "sharpe": 0.6418602357057723, "sharpe_excess": 0.43363565206374755, "max_drawdown": -0.2359126834845504, "total_return": 0.6362799424391927, "turnover": 4.769790533799434, "n_trades": 351}
FULL: {"cagr": 0.06311658145056742, "ann_vol": 0.12458167781424322, "sharpe": 0.5536754149429549, "sharpe_excess": 0.4540245935382355, "max_drawdown": -0.23591268348454886, "total_return": 1.6573602393817701, "turnover": 4.72064748213034, "n_trades": 782}
BENCHMARK: {"cagr": 0.08204770732385236, "ann_vol": 0.09627581565559637, "sharpe": 0.8673871494459133, "sharpe_excess": 0.7380168437844642, "max_drawdown": -0.2349155259007546, "total_return": 2.52253534228591, "turnover": 0.33017561425191005, "n_trades": 1536}
RESULTS_JSON: {"strategy": "726_black_litterman_asset_allocation_under_h", "data_range": ["2010-01-04", "2025-12-31"], "is": {"cagr": 0.05545699913977087, "ann_vol": 0.12707510530317967, "sharpe": 0.48836108902941067, "sharpe_excess": 0.46926423200871104, "max_drawdown": -0.16830073410067015, "total_return": 0.6240254313821414, "turnover": 4.682444403094294, "n_trades": 431}, "oos": {"cagr": 0.07305138880344408, "ann_vol": 0.12133251449138957, "sharpe": 0.6418602357057723, "sharpe_excess": 0.43363565206374755, "max_drawdown": -0.2359126834845504, "total_return": 0.6362799424391927, "turnover": 4.769790533799434, "n_trades": 351}, "full": {"cagr": 0.06311658145056742, "ann_vol": 0.12458167781424322, "sharpe": 0.5536754149429549, "sharpe_excess": 0.4540245935382355, "max_drawdown": -0.23591268348454886, "total_return": 1.6573602393817701, "turnover": 4.72064748213034, "n_trades": 782}, "benchmark": {"cagr": 0.08204770732385236, "ann_vol": 0.09627581565559637, "sharpe": 0.8673871494459133, "sharpe_excess": 0.7380168437844642, "max_drawdown": -0.2349155259007546, "total_return": 2.52253534228591, "turnover": 0.33017561425191005, "n_trades": 1536}}
```

## 主要问题

1. **中｜基金池选择有幸存者偏差。** 固定池选自当前可取到完整历史的存续基金。代码未保存样本起点的候选名单或事前筛选规则，也未处理基金清盘、退市后的持仓退出或替换。早期已上市支持这些标的在当时可被选中，无法证明策略当时就会选中这组标的。该偏差已披露（`config.yaml:2–12`、`strategy.py:60–67`、`strategy.py:238–244`、`README.md:45`）。
2. **中｜样本外证据限于历史按时间切分。** 样本内为 2010-01-04 至 2018-12-31，样本外为 2019-01-02 至 2025-12-31，承接样本内末日头寸。代码对独立截断的样本内逐日结果做完全一致断言，候选变体只跑样本内，正式结果读取配置默认值。该断言无法证明配置在研究人员看到样本外结果之前已冻结。部分样本外日期早于论文在 2023 年公开，且基准只报告全期汇总，现有日志无法给出分段的同期基准比较（`config.yaml:13–17`、`strategy.py:271–302`、`README.md:29`、`README.md:41`）。[arXiv 提交记录](https://arxiv.org/abs/2310.12333)
3. **中｜开盘成交及分派再投资是理想化假设。** 回测读取各 ETF 的当日开盘价求数量，按同组开盘价计成交，再按成交额扣除摩擦成本。用已知开盘价计算后仍按原开盘价全部成交，依赖即时、足额成交假设。除息日开盘立即再投资也假定分派款当时可用。README 已披露分数份额、固定滑点及市场冲击、税费和分派到账时间的省略（`strategy.py:83–92`、`strategy.py:163–186`、`strategy.py:194–205`、`README.md:30–31`、`README.md:45`）。[SEC 除息日与分派说明](https://www.investor.gov/introduction-investing/investing-basics/glossary/ex-dividend-dates-when-are-you-entitled-stock-and)
4. **低｜整日缺行情可静默改变调仓日。** 数据检查覆盖重复日期、非有限值和首尾日期范围，未与交易所日历逐日比对。若数据源对所有标的同时漏掉同一交易日，月首成交可能顺延，回看窗也会少用该日。此为代码层面的缺口（`strategy.py:60–67`、`strategy.py:95–106`、`strategy.py:189–205`）。
5. **低｜README 中的部分回归检查缺少随附证据。** README 记载了同日收盘扰动、未来分派扰动和拆分缩放检查。现有脚本和正式日志可追溯的是样本内前缀断言，其他检查本次依据源码复查，无单独运行记录可供核对（`README.md:38–41`、`strategy.py:291–307`、复跑日志第 9 行）。

## 数据与滞后

- 行情来源为免费的 Yahoo Finance 公开日线和公司行动。唯一下载入口是 `yfinance.download`，请求配置中的八只基金及短票 ETF BIL，读取开盘、收盘、分派和拆分字段。审查副本中与请求键匹配的缓存覆盖预热至样本末日，其抓取时间与日志一致。执行路径无 CRSP、WRDS、PERMNO、加密资产数据、付费 API、券商接口或下单代码（`strategy.py:15–30`、`strategy.py:37–80`、`strategy.py:237–261`、`config.yaml:2–3`）。[Yahoo 历史数据说明](https://help.yahoo.com/kb/SLN2311.html) · [yfinance 下载接口](https://ranaroussi.github.io/yfinance/reference/api/yfinance.download.html)
- 每月交易以默认滞后一交易日的收盘信息生成权重，于下一交易日开盘模拟成交。买卖各按实际变动名义额计 2 个基点成本和 3 个基点滑点，合计直接扣减现金。政策权重基准使用相同模拟器和摩擦规则（`config.yaml:18–21`、`strategy.py:163–186`、`strategy.py:193–209`、`strategy.py:250–253`、`strategy.py:295`、`README.md:28–32`）。
- 论文第 2–4 节与 README 的方法介绍相符。代码沿用零阈值半正态冲击与高斯均值后验，按 README 所述使用 ETF、固定政策先验、滚动矩匹配、BIL 相对动量的绝对观点及仅做多的三阶矩效用。论文实证使用股票、市值先验、极大似然和固定均值及因子暴露的有效前沿。所列两个开源实现只作方法参考，执行代码不导入它们，期刊页面的代码和数据均为应请求提供（`strategy.py:22–26`、`strategy.py:95–160`、`README.md:7–24`）。[论文第 2–4 节](https://arxiv.org/pdf/2310.12333) · [期刊供应声明](https://link.springer.com/article/10.1007/s11579-025-00387-1) · [PyPortfolioOpt 源码](https://github.com/PyPortfolio/PyPortfolioOpt/blob/main/pypfopt/black_litterman.py) · [LEAN 源码](https://github.com/QuantConnect/Lean/blob/master/Algorithm.Framework/Portfolio/BlackLittermanOptimizationPortfolioConstructionModel.py)

## 第二遍：滞后与幸存者偏差

- **收盘信号和标签。** 单独沿调仓调用链重读。成交行索引为 `i` 时，默认切片 `close_rows[:i - lag + 1]` 的末行是 `i-1`。协方差、三阶矩、窗口中心化和动量都只用该切片，无未来收益标签或全样本拟合。成交用第 `i` 行开盘，第 `i` 行收盘仅进入成交后估值和当日收益统计（`strategy.py:95–134`、`strategy.py:199–211`、`strategy.py:249–253`）。
- **缺失值、复权及发布时间。** 行情未前填、后填或插值，出现非有限值时终止。分派因子按时间累乘，只用当日及此前的分派和开盘。后续拆分若只是对先前价格和分派作同倍数调整，会在历史收益比值及开盘名义额中抵消。信号不含财报、宏观序列或后来公布的指数名单。分派按除息日入账，缓存没有公告时间戳或历史版本，无法逐条查明当时公布金额与事后修订的差异。由此保留数据版本及分派入账假设的限制（`strategy.py:45–67`、`strategy.py:83–92`、`strategy.py:102–128`、`README.md:31`、`README.md:39–45`）。
- **基金资格。** 发行人资料显示池内标的及 BIL 均在 2008 年预热起点前成立，缓存自预热首日即覆盖全池。代码使用基金自身历史报价，无上市前回填、逐期成分查询或按今日指数成分重建历史。本次池内无退市路径，代码也无退市处理。固定名单当年可以持有，但以今日是否存续及历史是否齐备来确认入选属于事后筛选（`config.yaml:2–17`、`strategy.py:37–67`、`strategy.py:238–244`、`README.md:45`）。[State Street SPY](https://www.ssga.com/us/en/intermediary/etfs/state-street-spdr-sp-500-etf-trust-spy) · [State Street BIL](https://www.ssga.com/us/en/individual/etfs/state-street-spdr-bloomberg-1-3-month-t-bill-etf-bil) · [iShares 基金名单](https://www.ishares.com/us/products/etf-investments) · [GLD 基金资料](https://www.spdrgoldshares.com/usa/gld/) · [Vanguard VNQ](https://advisors.vanguard.com/investments/products/vnq/vanguard-real-estate-etf)

## 成交数量检查

**通过。** 调仓函数收到旧头寸、现金、滞后计算的目标权重、当日总回报口径开盘价和摩擦率。旧头寸按该开盘价计值，二分法求扣费后可分配的目标金额，目标份额为 `new_values / opens`，成交名义额为新旧开盘市值差的绝对值。开盘价的分派因子也仅依赖截至该开盘的输入。数量、名义额和成交后现金均未使用成交日收盘或后续价格。成交日收盘只在调仓返回后估值，`previous_value` 只用于收益计算（`strategy.py:83–92`、`strategy.py:163–186`、`strategy.py:199–211`）。

## 参数敏感性

- **主要参数。** 风险和动量窗口各 252 个交易日，按 21 日换算。协方差向对角收缩 20%，三阶矩向零收缩 50%，共同因子解释方差份额上限 50%。政策权重影响均衡先验与基准，风险厌恶系数 2.5、`tau=0.025`、月度观点误差标准差 1% 决定先验和观点更新。偏度偏好 0.50 与月度风险尺度 0.04 决定三阶矩惩罚或奖励，单标的目标权重上限 40%。执行参数包括月初调仓、一交易日信号滞后、成本及滑点（`config.yaml:4–12`、`config.yaml:18–38`、`strategy.py:95–160`、`strategy.py:193–205`）。
- **日志中的样本内对照。** 共 5 组，包含默认规格。偏度偏好 0.25 和 0.75 的 CAGR 分别约为 5.54% 和 5.56%，与默认 5.55% 接近，超额夏普也接近。高斯对照同时清零形状因子及偏度偏好，CAGR 约 4.95%，无法单独归因到效用中的偏度项。成本和滑点翻倍时 CAGR 约 5.30%。这些结果支持在已试的偏度偏好区间内变化较小，同时显示高换手使结果受摩擦影响（复跑日志第 3–8、11 行，`strategy.py:278–289`）。
- **脆弱性。** 窗口、观点置信度、收缩比例、权重上限和滞后均无正式对照。三阶矩对极端观测敏感，单因子和日频至月频的线性近似限制可外推性。全期策略的 CAGR 约 6.31%、超额夏普约 0.454，均低于政策基准的 8.20% 和 0.738。策略的双边年化换手约 4.72 倍，高于基准的 0.33 倍。样本外超额夏普低于样本内，且已有变体只覆盖样本内。当前证据不足以确认偏正态配置有持续增益（复跑日志第 11–14 行，`strategy.py:101–133`、`strategy.py:217–234`）。敏感性判断只使用正式日志和源码，未另跑探针或以样本外选参。

## 建议

- 以已回测的研究条目入库，保留固定基金池偏差、开盘成交假设和分派到账限制的披露，同时报告全期相对政策基准的结果。
- 后续研究可保存事前基金筛选规则和配置冻结记录，按历史交易所日历核对完整性，纳入退市处置，并按同一时间段报告样本内外的策略与基准。若补做敏感性，预先指定少量样本内变体，优先核对窗口、观点置信度与执行滞后。
- 随复现材料保存调仓数量的因果回归检查，覆盖改动成交日收盘、改动未来分派以及分派日或有开盘缺口的情形。
