# REVIEW（Codex 自审）— 748_performance_evaluation_of_equal_weight_p

- 审查人：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）自审
- 说明：此次入库前审查为作者（Codex）自审，不是独立第三方审查。当前审查会话与编写会话分开。
- 审查时间：2026-11-27 19:44:30 CET（Europe/Oslo）
- 结论：PASS
- 复跑：复用编排器提供的官方复跑日志，本会话未另跑策略。按编排器记录，命令为 `cd /workspace/codex_runs/quant_burn/review_runs/748_performance_evaluation_of_equal_weight_p_self && /workspace/investment-system/strategies/.venv/bin/python strategy.py`，开始于 2026-11-27 19:39:41 CET（Europe/Oslo），耗时 3 秒，退出码 0。日志路径为 `/workspace/codex_runs/quant_burn/review_runs/748_performance_evaluation_of_equal_weight_p_self/codex_rerun_logs/rerun_20261127_194009.log`。实算 SHA-256 为 `98fe96d3ab48c38872c0fb0d282eff7a87684be6443a19c79359a6cb9c3e4815`，与 `backtest_results.md:8` 一致。`backtest_results.md:5–7` 记载原目录的归档命令和路径，工作副本中对应的 `logs/run_20261127_193941.log` 与所给日志逐字节一致。数值一致，状态为已回测。

## 数字核对

`backtest_results.md:15–37` 的日志正文与复跑日志逐字节相同。另按字段核对了 `RESULTS_JSON` 内的默认策略 IS、OOS、全样本及等权基准全样本指标，均与对应行一致。默认策略在模拟中有实际仓位变动，IS 27 笔、OOS 40 笔、合计 67 笔，与 `backtest_results.md:9` 一致。笔数按超过开盘组合价值阈值的 ETF 买卖计，脚本对 IS 和 OOS 都要求成交笔数为正（`strategy.py:184–193`、`strategy.py:271–274`）。

