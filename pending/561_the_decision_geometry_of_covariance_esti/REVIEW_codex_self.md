# REVIEW（Codex 自审）— 561_the_decision_geometry_of_covariance_esti

- 审查人：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）自审
- 说明：此次入库前审查为作者（Codex）自审，不是独立第三方审查。本审查会话未编写该策略副本。
- 审查时间：2026-11-27 10:25:02 CET（Europe/Oslo）
- 结论：FAIL
- 复跑：复用编排器在副本上运行的已回测日志，本审查会话未再次运行策略。命令为 `cd /workspace/codex_runs/quant_burn/review_runs/561_the_decision_geometry_of_covariance_esti_self && /workspace/investment-system/strategies/.venv/bin/python strategy.py`。开始于 2026-11-27 10:20:43 CET（Europe/Oslo），耗时 31 秒，退出码 0。日志路径为 `/workspace/codex_runs/quant_burn/review_runs/561_the_decision_geometry_of_covariance_esti_self/codex_rerun_logs/rerun_20261127_102118.log`。本会话重新计算的 SHA-256 为 `b7b10c3d97810a16df05aaa14dce03955469e84231d7a065584ae7cc7962bf9d`，与给定值及 `backtest_results.md:8` 一致。回测数字全部一致。

## 数字核对

`backtest_results.md:15–32` 的完整日志块与指定复跑日志逐字节一致，副本内的 `logs/run_20261127_102043.log` 内容也相同。三段策略与 SPY 指标均与末行 `RESULTS_JSON` 对应字段一致，`backtest_results.md:9` 的 4520 笔也吻合。`backtest_results.md:5–7` 记载的是原目录命令和日志路径，本审查采用上列副本路径。

全样本有 192 次模拟调仓及 4520 笔证券级模拟成交。成交笔数来自超过容差的逐证券仓位变动，持仓经成交更新并参与随后收益计算（`strategy.py:179–186`、`strategy.py:196–211`、`strategy.py:224–231`）。日志关键行原文如下。

