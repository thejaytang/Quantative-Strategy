# REVIEW（Codex 自审）— 707_kernel_learning_for_mean_variance_tradin

- 审查人：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）自审
- 说明：此次入库前审查为作者（Codex）自审，不是独立第三方审查。本会话与编写会话分开，未编写该策略副本。
- 审查时间：2026-11-27 19:21:24 CET（Europe/Oslo）
- 结论：PASS
- 复跑：编排器提供的命令为 `cd /workspace/codex_runs/quant_burn/review_runs/707_kernel_learning_for_mean_variance_tradin_self && /workspace/investment-system/strategies/.venv/bin/python strategy.py`。开始于 2026-11-27 19:18:08 CET（Europe/Oslo），耗时 7 秒，退出码 0。本会话沿用官方复跑日志，未再次运行策略。日志路径为 `/workspace/codex_runs/quant_burn/review_runs/707_kernel_learning_for_mean_variance_tradin_self/codex_rerun_logs/rerun_20261127_191831.log`，实测 SHA-256 为 `7d7d500ad4e6a7db63a9a19fa73cb7cd6a95dc2ac5c6efdaaf82428e66189177`，与编排器提供值和 `backtest_results.md:8` 一致。`backtest_results.md:5–7` 的命令及日志原文首行的警告保留原目录路径，运行指标与提供的副本日志逐字一致。路径差异仅据实记录，退出码及耗时来自编排器和结果文件。

## 数字核对

`backtest_results.md:15–32` 的整个原文块与官方复跑日志逐字节一致。逐项解析比较后，策略和 SPY 基准各分段的指标也与 `RESULTS_JSON` 一致。IS 有 1443 笔、OOS 有 826 笔，合计 2269 笔，与 `backtest_results.md:9` 一致。`strategy.py:163–180, 189–199` 按调仓前后名义金额的变化计数并更新持仓、扣减摩擦，因此这些是组合模拟成交的标的笔数。

