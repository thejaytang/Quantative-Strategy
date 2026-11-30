# REVIEW（Codex 自审）— 628_a_second_order_transport_scheme_for_dyna

- 审查人：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）自审
- 说明：此次入库前审查为作者（Codex）自审，不是独立第三方审查。策略由另一会话编写，本会话只审查副本。
- 审查时间：2026-11-27 18:50:15 CET（Europe/Oslo）
- 结论：PASS
- 复跑：编排器执行 `cd /workspace/codex_runs/quant_burn/review_runs/628_a_second_order_transport_scheme_for_dyna_self && /workspace/investment-system/strategies/.venv/bin/python strategy.py`。开始于 2026-11-27 18:46:42 CET（Europe/Oslo），耗时 2 秒，退出码 0，已回测。本会话复用该正式日志，未再次运行策略。日志为 `/workspace/codex_runs/quant_burn/review_runs/628_a_second_order_transport_scheme_for_dyna_self/codex_rerun_logs/rerun_20261127_184653.log`，实算 SHA-256 为 `ce2fce7ffc55614e670a14c2d7523658f7a1e09186e7de70aa7520fdb255997d`，与 `backtest_results.md:8` 一致。

## 数字核对

`backtest_results.md:15–36` 的日志正文与复跑日志逐字节一致，审查副本内的 `logs/run_20261127_184642.log` 也与复跑日志相同。逐项核对了样本内、样本外和全样本指标及 SPY 指标，并核对了 `RESULTS_JSON` 中重复记录的字段。结果文件第 9 行的 1626 笔等于样本内 800 笔加样本外 826 笔。代码按有实际模拟成交金额的 ETF 逐笔计数（`strategy.py:247–254`、`strategy.py:290–299`），两个区间均发生模拟成交。

```text
IS_DATES: 2010-01-04 to 2017-12-29
OOS_DATES: 2018-01-02 to 2026-04-30
EXECUTION_AUDIT: lag=1 sessions, first_signal_close=2009-12-31, first_fill_open=2010-01-04, minimum_cash=0, rejected_overlaps=0
IS: {"cagr": 0.13604398385254712, "ann_vol": 0.14830802682957842, "sharpe": 0.9345480745590059, "sharpe_excess": 0.9300625673015221, "max_drawdown": -0.1925326638505621, "total_return": 1.7701399023746287, "turnover": 1.0484608320253894, "n_trades": 800}
BENCHMARK SPY IS: {"cagr": 0.13713756483945305, "ann_vol": 0.1462722534073922, "sharpe": 0.9520800578417224, "sharpe_excess": 0.9475140126397227, "max_drawdown": -0.186054687909744, "total_return": 1.7915127218824285, "turnover": 0.06254623488419452, "n_trades": 1}
OOS: {"cagr": 0.1264967147849596, "ann_vol": 0.1857868036004194, "sharpe": 0.7344059972389892, "sharpe_excess": 0.6012974490543374, "max_drawdown": -0.3328205456080734, "total_return": 1.6893405705712432, "turnover": 0.9111167435602701, "n_trades": 826}
BENCHMARK SPY OOS: {"cagr": 0.14413156848028175, "ann_vol": 0.19272883729500603, "sharpe": 0.7954137166521795, "sharpe_excess": 0.6670724804602776, "max_drawdown": -0.3371725882604557, "total_return": 2.059675764177669, "turnover": 0.0, "n_trades": 0}
FULL: {"cagr": 0.1311672737136329, "ann_vol": 0.1684373377772079, "sharpe": 0.8163328890924386, "sharpe_excess": 0.739633643679791, "max_drawdown": -0.3328205456080737, "total_return": 6.449849625614415, "turnover": 0.9784508034921466, "n_trades": 1626}
BENCHMARK SPY FULL: {"cagr": 0.1406973424263216, "ann_vol": 0.1715124296443427, "sharpe": 0.8536860418984192, "sharpe_excess": 0.7783489391874509, "max_drawdown": -0.33717258826045593, "total_return": 7.541123820537415, "turnover": 0.0306638019536979, "n_trades": 1}
PARAM_COMBOS_TRIED: 6
RUN_STATUS: 已回测
```

## 主要问题

