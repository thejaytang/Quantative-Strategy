# REVIEW（Codex 自审）— 783_the_mean_variance_portfolio_selection_ba

- 审查人：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）自审
- 说明：此次入库前审查为作者（Codex）自审，不是独立第三方审查。本次审查在单独会话中进行，策略副本由编排器提供。
- 审查时间：2026-11-27 19:53:54 CET (+0100)，Europe/Oslo
- 结论：PASS
- 复跑：采用编排器在审查副本上的既有官方复跑，本会话未再次运行。命令为 `cd /workspace/codex_runs/quant_burn/review_runs/783_the_mean_variance_portfolio_selection_ba_self && /workspace/investment-system/strategies/.venv/bin/python strategy.py`。开始于 2026-11-27 19:50:42 CET（Europe/Oslo），耗时 1 秒，退出码 0，状态为已回测。日志为 `/workspace/codex_runs/quant_burn/review_runs/783_the_mean_variance_portfolio_selection_ba_self/codex_rerun_logs/rerun_20261127_195055.log`，本会话计算的 SHA-256 为 `c468f511356c379ba7cf7e127739e6a9a6438476cf6d915bc408be4074a2715b`。哈希及日志正文均与 `backtest_results.md:8`、`backtest_results.md:15–35` 一致。该文件第 5、7 行列的是原目录下的命令及日志路径，两处路径记录有别，指标一致。

## 数字核对

`backtest_results.md:15–35` 的日志块与复跑日志逐字节一致。独立解析的六个策略和基准分段指标与末行 `RESULTS_JSON` 一致。样本内 299 笔、样本外 16 笔，合计 315 笔，与 `backtest_results.md:9` 一致。计数来自每次开盘模拟中发生非零买卖的 ETF（`strategy.py:169–181`、`strategy.py:283–284`）。正式路径有持续的模拟成交，含样本外成交。

```text
LOOK_AHEAD_AUDIT: lag, opening sizes, ex-date events, split basis and IS prefix checked
ROBUSTNESS (IS ONLY)
  default {"cagr": 0.11272315299530344, "ann_vol": 0.1653356051444605, "sharpe": 0.7291734810164548, "sharpe_excess": 0.6476833346417025, "max_drawdown": -0.3368918857462416, "total_return": 2.119318303167716, "turnover": 1.5476211712753112, "n_trades": 299}
  mle_window=210 {"cagr": 0.12208223770895477, "ann_vol": 0.16818520432593284, "sharpe": 0.7694700583227119, "sharpe_excess": 0.6893271368691982, "max_drawdown": -0.3368918857462416, "total_return": 2.4103788441938625, "turnover": 0.980296969139965, "n_trades": 201}
  mle_window=294 {"cagr": 0.10054577945891774, "ann_vol": 0.16397753890559127, "sharpe": 0.6667157183996161, "sharpe_excess": 0.584572528552624, "max_drawdown": -0.33677559149431, "total_return": 1.7743383286015684, "turnover": 1.446029717708138, "n_trades": 335}
  risk_aversion=1.2 {"cagr": 0.11644823483360867, "ann_vol": 0.1662729171323934, "sharpe": 0.7461079448340666, "sharpe_excess": 0.6650806679656871, "max_drawdown": -0.3368918857462415, "total_return": 2.2323543568863906, "turnover": 1.318341746728454, "n_trades": 269}
  risk_aversion=1.6 {"cagr": 0.10925239300562373, "ann_vol": 0.16439331741751964, "sharpe": 0.7133960925361299, "sharpe_excess": 0.6314369018292232, "max_drawdown": -0.3368918857462415, "total_return": 2.017235609834524, "turnover": 1.674831234893557, "n_trades": 318}
  friction_x2 {"cagr": 0.11195782856704861, "ann_vol": 0.16535063913359463, "sharpe": 0.724959317682411, "sharpe_excess": 0.6434775513913802, "max_drawdown": -0.3368918857462414, "total_return": 2.0965432598612455, "turnover": 1.542418590012401, "n_trades": 297}
  paper_A_plus_N_volatility=0.1 {"cagr": 0.1299574872213196, "ann_vol": 0.17203477839906442, "sharpe": 0.7967465201106356, "sharpe_excess": 0.7184677429118936, "max_drawdown": -0.3368918857462413, "total_return": 2.6741215706720505, "turnover": 0.11090697572148678, "n_trades": 43}
PARAM_COMBOS_COMPLETED: 7
PARAM_COMBOS_TRIED: 8
IS: {"cagr": 0.11272315299530344, "ann_vol": 0.1653356051444605, "sharpe": 0.7291734810164548, "sharpe_excess": 0.6476833346417025, "max_drawdown": -0.3368918857462416, "total_return": 2.119318303167716, "turnover": 1.5476211712753112, "n_trades": 299}
OOS: {"cagr": 0.16057262546391216, "ann_vol": 0.1617579622349384, "sharpe": 1.0010177491622896, "sharpe_excess": 0.7525190331221484, "max_drawdown": -0.1872220042430739, "total_return": 0.37833078759648164, "turnover": 0.39557379383206226, "n_trades": 16}
FULL: {"cagr": 0.12063435829513569, "ann_vol": 0.16471712120857745, "sharpe": 0.7741672943991253, "sharpe_excess": 0.6651009388790806, "max_drawdown": -0.3368918857462416, "total_return": 3.299452453569274, "turnover": 1.3537687616218608, "n_trades": 315}
BENCHMARK SPY IS: {"cagr": 0.12991729354841342, "ann_vol": 0.17206706813386938, "sharpe": 0.7964230003931568, "sharpe_excess": 0.7181590841235499, "max_drawdown": -0.3368918857462413, "total_return": 2.6727298357016833, "turnover": 0.1108715748456138, "n_trades": 43}
BENCHMARK SPY OOS: {"cagr": 0.1590447408218738, "ann_vol": 0.16212245359393584, "sharpe": 0.9910023276414617, "sharpe_excess": 0.7430679317617344, "max_drawdown": -0.18722200424307522, "total_return": 0.3744238113498779, "turnover": 0.010359587331993176, "n_trades": 8}
BENCHMARK SPY FULL: {"cagr": 0.1347667727800319, "ann_vol": 0.17041081705547553, "sharpe": 0.8274920126297411, "sharpe_excess": 0.7220895228781347, "max_drawdown": -0.3368918857462413, "total_return": 4.0478873388435135, "turnover": 0.09395864976972412, "n_trades": 51}
```

