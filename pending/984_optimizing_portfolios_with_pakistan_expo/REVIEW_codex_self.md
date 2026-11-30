# REVIEW（Codex 自审）— 984_optimizing_portfolios_with_pakistan_expo

- 审查人：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）自审
- 说明：此次入库前审查为作者（Codex）自审，不是独立第三方审查。本会话与编写会话分开，审查的是编排器提供的副本。
- 审查时间：2026-11-28 19:11:16 CET（Europe/Oslo）
- 结论：PASS
- 复跑：编排器正式复跑命令为 `cd /workspace/codex_runs/quant_burn/review_runs/984_optimizing_portfolios_with_pakistan_expo_self && /workspace/investment-system/strategies/.venv/bin/python strategy.py`，开始于 2026-11-28 17:11:42 CET（Europe/Oslo），耗时 2 秒，退出码 0。复用正式日志 `/workspace/codex_runs/quant_burn/review_runs/984_optimizing_portfolios_with_pakistan_expo_self/codex_rerun_logs/rerun_20261128_171154.log`。本会话复算 SHA-256 为 `12342e08767f6cb58098e311b832caa43b54c6055093d35e9a606ce33a279301`，哈希和日志正文均与 `backtest_results.md:8` 和 `backtest_results.md:15` 的记录一致。本会话未再次运行回测。

## 数字核对

策略与基准的 IS、OOS、全样本结果，以及六条样本内敏感性结果和最终 JSON，均与结果文件逐字一致。结果文件的命令和日志路径指向原策略目录。编排器提供的复跑命令指向审查副本，副本内两份日志字节相同。（`backtest_results.md:5`、`backtest_results.md:7`、`backtest_results.md:15`）

```text
IS: {"cagr": 0.14508044692759525, "ann_vol": 0.2206164814972091, "sharpe": 0.7262255892482301, "sharpe_excess": 0.7156605622993019, "max_drawdown": -0.31936397833921226, "total_return": 0.31969542739062584, "turnover": 16.346263340448168, "n_trades": 119}
BENCHMARK_IS (same-universe equal weight): {"cagr": 0.12581795054446743, "ann_vol": 0.23481126288785786, "sharpe": 0.6242110225017659, "sharpe_excess": 0.6143148158139591, "max_drawdown": -0.34468549451992736, "total_return": 0.2746390020745768, "turnover": 1.301801162379462, "n_trades": 200}
OOS: {"cagr": -0.032675421698662555, "ann_vol": 0.14476067408043136, "sharpe": -0.15730046916233223, "sharpe_excess": -0.3693099391843173, "max_drawdown": -0.26641134257177246, "total_return": -0.06822222636716224, "turnover": 13.929309515149075, "n_trades": 125}
BENCHMARK_OOS (same-universe equal weight): {"cagr": -0.02810027557017314, "ann_vol": 0.16247050008950217, "sharpe": -0.09444483765133466, "sharpe_excess": -0.28323529430497724, "max_drawdown": -0.27212902143201756, "total_return": -0.058823576066464045, "turnover": 0.3075521971629721, "n_trades": 208}
FULL: {"cagr": 0.05077005340596874, "ann_vol": 0.185876426739655, "sharpe": 0.3603672356069624, "sharpe_excess": 0.27028232051297796, "max_drawdown": -0.31936397833921226, "total_return": 0.2296628672074672, "turnover": 30.275572855597243, "n_trades": 244}
BENCHMARK_FULL (same-universe equal weight): {"cagr": 0.04457085943677064, "ann_vol": 0.2011971209298647, "sharpe": 0.3184663420143624, "sharpe_excess": 0.2352437681187305, "max_drawdown": -0.34468549451992736, "total_return": 0.19966017777876743, "turnover": 1.609353359542434, "n_trades": 408}
```

策略样本内有 119 笔、样本外有 125 笔，全样本共 244 笔模拟成交。计数来自模拟中超过阈值的单只 ETF 买卖，换手来自实际模拟的成交金额，两个子样本均有非零换手。样本外的年化收益和两种夏普率均低于同池等权基准，年化波动和最大回撤绝对值较低，换手明显较高。（`strategy.py:227`、`strategy.py:233`、`strategy.py:276`、`strategy.py:330`）

## 主要问题