```text
DATA_FETCHED_AT: 2026-11-27T18:15:18+00:00
PRICE_ADJUSTMENT: yfinance split-adjusted OHLC, distributions reinvested at ex-date open
ROBUSTNESS (IS ONLY)
IS path_days=30: {"cagr": 0.05190393714218078, "ann_vol": 0.0564276859654922, "sharpe": 0.9251030666260529, "sharpe_excess": 0.8041511311627915, "max_drawdown": -0.0702881045291619, "total_return": 0.4239139266459413, "turnover": 3.881896795422643, "n_trades": 1447}
IS path_days=50: {"cagr": 0.049750609880476526, "ann_vol": 0.056696881386548645, "sharpe": 0.8848248162948942, "sharpe_excess": 0.7644911280909981, "max_drawdown": -0.07372212858986493, "total_return": 0.4036804421332991, "turnover": 3.2205756745210983, "n_trades": 1444}
IS ridge=0.002: {"cagr": 0.08188701440537982, "ann_vol": 0.08057842737340234, "sharpe": 1.0173034369709615, "sharpe_excess": 0.9326824932389252, "max_drawdown": -0.10199711725241822, "total_return": 0.7327295693577012, "turnover": 5.664459252369021, "n_trades": 1422}
IS ridge=0.008: {"cagr": 0.031245301694569738, "ann_vol": 0.03661086253002923, "sharpe": 0.8587526929968244, "sharpe_excess": 0.6718294111593857, "max_drawdown": -0.045860556732694846, "total_return": 0.23971479900087345, "turnover": 1.8951648468937559, "n_trades": 1453}
IS friction_multiplier=2.0: {"cagr": 0.049918158539805635, "ann_vol": 0.05689536703831446, "sharpe": 0.8847455994667492, "sharpe_excess": 0.7647664761525027, "max_drawdown": -0.07239669512453362, "total_return": 0.40524590439762886, "turnover": 3.4951669520186637, "n_trades": 1443}
PARAM_COMBOS_TRIED: 6
STRATEGY IS: {"cagr": 0.05175467881621909, "ann_vol": 0.05690588827606645, "sharpe": 0.9153100695320691, "sharpe_excess": 0.7953167272546914, "max_drawdown": -0.07197511326523587, "total_return": 0.422503423779095, "turnover": 3.4952781546654887, "n_trades": 1443}
BENCHMARK SPY IS: {"cagr": 0.12935355325961773, "ann_vol": 0.1750528183985515, "sharpe": 0.7830823345988218, "sharpe_excess": 0.7442126059269972, "max_drawdown": -0.3372273754869102, "total_return": 1.3386804653258837, "turnover": 0.14311026305028995, "n_trades": 1}
STRATEGY OOS: {"cagr": 0.030869445053997246, "ann_vol": 0.060655003173946474, "sharpe": 0.5315971289646584, "sharpe_excess": 0.02682510467990716, "max_drawdown": -0.13436404759702336, "total_return": 0.16347313347547687, "turnover": 2.845293221001342, "n_trades": 826}
BENCHMARK SPY OOS: {"cagr": 0.1440071482391192, "ann_vol": 0.17115851724596548, "sharpe": 0.8715827010666383, "sharpe_excess": 0.692501224020122, "max_drawdown": -0.2449234010504281, "total_return": 0.9542692126189276, "turnover": 0.0, "n_trades": 0}
STRATEGY FULL: {"cagr": 0.04301023517729852, "ann_vol": 0.05848899825905291, "sharpe": 0.7493212259299568, "sharpe_excess": 0.46339077059380024, "max_drawdown": -0.13436404759702347, "total_return": 0.6550445158438598, "turnover": 3.224720578629501, "n_trades": 2269}
BENCHMARK SPY FULL: {"cagr": 0.13543019955665736, "ann_vol": 0.17341427888875272, "sharpe": 0.8195207566602714, "sharpe_excess": 0.7230422636726372, "max_drawdown": -0.3372273754869102, "total_return": 3.5704112315396825, "turnover": 0.08354031939254072, "n_trades": 1}
RESULTS_JSON: {"strategy": "707_ kernel_learning_for_mean_variance_tradin", "data_range": {"start": "2014-01-07", "end": "2025-12-31"}, "is": {"cagr": 0.05175467881621909, "ann_vol": 0.05690588827606645, "sharpe": 0.9153100695320691, "sharpe_excess": 0.7953167272546914, "max_drawdown": -0.07197511326523587, "total_return": 0.422503423779095, "turnover": 3.4952781546654887, "n_trades": 1443}, "oos": {"cagr": 0.030869445053997246, "ann_vol": 0.060655003173946474, "sharpe": 0.5315971289646584, "sharpe_excess": 0.02682510467990716, "max_drawdown": -0.13436404759702336, "total_return": 0.16347313347547687, "turnover": 2.845293221001342, "n_trades": 826}, "full": {"cagr": 0.04301023517729852, "ann_vol": 0.05848899825905291, "sharpe": 0.7493212259299568, "sharpe_excess": 0.46339077059380024, "max_drawdown": -0.13436404759702347, "total_return": 0.6550445158438598, "turnover": 3.224720578629501, "n_trades": 2269}, "benchmark": {"ticker": "SPY", "is": {"cagr": 0.12935355325961773, "ann_vol": 0.1750528183985515, "sharpe": 0.7830823345988218, "sharpe_excess": 0.7442126059269972, "max_drawdown": -0.3372273754869102, "total_return": 1.3386804653258837, "turnover": 0.14311026305028995, "n_trades": 1}, "oos": {"cagr": 0.1440071482391192, "ann_vol": 0.17115851724596548, "sharpe": 0.8715827010666383, "sharpe_excess": 0.692501224020122, "max_drawdown": -0.2449234010504281, "total_return": 0.9542692126189276, "turnover": 0.0, "n_trades": 0}, "full": {"cagr": 0.13543019955665736, "ann_vol": 0.17341427888875272, "sharpe": 0.8195207566602714, "sharpe_excess": 0.7230422636726372, "max_drawdown": -0.3372273754869102, "total_return": 3.5704112315396825, "turnover": 0.08354031939254072, "n_trades": 1}}}
```

## 主要问题

