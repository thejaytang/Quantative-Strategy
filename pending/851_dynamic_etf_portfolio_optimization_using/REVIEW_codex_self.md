# REVIEW（Codex 自审）— 851_dynamic_etf_portfolio_optimization_using

- 审查人：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）自审
- 说明：此次入库前审查为作者（Codex）自审，不是独立第三方审查。本会话未编写这份策略副本。
- 审查时间：2026-11-28 04:27:25 CET（Europe/Oslo）
- 结论：PASS
- 复跑：`cd /workspace/codex_runs/quant_burn/review_runs/851_dynamic_etf_portfolio_optimization_using_self && /workspace/investment-system/strategies/.venv/bin/python strategy.py`。编排器于 2026-11-28 04:23:20 CET（Europe/Oslo）启动，耗时 24 秒，退出码 0。本会话复用该次官方复跑，未再次执行策略。
- 日志：`/workspace/codex_runs/quant_burn/review_runs/851_dynamic_etf_portfolio_optimization_using_self/codex_rerun_logs/rerun_20261128_042419.log`。实测 SHA-256 为 `8063dc64cd5e3b1118747cd0601c3d67937427b4bd82ab24eaeaeaffb97be7e9`，与 `backtest_results.md:8` 相同。结果文档第 5–7 行记载原始运行的命令和日志位置，官方复跑在审查副本运行，副本内的 `logs/run_20261128_042320.log` 与官方复跑日志逐字节一致。

## 数字核对

复跑日志全部 15 行与 `backtest_results.md:15–29` 逐字节一致，包括数据抓取时间、样本内敏感性、三个区间的策略及等权基准、参数组合数和 `RESULTS_JSON`。JSON 摘要与单行指标一致。全样本 1,163 笔仿真成交与 `backtest_results.md:9` 一致，其中 IS 733 笔、OOS 430 笔。代码按超过容差的 ETF 成交名义金额计笔数，并检查两个区间都有仿真成交（`strategy.py:269–277`、`strategy.py:394–399`）。

```text
ROBUSTNESS (IS only)
Default: {"cagr": 0.07451728602228247, "ann_vol": 0.07290095738258162, "sharpe": 1.0224938925496376, "sharpe_excess": 0.9503317486759715, "max_drawdown": -0.09807590676783384, "total_return": 0.775054946007953, "turnover": 6.221892178549188, "n_trades": 733}
Ridge penalty 0.5x: {"cagr": 0.06907585474793199, "ann_vol": 0.07633098332276786, "sharpe": 0.913372792877347, "sharpe_excess": 0.8445987882983748, "max_drawdown": -0.10524726235065007, "total_return": 0.7045420349954361, "turnover": 7.58712402331479, "n_trades": 761}
Ridge penalty 2x: {"cagr": 0.07281324281414192, "ann_vol": 0.07159438113874418, "sharpe": 1.0176617069322276, "sharpe_excess": 0.9440445628231443, "max_drawdown": -0.09303215365292805, "total_return": 0.752703672086656, "turnover": 5.380188344552126, "n_trades": 724}
Trailing 63-session downside moment: {"cagr": 0.07196975631150448, "ann_vol": 0.06840203663415721, "sharpe": 1.0503743251747715, "sharpe_excess": 0.9733652596066644, "max_drawdown": -0.09589913136049444, "total_return": 0.7417313693579264, "turnover": 4.791200527340821, "n_trades": 687}
IS: {"cagr": 0.07451728602228247, "ann_vol": 0.07290095738258162, "sharpe": 1.0224938925496376, "sharpe_excess": 0.9503317486759715, "max_drawdown": -0.09807590676783384, "total_return": 0.775054946007953, "turnover": 6.221892178549188, "n_trades": 733}
BENCHMARK equal-weight IS: {"cagr": 0.10785545297112287, "ann_vol": 0.10037353175194924, "sharpe": 1.0708849608953332, "sharpe_excess": 1.0177962798323599, "max_drawdown": -0.14811344051077535, "total_return": 1.2654720916384363, "turnover": 0.39582624000927535, "n_trades": 1152}
OOS: {"cagr": 0.05838429729967709, "ann_vol": 0.12687434294231795, "sharpe": 0.5110027546672116, "sharpe_excess": 0.3049654526288498, "max_drawdown": -0.3063837851202571, "total_return": 0.4043299628128927, "turnover": 4.426131534130208, "n_trades": 430}
BENCHMARK equal-weight OOS: {"cagr": 0.11874860717608504, "ann_vol": 0.1638536330555153, "sharpe": 0.7671996166408654, "sharpe_excess": 0.607467905192366, "max_drawdown": -0.30550257943557424, "total_return": 0.9571382911693593, "turnover": 0.3424385160542312, "n_trades": 864}
FULL: {"cagr": 0.0675758742417063, "ann_vol": 0.09965300638531685, "sharpe": 0.7062701155948223, "sharpe_excess": 0.5636995419973062, "max_drawdown": -0.306383785120257, "total_return": 1.492762846318199, "turnover": 5.45257199338333, "n_trades": 1163}
BENCHMARK equal-weight FULL: {"cagr": 0.11250913229624726, "ann_vol": 0.1313596528820688, "sharpe": 0.8776979120339883, "sharpe_excess": 0.7692228016380456, "max_drawdown": -0.30550257943557446, "total_return": 3.433842178121081, "turnover": 0.37295445372398944, "n_trades": 2016}
PARAM_COMBOS_TRIED: 4
```