```text
IS default: {"cagr": 0.1135614332447139, "ann_vol": 0.2114532969307062, "sharpe": 0.6144072254905542, "sharpe_excess": 0.5629396403007769, "max_drawdown": -0.4904137820924195, "total_return": 1.9280985653291487, "turnover": 0.6958433445912655, "n_trades": 27}
IS lookback_sessions=1134: {"cagr": 0.10623401141568456, "ann_vol": 0.2021531854690935, "sharpe": 0.6005582919979401, "sharpe_excess": 0.5467223416285174, "max_drawdown": -0.4888874468399581, "total_return": 1.7412464359280087, "turnover": 0.6515611880875865, "n_trades": 32}
IS lookback_sessions=1386: {"cagr": 0.09843608886720512, "ann_vol": 0.22722431008811828, "sharpe": 0.5269820905185391, "sharpe_excess": 0.4790848339368533, "max_drawdown": -0.5268805472278709, "total_return": 1.5542447940207014, "turnover": 0.573743034533546, "n_trades": 26}
IS extra_cost_bps=10: {"cagr": 0.11278660010707497, "ann_vol": 0.21142123073828917, "sharpe": 0.6111758090194014, "sharpe_excess": 0.5597002785570283, "max_drawdown": -0.4907130710711004, "total_return": 1.9078121779713215, "turnover": 0.6955274003476206, "n_trades": 27}
MAX_SHARPE IS: {"cagr": 0.1135614332447139, "ann_vol": 0.2114532969307062, "sharpe": 0.6144072254905542, "sharpe_excess": 0.5629396403007769, "max_drawdown": -0.4904137820924195, "total_return": 1.9280985653291487, "turnover": 0.6958433445912655, "n_trades": 27}
MAX_SHARPE OOS: {"cagr": 0.14958309298674188, "ann_vol": 0.2152872019104743, "sharpe": 0.7553714624498865, "sharpe_excess": 0.6552865819303182, "max_drawdown": -0.32546294640116147, "total_return": 3.0175588059453773, "turnover": 0.6041701887795303, "n_trades": 40}
MAX_SHARPE FULL: {"cagr": 0.13141817867072625, "ann_vol": 0.2133589922725881, "sharpe": 0.6855130355838291, "sharpe_excess": 0.6095325763747372, "max_drawdown": -0.4904137820924195, "total_return": 10.763808175814113, "turnover": 0.6500340991707323, "n_trades": 67}
MINIMUM_VARIANCE IS: {"cagr": 0.105394573631171, "ann_vol": 0.14056104485954063, "sharpe": 0.7833375755267905, "sharpe_excess": 0.705846213299224, "max_drawdown": -0.35292029136688463, "total_return": 1.7205406509111358, "turnover": 0.24569197514367927, "n_trades": 30}
MINIMUM_VARIANCE OOS: {"cagr": 0.08073134722136377, "ann_vol": 0.1490124041365334, "sharpe": 0.5958090422497655, "sharpe_excess": 0.45113393063513657, "max_drawdown": -0.31824509980587223, "total_return": 1.169575073358252, "turnover": 0.24917120311799779, "n_trades": 52}
MINIMUM_VARIANCE FULL: {"cagr": 0.09300075065103308, "ann_vol": 0.14483301472279841, "sharpe": 0.6866611239046008, "sharpe_excess": 0.5746464272668673, "max_drawdown": -0.35292029136688463, "total_return": 4.9024171822746325, "turnover": 0.24743055179393503, "n_trades": 82}
EQUAL_WEIGHT IS: {"cagr": 0.07742453089271928, "ann_vol": 0.19687635255831798, "sharpe": 0.4774164541694213, "sharpe_excess": 0.4221092521321396, "max_drawdown": -0.5292616785912017, "total_return": 1.106119629695355, "turnover": 0.17158417061226036, "n_trades": 90}
EQUAL_WEIGHT OOS: {"cagr": 0.12841908323938567, "ann_vol": 0.16966063355170277, "sharpe": 0.7974650337527184, "sharpe_excess": 0.6703962590356856, "max_drawdown": -0.3621112115438042, "total_return": 2.337758613469505, "turnover": 0.092453199405391, "n_trades": 90}
EQUAL_WEIGHT FULL: {"cagr": 0.10261184283268432, "ann_vol": 0.18376742911876764, "sharpe": 0.6237933538463191, "sharpe_excess": 0.5355329210865564, "max_drawdown": -0.5292616785912017, "total_return": 6.029718935012916, "turnover": 0.13204227802349677, "n_trades": 180}
PARAM_COMBOS_TRIED: 6
```

## 主要问题