1. **高｜基金池有幸存者和事后选择偏差。** 固定池取自回测结束后发表的论文表 3，并按事后可用历史覆盖选取。八只基金均有预热期行情，现有材料无法还原当时如何选出这八只。同池等权也继承该偏差。策略未使用巴基斯坦国别权重或归因，结果仅适用于该固定池的组合表现。（`config.yaml:2`、`strategy.py:125`、`strategy.py:294`、`strategy.py:323`、`README.md:45`）[期刊论文表 3](https://www.mdpi.com/1911-8074/18/3/158#table-3)
2. **中｜样本外分界是回顾性选取。** IS 为 2019-11-13 至 2021-11-30，OOS 为 2021-12-01 至 2024-01-19。MSCI 在 2021 年 9 月已公告将于当年 11 月审查时调整分类。连续模拟在分界后延续持仓、现金和应收分配，按届时历史更新情景。敏感性只用 IS。代码未用 OOS 结果选正式参数，单次分割和事后资产池仍限制样本外结论。（`config.yaml:4`、`strategy.py:281`、`strategy.py:321`、`strategy.py:339`、`README.md:22`、`README.md:46`）[MSCI 原公告](https://app2.msci.com/webapp/index_ann/DocGet?format=html&lang=en&pub_key=Q2cPHtWkFlk%3D)
3. **中｜开盘撮合与现金可用性采用简化假设。** 模拟按各 ETF 日线开盘价同步买卖，支持零碎份额，卖出所得可在该次调仓抵销买入。固定摩擦已披露，未模拟实际交易结算、订单深度、额外冲击或税费。分配按统一延时结转，真实支付日可能不同。高换手会放大这些假设的影响。（`strategy.py:214`、`strategy.py:230`、`strategy.py:252`、`README.md:23`、`README.md:48`）
4. **低｜整日缺失可能改变调仓。** 数据检查会拦截现有日期行上的缺报价，未与独立交易所日历对账。如果供应商漏掉所有标的的同一交易日，滞后一行会顺延到下一个有数据的开盘，并可能改变月初信号日。该校验缺口对本次指标的影响尚未证实。（`strategy.py:125`、`strategy.py:133`、`strategy.py:186`、`strategy.py:315`）

期刊版图 2 的绩效日期和表 3 的八个代码与 README 相符。论文历史优化图假设在绩效期前一日已投资，本实现从现金启动，于 2019-11-13 收盘发信号，11-14 开盘首次撮合。论文使用更广的 ETF 池、FRED 短债收益率，以及 ARMA-GARCH、Student t 与 copula 动态情景。本实现改用 BIL、EWMA 经验情景和月度调仓。README 披露了主要规格差异，论文提供研究思路和日期出处。（`README.md:9`、`README.md:21`、`README.md:47`、`strategy.py:186`、`strategy.py:247`、`strategy.py:313`）[期刊论文第 2–4 节](https://www.mdpi.com/1911-8074/18/3/158)

## 数据与滞后

- 唯一行情输入为 Yahoo Finance 经 yfinance 的免费公开日线及其本地缓存，取开盘、收盘和现金分配。策略池为 VWO、IEMG、EEM、EEMV、EEMS、EWX、VXUS、VT。BIL 日总收益仅用于计算超额夏普率。代码和配置未接入 CRSP、WRDS、PERMNO、加密货币数据、付费接口、券商接口或真实下单流程。（`config.yaml:2`、`strategy.py:91`、`strategy.py:106`、`strategy.py:266`、`strategy.py:313`）[yfinance 数据来源说明](https://ranaroussi.github.io/yfinance/)
- 交易成本和滑点各 5 bps，对每笔买入与卖出成交额合计扣 10 bps。滑点以现金扣费实现，成交本身按开盘价记账，等权基准用相同撮合与费率。开盘前持有的份额享有当日除息应收，除息日收盘确认。30 个交易日后在开盘调仓之后结转，下一交易日开盘起可动用。（`config.yaml:9`、`strategy.py:56`、`strategy.py:230`、`strategy.py:249`、`strategy.py:323`、`README.md:23`）
- 信号仅用行情和按除息日记录的现金分配。缓存有下载时间，缺少单笔分配的公告时间、供应商首次可见时间和历史修订版本，因此除息日收盘可知是数据假设。成交不使用 `Adj Close`。拆股统一口径下，同一标的价格与每份分配的等比例缩放在收益率及持仓金额中抵消。（`strategy.py:72`、`strategy.py:80`、`strategy.py:109`、`strategy.py:135`、`strategy.py:214`、`README.md:37`、`README.md:48`）

## 第二遍：滞后与幸存者偏差

- **信号及标签。** 单独沿收益、情景、调度、成交顺序重读。日收益以前一日收盘为分母，EWMA 递推，历史冲击用前一期波动率标准化。切片截至信号日，最后以信号日已更新的波动率缩放。无未来收益标签、居中窗口或全样本均值进入信号。默认信号日加一交易日开盘成交，未见同日收盘信号按该收盘价成交。（`strategy.py:72`、`strategy.py:186`、`strategy.py:195`、`strategy.py:201`、`strategy.py:209`、`strategy.py:253`、`strategy.py:303`）
- **缺值及发布日期。** 开盘、收盘逐项要求有限、正值，且无前填或后填。唯一补零用于整列未报告的资本利得分配。正式缓存的开盘、收盘在现有日期行均齐全。八只策略 ETF 的信号日没有非零分配，历史窗口仍含较早的除息事件。代码没有宏观指标或指数成分公告输入，也未见显式引用未来事件。逐时点可见性仍受历史快照限制。（`strategy.py:128`、`strategy.py:131`、`strategy.py:140`、`strategy.py:146`、`strategy.py:201`）
- **成立、清算和指数成分。** 表 3 及缓存支持八只 ETF 在预热期已有行情，未见成立前补价成交或入选标的在样本内清算。固定名单及全窗完整性门槛无法逐日纳入新基金或处理退市清算。代码没有把当今指数成分回填到历史交易日，事后发表的名单和全窗覆盖仍使选池规则无法以当时可知的信息重建。监管文件支持 PAK 与 FM 的清算记录。README 所述 Yahoo 历史缺档，本会话未另行下载确认。（`config.yaml:2`、`strategy.py:125`、`strategy.py:294`、`strategy.py:314`、`README.md:45`）[论文表 3](https://www.mdpi.com/1911-8074/18/3/158#table-3) · [PAK 公告](https://www.sec.gov/Archives/edgar/data/1432353/000143235324000014/a497-internationalfundsrel.htm) · [FM 公告](https://www.sec.gov/Archives/edgar/data/930667/000119312524286769/d917051d497.htm)

## 成交数量检查

**通过。** `simulate` 把成交日开盘价 `opens[row]`、原份额、可用现金和滞后目标交给 `rebalance`。程序用开盘价标记现有持仓，根据开盘资产值、目标和摩擦求解可投资金额。买卖额为目标名义金额与开盘持仓市值之差，目标份额由目标名义金额除以开盘价。当天应结转的分配在该次成交后入账，`closes[row]` 只在成交后计算收盘净值时使用。份额、成交额和余额求解均未使用成交日收盘或更晚价格。策略与等权基准共用执行函数。（`strategy.py:214`、`strategy.py:221`、`strategy.py:227`、`strategy.py:234`、`strategy.py:252`、`strategy.py:256`、`strategy.py:327`）

## 参数敏感性

- 正式参数为 252 日窗口、95% CVaR、0.94 EWMA 衰减、75% 均值收缩、35% 单只 ETF 权重上限，使用波动过滤的历史联合情景，预期收益下限为同情景等权组合。执行还受月初调仓、一交易日滞后、固定费用和分配结转影响。（`config.yaml:9`、`config.yaml:14`、`strategy.py:152`、`strategy.py:186`）
- 正式日志的样本内年化收益约 14.51%，夏普率约 0.726。窗口改为 189、315 日，年化收益约为 13.73%、15.53%。置信水平改为 92.5%、97.5%，约为 14.89%、14.37%。成本和滑点翻倍后约为 13.60%。关闭波动过滤后约为 11.27%，夏普率约 0.596，两项都低于同池等权的约 12.58% 和 0.624。在已试变体中，样本内优势对情景构造最敏感。经验尾部由少量观测决定，基金间的共同风险也可能限制估计稳定性。（`codex_rerun_logs/rerun_20261128_171154.log:3`、`codex_rerun_logs/rerun_20261128_171154.log:4`、`codex_rerun_logs/rerun_20261128_171154.log:9`）
- 日志共记录 7 套参数，含 1 套正式配置和 6 套只在 IS 运行的变体。未覆盖权重上限、均值收缩幅度、EWMA 衰减或调仓频率的独立扰动与参数交互。本会话仅使用既有敏感性结果，未新增回测、探针或参数选择。（`config.yaml:21`、`strategy.py:339`、`strategy.py:351`）

## 建议

1. 保留正式配置和复跑日志，将结论限定于固定八只 ETF 的研究样本。若要评价巴基斯坦敞口，先依据当时可知的上市、清算与国别权重资料制定入池规则，再用后续留出期检验。
2. 补充独立交易所日历对账，留存分配公告时间、除息日和实际支付日，并保留成交日收盘价变化不影响开盘数量的回归检查。
3. 如扩展摩擦或模型敏感性，先在 IS 固定规则，再评估后续留出期，保留当前 OOS 结果。