1. **中｜时间切分是事后研究口径。** 正式参数固定，五个对照只用截至 2017-12-29 的价格数组。程序断言仅用样本内数据时的权重和逐日结果与全样本对应前缀一致，样本外延续原有头寸及目标状态。论文上传于整段回测结束之后，日志无法证明研究者在查看样本外表现之前已冻结标的、日期和参数（`config.yaml:2–8`、`config.yaml:10–31`、`strategy.py:324–361`）。[论文提交记录](https://arxiv.org/abs/2611.20911)
2. **中｜成交成本已扣除，开盘执行仍是简化模型。** 对每笔买卖金额计提 5 bp 费用和 2.5 bp 滑点，按成交前资产求解扣费后的目标组合，报告的换手率采用半换手口径。模型按各 ETF 开盘价计算并按该开盘价模拟全量成交，允许碎股，固定滑点未覆盖规模、市场冲击或开盘成交差异。README 已披露费用、滑点和模拟边界（`config.yaml:23–24`、`strategy.py:55–57`、`strategy.py:234–269`、`README.md:26–27`）。
3. **低｜缺少整日缺失检查和退市处置。** 加载器对已出现日期的无效报价报错，但没有核对交易所日历。若供应商整日漏报全部标的，该日期会被跳过，回看及调仓间隔仍按剩余行数计算。单只基金退市造成缺报价时，全批中止，缺少退出与后续资金处置规则（`strategy.py:87–108`、`strategy.py:120–126`、`strategy.py:200–205`）。
4. **低｜两处记录需补齐。** README 提到改动调仓日及以后收盘价的测试。当前代码和正式日志可核对样本内截断断言，未提供单日收盘扰动测试的运行证据（`README.md:31`、`strategy.py:339–361`、`strategy.py:375–376`）。结果文件顶部登记原目录的命令和日志路径，而编排器给出的复跑命令和日志位于审查副本。两份副本日志与附录字节一致，路径差异不影响数字核对（`backtest_results.md:4–10`）。

几何均值交叉矩阵及 SVD 正交极因子与原论文式 (3.28) 一致，零净权重风险基与附录 C 一致。README 对本实现的九只 ETF、多头边界和开盘成本模型相对于论文研究组合、总敞口约束及半换手扣费的改动有明确说明。开盘成交、动量截止、首日等权和输运上一期受约束目标均与代码相符（`README.md:11–14`、`strategy.py:150–176`、`strategy.py:200–230`）。[论文正文及附录 C](https://arxiv.org/html/2611.20911v1)

## 数据与滞后

唯一行情来源为 Yahoo Finance 经 yfinance 提供的免费公开日线及其本地缓存。配置只请求九只 Select Sector SPDR ETF、SPY 和 BIL 的复权开盘和收盘。运行路径未使用 CRSP、WRDS、PERMNO、付费接口、加密资产行情、券商接口或下单代码。缓存获取时间与日志一致，现有日期按序且唯一，各价格列均为有限正值（`config.yaml:2–8`、`strategy.py:80–126`、`strategy.py:302–323`、`codex_rerun_logs/rerun_20261127_184653.log:1–2`）。[yfinance 数据接口说明](https://ranaroussi.github.io/yfinance/index.html)

收盘信号在下一交易日开盘应用。协方差窗口截止前一交易日收盘，动量默认截止成交日前第 21 个交易日收盘。日志记录首个估计截止为 2009-12-31，首次开盘等权建仓为 2010-01-04。信号只使用价格历史，无财报、宏观数据或指数名单的独立公布滞后。BIL 实现收益只用于事后超额 Sharpe，SPY 只用于对照（`config.yaml:11–13`、`config.yaml:21–22`、`strategy.py:200–212`、`strategy.py:277–294`、`strategy.py:319–331`、`strategy.py:366–370`）。

## 第二遍：滞后与幸存者偏差

- **执行顺序。** 单独复读了行情载入、信号切片和开盘成交路径。正滞后受配置校验约束，预先构造的收益数组也只切到各次信号收盘。调仓时先以昨日收盘和今日开盘重估旧头寸，再确定成交，最后才读取今日收盘计算持仓收益。报价缺失报错，代码未前填或后填价格，也未把未来收益、标签或事后绩效传入估计量；无独立公布日的数据进入信号（`strategy.py:59–65`、`strategy.py:87–108`、`strategy.py:186–209`、`strategy.py:257–274`、`strategy.py:319–331`）。
- **复权时点。** yfinance 以同日 `Adj Close / Close` 提取复权因子并乘到开盘价。按比例复权时，成交日之后的共同乘数在同一 ETF 的历史收益比值和隔夜重估比值中抵消，当日市场收盘涨跌也不会经该比值传入开盘。供应商对历史报价或公司行动的非同比例修订仍可能改变结果，正式日志使用的历史快照无法还原当时的数据版本（`strategy.py:114–118`、`strategy.py:188–205`、`strategy.py:263–269`、`README.md:33`）。[yfinance 复权实现](https://github.com/ranaroussi/yfinance/blob/main/yfinance/utils.py) · [Yahoo 复权口径](https://help.yahoo.com/kb/SLN28256.html)
- **标的池。** 固定使用原始九只同系列基金。美国证交会保存的 2007 年交易所文件已列齐九只代码，回测前即可按该名单选取；当前样本用实际 ETF 行情，未以今天的指数成分回填，也未纳入样本期间后设基金的上市前价格。九只样本基金均延续到期末，结论仍受固定产品家族和存续样本限制，且不能外推到新增板块或基金退出情形（`config.yaml:2`、`strategy.py:87–100`、`strategy.py:303–320`、`README.md:27`）。[回测起点前的九只 ETF 名单](https://www.sec.gov/Archives/edgar/vprr/0704/07041990.pdf)

## 成交数量检查

**通过（PASS）。** `strategy.py:263–268` 用成交日开盘价与前一日收盘价之比把旧头寸改按开盘计价，再将开盘头寸金额、已有现金、滞后权重与费率传给 `opening_trade`。`strategy.py:234–254` 据此确定扣费后的新头寸金额、买卖金额和剩余现金。隐含的复权份额变化为开盘成交金额差除以成交日复权开盘价。成交日收盘价首次用于 `strategy.py:269–272` 的成交后估值，因此成交数量、金额和剩余现金均无需成交日收盘价或其后价格。

## 参数敏感性

主要参数为 504 日协方差窗口、252 日动量窗口与 21 日跳过、秩 5、4 倍 MAD 截尾、5% 主动年化风险目标、0.25 的新目标权重、几何均值输运、21 日调仓周期和 1 日成交滞后。协方差正则项和相对重叠容差均为 `1e-10`，默认费率为每侧 5 bp 费用加 2.5 bp 滑点（`config.yaml:10–24`）。

- **新目标权重影响换手。** 正式样本内年化半换手为 1.0485，新目标权重设为 0.10 和 0.50 时分别为 0.7582 和 1.2869，每期独立重估时为 1.5969。几何均值与风险加权 Procrustes 的样本内 Sharpe 分别为 0.93455 和 0.93442，这组对照未显示输运公式带来明显经济优势（正式日志第 6–10 行）。
- **滑点影响净绩效。** 滑点提到 7.5 bp 后，样本内 CAGR 由约 13.60% 降至 13.49%，Sharpe 由约 0.93455 降至 0.92742（`config.yaml:31`、正式日志第 6、11 行）。
- **其余设定的稳健性证据有限。** 全部六种配置为正式参数和五个样本内对照，未覆盖协方差和动量窗口、秩、调仓频率、风险目标或参数交互。滚动谱间距缩小会放大子空间变动，多头边界可以压低实际主动风险。正式日志的重叠回退计数为 0，只说明默认阈值在本次样本未触发（`config.yaml:26–31`、`strategy.py:150–176`、`strategy.py:224–229`、正式日志第 12、20 行）。本会话复用正式对照结果，未新增探测或按样本外数据选参。

## 建议

归档时关联编排器复跑路径与本审查文件，并附上收盘扰动测试的可复查记录。后续研究优先按交易所日历查验缺行、记录公司行动版本并明确基金退出规则。若要进一步判断输运带来的增益，可用同一九只 ETF 的等权策略作对照，沿用相同的调仓、开盘和成本口径。正式样本外的 CAGR 和 Sharpe 均低于 SPY，现有结果只支持对这组历史样本和执行假设作判断。