1. **中｜固定资产池带有幸存者偏差。** `config.yaml:2–4`、`strategy.py:235–240, 257–260` 对整段历史使用同一组今天仍存续的 ETF，缺少可在历史当时复现的纳入、替换和退市规则。`README.md:24` 已披露。统计结果适用于这组事后固定的基金，选择偏差的大小无法从该日志判断。
2. **中｜执行与分配时点有简化。** `strategy.py:90–96, 161–180, 189–196, 250–255` 假设已有持仓的分配可在除息日按开盘价再投资，且可观察所有标的开盘价后按同一组价格完成调仓。`config.yaml:14–16` 和 `README.md:22–23` 披露单边佣金 2 bp、滑点 3 bp。代码在买卖绝对名义金额之和上按合计 5 bp 扣减，两项共用同一计费基数。允许零碎总收益份额，税费、可用现金实际到账日、市场冲击和成交量约束未单独模拟。
3. **中｜OOS 的超额表现弱。** 官方日志第 12–15 行显示，策略相对 BIL 的超额 Sharpe 从 IS 的约 0.7953 降至 OOS 的约 0.0268，SPY 同期约 0.6925。`strategy.py:202–216, 224–229, 259–261, 275–289` 将 BIL 用于事后绩效计算，切分连续持仓过程，窗口内可学习已结束的 OOS 区间。固定超参数的执行路径可从代码确认，是否在查看 OOS 前确定配置缺少带时间戳的研究记录。
4. **低｜行情日历和缓存读取存在边界风险。** `strategy.py:39–45, 67–75, 138–142` 检查了首尾日期、排序、重复和缺值，但没有用交易所日历校验区间内完整缺失的交易日，缺整行时可能把之后的观测误作下一交易日。官方日志第 1–2 行另有 `float_precision` 弃用警告，本次官方运行正常退出。

## 数据与滞后