## 主要问题

1. **中｜固定基金池有幸存者及事后选池偏差。** 名单按当前存续且保有长历史的基金事后构造。运行从头到尾使用此名单，并要求全部标的共享完整日期序列，缺少历史入选、退出和清盘结算规则。等权对照也使用相同基金池（`config.yaml:2–3`、`strategy.py:132–139`、`strategy.py:355–369`、`strategy.py:401–403`、`README.md:46`）。
2. **中｜公司行动会影响模拟财富及风险特征。** 现金分配在除息日开盘即按原标的再投资，模型因此在实际支付日前就会使用这笔资金。另有具体的非现金事件。XLF 的缓存将 2016-09-19 的 XLRE 实物分派编码在拆分字段中，策略依赖归一化价格连续性，未记录收到的 XLRE 份额或卖出、再投资的成交。该处理对收益的影响未量化（`strategy.py:139–152`、`strategy.py:287–292`、`README.md:26`、`README.md:48–49`、`data_cache/XLF_2008-01-01_2026-01-01.csv:2197`）。[基金招募说明书补充](https://www.sec.gov/Archives/edgar/data/1064641/000119312516719418/R2.htm) · [SEC 文件对实际除息日的记载](https://www.sec.gov/Archives/edgar/data/1665650/000089109217007880/e76351_424b2.htm)
3. **中｜开盘执行及摩擦为简化假设。** 每侧按成交名义金额扣除 5 基点成本和 5 基点滑点，买卖使用同一开盘报价。资金求解计入双边摩擦，初始建仓亦收费。模型允许分数份额和同开盘价卖出后买入，且未模拟盘口深度、冲击、部分成交及实际交割。代码与 README 对这些设置的披露一致（`config.yaml:9–12`、`strategy.py:260–277`、`strategy.py:365`、`README.md:25–27`、`README.md:48`）。
4. **低｜交易日检查可能漏掉所有标的共同缺失的中间交易日。** 代码以首只 ETF 的行情日期为准，检查端点及其余标的日期一致性，缺少与交易所日历的逐日比对。若共同缺失月初行情，月首成交会顺延至快照中的首个可见日期。本次日志没有独立日历核对结果（`strategy.py:127–138`、`strategy.py:230–232`）。

论文与 README 核对后，代码符合 README 声明的改编范围。保留风险矩阵下三角、预测和半正定处理，采用美国上市固定池、零阈值、岭回归及月度开盘执行。论文中的 Transformer、基金筛选、协方差与半协方差对照及 Sortino 实验均未实现。原文第 4.1 节的数据跨度与训练、测试日期存在冲突，README 已指出（`README.md:7–11`、`README.md:50`、`strategy.py:155–161`、`strategy.py:176–227`、`strategy.py:230–256`）。[原论文第 4 节及第 5 节](https://arxiv.org/html/2411.19649v1#S4)

## 数据与滞后

- 策略仅使用无需付费或凭据的 Yahoo Finance 公开日线和公司行动，经 yfinance 获取或从本地快照读取。网络路径限于 Yahoo Chart 的两个主机。BIL 仅用于事后超额夏普计算。没有 CRSP、WRDS、PERMNO、加密货币数据请求、券商接口或实际发单代码。论文链接的财报电话会议数据也未被读取（`strategy.py:34–110`、`strategy.py:260–295`、`strategy.py:298–311`、`strategy.py:368–375`、`config.yaml:2–3`）。[yfinance 数据来源说明](https://github.com/ranaroussi/yfinance#download-market-data-from-yahoo-finances-api) · [论文所链数据仓库](https://github.com/GeminiLn/EarningsCall_Dataset)
- 预热自 2008 年起，IS 为 2012-01-03 至 2019-12-31，OOS 为 2020 年首个交易日至 2025-12-31。IS 按信号时点滚动拟合，OOS 的拟合上限固定在 IS 结束日期，仍用已收盘的 OOS 行情更新特征，仓位连续。代码还断言正式运行的 IS 明细与只传入 IS 数据的默认运行一致。正式参数直接读取配置，日志无法证明配置最初锁定的日期（`config.yaml:4–8`、`strategy.py:242–255`、`strategy.py:373–396`）。
- 信号使用已收盘行情，未引入带统计发布滞后的宏观、财报或指数成分序列。Yahoo 快照只记录抓取时间，缺少逐日版本、公司行动公告时刻与实际支付记录。除息数据在模型中按当时已知处理，无法用该快照确定是否存在迟报或追补（`strategy.py:93–110`、`strategy.py:139–152`、`README.md:39`、`README.md:48–49`）。

## 第二遍：滞后与幸存者偏差

- **收盘信号、报价和标签。** 第二遍从行情拆分沿目标权重追至成交。月首成交索引减去一个交易日取得信号，成交发生于下一交易日开盘。行情路径未前向或后向填充报价，也未把缺失标的的旧报价作为成交价。滚动窗口向后取数，训练标签起点最多到截止日减预测期，标签结束和训练标准化均未越过拟合截止日。前收盘用于信号和隔夜估值，当日收盘进入成交后估值。公司行动的历史公告时间和快照修订风险仍受上述数据限制（`config.yaml:10`、`strategy.py:121–162`、`strategy.py:176–192`、`strategy.py:230–256`、`strategy.py:284–294`）。
- **基金成立、清盘与指数成分。** 副本内全部配置标的的日线均从首个预热交易日覆盖至样本期末，未见以成立前报价开仓或以清盘后的填充值继续持有。回测按 ETF 自身历史报价持有，未用事后公布的指数成分回建收益。仍无法在历史时点按同一规则重建这份事后名单，代码也没有纳入或处理中途清盘、合并及后续上市基金（`config.yaml:2–8`、`strategy.py:121–148`、`strategy.py:355–375`、`README.md:23`、`README.md:46`）。

## 成交数量检查

**PASS。** 成交日先用前收盘至当日开盘的比率重估旧仓位，含模型计入的除息分配。随后用开盘组合净值、既定目标权重及双边摩擦求解成交后目标金额，逐资产成交名义金额是该目标金额与旧仓开盘估值之差的绝对值。仿真以金额记账，换算隐含份额的价格是当日开盘价。成交及现金更新完成后才乘以当日收盘与开盘的比率。成交日收盘、盘中收益和更晚价格均不参与确定目标金额、成交名义金额或隐含份额（`strategy.py:141–152`、`strategy.py:260–277`、`strategy.py:284–294`）。

## 参数敏感性

- 主参数包括 5／21／63 日特征、21 日预测期、756 日训练回看和每 5 个交易日取样、岭惩罚 0.5、10% 对角收缩、25% 单只 ETF 调仓权重上限、固定基金池、月首调仓、一个交易日滞后及双边各按 5 基点成本和 5 基点滑点计费（`config.yaml:2–22`、`strategy.py:176–196`、`strategy.py:201–232`）。
- 仅使用官方日志中的四个 IS 规格。岭惩罚减半后，CAGR 和夏普下降、换手增加。加倍后夏普接近默认，换手和最大回撤幅度降低。63 日历史下行矩对照的 CAGR 低于默认，但夏普及超额夏普更高，换手更低。预测规格的增益随评价指标而变，成本假设会影响高换手规格的相对表现（`backtest_results.md:17–21`、`strategy.py:376–392`）。
- 正式 OOS 的年化波动低于等权，CAGR 和两项夏普均低于等权，最大回撤幅度略大。重叠的训练标签降低独立信息量，日志也未测试特征、训练窗、收缩、权重上限及执行假设的变化。这些证据只支持局部敏感性判断。本会话没有新增回测或探测，也没有按 OOS 表现选参（`backtest_results.md:24–25`、`strategy.py:176–192`、`strategy.py:376–396`）。

## 建议

- 将本结果用于固定基金池的研究回顾。若要评估历史选池能力，先锁定可按历史日期重建的入选规则，记录上市、退出、合并与清盘，并对照交易所日历核查缺失行情。
- 按公告和支付时点核对现金及实物分派，明确分派资金可用日期及收到新基金份额后的处理规则。保留开盘摩擦假设，并在后续预先划定的 IS 评估中检验成本与换手的关系。
- 预先锁定下一轮规格，在同样成本口径下保留等权和历史下行矩两种对照，用前者衡量组合结果、用后者评估预测模块的增益。