```text
DATA_FETCHED_AT: 2026-11-27T09:17:30+00:00
PRICE_ADJUSTMENT: yfinance Adj Close total-return (splits and distributions)
ROBUSTNESS (IS only)
sensitivity lookback_210: {"cagr": 0.11271405019199454, "ann_vol": 0.1016745001212374, "sharpe": 1.10152433245403, "sharpe_excess": 1.0953860659117025, "max_drawdown": -0.10565284716594026, "total_return": 1.3470178350372146, "turnover": 4.8377029426769225, "n_trades": 1981}
sensitivity lookback_294: {"cagr": 0.10923193234165329, "ann_vol": 0.10171067983790616, "sharpe": 1.0703238272081348, "sharpe_excess": 1.0643453204835815, "max_drawdown": -0.10521812941697961, "total_return": 1.2889848973013462, "turnover": 3.9501004807445, "n_trades": 1913}
sensitivity clip_0.5pct: {"cagr": 0.10905581576014267, "ann_vol": 0.10107527342877452, "sharpe": 1.074854411780978, "sharpe_excess": 1.0686759518605942, "max_drawdown": -0.1057611513353196, "total_return": 1.286083393630451, "turnover": 4.235006421183248, "n_trades": 1997}
sensitivity clip_2pct: {"cagr": 0.10827492867629451, "ann_vol": 0.10113087742463694, "sharpe": 1.067348883534364, "sharpe_excess": 1.0611725577013487, "max_drawdown": -0.10504270651151881, "total_return": 1.2732570789157878, "turnover": 4.2197660005665325, "n_trades": 1940}
alternatives unclipped: {"cagr": 0.11091855828960351, "ann_vol": 0.101173919988667, "sharpe": 1.0905020240937728, "sharpe_excess": 1.084370575966398, "max_drawdown": -0.104022966419403, "total_return": 1.3169354741796395, "turnover": 4.173734039680458, "n_trades": 2080}
alternatives double_friction: {"cagr": 0.10255356682636108, "ann_vol": 0.10100890730692486, "sharpe": 1.0172575275545372, "sharpe_excess": 1.0111402506231046, "max_drawdown": -0.10649673377301527, "total_return": 1.1811866461870029, "turnover": 4.25342241429696, "n_trades": 1952}
PARAM_COMBOS_TRIED: 7
OFFICIAL IS: {"cagr": 0.10725534640448231, "ann_vol": 0.10097678826942713, "sharpe": 1.0597066009051685, "sharpe_excess": 1.0535123035160316, "max_drawdown": -0.10622055029710908, "total_return": 1.2566049077884927, "turnover": 4.254293235511512, "n_trades": 1952}
BENCHMARK SPY IS: {"cagr": 0.13589168600439328, "ann_vol": 0.14625083844456005, "sharpe": 0.9446985248964754, "sharpe_excess": 0.9405141680364651, "max_drawdown": -0.18605463331920857, "total_return": 1.7671747969693041, "turnover": 0.12506122789282254, "n_trades": 1}
OFFICIAL OOS: {"cagr": 0.09044134258879954, "ann_vol": 0.1478075746777077, "sharpe": 0.6599654058865342, "sharpe_excess": 0.4956446588376865, "max_drawdown": -0.29104388036973083, "total_return": 0.9955949350185584, "turnover": 4.948894920309213, "n_trades": 2568}
BENCHMARK SPY OOS: {"cagr": 0.1424997702664148, "ann_vol": 0.1945606956065112, "sharpe": 0.7824199289069472, "sharpe_excess": 0.6574556897024542, "max_drawdown": -0.33717265401236185, "total_return": 1.8953497475152208, "turnover": 0.0, "n_trades": 0}
OFFICIAL FULL: {"cagr": 0.09882036253479409, "ann_vol": 0.1265500124470651, "sharpe": 0.8082115199524837, "sharpe_excess": 0.7100640397602447, "max_drawdown": -0.29104388036973095, "total_return": 3.503269324320753, "turnover": 4.60142146317756, "n_trades": 4520}
BENCHMARK SPY FULL: {"cagr": 0.13918929455655205, "ann_vol": 0.17207651395138934, "sharpe": 0.8437645546063642, "sharpe_excess": 0.7714648538655976, "max_drawdown": -0.3371726540123623, "total_return": 7.011938849735577, "turnover": 0.06256169278038066, "n_trades": 1}
DECISION_DIAGNOSTICS full: {"executed_rebalances": 192, "median_weight_concentration": 0.10241367038901256, "median_fitted_condition": 757.2980122896029, "median_projected_disagreement": 0.05553054739533521}
```

## 主要问题

1. **高｜成交数量使用成交日收盘价。** 代码先用成交日收盘收益重估原组合和各仓位，再求解扣除摩擦后的成交额，并将收盘后权重直接设为目标值。数量无法在成交价形成前确定，违反本次入库数量规则（`strategy.py:179–186`、`strategy.py:189–208`、`README.md:18`）。
2. **高｜固定股票池存在幸存者和事后选样偏差。** 全期仅从固定名单取候选，缺少当时可知的历史成分、标的映射和退市回报。README 披露因供应商缺数据事先剔除 BK 与 EA；下载分支还要求每只配置证券在样本末日有报价，缺失时重试后整次中止。滚动流动性排序与完整窗口只能约束固定名单中的当期筛选（`config.yaml:14–26`、`strategy.py:66–82`、`strategy.py:160–173`、`strategy.py:263–269`、`README.md:16–20`）。
3. **中｜持仓永久缺价时可能长期沿用旧价并阻塞全组合调仓。** 只要任一现有仓位缺当日收盘价，模拟就继续按旧价估值并保留待执行目标。更晚的目标可能覆盖旧目标，但永久缺价的原仓位仍会阻塞成交。实现缺少退市结算、收购对价或长期停牌的状态处理；日志未量化该边界情形对本次结果的影响（`strategy.py:189–208`、`README.md:18–20`）。
4. **低｜README 的股票资格描述少了一项。** 收益窗口除完整外，代码还要求至少有波动，即窗口收益极差大于零（`README.md:16`、`strategy.py:160–168`）。