1. **中｜公司行动按总回报近似入账。** 除息日开盘即把现金分派计入旧仓并视为再投资，省略从除息到实收的资金时差（`strategy.py:93–105`、`strategy.py:182–191`、`README.md:25`、`README.md:35`）。另核对工作副本缓存，2016-09-19 的 XLF 事件标在 `Stock Splits`，当日现金分派金额为零。基金公告记载的是向股东实物分派 XLRE 份额。代码使用 Yahoo 回溯调整后的价格衔接该事件。拆分校验只检查开盘跳变，模拟账本缺少 XLRE 收取与处置记录，因此无法凭账本重建该事件的组合回报（`strategy.py:93–105`、`strategy.py:178–196`）。本次年度调仓日的缓存行没有分派或拆分记录。 [基金公告](https://www.sec.gov/Archives/edgar/data/1064641/000119312516719418/R2.htm) · [基金税务表](https://www.ssga.com/library-content/products/fund-docs/etfs/us/tax-documents/US-Form-8937-XLF-Signed-New.pdf)
2. **中｜OOS 为历史时间切分。** 窗口内逐年重新估计权重，稳健性比较使用截断至 IS 的行情与利率，OOS 沿用 IS 期末持仓（`config.yaml:5–8`、`strategy.py:143–155`、`strategy.py:245–274`、`README.md:23`）。代码路径支持按时间隔离参数比较。当前资料无法证明规格在 OOS 开始前已冻结，也无法还原当时可见的行情版本。
3. **低｜交易日与缺报处理有边界。** 交易日由至少一只有收盘价的 ETF 行推断。若全部 ETF 同一交易日缺报，该日可能被静默跳过并改变年末信号或次年开盘日期。部分 ETF 缺报会中止。`^IRX` 沿用旧值没有过期上限（`strategy.py:65–78`、`strategy.py:143–149`、`strategy.py:245–249`）。这些是异常数据下的行为，未据此推定官方结果有遗漏。
4. **低｜README 的扰动检查缺少随附证据。** `README.md:29` 记载了收盘价、利率、拆分和 OOS 扰动检查。主脚本的直接证据是拆分连续性检查和默认 IS 路径与完整回测 IS 前缀逐日严格相等，官方日志没有单列所述扰动检查结果（`strategy.py:93–99`、`strategy.py:253–274`、`strategy.py:281–282`、`codex_rerun_logs/rerun_20261127_194009.log:20`）。

论文与实现的差异已在 `README.md:7–17` 披露。论文按印度 NSE 行业内的个股做随机权重比较，并用 2022 年末公布的部分成分排名参与同年对照。当前代码用美国行业 ETF 做跨行业配置，以 SLSQP 求解标准超额收益切点及最小方差组合，并按同一开盘及摩擦规则比较等权（`strategy.py:108–155`、`strategy.py:264–270`）。应按美国行业 ETF 的改编实验解读结果。 [论文第 3、4 节](https://arxiv.org/pdf/2309.13696)

## 数据与滞后

- 程序唯一的行情入口是 `yfinance` 的 Yahoo Finance 免费公开日线和公司行动，缓存仅含配置的九只行业 ETF 和三个月国库券报价 `^IRX`（`strategy.py:24–28`、`strategy.py:33–63`、`config.yaml:2–4`）。工作副本的缓存抓取时间与日志第 1 行一致。全路径无 CRSP、WRDS、PERMNO、付费数据 API、加密货币抓取、券商 API 或真实下单代码。成交由内存中的持仓与现金账本模拟（`strategy.py:159–196`）。 [yfinance 项目文档](https://ranaroussi.github.io/yfinance/) · [Yahoo Finance 的 ^IRX 历史报价](https://finance.yahoo.com/quote/%5EIRX/history/)
- 年末收盘后的信号用截至该收盘的日总回报和滞后 `^IRX`，默认下一个交易日开盘执行。`^IRX` 年化报价除以 100，日超额收益再按 252 日折算，组合现金余额不计息。ETF 公司行动采用历史除息日，公司公告和报价的原始发布时间不在缓存中（`strategy.py:46–49`、`strategy.py:93–105`、`strategy.py:143–155`、`strategy.py:199–209`、`strategy.py:245–251`）。
- 成本已扣除。每笔买卖按绝对成交金额扣 5 bps 费用和 5 bps 滑点。滑点作为现金扣减，求解在成交前预留两项摩擦。模拟以各 ETF 当日开盘价为买卖基准，允许分数份额和同步买卖。README 披露税费、市场冲击和资金规模约束的局限（`config.yaml:14–15`、`strategy.py:159–175`、`strategy.py:225–231`、`README.md:24–25`、`README.md:35`）。

## 第二遍：滞后与幸存者偏差

- **信号与标签。** 单独沿数据到成交路径复核。收益行用前收、当日开收盘和当日除息事件构造，`sample` 的右端止于信号行，优化器仅以历史日收益估计均值与协方差。目标只挂在 `signal_row + lag`，配置为下一交易日且代码拒绝小于 1 的滞后。开盘处理先于当日收盘估值，未发现同收盘信号同收盘成交或未来收益进入目标（`strategy.py:93–105`、`strategy.py:143–155`、`strategy.py:182–194`、`strategy.py:232–233`、`strategy.py:245–250`、`config.yaml:12`）。
- **填补与发布时间。** ETF 价格没有前填。`^IRX` 只从索引日或更早的已观测报价前填，再按 ETF 交易日向后移一行。缓存中各年度信号的上一交易日均有报价。该顺序未见向未来取值，但日线日期和抓取时间不足以核对历史首次发布时间或事后修订。普通拆分的统一单位在同一尺度的价格比率中抵消。现金分派的可支用时点仍按除息日假设（`strategy.py:41–78`、`strategy.py:93–105`、`strategy.py:245–251`、`config.yaml:13`）。
- **资产池。** 固定九只成分与 2004 年基金报告完整列示的发行系列一致，报告注明各基金 1998 年开始运作，早于行情预热与第一次建仓。该规则在建仓前即可应用，回测直接持有 ETF，未用事后指数成分重建个股仓位，也未按期末存续筛选。固定池排除了后续新增基金，且代码缺少退市现金结算分支，单只基金缺报时会报错。这限制了规则在其他资产池或未来退市情况下的适用性，未在这组样本发现按存续选样（`config.yaml:2–8`、`strategy.py:36–75`、`strategy.py:222–223`、`README.md:22`、`README.md:35`）。 [2004 年基金报告](https://www.sec.gov/Archives/edgar/data/1064641/000095013504002995/b50474stnvcsr.txt)

## 成交数量检查

**PASS。** 成交日先用 `（当日开盘＋除息分派）÷前收盘` 更新旧仓名义价值，并加入现金求开盘可用净值。`open_fill` 只用这个净值、开盘旧仓名义价值、此前生成的权重及费率，通过二分求扣除摩擦后可配置的总额。目标名义金额是该总额乘权重，买卖名义额取目标金额与旧仓价值之差的绝对值。若换算份额，使用成交日开盘价。成交日收盘价只在 `open_fill` 返回后通过 `closes / opens` 对新仓计值。固定该日开盘与上日状态，改动该日收盘价不改变当日目标名义金额、成交份额或剩余现金（`strategy.py:93–105`、`strategy.py:147–155`、`strategy.py:159–175`、`strategy.py:182–194`）。

## 参数敏感性

主要参数是 1,260 日回看、年度调仓、一交易日信号及利率滞后、单边合计 10 bps 摩擦，以及固定九只 ETF、长仓满配且无单只上限的约束。初始资金为 100,000，在分数份额和线性摩擦的模型下决定金额规模（`config.yaml:2–18`、`strategy.py:108–140`、`strategy.py:159–175`、`strategy.py:224–238`）。

仅采用官方日志的 IS 试验（第 4–7 行，以下数值四舍五入）。1,260 日默认规格的 CAGR 为 11.36%，超额夏普为 0.563，最大回撤为 −49.04%。缩到 1,134 日后，CAGR 为 10.62%，超额夏普为 0.547。延到 1,386 日后，CAGR 为 9.84%，超额夏普为 0.479，最大回撤扩大到 −52.69%。总摩擦由 10 提至 20 bps 时，CAGR 为 11.28%，超额夏普为 0.560。已测范围内对窗口的敏感性高于对线性成本的敏感性。最大夏普依赖历史均值与协方差，权重可集中。所有预期超额收益非正时，代码会满仓配置一只 ETF（`strategy.py:108–140`）。日志只覆盖两个邻近窗口及一档费用，调仓频率、滞后和资产池敏感性仍未知（`strategy.py:253–265`）。本会话没有新增试验或据 OOS 选择参数。

## 建议

- 在研究记录中保留现行规格与 IS 比较，注明 OOS 是回顾性的时间外切分。报告 OOS 时同时保留等权基准的风险调整指标。官方日志中最大夏普策略 OOS 的 CAGR 高于等权，超额夏普低于等权（日志第 9、17 行）。
- 后续归档时记录原始行情缓存哈希、报价时间和可获得的公司行动公告及支付日。以独立交易日历区分休市与整日缺报，记录过期利率报价，并明确实物分派的估值或处置规则（`strategy.py:41–78`、`strategy.py:93–105`、`strategy.py:245–251`）。
- 将 README 所述扰动检查的脚本或输出与审查材料关联，优先保留一个只改成交日收盘价、逐笔比较成交金额和剩余现金的回归检查（`README.md:29`、`strategy.py:178–194`）。