- 唯一行情下载入口是 `yfinance.download`，读取 Yahoo Finance 免费公开日线与现金分配，官方运行从缓存读取。检查了 `strategy.py:20–26, 33–65, 233–240, 257–261` 及 `config.yaml:2–4`，运行路径无 CRSP、WRDS、PERMNO、加密资产数据下载、付费接口、券商接口或下单代码。SPY 同时是资产池成员和买入持有基准，BIL 仅用于超额 Sharpe。 [yfinance 文档](https://ranaroussi.github.io/yfinance/index.html)
- `config.yaml:6–10` 与 `strategy.py:224–229, 257–263, 275–289` 设置 2008-01-02 起的预热行情、2014-01-07 起的绩效期及 2021-01-01 的 OOS 切点。缓存中切点后的首个交易日为 2021-01-04。仅 IS 分支传入截断的日期与行情。官方组合跨切点保留头寸，按已完成区间滚动重估。
- `README.md:5–16` 所述的改写与代码吻合。原论文研究连续时间损益特征，并在 MSFT 五分钟示例中使用含未来价格变动的合成信号。这里用 ETF 日收益路径的 RBF 损益 Gram 矩阵拟合下一持有区间，标准化与回归在滚动训练窗口内进行，长仓约束通过预测后投影施加。`strategy.py:99–157` 未调用参考仓库的签名核或加载论文的信号与数据。 [原论文第 2–5 节](https://arxiv.org/html/2507.10701v1) [sig-trading 源码](https://raw.githubusercontent.com/gaetanX21/sig-trading/main/src/trading_strategy.py) [sigkernel 源码](https://raw.githubusercontent.com/crispitagorico/sigkernel/master/sigkernel/sigkernel.py)

## 第二遍：滞后与幸存者偏差

- **信号、标签与撮合。** `strategy.py:137–157, 189–198, 248–254` 和 `config.yaml:14` 显示，每周首个交易日收盘生成信号，目标以后一交易日为键并在开盘使用。`log_returns[t - path_days:t]` 最后一个收益止于信号日收盘。`searchsorted(fills[1:], signal, side="right")` 仅纳入终点开盘不晚于信号日的历史标签。`strategy.py:99–106` 仅以传入的历史样本求标准化参数。未发现同日收盘信号同收盘成交、成交日收盘参与成交或未来标签进入训练。
- **行情与发布日期。** `strategy.py:58–75, 90–96, 257–261` 拒绝非有限报价，未对开盘或收盘价前填、后填。`fillna(0.0)` 仅作用于资本利得分配列。路径不使用财报、宏观数据或其他带发布滞后的信号。总收益因子逐日向前累计，使用当日开盘和当日分配，未按历史公告时间戳校验分配金额何时可得，也未重建供应商逐日数据版本。现金提前再投资和事后行情修订是数据口径限制。
- **资产纳入与退出。** `config.yaml:2–7`、`strategy.py:58–75, 235–240` 和 `README.md:24` 表明，四只组合 ETF 与 BIL 均在预热起点前成立，缓存由基金行情构成，未用成立前的指数回填，也未读取事后指数成分名单。官方运行覆盖了固定名单，没有退市处理路径。能在当年买到这些基金，与能在当年按同一规则选中它们是两回事。按存续至今选池的偏差仍在。 [SPY](https://www.ssga.com/us/en/intermediary/etfs/state-street-spdr-sp-500-etf-trust-spy) [QQQ](https://www.invesco.com/us/en/financial-products/etfs/invesco-qqq-trust-series-1.html) [IWM](https://www.ishares.com/us/literature/fact-sheet/iwm-ishares-russell-2000-etf-fund-fact-sheet-en-us.pdf) [TLT](https://www.ishares.com/us/products/239454/ishares-202026-treasury-bond-etf) [BIL](https://www.ssga.com/us/en/individual/etfs/state-street-spdr-bloomberg-1-3-month-t-bill-etf-bil)

## 成交数量检查

**PASS。** `strategy.py:189–195` 用已有份额乘以成交日开盘总收益价格重估头寸，将开盘市值、现金、滞后目标权重及费率交给 `rebalance`。`strategy.py:163–180` 解出扣费后的组合市值和目标名义金额，并按新旧开盘名义金额之差计算成交额。新份额由目标金额除以同一开盘价格得到，份额变化为新份额减旧份额。开盘总收益因子仅依赖该日及此前的开盘价与分配（`strategy.py:90–96`）。成交日收盘在份额写入后才用于估值，`prior_value` 仅用于日收益计算（`strategy.py:196–198`）。成交份额、名义金额及现金余额均未使用成交日收盘或之后的价格。

## 参数敏感性

- 主参数为路径长度 `path_days=40`、滚动窗口 `training_weeks=260`、RBF 系数乘数 `gamma_multiplier=0.5`、正则 `ridge=0.004`、风险厌恶 `risk_aversion=10`、滞后 `lag_sessions=1`，以及单边佣金和滑点（`config.yaml:12–28`）。官方日志共有 6 组，默认组合之外的 5 组仅使用 IS（`strategy.py:267–281`、官方日志第 5–12 行）。
- **正则最敏感。** IS 的 `ridge=0.002` 与 `0.008` 分别对应约 8.19% 和 3.12% 的 CAGR，年化波动约为 8.06% 和 3.66%，年化换手分别约为 5.66 和 1.90 倍。正则既改变线性系统的对角项，也直接改变输出缩放，还会影响投影后的持仓暴露（`strategy.py:115–134`、官方日志第 8–9 行）。
- **路径长度和摩擦在已测范围内影响较小。** IS 的 30、40、50 日路径 CAGR 约为 5.19%、5.18%、4.98%，年化换手仍有变化。改变路径长度也改变特征维度及 RBF 的有效 `gamma`（`strategy.py:101–106, 140–145`、官方日志第 6–7、12 行）。佣金和滑点同时翻倍时，IS CAGR 从约 5.18% 降至 4.99%（官方日志第 10、12 行）。
- 官方日志未单独检验训练窗口、核宽度乘数、风险厌恶、成交滞后或资产池变化，也未覆盖参数的交互作用。本会话仅使用官方日志和代码判断，没有增加探针、试跑或用 OOS 选参。

## 建议

1. 将资产池的历史纳入条件和退出处理以当时可获取的信息记录下来，并以冻结后的配置在后续未查看的区间评估。入库说明继续注明固定存续 ETF 的选池偏差。
2. 后续如需提高执行模型精度，使用交易所日历校验报价，区分分配公告日、除息日和到账日，并在只能使用开盘后报价的假设下评估执行结果。保存配置、行情快照及其哈希，以便追溯数据修订和运行路径。