## 数据与滞后

- 行情只来自免费公开的 Yahoo Finance 接口及其本地缓存。代码使用 `yfinance` 读取股票、SPY 和 BIL 的日频 `Adj Close`、`Close`、`Volume`。检查未发现 CRSP、WRDS、PERMNO、付费 API、加密资产抓取、券商接口或真实报单代码（`strategy.py:13–21`、`strategy.py:55–107`、`strategy.py:263–289`、`strategy.py:179–211`、`config.yaml:9–26`）。[yfinance 项目文档](https://ranaroussi.github.io/yfinance/index.html)
- 月末信号使用截至当日收盘的完整收益与成交额窗口，目标至少延后一个交易日。信号无财报、宏观数据等需额外计入发布日期的输入。价格和成交量以收盘后可获得为假设，缓存只记录整体抓取时间，无法重建逐日可见的供应商版本。复权价格用于收益，流动性按 `Close × Volume` 计算。BIL 同日总回报只进入事后超额夏普计算（`strategy.py:86–103`、`strategy.py:146–173`、`strategy.py:214–228`、`strategy.py:259–261`、`strategy.py:281–304`、`README.md:15–19`）。
- 手续费和滑点每边各 5 bp，合计按模拟买卖金额各扣 10 bp。换手采用买卖金额之和除以成交前净值并年化。SPY 买入承担相同费率，期末均无强制平仓。滑点以固定扣款建模，README 已披露流动性、交易规模和实际成交价偏离的风险（`config.yaml:32–37`、`strategy.py:39–44`、`strategy.py:179–186`、`strategy.py:224–231`、`strategy.py:301–304`、`README.md:19,26`）。
- 2018-01-01 为历史样本切分点。正式组合先连续模拟，再按日期统计 IS 和 OOS，分割日延续旧仓；六个对照只用 IS。代码固定正式配置，且没有按 OOS 指标选参的分支。该历史切分早于论文发布，日志不提供参数在研究前已冻结的独立时间记录（`config.yaml:3–7`、`strategy.py:235–243`、`strategy.py:271–279`、`strategy.py:293–311`、`README.md:17,24`）。
- 原论文的推导允许负权重，用中心化协方差及偏斜 t 边际和 t-copula 合成数据考察决策遗憾。代码实现的是采用逐资产尾部钳制和对角收缩的美股纯多头最小方差组合。投影差异比较同一历史窗口的两个估计量，论文中的总体协方差及遗憾恒等式没有复现。README 对这些差异的描述与实现和原文一致（`README.md:5–11`、`strategy.py:110–143`）。[论文原文第 3–8 节](https://arxiv.org/html/2606.27462v1)

## 第二遍：滞后与幸存者偏差

- 从信号到成交重新追踪，信号切片以月末日 (t) 为最后一天，计划日期为 (t+1) 或更晚；旧仓取得成交日的收盘到收盘收益。未发现月末当天信号在当天收盘成交，也未见未来收益标签进入拟合。信号窗口禁止填充缺价；模拟对缺价仅前向填充估值，原始收盘报价齐全才会成交。当天报价可用性和成交数量仍取决于成交日收盘数据。日线按收盘后可用处理，供应商事后修订的时点无法从快照追溯（`strategy.py:128–136`、`strategy.py:146–173`、`strategy.py:189–208`、`strategy.py:281–289`）。
- 从证券名单到成交重新追踪，完整窗口筛选能挡住缺少上市前报价的新股，固定大盘股名单和下载的样本末日报价条件仍依赖回看全期，代码也没有按历史日期读取指数成分或退市事件。实际缓存中，`LIN` 列在纽约证交所的 Linde plc 于合并后启用该代码之前就有行情；实现直接使用供应商列，未记录对应的历史证券映射。SPY 与 BIL 都在预热期前成立，缓存覆盖样本，未见这两只 ETF 的成立前填补或样本内退市。SPY 为基准，BIL 仅供收益比较（`config.yaml:3–26`、`strategy.py:66–82`、`strategy.py:160–173`、`strategy.py:263–289`、`strategy.py:301–304`）。[Linde 合并公告](https://www.linde.com/news-and-media/2018/business-combination-between-praxair-and-linde-ag-successfully-completed) [SPY 基金资料](https://www.ssga.com/us/en/intermediary/etfs/state-street-spdr-sp-500-etf-trust-spy) [BIL 基金资料](https://www.ssga.com/us/en/individual/etfs/state-street-spdr-bloomberg-1-3-month-t-bill-etf-bil)

## 成交数量检查

**FAIL。** 成交日的复权收盘价先进入 `daily_moves`，再决定成交前净值变动 `pretrade_growth` 和漂移权重 `drifted`（`strategy.py:189–198`）。`execute` 用该漂移权重解算净值留存比例 `fraction`，逐证券的有符号模拟成交额等于「该日成交前净值 × (`fraction × target − drifted`)」。随后直接令成交后权重等于目标（`strategy.py:179–186`、`strategy.py:203–208`）。即使费用为零，改变成交日收盘价仍一般会改变成交额与隐含份额。实现没有用前收盘价或成交日开盘价预定数量，目标权重滞后一日无法消除这一依赖。

## 参数敏感性

- 正式设定为 252 日协方差窗口、每尾钳制 1%、对角收缩 5%、63 日成交额中位数筛选前 100 只、月末信号延后一日，并对每边各计 5 bp 手续费和滑点（`config.yaml:9–13`、`config.yaml:28–47`）。以下数字均来自复用日志，按显示精度取整。未运行额外探针或网格，未改变正式参数。
- 正式 IS 年化收益 10.73%，夏普 1.0597。窗口改为 210 日和 294 日，年化收益分别为 11.27% 和 10.92%，但年化双边换手分别为 4.84 倍和 3.95 倍。每尾钳制改为 0.5% 和 2% 时年化收益分别为 10.91% 和 10.83%；无钳制时为 11.09%，夏普为 1.0905。测试范围内窗口和钳制变动引起的 IS 回报差异有限，换手对窗口更敏感，本次 IS 对照也没有显示钳制改善年化收益或夏普（`codex_rerun_logs/rerun_20261127_102118.log:4–8`、`codex_rerun_logs/rerun_20261127_102118.log:11`）。
- 手续费和滑点同时加倍后，IS 年化收益降到 10.26%，减少约 0.47 个百分点，夏普降到 1.0173。正式全样本估计协方差条件数中位数约为 757.30，权重平方和中位数约为 0.1024。高条件数和持仓集中使 5% 收缩强度、池规模、流动性窗口和执行延迟值得单独检查，日志未变动这些参数。正式 OOS 年化波动低于 SPY，但夏普低于 SPY，也低于正式 IS。上述 IS 对照沿用同一股票池和成交模型，其结论限于已测试的设定（`codex_rerun_logs/rerun_20261127_102118.log:9–17`、`strategy.py:293–304`）。

## 建议

1. 将模拟持仓记录为份额和现金。使用前收盘价固定下一成交日的数量，或用已观测的成交日开盘价定量并在之后成交。按实际模拟填价记账，保留现金余额和成交后的权重偏差。用单独扰动成交日收盘价的回归检查确认预定份额保持不变。
2. 用当时可获得的股票池、历史证券代码映射及退市和并购处理规则重建样本。将末日报价校验改为按标的有效上市区间核对，区分暂时缺报价和终止上市，并记录相应的估值与清算规则。
3. 修复后先冻结执行和选样规则，在样本内检查关键参数与成本，再按固定切分报告样本外结果。更新回测文档，标明数量确定时点、模拟填价、数据快照与日志路径。