## 主要问题

1. **中｜样本外优势证据有限。** 默认模型用同一条路径跨越 2024-08-30 分界，敏感性变体仅使用样本内行情。样本外的 CAGR 与两项 Sharpe 仅略高于 SPY 基准，最大回撤基本相同；样本内和全期的 CAGR 与两项 Sharpe 均低于基准。现有材料没有样本外开始前冻结完整策略及 ETF 选择的记录，样本内前缀自检只支持代码的时序隔离。见 `config.yaml:6–21`、`strategy.py:288–295`、`strategy.py:325–328`、`strategy.py:388–411`。
2. **中｜固定基金存在产品选择偏差。** 回测使用三只事后仍存续的 ETF，结果仅覆盖这套指定产品。加载器要求历史覆盖区间且三只基金日期一致，缺少退市、清算及替换规则。README 已披露事后选用存续基金的风险。见 `config.yaml:2–5`、`strategy.py:88–123`、`README.md:28`。
3. **低｜论文公式的尺度取舍需要写清。** 代码按式（14）计算 AP，按式（16）首行的等式令 CP 等于 AP。原文式（16）第二行额外写有 `Δt`，与式（14）及首行等式的字面形式存在冲突。README 已说明统一尺度的选择，并披露 ETF 代理、周频执行及连续回测路径的适配。见 `strategy.py:130–159`、`README.md:11–14`。[论文第 4.1、4.2、5.3 节](https://arxiv.org/html/2408.07969)
4. **低｜现金时点及历史版本有局限。** 代码以除息日确认应收金额，并以固定 60 日估计现金可用日。缓存缺少逐事件公告时间、实际支付日与历史修订版本，因此无法逐笔确认当时数据可用性。见 `strategy.py:52–74`、`strategy.py:212–221`、`README.md:33`、`README.md:46`。

## 数据与滞后

- 正式配置只用 Yahoo Finance 免费公开日线缓存，字段为开盘、收盘、现金分配和拆股。缓存缺失时的唯一行情下载入口为 `yfinance.Ticker(...).history(...)`。SPY、SHY 是持仓标的，BIL 仅用于计算超额 Sharpe。未发现 CRSP、WRDS、PERMNO、付费行情 API、加密资产抓取或券商接口及真实下单代码。见 `strategy.py:49–74`、`strategy.py:378–390`、`strategy.py:267–280`、`config.yaml:2–5`。[yfinance 数据来源说明](https://ranaroussi.github.io/yfinance/)
- `auto_adjust=False`，开收盘价按统一拆股份额单位处理，收益显式计入当日分配。前日持仓在除息日确认应收，满 60 个日历日后的首个交易日转入可用现金。发行人对 SHY 公布的分配安排通常在除息前一个交易日盘后公告，SPY 的常规付款在除息次月最后一个美国交易日。历史事件仍按供应商日期和模拟收款规则处理。见 `strategy.py:60–74`、`strategy.py:105–108`、`strategy.py:126–138`、`strategy.py:212–223`。[iShares 分配日程](https://www.ishares.com/us/literature/shareholder-letters/isharesandblackrocketfsdistributionschedule.pdf) [SPY 分配规则](https://www.ssga.com/library-content/products/fund-docs/etfs/apac/au/pds/product-disclosure-statement-au-en-spy.pdf)
- 每边按成交名义金额计 2 bps 费用和 3 bps 滑点，卖出扣减、买入加计；策略和 SPY 基准同口径。开盘报价、分数份额和固定滑点为模拟假设，代码未按成交量、价差或市场冲击调整。见 `config.yaml:20–21`、`strategy.py:162–181`、`strategy.py:193–199`、`strategy.py:398`、`README.md:32–34`、`README.md:46`。

## 第二遍：滞后与幸存者偏差

- 沿缓存、滚动估计、收盘目标和开盘成交重读。第 `t` 日收盘只更新 `targets[t]`；实际成交日读取 `targets[row-1]`，按该日开盘价成交。两个 AP 切片都截止到信号日，辅助敞口先向后移一行。未发现同收盘成交、未来收益标签、前向填充或回填报价。加载器拒绝无效报价并要求各 ETF 日期一致。见 `strategy.py:88–123`、`strategy.py:126–159`、`strategy.py:201–205`、`strategy.py:228–247`、`config.yaml:11–13`。
- 除息事件进入当日收盘信号，未到模拟收款日的应收款不进入开盘下单金额。没有宏观或财报发布时序。逐笔分配的公告时间和供应商修订历史不可从缓存追溯；复核未发现使用晚于信号日的分配记录。见 `strategy.py:52–74`、`strategy.py:126–127`、`strategy.py:212–247`。
- SPY、SHY、BIL 的成立日分别为 1993-01-22、2002-07-22、2007-05-25，均早于 2011 年预热，缓存覆盖正式评估期。策略直接读取固定 ETF 的历史报价，未用后见的指数成分表或上市前替代报价。固定名单可以在当时指定，但没有当时锁定名单的记录，也没有退市基金的比较样本。见 `config.yaml:2–10`、`strategy.py:49–74`、`strategy.py:112–123`、`strategy.py:378–380`。[SPY 发行人资料](https://www.ssga.com/us/en/intermediary/etfs/state-street-spdr-sp-500-etf-trust-spy) [SHY 发行人资料](https://www.ishares.com/us/products/239452/) [BIL 发行人资料](https://www.ssga.com/us/en/individual/etfs/state-street-spdr-bloomberg-1-3-month-t-bill-etf-bil)

## 成交数量检查

**PASS。** 开盘调用只传入前一交易日的目标、成交日开盘价、原持仓、已可用现金及费率。函数以开盘价估算旧持仓和目标名义金额，用扣费后的卖出收入约束买入，再以同一开盘价换算份额。成交之后才读取当日收盘价用于估值和新信号。尚未到账的应收仅进入估值和换手率分母。复用日志中的自检覆盖了最近一笔非零成交所在日：改变该日收盘价并保持开盘价，现金、换手率、成交数和两只 ETF 份额均保持一致。见 `strategy.py:162–181`、`strategy.py:212–247`、`strategy.py:336–350`、`codex_rerun_logs/rerun_20261127_195055.log:4`。

## 参数敏感性

- 主参数为 MLE 窗口及计划期（均 252 个交易日）、风险厌恶 1.4、年化波动率下限 5%、周频调仓、信号滞后 1 个交易日、分配现金滞后 60 个日历日，以及每边 2 bps 费用与 3 bps 滑点。默认关闭 A+N 阈值，风险资产权重限制为 0% 至 100%。见 `config.yaml:11–26`、`strategy.py:130–159`、`strategy.py:228–235`。
- 样本内 MLE 窗口改为 210 或 294 日，CAGR 分别为 12.21% 和 10.05%，成交数分别为 201 和 335，默认值为 11.27% 和 299 笔。风险厌恶改为 1.2 或 1.6 时，CAGR 分别为 11.64% 和 10.93%。双倍费用和滑点时为 11.20%。窗口变动对结果的影响明显大于本次费用扰动。见 `codex_rerun_logs/rerun_20261127_195055.log:6–11`。
- 样本内启用 10% 的 A+N 阈值后，CAGR 为 13.00%，成交 43 笔，与同段 SPY 基准的 12.99% 和 43 笔接近。此结果显示切换规则会显著改变交易行为，阈值方案在本段表现接近持有 SPY。计划期、波动率下限、调仓频率和滞后缺少可用对照。日志的 8 组尝试包含代码记入的一次未完成开发尝试，只有 7 组形成指标。未新增探针或选择新参数。见 `codex_rerun_logs/rerun_20261127_195055.log:12–14`、`codex_rerun_logs/rerun_20261127_195055.log:18`、`strategy.py:28–29`、`strategy.py:298–310`、`strategy.py:401–413`。

## 建议

按指定门槛通过本次入库审查，并将结论限定在当前固定 ETF 和模拟成交口径。今后如需提高证据强度，预先冻结标的、配置和观察区间，保存分配公告及付款时点，再以新的时间段比较默认方案与 SPY 基准。保留式（16）的尺度取舍说明，并在运行记录中标明日志路径的来源。
